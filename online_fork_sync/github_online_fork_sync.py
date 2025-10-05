#!/usr/bin/env python3
"""
Online Fork Sync
Synchronize all forked repositories with their upstream (parent) repositories using GitHub's API,
without cloning locally.

Features:
- Multi-threaded processing with controlled concurrency
- Dry-run preview and confirmation
- Thread-safe logging with optional colors and verbosity
- Robust error handling and structured JSON report

Requirements:
- requests
- GITHUB_TOKEN with appropriate scopes (repo for private, public for public)
"""

import os
import json
import time
import html
import argparse
import threading
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests


class LogLevel:
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    SUCCESS = "SUCCESS"


class ThreadSafeLogger:
    def __init__(self, verbose: bool = False, colored: bool = True):
        self.verbose = verbose
        self.colored = colored
        self._lock = threading.Lock()
        self._colors = {
            LogLevel.DEBUG: "\033[36m",
            LogLevel.INFO: "\033[37m",
            LogLevel.WARNING: "\033[33m",
            LogLevel.ERROR: "\033[31m",
            LogLevel.SUCCESS: "\033[32m",
        }
        self._reset = "\033[0m"
        self._emojis = {
            LogLevel.DEBUG: "🔍",
            LogLevel.INFO: "ℹ️ ",
            LogLevel.WARNING: "⚠️ ",
            LogLevel.ERROR: "❌",
            LogLevel.SUCCESS: "✅",
        }

    def _fmt(self, level: str, msg: str, tid: Optional[str] = None) -> str:
        ts = datetime.now().strftime("%H:%M:%S")
        emoji = self._emojis.get(level, "")
        prefix = f"[{ts}]"
        if tid:
            prefix += f"[{tid}]"
        color = self._colors.get(level, "") if self.colored else ""
        reset = self._reset if self.colored else ""
        return f"{color}{prefix} {emoji} {msg}{reset}"

    def log(self, level: str, msg: str, tid: Optional[str] = None):
        if level == LogLevel.DEBUG and not self.verbose:
            return
        with self._lock:
            print(self._fmt(level, msg, tid))

    def debug(self, msg: str, tid: Optional[str] = None):
        self.log(LogLevel.DEBUG, msg, tid)

    def info(self, msg: str, tid: Optional[str] = None):
        self.log(LogLevel.INFO, msg, tid)

    def warning(self, msg: str, tid: Optional[str] = None):
        self.log(LogLevel.WARNING, msg, tid)

    def error(self, msg: str, tid: Optional[str] = None):
        self.log(LogLevel.ERROR, msg, tid)

    def success(self, msg: str, tid: Optional[str] = None):
        self.log(LogLevel.SUCCESS, msg, tid)


class RateLimiter:
    def __init__(self, calls_per_second: float = 1.5):
        self.min_interval = 1.0 / calls_per_second
        self._last = 0.0
        self._lock = threading.Lock()

    def wait(self):
        with self._lock:
            now = time.time()
            delta = now - self._last
            if delta < self.min_interval:
                time.sleep(self.min_interval - delta)
            self._last = time.time()


