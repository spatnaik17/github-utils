#!/usr/bin/env python3
"""
GitHub Fork Downloader
Downloads all forked repositories that are missing locally to a specified directory.

Requirements:
- pip install PyGithub
- git must be installed and configured
- GitHub personal access token with repo permissions

Features:
- Scans local directory for existing repositories
- Fetches all forked repositories from GitHub
- Identifies missing repositories
- Clones missing forks to local directory
- Progress tracking and reporting
- Supports different clone methods (HTTPS/SSH)
"""

import os
import subprocess
import argparse
from typing import List, Dict, Optional, Set
from datetime import datetime
from github import Github
from pathlib import Path
import json


class GitHubForkDownloader:
    """Downloads missing forked repositories from GitHub."""

    def __init__(self, github_token: str, username: str):
        """
        Initialize the fork downloader.

        Args:
            github_token: GitHub personal access token
            username: GitHub username
        """
        self._token = github_token
        self.github = Github(github_token)
        self.username = username
        self.user = self.github.get_user()

    def get_local_repositories(self, repos_dir: str) -> Set[str]:
        """
        Get list of repository names that exist locally.

        Args:
            repos_dir: Directory containing local repositories

        Returns:
            Set of repository names found locally
        """
        repos_path = Path(repos_dir)
        local_repos = set()

        if not repos_path.exists():
            print(f"📁 Directory {repos_dir} does not exist, will be created.")
            return local_repos

        print(f"🔍 Scanning local directory: {repos_dir}")

        for item in repos_path.iterdir():
            if item.is_dir() and not item.name.startswith('.'):
                # Check if it's a git repository
                if (item / '.git').exists():
                    local_repos.add(item.name)
                    print(f"   ✅ Found local repo: {item.name}")
                else:
                    print(f"   ⚠️  Directory not a git repo: {item.name}")

        print(f"📊 Found {len(local_repos)} local repositories")
        return local_repos

    def get_github_forks(self) -> List[Dict]:
        """
        Get list of all forked repositories from GitHub.

        Returns:
            List of fork repository information
        """
        print(f"🌐 Fetching forked repositories for user: {self.username}")

        forks = []
        for repo in self.user.get_repos():
            if repo.fork:
                fork_info = {
                    'name': repo.name,
                    'full_name': repo.full_name,
                    'clone_url_https': repo.clone_url,
                    'clone_url_ssh': repo.ssh_url,
                    'description': repo.description or 'No description',
                    'language': repo.language or 'Unknown',
                    'stars': repo.stargazers_count,
                    'forks': repo.forks_count,
                    'size_kb': repo.size,
                    'updated_at': repo.updated_at.isoformat(),
                    'created_at': repo.created_at.isoformat(),
                    'default_branch': repo.default_branch,
                    'is_private': repo.private,
                    'is_archived': repo.archived,
                }

                # Get parent repository information
                if repo.parent:
                    fork_info['parent'] = {
                        'name': repo.parent.name,
                        'full_name': repo.parent.full_name,
                        'owner': repo.parent.owner.login,
                        'url': repo.parent.html_url
                    }

                forks.append(fork_info)

        print(f"📊 Found {len(forks)} forked repositories on GitHub")
        return forks

    def identify_missing_forks(self, local_repos: Set[str], github_forks: List[Dict]) -> List[Dict]:
        """
        Identify forks that exist on GitHub but not locally.

        Args:
            local_repos: Set of local repository names
            github_forks: List of GitHub fork information

        Returns:
            List of missing fork information
        """
        missing_forks = []

        for fork in github_forks:
            if fork['name'] not in local_repos:
                missing_forks.append(fork)

        print(f"📊 Identified {len(missing_forks)} missing repositories")

        if missing_forks:
            print("\n📝 Missing repositories:")
            for fork in missing_forks:
                parent_info = f" (forked from {fork['parent']['full_name']})" if 'parent' in fork else ""
                print(f"   • {fork['name']}{parent_info}")
                print(f"     Language: {fork['language']}, Stars: {fork['stars']}")

        return missing_forks

    def clone_repository(self, fork: Dict, repos_dir: str, use_ssh: bool = False) -> bool:
        """
        Clone a single repository.

        Args:
            fork: Fork repository information
            repos_dir: Directory to clone into
            use_ssh: Whether to use SSH instead of HTTPS

        Returns:
            True if clone was successful, False otherwise
        """
        repo_path = Path(repos_dir) / fork['name']

        if use_ssh:
            clone_url = fork['clone_url_ssh']
            display_url = clone_url
        else:
            # Use plain HTTPS URL and rely on credential helper / GH CLI
            clone_url = fork['clone_url_https']
            display_url = clone_url

        print(f"📥 Cloning {fork['name']}...")
        print(f"   URL: {display_url}")

        try:
            # Ensure parent directory exists
            os.makedirs(repos_dir, exist_ok=True)

            # Clone the repository
            result = subprocess.run(
                ['git', 'clone', clone_url, str(repo_path)],
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )

            if result.returncode == 0:
                print(f"   ✅ Successfully cloned {fork['name']}")

                # Try to set up upstream remote if we have parent info
                if 'parent' in fork:
                    self._setup_upstream_remote(fork, repo_path, use_ssh)

                return True
            else:
                print(f"   ❌ Failed to clone {fork['name']}")
                print(f"   Error: {result.stderr}")
                return False

        except subprocess.TimeoutExpired:
            print(f"   ⏰ Timeout cloning {fork['name']} (exceeded 5 minutes)")
            return False
        except Exception as e:
            print(f"   ❌ Error cloning {fork['name']}: {e}")
            return False

    def _setup_upstream_remote(self, fork: Dict, repo_path: Path, use_ssh: bool = False):
        """Set up upstream remote for the forked repository."""
        try:
            parent = fork['parent']

            # Construct upstream URL
            if use_ssh:
                upstream_url = f"git@github.com:{parent['full_name']}.git"
            else:
                upstream_url = f"https://github.com/{parent['full_name']}.git"

            # Add upstream remote
            subprocess.run(
                ['git', 'remote', 'add', 'upstream', upstream_url],
                cwd=repo_path,
                capture_output=True,
                timeout=30
            )
            print(f"   🔗 Added upstream remote: {parent['full_name']}")

        except Exception as e:
            print(f"   ⚠️  Could not set up upstream remote: {e}")

    def download_missing_forks(self, repos_dir: str = "./repos", use_ssh: bool = False,
                              output_dir: str = "./output", dry_run: bool = False) -> Dict:
        """
        Main function to download missing forked repositories.

        Args:
            repos_dir: Directory containing/to contain local repositories
            use_ssh: Whether to use SSH for cloning
            output_dir: Directory to save report
            dry_run: If True, only show what would be downloaded without actually cloning

        Returns:
            Dictionary with download results
        """
        print("=" * 60)
        print("GITHUB FORK DOWNLOADER")
        print("=" * 60)
        print(f"User: {self.username}")
        print(f"Local directory: {repos_dir}")
        print(f"Clone method: {'SSH' if use_ssh else 'HTTPS'}")
        print(f"Dry run: {'Yes' if dry_run else 'No'}")
        print("=" * 60)

        # Get local repositories
        local_repos = self.get_local_repositories(repos_dir)

        # Get GitHub forks
        github_forks = self.get_github_forks()

        # Identify missing forks
        missing_forks = self.identify_missing_forks(local_repos, github_forks)

        if not missing_forks:
            print("\n🎉 All forked repositories are already present locally!")
            return {
                'total_forks': len(github_forks),
                'local_repos': len(local_repos),
                'missing_forks': 0,
                'downloaded': 0,
                'failed': 0,
                'repositories': []
            }

        if dry_run:
            print(f"\n🔍 DRY RUN: Would download {len(missing_forks)} repositories")
            return {
                'total_forks': len(github_forks),
                'local_repos': len(local_repos),
                'missing_forks': len(missing_forks),
                'downloaded': 0,
                'failed': 0,
                'repositories': missing_forks,
                'dry_run': True
            }

        # Download missing forks
        print(f"\n📥 Starting download of {len(missing_forks)} repositories...")
        print("-" * 60)

        downloaded = 0
        failed = 0
        download_results = []

        for i, fork in enumerate(missing_forks, 1):
            print(f"\n[{i}/{len(missing_forks)}] Processing {fork['name']}")

            success = self.clone_repository(fork, repos_dir, use_ssh)

            result = {
                **fork,
                'download_success': success,
                'download_time': datetime.now().isoformat()
            }
            download_results.append(result)

            if success:
                downloaded += 1
            else:
                failed += 1

            # Brief pause between clones to be respectful
            if i < len(missing_forks):
                import time
                time.sleep(1)

        # Print summary
        print("\n" + "=" * 60)
        print("DOWNLOAD SUMMARY")
        print("=" * 60)
        print(f"Total forks on GitHub: {len(github_forks)}")
        print(f"Local repositories found: {len(local_repos)}")
        print(f"Missing repositories identified: {len(missing_forks)}")
        print(f"Successfully downloaded: {downloaded}")
        print(f"Failed downloads: {failed}")
        print(f"Success rate: {(downloaded / len(missing_forks) * 100):.1f}%" if missing_forks else "N/A")

        # Save detailed report
        results = {
            'generated_at': datetime.now().isoformat(),
            'user': self.username,
            'repos_directory': repos_dir,
            'clone_method': 'SSH' if use_ssh else 'HTTPS',
            'total_forks': len(github_forks),
            'local_repos': len(local_repos),
            'missing_forks': len(missing_forks),
            'downloaded': downloaded,
            'failed': failed,
            'repositories': download_results
        }

        self._save_report(results, output_dir)
        return results

    def _save_report(self, results: Dict, output_dir: str):
        """Save download results to JSON file."""
        os.makedirs(output_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(output_dir, f"fork_download_report_{timestamp}.json")

        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)

        print(f"\n📄 Detailed report saved to: {filename}")


