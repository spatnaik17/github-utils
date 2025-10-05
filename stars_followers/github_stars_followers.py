#!/usr/bin/env python3
"""
GitHub Starred Repositories and Followed Contributors Analyzer
Comprehensive analysis of starred repositories and followed contributors.

Requirements:
- pip install PyGithub
- GitHub personal access token with read permissions

Features:
- List all starred repositories with detailed information
- List all followed contributors with their profiles
- Generate detailed statistics and rankings
- Export data to JSON format and HTML report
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


class GitHubStarsFollowersAnalyzer:
    """GitHub starred repositories and followed contributors analyzer."""

    def __init__(self, github_token: str, username: str):
        """
        Initialize the analyzer.

        Args:
            github_token: GitHub personal access token
            username: GitHub username
        """
        self.token = github_token
        self.username = username
        self.github = Github(github_token)
        self.user = self.github.get_user()

    def get_starred_repositories(self) -> List[Dict[str, Any]]:
        """
        Get all starred repositories with detailed information.

        Returns:
            List of dictionaries containing starred repository information
        """
        print("📌 Fetching starred repositories...")
        starred_repos = []

        for repo in self.user.get_starred():
            try:
                # Get parent repository if this is a fork
                parent_info = None
                if repo.fork and repo.parent:
                    parent_info = {
                        'name': repo.parent.full_name,
                        'url': repo.parent.html_url,
                        'stars': repo.parent.stargazers_count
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
                    'is_fork': repo.fork,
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

                starred_repos.append(repo_info)
                print(f"  ⭐ {repo.full_name} ({repo.stargazers_count} stars)")

            except Exception as e:
                print(f"  ❌ Error processing {repo.full_name}: {e}")
                continue

        print(f"📌 Found {len(starred_repos)} starred repositories")
        return starred_repos

    def get_followed_users(self) -> List[Dict[str, Any]]:
        """
        Get all followed users with detailed information.

        Returns:
            List of dictionaries containing followed user information
        """
        print("👥 Fetching followed users...")
        followed_users = []

        for user in self.user.get_following():
            try:
                # Get user's top repositories
                top_repos = []
                try:
                    repos = list(user.get_repos(type='owner', sort='updated'))[:5]  # Top 5 repos
                    for repo in repos:
                        top_repos.append({
                            'name': repo.name,
                            'full_name': repo.full_name,
                            'description': repo.description or 'No description',
                            'url': repo.html_url,
                            'language': repo.language,
                            'stars': repo.stargazers_count,
                            'forks': repo.forks_count,
                            'updated_at': repo.updated_at.isoformat()
                        })
                except:
                    top_repos = []

                user_info = {
                    'login': user.login,
                    'name': user.name or user.login,
                    'bio': user.bio or 'No bio available',
                    'avatar_url': user.avatar_url,
                    'html_url': user.html_url,
                    'blog': user.blog,
                    'location': user.location,
                    'email': user.email,
                    'company': user.company,
                    'twitter_username': user.twitter_username,
                    'type': user.type,
                    'public_repos': user.public_repos,
                    'public_gists': user.public_gists,
                    'followers': user.followers,
                    'following': user.following,
                    'created_at': user.created_at.isoformat(),
                    'updated_at': user.updated_at.isoformat(),
                    'top_repositories': top_repos
                }

                followed_users.append(user_info)
                print(f"  👤 {user.login} ({user.followers} followers, {user.public_repos} repos)")

            except Exception as e:
                print(f"  ❌ Error processing {user.login}: {e}")
                continue

        print(f"👥 Found {len(followed_users)} followed users")
        return followed_users

    def generate_statistics(self, starred_repos: List[Dict[str, Any]],
                          followed_users: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate basic summary information for the lists.

        Args:
            starred_repos: List of starred repositories
            followed_users: List of followed users

        Returns:
            Dictionary containing basic summary information
        """
        # Sort starred repositories by name for consistent listing
        sorted_starred_repos = sorted(starred_repos, key=lambda x: x['full_name'].lower())

        # Sort followed users by login for consistent listing
        sorted_followed_users = sorted(followed_users, key=lambda x: x['login'].lower())

        # Basic counts only
        starred_stats = {
            'total_count': len(starred_repos),
            'repositories': sorted_starred_repos
        }

        followed_stats = {
            'total_count': len(followed_users),
            'users': sorted_followed_users
        }

        return {
            'starred_repositories': starred_stats,
            'followed_users': followed_stats,
            'generation_time': datetime.now().isoformat(),
            'analyzer_user': {
                'login': self.user.login,
                'name': self.user.name,
                'avatar_url': self.user.avatar_url
            }
        }

    def generate_html_report(self, starred_repos: List[Dict[str, Any]],
                           followed_users: List[Dict[str, Any]],
                           statistics: Dict[str, Any],
                           output_dir: str) -> str:
        """
        Generate a beautiful HTML report.

        Args:
            starred_repos: List of starred repositories
            followed_users: List of followed users
            statistics: Statistics dictionary
            output_dir: Output directory

        Returns:
            Path to the generated HTML file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"github_stars_followers_{timestamp}.html"
        filepath = os.path.join(output_dir, filename)

        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GitHub Stars & Followers - {self.user.login}</title>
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
        }}

        .container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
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

        .user-details h2 {{
            color: #2c3e50;
            margin-bottom: 5px;
        }}

        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}

        .stat-card {{
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
            backdrop-filter: blur(10px);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }}

        .stat-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
        }}

        .stat-card h3 {{
            color: #2c3e50;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
            font-size: 1.4em;
        }}

        .stat-number {{
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
            margin-bottom: 5px;
        }}

        .stat-label {{
            color: #7f8c8d;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}

        .section {{
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 30px;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
            backdrop-filter: blur(10px);
        }}

        .section h2 {{
            color: #2c3e50;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 3px solid #667eea;
            font-size: 1.8em;
        }}

        .repo-grid, .user-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }}

        .repo-card, .user-card {{
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
            border-radius: 12px;
            padding: 20px;
            border-left: 4px solid #667eea;
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
        }}

        .repo-card:hover, .user-card:hover {{
            transform: translateY(-3px);
            box-shadow: 0 10px 25px rgba(102, 126, 234, 0.3);
            border-left-color: #764ba2;
        }}

        .repo-header, .user-header {{
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 10px;
        }}

        .repo-name, .user-name {{
            font-weight: bold;
            color: #2c3e50;
            font-size: 1.1em;
        }}

        .repo-owner, .user-login {{
            color: #667eea;
            font-size: 0.9em;
        }}

        .repo-description, .user-bio {{
            color: #555;
            margin-bottom: 15px;
            line-height: 1.5;
        }}

        .repo-stats, .user-stats {{
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
            margin-bottom: 10px;
        }}

        .stat-item {{
            display: flex;
            align-items: center;
            gap: 5px;
            font-size: 0.85em;
            color: #666;
        }}

        .language-tag, .topic-tag {{
            background: linear-gradient(45deg, #667eea, #764ba2);
            color: white;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 0.75em;
            font-weight: 500;
        }}

        .topics {{
            display: flex;
            gap: 5px;
            flex-wrap: wrap;
            margin-top: 10px;
        }}

        .avatar {{
            width: 40px;
            height: 40px;
            border-radius: 50%;
            border: 2px solid #667eea;
        }}

        .languages-chart {{
            margin-top: 20px;
        }}

        .language-bar {{
            background: #f8f9fa;
            border-radius: 10px;
            margin-bottom: 8px;
            overflow: hidden;
        }}

        .language-fill {{
            height: 25px;
            background: linear-gradient(45deg, #667eea, #764ba2);
            display: flex;
            align-items: center;
            padding: 0 10px;
            color: white;
            font-size: 0.85em;
            font-weight: 500;
        }}

        .footer {{
            text-align: center;
            padding: 20px;
            color: rgba(255, 255, 255, 0.8);
            margin-top: 40px;
        }}

        @media (max-width: 768px) {{
            .container {{
                padding: 10px;
            }}

            .header h1 {{
                font-size: 2em;
            }}

            .stats-grid {{
                grid-template-columns: 1fr;
            }}

            .repo-grid, .user-grid {{
                grid-template-columns: 1fr;
            }}

            .user-info {{
                flex-direction: column;
            }}
        }}

        .badge {{
            display: inline-block;
            background: #dc3545;
            color: white;
            padding: 2px 6px;
            border-radius: 8px;
            font-size: 0.7em;
            font-weight: bold;
            margin-left: 5px;
        }}

        .badge.fork {{ background: #6c757d; }}
        .badge.archived {{ background: #fd7e14; }}
        .badge.private {{ background: #dc3545; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🌟 GitHub Stars & Followers Analysis</h1>
            <div class="user-info">
                <img src="{statistics['analyzer_user']['avatar_url']}" alt="{statistics['analyzer_user']['login']}" class="user-avatar">
                <div class="user-details">
                    <h2>{statistics['analyzer_user']['name'] or statistics['analyzer_user']['login']}</h2>
                    <p>@{statistics['analyzer_user']['login']}</p>
                    <p>Generated on {datetime.fromisoformat(statistics['generation_time']).strftime('%B %d, %Y at %H:%M')}</p>
                </div>
            </div>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <h3>⭐ Starred Repositories</h3>
                <div class="stat-number">{statistics['starred_repositories']['total_count']}</div>
                <div class="stat-label">Repositories Starred</div>
            </div>
            <div class="stat-card">
                <h3>👥 Followed Users</h3>
                <div class="stat-number">{statistics['followed_users']['total_count']}</div>
                <div class="stat-label">Users Following</div>
            </div>
        </div>

        <div class="section">
            <h2>⭐ Starred Repositories</h2>
            <div class="repo-grid">
        """

        # Add all starred repositories
        for repo in statistics['starred_repositories']['repositories']:
            badges = []
            if repo['is_fork']:
                badges.append('<span class="badge fork">Fork</span>')
            if repo['is_archived']:
                badges.append('<span class="badge archived">Archived</span>')
            if repo['is_private']:
                badges.append('<span class="badge private">Private</span>')

            badges_html = ''.join(badges)

            topics_html = ''.join([f'<span class="topic-tag">{topic}</span>' for topic in repo['topics'][:5]])

            html_content += f"""
            <div class="repo-card">
                <div class="repo-header">
                    <img src="{repo['owner']['avatar_url']}" alt="{repo['owner']['login']}" class="avatar">
                    <div>
                        <div class="repo-name">{repo['name']}{badges_html}</div>
                        <div class="repo-owner">{repo['owner']['login']}</div>
                    </div>
                </div>
                <div class="repo-description">{repo['description']}</div>
                <div class="repo-stats">
                    <div class="stat-item">⭐ {repo['stars']:,}</div>
                    <div class="stat-item">🍴 {repo['forks']:,}</div>
                    <div class="stat-item">👁️ {repo['watchers']:,}</div>
                    {f'<span class="language-tag">{repo["language"]}</span>' if repo['language'] and repo['language'] != 'Unknown' else ''}
                </div>
                {f'<div class="topics">{topics_html}</div>' if topics_html else ''}
            </div>
            """

        html_content += """
            </div>
        </div>

        <div class="section">
            <h2>👥 Followed Users</h2>
            <div class="user-grid">
        """

        # Add all followed users
        for user in statistics['followed_users']['users']:
            html_content += f"""
            <div class="user-card">
                <div class="user-header">
                    <img src="{user['avatar_url']}" alt="{user['login']}" class="avatar">
                    <div>
                        <div class="user-name">{user['name']}</div>
                        <div class="user-login">@{user['login']}</div>
                    </div>
                </div>
                <div class="user-bio">{user['bio']}</div>
                <div class="user-stats">
                    <div class="stat-item">👥 {user['followers']:,} followers</div>
                    <div class="stat-item">📚 {user['public_repos']:,} repos</div>
                    <div class="stat-item">📝 {user['public_gists']:,} gists</div>
                    {f'<div class="stat-item">🏢 {user["company"]}</div>' if user['company'] else ''}
                    {f'<div class="stat-item">📍 {user["location"]}</div>' if user['location'] else ''}
                </div>
            </div>
            """

        html_content += f"""
            </div>
        </div>

        <div class="footer">
            <p>Generated by GitHub Stars & Followers Analyzer | {len(starred_repos)} starred repositories, {len(followed_users)} followed users</p>
        </div>
    </div>
</body>
</html>
        """

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)

        return filepath

    def save_json_data(self, starred_repos: List[Dict[str, Any]],
                      followed_users: List[Dict[str, Any]],
                      statistics: Dict[str, Any],
                      output_dir: str) -> str:
        """
        Save all data to JSON file.

        Args:
            starred_repos: List of starred repositories
            followed_users: List of followed users
            statistics: Statistics dictionary
            output_dir: Output directory

        Returns:
            Path to the saved JSON file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"github_stars_followers_{timestamp}.json"
        filepath = os.path.join(output_dir, filename)

        data = {
            'metadata': {
                'generated_at': statistics['generation_time'],
                'user': statistics['analyzer_user'],
                'total_starred_repos': len(starred_repos),
                'total_followed_users': len(followed_users)
            },
            'starred_repositories': starred_repos,
            'followed_users': followed_users,
            'statistics': statistics
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return filepath

    def analyze_stars_and_followers(self, output_dir: str = "./output") -> Dict[str, Any]:
        """
        Main analysis function to process starred repositories and followed users.

        Args:
            output_dir: Directory to save analysis results

        Returns:
            Dictionary containing analysis results
        """
        # Ensure output directory exists
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        print(f"🔍 Analyzing stars and followers for: {self.user.login}")
        print("=" * 60)

        # Get data
        starred_repos = self.get_starred_repositories()
        followed_users = self.get_followed_users()

        # Generate statistics
        print("\n📊 Generating statistics...")
        statistics = self.generate_statistics(starred_repos, followed_users)

        # Save JSON data
        print("\n💾 Saving JSON data...")
        json_file = self.save_json_data(starred_repos, followed_users, statistics, output_dir)
        print(f"📄 JSON saved: {json_file}")

        # Generate HTML report
        print("\n🎨 Generating HTML report...")
        html_file = self.generate_html_report(starred_repos, followed_users, statistics, output_dir)
        print(f"🌐 HTML report saved: {html_file}")

        # Print summary
        print("\n" + "=" * 60)
        print("📋 SUMMARY")
        print("=" * 60)
        print(f"⭐ Starred Repositories: {len(starred_repos)}")
        print("\n📚 Your Starred Repositories:")
        for repo in statistics['starred_repositories']['repositories'][:10]:  # Show first 10
            print(f"  • {repo['full_name']} ({repo['stars']} ⭐)")
        if len(starred_repos) > 10:
            print(f"  ... and {len(starred_repos) - 10} more repositories")

        print(f"\n👥 Followed Users: {len(followed_users)}")
        print("\n👤 Users You Follow:")
        for user in statistics['followed_users']['users'][:10]:  # Show first 10
            print(f"  • {user['login']} ({user['name']}) - {user['followers']} followers")
        if len(followed_users) > 10:
            print(f"  ... and {len(followed_users) - 10} more users")

        print(f"\n📁 Files generated:")
        print(f"  📄 {json_file}")
        print(f"  🌐 {html_file}")

        return {
            'starred_repos': starred_repos,
            'followed_users': followed_users,
            'statistics': statistics,
            'json_file': json_file,
            'html_file': html_file
        }


def analyze_stars_and_followers(output_dir: str = "./output") -> None:
    """
    Main function to analyze starred repositories and followed users.

    Args:
        output_dir: Directory to save analysis results
    """
    # Get credentials from environment
    github_token = os.getenv('GITHUB_TOKEN')
    github_username = os.getenv('GITHUB_USERNAME')

    if not github_token:
        raise ValueError("GITHUB_TOKEN environment variable is required")
    if not github_username:
        raise ValueError("GITHUB_USERNAME environment variable is required")

    # Create analyzer and run analysis
    analyzer = GitHubStarsFollowersAnalyzer(github_token, github_username)
    analyzer.analyze_stars_and_followers(output_dir)


def main():
    """Command-line interface for the analyzer."""
    parser = argparse.ArgumentParser(
        description="GitHub Starred Repositories and Followed Contributors Analyzer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python github_stars_followers.py
  python github_stars_followers.py --output-dir ~/reports

Environment Variables:
  GITHUB_TOKEN    - Your GitHub personal access token (required)
  GITHUB_USERNAME - Your GitHub username (required)
        """
    )

    parser.add_argument(
        '--output-dir',
        default='./output',
        help='Output directory for analysis results (default: ./output)'
    )

    args = parser.parse_args()

    try:
        analyze_stars_and_followers(args.output_dir)
    except ValueError as e:
        print(f"❌ Error: {e}")
        exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        exit(1)


if __name__ == "__main__":
    main()
