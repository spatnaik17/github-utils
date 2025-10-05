#!/usr/bin/env python3
"""
GitHub Repository Analyzer
Comprehensive analysis of all GitHub repositories owned by a user.

Requirements:
- pip install PyGithub
- GitHub personal access token with repo permissions

Features:
- Analyze all owned repositories
- Generate detailed statistics
- Export data to JSON format
- Language distribution analysis
- Repository ranking by stars
"""

import os
import json
import argparse
from typing import Dict, List, Optional, Any
from datetime import datetime
from github import Github


class GitHubRepositoryAnalyzer:
    """GitHub repository analyzer."""

    def __init__(self, github_token: str, username: str):
        """
        Initialize the repository analyzer.

        Args:
            github_token: GitHub personal access token
            username: GitHub username
        """
        self.token = github_token
        self.username = username
        self.github = Github(github_token)
        self.user = self.github.get_user()

    def analyze_repositories(self, output_dir: str = "./output") -> Dict[str, Any]:
        """
        Analyze all repositories for the authenticated user.

        Args:
            output_dir: Directory to save analysis results

        Returns:
            Dictionary containing analysis results
        """
        print(f"Analyzing repositories for: {self.user.login}")
        print("-" * 50)

        repos_data = []
        total_stars = 0
        total_forks = 0
        languages = {}

        for repo in self.user.get_repos():
            # Basic repo info
            repo_info = {
                'name': repo.name,
                'full_name': repo.full_name,
                'description': repo.description or 'No description',
                'url': repo.html_url,
                'is_private': repo.private,
                'is_fork': repo.fork,
                'is_archived': repo.archived,
                'language': repo.language or 'Unknown',
                'size_kb': repo.size,
                'stars': repo.stargazers_count,
                'forks': repo.forks_count,
                'open_issues': repo.open_issues_count,
                'created_at': repo.created_at.isoformat(),
                'updated_at': repo.updated_at.isoformat(),
                'default_branch': repo.default_branch,
                'topics': list(repo.topics),
                'license': repo.license.name if repo.license else 'No license'
            }

            repos_data.append(repo_info)

            # Accumulate stats
            total_stars += repo.stargazers_count
            total_forks += repo.forks_count

            if repo.language:
                languages[repo.language] = languages.get(repo.language, 0) + 1

            # Print basic info
            status = []
            if repo.private:
                status.append("Private")
            if repo.fork:
                status.append("Fork")
            if repo.archived:
                status.append("Archived")

            status_str = f" ({', '.join(status)})" if status else ""

            print(f"📁 {repo.name}{status_str}")
            print(f"   Language: {repo.language or 'Unknown'}")
            print(f"   Stars: {repo.stargazers_count}, Forks: {repo.forks_count}")
            print(f"   Updated: {repo.updated_at.strftime('%Y-%m-%d')}")
            if repo.description:
                print(f"   Description: {repo.description[:100]}{'...' if len(repo.description) > 100 else ''}")
            print()

        # Print summary
        self._print_summary(repos_data, total_stars, total_forks, languages)

        # Save to file
        return self._save_analysis(repos_data, total_stars, total_forks, languages, output_dir)

    def _print_summary(self, repos_data: List[Dict], total_stars: int, total_forks: int, languages: Dict[str, int]):
        """Print analysis summary to console."""
        print("=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"Total repositories: {len(repos_data)}")
        print(f"Public repositories: {sum(1 for r in repos_data if not r['is_private'])}")
        print(f"Private repositories: {sum(1 for r in repos_data if r['is_private'])}")
        print(f"Forked repositories: {sum(1 for r in repos_data if r['is_fork'])}")
        print(f"Archived repositories: {sum(1 for r in repos_data if r['is_archived'])}")
        print(f"Total stars across all repos: {total_stars}")
        print(f"Total forks across all repos: {total_forks}")
        print(f"Total size: {sum(r['size_kb'] for r in repos_data) / 1024:.1f} MB")

        print(f"\nTop languages:")
        sorted_languages = sorted(languages.items(), key=lambda x: x[1], reverse=True)
        for lang, count in sorted_languages[:10]:
            print(f"  {lang}: {count} repositories")

        print(f"\nMost starred repositories:")
        starred_repos = sorted(repos_data, key=lambda x: x['stars'], reverse=True)
        for repo in starred_repos[:5]:
            if repo['stars'] > 0:
                print(f"  {repo['name']}: {repo['stars']} stars")

    def _save_analysis(self, repos_data: List[Dict], total_stars: int, total_forks: int,
                      languages: Dict[str, int], output_dir: str) -> Dict[str, Any]:
        """Save analysis results to JSON file."""
        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(output_dir, f"github_repos_{timestamp}.json")

        output_data = {
            'generated_at': datetime.now().isoformat(),
            'user': self.user.login,
            'total_repositories': len(repos_data),
            'total_stars': total_stars,
            'total_forks': total_forks,
            'languages': languages,
            'repositories': repos_data
        }

        with open(filename, 'w') as f:
            json.dump(output_data, f, indent=2)

        print(f"\nDetailed data saved to: {filename}")
        return output_data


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


def analyze_repositories(output_dir: str = "./output"):
    """
    Main function to analyze repositories.

    Args:
        output_dir: Directory to save analysis results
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

    # Initialize analyzer
    analyzer = GitHubRepositoryAnalyzer(token, username)

    # Run analysis
    results = analyzer.analyze_repositories(output_dir)
    return results


def main():
    """Main entry point for the repository analyzer."""
    parser = argparse.ArgumentParser(
        description="GitHub Repository Analyzer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python github_repository_analyzer.py
  python github_repository_analyzer.py --output-dir ~/analysis

Environment Variables:
  GITHUB_TOKEN    - Your GitHub personal access token (required)
  GITHUB_USERNAME - Your GitHub username (required)
        """
    )

    parser.add_argument("--output-dir", default="./output",
                       help="Output directory for analysis results (default: ./output)")

    args = parser.parse_args()

    # Run analysis
    analyze_repositories(args.output_dir)


if __name__ == "__main__":
    main()