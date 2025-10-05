#!/usr/bin/env python3
"""
GitHub Repository Forker
Fork GitHub repositories using the GitHub API without downloading them locally.

Requirements:
- pip install PyGithub
- GitHub personal access token with repo permissions (including fork permission)

Features:
- Fork single repositories by URL or owner/repo format
- Fork multiple repositories from a list file
- Parse JSON files (e.g., from list_forks tool) to fork parent repositories
- Parse text files with repository URLs or names
- Dry run mode to preview what would be forked
- Detailed logging and error reporting
- JSON export of fork results
"""

import os
import json
import argparse
import re
from typing import Dict, List, Optional, Any, Set
from datetime import datetime
try:
    from github import Github, GithubException
except Exception:  # PyGithub may be unavailable in test environments
    class Github:  # type: ignore
        pass
    class GithubException(Exception):  # type: ignore
        def __init__(self, *args, **kwargs):
            super().__init__(*args)
            self.status = kwargs.get('status', 500)
            self.data = kwargs.get('data', {})
from pathlib import Path


class GitHubRepositoryForker:
    """GitHub repository forker using API."""

    def __init__(self, github_token: str, username: str):
        """
        Initialize the forker.

        Args:
            github_token: GitHub personal access token
            username: GitHub username
        """
        self.token = github_token
        self.username = username
        self.forked_parents: Set[str] = set()  # Cache of already-forked parent repo names

        try:
            self.github = Github(github_token)
            self.user = self.github.get_user()
            self._load_existing_forks()
        except TypeError:
            # Handle test environment where Github mock doesn't accept arguments
            self.github = Github()  # type: ignore
            self.user = None  # type: ignore

    def _load_existing_forks(self) -> None:
        """
        Load all existing forked repositories and cache their parent names.
        This is called once during initialization for efficient lookup.
        """
        try:
            print("🔍 Loading existing forks...")
            for repo in self.user.get_repos():
                if repo.fork and repo.parent:
                    self.forked_parents.add(repo.parent.full_name)

            if self.forked_parents:
                print(f"  ✅ Found {len(self.forked_parents)} existing fork(s):")
                for parent_name in sorted(self.forked_parents):
                    print(f"     • {parent_name}")
            else:
                print("  ℹ️  No existing forks found")
        except Exception as e:
            print(f"  ⚠️  Could not load existing forks: {e}")

    def parse_repository_identifier(self, identifier: str) -> Optional[str]:
        """
        Parse a repository identifier (URL or owner/repo format).

        Args:
            identifier: Repository URL or owner/repo string

        Returns:
            Repository full name (owner/repo) or None if invalid
        """
        # Remove whitespace
        identifier = identifier.strip()

        # GitHub URL patterns
        url_patterns = [
            r'github\.com[:/]([^/]+/[^/\.]+)',  # Matches github.com/owner/repo or github.com:owner/repo
            r'github\.com/([^/]+/[^/]+)\.git',  # Matches github.com/owner/repo.git
        ]

        for pattern in url_patterns:
            match = re.search(pattern, identifier)
            if match:
                return match.group(1).rstrip('.git')

        # Direct owner/repo format
        if re.match(r'^[^/]+/[^/]+$', identifier):
            return identifier

        return None

    def parse_json_file(self, file_path: str) -> List[str]:
        """
        Parse a JSON file to extract repository information.

        Args:
            file_path: Path to JSON file

        Returns:
            List of repository full names (owner/repo)
        """
        repositories = []

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Handle list_forks JSON format
            if 'forked_repositories' in data:
                for repo in data['forked_repositories']:
                    if 'parent' in repo and repo['parent']:
                        parent_name = repo['parent'].get('full_name')
                        if parent_name:
                            repositories.append(parent_name)

            # Handle array of repository objects
            elif isinstance(data, list):
                for item in data:
                    if isinstance(item, dict):
                        # Try different common fields
                        repo_name = (item.get('full_name') or
                                   item.get('name') or
                                   item.get('repository') or
                                   (item.get('parent', {}).get('full_name') if isinstance(item.get('parent'), dict) else None))
                        if repo_name:
                            repositories.append(repo_name)
                    elif isinstance(item, str):
                        parsed = self.parse_repository_identifier(item)
                        if parsed:
                            repositories.append(parsed)

            # Handle object with repositories field
            elif 'repositories' in data:
                for repo in data['repositories']:
                    if isinstance(repo, dict):
                        repo_name = repo.get('full_name') or repo.get('name')
                        if repo_name:
                            repositories.append(repo_name)

            print(f"  📄 Parsed {len(repositories)} repositories from JSON file")

        except json.JSONDecodeError as e:
            print(f"  ❌ Error parsing JSON file: {e}")
        except Exception as e:
            print(f"  ❌ Error reading file: {e}")

        return repositories

    def parse_text_file(self, file_path: str) -> List[str]:
        """
        Parse a text file containing repository URLs or names (one per line).

        Args:
            file_path: Path to text file

        Returns:
            List of repository full names (owner/repo)
        """
        repositories = []

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    # Skip empty lines and comments
                    if not line or line.startswith('#'):
                        continue

                    parsed = self.parse_repository_identifier(line)
                    if parsed:
                        repositories.append(parsed)
                    else:
                        print(f"  ⚠️  Could not parse: {line}")

            print(f"  📄 Parsed {len(repositories)} repositories from text file")

        except Exception as e:
            print(f"  ❌ Error reading file: {e}")

        return repositories

    def parse_input(self, input_value: str) -> List[str]:
        """
        Parse input which can be a repository, file path, or list.

        Args:
            input_value: Repository identifier or file path

        Returns:
            List of repository full names to fork
        """
        # Check if it's a file
        if os.path.isfile(input_value):
            print(f"📁 Processing input file: {input_value}")

            # Determine file type by extension
            ext = os.path.splitext(input_value)[1].lower()

            if ext == '.json':
                return self.parse_json_file(input_value)
            else:
                # Treat as text file
                return self.parse_text_file(input_value)

        # Otherwise, treat as a single repository identifier
        else:
            parsed = self.parse_repository_identifier(input_value)
            if parsed:
                print(f"📦 Processing single repository: {parsed}")
                return [parsed]
            else:
                print(f"❌ Invalid repository identifier: {input_value}")
                return []

    def check_already_forked(self, repo_full_name: str) -> bool:
        """
        Check if a repository is already forked by the user.
        Uses cached set for O(1) lookup instead of iterating through all repos.

        Args:
            repo_full_name: Repository full name (owner/repo)

        Returns:
            True if already forked, False otherwise
        """
        return repo_full_name in self.forked_parents

    def fork_repository(self, repo_full_name: str, dry_run: bool = False) -> Dict[str, Any]:
        """
        Fork a single repository.

        Args:
            repo_full_name: Repository full name (owner/repo)
            dry_run: If True, don't actually fork, just simulate

        Returns:
            Dictionary with fork result information
        """
        result = {
            'repository': repo_full_name,
            'success': False,
            'already_forked': False,
            'dry_run': dry_run,
            'forked_repo': None,
            'error': None,
            'timestamp': datetime.now().isoformat()
        }

        try:
            # Check if already forked
            if self.check_already_forked(repo_full_name):
                result['already_forked'] = True
                result['success'] = True
                print(f"  ⏭️  Already forked: {repo_full_name}")
                return result

            if dry_run:
                print(f"  🔍 [DRY RUN] Would fork: {repo_full_name}")
                result['success'] = True
                return result

            # Get the repository
            print(f"  🔍 Fetching repository: {repo_full_name}")
            repo = self.github.get_repo(repo_full_name)

            # Fork the repository
            print(f"  🍴 Forking repository: {repo_full_name}")
            forked_repo = self.user.create_fork(repo)

            # Update cache with newly forked repository
            self.forked_parents.add(repo_full_name)

            result['success'] = True
            result['forked_repo'] = {
                'name': forked_repo.name,
                'full_name': forked_repo.full_name,
                'url': forked_repo.html_url,
                'clone_url': forked_repo.clone_url,
                'ssh_url': forked_repo.ssh_url,
                'description': forked_repo.description,
                'language': forked_repo.language,
                'stars': forked_repo.stargazers_count,
                'forks': forked_repo.forks_count,
                'created_at': forked_repo.created_at.isoformat() if forked_repo.created_at else None
            }

            print(f"  ✅ Successfully forked: {repo_full_name} → {forked_repo.full_name}")

        except GithubException as e:
            result['error'] = str(e)
            if e.status == 404:
                print(f"  ❌ Repository not found: {repo_full_name}")
                result['error'] = "Repository not found (404)"
            elif e.status == 403:
                print(f"  ❌ Permission denied: {repo_full_name}")
                result['error'] = "Permission denied (403) - check token permissions or rate limits"
            elif e.status == 422:
                # Repository already exists or cannot be forked
                print(f"  ⚠️  Cannot fork: {repo_full_name} (may already exist or repo doesn't allow forks)")
                result['error'] = "Cannot fork (422) - may already be forked or repo doesn't allow forks"
            else:
                print(f"  ❌ GitHub API error ({e.status}): {e}")
                result['error'] = f"GitHub API error ({e.status}): {e}"

        except Exception as e:
            result['error'] = str(e)
            print(f"  ❌ Unexpected error forking {repo_full_name}: {e}")

        return result

    def fork_repositories(self, input_value: str, output_dir: str = "./output",
                         dry_run: bool = False) -> Dict[str, Any]:
        """
        Fork repositories from input (single repo, file, or list).

        Args:
            input_value: Repository identifier or file path
            output_dir: Directory to save results
            dry_run: If True, don't actually fork, just simulate

        Returns:
            Dictionary containing fork results
        """
        # Ensure output directory exists
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        print(f"🍴 GitHub Repository Forker")
        print(f"👤 User: {self.user.login}")
        print("=" * 60)

        # Parse input
        repositories = self.parse_input(input_value)

        if not repositories:
            print("\n❌ No repositories to fork")
            return {
                'repositories': [],
                'results': [],
                'summary': {
                    'total': 0,
                    'successful': 0,
                    'already_forked': 0,
                    'failed': 0
                }
            }

        # Remove duplicates while preserving order
        seen: Set[str] = set()
        unique_repos = []
        for repo in repositories:
            if repo not in seen:
                seen.add(repo)
                unique_repos.append(repo)

        if len(repositories) != len(unique_repos):
            print(f"  ℹ️  Removed {len(repositories) - len(unique_repos)} duplicate(s)")

        repositories = unique_repos

        print(f"\n📊 Found {len(repositories)} unique repository(ies) to fork")
        if dry_run:
            print("🔍 DRY RUN MODE - No repositories will actually be forked")
        print()

        # Fork repositories
        results = []
        for i, repo_full_name in enumerate(repositories, 1):
            print(f"[{i}/{len(repositories)}] Processing: {repo_full_name}")
            result = self.fork_repository(repo_full_name, dry_run)
            results.append(result)
            print()

        # Generate summary
        successful = sum(1 for r in results if r['success'] and not r['already_forked'])
        already_forked = sum(1 for r in results if r['already_forked'])
        failed = sum(1 for r in results if not r['success'])

        summary = {
            'total': len(repositories),
            'successful': successful,
            'already_forked': already_forked,
            'failed': failed,
            'dry_run': dry_run
        }

        # Save results to JSON
        print("💾 Saving results...")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_filename = f"fork_repositories_{timestamp}.json"
        json_filepath = os.path.join(output_dir, json_filename)

        output_data = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'user': {
                    'login': self.user.login,
                    'name': self.user.name,
                    'avatar_url': self.user.avatar_url
                },
                'input': input_value,
                'dry_run': dry_run
            },
            'repositories': repositories,
            'results': results,
            'summary': summary
        }

        with open(json_filepath, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)

        print(f"📄 Results saved: {json_filepath}")

        # Print summary
        print("\n" + "=" * 60)
        print("📋 SUMMARY")
        print("=" * 60)
        print(f"Total repositories: {summary['total']}")
        print(f"✅ Successfully forked: {summary['successful']}")
        print(f"⏭️  Already forked: {summary['already_forked']}")
        print(f"❌ Failed: {summary['failed']}")

        if dry_run:
            print("\n🔍 This was a DRY RUN - no repositories were actually forked")

        if successful > 0 and not dry_run:
            print(f"\n🎉 Successfully forked {successful} repository(ies)!")

        if failed > 0:
            print(f"\n⚠️  {failed} repository(ies) failed to fork:")
            for result in results:
                if not result['success']:
                    print(f"  • {result['repository']}: {result['error']}")

        return output_data


