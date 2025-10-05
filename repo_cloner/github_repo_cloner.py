#!/usr/bin/env python3
"""
GitHub Repository Cloner
Lists all your GitHub repositories, checks which ones exist locally, and clones missing ones.

Requirements:
- pip install PyGithub
- git must be installed and configured
- GitHub personal access token with repo permissions

Features:
- Lists all your repositories (owned and forked)
- Scans local directory for existing repositories
- Identifies missing repositories
- Clones missing repositories to local directory
- Supports both HTTPS and SSH cloning
- Progress tracking and reporting
- Filters by repository type (owned, forked, all)
"""

import os
import subprocess
import argparse
from typing import List, Dict, Optional, Set
from datetime import datetime
from github import Github
from pathlib import Path
import json


class GitHubRepoCloner:
    """Clones missing GitHub repositories to a local directory."""

    def __init__(self, github_token: str, username: str):
        """
        Initialize the repository cloner.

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

    def get_github_repositories(self, repo_type: str = "all") -> List[Dict]:
        """
        Get list of all repositories from GitHub.

        Args:
            repo_type: Type of repositories to get ("owned", "forked", "all")

        Returns:
            List of repository information
        """
        print(f"🌐 Fetching repositories for user: {self.username}")
        print(f"📋 Repository type filter: {repo_type}")

        repositories = []
        for repo in self.user.get_repos():
            # Filter by repository type
            if repo_type == "owned" and repo.fork:
                continue
            elif repo_type == "forked" and not repo.fork:
                continue

            repo_info = {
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
                'is_fork': repo.fork,
            }

            # Get parent repository information for forks
            if repo.fork and repo.parent:
                repo_info['parent'] = {
                    'name': repo.parent.name,
                    'full_name': repo.parent.full_name,
                    'owner': repo.parent.owner.login,
                    'url': repo.parent.html_url
                }

            repositories.append(repo_info)

        print(f"📊 Found {len(repositories)} repositories on GitHub")
        return repositories

    def identify_missing_repositories(self, local_repos: Set[str], github_repos: List[Dict]) -> List[Dict]:
        """
        Identify repositories that exist on GitHub but not locally.

        Args:
            local_repos: Set of local repository names
            github_repos: List of GitHub repository information

        Returns:
            List of missing repository information
        """
        missing_repos = []

        for repo in github_repos:
            if repo['name'] not in local_repos:
                missing_repos.append(repo)

        print(f"📊 Identified {len(missing_repos)} missing repositories")

        if missing_repos:
            print("\n📝 Missing repositories:")
            for repo in missing_repos:
                repo_type = "Fork" if repo['is_fork'] else "Owned"
                privacy = "Private" if repo['is_private'] else "Public"
                archived = " (Archived)" if repo['is_archived'] else ""
                parent_info = f" (forked from {repo['parent']['full_name']})" if repo.get('parent') else ""

                print(f"   • {repo['name']} - {repo_type}, {privacy}{archived}{parent_info}")
                print(f"     Language: {repo['language']}, Stars: {repo['stars']}, Size: {repo['size_kb']} KB")

        return missing_repos

    def clone_repository(self, repo: Dict, repos_dir: str, use_ssh: bool = False) -> bool:
        """
        Clone a single repository.

        Args:
            repo: Repository information
            repos_dir: Directory to clone into
            use_ssh: Whether to use SSH instead of HTTPS

        Returns:
            True if clone was successful, False otherwise
        """
        repo_path = Path(repos_dir) / repo['name']

        if use_ssh:
            clone_url = repo['clone_url_ssh']
            display_url = clone_url
        else:
            # Use plain HTTPS URL and rely on credential helper / GH CLI
            clone_url = repo['clone_url_https']
            display_url = clone_url

        print(f"📥 Cloning {repo['name']}...")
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
                print(f"   ✅ Successfully cloned {repo['name']}")

                # Try to set up upstream remote for forks
                if repo.get('parent'):
                    self._setup_upstream_remote(repo, repo_path, use_ssh)

                return True
            else:
                print(f"   ❌ Failed to clone {repo['name']}")
                print(f"   Error: {result.stderr}")
                return False

        except subprocess.TimeoutExpired:
            print(f"   ⏰ Timeout cloning {repo['name']} (exceeded 5 minutes)")
            return False
        except Exception as e:
            print(f"   ❌ Error cloning {repo['name']}: {e}")
            return False

    def _setup_upstream_remote(self, repo: Dict, repo_path: Path, use_ssh: bool = False):
        """Set up upstream remote for forked repositories."""
        try:
            parent = repo['parent']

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

    def clone_missing_repositories(self, repos_dir: str = "./repos", repo_type: str = "all",
                                 use_ssh: bool = False, output_dir: str = "./output",
                                 dry_run: bool = False) -> Dict:
        """
        Main function to clone missing repositories.

        Args:
            repos_dir: Directory containing/to contain local repositories
            repo_type: Type of repositories to process ("owned", "forked", "all")
            use_ssh: Whether to use SSH for cloning
            output_dir: Directory to save report
            dry_run: If True, only show what would be cloned without actually cloning

        Returns:
            Dictionary with cloning results
        """
        print("=" * 60)
        print("GITHUB REPOSITORY CLONER")
        print("=" * 60)
        print(f"User: {self.username}")
        print(f"Local directory: {repos_dir}")
        print(f"Repository type: {repo_type}")
        print(f"Clone method: {'SSH' if use_ssh else 'HTTPS'}")
        print(f"Dry run: {'Yes' if dry_run else 'No'}")
        print("=" * 60)

        # Get local repositories
        local_repos = self.get_local_repositories(repos_dir)

        # Get GitHub repositories
        github_repos = self.get_github_repositories(repo_type)

        # Identify missing repositories
        missing_repos = self.identify_missing_repositories(local_repos, github_repos)

        if not missing_repos:
            print("\n🎉 All repositories are already present locally!")
            return {
                'total_repos': len(github_repos),
                'local_repos': len(local_repos),
                'missing_repos': 0,
                'cloned': 0,
                'failed': 0,
                'repositories': []
            }

        if dry_run:
            print(f"\n🔍 DRY RUN: Would clone {len(missing_repos)} repositories")
            return {
                'total_repos': len(github_repos),
                'local_repos': len(local_repos),
                'missing_repos': len(missing_repos),
                'cloned': 0,
                'failed': 0,
                'repositories': missing_repos,
                'dry_run': True
            }

        # Clone missing repositories
        print(f"\n📥 Starting cloning of {len(missing_repos)} repositories...")
        print("-" * 60)

        cloned = 0
        failed = 0
        clone_results = []

        for i, repo in enumerate(missing_repos, 1):
            print(f"\n[{i}/{len(missing_repos)}] Processing {repo['name']}")

            success = self.clone_repository(repo, repos_dir, use_ssh)

            result = {
                **repo,
                'clone_success': success,
                'clone_time': datetime.now().isoformat()
            }
            clone_results.append(result)

            if success:
                cloned += 1
            else:
                failed += 1

            # Brief pause between clones to be respectful
            if i < len(missing_repos):
                import time
                time.sleep(1)

        # Print summary
        print("\n" + "=" * 60)
        print("CLONING SUMMARY")
        print("=" * 60)
        print(f"Total repositories on GitHub: {len(github_repos)}")
        print(f"Local repositories found: {len(local_repos)}")
        print(f"Missing repositories identified: {len(missing_repos)}")
        print(f"Successfully cloned: {cloned}")
        print(f"Failed clones: {failed}")
        print(f"Success rate: {(cloned / len(missing_repos) * 100):.1f}%" if missing_repos else "N/A")

        # Save detailed report
        results = {
            'generated_at': datetime.now().isoformat(),
            'user': self.username,
            'repos_directory': repos_dir,
            'repo_type': repo_type,
            'clone_method': 'SSH' if use_ssh else 'HTTPS',
            'total_repos': len(github_repos),
            'local_repos': len(local_repos),
            'missing_repos': len(missing_repos),
            'cloned': cloned,
            'failed': failed,
            'repositories': clone_results
        }

        self._save_report(results, output_dir)
        return results

    def _save_report(self, results: Dict, output_dir: str):
        """Save cloning results to JSON file."""
        os.makedirs(output_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(output_dir, f"repo_clone_report_{timestamp}.json")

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


def clone_missing_repositories(repos_dir: str = "./repos", repo_type: str = "all",
                             use_ssh: bool = False, output_dir: str = "./output",
                             dry_run: bool = False):
    """
    Main function to clone missing repositories.

    Args:
        repos_dir: Directory containing/to contain local repositories
        repo_type: Type of repositories to process ("owned", "forked", "all")
        use_ssh: Whether to use SSH for cloning
        output_dir: Directory to save report
        dry_run: If True, only show what would be cloned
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

    # Initialize cloner
    cloner = GitHubRepoCloner(token, username)

    # Run cloning
    results = cloner.clone_missing_repositories(repos_dir, repo_type, use_ssh, output_dir, dry_run)
    return results