class OnlineForkSync:
    base_url = "https://api.github.com"

    def __init__(self, github_token: str, username: str, max_workers: int = 5, verbose: bool = False, colored: bool = True):
        self.token = github_token
        self.username = username
        self.headers = {
            "Authorization": f"token {github_token}",
            "Accept": "application/vnd.github+json",
        }
        self.max_workers = max(1, min(10, max_workers))
        self.logger = ThreadSafeLogger(verbose=verbose, colored=colored)
        self.rate = RateLimiter(calls_per_second=1.5)
        self._results: List[Dict[str, Any]] = []
        self._results_lock = threading.Lock()

    def _thread_id(self) -> str:
        name = threading.current_thread().name
        return name.split("-")[-1]

    def _get(self, url: str, params: Optional[Dict[str, Any]] = None) -> requests.Response:
        self.rate.wait()
        return requests.get(url, headers=self.headers, params=params, timeout=30)

    def _post(self, url: str, data: Dict[str, Any]) -> requests.Response:
        self.rate.wait()
        return requests.post(url, headers=self.headers, json=data, timeout=60)

    def get_forked_repos(self) -> List[Dict[str, Any]]:
        self.logger.info(f"Fetching forked repositories for {self.username}…")
        forks: List[Dict[str, Any]] = []
        page = 1
        while True:
            resp = self._get(f"{self.base_url}/user/repos", params={"type": "owner", "per_page": 100, "page": page})
            if resp.status_code != 200:
                raise RuntimeError(f"Failed to list repositories: {resp.status_code} {resp.text}")
            data = resp.json()
            if not data:
                break
            page += 1
            page_forks = [r for r in data if r.get("fork")]
            forks.extend(page_forks)
        if not forks:
            self.logger.warning("No forked repositories found.")
            return []

        # Fetch detail for each fork to ensure parent info exists
        detailed: List[Dict[str, Any]] = []
        def fetch_detail(info: Tuple[int, Dict[str, Any]]) -> Optional[Dict[str, Any]]:
            i, repo = info
            tid = self._thread_id()
            name = repo.get("name")
            try:
                resp = self._get(f"{self.base_url}/repos/{self.username}/{name}")
                if resp.status_code != 200:
                    self.logger.warning(f"[{i+1}] {name}: cannot fetch details ({resp.status_code})", tid)
                    return None
                det = resp.json()
                if det.get("parent"):
                    return det
                self.logger.warning(f"[{i+1}] {name}: no parent info (disconnected)", tid)
                return None
            except Exception as e:
                self.logger.error(f"[{i+1}] {name}: error fetching details: {e}", tid)
                return None

        # Modest concurrency for API calls
        with ThreadPoolExecutor(max_workers=min(4, self.max_workers)) as ex:
            futures = {ex.submit(fetch_detail, (i, r)): r for i, r in enumerate(forks)}
            for fut in as_completed(futures):
                det = fut.result()
                if det:
                    detailed.append(det)

        self.logger.success(f"Found {len(detailed)} forks with valid parent information")
        return detailed

    def display_preview(self, forks: List[Dict[str, Any]], branch: Optional[str]) -> None:
        self.logger.info(f"\n📋 The following {len(forks)} forked repositories will be synced:")
        print("=" * 80)
        for i, repo in enumerate(forks, 1):
            parent = repo.get("parent", {})
            target_branch = branch or repo.get("default_branch", "main")
            print(f"{i:3d}. {repo.get('name')} → branch '{target_branch}'")
            print(f"     ↳ Upstream: {parent.get('full_name', 'Unknown')}")
        print("=" * 80)

    def confirm_proceed(self) -> bool:
        try:
            ans = input("\n🔄 Proceed with online sync? (y/N): ").strip().lower()
            return ans in ("y", "yes")
        except (KeyboardInterrupt, EOFError):
            print("\nOperation cancelled.")
            return False

    def _sync_one(self, repo: Dict[str, Any], branch: Optional[str]) -> Dict[str, Any]:
        tid = self._thread_id()
        name = repo.get("name")
        br = branch or repo.get("default_branch", "main")
        parent = repo.get("parent", {})
        try:
            self.logger.info(f"Syncing {name} (branch '{br}')", tid)
            resp = self._post(f"{self.base_url}/repos/{self.username}/{name}/merge-upstream", {"branch": br})
            status = resp.status_code
            if status in (200, 204):
                self.logger.success(f"Synced {name}", tid)
                return {
                    "repo": name,
                    "branch": br,
                    "status": "success",
                    "parent": parent.get("full_name", "Unknown"),
                    "response": resp.json() if status == 200 else {},
                }
            if status == 409:
                self.logger.warning(f"Conflict updating {name} — requires manual resolution", tid)
                return {
                    "repo": name,
                    "branch": br,
                    "status": "conflict",
                    "parent": parent.get("full_name", "Unknown"),
                    "error": resp.text,
                }
            self.logger.error(f"Failed to sync {name}: {status} {resp.text}", tid)
            return {
                "repo": name,
                "branch": br,
                "status": "error",
                "parent": parent.get("full_name", "Unknown"),
                "error": resp.text,
            }
        except Exception as e:
            self.logger.error(f"Error syncing {name}: {e}", tid)
            return {
                "repo": name,
                "branch": br,
                "status": "error",
                "parent": parent.get("full_name", "Unknown"),
                "error": str(e),
            }

    def sync_all_forks(self, output_dir: str = "./output", branch: Optional[str] = None, workers: Optional[int] = None, dry_run: bool = False, no_confirm: bool = False) -> Dict[str, Any]:
        os.makedirs(output_dir, exist_ok=True)
        if workers:
            self.max_workers = max(1, min(10, workers))

        forks = self.get_forked_repos()
        if not forks:
            return {"results": [], "summary": {}}

        self.display_preview(forks, branch)
        if dry_run:
            self.logger.info("Dry run: no changes will be made")
            return {"results": [], "summary": {"preview_only": True, "count": len(forks)}}

        if not no_confirm and not self.confirm_proceed():
            self.logger.warning("Operation cancelled by user")
            return {"results": [], "summary": {"cancelled": True}}

        start = datetime.now()
        succeeded = 0
        conflicted = 0
        failed = 0

        with ThreadPoolExecutor(max_workers=self.max_workers) as ex:
            futs = [ex.submit(self._sync_one, r, branch) for r in forks]
            for fut in as_completed(futs):
                res = fut.result()
                with self._results_lock:
                    self._results.append(res)
                if res["status"] == "success":
                    succeeded += 1
                elif res["status"] == "conflict":
                    conflicted += 1
                else:
                    failed += 1

        dur = (datetime.now() - start).total_seconds()
        summary = {
            "generated_at": datetime.now().isoformat(),
            "user": self.username,
            "total": len(forks),
            "successful": succeeded,
            "conflicts": conflicted,
            "failed": failed,
            "duration_seconds": dur,
            "branch": branch,
        }

        # Save JSON report
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_path = os.path.join(output_dir, f"online_fork_sync_{self.username}_{ts}.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump({"summary": summary, "results": self._results}, f, indent=2)

        self.logger.info(f"📄 JSON report saved: {json_path}")
        self.logger.success(f"Done. Successful: {succeeded}, Conflicts: {conflicted}, Failed: {failed}")
        return {"summary": summary, "results": self._results, "report_file": json_path}


def online_fork_sync(output_dir: str = "./output", branch: Optional[str] = None, workers: int = 5, dry_run: bool = False, no_confirm: bool = False) -> None:
    token = os.getenv("GITHUB_TOKEN")
    username = os.getenv("GITHUB_USERNAME")
    if not token:
        raise ValueError("GITHUB_TOKEN environment variable is required")
    if not username:
        raise ValueError("GITHUB_USERNAME environment variable is required")

    syncer = OnlineForkSync(token, username, max_workers=workers)
    syncer.sync_all_forks(output_dir=output_dir, branch=branch, workers=workers, dry_run=dry_run, no_confirm=no_confirm)


def main():
    parser = argparse.ArgumentParser(
        description="Sync all forked repositories with upstream without cloning (API-based)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python github_online_fork_sync.py --output-dir ./output
  python github_online_fork_sync.py --workers 8
  python github_online_fork_sync.py --branch main --no-confirm
  python github_online_fork_sync.py --dry-run

Environment Variables:
  GITHUB_TOKEN    - Your GitHub personal access token (required)
  GITHUB_USERNAME - Your GitHub username (required)
        """
    )
    parser.add_argument("--output-dir", default="./output", help="Output directory for reports")
    parser.add_argument("--workers", type=int, default=5, help="Number of concurrent workers (1-10)")
    parser.add_argument("--branch", help="Branch in your fork to update (default: repo default branch)")
    parser.add_argument("--dry-run", action="store_true", help="Preview only, do not make changes")
    parser.add_argument("--no-confirm", action="store_true", help="Skip confirmation prompt")
    args = parser.parse_args()

    online_fork_sync(
        output_dir=args.output_dir,
        branch=args.branch,
        workers=args.workers,
        dry_run=args.dry_run,
        no_confirm=args.no_confirm,
    )


if __name__ == "__main__":
    main()

