#!/usr/bin/env python3
"""
GitHub Topic Searcher
Searches for the most popular repositories by topic and generates an HTML report.
"""

import os
import json
import html
from github import Github
from datetime import datetime
from typing import Dict, List, Optional, Any
import time


class GitHubTopicSearcher:
    """Search GitHub repositories by topic and generate HTML reports."""

    def __init__(self, github_token: str):
        """
        Initialize the topic searcher.

        Args:
            github_token: GitHub personal access token
        """
        self.github = Github(github_token)

    def search_repositories_by_topic(self, topic: str, limit: int = 10, sort_by: str = "stars") -> List[Dict[str, Any]]:
        """
        Search for repositories by topic.

        Args:
            topic: Topic to search for
            limit: Maximum number of repositories to return
            sort_by: Sort criteria ('stars', 'forks', 'updated')

        Returns:
            List of repository data dictionaries
        """
        print(f"🔍 Searching for repositories with topic: '{topic}'")
        print(f"📊 Sorting by: {sort_by}")
        print(f"🎯 Limiting to top {limit} results")

        # Build search query
        search_query = f"topic:{topic}"

        # Add filters for quality repositories
        search_query += " stars:>10"  # At least 10 stars
        search_query += " is:public"   # Only public repositories
        search_query += " archived:false"  # Exclude archived repositories

        repositories = []

        try:
            # Search repositories
            search_results = self.github.search_repositories(
                query=search_query,
                sort=sort_by,
                order="desc"
            )

            # Process results
            count = 0
            for repo in search_results:
                if count >= limit:
                    break

                print(f"  Processing: {repo.name} ({repo.stargazers_count} ⭐)")

                # Get detailed repository information
                repo_data = {
                    'rank': count + 1,
                    'name': repo.name,
                    'full_name': repo.full_name,
                    'description': repo.description or 'No description provided',
                    'url': repo.html_url,
                    'clone_url': repo.clone_url,
                    'owner': {
                        'login': repo.owner.login,
                        'url': repo.owner.html_url,
                        'avatar_url': repo.owner.avatar_url,
                        'type': repo.owner.type
                    },
                    'language': repo.language or 'Unknown',
                    'stars': repo.stargazers_count,
                    'forks': repo.forks_count,
                    'watchers': repo.watchers_count,
                    'open_issues': repo.open_issues_count,
                    'size_kb': repo.size,
                    'created_at': repo.created_at,
                    'updated_at': repo.updated_at,
                    'pushed_at': repo.pushed_at,
                    'default_branch': repo.default_branch,
                    'topics': list(repo.topics),
                    'license': repo.license.name if repo.license else 'No license',
                    'has_wiki': repo.has_wiki,
                    'has_pages': repo.has_pages,
                    'has_issues': repo.has_issues,
                    'homepage': repo.homepage or '',
                }

                # Get README content if available
                try:
                    readme = repo.get_readme()
                    readme_content = readme.decoded_content.decode('utf-8')[:800]
                    if len(readme.decoded_content.decode('utf-8')) > 800:
                        readme_content += "..."
                    repo_data['readme_snippet'] = readme_content
                except:
                    repo_data['readme_snippet'] = None

                # Get recent commit activity
                try:
                    commits = repo.get_commits()
                    recent_commits = list(commits[:5])
                    repo_data['recent_activity'] = len(recent_commits)
                    if recent_commits:
                        repo_data['last_commit_date'] = recent_commits[0].commit.author.date
                except:
                    repo_data['recent_activity'] = 0
                    repo_data['last_commit_date'] = None

                repositories.append(repo_data)
                count += 1

                # Rate limiting - be respectful to GitHub API
                time.sleep(0.1)

        except Exception as e:
            print(f"❌ Error searching repositories: {e}")
            raise

        print(f"✅ Found {len(repositories)} repositories")
        return repositories

    def generate_html_report(self, repositories: List[Dict[str, Any]], topic: str, output_file: str) -> str:
        """Generate HTML report from repository data."""

        # HTML template
        html_template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Top GitHub Repositories for "{topic}"</title>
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
            background: linear-gradient(135deg, #667eea, #764ba2);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}

        .header .topic {{
            font-size: 1.8rem;
            color: #6c5ce7;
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
            color: #6c5ce7;
            display: block;
        }}

        .stat-label {{
            color: #666;
            font-size: 0.9rem;
            margin-top: 5px;
        }}

        .repositories {{
            display: grid;
            gap: 25px;
        }}

        .repo-card {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 15px 35px rgba(0,0,0,0.1);
            transition: all 0.3s ease;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }}

        .repo-card:hover {{
            transform: translateY(-8px);
            box-shadow: 0 25px 50px rgba(0,0,0,0.15);
        }}

        .repo-header {{
            display: flex;
            align-items: flex-start;
            justify-content: space-between;
            margin-bottom: 20px;
        }}

        .repo-rank {{
            background: linear-gradient(135deg, #ffecd2, #fcb69f);
            color: #d63031;
            font-weight: bold;
            font-size: 1.2rem;
            padding: 10px 15px;
            border-radius: 50%;
            min-width: 45px;
            height: 45px;
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}

        .repo-title-section {{
            flex: 1;
            margin-left: 20px;
        }}

        .repo-title {{
            font-size: 1.6rem;
            font-weight: bold;
            margin-bottom: 8px;
        }}

        .repo-title a {{
            color: #2d3436;
            text-decoration: none;
            transition: color 0.3s ease;
        }}

        .repo-title a:hover {{
            color: #6c5ce7;
        }}

        .repo-owner {{
            color: #666;
            font-size: 1rem;
            margin-bottom: 5px;
        }}

        .repo-owner a {{
            color: #0984e3;
            text-decoration: none;
        }}

        .repo-owner a:hover {{
            text-decoration: underline;
        }}

        .owner-avatar {{
            width: 24px;
            height: 24px;
            border-radius: 50%;
            vertical-align: middle;
            margin-right: 8px;
        }}

        .repo-description {{
            color: #555;
            margin-bottom: 20px;
            line-height: 1.6;
            font-size: 1.05rem;
        }}

        .repo-stats {{
            display: flex;
            gap: 25px;
            align-items: center;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }}

        .stat {{
            display: flex;
            align-items: center;
            gap: 8px;
            background: rgba(108, 92, 231, 0.1);
            padding: 8px 12px;
            border-radius: 25px;
            font-weight: 500;
        }}

        .stat.stars {{
            background: rgba(255, 193, 7, 0.15);
            color: #f39c12;
        }}

        .stat.forks {{
            background: rgba(52, 152, 219, 0.15);
            color: #3498db;
        }}

        .stat.language {{
            background: rgba(46, 204, 113, 0.15);
            color: #27ae60;
        }}

        .stat.issues {{
            background: rgba(231, 76, 60, 0.15);
            color: #e74c3c;
        }}

        .repo-metadata {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
            font-size: 0.9rem;
            color: #666;
        }}

        .metadata-item {{
            display: flex;
            justify-content: space-between;
            padding: 8px 12px;
            background: rgba(0, 0, 0, 0.05);
            border-radius: 8px;
        }}

        .repo-topics {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-bottom: 20px;
        }}

        .topic-tag {{
            background: linear-gradient(135deg, #a8edea, #fed6e3);
            color: #2d3436;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 500;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }}

        .repo-links {{
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
        }}

        .repo-link {{
            padding: 12px 20px;
            border-radius: 25px;
            text-decoration: none;
            font-weight: 600;
            transition: all 0.3s ease;
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .repo-link.primary {{
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }}

        .repo-link.primary:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(102, 126, 234, 0.6);
        }}

        .repo-link.secondary {{
            background: rgba(108, 92, 231, 0.1);
            color: #6c5ce7;
            border: 2px solid #6c5ce7;
        }}

        .repo-link.secondary:hover {{
            background: #6c5ce7;
            color: white;
        }}

        .readme-snippet {{
            background: rgba(0, 0, 0, 0.05);
            border-left: 4px solid #6c5ce7;
            padding: 15px;
            margin-top: 20px;
            border-radius: 0 8px 8px 0;
            font-size: 0.9rem;
            color: #555;
            max-height: 150px;
            overflow: hidden;
        }}

        .readme-snippet strong {{
            color: #333;
            display: block;
            margin-bottom: 8px;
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

        .no-repos {{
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

            .repo-header {{
                flex-direction: column;
                align-items: flex-start;
                gap: 15px;
            }}

            .repo-title-section {{
                margin-left: 0;
            }}

            .repo-stats {{
                gap: 15px;
            }}

            .repo-links {{
                gap: 10px;
            }}

            .repo-link {{
                padding: 10px 16px;
                font-size: 0.9rem;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 Top GitHub Repositories</h1>
            <div class="topic">"{topic}"</div>
            <div class="subtitle">Discovering the most popular repositories for your topic</div>
        </div>

        <div class="stats-bar">
            <div class="stats-grid">
                <div class="stat-item">
                    <span class="stat-number">{total_repos}</span>
                    <div class="stat-label">Repositories Found</div>
                </div>
                <div class="stat-item">
                    <span class="stat-number">{total_stars}</span>
                    <div class="stat-label">Total Stars</div>
                </div>
                <div class="stat-item">
                    <span class="stat-number">{total_forks}</span>
                    <div class="stat-label">Total Forks</div>
                </div>
                <div class="stat-item">
                    <span class="stat-number">{unique_languages}</span>
                    <div class="stat-label">Languages</div>
                </div>
            </div>
        </div>

        <div class="repositories">
            {repositories_html}
        </div>

        <div class="footer">
            <p><strong>Generated on {generation_date}</strong></p>
            <p>Data fetched from GitHub API • Top repositories for "{topic}"</p>
            <p>🔍 Search performed by GitHub Topic Searcher</p>
        </div>
    </div>
</body>
</html>"""

        # Helper functions
        def format_date(date_obj):
            if date_obj:
                return date_obj.strftime('%Y-%m-%d')
            return 'Unknown'

        def format_number(num):
            if num >= 1000000:
                return f"{num/1000000:.1f}M"
            elif num >= 1000:
                return f"{num/1000:.1f}K"
            return str(num)

        def create_repo_card(repo):
            # Format topics
            topics_html = ''
            if repo['topics']:
                topics = ''.join([f'<span class="topic-tag">{html.escape(topic)}</span>' for topic in repo['topics'][:8]])
                topics_html = f'<div class="repo-topics">{topics}</div>'

            # Format README snippet
            readme_html = ''
            if repo['readme_snippet']:
                readme_html = f'''
                <div class="readme-snippet">
                    <strong>📖 README Preview:</strong>
                    {html.escape(repo['readme_snippet'])}
                </div>'''

            # Homepage link
            homepage_link = ''
            if repo['homepage']:
                homepage_link = f'<a href="{repo["homepage"]}" target="_blank" class="repo-link secondary">🌐 Homepage</a>'

            return f'''
            <div class="repo-card">
                <div class="repo-header">
                    <div class="repo-rank">#{repo['rank']}</div>
                    <div class="repo-title-section">
                        <div class="repo-title">
                            <a href="{repo['url']}" target="_blank">{html.escape(repo['name'])}</a>
                        </div>
                        <div class="repo-owner">
                            <img src="{repo['owner']['avatar_url']}" alt="{repo['owner']['login']}" class="owner-avatar">
                            <a href="{repo['owner']['url']}" target="_blank">{html.escape(repo['owner']['login'])}</a>
                            <span style="color: #999;">• {repo['owner']['type']}</span>
                        </div>
                    </div>
                </div>

                <div class="repo-description">{html.escape(repo['description'])}</div>

                <div class="repo-stats">
                    <div class="stat stars">
                        <span>⭐</span>
                        <span>{format_number(repo['stars'])}</span>
                    </div>
                    <div class="stat forks">
                        <span>🍴</span>
                        <span>{format_number(repo['forks'])}</span>
                    </div>
                    <div class="stat language">
                        <span>💻</span>
                        <span>{html.escape(repo['language'])}</span>
                    </div>
                    <div class="stat issues">
                        <span>🐛</span>
                        <span>{repo['open_issues']}</span>
                    </div>
                </div>

                <div class="repo-metadata">
                    <div class="metadata-item">
                        <span>Created:</span>
                        <span>{format_date(repo['created_at'])}</span>
                    </div>
                    <div class="metadata-item">
                        <span>Updated:</span>
                        <span>{format_date(repo['updated_at'])}</span>
                    </div>
                    <div class="metadata-item">
                        <span>Size:</span>
                        <span>{repo['size_kb']} KB</span>
                    </div>
                    <div class="metadata-item">
                        <span>License:</span>
                        <span>{html.escape(repo['license'])}</span>
                    </div>
                </div>

                {topics_html}

                <div class="repo-links">
                    <a href="{repo['url']}" target="_blank" class="repo-link primary">
                        <span>👁️</span>
                        <span>View Repository</span>
                    </a>
                    <a href="{repo['clone_url']}" class="repo-link secondary">
                        <span>📥</span>
                        <span>Clone URL</span>
                    </a>
                    {homepage_link}
                </div>

                {readme_html}
            </div>'''

        # Calculate statistics
        total_stars = sum(repo['stars'] for repo in repositories)
        total_forks = sum(repo['forks'] for repo in repositories)
        unique_languages = len(set(repo['language'] for repo in repositories if repo['language'] != 'Unknown'))

        # Generate repository cards
        repositories_html = ''
        if repositories:
            repositories_html = ''.join([create_repo_card(repo) for repo in repositories])
        else:
            repositories_html = '''
            <div class="no-repos">
                <h3>😔 No repositories found</h3>
                <p>Try searching for a different topic or check your search criteria.</p>
            </div>'''

        # Generate final HTML
        html_content = html_template.format(
            topic=html.escape(topic),
            total_repos=len(repositories),
            total_stars=format_number(total_stars),
            total_forks=format_number(total_forks),
            unique_languages=unique_languages,
            repositories_html=repositories_html,
            generation_date=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        )

        # Write HTML file
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)

        return output_file

    def search_and_generate_report(self, topic: str, output_dir: str = "./output",
                                 limit: int = 10, sort_by: str = "stars") -> str:
        """Search repositories and generate HTML report."""
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)

        # Search repositories
        print(f"🔍 Searching GitHub for topic: '{topic}'")
        repositories = self.search_repositories_by_topic(topic, limit, sort_by)

        if not repositories:
            print(f"❌ No repositories found for topic: '{topic}'")
            return None

        # Generate HTML report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_topic = safe_topic.replace(' ', '_')

        html_filename = f"github_topic_{safe_topic}_{timestamp}.html"
        html_filepath = os.path.join(output_dir, html_filename)

        print(f"📄 Generating HTML report...")
        self.generate_html_report(repositories, topic, html_filepath)

        # Also save JSON data
        json_filename = f"github_topic_{safe_topic}_{timestamp}.json"
        json_filepath = os.path.join(output_dir, json_filename)

        search_data = {
            'search_query': topic,
            'search_date': datetime.now().isoformat(),
            'sort_by': sort_by,
            'limit': limit,
            'total_found': len(repositories),
            'repositories': self._convert_dates_to_strings(repositories)
        }

        with open(json_filepath, 'w', encoding='utf-8') as f:
            json.dump(search_data, f, indent=2, ensure_ascii=False)

        print(f"✅ HTML report generated: {html_filepath}")
        print(f"📊 JSON data saved: {json_filepath}")
        print(f"📈 Found {len(repositories)} repositories for '{topic}'")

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


def search_repositories_by_topic(topic: str, output_dir: str = "./output",
                                limit: int = 10, sort_by: str = "stars"):
    """Main function to search repositories by topic."""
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
        searcher = GitHubTopicSearcher(github_token)
        html_file = searcher.search_and_generate_report(topic, output_dir, limit, sort_by)

        if html_file:
            print(f"\n🎉 Topic search completed successfully!")
            print(f"📂 Open the HTML file to view the results: {html_file}")
        else:
            print(f"\n❌ No results found for topic: '{topic}'")

    except Exception as e:
        print(f"❌ Error searching repositories: {e}")
        raise


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Search GitHub repositories by topic and generate HTML report",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python github_topic_searcher.py machine-learning              # Search for machine learning repos
  python github_topic_searcher.py react --limit 20             # Get top 20 React repos
  python github_topic_searcher.py python --sort-by forks       # Sort by forks instead of stars
  python github_topic_searcher.py blockchain -o ~/reports      # Custom output directory

Sort Options:
  stars    - Sort by number of stars (default)
  forks    - Sort by number of forks
  updated  - Sort by last updated date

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
        help='Maximum number of repositories to include (default: 10)'
    )

    parser.add_argument(
        '-s', '--sort-by',
        type=str,
        choices=['stars', 'forks', 'updated'],
        default='stars',
        help='Sort repositories by criteria (default: stars)'
    )

    args = parser.parse_args()

    search_repositories_by_topic(args.topic, args.output_dir, args.limit, args.sort_by)