def get_github_token():
    """Get GitHub token from environment or gh CLI."""
    token = os.getenv('GITHUB_TOKEN')
    if token:
        return token

    try:
        import subprocess
        result = subprocess.run(['gh', 'auth', 'token'],
                              capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except:
        return None


def download_missing_forks(repos_dir: str = "./repos", use_ssh: bool = False,
                          output_dir: str = "./output", dry_run: bool = False):
    """
    Main function to download missing forked repositories.

    Args:
        repos_dir: Directory containing/to contain local repositories
        use_ssh: Whether to use SSH for cloning
        output_dir: Directory to save report
        dry_run: If True, only show what would be downloaded
    """
    # Get credentials
    token = get_github_token()
    if not token:
        print("❌ Error: GitHub token required. Set GITHUB_TOKEN or use 'gh auth login'")
        return

    username = os.getenv('GITHUB_USERNAME')
    if not username:
        print("❌ Error: GITHUB_USERNAME environment variable required")
        return

    # Initialize downloader
    downloader = GitHubForkDownloader(token, username)

    # Run download
    results = downloader.download_missing_forks(repos_dir, use_ssh, output_dir, dry_run)
    return results


def main():
    """Main entry point for the fork downloader."""
    parser = argparse.ArgumentParser(
        description="GitHub Fork Downloader",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python github_fork_downloader.py
  python github_fork_downloader.py --repos-dir ~/forks
  python github_fork_downloader.py --use-ssh --output-dir ~/reports
  python github_fork_downloader.py --dry-run

Environment Variables:
  GITHUB_TOKEN    - Your GitHub personal access token (required)
  GITHUB_USERNAME - Your GitHub username (required)
        """
    )

    parser.add_argument("--repos-dir", default="./repos",
                       help="Directory containing/to contain local repositories (default: ./repos)")
    parser.add_argument("--use-ssh", action="store_true",
                       help="Use SSH for cloning instead of HTTPS")
    parser.add_argument("--output-dir", default="./output",
                       help="Output directory for reports (default: ./output)")
    parser.add_argument("--dry-run", action="store_true",
                       help="Show what would be downloaded without actually cloning")

    args = parser.parse_args()

    # Run download
    download_missing_forks(args.repos_dir, args.use_ssh, args.output_dir, args.dry_run)


if __name__ == "__main__":
    main()
