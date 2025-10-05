#!/usr/bin/env python3
"""
Multi-Threaded Fork Repository Updater
Updates all forked repositories with their upstream master/main branches using concurrent processing.

Features:
- Multi-threaded repository processing
- GitHub API rate limiting
- Thread-safe git operations
- Progress tracking
- Comprehensive error handling

Requirements:
- pip install requests
- git must be installed and configured
- GitHub personal access token with repo permissions
"""

import os
import subprocess
import requests
import json
import logging
import sys
from typing import List, Dict, Optional, Tuple
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock, Semaphore
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import shutil
import glob
import html

class LogLevel(Enum):
    """Logging levels for better output control."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    SUCCESS = "SUCCESS"

class ThreadSafeLogger:
    """Thread-safe logger with colored output and structured formatting."""

    def __init__(self, verbose: bool = False, colored: bool = True):
        self.verbose = verbose
        self.colored = colored
        self.lock = Lock()

        # Color codes for different log levels
        self.colors = {
            LogLevel.DEBUG: '\033[36m',      # Cyan
            LogLevel.INFO: '\033[37m',       # White
            LogLevel.WARNING: '\033[33m',    # Yellow
            LogLevel.ERROR: '\033[31m',      # Red
            LogLevel.SUCCESS: '\033[32m',    # Green
        }
        self.reset_color = '\033[0m'

        # Emojis for different log levels
        self.emojis = {
            LogLevel.DEBUG: '🔍',
            LogLevel.INFO: 'ℹ️ ',
            LogLevel.WARNING: '⚠️ ',
            LogLevel.ERROR: '❌',
            LogLevel.SUCCESS: '✅',
        }

    def _format_message(self, level: LogLevel, message: str, thread_id: str = None) -> str:
        """Format a log message with timestamp, level, and optional thread ID."""
        timestamp = datetime.now().strftime("%H:%M:%S")

        # Get emoji and color
        emoji = self.emojis.get(level, '')
        color = self.colors.get(level, '') if self.colored else ''
        reset = self.reset_color if self.colored else ''

        # Build prefix
        prefix_parts = [f"[{timestamp}]"]

        if thread_id:
            prefix_parts.append(f"[{thread_id}]")

        prefix_parts.append(f"{emoji}")

        prefix = " ".join(prefix_parts)

        return f"{color}{prefix} {message}{reset}"

    def log(self, level: LogLevel, message: str, thread_id: str = None):
        """Thread-safe logging method."""
        # Skip debug messages unless verbose mode is enabled
        if level == LogLevel.DEBUG and not self.verbose:
            return

        formatted_message = self._format_message(level, message, thread_id)

        with self.lock:
            print(formatted_message)
            sys.stdout.flush()

    def debug(self, message: str, thread_id: str = None):
        self.log(LogLevel.DEBUG, message, thread_id)

    def info(self, message: str, thread_id: str = None):
        self.log(LogLevel.INFO, message, thread_id)

    def warning(self, message: str, thread_id: str = None):
        self.log(LogLevel.WARNING, message, thread_id)

    def error(self, message: str, thread_id: str = None):
        self.log(LogLevel.ERROR, message, thread_id)

    def success(self, message: str, thread_id: str = None):
        self.log(LogLevel.SUCCESS, message, thread_id)

@dataclass
class ProcessingStats:
    """Thread-safe statistics tracking."""
    successful: int = 0
    workflow_restricted: int = 0
    failed: int = 0
    total: int = 0

    def __post_init__(self):
        self._lock = Lock()

    def increment_success(self):
        with self._lock:
            self.successful += 1

    def increment_workflow_restricted(self):
        with self._lock:
            self.workflow_restricted += 1

    def increment_failed(self):
        with self._lock:
            self.failed += 1

    def get_stats(self) -> Dict[str, int]:
        with self._lock:
            return {
                'successful': self.successful,
                'workflow_restricted': self.workflow_restricted,
                'failed': self.failed,
                'total': self.total
            }

class RateLimiter:
    """Thread-safe rate limiter for GitHub API calls."""

    def __init__(self, calls_per_second: float = 2.0):
        self.calls_per_second = calls_per_second
        self.min_interval = 1.0 / calls_per_second
        self.last_call = 0
        self.lock = Lock()

    def wait(self):
        """Wait if necessary to respect rate limit."""
        with self.lock:
            now = time.time()
            time_since_last = now - self.last_call

            if time_since_last < self.min_interval:
                sleep_time = self.min_interval - time_since_last
                time.sleep(sleep_time)

            self.last_call = time.time()

class MultiThreadedForkUpdater:
    def __init__(self, github_token: str, username: str, max_workers: int = 5, verbose: bool = False, colored: bool = True, remove_ci: bool = True, use_ssh: bool = False):
        """
        Initialize the multi-threaded fork updater.

        Args:
            github_token: GitHub personal access token
            username: Your GitHub username
            max_workers: Maximum number of concurrent threads
            verbose: Enable verbose logging (debug messages)
            colored: Enable colored output
            remove_ci: Whether to remove CI/CD configuration files (default: True)
        """
        self.token = github_token
        self.username = username
        self.max_workers = max_workers
        self.remove_ci = remove_ci
        self.headers = {
            'Authorization': f'token {github_token}',
            'Accept': 'application/vnd.github.v3+json'
        }
        self.base_url = 'https://api.github.com'
        self.rate_limiter = RateLimiter(calls_per_second=1.5)  # Conservative rate limiting
        self.stats = ProcessingStats()
        self.logger = ThreadSafeLogger(verbose=verbose, colored=colored)
        self.sync_results = []  # Track sync results for HTML report
        self.sync_results_lock = Lock()  # Thread-safe access to sync_results
        # Preferred transport for git operations
        self._use_ssh_default = use_ssh

        # CI/CD files and directories to remove
        # IMPORTANT: Only CI/CD configuration files, never source code or essential project files
        self.ci_patterns = [
            # GitHub Actions (only workflows directory)
            '.github/workflows/',
            # Travis CI
            '.travis.yml',
            # CircleCI
            '.circleci/',
            # Jenkins
            'Jenkinsfile',
            'jenkins.yml',
            # GitLab CI
            '.gitlab-ci.yml',
            # Azure Pipelines
            'azure-pipelines.yml',
            '.azure/',
            # AppVeyor
            'appveyor.yml',
            '.appveyor.yml',
            # Buildkite
            '.buildkite/',
            # Drone CI
            '.drone.yml',
            # TeamCity
            '.teamcity/',
            # CodeShip
            'codeship-services.yml',
            'codeship-steps.yml',
            # Wercker
            'wercker.yml',
            # Shippable
            'shippable.yml',
            # Semaphore
            '.semaphore/',
            # Codefresh
            'codefresh.yml',
            # Buddy
            'buddy.yml',
            # GitHub Dependabot (CI-related)
            '.github/dependabot.yml',
            '.github/dependabot.yaml',
            # Codecov
            'codecov.yml',
            '.codecov.yml',
            # Bitrise
            'bitrise.yml',
            # Concourse
            'pipeline.yml',
            '.concourse.yml'
        ]

    def get_thread_id(self) -> str:
        """Get a short thread identifier for logging."""
        thread_name = threading.current_thread().name
        if thread_name.startswith('ThreadPoolExecutor'):
            # Extract worker number from thread name like "ThreadPoolExecutor-0_0"
            try:
                worker_num = thread_name.split('-')[1].split('_')[0]
                return f"W{worker_num}"
            except:
                return "W?"
        return thread_name[:6]

    def get_repo_details(self, owner: str, repo_name: str) -> Optional[Dict]:
        """Get detailed repository information including parent data."""
        thread_id = self.get_thread_id()
        self.rate_limiter.wait()

        try:
            url = f"{self.base_url}/repos/{owner}/{repo_name}"
            self.logger.debug(f"Fetching repo details: {owner}/{repo_name}", thread_id)
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            self.logger.error(f"Failed to fetch details for '{repo_name}': {str(e)}", thread_id)
            return None

    def get_forked_repos(self) -> List[Dict]:
        """Get all forked repositories for the user."""
        self.logger.info(f"Fetching forked repositories for {self.username}...")

        all_forks = []
        page = 1

        # First, get all repositories to find forks
        while True:
            url = f"{self.base_url}/user/repos"
            params = {
                'type': 'owner',
                'per_page': 100,
                'page': page
            }

            try:
                self.logger.debug(f"Fetching repositories page {page}")
                response = requests.get(url, headers=self.headers, params=params, timeout=30)
                response.raise_for_status()
            except Exception as e:
                self.logger.error(f"Error fetching repositories: {str(e)}")
                return []

            page_repos = response.json()
            if not page_repos:
                break

            # Track all forks for counting
            page_forks = [repo for repo in page_repos if repo['fork']]
            all_forks.extend(page_forks)

            if page_forks:
                self.logger.debug(f"Found {len(page_forks)} forks on page {page}")

            page += 1
            time.sleep(0.1)  # Small delay between pages

        if not all_forks:
            self.logger.warning("No forked repositories found.")
            return []

        self.logger.info(f"Found {len(all_forks)} forked repositories. Fetching detailed parent information...")
        self.stats.total = len(all_forks)

        return self.fetch_repo_details_concurrently(all_forks)

    def fetch_repo_details_concurrently(self, all_forks: List[Dict]) -> List[Dict]:
        """Fetch repository details concurrently."""
        repos_with_parent_info = []

        def fetch_details(repo_info: Tuple[int, Dict]) -> Optional[Dict]:
            """Fetch details for a single repository."""
            i, repo = repo_info
            repo_name = repo['name']
            thread_id = self.get_thread_id()

            try:
                detailed_repo = self.get_repo_details(self.username, repo_name)

                if detailed_repo is None:
                    self.logger.error(f"[{i+1}/{len(all_forks)}] {repo_name} - Failed to fetch details", thread_id)
                    return None

                # Debug: Print sample repo structure for the first fork found
                if i == 0:
                    self.logger.debug(f"Sample detailed fork structure for '{detailed_repo['name']}':", thread_id)
                    self.logger.debug(f"  Has 'parent' key: {'parent' in detailed_repo}", thread_id)
                    if 'parent' in detailed_repo and detailed_repo['parent']:
                        parent = detailed_repo['parent']
                        self.logger.debug(f"  Parent full_name: {parent.get('full_name', 'MISSING')}", thread_id)
                        self.logger.debug(f"  Parent clone_url: {parent.get('clone_url', 'MISSING')}", thread_id)
                    else:
                        self.logger.debug(f"  Parent value: {detailed_repo.get('parent', 'KEY_MISSING')}", thread_id)

                # Check if parent information is available and complete
                if ('parent' in detailed_repo and detailed_repo['parent'] is not None):
                    parent = detailed_repo['parent']
                    if ('clone_url' in parent and 'owner' in parent and 'name' in parent and
                        parent['owner'] is not None and 'login' in parent['owner']):
                        self.logger.info(f"[{i+1}/{len(all_forks)}] {repo_name} - Valid parent info", thread_id)
                        return detailed_repo
                    else:
                        self.logger.warning(f"[{i+1}/{len(all_forks)}] {repo_name} - Incomplete parent data", thread_id)
                        return None
                else:
                    self.logger.warning(f"[{i+1}/{len(all_forks)}] {repo_name} - No parent info (disconnected)", thread_id)
                    return None

            except Exception as e:
                self.logger.error(f"[{i+1}/{len(all_forks)}] {repo_name} - Error: {str(e)}", thread_id)
                return None

        # Use ThreadPoolExecutor for concurrent fetching
        max_detail_workers = min(3, self.max_workers)  # Lower concurrency for API calls
        with ThreadPoolExecutor(max_workers=max_detail_workers) as executor:
            # Submit all tasks
            future_to_repo = {
                executor.submit(fetch_details, (i, repo)): repo
                for i, repo in enumerate(all_forks)
            }

            # Collect results
            completed_count = 0
            for future in as_completed(future_to_repo):
                completed_count += 1
                try:
                    result = future.result()
                    if result is not None:
                        repos_with_parent_info.append(result)

                    # Show progress every 10 completed repos
                    if completed_count % 10 == 0 or completed_count == len(all_forks):
                        self.logger.info(f"Progress: {completed_count}/{len(all_forks)} repositories analyzed")

                except Exception as e:
                    repo = future_to_repo[future]
                    self.logger.error(f"Exception processing {repo['name']}: {str(e)}")

        processable_forks = len(repos_with_parent_info)
        failed_forks = len(all_forks) - processable_forks

        self.logger.info("Repository analysis summary:")
        self.logger.success(f"{processable_forks} repositories have valid parent information")
        if failed_forks > 0:
            self.logger.warning(f"{failed_forks} repositories failed (disconnected or missing parent information)")

        if not repos_with_parent_info:
            self.logger.warning("No repositories have valid parent information.")
            self.logger.warning("This might indicate disconnected forks or API permission issues.")

        return repos_with_parent_info

    def get_commits_info(self, repo_path: str, branch: str, since_commit: Optional[str] = None) -> List[Dict]:
        """Get commit information for reporting."""
        try:
            # Get commit log
            if since_commit:
                cmd = ['git', 'log', f'{since_commit}..HEAD', '--pretty=format:%H|%an|%ae|%ad|%s', '--date=iso']
            else:
                cmd = ['git', 'log', '--pretty=format:%H|%an|%ae|%ad|%s', '--date=iso', '-10']  # Last 10 commits

            result = self.run_git_command(cmd, repo_path)

            commits = []
            for line in result.stdout.strip().split('\n'):
                if line.strip():
                    parts = line.split('|')
                    if len(parts) >= 5:
                        commits.append({
                            'hash': parts[0],
                            'author_name': parts[1],
                            'author_email': parts[2],
                            'date': parts[3],
                            'message': '|'.join(parts[4:])  # Join back in case message had | characters
                        })

            return commits
        except Exception as e:
            thread_id = self.get_thread_id()
            self.logger.warning(f"Could not get commit info: {e}", thread_id)
            return []

    def get_default_branch(self, owner: str, repo: str) -> str:
        """Get the default branch of a repository."""
        self.rate_limiter.wait()

        url = f"{self.base_url}/repos/{owner}/{repo}"
        response = requests.get(url, headers=self.headers, timeout=30)
        response.raise_for_status()
        return response.json()['default_branch']

    def run_git_command(self, command: List[str], cwd: str) -> subprocess.CompletedProcess:
        """Run a git command and return the result."""
        thread_id = self.get_thread_id()
        try:
            self.logger.debug(f"Running git command: {' '.join(command)}", thread_id)
            result = subprocess.run(
                command,
                cwd=cwd,
                capture_output=True,
                text=True,
                check=True,
                timeout=300  # 5 minute timeout
            )
            return result
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Git command failed: {' '.join(command)}", thread_id)
            self.logger.error(f"Error: {e.stderr}", thread_id)
            raise
        except subprocess.TimeoutExpired:
            self.logger.error(f"Git command timed out: {' '.join(command)}", thread_id)
            raise

    def remove_ci_files(self, repo_path: str) -> List[str]:
        """Remove CI/CD configuration files from the repository."""
        if not self.remove_ci:
            thread_id = self.get_thread_id()
            self.logger.info(f"CI/CD file removal disabled (--no-remove-ci specified)", thread_id)
            return []

        removed_files = []
        repo_name = os.path.basename(repo_path)
        thread_id = self.get_thread_id()
        found_ci_files = []

        self.logger.info(f"🔍 Scanning for CI/CD configuration files to remove...", thread_id)

        # First, scan for existing CI files without removing them
        for pattern in self.ci_patterns:
            full_pattern = os.path.join(repo_path, pattern)

            # Handle directory patterns
            if pattern.endswith('/'):
                if os.path.isdir(full_pattern.rstrip('/')):
                    found_ci_files.append(f"{pattern.rstrip('/')} (directory)")

            # Handle specific file patterns
            else:
                if os.path.exists(full_pattern):
                    if os.path.isdir(full_pattern):
                        found_ci_files.append(f"{pattern} (directory)")
                    else:
                        found_ci_files.append(f"{pattern} (file)")

        if not found_ci_files:
            self.logger.success(f"No CI/CD configuration files found - repository is clean", thread_id)
            return []

        self.logger.info(f"📋 Found {len(found_ci_files)} CI/CD configuration items:", thread_id)
        for item in found_ci_files:
            self.logger.info(f"  - {item}", thread_id)

        self.logger.info(f"🗑️  Removing CI/CD configuration files...", thread_id)

        # Now remove the files
        for pattern in self.ci_patterns:
            full_pattern = os.path.join(repo_path, pattern)

            # Handle directory patterns
            if pattern.endswith('/'):
                if os.path.isdir(full_pattern.rstrip('/')):
                    try:
                        # List contents before removal for detailed logging
                        contents = []
                        for root, dirs, files in os.walk(full_pattern.rstrip('/')):
                            for file in files:
                                rel_path = os.path.relpath(os.path.join(root, file), repo_path)
                                contents.append(rel_path)

                        shutil.rmtree(full_pattern.rstrip('/'))
                        removed_files.append(pattern.rstrip('/'))
                        self.logger.success(f"Removed CI directory: {pattern.rstrip('/')}", thread_id)
                        if contents:
                            self.logger.info(f"  📁 Contained {len(contents)} files:", thread_id)
                            for file_path in contents:
                                self.logger.info(f"    🗑️  {file_path}", thread_id)
                        else:
                            self.logger.info(f"  📁 Directory was empty", thread_id)
                    except Exception as e:
                        self.logger.warning(f"Could not remove {pattern}: {e}", thread_id)

            # Handle specific file patterns
            else:
                if os.path.exists(full_pattern):
                    try:
                        if os.path.isdir(full_pattern):
                            # List contents for directories
                            contents = []
                            for root, dirs, files in os.walk(full_pattern):
                                for file in files:
                                    rel_path = os.path.relpath(os.path.join(root, file), repo_path)
                                    contents.append(rel_path)

                            shutil.rmtree(full_pattern)
                            removed_files.append(pattern)
                            self.logger.success(f"Removed CI directory: {pattern}", thread_id)
                            if contents:
                                self.logger.info(f"  📁 Contained {len(contents)} files:", thread_id)
                                for file_path in contents:
                                    self.logger.info(f"    🗑️  {file_path}", thread_id)
                            else:
                                self.logger.info(f"  📁 Directory was empty", thread_id)
                        else:
                            os.remove(full_pattern)
                            removed_files.append(pattern)
                            self.logger.success(f"Removed CI file: {pattern}", thread_id)
                            self.logger.info(f"  🗑️  File path: {os.path.relpath(full_pattern, repo_path)}", thread_id)
                    except Exception as e:
                        self.logger.warning(f"Could not remove {pattern}: {e}", thread_id)

        if removed_files:
            self.logger.success(f"🎯 Successfully removed {len(removed_files)} CI/CD configuration items", thread_id)
            self.logger.info(f"📝 Removed items: {', '.join(removed_files)}", thread_id)
        else:
            self.logger.warning(f"No CI/CD files were removed (may have been warnings above)", thread_id)

        return removed_files

    def commit_ci_removal(self, repo_path: str, removed_files: List[str]) -> bool:
        """Commit the removal of CI files if any were removed."""
        if not removed_files:
            return False

        thread_id = self.get_thread_id()
        self.logger.info(f"📝 Creating commit for CI/CD file removal...", thread_id)

        try:
            # Stage the removed files
            self.logger.info(f"📦 Staging {len(removed_files)} removed items for commit...", thread_id)
            for file_path in removed_files:
                self.run_git_command(['git', 'rm', '-r', '--ignore-unmatch', file_path], repo_path)

            # Check if there are changes to commit
            result = self.run_git_command(['git', 'status', '--porcelain'], repo_path)
            if not result.stdout.strip():
                self.logger.warning(f"No git changes detected - files may have already been committed", thread_id)
                return False

            # Commit the changes
            commit_message = f"Remove CI/CD configurations from fork\n\nThis commit removes CI/CD configuration files that were inherited from the upstream repository.\nThese files are not needed in personal forks and may cause unwanted CI/CD pipeline executions.\n\nRemoved {len(removed_files)} CI/CD configuration items:\n" + "\n".join(f"- {f}" for f in removed_files) + f"\n\n🤖 Automated cleanup by Fork Updater"

            self.run_git_command(['git', 'commit', '-m', commit_message], repo_path)
            self.logger.success(f"Successfully committed CI/CD file removal", thread_id)
            self.logger.info(f"📋 Commit includes removal of: {', '.join(removed_files)}", thread_id)
            return True

        except subprocess.CalledProcessError as e:
            self.logger.warning(f"Could not commit CI removal changes: {e}", thread_id)
            return False

    def _select_clone_url(self, repo: Dict, use_ssh: Optional[bool] = None) -> str:
        transport_ssh = self._use_ssh_default if use_ssh is None else use_ssh
        if transport_ssh and 'ssh_url' in repo and repo['ssh_url']:
            return repo['ssh_url']
        return repo['clone_url']

    def clone_or_update_repo(self, repo: Dict, base_dir: str, use_ssh: Optional[bool] = None) -> bool:
        """Clone repository if it doesn't exist locally, or navigate to existing repo."""
        repo_name = repo['name']
        repo_path = os.path.join(base_dir, repo_name)
        thread_id = self.get_thread_id()

        if not os.path.exists(repo_path):
            self.logger.info(f"Cloning {repo_name}...", thread_id)
            clone_url = self._select_clone_url(repo, use_ssh)
            self.run_git_command(['git', 'clone', clone_url], base_dir)
        else:
            self.logger.info(f"Repository {repo_name} already exists locally", thread_id)

        return True

    def setup_upstream(self, repo: Dict, repo_path: str, use_ssh: Optional[bool] = None) -> str:
        """Setup upstream remote and get default branch."""
        thread_id = self.get_thread_id()

        # Check if parent information is available
        if 'parent' not in repo or repo['parent'] is None:
            raise ValueError(f"Repository {repo['name']} does not have parent information available. This may be a disconnected fork.")

        parent = repo['parent']
        if 'clone_url' not in parent or 'owner' not in parent or 'name' not in parent:
            raise ValueError(f"Repository {repo['name']} has incomplete parent information.")

        # Select upstream URL
        transport_ssh = self._use_ssh_default if use_ssh is None else use_ssh
        if transport_ssh and 'ssh_url' in parent and parent['ssh_url']:
            upstream_url = parent['ssh_url']
        else:
            upstream_url = parent['clone_url']
        upstream_owner = parent['owner']['login']
        upstream_repo = parent['name']

        # Check if upstream remote exists
        try:
            result = self.run_git_command(['git', 'remote', 'get-url', 'upstream'], repo_path)
            self.logger.debug(f"Upstream already configured: {result.stdout.strip()}", thread_id)
        except subprocess.CalledProcessError:
            self.logger.info(f"Adding upstream remote...", thread_id)
            self.run_git_command(['git', 'remote', 'add', 'upstream', upstream_url], repo_path)

        # Get the default branch of the upstream repository
        default_branch = self.get_default_branch(upstream_owner, upstream_repo)
        self.logger.info(f"Upstream default branch: {default_branch}", thread_id)

        return default_branch

    def sync_fork(self, repo: Dict, repo_path: str) -> bool:
        """Sync the fork with upstream."""
        repo_name = repo['name']
        thread_id = self.get_thread_id()

        try:
            # Setup upstream remote and get default branch
            default_branch = self.setup_upstream(repo, repo_path)

            # Get current commit hash for tracking new commits
            pre_merge_result = self.run_git_command(['git', 'rev-parse', 'HEAD'], repo_path)
            pre_merge_commit = pre_merge_result.stdout.strip()

            # Fetch upstream changes
            self.logger.info(f"Fetching upstream changes...", thread_id)
            self.run_git_command(['git', 'fetch', 'upstream'], repo_path)

            # Checkout default branch
            self.logger.info(f"Checking out {default_branch}...", thread_id)
            self.run_git_command(['git', 'checkout', default_branch], repo_path)

            # Check if there are any local changes
            result = self.run_git_command(['git', 'status', '--porcelain'], repo_path)
            if result.stdout.strip():
                self.logger.warning(f"Local changes detected in {repo_name}. Stashing...", thread_id)
                self.run_git_command(['git', 'stash'], repo_path)

            # Merge upstream changes
            self.logger.info(f"Merging upstream/{default_branch}...", thread_id)
            self.run_git_command(['git', 'merge', f'upstream/{default_branch}'], repo_path)

            # Get new commits that were merged
            new_commits = self.get_commits_info(repo_path, default_branch, pre_merge_commit)

            # Remove CI/CD files if enabled
            removed_ci_files = self.remove_ci_files(repo_path)
            ci_commit_made = self.commit_ci_removal(repo_path, removed_ci_files)

            # Push changes to origin
            self.logger.info(f"Pushing changes to origin...", thread_id)
            try:
                self.run_git_command(['git', 'push', 'origin', default_branch], repo_path)
            except subprocess.CalledProcessError as e:
                if 'workflow' in e.stderr and 'refusing to allow' in e.stderr:
                    self.logger.warning(f"Cannot push workflow files (missing 'workflow' scope in token)", thread_id)
                    self.logger.warning(f"Repository {repo_name} updated locally but not pushed due to workflow restrictions", thread_id)
                    return False  # Workflow restricted
                else:
                    raise  # Re-raise other git errors

            # Store sync results for HTML report (thread-safe)
            parent = repo.get('parent', {})
            sync_info = {
                'repo_name': repo_name,
                'repo_url': repo.get('html_url', f"https://github.com/{self.username}/{repo_name}"),
                'parent_name': parent.get('full_name', 'Unknown') if parent else 'Unknown',
                'parent_url': parent.get('html_url', '') if parent else '',
                'default_branch': default_branch,
                'new_commits': new_commits,
                'ci_files_removed': removed_ci_files,
                'ci_commit_made': ci_commit_made,
                'sync_date': datetime.now().isoformat(),
                'status': 'success'
            }
            with self.sync_results_lock:
                self.sync_results.append(sync_info)

            success_message = f"Successfully synced {repo_name}"
            if ci_commit_made:
                success_message += " (CI files removed)"
            if new_commits:
                success_message += f" ({len(new_commits)} new commits)"
            self.logger.success(success_message, thread_id)
            return True

        except subprocess.CalledProcessError as e:
            # Store failed sync for HTML report (thread-safe)
            parent = repo.get('parent', {})
            sync_info = {
                'repo_name': repo_name,
                'repo_url': repo.get('html_url', f"https://github.com/{self.username}/{repo_name}"),
                'parent_name': parent.get('full_name', 'Unknown') if parent else 'Unknown',
                'parent_url': parent.get('html_url', '') if parent else '',
                'default_branch': default_branch if 'default_branch' in locals() else 'unknown',
                'new_commits': [],
                'ci_files_removed': [],
                'ci_commit_made': False,
                'sync_date': datetime.now().isoformat(),
                'status': 'failed',
                'error': str(e)
            }
            with self.sync_results_lock:
                self.sync_results.append(sync_info)
            self.logger.error(f"Failed to sync {repo_name}: {str(e)}", thread_id)
            return None  # Failed
        except Exception as e:
            # Store failed sync for HTML report (thread-safe)
            parent = repo.get('parent', {})
            sync_info = {
                'repo_name': repo_name,
                'repo_url': repo.get('html_url', f"https://github.com/{self.username}/{repo_name}"),
                'parent_name': parent.get('full_name', 'Unknown') if parent else 'Unknown',
                'parent_url': parent.get('html_url', '') if parent else '',
                'default_branch': default_branch if 'default_branch' in locals() else 'unknown',
                'new_commits': [],
                'ci_files_removed': [],
                'ci_commit_made': False,
                'sync_date': datetime.now().isoformat(),
                'status': 'failed',
                'error': str(e)
            }
            with self.sync_results_lock:
                self.sync_results.append(sync_info)
            self.logger.error(f"Unexpected error syncing {repo_name}: {str(e)}", thread_id)
            return None  # Failed

    def process_single_repository(self, repo_data: Tuple[Dict, str]) -> str:
        """Process a single repository. Returns 'success', 'workflow_restricted', or 'failed'."""
        repo, base_dir = repo_data
        repo_name = repo['name']
        repo_path = os.path.join(base_dir, repo_name)

        try:
            thread_id = self.get_thread_id()
            self.logger.info(f"🔄 Processing {repo_name}...", thread_id)

            # Clone or navigate to existing repository
            self.clone_or_update_repo(repo, base_dir)

            # Sync the fork
            sync_result = self.sync_fork(repo, repo_path)

            if sync_result is True:
                self.stats.increment_success()
                return 'success'
            elif sync_result is False:
                self.stats.increment_workflow_restricted()
                return 'workflow_restricted'
            else:
                self.stats.increment_failed()
                return 'failed'

        except Exception as e:
            thread_id = self.get_thread_id()
            self.logger.error(f"Failed to process {repo_name}: {str(e)}", thread_id)
            self.stats.increment_failed()
            return 'failed'

    def display_forks_preview(self, forked_repos: List[Dict]) -> None:
        """Display a preview of all forks that would be updated."""
        self.logger.info(f"\n📋 The following {len(forked_repos)} forked repositories will be updated:")
        print("=" * 80)

        for i, repo in enumerate(forked_repos, 1):
            repo_name = repo['name']
            parent = repo.get('parent', {})
            upstream_name = parent.get('full_name', 'Unknown') if parent else 'Unknown'

            print(f"{i:3d}. {repo_name}")
            print(f"     ↳ Upstream: {upstream_name}")

        print("=" * 80)

    def confirm_proceed(self) -> bool:
        """Ask user for confirmation before proceeding with updates."""
        while True:
            try:
                response = input("\n🔄 Do you want to proceed with updating these repositories? (y/N): ").strip().lower()
                if response in ['y', 'yes']:
                    return True
                elif response in ['n', 'no', '']:
                    return False
                else:
                    print("Please enter 'y' for yes or 'n' for no.")
            except KeyboardInterrupt:
                print("\n\n⚠️  Operation cancelled by user.")
                return False
            except EOFError:
                print("\n\n⚠️  Input error. Assuming 'no'.")
                return False

    def generate_html_report(self, output_dir: str = "./output") -> Optional[str]:
        """Generate HTML report of sync results."""
        if not self.sync_results:
            self.logger.warning("No sync results to report.")
            return None

        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)

        # Generate report data
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_data = self._prepare_report_data()

        # Generate HTML content
        html_content = self._generate_html_content(report_data)

        # Write HTML file
        html_filename = f"fork_sync_report_{self.username}_{timestamp}.html"
        html_filepath = os.path.join(output_dir, html_filename)

        with open(html_filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)

        # Also save JSON data
        json_filename = f"fork_sync_data_{self.username}_{timestamp}.json"
        json_filepath = os.path.join(output_dir, json_filename)

        with open(json_filepath, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)

        self.logger.success(f"HTML report generated: {html_filepath}")
        self.logger.info(f"JSON data saved: {json_filepath}")

        return html_filepath

    def _prepare_report_data(self) -> Dict:
        """Prepare data for the HTML report."""
        with self.sync_results_lock:
            sync_results_copy = self.sync_results.copy()

        successful_syncs = [r for r in sync_results_copy if r['status'] == 'success']
        failed_syncs = [r for r in sync_results_copy if r['status'] == 'failed']

        total_new_commits = sum(len(r['new_commits']) for r in successful_syncs)
        total_ci_removed = sum(len(r['ci_files_removed']) for r in successful_syncs)

        return {
            'generated_at': datetime.now().isoformat(),
            'username': self.username,
            'summary': {
                'total_repositories': len(sync_results_copy),
                'successful_syncs': len(successful_syncs),
                'failed_syncs': len(failed_syncs),
                'total_new_commits': total_new_commits,
                'total_ci_files_removed': total_ci_removed
            },
            'sync_results': sync_results_copy
        }

    def _generate_html_content(self, data: Dict) -> str:
        """Generate HTML content for the sync report."""
        # Use the same HTML template as the single-threaded version
        html_template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Fork Sync Report - {username}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
            background-color: #f6f8fa;
        }}

        .container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }}

        .header {{
            background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
            color: white;
            padding: 40px 0;
            text-align: center;
            margin-bottom: 30px;
            border-radius: 10px;
        }}

        .header h1 {{
            font-size: 2.5rem;
            margin-bottom: 10px;
        }}

        .header p {{
            font-size: 1.1rem;
            opacity: 0.9;
        }}

        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}

        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }}

        .stat-number {{
            font-size: 2rem;
            font-weight: bold;
            color: #28a745;
            display: block;
        }}

        .stat-label {{
            color: #666;
            font-size: 0.9rem;
            margin-top: 5px;
        }}

        .section {{
            background: white;
            margin-bottom: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            overflow: hidden;
        }}

        .section-header {{
            background: #f6f8fa;
            padding: 20px;
            border-bottom: 1px solid #e1e4e8;
        }}

        .section-header h2 {{
            color: #24292e;
            font-size: 1.5rem;
        }}

        .section-content {{
            padding: 20px;
        }}

        .repo-card {{
            border: 1px solid #e1e4e8;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
            transition: transform 0.2s, box-shadow 0.2s;
        }}

        .repo-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}

        .repo-card.success {{
            border-left: 4px solid #28a745;
        }}

        .repo-card.failed {{
            border-left: 4px solid #dc3545;
        }}

        .repo-header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 15px;
        }}

        .repo-title {{
            font-size: 1.2rem;
            font-weight: bold;
            color: #0366d6;
            text-decoration: none;
            margin-bottom: 5px;
        }}

        .repo-title:hover {{
            text-decoration: underline;
        }}

        .status-badge {{
            padding: 4px 12px;
            border-radius: 15px;
            font-size: 0.75rem;
            font-weight: bold;
            text-transform: uppercase;
        }}

        .status-success {{
            background-color: #d4edda;
            color: #155724;
        }}

        .status-failed {{
            background-color: #f8d7da;
            color: #721c24;
        }}

        .repo-info {{
            color: #586069;
            margin-bottom: 15px;
        }}

        .commits-section {{
            background-color: #f6f8fa;
            border: 1px solid #e1e4e8;
            border-radius: 5px;
            padding: 15px;
            margin-top: 15px;
        }}

        .commit-item {{
            padding: 10px 0;
            border-bottom: 1px solid #e1e4e8;
        }}

        .commit-item:last-child {{
            border-bottom: none;
        }}

        .commit-hash {{
            font-family: monospace;
            font-size: 0.9rem;
            color: #586069;
        }}

        .commit-message {{
            font-weight: bold;
            margin: 5px 0;
        }}

        .commit-author {{
            font-size: 0.9rem;
            color: #586069;
        }}

        .error-message {{
            background-color: #f8d7da;
            border: 1px solid #f5c6cb;
            border-radius: 5px;
            padding: 10px;
            margin-top: 10px;
            color: #721c24;
        }}

        .footer {{
            text-align: center;
            color: #586069;
            margin-top: 40px;
            padding: 20px;
            border-top: 1px solid #e1e4e8;
        }}

        @media (max-width: 768px) {{
            .container {{
                padding: 10px;
            }}

            .header h1 {{
                font-size: 2rem;
            }}

            .stats-grid {{
                grid-template-columns: repeat(2, 1fr);
            }}

            .repo-header {{
                flex-direction: column;
                align-items: flex-start;
                gap: 10px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔄 Fork Sync Report</h1>
            <p>Multi-threaded repository synchronization results for {username}</p>
            <p>Generated on {generation_date}</p>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <span class="stat-number">{total_repos}</span>
                <div class="stat-label">Total Repositories</div>
            </div>
            <div class="stat-card">
                <span class="stat-number">{successful_syncs}</span>
                <div class="stat-label">Successful Syncs</div>
            </div>
            <div class="stat-card">
                <span class="stat-number">{failed_syncs}</span>
                <div class="stat-label">Failed Syncs</div>
            </div>
            <div class="stat-card">
                <span class="stat-number">{total_commits}</span>
                <div class="stat-label">New Commits Synced</div>
            </div>
            <div class="stat-card">
                <span class="stat-number">{total_ci_removed}</span>
                <div class="stat-label">CI Files Removed</div>
            </div>
        </div>

        {sync_results_section}

        <div class="footer">
            <p>Generated by Multi-Threaded Fork Updater Tool</p>
            <p>Sync completed on {generation_date}</p>
        </div>
    </div>
</body>
</html>"""

        # Prepare sync results section
        sync_results_html = self._generate_sync_results_html(data['sync_results'])

        # Generate final HTML
        html_content = html_template.format(
            username=html.escape(data['username']),
            generation_date=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            total_repos=data['summary']['total_repositories'],
            successful_syncs=data['summary']['successful_syncs'],
            failed_syncs=data['summary']['failed_syncs'],
            total_commits=data['summary']['total_new_commits'],
            total_ci_removed=data['summary']['total_ci_files_removed'],
            sync_results_section=sync_results_html
        )

        return html_content

    def _generate_sync_results_html(self, sync_results: List[Dict]) -> str:
        """Generate HTML for sync results section."""
        if not sync_results:
            return '<div class="section"><div class="section-content"><p>No sync results available.</p></div></div>'

        successful_syncs = [r for r in sync_results if r['status'] == 'success']
        failed_syncs = [r for r in sync_results if r['status'] == 'failed']

        sections = []

        if successful_syncs:
            success_cards = []
            for result in successful_syncs:
                commits_html = ''
                if result['new_commits']:
                    commit_items = []
                    for commit in result['new_commits'][:5]:  # Show first 5 commits
                        commit_items.append(f"""
                        <div class="commit-item">
                            <div class="commit-hash">{html.escape(commit['hash'][:8])}</div>
                            <div class="commit-message">{html.escape(commit['message'])}</div>
                            <div class="commit-author">{html.escape(commit['author_name'])} - {commit['date']}</div>
                        </div>""")

                    if len(result['new_commits']) > 5:
                        commit_items.append(f'<div class="commit-item"><em>... and {len(result["new_commits"]) - 5} more commits</em></div>')

                    commits_html = f"""
                    <div class="commits-section">
                        <h4>📝 New Commits ({len(result['new_commits'])})</h4>
                        {''.join(commit_items)}
                    </div>"""

                ci_html = ''
                if result['ci_files_removed']:
                    ci_html = f"""
                    <div class="commits-section">
                        <h4>🗑️ CI Files Removed ({len(result['ci_files_removed'])})</h4>
                        <p>{', '.join(result['ci_files_removed'])}</p>
                    </div>"""

                success_cards.append(f"""
                <div class="repo-card success">
                    <div class="repo-header">
                        <div>
                            <a href="{result['repo_url']}" target="_blank" class="repo-title">{html.escape(result['repo_name'])}</a>
                            <div class="repo-info">
                                🍴 Forked from <a href="{result['parent_url']}" target="_blank">{html.escape(result['parent_name'])}</a><br>
                                📅 Synced on {result['sync_date'][:19].replace('T', ' ')}
                            </div>
                        </div>
                        <span class="status-badge status-success">Success</span>
                    </div>
                    {commits_html}
                    {ci_html}
                </div>""")

            sections.append(f"""
            <div class="section">
                <div class="section-header">
                    <h2>✅ Successfully Synced Repositories ({len(successful_syncs)})</h2>
                </div>
                <div class="section-content">
                    {''.join(success_cards)}
                </div>
            </div>""")

        if failed_syncs:
            failed_cards = []
            for result in failed_syncs:
                error_html = ''
                if 'error' in result:
                    error_html = f'<div class="error-message">Error: {html.escape(result["error"])}</div>'

                failed_cards.append(f"""
                <div class="repo-card failed">
                    <div class="repo-header">
                        <div>
                            <a href="{result['repo_url']}" target="_blank" class="repo-title">{html.escape(result['repo_name'])}</a>
                            <div class="repo-info">
                                🍴 Forked from <a href="{result['parent_url']}" target="_blank">{html.escape(result['parent_name'])}</a><br>
                                📅 Attempted on {result['sync_date'][:19].replace('T', ' ')}
                            </div>
                        </div>
                        <span class="status-badge status-failed">Failed</span>
                    </div>
                    {error_html}
                </div>""")

            sections.append(f"""
            <div class="section">
                <div class="section-header">
                    <h2>❌ Failed Sync Attempts ({len(failed_syncs)})</h2>
                </div>
                <div class="section-content">
                    {''.join(failed_cards)}
                </div>
            </div>""")

        return ''.join(sections)

    def update_all_forks(self, base_dir: str = "./repos", use_ssh: bool = False) -> None:
        """Update all forked repositories using multi-threading."""
        # Pre-flight hint for HTTPS if GH CLI / credential helper not configured
        if not use_ssh:
            try:
                import shutil, subprocess
                gh_path = shutil.which('gh')
                gh_ok = False
                if gh_path:
                    try:
                        subprocess.run(['gh', 'auth', 'status'], capture_output=True, text=True, timeout=5, check=True)
                        gh_ok = True
                    except Exception:
                        gh_ok = False
                if not gh_ok:
                    try:
                        result = subprocess.run(['git', 'config', '--get', 'credential.helper'], capture_output=True, text=True, timeout=5)
                        if result.returncode != 0 or not result.stdout.strip():
                            self.logger.info("💡 Tip: For HTTPS pushes, configure auth with 'gh auth login' and 'gh auth setup-git', or use --use-ssh")
                    except Exception:
                        self.logger.info("💡 Tip: For HTTPS pushes, configure auth with 'gh auth login' and 'gh auth setup-git', or use --use-ssh")
            except Exception:
                pass
        start_time = datetime.now()

        # Create base directory if it doesn't exist
        os.makedirs(base_dir, exist_ok=True)

        # Apply chosen transport for this run
        self._use_ssh_default = use_ssh

        # Get all forked repositories
        forked_repos = self.get_forked_repos()

        if not forked_repos:
            self.logger.warning("No forked repositories found.")
            return

        # Display preview and ask for confirmation
        self.display_forks_preview(forked_repos)
        if not self.confirm_proceed():
            self.logger.warning("⚠️  Update operation cancelled by user.")
            return

        self.logger.info(f"🚀 Starting multi-threaded processing with {self.max_workers} workers...")
        self.logger.info(f"📁 Repository directory: {base_dir}")

        # Prepare repository data for processing
        repo_data_list = [(repo, base_dir) for repo in forked_repos]

        # Process repositories concurrently
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_repo = {
                executor.submit(self.process_single_repository, repo_data): repo_data[0]['name']
                for repo_data in repo_data_list
            }

            # Process completed tasks
            completed = 0
            for future in as_completed(future_to_repo):
                completed += 1
                repo_name = future_to_repo[future]

                try:
                    result = future.result()
                    # Statistics are already updated in process_single_repository

                    # Print progress every 5 completed repos or at the end
                    if completed % 5 == 0 or completed == len(forked_repos):
                        current_stats = self.stats.get_stats()
                        self.logger.info(f"📊 Progress: {completed}/{len(forked_repos)} completed (✅{current_stats['successful']} ⚠️{current_stats['workflow_restricted']} ❌{current_stats['failed']})")

                except Exception as e:
                    self.logger.error(f"Exception processing {repo_name}: {str(e)}")
                    self.stats.increment_failed()

        # Final statistics
        end_time = datetime.now()
        duration = end_time - start_time
        final_stats = self.stats.get_stats()

        self.logger.success(f"🎉 Multi-threaded sync completed in {duration}!")
        self.logger.success(f"Successfully synced: {final_stats['successful']} repositories")
        if final_stats['workflow_restricted'] > 0:
            self.logger.warning(f"Workflow-restricted: {final_stats['workflow_restricted']} repositories (updated locally, not pushed)")
        if final_stats['failed'] > 0:
            self.logger.error(f"Failed to sync: {final_stats['failed']} repositories")

        if final_stats['workflow_restricted'] > 0:
            self.logger.info("💡 To fix workflow restrictions, add 'workflow' scope to your GitHub token:")
            self.logger.info("   https://github.com/settings/tokens")

        # Performance summary
        total_repos = len(forked_repos)
        repos_per_minute = (total_repos / duration.total_seconds()) * 60 if duration.total_seconds() > 0 else 0
        self.logger.info(f"⚡ Performance: {repos_per_minute:.1f} repositories per minute")

        # Generate HTML report
        if self.sync_results:
            try:
                html_report_path = self.generate_html_report()
                if html_report_path:
                    self.logger.info(f"🌐 Open the HTML report to view detailed sync results:")
                    self.logger.info(f"   {html_report_path}")
            except Exception as e:
                self.logger.warning(f"Could not generate HTML report: {e}")

def main():
    """Main function to run the multi-threaded fork updater."""
    import argparse

    # Set up command line argument parsing
    parser = argparse.ArgumentParser(
        description="Update all forked repositories with their upstream master/main branches using multi-threading",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python github_forks_updater_mt.py                              # Uses default ./repos directory, 5 workers
  python github_forks_updater_mt.py -d ~/Projects/forks         # Custom directory
  python github_forks_updater_mt.py --workers 8                 # Custom worker count
  python github_forks_updater_mt.py -d ./forks --workers 3      # Custom directory and workers

Environment Variables:
  GITHUB_TOKEN    - Your GitHub personal access token (required)
  GITHUB_USERNAME - Your GitHub username (required)
        """
    )

    parser.add_argument(
        '-d', '--repos-dir',
        type=str,
        default='./repos',
        help='Directory where repositories will be cloned/managed (default: ./repos)'
    )

    parser.add_argument(
        '-w', '--workers',
        type=int,
        default=5,
        help='Number of concurrent worker threads (default: 5, max: 10)'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose logging (debug messages)'
    )

    parser.add_argument(
        '--no-color',
        action='store_true',
        help='Disable colored output'
    )

    parser.add_argument(
        '--no-remove-ci',
        action='store_true',
        help='Keep CI/CD configuration files (by default they are removed from forks)'
    )

    parser.add_argument(
        '--version',
        action='version',
        version='Multi-Threaded Fork Updater 1.0'
    )

    args = parser.parse_args()

    # Load configuration from config.json if available
    config = {}
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.json')

    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            print(f"📋 Loaded configuration from {config_path}")
        except Exception as e:
            print(f"⚠️  Warning: Could not load config.json: {e}")

    # Get GitHub credentials (try config.json first, then environment variables)
    if config:
        github_token_env = config.get('github_token_env', 'GITHUB_TOKEN')
        github_username_env = config.get('github_username_env', 'GITHUB_USERNAME')
        GITHUB_TOKEN = os.getenv(github_token_env)
        GITHUB_USERNAME = os.getenv(github_username_env)

        # Get max workers from config if available
        max_workers_config = config.get('settings', {}).get('max_concurrent_operations', args.workers)
        if args.workers == 5:  # If user didn't specify workers, use config default
            args.workers = max_workers_config
    else:
        GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')
        GITHUB_USERNAME = os.getenv('GITHUB_USERNAME')

    if not GITHUB_TOKEN:
        print("❌ Please set the GitHub token environment variable")
        if config:
            token_env = config.get('github_token_env', 'GITHUB_TOKEN')
            print(f"Set environment variable: {token_env}")
        else:
            print("Set environment variable: GITHUB_TOKEN")
        print("Create a personal access token at: https://github.com/settings/tokens")
        print("Token needs 'repo' and 'workflow' permissions")
        return

    if not GITHUB_USERNAME:
        print("❌ Please set the GitHub username environment variable")
        if config:
            username_env = config.get('github_username_env', 'GITHUB_USERNAME')
            print(f"Set environment variable: {username_env}")
        else:
            print("Set environment variable: GITHUB_USERNAME")
        return

    # Validate and limit worker count
    if args.workers < 1:
        args.workers = 1
    elif args.workers > 10:
        print("⚠️  Warning: Limiting workers to 10 to respect GitHub API limits")
        args.workers = 10

    # Get logging configuration from config.json or command line
    verbose_logging = args.verbose
    colored_output = not args.no_color

    if config and 'settings' in config:
        # Override with config values if not specified via command line
        if not args.verbose:
            verbose_logging = config['settings'].get('verbose_logging', False)
        if not args.no_color:
            colored_output = config['settings'].get('enable_colored_output', True)

    # Get the repository directory from command line argument or config
    if args.repos_dir == './repos' and config and 'default_repos_dir' in config:
        # Use config default if user didn't specify a custom directory
        REPOS_DIR = os.path.expanduser(config['default_repos_dir'])
    else:
        REPOS_DIR = os.path.expanduser(args.repos_dir)  # Expand ~ to home directory

    print(f"📁 Using repository directory: {REPOS_DIR}")
    print(f"⚡ Using {args.workers} concurrent workers")
    if verbose_logging:
        print(f"🔍 Verbose logging enabled")
    if not colored_output:
        print(f"🎨 Colored output disabled")

    try:
        # Determine if CI removal should be enabled (default: True, unless --no-remove-ci is specified)
        remove_ci = not args.no_remove_ci

        updater = MultiThreadedForkUpdater(
            GITHUB_TOKEN,
            GITHUB_USERNAME,
            max_workers=args.workers,
            verbose=verbose_logging,
            colored=colored_output,
            remove_ci=remove_ci
        )
        updater.update_all_forks(REPOS_DIR)
    except requests.exceptions.RequestException as e:
        print(f"❌ GitHub API error: {str(e)}")
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")

if __name__ == "__main__":
    main()