def main():
    """Main entry point for the repository cloner."""
    parser = argparse.ArgumentParser(
        description="GitHub Repository Cloner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python github_repo_cloner.py
  python github_repo_cloner.py --repos-dir ~/projects
  python github_repo_cloner.py --repo-type owned --use-ssh
  python github_repo_cloner.py --repo-type forked --output-dir ~/reports
  python github_repo_cloner.py --dry-run

Environment Variables:
  GITHUB_TOKEN    - Your GitHub personal access token (required)
  GITHUB_USERNAME - Your GitHub username (required)
        """
    )

    parser.add_argument("--repos-dir", default="./repos",
                       help="Directory containing/to contain local repositories (default: ./repos)")
    parser.add_argument("--repo-type", choices=['owned', 'forked', 'all'], default='all',
                       help="Type of repositories to process (default: all)")
    parser.add_argument("--use-ssh", action="store_true",
                       help="Use SSH for cloning instead of HTTPS")
    parser.add_argument("--output-dir", default="./output",
                       help="Output directory for reports (default: ./output)")
    parser.add_argument("--dry-run", action="store_true",
                       help="Show what would be cloned without actually cloning")

    args = parser.parse_args()

    # Run cloning
    clone_missing_repositories(args.repos_dir, args.repo_type, args.use_ssh, args.output_dir, args.dry_run)


if __name__ == "__main__":
    main()
