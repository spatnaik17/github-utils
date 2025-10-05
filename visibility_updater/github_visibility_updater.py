#!/usr/bin/env python3
"""
GitHub Repository Visibility Updater
Updates repository visibility (private/public) for owned or forked repositories.

Requirements:
- pip install PyGithub
- GitHub personal access token with repo permissions

Features:
- Update visibility for your own repositories
- Update visibility for repositories you've forked
- Batch update multiple repositories
- Filter by repository type (owned, forked, or all)
- Dry-run mode to preview changes
"""

import os
import json
from typing import List, Dict, Optional, Literal
import argparse
import time
from datetime import datetime
from github import Github

class VisibilityUpdater:
    """GitHub repository visibility updater."""

    def __init__(self, github_token: str, username: str):
        """
        Initialize the visibility updater.

        Args:
            github_token: GitHub personal access token with repo permissions
            username: Your GitHub username
        """
        self.token = github_token
        self.username = username
        self.github = Github(github_token)
        self.user = self.github.get_user()

    def get_repositories(self, repo_type: Literal['owned', 'forked', 'all'] = 'all') -> List[Dict]:
        """
        Get repositories based on the specified type.

        Args:
            repo_type: Type of repositories to fetch ('owned', 'forked', 'all')

        Returns:
            List of repository dictionaries
        """
        print(f"Fetching {repo_type} repositories for {self.username}...")

        repos = []

        for repo in self.user.get_repos():
            # Filter based on repo type
            if repo_type == 'owned' and repo.fork:
                continue
            elif repo_type == 'forked' and not repo.fork:
                continue

            repo_data = {
                'name': repo.name,
                'full_name': repo.full_name,
                'private': repo.private,
                'fork': repo.fork,
                'description': repo.description,
                'html_url': repo.html_url,
                'updated_at': repo.updated_at.isoformat()
            }
            repos.append(repo_data)

        print(f"Found {len(repos)} {repo_type} repositories")
        return repos

    def update_repository_visibility(self, repo_name: str, private: bool, dry_run: bool = False) -> bool:
        """
        Update the visibility of a repository.

        Args:
            repo_name: Name of the repository
            private: True for private, False for public
            dry_run: If True, only simulate the update

        Returns:
            True if successful, False otherwise
        """
        visibility = "private" if private else "public"

        if dry_run:
            print(f"🔍 [DRY RUN] Would update {repo_name} to {visibility}")
            return True

        try:
            repo = self.github.get_repo(f"{self.username}/{repo_name}")
            repo.edit(private=private)
            print(f"✅ Updated {repo_name} to {visibility}")
            return True
        except Exception as e:
            print(f"❌ Failed to update {repo_name}: {e}")
            return False

    def update_repositories_visibility(self,
                                     repo_names: Optional[List[str]] = None,
                                     repo_type: Literal['owned', 'forked', 'all'] = 'all',
                                     private: bool = True,
                                     dry_run: bool = False) -> Dict[str, bool]:
        """
        Update visibility for multiple repositories.

        Args:
            repo_names: Specific repository names to update (if None, updates based on repo_type)
            repo_type: Type of repositories to update ('owned', 'forked', 'all')
            private: True for private, False for public
            dry_run: If True, only simulate the updates

        Returns:
            Dictionary mapping repository names to success status
        """
        visibility = "private" if private else "public"

        if repo_names:
            # Update specific repositories
            repos_to_update = []
            for repo_name in repo_names:
                try:
                    # Verify the repository exists
                    repo = self.github.get_repo(f"{self.username}/{repo_name}")
                    repos_to_update.append({
                        'name': repo.name,
                        'full_name': repo.full_name,
                        'private': repo.private,
                        'fork': repo.fork,
                        'description': repo.description,
                        'html_url': repo.html_url,
                        'updated_at': repo.updated_at.isoformat()
                    })
                except Exception as e:
                    print(f"❌ Repository {repo_name} not found or not accessible: {e}")
        else:
            # Get repositories based on type
            repos_to_update = self.get_repositories(repo_type)

        if not repos_to_update:
            print("No repositories to update")
            return {}

        print(f"\n{'='*60}")
        print(f"REPOSITORY VISIBILITY UPDATE")
        print(f"{'='*60}")
        print(f"Target visibility: {visibility.upper()}")
        print(f"Repository type: {repo_type}")
        print(f"Mode: {'DRY RUN' if dry_run else 'LIVE UPDATE'}")
        print(f"Repositories to update: {len(repos_to_update)}")
        print(f"{'='*60}")

        # Show current status
        print("\nCurrent repository status:")
        for repo in repos_to_update:
            current_visibility = "private" if repo['private'] else "public"
            repo_type_str = " (fork)" if repo['fork'] else " (owned)"
            status_emoji = "🔒" if repo['private'] else "🌐"

            # Only show repos that need updating
            if repo['private'] != private:
                print(f"{status_emoji} {repo['name']}{repo_type_str} - {current_visibility} → {visibility}")

        if not dry_run:
            print(f"\nProceeding with visibility updates in 3 seconds...")
            time.sleep(3)

        results = {}
        successful_updates = 0

        for repo in repos_to_update:
            # Skip if already the desired visibility
            if repo['private'] == private:
                if not dry_run:
                    print(f"⏭️  {repo['name']} already {visibility}")
                results[repo['name']] = True
                successful_updates += 1
                continue

            success = self.update_repository_visibility(repo['name'], private, dry_run)
            results[repo['name']] = success

            if success:
                successful_updates += 1

            # Rate limiting
            time.sleep(0.5)

        # Summary
        print(f"\n{'='*60}")
        print("UPDATE SUMMARY")
        print(f"{'='*60}")
        print(f"Total repositories processed: {len(repos_to_update)}")
        print(f"Successful updates: {successful_updates}")
        print(f"Failed updates: {len(repos_to_update) - successful_updates}")

        if dry_run:
            print("\n🔍 This was a dry run. No actual changes were made.")
            print("Remove --dry-run flag to perform actual updates.")

        return results

    def list_repositories_with_visibility(self, repo_type: Literal['owned', 'forked', 'all'] = 'all') -> None:
        """
        List repositories with their current visibility status.

        Args:
            repo_type: Type of repositories to list ('owned', 'forked', 'all')
        """
        repos = self.get_repositories(repo_type)

        if not repos:
            print("No repositories found")
            return

        print(f"\n{'='*80}")
        print(f"REPOSITORY VISIBILITY STATUS ({repo_type.upper()})")
        print(f"{'='*80}")

        private_count = 0
        public_count = 0

        for repo in repos:
            visibility = "private" if repo['private'] else "public"
            repo_type_str = " (fork)" if repo['fork'] else " (owned)"
            status_emoji = "🔒" if repo['private'] else "🌐"

            print(f"{status_emoji} {repo['name']}{repo_type_str} - {visibility}")
            print(f"   📝 {repo['description'] or 'No description'}")
            print(f"   🔗 {repo['html_url']}")
            print(f"   📅 Updated: {repo['updated_at'][:10]}")
            print()

            if repo['private']:
                private_count += 1
            else:
                public_count += 1

        print(f"{'='*80}")
        print(f"SUMMARY: {len(repos)} total | 🔒 {private_count} private | 🌐 {public_count} public")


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


