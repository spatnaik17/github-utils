#!/usr/bin/env python3
"""
GitHub HTML Repository Reporter
Generates a comprehensive HTML report of all GitHub repositories owned by a user.
"""

import os
import json
from github import Github
from datetime import datetime
from typing import Dict, List, Optional, Any
import html


class GitHubHTMLReporter:
    """Generate HTML reports for GitHub repositories."""

    def __init__(self, github_token: str, username: str):
        """
        Initialize the HTML reporter.

        Args:
            github_token: GitHub personal access token
            username: GitHub username
        """
        self.github = Github(github_token)
        self.username = username
        self.user = self.github.get_user()

    def get_repository_data(self) -> Dict[str, List[Dict[str, Any]]]:
        """Fetch and categorize repository data."""
        print(f"Fetching repositories for: {self.user.login}")

        owned_repos = []
        forked_repos = []
        total_stars = 0
        total_forks = 0
        languages = {}

        for repo in self.user.get_repos():
            # Basic repo info
            repo_data = {
                'name': repo.name,
                'full_name': repo.full_name,
                'description': repo.description or 'No description provided',
                'url': repo.html_url,
                'clone_url': repo.clone_url,
                'is_private': repo.private,
                'is_fork': repo.fork,
                'is_archived': repo.archived,
                'language': repo.language or 'Unknown',
                'size_kb': repo.size,
                'stars': repo.stargazers_count,
                'forks': repo.forks_count,
                'watchers': repo.watchers_count,
                'open_issues': repo.open_issues_count,
                'created_at': repo.created_at,
                'updated_at': repo.updated_at,
                'pushed_at': repo.pushed_at,
                'default_branch': repo.default_branch,
                'topics': list(repo.topics),
                'license': repo.license.name if repo.license else 'No license',
                'has_wiki': repo.has_wiki,
                'has_pages': repo.has_pages,
                'has_downloads': repo.has_downloads,
                'has_issues': repo.has_issues,
                'has_projects': repo.has_projects,
            }

            # Add parent info for forks
            if repo.fork and repo.parent:
                repo_data['parent'] = {
                    'name': repo.parent.name,
                    'full_name': repo.parent.full_name,
                    'url': repo.parent.html_url,
                    'owner': repo.parent.owner.login
                }

            # Get README content if available
            try:
                readme = repo.get_readme()
                # Limit README content to first 500 characters
                readme_content = readme.decoded_content.decode('utf-8')[:500]
                if len(readme.decoded_content.decode('utf-8')) > 500:
                    readme_content += "..."
                repo_data['readme_snippet'] = readme_content
            except:
                repo_data['readme_snippet'] = None

            # Categorize repositories
            if repo.fork:
                forked_repos.append(repo_data)
            else:
                owned_repos.append(repo_data)

            # Accumulate statistics
            total_stars += repo.stargazers_count
            total_forks += repo.forks_count

            if repo.language:
                languages[repo.language] = languages.get(repo.language, 0) + 1

            print(f"  Processed: {repo.name}")

        # Sort repositories by stars (descending) and then by name
        owned_repos.sort(key=lambda x: (-x['stars'], x['name'].lower()))
        forked_repos.sort(key=lambda x: (-x['stars'], x['name'].lower()))

        return {
            'owned': owned_repos,
            'forked': forked_repos,
            'stats': {
                'total_repositories': len(owned_repos) + len(forked_repos),
                'owned_count': len(owned_repos),
                'forked_count': len(forked_repos),
                'total_stars': total_stars,
                'total_forks': total_forks,
                'languages': languages,
                'user_info': {
                    'login': self.user.login,
                    'name': self.user.name or self.user.login,
                    'bio': self.user.bio or '',
                    'company': self.user.company or '',
                    'location': self.user.location or '',
                    'email': self.user.email or '',
                    'blog': self.user.blog or '',
                    'public_repos': self.user.public_repos,
                    'followers': self.user.followers,
                    'following': self.user.following,
                    'created_at': self.user.created_at,
                    'avatar_url': self.user.avatar_url
                }
            }
        }

    def generate_html_report(self, data: Dict[str, Any], output_file: str) -> str:
        """Generate HTML report from repository data."""

        # HTML template with embedded CSS
        html_template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GitHub Repository Report - {username}</title>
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
            background: linear-gradient(135deg, #2188ff 0%, #0366d6 100%);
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

        .user-info {{
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 20px;
            margin-top: 20px;
        }}

        .avatar {{
            width: 80px;
            height: 80px;
            border-radius: 50%;
            border: 3px solid white;
        }}

        .user-details h2 {{
            font-size: 1.5rem;
            margin-bottom: 5px;
        }}

        .user-details p {{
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
            color: #0366d6;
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
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .section-content {{
            padding: 20px;
        }}

        .repo-grid {{
            display: grid;
            gap: 20px;
        }}

        .repo-card {{
            border: 1px solid #e1e4e8;
            border-radius: 8px;
            padding: 20px;
            transition: transform 0.2s, box-shadow 0.2s;
        }}

        .repo-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}

        .repo-header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 10px;
        }}

        .repo-title {{
            font-size: 1.2rem;
            font-weight: bold;
            color: #0366d6;
            text-decoration: none;
            margin-bottom: 5px;
            display: inline-block;
        }}

        .repo-title:hover {{
            text-decoration: underline;
        }}

        .repo-badges {{
            display: flex;
            gap: 5px;
            flex-wrap: wrap;
        }}

        .badge {{
            padding: 4px 8px;
            border-radius: 15px;
            font-size: 0.75rem;
            font-weight: bold;
            text-transform: uppercase;
        }}

        .badge-private {{
            background-color: #ffeaa7;
            color: #d63031;
        }}

        .badge-fork {{
            background-color: #74b9ff;
            color: white;
        }}

        .badge-archived {{
            background-color: #636e72;
            color: white;
        }}

        .repo-description {{
            color: #586069;
            margin-bottom: 15px;
            line-height: 1.5;
        }}

        .repo-stats {{
            display: flex;
            gap: 15px;
            align-items: center;
            font-size: 0.9rem;
            color: #586069;
            margin-bottom: 10px;
        }}

        .repo-stats span {{
            display: flex;
            align-items: center;
            gap: 5px;
        }}

        .language-dot {{
            width: 12px;
            height: 12px;
            border-radius: 50%;
            display: inline-block;
        }}

        .repo-topics {{
            display: flex;
            flex-wrap: wrap;
            gap: 5px;
            margin-top: 10px;
        }}

        .topic {{
            background-color: #f1f8ff;
            color: #0366d6;
            padding: 3px 8px;
            border-radius: 15px;
            font-size: 0.75rem;
            border: 1px solid #c8e1ff;
        }}

        .parent-info {{
            background-color: #fff5b4;
            border: 1px solid #d1cc00;
            border-radius: 5px;
            padding: 10px;
            margin-top: 10px;
            font-size: 0.9rem;
        }}

        .parent-info a {{
            color: #0366d6;
            text-decoration: none;
        }}

        .parent-info a:hover {{
            text-decoration: underline;
        }}

        .readme-snippet {{
            background-color: #f6f8fa;
            border: 1px solid #e1e4e8;
            border-radius: 5px;
            padding: 10px;
            margin-top: 10px;
            font-size: 0.85rem;
            color: #586069;
            max-height: 100px;
            overflow: hidden;
        }}

        .languages-chart {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 10px;
            margin-top: 15px;
        }}

        .language-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 8px 12px;
            background-color: #f6f8fa;
            border-radius: 5px;
        }}

        .no-repos {{
            text-align: center;
            color: #586069;
            font-style: italic;
            padding: 40px;
        }}

        .footer {{
            text-align: center;
            color: #586069;
            margin-top: 40px;
            padding: 20px;
            border-top: 1px solid #e1e4e8;
        }}

        .icon {{
            width: 16px;
            height: 16px;
            fill: currentColor;
        }}

        @media (max-width: 768px) {{
            .container {{
                padding: 10px;
            }}

            .header h1 {{
                font-size: 2rem;
            }}

            .user-info {{
                flex-direction: column;
            }}

            .stats-grid {{
                grid-template-columns: repeat(2, 1fr);
            }}

            .repo-header {{
                flex-direction: column;
                align-items: flex-start;
                gap: 10px;
            }}

            .repo-stats {{
                flex-wrap: wrap;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🐙 GitHub Repository Report</h1>
            <div class="user-info">
                <img src="{avatar_url}" alt="{username}" class="avatar">
                <div class="user-details">
                    <h2>{name}</h2>
                    <p>@{username}</p>
                    {bio_html}
                    {company_html}
                    {location_html}
                </div>
            </div>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <span class="stat-number">{total_repos}</span>
                <div class="stat-label">Total Repositories</div>
            </div>
            <div class="stat-card">
                <span class="stat-number">{owned_repos}</span>
                <div class="stat-label">Owned Repositories</div>
            </div>
            <div class="stat-card">
                <span class="stat-number">{forked_repos}</span>
                <div class="stat-label">Forked Repositories</div>
            </div>
            <div class="stat-card">
                <span class="stat-number">{total_stars}</span>
                <div class="stat-label">Total Stars</div>
            </div>
            <div class="stat-card">
                <span class="stat-number">{total_forks}</span>
                <div class="stat-label">Total Forks</div>
            </div>
            <div class="stat-card">
                <span class="stat-number">{followers}</span>
                <div class="stat-label">Followers</div>
            </div>
        </div>

        {languages_section}

        {owned_repos_section}

        {forked_repos_section}

        <div class="footer">
            <p>Generated on {generation_date} by GitHub HTML Reporter</p>
            <p>Data fetched from GitHub API</p>
        </div>
    </div>
</body>
</html>"""

        # Helper functions
        def get_language_color(language):
            colors = {
                'Python': '#3776ab',
                'JavaScript': '#f1e05a',
                'TypeScript': '#2b7489',
                'Java': '#b07219',
                'C++': '#f34b7d',
                'C': '#555555',
                'C#': '#239120',
                'PHP': '#4F5D95',
                'Ruby': '#701516',
                'Go': '#00ADD8',
                'Rust': '#dea584',
                'Swift': '#fa7343',
                'Kotlin': '#F18E33',
                'Scala': '#c22d40',
                'HTML': '#e34c26',
                'CSS': '#1572B6',
                'Shell': '#89e051',
                'Dockerfile': '#384d54'
            }
            return colors.get(language, '#586069')

        def format_date(date_obj):
            if date_obj:
                return date_obj.strftime('%Y-%m-%d')
            return 'Unknown'

        def create_repo_card(repo):
            badges = []
            if repo['is_private']:
                badges.append('<span class="badge badge-private">Private</span>')
            if repo['is_fork']:
                badges.append('<span class="badge badge-fork">Fork</span>')
            if repo['is_archived']:
                badges.append('<span class="badge badge-archived">Archived</span>')

            badges_html = ''.join(badges)

            topics_html = ''
            if repo['topics']:
                topics = ''.join([f'<span class="topic">{html.escape(topic)}</span>' for topic in repo['topics']])
                topics_html = f'<div class="repo-topics">{topics}</div>'

            parent_html = ''
            if repo['is_fork'] and 'parent' in repo:
                parent = repo['parent']
                parent_html = f'''
                <div class="parent-info">
                    🍴 Forked from <a href="{parent['url']}" target="_blank">{html.escape(parent['full_name'])}</a>
                </div>'''

            readme_html = ''
            if repo['readme_snippet']:
                readme_html = f'''
                <div class="readme-snippet">
                    <strong>README:</strong><br>
                    {html.escape(repo['readme_snippet'])}
                </div>'''

            language_color = get_language_color(repo['language'])

            return f'''
            <div class="repo-card">
                <div class="repo-header">
                    <div>
                        <a href="{repo['url']}" target="_blank" class="repo-title">{html.escape(repo['name'])}</a>
                        <div class="repo-badges">{badges_html}</div>
                    </div>
                </div>
                <div class="repo-description">{html.escape(repo['description'])}</div>
                <div class="repo-stats">
                    <span>
                        <span class="language-dot" style="background-color: {language_color}"></span>
                        {html.escape(repo['language'])}
                    </span>
                    <span>⭐ {repo['stars']}</span>
                    <span>🍴 {repo['forks']}</span>
                    <span>👁️ {repo['watchers']}</span>
                    <span>📅 Updated {format_date(repo['updated_at'])}</span>
                </div>
                {topics_html}
                {parent_html}
                {readme_html}
            </div>'''

        # Prepare data
        stats = data['stats']
        user_info = stats['user_info']

        # User info formatting
        bio_html = f'<p>{html.escape(user_info["bio"])}</p>' if user_info['bio'] else ''
        company_html = f'<p>🏢 {html.escape(user_info["company"])}</p>' if user_info['company'] else ''
        location_html = f'<p>📍 {html.escape(user_info["location"])}</p>' if user_info['location'] else ''

        # Languages section
        languages_section = ''
        if stats['languages']:
            sorted_languages = sorted(stats['languages'].items(), key=lambda x: x[1], reverse=True)
            language_items = []
            for lang, count in sorted_languages[:10]:  # Top 10 languages
                color = get_language_color(lang)
                language_items.append(f'''
                <div class="language-item">
                    <span>
                        <span class="language-dot" style="background-color: {color}"></span>
                        {html.escape(lang)}
                    </span>
                    <span>{count}</span>
                </div>''')

            languages_section = f'''
            <div class="section">
                <div class="section-header">
                    <h2>📊 Programming Languages</h2>
                </div>
                <div class="section-content">
                    <div class="languages-chart">
                        {''.join(language_items)}
                    </div>
                </div>
            </div>'''

        # Owned repositories section
        owned_repos_section = ''
        if data['owned']:
            owned_cards = ''.join([create_repo_card(repo) for repo in data['owned']])
            owned_repos_section = f'''
            <div class="section">
                <div class="section-header">
                    <h2>🏠 Owned Repositories ({len(data['owned'])})</h2>
                </div>
                <div class="section-content">
                    <div class="repo-grid">
                        {owned_cards}
                    </div>
                </div>
            </div>'''
        else:
            owned_repos_section = f'''
            <div class="section">
                <div class="section-header">
                    <h2>🏠 Owned Repositories (0)</h2>
                </div>
                <div class="section-content">
                    <div class="no-repos">No owned repositories found.</div>
                </div>
            </div>'''

        # Forked repositories section
        forked_repos_section = ''
        if data['forked']:
            forked_cards = ''.join([create_repo_card(repo) for repo in data['forked']])
            forked_repos_section = f'''
            <div class="section">
                <div class="section-header">
                    <h2>🍴 Forked Repositories ({len(data['forked'])})</h2>
                </div>
                <div class="section-content">
                    <div class="repo-grid">
                        {forked_cards}
                    </div>
                </div>
            </div>'''
        else:
            forked_repos_section = f'''
            <div class="section">
                <div class="section-header">
                    <h2>🍴 Forked Repositories (0)</h2>
                </div>
                <div class="section-content">
                    <div class="no-repos">No forked repositories found.</div>
                </div>
            </div>'''

        # Generate final HTML
        html_content = html_template.format(
            username=html.escape(user_info['login']),
            name=html.escape(user_info['name']),
            avatar_url=user_info['avatar_url'],
            bio_html=bio_html,
            company_html=company_html,
            location_html=location_html,
            total_repos=stats['total_repositories'],
            owned_repos=stats['owned_count'],
            forked_repos=stats['forked_count'],
            total_stars=stats['total_stars'],
            total_forks=stats['total_forks'],
            followers=user_info['followers'],
            languages_section=languages_section,
            owned_repos_section=owned_repos_section,
            forked_repos_section=forked_repos_section,
            generation_date=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        )

        # Write HTML file
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)

        return output_file

    def generate_report(self, output_dir: str = "./output") -> str:
        """Generate comprehensive HTML report."""
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)

        # Fetch repository data
        print("🔍 Fetching repository data...")
        repo_data = self.get_repository_data()

        # Generate HTML report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        html_filename = f"github_repositories_{self.username}_{timestamp}.html"
        html_filepath = os.path.join(output_dir, html_filename)

        print(f"📄 Generating HTML report...")
        self.generate_html_report(repo_data, html_filepath)

        # Also save JSON data
        json_filename = f"github_repositories_{self.username}_{timestamp}.json"
        json_filepath = os.path.join(output_dir, json_filename)

        with open(json_filepath, 'w', encoding='utf-8') as f:
            # Convert datetime objects to strings for JSON serialization
            json_data = self._convert_dates_to_strings(repo_data)
            json.dump(json_data, f, indent=2, ensure_ascii=False)

        print(f"✅ HTML report generated: {html_filepath}")
        print(f"📊 JSON data saved: {json_filepath}")
        print(f"📈 Total repositories: {repo_data['stats']['total_repositories']}")
        print(f"🏠 Owned: {repo_data['stats']['owned_count']}")
        print(f"🍴 Forked: {repo_data['stats']['forked_count']}")

        return html_filepath

    def _convert_dates_to_strings(self, data):
        """Convert datetime objects to strings for JSON serialization."""
        if isinstance(data, dict):
            return {key: self._convert_dates_to_strings(value) for key, value in data.items()}
        elif isinstance(data, list):
            return [self._convert_dates_to_strings(item) for item in data]
        elif isinstance(data, datetime):
            return data.isoformat()
        else:
            return data


def get_github_token():
    """Get GitHub token from environment or gh CLI"""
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


def generate_html_report(output_dir: str = "./output"):
    """Main function to generate HTML report."""
    # Get configuration
    github_token = get_github_token()
    github_username = os.getenv('GITHUB_USERNAME')

    if not github_token:
        print("❌ Error: GitHub token required. Set GITHUB_TOKEN or use 'gh auth login'")
        return

    if not github_username:
        print("❌ Error: GitHub username required. Set GITHUB_USERNAME environment variable")
        return

    try:
        # Create reporter and generate report
        reporter = GitHubHTMLReporter(github_token, github_username)
        html_file = reporter.generate_report(output_dir)

        print(f"\n🎉 HTML report successfully generated!")
        print(f"📂 Open the file to view your repository report: {html_file}")

    except Exception as e:
        print(f"❌ Error generating HTML report: {e}")
        raise


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Generate HTML report of GitHub repositories",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python github_html_reporter.py                     # Default output directory
  python github_html_reporter.py -o ~/reports       # Custom output directory

Environment Variables:
  GITHUB_TOKEN    - Your GitHub personal access token (required)
  GITHUB_USERNAME - Your GitHub username (required)
        """
    )

    parser.add_argument(
        '-o', '--output-dir',
        type=str,
        default='./output',
        help='Output directory for the HTML report (default: ./output)'
    )

    args = parser.parse_args()

    generate_html_report(args.output_dir)