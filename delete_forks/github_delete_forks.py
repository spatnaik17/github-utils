#!/usr/bin/env python3
"""
GitHub Forked Repositories Deleter
Delete forked repositories with comprehensive safety checks.

⚠️  CAUTION: This tool permanently deletes repositories!
This tool ONLY deletes FORKED repositories to prevent accidental deletion of owned repos.

Requirements:
- pip install PyGithub
- GitHub personal access token with delete_repo permission

Features:
- Delete single or multiple forked repositories
- Comprehensive safety checks (only forks, never owned repos)
- Multiple confirmation prompts for batch deletions
- Dry-run mode to preview deletions
- Detailed deletion reports
- JSON export of deleted repositories
"""

import os
import json
import argparse
import sys
from typing import Dict, List, Optional, Any, Set
from datetime import datetime
from github import Github, GithubException
from pathlib import Path


class GitHubForksDeleter:
    """GitHub forked repositories deleter with safety checks."""

    def __init__(self, github_token: str, username: str):
        """
        Initialize the forks deleter.

        Args:
            github_token: GitHub personal access token with delete_repo permission
            username: GitHub username
        """
        self.token = github_token
        self.username = username
        self.github = Github(github_token)
        self.user = self.github.get_user()

    def get_all_forked_repos(self) -> Dict[str, Any]:
        """
        Get all forked repositories.

        Returns:
            Dictionary mapping repo names to repo objects and info
        """
        print("🔍 Fetching all forked repositories...")
        forked_repos = {}

        for repo in self.user.get_repos():
            if repo.fork:
                forked_repos[repo.name] = {
                    'repo': repo,
                    'full_name': repo.full_name,
                    'description': repo.description or 'No description',
                    'url': repo.html_url,
                    'parent': repo.parent.full_name if repo.parent else 'Unknown',
                    'is_private': repo.private,
                    'stars': repo.stargazers_count,
                    'forks': repo.forks_count,
                    'size_kb': repo.size,
                    'created_at': repo.created_at.isoformat(),
                    'updated_at': repo.updated_at.isoformat()
                }
                print(f"  🍴 Found: {repo.full_name} (from {forked_repos[repo.name]['parent']})")

        print(f"🍴 Total forked repositories found: {len(forked_repos)}")
        return forked_repos

    def verify_is_fork(self, repo_name: str, all_forks: Dict[str, Any]) -> bool:
        """
        Verify that a repository is actually a fork.

        Args:
            repo_name: Repository name
            all_forks: Dictionary of all forked repositories

        Returns:
            True if verified as fork, False otherwise
        """
        # Check in our fetched forks list
        if repo_name in all_forks:
            return True

        # Double-check by fetching the repo directly
        try:
            full_name = f"{self.username}/{repo_name}"
            repo = self.github.get_repo(full_name)
            if repo.fork:
                print(f"  ✓ Verified: {repo_name} is a fork")
                return True
            else:
                print(f"  ✗ SAFETY CHECK FAILED: {repo_name} is NOT a fork! Skipping...")
                return False
        except Exception as e:
            print(f"  ✗ Error verifying {repo_name}: {e}")
            return False

    def parse_input_file(self, file_path: str) -> List[str]:
        """
        Parse input file to get list of repository names.

        Args:
            file_path: Path to input file (JSON or text)

        Returns:
            List of repository names
        """
        repo_names = []

        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            return []

        try:
            # Try JSON first (from list_forks output)
            if file_path.endswith('.json'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                    # Handle output from list_forks
                    if 'forked_repositories' in data:
                        for repo in data['forked_repositories']:
                            repo_names.append(repo['name'])
                    # Handle simple list format
                    elif isinstance(data, list):
                        for item in data:
                            if isinstance(item, dict) and 'name' in item:
                                repo_names.append(item['name'])
                            elif isinstance(item, str):
                                repo_names.append(item)
            else:
                # Plain text file - one repo name per line
                with open(file_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            # Handle full name (username/repo) or just repo name
                            if '/' in line:
                                repo_names.append(line.split('/')[-1])
                            else:
                                repo_names.append(line)

            print(f"📄 Loaded {len(repo_names)} repository names from {file_path}")
            return repo_names

        except Exception as e:
            print(f"❌ Error parsing file {file_path}: {e}")
            return []

    def show_deletion_preview(self, repos_to_delete: List[Dict[str, Any]]) -> None:
        """
        Show preview of repositories that will be deleted.

        Args:
            repos_to_delete: List of repository info dictionaries
        """
        print("\n" + "=" * 70)
        print("⚠️  DELETION PREVIEW - The following repositories will be DELETED:")
        print("=" * 70)

        for i, repo_info in enumerate(repos_to_delete, 1):
            print(f"\n{i}. {repo_info['full_name']}")
            print(f"   📝 Description: {repo_info['description']}")
            print(f"   🍴 Forked from: {repo_info['parent']}")
            print(f"   🔒 Visibility: {'Private' if repo_info['is_private'] else 'Public'}")
            print(f"   ⭐ Stars: {repo_info['stars']}")
            print(f"   📊 Size: {repo_info['size_kb']} KB")
            print(f"   🔗 URL: {repo_info['url']}")

        print("\n" + "=" * 70)

    def confirm_deletion(self, repo_count: int) -> bool:
        """
        Get user confirmation for deletion.

        Args:
            repo_count: Number of repositories to delete

        Returns:
            True if confirmed, False otherwise
        """
        if repo_count == 1:
            response = input("\n⚠️  Are you sure you want to delete this forked repository? (yes/no): ")
            return response.lower() in ['yes', 'y']
        else:
            print(f"\n⚠️  WARNING: You are about to DELETE {repo_count} forked repositories!")
            print("⚠️  This action CANNOT be undone!")
            print("⚠️  All code, issues, pull requests, and wikis will be PERMANENTLY DELETED!")

            response1 = input(f"\nType 'DELETE {repo_count} FORKS' to confirm: ")
            if response1 != f"DELETE {repo_count} FORKS":
                return False

            response2 = input("\n⚠️  Final confirmation - type 'YES' to proceed: ")
            return response2 == "YES"

    def delete_repository(self, repo_info: Dict[str, Any], dry_run: bool = False) -> Dict[str, Any]:
        """
        Delete a single repository.

        Args:
            repo_info: Repository information dictionary
            dry_run: If True, only simulate deletion

        Returns:
            Deletion result dictionary
        """
        result = {
            'name': repo_info['full_name'],
            'parent': repo_info['parent'],
            'success': False,
            'error': None,
            'dry_run': dry_run,
            'deleted_at': datetime.now().isoformat()
        }

        try:
            if dry_run:
                print(f"  🔍 [DRY RUN] Would delete: {repo_info['full_name']}")
                result['success'] = True
            else:
                print(f"  🗑️  Deleting: {repo_info['full_name']}...", end=" ")
                repo_info['repo'].delete()
                print("✅ Deleted")
                result['success'] = True

        except GithubException as e:
            error_msg = f"GitHub API error: {e.status} - {e.data.get('message', str(e))}"
            print(f"❌ Failed: {error_msg}")
            result['error'] = error_msg
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            print(f"❌ Failed: {error_msg}")
            result['error'] = error_msg

        return result

    def save_deletion_report(self, results: List[Dict[str, Any]], output_dir: str, dry_run: bool = False) -> str:
        """
        Save deletion report to JSON file.

        Args:
            results: List of deletion result dictionaries
            output_dir: Output directory
            dry_run: Whether this was a dry run

        Returns:
            Path to the saved report file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        prefix = "dryrun_" if dry_run else ""
        filename = f"{prefix}github_forks_deletion_report_{timestamp}.json"
        filepath = os.path.join(output_dir, filename)

        successful = [r for r in results if r['success']]
        failed = [r for r in results if not r['success']]

        report = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'user': self.username,
                'dry_run': dry_run,
                'total_attempted': len(results),
                'successful': len(successful),
                'failed': len(failed)
            },
            'successful_deletions': successful,
            'failed_deletions': failed
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        return filepath

    def delete_forks(
        self,
        repos_input: str,
        output_dir: str = "./output",
        dry_run: bool = False,
        skip_confirmation: bool = False
    ) -> Dict[str, Any]:
        """
        Main function to delete forked repositories.

        Args:
            repos_input: Single repository name or path to file with list
            output_dir: Directory to save results
            dry_run: If True, only simulate deletions
            skip_confirmation: If True, skip confirmation prompts (use with caution!)

        Returns:
            Dictionary containing results
        """
        # Ensure output directory exists
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        print(f"🗑️  GitHub Forks Deleter for: {self.user.login}")
        if dry_run:
            print("🔍 DRY RUN MODE - No repositories will be actually deleted")
        print("=" * 70)

        # Get all forked repositories for verification
        all_forks = self.get_all_forked_repos()

        if not all_forks:
            print("\n❌ No forked repositories found in your account.")
            return {'results': [], 'report_file': None}

        # Parse input to get repository names
        repo_names = []
        if os.path.isfile(repos_input):
            repo_names = self.parse_input_file(repos_input)
        else:
            # Single repository name
            # Handle full name (username/repo) or just repo name
            if '/' in repos_input:
                repo_names = [repos_input.split('/')[-1]]
            else:
                repo_names = [repos_input]

        if not repo_names:
            print("\n❌ No valid repository names provided.")
            return {'results': [], 'report_file': None}

        # Verify all repos are forks and collect info
        repos_to_delete = []
        for repo_name in repo_names:
            if self.verify_is_fork(repo_name, all_forks):
                if repo_name in all_forks:
                    repos_to_delete.append(all_forks[repo_name])
                else:
                    # Repo was verified but not in our initial list
                    print(f"⚠️  Warning: {repo_name} verified as fork but not in initial list")

        if not repos_to_delete:
            print("\n❌ No valid forked repositories to delete.")
            print("⚠️  Remember: This tool ONLY deletes forked repositories for safety!")
            return {'results': [], 'report_file': None}

        # Show preview
        self.show_deletion_preview(repos_to_delete)

        # Get confirmation (unless skipped)
        if not skip_confirmation:
            if not self.confirm_deletion(len(repos_to_delete)):
                print("\n✋ Deletion cancelled by user.")
                return {'results': [], 'report_file': None}
        elif not dry_run:
            print("\n⚠️  WARNING: Confirmation skipped - proceeding with deletion!")

        # Delete repositories
        print(f"\n{'🔍 Simulating deletions...' if dry_run else '🗑️  Deleting repositories...'}")
        print("=" * 70)

        results = []
        for repo_info in repos_to_delete:
            result = self.delete_repository(repo_info, dry_run)
            results.append(result)

        # Save report
        print(f"\n💾 Saving deletion report...")
        report_file = self.save_deletion_report(results, output_dir, dry_run)
        print(f"📄 Report saved: {report_file}")

        # Print summary
        successful = [r for r in results if r['success']]
        failed = [r for r in results if not r['success']]

        print("\n" + "=" * 70)
        print("📋 DELETION SUMMARY")
        print("=" * 70)
        if dry_run:
            print(f"🔍 DRY RUN - Would delete: {len(successful)} repositories")
        else:
            print(f"✅ Successfully deleted: {len(successful)} repositories")
            print(f"❌ Failed to delete: {len(failed)} repositories")

        if successful:
            print(f"\n{'Would delete' if dry_run else 'Deleted'}:")
            for result in successful:
                print(f"  ✓ {result['name']} (was forked from {result['parent']})")

        if failed:
            print(f"\nFailed to delete:")
            for result in failed:
                print(f"  ✗ {result['name']}: {result['error']}")

        print(f"\n📁 Report file: {report_file}")

        return {
            'results': results,
            'successful': len(successful),
            'failed': len(failed),
            'report_file': report_file
        }


def delete_forks(
    repos_input: str,
    output_dir: str = "./output",
    dry_run: bool = False,
    skip_confirmation: bool = False
) -> None:
    """
    Main function to delete forked repositories.

    Args:
        repos_input: Single repository name or path to file with list
        output_dir: Directory to save results
        dry_run: If True, only simulate deletions
        skip_confirmation: If True, skip confirmation prompts
    """
    # Get credentials from environment
    github_token = os.getenv('GITHUB_TOKEN')
    github_username = os.getenv('GITHUB_USERNAME')

    if not github_token:
        raise ValueError("GITHUB_TOKEN environment variable is required")
    if not github_username:
        raise ValueError("GITHUB_USERNAME environment variable is required")

    # Create deleter and run
    deleter = GitHubForksDeleter(github_token, github_username)
    deleter.delete_forks(repos_input, output_dir, dry_run, skip_confirmation)


def main():
    """Command-line interface for the forks deleter."""
    parser = argparse.ArgumentParser(
        description="⚠️  GitHub Forked Repositories Deleter - DELETE repositories permanently!",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
⚠️  SAFETY FEATURES:
  • ONLY deletes FORKED repositories (never owned repos)
  • Requires explicit confirmation before deletion
  • Dry-run mode to preview before deleting
  • Comprehensive verification checks
  • Detailed deletion reports

Examples:
  # Dry run (preview only)
  python github_delete_forks.py my-fork --dry-run

  # Delete a single forked repository
  python github_delete_forks.py my-fork

  # Delete multiple forks from a JSON file (from list_forks)
  python github_delete_forks.py forks_list.json

  # Delete multiple forks from a text file
  python github_delete_forks.py repos.txt --output-dir ~/reports

Environment Variables:
  GITHUB_TOKEN    - GitHub token with delete_repo permission (required)
  GITHUB_USERNAME - Your GitHub username (required)
        """
    )

    parser.add_argument(
        'repos',
        help='Repository name or file path (JSON/text) containing list of repos to delete'
    )

    parser.add_argument(
        '--output-dir',
        default='./output',
        help='Output directory for reports (default: ./output)'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Simulate deletion without actually deleting (RECOMMENDED to test first)'
    )

    parser.add_argument(
        '--yes',
        action='store_true',
        help='Skip confirmation prompts (dangerous! use with caution)'
    )

    args = parser.parse_args()

    # Show warning
    if not args.dry_run:
        print("\n" + "=" * 70)
        print("⚠️  WARNING: This will PERMANENTLY DELETE repositories!")
        print("⚠️  Deleted repositories CANNOT be recovered!")
        print("⚠️  Consider using --dry-run first to preview deletions")
        print("=" * 70 + "\n")

    try:
        delete_forks(args.repos, args.output_dir, args.dry_run, args.yes)
    except ValueError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n✋ Operation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
