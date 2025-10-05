#!/usr/bin/env python3
"""
GitHub Following Repositories Analyzer
Comprehensive analysis of all repositories from users and organizations you follow.

Requirements:
- pip install PyGithub
- GitHub personal access token with read permissions

Features:
- List all repositories from users/organizations you follow
- Detailed repository information including description, stats, and metadata
- Filter by repository type (owned/forked), activity, language
- Generate detailed HTML report and JSON export
- Console listing with detailed information
- Professional responsive HTML interface
"""

import os
import json
import argparse
from typing import Dict, List, Optional, Any, Set
from datetime import datetime, timedelta
try:
    from github import Github
except Exception:  # PyGithub may be unavailable in test environments
    class Github:  # type: ignore
        pass
from pathlib import Path


class GitHubFollowingReposAnalyzer:
    """GitHub following repositories analyzer."""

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

    def get_followed_users(self) -> List[Dict[str, Any]]:
        """
        Get all users/organizations you're following.

        Returns:
            List of dictionaries containing user information
        """
        print("👥 Fetching users you're following...")
        followed_users = []

        for user in self.user.get_following():
            try:
                user_info = {
                    'login': user.login,
                    'name': user.name or user.login,
                    'type': user.type,
                    'avatar_url': user.avatar_url,
                    'html_url': user.html_url,
                    'bio': user.bio or 'No bio available',
                    'location': user.location,
                    'company': user.company,
                    'blog': user.blog,
                    'public_repos': user.public_repos,
                    'followers': user.followers,
                    'following': user.following,
                    'created_at': user.created_at.isoformat(),
                    'updated_at': user.updated_at.isoformat()
                }

                followed_users.append(user_info)
                print(f"  👤 {user.login} ({user.type}) - {user.public_repos} repos")

            except Exception as e:
                print(f"  ❌ Error processing {user.login}: {e}")
                continue

        print(f"👥 Found {len(followed_users)} followed users/organizations")
        return followed_users

    def get_repositories_from_users(self, followed_users: List[Dict[str, Any]],
                                   repo_type: str = "all",
                                   include_forks: bool = True,
                                   min_stars: int = 0,
                                   language_filter: Optional[str] = None,
                                   days_since_update: Optional[int] = None) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get all repositories from followed users with filtering options.

        Args:
            followed_users: List of followed users
            repo_type: Type of repositories ('owned', 'forked', 'all')
            include_forks: Whether to include forked repositories
            min_stars: Minimum number of stars
            language_filter: Filter by programming language
            days_since_update: Only repos updated within X days

        Returns:
            Dictionary mapping user login to their repositories
        """
        print(f"\n📚 Fetching repositories from {len(followed_users)} users...")
        print(f"   Filters: type={repo_type}, include_forks={include_forks}, min_stars={min_stars}")
        if language_filter:
            print(f"   Language: {language_filter}")
        if days_since_update:
            print(f"   Updated within: {days_since_update} days")

        user_repositories = {}
        total_repos = 0
        cutoff_date = None

        if days_since_update:
            cutoff_date = datetime.now() - timedelta(days=days_since_update)

        for user_info in followed_users:
            user_login = user_info['login']
            print(f"\n  🔍 Fetching repos from {user_login}...")

            try:
                user = self.github.get_user(user_login)
                repos = []

                # Get repositories based on type
                if repo_type == "owned":
                    user_repos = user.get_repos(type='owner')
                elif repo_type == "forked":
                    user_repos = user.get_repos(type='forks')
                else:  # all
                    user_repos = user.get_repos(type='all')

                for repo in user_repos:
                    try:
                        # Apply filters
                        if not include_forks and repo.fork:
                            continue

                        if repo.stargazers_count < min_stars:
                            continue

                        if language_filter and repo.language != language_filter:
                            continue

                        if cutoff_date and repo.updated_at < cutoff_date:
                            continue

                        # Get parent repository if this is a fork
                        parent_info = None
                        if repo.fork and repo.parent:
                            try:
                                parent_info = {
                                    'name': repo.parent.full_name,
                                    'url': repo.parent.html_url,
                                    'stars': repo.parent.stargazers_count
                                }
                            except:
                                parent_info = None

                        # Get repository languages
                        languages = []
                        try:
                            repo_languages = repo.get_languages()
                            languages = list(repo_languages.keys())
                        except:
                            languages = [repo.language] if repo.language else []

                        # Get recent releases
                        latest_release = None
                        try:
                            releases = list(repo.get_releases())
                            if releases:
                                latest_release = {
                                    'tag_name': releases[0].tag_name,
                                    'name': releases[0].name or releases[0].tag_name,
                                    'published_at': releases[0].published_at.isoformat() if releases[0].published_at else None,
                                    'url': releases[0].html_url
                                }
                        except:
                            latest_release = None

                        repo_info = {
                            'name': repo.name,
                            'full_name': repo.full_name,
                            'description': repo.description or 'No description available',
                            'url': repo.html_url,
                            'clone_url': repo.clone_url,
                            'ssh_url': repo.ssh_url,
                            'homepage': repo.homepage,
                            'is_private': repo.private,
                            'is_fork': repo.fork,
                            'is_archived': repo.archived,
                            'is_disabled': repo.disabled,
                            'language': repo.language or 'Unknown',
                            'languages': languages,
                            'size_kb': repo.size,
                            'stars': repo.stargazers_count,
                            'forks': repo.forks_count,
                            'watchers': repo.watchers_count,
                            'open_issues': repo.open_issues_count,
                            'has_issues': repo.has_issues,
                            'has_projects': repo.has_projects,
                            'has_wiki': repo.has_wiki,
                            'has_pages': repo.has_pages,
                            'created_at': repo.created_at.isoformat(),
                            'updated_at': repo.updated_at.isoformat(),
                            'pushed_at': repo.pushed_at.isoformat() if repo.pushed_at else None,
                            'default_branch': repo.default_branch,
                            'topics': list(repo.topics),
                            'license': repo.license.name if repo.license else 'No license',
                            'parent': parent_info,
                            'latest_release': latest_release,
                            'owner': {
                                'login': repo.owner.login,
                                'avatar_url': repo.owner.avatar_url,
                                'html_url': repo.owner.html_url,
                                'type': repo.owner.type
                            }
                        }

                        repos.append(repo_info)

                    except Exception as e:
                        print(f"    ❌ Error processing repo {repo.name}: {e}")
                        continue

                if repos:
                    # Sort repositories by stars (descending) then by name
                    repos.sort(key=lambda x: (-x['stars'], x['name'].lower()))
                    user_repositories[user_login] = repos
                    total_repos += len(repos)
                    print(f"    ✅ Found {len(repos)} repositories")
                else:
                    print(f"    ℹ️  No repositories found matching criteria")

            except Exception as e:
                print(f"    ❌ Error fetching repos from {user_login}: {e}")
                continue

        print(f"\n📚 Total repositories found: {total_repos} from {len(user_repositories)} users")
        return user_repositories

    def generate_summary_data(self, user_repositories: Dict[str, List[Dict[str, Any]]],
                            followed_users: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate summary information.

        Args:
            user_repositories: Dictionary mapping user login to repositories
            followed_users: List of followed users

        Returns:
            Dictionary containing summary information
        """
        # Flatten all repositories for analysis
        all_repos = []
        for repos in user_repositories.values():
            all_repos.extend(repos)

        # Language distribution
        languages = {}
        for repo in all_repos:
            if repo['language'] and repo['language'] != 'Unknown':
                languages[repo['language']] = languages.get(repo['language'], 0) + 1

        # Repository types
        owned_count = sum(1 for repo in all_repos if not repo['is_fork'])
        fork_count = sum(1 for repo in all_repos if repo['is_fork'])
        archived_count = sum(1 for repo in all_repos if repo['is_archived'])
        private_count = sum(1 for repo in all_repos if repo['is_private'])

        # User types
        user_types = {}
        for user in followed_users:
            user_type = user['type']
            user_types[user_type] = user_types.get(user_type, 0) + 1

        return {
            'summary': {
                'total_repositories': len(all_repos),
                'total_users': len(followed_users),
                'users_with_repos': len(user_repositories),
                'total_stars': sum(repo['stars'] for repo in all_repos),
                'total_forks': sum(repo['forks'] for repo in all_repos),
                'languages': dict(sorted(languages.items(), key=lambda x: x[1], reverse=True)),
                'repository_types': {
                    'owned': owned_count,
                    'forked': fork_count,
                    'archived': archived_count,
                    'private': private_count
                },
                'user_types': user_types
            },
            'user_repositories': user_repositories,
            'followed_users': {user['login']: user for user in followed_users},
            'generation_time': datetime.now().isoformat(),
            'analyzer_user': {
                'login': self.user.login,
                'name': self.user.name,
                'avatar_url': self.user.avatar_url
            }
        }

    def generate_html_report(self, summary_data: Dict[str, Any], output_dir: str) -> str:
        """
        Generate a beautiful HTML report.

        Args:
            summary_data: Summary data dictionary
            output_dir: Output directory

        Returns:
            Path to the generated HTML file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"following_repositories_{timestamp}.html"
        filepath = os.path.join(output_dir, filename)

        user_repositories = summary_data['user_repositories']
        followed_users = summary_data['followed_users']
        summary = summary_data['summary']

        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Following Repositories - {self.user.login}</title>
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
            background: linear-gradient(135deg, #2563eb 0%, #7c3aed 100%);
            min-height: 100vh;
        }}

        .container {{
            max-width: 1400px;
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
            background: linear-gradient(45deg, #2563eb, #7c3aed);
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
            border: 3px solid #2563eb;
        }}

        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}

        .stat-card {{
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
            backdrop-filter: blur(10px);
            transition: transform 0.3s ease;
        }}

        .stat-card:hover {{
            transform: translateY(-3px);
        }}

        .stat-card h3 {{
            color: #2c3e50;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #2563eb;
        }}

        .stat-number {{
            font-size: 2.2em;
            font-weight: bold;
            color: #2563eb;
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
            border-bottom: 3px solid #2563eb;
            font-size: 1.8em;
        }}

        .user-section {{
            margin-bottom: 40px;
        }}

        .user-header {{
            display: flex;
            align-items: center;
            gap: 15px;
            margin-bottom: 20px;
            padding: 15px;
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
            border-radius: 10px;
            border-left: 4px solid #2563eb;
        }}

        .user-avatar-small {{
            width: 50px;
            height: 50px;
            border-radius: 50%;
            border: 2px solid #2563eb;
        }}

        .user-details h3 {{
            color: #2c3e50;
            margin-bottom: 5px;
        }}

        .user-stats {{
            display: flex;
            gap: 20px;
            flex-wrap: wrap;
            font-size: 0.9em;
            color: #666;
        }}

        .repo-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
            gap: 20px;
        }}

        .repo-card {{
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
            border-radius: 12px;
            padding: 20px;
            border-left: 4px solid #2563eb;
            transition: all 0.3s ease;
            position: relative;
        }}

        .repo-card:hover {{
            transform: translateY(-3px);
            box-shadow: 0 10px 25px rgba(37, 99, 235, 0.3);
            border-left-color: #7c3aed;
        }}

        .repo-header {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 10px;
        }}

        .repo-name {{
            font-weight: bold;
            color: #2c3e50;
            font-size: 1.1em;
        }}

        .repo-stats {{
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
            margin-bottom: 15px;
        }}

        .stat-item {{
            display: flex;
            align-items: center;
            gap: 5px;
            font-size: 0.85em;
            color: #666;
        }}

        .language-tag {{
            background: linear-gradient(45deg, #2563eb, #7c3aed);
            color: white;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 0.75em;
            font-weight: 500;
        }}

        .topic-tag {{
            background: linear-gradient(45deg, #10b981, #059669);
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

        .badge {{
            display: inline-block;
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

        .repo-description {{
            color: #555;
            margin-bottom: 15px;
            line-height: 1.5;
        }}

        .no-repos {{
            text-align: center;
            color: #7f8c8d;
            font-style: italic;
            padding: 20px;
        }}

        @media (max-width: 768px) {{
            .container {{
                padding: 10px;
            }}

            .repo-grid {{
                grid-template-columns: 1fr;
            }}

            .user-header {{
                flex-direction: column;
                text-align: center;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📚 Following Repositories Analysis</h1>
            <div class="user-info">
                <img src="{summary_data['analyzer_user']['avatar_url']}" alt="{summary_data['analyzer_user']['login']}" class="user-avatar">
                <div class="user-details">
                    <h2>{summary_data['analyzer_user']['name'] or summary_data['analyzer_user']['login']}</h2>
                    <p>@{summary_data['analyzer_user']['login']}</p>
                    <p>Generated on {datetime.fromisoformat(summary_data['generation_time']).strftime('%B %d, %Y at %H:%M')}</p>
                </div>
            </div>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <h3>👥 Followed Users</h3>
                <div class="stat-number">{summary['total_users']}</div>
                <div class="stat-label">Users & Organizations</div>
            </div>
            <div class="stat-card">
                <h3>📚 Total Repositories</h3>
                <div class="stat-number">{summary['total_repositories']}</div>
                <div class="stat-label">From Followed Users</div>
            </div>
            <div class="stat-card">
                <h3>⭐ Total Stars</h3>
                <div class="stat-number">{summary['total_stars']:,}</div>
                <div class="stat-label">Combined Stars</div>
            </div>
            <div class="stat-card">
                <h3>🍴 Total Forks</h3>
                <div class="stat-number">{summary['total_forks']:,}</div>
                <div class="stat-label">Combined Forks</div>
            </div>
        </div>
        """

        # Add user sections with their repositories
        for user_login, repos in user_repositories.items():
            user_info = followed_users[user_login]

            html_content += f"""
        <div class="section">
            <div class="user-section">
                <div class="user-header">
                    <img src="{user_info['avatar_url']}" alt="{user_info['login']}" class="user-avatar-small">
                    <div class="user-details">
                        <h3>{user_info['name']} (@{user_info['login']})</h3>
                        <div class="user-stats">
                            <span>📊 {user_info['type']}</span>
                            <span>📚 {len(repos)} repos shown</span>
                            <span>👥 {user_info['followers']} followers</span>
                            {f'<span>🏢 {user_info["company"]}</span>' if user_info['company'] else ''}
                            {f'<span>📍 {user_info["location"]}</span>' if user_info['location'] else ''}
                        </div>
                    </div>
                </div>
            """

            if repos:
                html_content += '<div class="repo-grid">'

                for repo in repos:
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
                            <div class="repo-name">{repo['name']}{badges_html}</div>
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

                html_content += '</div>'
            else:
                html_content += '<div class="no-repos">No repositories found matching the criteria</div>'

            html_content += '</div></div>'

        html_content += f"""
        <div class="footer" style="text-align: center; padding: 20px; color: rgba(255, 255, 255, 0.8); margin-top: 40px;">
            <p>Generated by Following Repositories Analyzer | {summary['total_repositories']} repositories from {summary['users_with_repos']} users</p>
        </div>
    </div>
</body>
</html>
        """

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)

        return filepath

    def save_json_data(self, summary_data: Dict[str, Any], output_dir: str) -> str:
        """
        Save all data to JSON file.

        Args:
            summary_data: Summary data dictionary
            output_dir: Output directory

        Returns:
            Path to the saved JSON file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"following_repositories_{timestamp}.json"
        filepath = os.path.join(output_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(summary_data, f, indent=2, ensure_ascii=False)

        return filepath

    def analyze_following_repositories(self, output_dir: str = "./output",
                                     repo_type: str = "all",
                                     include_forks: bool = True,
                                     min_stars: int = 0,
                                     language_filter: Optional[str] = None,
                                     days_since_update: Optional[int] = None) -> Dict[str, Any]:
        """
        Main analysis function to process repositories from followed users.

        Args:
            output_dir: Directory to save analysis results
            repo_type: Type of repositories ('owned', 'forked', 'all')
            include_forks: Whether to include forked repositories
            min_stars: Minimum number of stars
            language_filter: Filter by programming language
            days_since_update: Only repos updated within X days

        Returns:
            Dictionary containing analysis results
        """
        # Ensure output directory exists
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        print(f"🔍 Analyzing repositories from users you follow")
        print("=" * 60)

        # Get followed users
        followed_users = self.get_followed_users()

        if not followed_users:
            print("❌ No followed users found!")
            return {}

        # Get repositories from followed users
        user_repositories = self.get_repositories_from_users(
            followed_users, repo_type, include_forks, min_stars,
            language_filter, days_since_update
        )

        if not user_repositories:
            print("❌ No repositories found matching criteria!")
            return {}

        # Generate summary data
        print("\n📊 Generating summary data...")
        summary_data = self.generate_summary_data(user_repositories, followed_users)

        # Save JSON data
        print("\n💾 Saving JSON data...")
        json_file = self.save_json_data(summary_data, output_dir)
        print(f"📄 JSON saved: {json_file}")

        # Generate HTML report
        print("\n🎨 Generating HTML report...")
        html_file = self.generate_html_report(summary_data, output_dir)
        print(f"🌐 HTML report saved: {html_file}")

        # Print summary
        self.print_console_summary(summary_data, json_file, html_file)

        return {
            'summary_data': summary_data,
            'json_file': json_file,
            'html_file': html_file
        }

    def print_console_summary(self, summary_data: Dict[str, Any], json_file: str, html_file: str):
        """Print detailed console summary."""
        summary = summary_data['summary']
        user_repositories = summary_data['user_repositories']
        followed_users = summary_data['followed_users']

        print("\n" + "=" * 70)
        print("📋 REPOSITORIES FROM USERS YOU FOLLOW")
        print("=" * 70)
        print(f"👥 Followed Users: {summary['total_users']}")
        print(f"📚 Total Repositories: {summary['total_repositories']}")
        print(f"⭐ Total Stars: {summary['total_stars']:,}")

        print(f"\n📊 Repository Breakdown:")
        print(f"  • Owned: {summary['repository_types']['owned']}")
        print(f"  • Forked: {summary['repository_types']['forked']}")
        print(f"  • Archived: {summary['repository_types']['archived']}")

        print(f"\n🔤 Top Languages:")
        for lang, count in list(summary['languages'].items())[:5]:
            print(f"  • {lang}: {count} repositories")

        print(f"\n👥 Users with repositories ({len(user_repositories)}):")
        for user_login, repos in list(user_repositories.items())[:10]:
            user_info = followed_users[user_login]
            total_stars = sum(repo['stars'] for repo in repos)
            print(f"  • {user_info['name']} (@{user_login}): {len(repos)} repos, {total_stars:,} ⭐")

        if len(user_repositories) > 10:
            print(f"  ... and {len(user_repositories) - 10} more users")

        print(f"\n📚 Sample repositories:")
        # Show top 5 most starred repositories across all users
        all_repos = []
        for repos in user_repositories.values():
            all_repos.extend(repos)

        top_repos = sorted(all_repos, key=lambda x: x['stars'], reverse=True)[:5]
        for repo in top_repos:
            print(f"  • {repo['full_name']} ({repo['stars']} ⭐) - {repo['description'][:60]}...")

        print(f"\n📁 Files generated:")
        print(f"  📄 {json_file}")
        print(f"  🌐 {html_file}")


def analyze_following_repositories(output_dir: str = "./output",
                                 repo_type: str = "all",
                                 include_forks: bool = True,
                                 min_stars: int = 0,
                                 language_filter: Optional[str] = None,
                                 days_since_update: Optional[int] = None) -> None:
    """
    Main function to analyze repositories from followed users.

    Args:
        output_dir: Directory to save analysis results
        repo_type: Type of repositories ('owned', 'forked', 'all')
        include_forks: Whether to include forked repositories
        min_stars: Minimum number of stars
        language_filter: Filter by programming language
        days_since_update: Only repos updated within X days
    """
    # Get credentials from environment
    github_token = os.getenv('GITHUB_TOKEN')
    github_username = os.getenv('GITHUB_USERNAME')

    if not github_token:
        raise ValueError("GITHUB_TOKEN environment variable is required")
    if not github_username:
        raise ValueError("GITHUB_USERNAME environment variable is required")

    # Create analyzer and run analysis
    analyzer = GitHubFollowingReposAnalyzer(github_token, github_username)
    analyzer.analyze_following_repositories(
        output_dir, repo_type, include_forks, min_stars,
        language_filter, days_since_update
    )


def main():
    """Command-line interface for the analyzer."""
    parser = argparse.ArgumentParser(
        description="GitHub Following Repositories Analyzer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python github_following_repos.py
  python github_following_repos.py --output-dir ~/reports
  python github_following_repos.py --repo-type owned --min-stars 10
  python github_following_repos.py --language Python --days-since-update 30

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

    parser.add_argument(
        '--repo-type',
        choices=['owned', 'forked', 'all'],
        default='all',
        help='Type of repositories to include (default: all)'
    )

    parser.add_argument(
        '--include-forks',
        action='store_true',
        default=True,
        help='Include forked repositories (default: True)'
    )

    parser.add_argument(
        '--exclude-forks',
        action='store_true',
        help='Exclude forked repositories'
    )

    parser.add_argument(
        '--min-stars',
        type=int,
        default=0,
        help='Minimum number of stars (default: 0)'
    )

    parser.add_argument(
        '--language',
        help='Filter by programming language (e.g., Python, JavaScript)'
    )

    parser.add_argument(
        '--days-since-update',
        type=int,
        help='Only include repositories updated within X days'
    )

    args = parser.parse_args()

    # Handle fork inclusion logic
    include_forks = args.include_forks and not args.exclude_forks

    try:
        analyze_following_repositories(
            args.output_dir,
            args.repo_type,
            include_forks,
            args.min_stars,
            args.language,
            args.days_since_update
        )
    except ValueError as e:
        print(f"❌ Error: {e}")
        exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        exit(1)


if __name__ == "__main__":
    main()
