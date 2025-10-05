#!/usr/bin/env python3
"""
GitHub Forked Repositories Lister
List all forked repositories for the authenticated user with their parent information.

Requirements:
- pip install PyGithub
- GitHub personal access token with read permissions

Features:
- List all forked repositories with detailed information
- Export parent repository information
- Generate Markdown report (default)
- Optional HTML report generation
- Professional responsive HTML interface
"""

import os
import json
import argparse
from typing import Dict, List, Optional, Any
from datetime import datetime
try:
    from github import Github
except Exception:  # PyGithub may be unavailable in test environments
    class Github:  # type: ignore
        pass
from pathlib import Path


class GitHubForksLister:
    """GitHub forked repositories lister."""

    def __init__(self, github_token: str, username: str):
        """
        Initialize the forks lister.

        Args:
            github_token: GitHub personal access token
            username: GitHub username
        """
        self.token = github_token
        self.username = username
        self.github = Github(github_token)
        self.user = self.github.get_user()

    def get_forked_repositories(self) -> List[Dict[str, Any]]:
        """
        Get all forked repositories with detailed information.

        Returns:
            List of dictionaries containing forked repository information
        """
        print("🍴 Fetching forked repositories...")
        forked_repos = []

        for repo in self.user.get_repos():
            if repo.fork:
                try:
                    # Get parent repository information
                    parent_info = None
                    if repo.parent:
                        parent_info = {
                            'name': repo.parent.name,
                            'full_name': repo.parent.full_name,
                            'description': repo.parent.description or 'No description',
                            'url': repo.parent.html_url,
                            'clone_url': repo.parent.clone_url,
                            'ssh_url': repo.parent.ssh_url,
                            'owner': {
                                'login': repo.parent.owner.login,
                                'avatar_url': repo.parent.owner.avatar_url,
                                'html_url': repo.parent.owner.html_url,
                                'type': repo.parent.owner.type
                            },
                            'stars': repo.parent.stargazers_count,
                            'forks': repo.parent.forks_count,
                            'watchers': repo.parent.watchers_count,
                            'language': repo.parent.language or 'Unknown',
                            'topics': list(repo.parent.topics),
                            'license': repo.parent.license.name if repo.parent.license else 'No license',
                            'created_at': repo.parent.created_at.isoformat(),
                            'updated_at': repo.parent.updated_at.isoformat()
                        }

                    # Get repository languages
                    languages = []
                    try:
                        repo_languages = repo.get_languages()
                        languages = list(repo_languages.keys())
                    except:
                        languages = [repo.language] if repo.language else []

                    repo_info = {
                        'name': repo.name,
                        'full_name': repo.full_name,
                        'description': repo.description or 'No description',
                        'url': repo.html_url,
                        'clone_url': repo.clone_url,
                        'ssh_url': repo.ssh_url,
                        'owner': {
                            'login': repo.owner.login,
                            'avatar_url': repo.owner.avatar_url,
                            'html_url': repo.owner.html_url,
                            'type': repo.owner.type
                        },
                        'is_private': repo.private,
                        'is_archived': repo.archived,
                        'language': repo.language or 'Unknown',
                        'languages': languages,
                        'size_kb': repo.size,
                        'stars': repo.stargazers_count,
                        'forks': repo.forks_count,
                        'watchers': repo.watchers_count,
                        'open_issues': repo.open_issues_count,
                        'created_at': repo.created_at.isoformat(),
                        'updated_at': repo.updated_at.isoformat(),
                        'pushed_at': repo.pushed_at.isoformat() if repo.pushed_at else None,
                        'default_branch': repo.default_branch,
                        'topics': list(repo.topics),
                        'license': repo.license.name if repo.license else 'No license',
                        'homepage': repo.homepage,
                        'parent': parent_info
                    }

                    forked_repos.append(repo_info)
                    parent_name = parent_info['full_name'] if parent_info else 'Unknown'
                    print(f"  🍴 {repo.full_name} (forked from {parent_name})")

                except Exception as e:
                    print(f"  ❌ Error processing {repo.full_name}: {e}")
                    continue

        print(f"🍴 Found {len(forked_repos)} forked repositories")
        return forked_repos

    def generate_markdown_report(self, forked_repos: List[Dict[str, Any]], output_dir: str) -> str:
        """
        Generate a Markdown report.

        Args:
            forked_repos: List of forked repositories
            output_dir: Output directory

        Returns:
            Path to the generated Markdown file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"github_forks_list_{timestamp}.md"
        filepath = os.path.join(output_dir, filename)

        # Sort by parent name for easier reading
        sorted_repos = sorted(forked_repos, key=lambda x: x['parent']['full_name'].lower() if x['parent'] else 'zzz')

        markdown_content = f"# Forked Repositories for {self.user.login}\n\n"
        markdown_content += f"Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}\n\n"
        markdown_content += f"**Total Forks:** {len(forked_repos)}\n\n"
        markdown_content += "---\n\n"

        for repo in sorted_repos:
            parent = repo['parent']
            markdown_content += f"## {repo['name']}\n\n"

            if parent:
                markdown_content += f"**Forked from:** [{parent['full_name']}]({parent['url']})\n\n"
                markdown_content += f"**Parent Description:** {parent['description']}\n\n"
                markdown_content += f"**Parent Repository Details:**\n"
                markdown_content += f"- **Owner:** [{parent['owner']['login']}]({parent['owner']['html_url']})\n"
                markdown_content += f"- **Language:** {parent['language']}\n"
                markdown_content += f"- **Stars:** {parent['stars']:,}\n"
                markdown_content += f"- **Forks:** {parent['forks']:,}\n"
                markdown_content += f"- **Watchers:** {parent['watchers']:,}\n"
                markdown_content += f"- **License:** {parent['license']}\n"
                if parent['topics']:
                    markdown_content += f"- **Topics:** {', '.join(parent['topics'])}\n"
                markdown_content += f"- **Clone URL:** `{parent['clone_url']}`\n"
                markdown_content += f"- **SSH URL:** `{parent['ssh_url']}`\n\n"
            else:
                markdown_content += "**Forked from:** Unknown (parent may have been deleted)\n\n"

            markdown_content += f"**Your Fork:** [{repo['full_name']}]({repo['url']})\n"
            markdown_content += f"- **Description:** {repo['description']}\n"
            markdown_content += f"- **Private:** {'Yes' if repo['is_private'] else 'No'}\n"
            markdown_content += f"- **Archived:** {'Yes' if repo['is_archived'] else 'No'}\n"
            markdown_content += f"- **Language:** {repo['language']}\n"
            markdown_content += f"- **Clone URL:** `{repo['clone_url']}`\n"
            markdown_content += f"- **SSH URL:** `{repo['ssh_url']}`\n\n"
            markdown_content += "---\n\n"

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(markdown_content)

        return filepath

    def generate_html_report(self, forked_repos: List[Dict[str, Any]], output_dir: str) -> str:
        """
        Generate a beautiful HTML report.

        Args:
            forked_repos: List of forked repositories
            output_dir: Output directory

        Returns:
            Path to the generated HTML file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"github_forks_list_{timestamp}.html"
        filepath = os.path.join(output_dir, filename)

        # Sort by parent name for easier reading
        sorted_repos = sorted(forked_repos, key=lambda x: x['parent']['full_name'].lower() if x['parent'] else 'zzz')

        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Forked Repositories - {self.user.login}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}

        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}

        .header {{
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 30px;
            text-align: center;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
            backdrop-filter: blur(10px);
        }}

        .header h1 {{
            color: #2c3e50;
            margin-bottom: 10px;
            font-size: 2.5em;
            background: linear-gradient(45deg, #667eea, #764ba2);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}

        .user-info {{
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 15px;
            margin-top: 20px;
        }}

        .user-avatar {{
            width: 60px;
            height: 60px;
            border-radius: 50%;
            border: 3px solid #667eea;
        }}

        .stats-card {{
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 30px;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
            backdrop-filter: blur(10px);
            text-align: center;
        }}

        .stat-number {{
            font-size: 3em;
            font-weight: bold;
            color: #667eea;
            margin-bottom: 5px;
        }}

        .stat-label {{
            color: #7f8c8d;
            font-size: 1.2em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}

        .repo-card {{
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 25px;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
            backdrop-filter: blur(10px);
            transition: all 0.3s ease;
        }}

        .repo-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
        }}

        .repo-header {{
            display: flex;
            align-items: center;
            gap: 15px;
            margin-bottom: 20px;
            padding-bottom: 15px;
            border-bottom: 2px solid #667eea;
        }}

        .repo-title {{
            font-size: 1.8em;
            color: #2c3e50;
            font-weight: bold;
        }}

        .section-title {{
            font-size: 1.3em;
            color: #667eea;
            margin: 20px 0 10px 0;
            font-weight: bold;
        }}

        .parent-section {{
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
            border-left: 4px solid #667eea;
        }}

        .fork-section {{
            background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
            border-radius: 12px;
            padding: 20px;
            border-left: 4px solid #764ba2;
        }}

        .repo-name {{
            font-weight: bold;
            color: #2c3e50;
            font-size: 1.3em;
            margin-bottom: 10px;
        }}

        .repo-owner {{
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 10px;
        }}

        .avatar {{
            width: 40px;
            height: 40px;
            border-radius: 50%;
            border: 2px solid #667eea;
        }}

        .owner-name {{
            color: #667eea;
            font-weight: 500;
        }}

        .description {{
            color: #555;
            margin-bottom: 15px;
            line-height: 1.5;
        }}

        .stats {{
            display: flex;
            gap: 20px;
            flex-wrap: wrap;
            margin-bottom: 15px;
        }}

        .stat-item {{
            display: flex;
            align-items: center;
            gap: 5px;
            font-size: 0.95em;
            color: #666;
            background: rgba(255, 255, 255, 0.7);
            padding: 5px 12px;
            border-radius: 20px;
        }}

        .topics {{
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
            margin: 15px 0;
        }}

        .topic-tag {{
            background: linear-gradient(45deg, #667eea, #764ba2);
            color: white;
            padding: 4px 12px;
            border-radius: 15px;
            font-size: 0.85em;
            font-weight: 500;
        }}

        .language-tag {{
            background: linear-gradient(45deg, #667eea, #764ba2);
            color: white;
            padding: 3px 10px;
            border-radius: 12px;
            font-size: 0.85em;
            font-weight: 500;
        }}

        .clone-urls {{
            margin-top: 15px;
        }}

        .clone-url {{
            background: #f8f9fa;
            padding: 8px 12px;
            border-radius: 8px;
            margin: 5px 0;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            color: #495057;
            word-break: break-all;
        }}

        .clone-label {{
            font-weight: bold;
            color: #667eea;
            margin-right: 8px;
        }}

        .badge {{
            display: inline-block;
            background: #dc3545;
            color: white;
            padding: 3px 8px;
            border-radius: 10px;
            font-size: 0.75em;
            font-weight: bold;
            margin-left: 10px;
        }}

        .badge.archived {{ background: #fd7e14; }}
        .badge.private {{ background: #dc3545; }}

        .footer {{
            text-align: center;
            padding: 20px;
            color: rgba(255, 255, 255, 0.9);
            margin-top: 40px;
            font-size: 0.95em;
        }}

        @media (max-width: 768px) {{
            .header h1 {{
                font-size: 2em;
            }}

            .user-info {{
                flex-direction: column;
            }}

            .stats {{
                flex-direction: column;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🍴 Forked Repositories</h1>
            <div class="user-info">
                <img src="{self.user.avatar_url}" alt="{self.user.login}" class="user-avatar">
                <div>
                    <h2>{self.user.name or self.user.login}</h2>
                    <p>@{self.user.login}</p>
                    <p>Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}</p>
                </div>
            </div>
        </div>

        <div class="stats-card">
            <div class="stat-number">{len(forked_repos)}</div>
            <div class="stat-label">Forked Repositories</div>
        </div>
        """

        # Add all forked repositories
        for repo in sorted_repos:
            parent = repo['parent']
            badges = []
            if repo['is_archived']:
                badges.append('<span class="badge archived">Archived</span>')
            if repo['is_private']:
                badges.append('<span class="badge private">Private</span>')
            badges_html = ''.join(badges)

            html_content += f"""
        <div class="repo-card">
            <div class="repo-header">
                <div class="repo-title">{repo['name']}{badges_html}</div>
            </div>
            """

            if parent:
                topics_html = ''.join([f'<span class="topic-tag">{topic}</span>' for topic in parent['topics'][:8]])

                html_content += f"""
            <div class="section-title">📦 Parent Repository</div>
            <div class="parent-section">
                <div class="repo-name">
                    <a href="{parent['url']}" target="_blank" style="color: #2c3e50; text-decoration: none;">{parent['full_name']}</a>
                </div>
                <div class="repo-owner">
                    <img src="{parent['owner']['avatar_url']}" alt="{parent['owner']['login']}" class="avatar">
                    <a href="{parent['owner']['html_url']}" target="_blank" class="owner-name">@{parent['owner']['login']}</a>
                </div>
                <div class="description">{parent['description']}</div>
                <div class="stats">
                    <div class="stat-item">⭐ {parent['stars']:,} stars</div>
                    <div class="stat-item">🍴 {parent['forks']:,} forks</div>
                    <div class="stat-item">👁️ {parent['watchers']:,} watchers</div>
                    {f'<span class="language-tag">{parent["language"]}</span>' if parent['language'] and parent['language'] != 'Unknown' else ''}
                    <div class="stat-item">📜 {parent['license']}</div>
                </div>
                {f'<div class="topics">{topics_html}</div>' if topics_html else ''}
                <div class="clone-urls">
                    <div class="clone-url"><span class="clone-label">HTTPS:</span>{parent['clone_url']}</div>
                    <div class="clone-url"><span class="clone-label">SSH:</span>{parent['ssh_url']}</div>
                </div>
            </div>
                """
            else:
                html_content += """
            <div class="section-title">📦 Parent Repository</div>
            <div class="parent-section">
                <div class="description">⚠️ Parent repository information not available (may have been deleted or made private)</div>
            </div>
                """

            html_content += f"""
            <div class="section-title">🍴 Your Fork</div>
            <div class="fork-section">
                <div class="repo-name">
                    <a href="{repo['url']}" target="_blank" style="color: #2c3e50; text-decoration: none;">{repo['full_name']}</a>
                </div>
                <div class="description">{repo['description']}</div>
                <div class="stats">
                    <div class="stat-item">⭐ {repo['stars']:,} stars</div>
                    <div class="stat-item">🍴 {repo['forks']:,} forks</div>
                    <div class="stat-item">👁️ {repo['watchers']:,} watchers</div>
                    {f'<span class="language-tag">{repo["language"]}</span>' if repo['language'] and repo['language'] != 'Unknown' else ''}
                    <div class="stat-item">🔒 {'Private' if repo['is_private'] else 'Public'}</div>
                </div>
                <div class="clone-urls">
                    <div class="clone-url"><span class="clone-label">HTTPS:</span>{repo['clone_url']}</div>
                    <div class="clone-url"><span class="clone-label">SSH:</span>{repo['ssh_url']}</div>
                </div>
            </div>
        </div>
            """

        html_content += f"""
        <div class="footer">
            <p>Generated by GitHub Forks Lister | {len(forked_repos)} forked repositories</p>
        </div>
    </div>
</body>
</html>
        """

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)

        return filepath

    def save_json_data(self, forked_repos: List[Dict[str, Any]], output_dir: str) -> str:
        """
        Save all data to JSON file.

        Args:
            forked_repos: List of forked repositories
            output_dir: Output directory

        Returns:
            Path to the saved JSON file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"github_forks_list_{timestamp}.json"
        filepath = os.path.join(output_dir, filename)

        data = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'user': {
                    'login': self.user.login,
                    'name': self.user.name,
                    'avatar_url': self.user.avatar_url
                },
                'total_forks': len(forked_repos)
            },
            'forked_repositories': forked_repos
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return filepath

    def list_forks(self, output_dir: str = "./output", generate_html: bool = False) -> Dict[str, Any]:
        """
        Main function to list forked repositories.

        Args:
            output_dir: Directory to save results
            generate_html: Whether to generate HTML report (default: False, generates Markdown)

        Returns:
            Dictionary containing results
        """
        # Ensure output directory exists
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        print(f"🔍 Listing forks for: {self.user.login}")
        print("=" * 60)

        # Get forked repositories
        forked_repos = self.get_forked_repositories()

        if not forked_repos:
            print("\n❌ No forked repositories found.")
            return {
                'forked_repos': [],
                'json_file': None,
                'report_file': None
            }

        # Save JSON data
        print("\n💾 Saving JSON data...")
        json_file = self.save_json_data(forked_repos, output_dir)
        print(f"📄 JSON saved: {json_file}")

        # Generate report
        print(f"\n📝 Generating {'HTML' if generate_html else 'Markdown'} report...")
        if generate_html:
            report_file = self.generate_html_report(forked_repos, output_dir)
            print(f"🌐 HTML report saved: {report_file}")
        else:
            report_file = self.generate_markdown_report(forked_repos, output_dir)
            print(f"📄 Markdown report saved: {report_file}")

        # Print summary
        print("\n" + "=" * 60)
        print("📋 SUMMARY")
        print("=" * 60)
        print(f"🍴 Total Forked Repositories: {len(forked_repos)}")
        print("\n📚 Your Forks:")
        for repo in forked_repos[:10]:  # Show first 10
            parent_name = repo['parent']['full_name'] if repo['parent'] else 'Unknown'
            print(f"  • {repo['name']} (from {parent_name})")
        if len(forked_repos) > 10:
            print(f"  ... and {len(forked_repos) - 10} more repositories")

        print(f"\n📁 Files generated:")
        print(f"  📄 {json_file}")
        print(f"  📄 {report_file}")

        return {
            'forked_repos': forked_repos,
            'json_file': json_file,
            'report_file': report_file
        }


def list_forks(output_dir: str = "./output", generate_html: bool = False) -> None:
    """
    Main function to list forked repositories.

    Args:
        output_dir: Directory to save results
        generate_html: Whether to generate HTML report
    """
    # Get credentials from environment
    github_token = os.getenv('GITHUB_TOKEN')
    github_username = os.getenv('GITHUB_USERNAME')

    if not github_token:
        raise ValueError("GITHUB_TOKEN environment variable is required")
    if not github_username:
        raise ValueError("GITHUB_USERNAME environment variable is required")

    # Create lister and run
    lister = GitHubForksLister(github_token, github_username)
    lister.list_forks(output_dir, generate_html)


def main():
    """Command-line interface for the forks lister."""
    parser = argparse.ArgumentParser(
        description="GitHub Forked Repositories Lister",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python github_list_forks.py
  python github_list_forks.py --html
  python github_list_forks.py --output-dir ~/reports --html

Environment Variables:
  GITHUB_TOKEN    - Your GitHub personal access token (required)
  GITHUB_USERNAME - Your GitHub username (required)
        """
    )

    parser.add_argument(
        '--output-dir',
        default='./output',
        help='Output directory for reports (default: ./output)'
    )

    parser.add_argument(
        '--html',
        action='store_true',
        help='Generate HTML report instead of Markdown (default: Markdown)'
    )

    args = parser.parse_args()

    try:
        list_forks(args.output_dir, args.html)
    except ValueError as e:
        print(f"❌ Error: {e}")
        exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        exit(1)


if __name__ == "__main__":
    main()