def update_repository_visibility(repo_names: Optional[List[str]] = None,
                                repo_type: str = 'all',
                                private: bool = True,
                                dry_run: bool = False):
    """
    Main function to update repository visibility.

    Args:
        repo_names: Specific repository names to update
        repo_type: Type of repositories to update ('owned', 'forked', 'all')
        private: True for private, False for public
        dry_run: If True, only simulate the updates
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

    # Initialize updater
    updater = VisibilityUpdater(token, username)

    # Update repositories
    results = updater.update_repositories_visibility(
        repo_names=repo_names,
        repo_type=repo_type,
        private=private,
        dry_run=dry_run
    )

    return results


def main():
    """Main entry point for the visibility updater."""
    parser = argparse.ArgumentParser(
        description="GitHub Repository Visibility Updater",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # List all repositories with their visibility status
  python github_visibility_updater.py list

  # List only owned repositories
  python github_visibility_updater.py list --type owned

  # List only forked repositories
  python github_visibility_updater.py list --type forked

  # Make all owned repositories private (dry run)
  python github_visibility_updater.py update --type owned --private --dry-run

  # Make all forked repositories public (dry run)
  python github_visibility_updater.py update --type forked --public --dry-run

  # Make specific repositories private
  python github_visibility_updater.py update --repos repo1 repo2 repo3 --private

  # Make all repositories public (LIVE UPDATE)
  python github_visibility_updater.py update --type all --public

Environment Variables:
  GITHUB_TOKEN    - Your GitHub personal access token (required)
  GITHUB_USERNAME - Your GitHub username (required)
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # List command
    list_parser = subparsers.add_parser("list", help="List repositories with visibility status")
    list_parser.add_argument("--type", choices=['owned', 'forked', 'all'], default='all',
                           help="Type of repositories to list (default: all)")

    # Update command
    update_parser = subparsers.add_parser("update", help="Update repository visibility")
    update_parser.add_argument("--repos", nargs='+', help="Specific repository names to update")
    update_parser.add_argument("--type", choices=['owned', 'forked', 'all'], default='all',
                             help="Type of repositories to update (default: all)")

    visibility_group = update_parser.add_mutually_exclusive_group(required=True)
    visibility_group.add_argument("--private", action='store_true', help="Make repositories private")
    visibility_group.add_argument("--public", action='store_true', help="Make repositories public")

    update_parser.add_argument("--dry-run", action='store_true',
                             help="Show what would be updated without making changes")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Get credentials
    token = get_github_token()
    if not token:
        print("❌ Error: GitHub token required. Set GITHUB_TOKEN or use 'gh auth login'")
        return

    username = os.getenv('GITHUB_USERNAME')
    if not username:
        print("❌ Error: GITHUB_USERNAME environment variable required")
        return

    # Initialize updater
    updater = VisibilityUpdater(token, username)

    try:
        if args.command == "list":
            updater.list_repositories_with_visibility(args.type)

        elif args.command == "update":
            private = args.private  # True if --private, False if --public

            results = updater.update_repositories_visibility(
                repo_names=args.repos,
                repo_type=args.type,
                private=private,
                dry_run=args.dry_run
            )

            # Exit with error code if any updates failed
            if not all(results.values()):
                exit(1)

    except KeyboardInterrupt:
        print("\n❌ Operation cancelled by user.")
        exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        exit(1)


if __name__ == "__main__":
    main()