#!/usr/bin/env python3
"""
GitHub Contributor Searcher
Searches for top contributors by topic and generates an HTML report.
"""

import os
import json
import html
from github import Github
from datetime import datetime
from typing import Dict, List, Optional, Any
import time
from collections import defaultdict


class GitHubContributorSearcher:
    """Search GitHub contributors by topic and generate HTML reports."""

    def __init__(self, github_token: str):
        """
        Initialize the contributor searcher.

        Args:
            github_token: GitHub personal access token
        """
        self.github = Github(github_token)

    def search_contributors_by_topic(self, topic: str, limit: int = 10, min_repositories: int = 3) -> List[Dict[str, Any]]:
        """
        Search for top contributors by topic.

        Args:
            topic: Topic to search for
            limit: Maximum number of contributors to return
            min_repositories: Minimum number of repositories a contributor must have in the topic

        Returns:
            List of contributor data dictionaries
        """
        print(f"🔍 Searching for top contributors with topic: '{topic}'")
        print(f"👥 Limiting to top {limit} contributors")
        print(f"📊 Minimum repositories per contributor: {min_repositories}")

        # Build search query for repositories
        search_query = f"topic:{topic}"
        search_query += " stars:>10"  # At least 10 stars
        search_query += " is:public"   # Only public repositories
        search_query += " archived:false"  # Exclude archived repositories

        contributors = defaultdict(lambda: {
            'repositories': [],
            'total_stars': 0,
            'total_forks': 0,
            'total_commits': 0,
            'languages': set(),
            'user_data': None
        })

        try:
            # Search repositories to find contributors
            print("📚 Searching repositories to identify contributors...")
            search_results = self.github.search_repositories(
                query=search_query,
                sort="stars",
                order="desc"
            )

            repo_count = 0
            max_repos_to_scan = 100  # Limit to avoid hitting API limits

            for repo in search_results:
                if repo_count >= max_repos_to_scan:
                    break

                print(f"  Analyzing repository: {repo.name} ({repo.stargazers_count} ⭐)")

                try:
                    # Get repository owner/main contributor
                    owner = repo.owner

                    # Get repository details
                    repo_data = {
                        'name': repo.name,
                        'full_name': repo.full_name,
                        'description': repo.description or 'No description provided',
                        'url': repo.html_url,
                        'stars': repo.stargazers_count,
                        'forks': repo.forks_count,
                        'language': repo.language or 'Unknown',
                        'topics': list(repo.topics),
                        'created_at': repo.created_at,
                        'updated_at': repo.updated_at,
                        'size_kb': repo.size,
                        'license': repo.license.name if repo.license else 'No license',
                    }

                    # Add this repository to the owner's portfolio
                    contributors[owner.login]['repositories'].append(repo_data)
                    contributors[owner.login]['total_stars'] += repo.stargazers_count
                    contributors[owner.login]['total_forks'] += repo.forks_count
                    contributors[owner.login]['languages'].add(repo.language or 'Unknown')

                    # Store user data if we haven't already
                    if contributors[owner.login]['user_data'] is None:
                        contributors[owner.login]['user_data'] = {
                            'login': owner.login,
                            'name': owner.name or owner.login,
                            'bio': owner.bio or '',
                            'company': owner.company or '',
                            'location': owner.location or '',
                            'email': owner.email or '',
                            'blog': owner.blog or '',
                            'avatar_url': owner.avatar_url,
                            'html_url': owner.html_url,
                            'type': owner.type,
                            'public_repos': owner.public_repos,
                            'followers': owner.followers,
                            'following': owner.following,
                            'created_at': owner.created_at,
                        }

                    repo_count += 1
                    time.sleep(0.1)  # Rate limiting

                except Exception as e:
                    print(f"    ⚠️  Error analyzing repository {repo.name}: {e}")
                    continue

            # Filter contributors by minimum repository count and prepare final list
            print(f"📊 Processing {len(contributors)} potential contributors...")

            qualified_contributors = []
            for username, data in contributors.items():
                if len(data['repositories']) >= min_repositories:
                    # Calculate additional metrics
                    avg_stars = data['total_stars'] / len(data['repositories'])
                    avg_forks = data['total_forks'] / len(data['repositories'])

                    contributor_data = {
                        'rank': 0,  # Will be set later
                        'user': data['user_data'],
                        'repositories': sorted(data['repositories'], key=lambda x: x['stars'], reverse=True),
                        'repository_count': len(data['repositories']),
                        'total_stars': data['total_stars'],
                        'total_forks': data['total_forks'],
                        'average_stars': round(avg_stars, 1),
                        'average_forks': round(avg_forks, 1),
                        'languages': list(data['languages']),
                        'top_repository': max(data['repositories'], key=lambda x: x['stars']),
                        'contribution_score': data['total_stars'] + (data['total_forks'] * 2) + (len(data['repositories']) * 10)
                    }

                    qualified_contributors.append(contributor_data)

            # Sort by contribution score and limit results
            qualified_contributors.sort(key=lambda x: x['contribution_score'], reverse=True)
            qualified_contributors = qualified_contributors[:limit]

            # Set ranks
            for i, contributor in enumerate(qualified_contributors):
                contributor['rank'] = i + 1

            print(f"✅ Found {len(qualified_contributors)} qualified contributors")
            return qualified_contributors

        except Exception as e:
            print(f"❌ Error searching contributors: {e}")
            raise

    def generate_html_report(self, contributors: List[Dict[str, Any]], topic: str, output_file: str) -> str:
        """Generate HTML report from contributor data."""

        # HTML template
        html_template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Top GitHub Contributors for "{topic}"</title>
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
            background: linear-gradient(135deg, #ff6b6b 0%, #feca57 50%, #48dbfb 100%);
            min-height: 100vh;
        }}

        .container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }}

        .header {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            padding: 40px;
            text-align: center;
            margin-bottom: 30px;
            border-radius: 20px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        }}

        .header h1 {{
            font-size: 2.8rem;
            margin-bottom: 10px;
            background: linear-gradient(135deg, #ff6b6b, #feca57);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}

        .header .topic {{
            font-size: 1.8rem;
            color: #ff6b6b;
            font-weight: 600;
            margin-bottom: 15px;
        }}

        .header .subtitle {{
            color: #666;
            font-size: 1.1rem;
        }}

        .stats-bar {{
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(10px);
            padding: 20px;
            border-radius: 15px;
            margin-bottom: 30px;
            text-align: center;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }}

        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 20px;
        }}

        .stat-item {{
            padding: 15px;
        }}

        .stat-number {{
            font-size: 2rem;
            font-weight: bold;
            color: #ff6b6b;
            display: block;
        }}

        .stat-label {{
            color: #666;
            font-size: 0.9rem;
            margin-top: 5px;
        }}

        .contributors {{
            display: grid;
            gap: 30px;
        }}

        .contributor-card {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 15px 35px rgba(0,0,0,0.1);
            transition: all 0.3s ease;
            border: 1px solid rgba(255, 255, 255, 0.2);
            position: relative;
            overflow: hidden;
        }}

        .contributor-card::before {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: linear-gradient(90deg, #ff6b6b, #feca57, #48dbfb);
        }}

        .contributor-card:hover {{
            transform: translateY(-8px);
            box-shadow: 0 25px 50px rgba(0,0,0,0.15);
        }}

        .contributor-header {{
            display: flex;
            align-items: center;
            margin-bottom: 25px;
            gap: 20px;
        }}

        .rank-badge {{
            background: linear-gradient(135deg, #ff6b6b, #feca57);
            color: white;
            font-weight: bold;
            font-size: 1.5rem;
            padding: 15px;
            border-radius: 50%;
            min-width: 60px;
            height: 60px;
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 5px 15px rgba(255, 107, 107, 0.3);
        }}

        .contributor-avatar {{
            width: 80px;
            height: 80px;
            border-radius: 50%;
            border: 4px solid #ff6b6b;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}

        .contributor-info {{
            flex: 1;
        }}

        .contributor-name {{
            font-size: 1.8rem;
            font-weight: bold;
            margin-bottom: 5px;
        }}

        .contributor-name a {{
            color: #2d3436;
            text-decoration: none;
            transition: color 0.3s ease;
        }}

        .contributor-name a:hover {{
            color: #ff6b6b;
        }}

        .contributor-username {{
            color: #0984e3;
            font-size: 1.1rem;
            margin-bottom: 8px;
        }}

        .contributor-bio {{
            color: #666;
            margin-bottom: 10px;
            line-height: 1.5;
        }}

        .contributor-meta {{
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
            font-size: 0.9rem;
            color: #666;
        }}

        .meta-item {{
            display: flex;
            align-items: center;
            gap: 5px;
        }}

        .contribution-stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
            gap: 15px;
            margin-bottom: 25px;
            padding: 20px;
            background: rgba(255, 107, 107, 0.05);
            border-radius: 15px;
            border: 1px solid rgba(255, 107, 107, 0.1);
        }}

        .stat-box {{
            text-align: center;
            padding: 10px;
        }}

        .stat-box .number {{
            font-size: 1.5rem;
            font-weight: bold;
            color: #ff6b6b;
            display: block;
        }}

        .stat-box .label {{
            font-size: 0.8rem;
            color: #666;
            margin-top: 5px;
        }}

        .languages {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-bottom: 20px;
        }}

        .language-tag {{
            background: linear-gradient(135deg, #ffeaa7, #fab1a0);
            color: #2d3436;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 500;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }}

        .top-repository {{
            background: rgba(72, 219, 251, 0.1);
            border: 1px solid rgba(72, 219, 251, 0.2);
            border-radius: 12px;
            padding: 15px;
            margin-bottom: 20px;
        }}

        .top-repository .repo-title {{
            font-weight: bold;
            margin-bottom: 8px;
        }}

        .top-repository .repo-title a {{
            color: #0984e3;
            text-decoration: none;
        }}

        .top-repository .repo-title a:hover {{
            text-decoration: underline;
        }}

        .top-repository .repo-description {{
            color: #666;
            font-size: 0.9rem;
            margin-bottom: 10px;
        }}

        .top-repository .repo-stats {{
            display: flex;
            gap: 15px;
            font-size: 0.85rem;
            color: #666;
        }}

        .repositories-preview {{
            background: rgba(0, 0, 0, 0.03);
            border-radius: 12px;
            padding: 15px;
            margin-bottom: 20px;
        }}

        .repositories-preview h4 {{
            margin-bottom: 12px;
            color: #333;
        }}

        .repo-list {{
            display: grid;
            gap: 8px;
        }}

        .repo-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 8px 12px;
            background: white;
            border-radius: 8px;
            font-size: 0.85rem;
        }}

        .repo-item a {{
            color: #0984e3;
            text-decoration: none;
            font-weight: 500;
        }}

        .repo-item a:hover {{
            text-decoration: underline;
        }}

        .repo-item .stats {{
            color: #666;
            display: flex;
            gap: 10px;
        }}

        .contributor-links {{
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
        }}

        .contributor-link {{
            padding: 12px 20px;
            border-radius: 25px;
            text-decoration: none;
            font-weight: 600;
            transition: all 0.3s ease;
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .contributor-link.primary {{
            background: linear-gradient(135deg, #ff6b6b, #feca57);
            color: white;
            box-shadow: 0 5px 15px rgba(255, 107, 107, 0.4);
        }}

        .contributor-link.primary:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(255, 107, 107, 0.6);
        }}

        .contributor-link.secondary {{
            background: rgba(72, 219, 251, 0.1);
            color: #48dbfb;
            border: 2px solid #48dbfb;
        }}

        .contributor-link.secondary:hover {{
            background: #48dbfb;
            color: white;
        }}

        .footer {{
            text-align: center;
            margin-top: 50px;
            padding: 30px;
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            color: #666;
        }}

        .no-contributors {{
            text-align: center;
            padding: 60px;
            background: rgba(255, 255, 255, 0.9);
            border-radius: 20px;
            color: #666;
        }}

        @media (max-width: 768px) {{
            .container {{
                padding: 15px;
            }}

            .header h1 {{
                font-size: 2.2rem;
            }}

            .header .topic {{
                font-size: 1.4rem;
            }}

            .contributor-header {{
                flex-direction: column;
                text-align: center;
                gap: 15px;
            }}

            .contributor-meta {{
                justify-content: center;
            }}

            .contribution-stats {{
                grid-template-columns: repeat(2, 1fr);
            }}

            .contributor-links {{
                justify-content: center;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>👥 Top GitHub Contributors</h1>
            <div class="topic">"{topic}"</div>
            <div class="subtitle">Discovering the leading developers and creators in your topic</div>
        </div>

        <div class="stats-bar">
            <div class="stats-grid">
                <div class="stat-item">
                    <span class="stat-number">{total_contributors}</span>
                    <div class="stat-label">Contributors Found</div>
                </div>
                <div class="stat-item">
                    <span class="stat-number">{total_repositories}</span>
                    <div class="stat-label">Total Repositories</div>
                </div>
                <div class="stat-item">
                    <span class="stat-number">{total_stars}</span>
                    <div class="stat-label">Combined Stars</div>
                </div>
                <div class="stat-item">
                    <span class="stat-number">{total_followers}</span>
                    <div class="stat-label">Combined Followers</div>
                </div>
            </div>
        </div>

        <div class="contributors">
            {contributors_html}
        </div>

        <div class="footer">
            <p><strong>Generated on {generation_date}</strong></p>
            <p>Data fetched from GitHub API • Top contributors for "{topic}"</p>
            <p>👥 Search performed by GitHub Contributor Searcher</p>
        </div>
    </div>
</body>
</html>"""

        # Helper functions
        def format_number(num):
            if num >= 1000000:
                return f"{num/1000000:.1f}M"
            elif num >= 1000:
                return f"{num/1000:.1f}K"
            return str(num)

        def format_date(date_obj):
            if date_obj:
                return date_obj.strftime('%Y-%m-%d')
            return 'Unknown'

        def create_contributor_card(contributor):
            user = contributor['user']

            # Format bio
            bio_html = ''
            if user['bio']:
                bio_html = f'<div class="contributor-bio">{html.escape(user["bio"][:150])}{"..." if len(user["bio"]) > 150 else ""}</div>'

            # Format metadata
            meta_items = []
            if user['company']:
                meta_items.append(f'<div class="meta-item">🏢 {html.escape(user["company"])}</div>')
            if user['location']:
                meta_items.append(f'<div class="meta-item">📍 {html.escape(user["location"])}</div>')
            if user['blog']:
                meta_items.append(f'<div class="meta-item">🌐 <a href="{user["blog"]}" target="_blank">Website</a></div>')

            # Languages
            languages_html = ''
            if contributor['languages']:
                languages = ''.join([f'<span class="language-tag">{html.escape(lang)}</span>'
                                   for lang in contributor['languages'][:8] if lang != 'Unknown'])
                if languages:
                    languages_html = f'<div class="languages">{languages}</div>'

            # Top repository
            top_repo = contributor['top_repository']
            top_repo_html = f'''
            <div class="top-repository">
                <div class="repo-title">
                    🏆 <a href="{top_repo['url']}" target="_blank">{html.escape(top_repo['name'])}</a>
                </div>
                <div class="repo-description">{html.escape(top_repo['description'][:100])}{"..." if len(top_repo['description']) > 100 else ""}</div>
                <div class="repo-stats">
                    <span>⭐ {format_number(top_repo['stars'])}</span>
                    <span>🍴 {format_number(top_repo['forks'])}</span>
                    <span>💻 {html.escape(top_repo['language'])}</span>
                </div>
            </div>'''

            # Repository preview (top 5)
            repo_items = []
            for repo in contributor['repositories'][:5]:
                repo_items.append(f'''
                <div class="repo-item">
                    <a href="{repo['url']}" target="_blank">{html.escape(repo['name'])}</a>
                    <div class="stats">
                        <span>⭐ {format_number(repo['stars'])}</span>
                        <span>🍴 {format_number(repo['forks'])}</span>
                    </div>
                </div>''')

            repositories_html = f'''
            <div class="repositories-preview">
                <h4>📚 Repositories in "{topic}" ({contributor['repository_count']} total)</h4>
                <div class="repo-list">
                    {''.join(repo_items)}
                    {f"<div style='text-align: center; padding: 10px; color: #666; font-style: italic;'>... and {contributor['repository_count'] - 5} more repositories</div>" if contributor['repository_count'] > 5 else ""}
                </div>
            </div>'''

            return f'''
            <div class="contributor-card">
                <div class="contributor-header">
                    <div class="rank-badge">#{contributor['rank']}</div>
                    <img src="{user['avatar_url']}" alt="{user['login']}" class="contributor-avatar">
                    <div class="contributor-info">
                        <div class="contributor-name">
                            <a href="{user['html_url']}" target="_blank">{html.escape(user['name'])}</a>
                        </div>
                        <div class="contributor-username">@{html.escape(user['login'])}</div>
                        {bio_html}
                        <div class="contributor-meta">
                            {''.join(meta_items)}
                        </div>
                    </div>
                </div>

                <div class="contribution-stats">
                    <div class="stat-box">
                        <span class="number">{contributor['repository_count']}</span>
                        <div class="label">Repositories</div>
                    </div>
                    <div class="stat-box">
                        <span class="number">{format_number(contributor['total_stars'])}</span>
                        <div class="label">Total Stars</div>
                    </div>
                    <div class="stat-box">
                        <span class="number">{format_number(contributor['total_forks'])}</span>
                        <div class="label">Total Forks</div>
                    </div>
                    <div class="stat-box">
                        <span class="number">{format_number(user['followers'])}</span>
                        <div class="label">Followers</div>
                    </div>
                    <div class="stat-box">
                        <span class="number">{contributor['average_stars']}</span>
                        <div class="label">Avg Stars</div>
                    </div>
                    <div class="stat-box">
                        <span class="number">{format_number(contributor['contribution_score'])}</span>
                        <div class="label">Score</div>
                    </div>
                </div>

                {languages_html}
                {top_repo_html}
                {repositories_html}

                <div class="contributor-links">
                    <a href="{user['html_url']}" target="_blank" class="contributor-link primary">
                        <span>👁️</span>
                        <span>View Profile</span>
                    </a>
                    <a href="{user['html_url']}?tab=repositories" target="_blank" class="contributor-link secondary">
                        <span>📚</span>
                        <span>View Repositories</span>
                    </a>
                </div>
            </div>'''

        # Calculate statistics
        total_repositories = sum(c['repository_count'] for c in contributors)
        total_stars = sum(c['total_stars'] for c in contributors)
        total_followers = sum(c['user']['followers'] for c in contributors)

        # Generate contributor cards
        contributors_html = ''
        if contributors:
            contributors_html = ''.join([create_contributor_card(c) for c in contributors])
        else:
            contributors_html = '''
            <div class="no-contributors">
                <h3>😔 No contributors found</h3>
                <p>Try searching for a different topic or check your search criteria.</p>
            </div>'''

        # Generate final HTML
        html_content = html_template.format(
            topic=html.escape(topic),
            total_contributors=len(contributors),
            total_repositories=total_repositories,
            total_stars=format_number(total_stars),
            total_followers=format_number(total_followers),
            contributors_html=contributors_html,
            generation_date=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        )

        # Write HTML file
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)

        return output_file

    def search_and_generate_report(self, topic: str, output_dir: str = "./output",
                                 limit: int = 10, min_repositories: int = 3) -> str:
        """Search contributors and generate HTML report."""
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)

        # Search contributors
        print(f"🔍 Searching GitHub for contributors in topic: '{topic}'")
        contributors = self.search_contributors_by_topic(topic, limit, min_repositories)

        if not contributors:
            print(f"❌ No contributors found for topic: '{topic}'")
            return None

        # Generate HTML report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_topic = safe_topic.replace(' ', '_')

        html_filename = f"github_contributors_{safe_topic}_{timestamp}.html"
        html_filepath = os.path.join(output_dir, html_filename)

        print(f"📄 Generating HTML report...")
        self.generate_html_report(contributors, topic, html_filepath)

        # Also save JSON data
        json_filename = f"github_contributors_{safe_topic}_{timestamp}.json"
        json_filepath = os.path.join(output_dir, json_filename)

        search_data = {
            'search_query': topic,
            'search_date': datetime.now().isoformat(),
            'limit': limit,
            'min_repositories': min_repositories,
            'total_found': len(contributors),
            'contributors': self._convert_dates_to_strings(contributors)
        }

        with open(json_filepath, 'w', encoding='utf-8') as f:
            json.dump(search_data, f, indent=2, ensure_ascii=False)

        print(f"✅ HTML report generated: {html_filepath}")
        print(f"📊 JSON data saved: {json_filepath}")
        print(f"👥 Found {len(contributors)} contributors for '{topic}'")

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


def search_contributors_by_topic(topic: str, output_dir: str = "./output",
                                limit: int = 10, min_repositories: int = 3):
    """Main function to search contributors by topic."""
    # Get GitHub token
    github_token = get_github_token()

    if not github_token:
        print("❌ Error: GitHub token required. Set GITHUB_TOKEN or use 'gh auth login'")
        return

    if not topic:
        print("❌ Error: Topic is required")
        return

    try:
        # Create searcher and generate report
        searcher = GitHubContributorSearcher(github_token)
        html_file = searcher.search_and_generate_report(topic, output_dir, limit, min_repositories)

        if html_file:
            print(f"\n🎉 Contributor search completed successfully!")
            print(f"📂 Open the HTML file to view the results: {html_file}")
        else:
            print(f"\n❌ No contributors found for topic: '{topic}'")

    except Exception as e:
        print(f"❌ Error searching contributors: {e}")
        raise


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Search GitHub contributors by topic and generate HTML report",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python github_contributor_searcher.py machine-learning           # Search for ML contributors
  python github_contributor_searcher.py react --limit 20          # Get top 20 React contributors
  python github_contributor_searcher.py python --min-repos 5      # Contributors with 5+ repos
  python github_contributor_searcher.py blockchain -o ~/reports   # Custom output directory

Environment Variables:
  GITHUB_TOKEN - Your GitHub personal access token (required)
        """
    )

    parser.add_argument(
        'topic',
        type=str,
        help='Topic to search for (e.g., machine-learning, react, python)'
    )

    parser.add_argument(
        '-o', '--output-dir',
        type=str,
        default='./output',
        help='Output directory for the HTML report (default: ./output)'
    )

    parser.add_argument(
        '-l', '--limit',
        type=int,
        default=10,
        help='Maximum number of contributors to include (default: 10)'
    )

    parser.add_argument(
        '-m', '--min-repos',
        type=int,
        default=3,
        help='Minimum repositories per contributor (default: 3)'
    )

    args = parser.parse_args()

    search_contributors_by_topic(args.topic, args.output_dir, args.limit, args.min_repos)