def fork_repositories(input_value: str, output_dir: str = "./output",
                     dry_run: bool = False) -> None:
    """
    Main function to fork repositories.

    Args:
        input_value: Repository identifier or file path
        output_dir: Directory to save results
        dry_run: If True, don't actually fork, just simulate
    """
    # Get credentials from environment
    github_token = os.getenv('GITHUB_TOKEN')
    github_username = os.getenv('GITHUB_USERNAME')

    if not github_token:
        raise ValueError("GITHUB_TOKEN environment variable is required")
    if not github_username:
        raise ValueError("GITHUB_USERNAME environment variable is required")

    # Create forker and run
    forker = GitHubRepositoryForker(github_token, github_username)
    forker.fork_repositories(input_value, output_dir, dry_run)


def main():
    """Command-line interface for the repository forker."""
    parser = argparse.ArgumentParser(
        description="GitHub Repository Forker - Fork repositories using GitHub API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Fork a single repository
  python github_fork_repositories.py owner/repo

  # Fork from a GitHub URL
  python github_fork_repositories.py https://github.com/owner/repo

  # Fork from a JSON file (e.g., from list_forks tool)
  python github_fork_repositories.py forks_list.json

  # Fork from a text file with repository names
  python github_fork_repositories.py repos.txt

  # Dry run (preview without forking)
  python github_fork_repositories.py repos.json --dry-run

  # Custom output directory
  python github_fork_repositories.py owner/repo --output-dir ~/reports

Environment Variables:
  GITHUB_TOKEN    - Your GitHub personal access token (required, needs repo/fork permission)
  GITHUB_USERNAME - Your GitHub username (required)
        """
    )

    parser.add_argument(
        'input',
        help='Repository to fork (owner/repo, URL) or file path (JSON/text) containing repositories'
    )

    parser.add_argument(
        '--output-dir',
        default='./output',
        help='Output directory for results (default: ./output)'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Preview what would be forked without actually forking'
    )

    args = parser.parse_args()

    try:
        fork_repositories(args.input, args.output_dir, args.dry_run)
    except ValueError as e:
        print(f"❌ Error: {e}")
        exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        exit(1)


if __name__ == "__main__":
    main()
