#!/usr/bin/env python3
"""
GitHub Organization/User Repository Analyzer
Analyzes all repositories for a given GitHub organization or user, highlighting most starred and forked repositories.

Requirements:
- pip install PyGithub
- GitHub personal access token with repo permissions

Features:
- Analyze all repositories for any GitHub user or organization
- Generate beautiful HTML reports with repository rankings
- Highlight most starred and forked repositories
- Comprehensive repository statistics and metadata
- Export data to JSON format
"""

import os
import json
import argparse
from typing import Dict, List, Optional, Any, Union
from datetime import datetime
from github import Github
import html


class GitHubOrgAnalyzer:
    """GitHub organization/user repository analyzer."""

    def __init__(self, github_token: str):
        """
        Initialize the organization analyzer.

        Args:
            github_token: GitHub personal access token
        """
        self.github = Github(github_token)

    def analyze_organization(self, owner: str, output_dir: str = "./output") -> Dict[str, Any]:
        """
        Analyze all repositories for a given organization or user.

        Args:
            owner: GitHub organization or username to analyze
            output_dir: Directory to save analysis results

        Returns:
            Dictionary containing analysis results
        """
        print(f"Analyzing repositories for: {owner}")
        print("-" * 50)

        try:
            # Try to get as organization first, then as user
            try:
                entity = self.github.get_organization(owner)
                entity_type = "organization"
                print(f"Found organization: {entity.login}")
                if entity.description:
                    print(f"Description: {entity.description}")
            except:
                entity = self.github.get_user(owner)
                entity_type = "user"
                print(f"Found user: {entity.login}")
                if entity.bio:
                    print(f"Bio: {entity.bio}")

            print(f"Entity type: {entity_type}")
            print(f"Public repositories: {entity.public_repos}")
            print("-" * 50)

        except Exception as e:
            print(f"❌ Error: Could not find organization or user '{owner}': {e}")
            return {}

        repos_data = []
        total_stars = 0
        total_forks = 0
        total_watchers = 0
        languages = {}

        # Get all repositories
        repos = entity.get_repos()

        for repo in repos:
            # Basic repo info
            repo_info = {
                'name': repo.name,
                'full_name': repo.full_name,
                'description': repo.description or 'No description',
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
                'created_at': repo.created_at.isoformat(),
                'updated_at': repo.updated_at.isoformat(),
                'pushed_at': repo.pushed_at.isoformat() if repo.pushed_at else None,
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
                repo_info['parent'] = {
                    'name': repo.parent.name,
                    'full_name': repo.parent.full_name,
                    'url': repo.parent.html_url,
                    'owner': repo.parent.owner.login
                }

            # Get README content if available
            try:
                readme = repo.get_readme()
                readme_content = readme.decoded_content.decode('utf-8')[:500]
                if len(readme.decoded_content.decode('utf-8')) > 500:
                    readme_content += "..."
                repo_info['readme_snippet'] = readme_content
            except:
                repo_info['readme_snippet'] = None

            repos_data.append(repo_info)

            # Accumulate stats
            total_stars += repo.stargazers_count
            total_forks += repo.forks_count
            total_watchers += repo.watchers_count

            if repo.language:
                languages[repo.language] = languages.get(repo.language, 0) + 1

            # Print basic info with highlights for top repositories
            status = []
            if repo.private:
                status.append("Private")
            if repo.fork:
                status.append("Fork")
            if repo.archived:
                status.append("Archived")

            status_str = f" ({', '.join(status)})" if status else ""

            # Highlight repositories with significant engagement
            highlight = ""
            if repo.stargazers_count >= 100:
                highlight = " ⭐"
            elif repo.stargazers_count >= 50:
                highlight = " 🌟"
            elif repo.stargazers_count >= 10:
                highlight = " ✨"

            if repo.forks_count >= 50:
                highlight += " 🍴"
            elif repo.forks_count >= 20:
                highlight += " 🔀"

            print(f"📁 {repo.name}{status_str}{highlight}")
            print(f"   Language: {repo.language or 'Unknown'}")
            print(f"   ⭐ Stars: {repo.stargazers_count}, 🍴 Forks: {repo.forks_count}, 👁️ Watchers: {repo.watchers_count}")
            print(f"   Updated: {repo.updated_at.strftime('%Y-%m-%d')}")
            if repo.description:
                print(f"   Description: {repo.description[:100]}{'...' if len(repo.description) > 100 else ''}")
            print()

        # Print summary and highlights
        self._print_summary(owner, entity_type, repos_data, total_stars, total_forks, total_watchers, languages)

        # Generate HTML report and save data
        return self._generate_html_report(owner, entity_type, entity, repos_data, total_stars, total_forks, total_watchers, languages, output_dir)

    def _print_summary(self, owner: str, entity_type: str, repos_data: List[Dict],
                      total_stars: int, total_forks: int, total_watchers: int, languages: Dict[str, int]):
        """Print analysis summary to console."""
        print("=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"Owner: {owner} ({entity_type})")
        print(f"Total repositories: {len(repos_data)}")
        print(f"Public repositories: {sum(1 for r in repos_data if not r['is_private'])}")
        print(f"Private repositories: {sum(1 for r in repos_data if r['is_private'])}")
        print(f"Forked repositories: {sum(1 for r in repos_data if r['is_fork'])}")
        print(f"Archived repositories: {sum(1 for r in repos_data if r['is_archived'])}")
        print(f"Total stars across all repos: {total_stars}")
        print(f"Total forks across all repos: {total_forks}")
        print(f"Total watchers across all repos: {total_watchers}")
        print(f"Total size: {sum(r['size_kb'] for r in repos_data) / 1024:.1f} MB")

        print(f"\n🏆 TOP STARRED REPOSITORIES:")
        starred_repos = sorted(repos_data, key=lambda x: x['stars'], reverse=True)
        for i, repo in enumerate(starred_repos[:10], 1):
            if repo['stars'] > 0:
                fork_indicator = " (Fork)" if repo['is_fork'] else ""
                print(f"  {i:2d}. {repo['name']}: {repo['stars']} ⭐{fork_indicator}")

        print(f"\n🍴 TOP FORKED REPOSITORIES:")
        forked_repos = sorted(repos_data, key=lambda x: x['forks'], reverse=True)
        for i, repo in enumerate(forked_repos[:10], 1):
            if repo['forks'] > 0:
                fork_indicator = " (Fork)" if repo['is_fork'] else ""
                print(f"  {i:2d}. {repo['name']}: {repo['forks']} forks{fork_indicator}")

        print(f"\n📊 TOP LANGUAGES:")
        sorted_languages = sorted(languages.items(), key=lambda x: x[1], reverse=True)
        for lang, count in sorted_languages[:10]:
            print(f"  {lang}: {count} repositories")

    def _generate_html_report(self, owner: str, entity_type: str, entity: Any, repos_data: List[Dict],
                             total_stars: int, total_forks: int, total_watchers: int,
                             languages: Dict[str, int], output_dir: str) -> Dict[str, Any]:
        """Generate HTML report and save data."""
        os.makedirs(output_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        html_filename = os.path.join(output_dir, f"github_org_{owner}_{timestamp}.html")
        json_filename = os.path.join(output_dir, f"github_org_{owner}_{timestamp}.json")

        # Prepare data for HTML
        starred_repos = sorted(repos_data, key=lambda x: x['stars'], reverse=True)
        forked_repos = sorted(repos_data, key=lambda x: x['forks'], reverse=True)
        recent_repos = sorted(repos_data, key=lambda x: x['updated_at'], reverse=True)

        # Language statistics
        sorted_languages = sorted(languages.items(), key=lambda x: x[1], reverse=True)

        html_content = self._generate_html_content(
            owner, entity_type, entity, repos_data, starred_repos, forked_repos, recent_repos,
            total_stars, total_forks, total_watchers, sorted_languages
        )

        # Save HTML report
        with open(html_filename, 'w', encoding='utf-8') as f:
            f.write(html_content)

        # Save JSON data
        output_data = {
            'generated_at': datetime.now().isoformat(),
            'owner': owner,
            'entity_type': entity_type,
            'total_repositories': len(repos_data),
            'total_stars': total_stars,
            'total_forks': total_forks,
            'total_watchers': total_watchers,
            'languages': dict(sorted_languages),
            'repositories': repos_data
        }

        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2)

        print(f"\n✅ HTML report saved to: {html_filename}")
        print(f"✅ JSON data saved to: {json_filename}")

        return output_data

    def _generate_html_content(self, owner: str, entity_type: str, entity: Any, repos_data: List[Dict],
                              starred_repos: List[Dict], forked_repos: List[Dict], recent_repos: List[Dict],
                              total_stars: int, total_forks: int, total_watchers: int,
                              sorted_languages: List[tuple]) -> str:
        """Generate the HTML content for the report."""

        # Get entity info
        entity_info = {
            'login': entity.login,
            'name': getattr(entity, 'name', None) or entity.login,
            'bio': getattr(entity, 'bio', None) or getattr(entity, 'description', None) or 'No description available',
            'avatar_url': entity.avatar_url,
            'html_url': entity.html_url,
            'public_repos': entity.public_repos,
            'followers': getattr(entity, 'followers', 0),
            'following': getattr(entity, 'following', 0),
            'created_at': entity.created_at.strftime('%B %Y') if entity.created_at else 'Unknown',
            'location': getattr(entity, 'location', None),
            'company': getattr(entity, 'company', None),
            'blog': getattr(entity, 'blog', None),
            'twitter': getattr(entity, 'twitter_username', None),
        }

        html_template = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GitHub {entity_type.title()} Analysis - {owner}</title>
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
            text-align: center;
            color: white;
            margin-bottom: 30px;
            padding: 40px 20px;
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }}

        .header h1 {{
            font-size: 3em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }}

        .entity-info {{
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 20px;
            margin: 20px 0;
            flex-wrap: wrap;
        }}

        .entity-avatar {{
            width: 80px;
            height: 80px;
            border-radius: 50%;
            border: 3px solid white;
            box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        }}

        .entity-details {{
            text-align: left;
        }}

        .entity-details h2 {{
            font-size: 1.5em;
            margin-bottom: 5px;
        }}

        .entity-meta {{
            font-size: 0.9em;
            opacity: 0.9;
        }}

        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}

        .stat-card {{
            background: white;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.1);
            text-align: center;
            transition: transform 0.3s ease;
        }}

        .stat-card:hover {{
            transform: translateY(-5px);
        }}

        .stat-card h3 {{
            font-size: 2.5em;
            color: #667eea;
            margin-bottom: 10px;
        }}

        .stat-card p {{
            color: #666;
            font-weight: 500;
        }}

        .section {{
            background: white;
            margin-bottom: 30px;
            border-radius: 15px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.1);
            overflow: hidden;
        }}

        .section-header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            font-size: 1.3em;
            font-weight: bold;
        }}

        .section-content {{
            padding: 20px;
        }}

        .repo-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
            gap: 20px;
        }}

        .repo-card {{
            border: 1px solid #e1e8ed;
            border-radius: 10px;
            padding: 20px;
            transition: all 0.3s ease;
            background: #f8f9fa;
        }}

        .repo-card:hover {{
            transform: translateY(-3px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            border-color: #667eea;
        }}

        .repo-name {{
            font-size: 1.2em;
            font-weight: bold;
            color: #667eea;
            text-decoration: none;
            margin-bottom: 10px;
            display: block;
        }}

        .repo-name:hover {{
            text-decoration: underline;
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
            flex-wrap: wrap;
        }}

        .repo-stat {{
            display: flex;
            align-items: center;
            gap: 5px;
            font-size: 0.9em;
            color: #586069;
        }}

        .repo-badges {{
            margin-top: 10px;
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
        }}

        .badge {{
            padding: 3px 8px;
            border-radius: 12px;
            font-size: 0.75em;
            font-weight: 500;
        }}

        .badge-language {{
            background: #f1f8ff;
            color: #0366d6;
        }}

        .badge-fork {{
            background: #fff5b4;
            color: #735c0f;
        }}

        .badge-private {{
            background: #ffeaa7;
            color: #2d3436;
        }}

        .badge-archived {{
            background: #fdcb6e;
            color: #2d3436;
        }}

        .language-chart {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
        }}

        .language-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 15px;
            background: #f8f9fa;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }}

        .rank-number {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            width: 30px;
            height: 30px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 0.9em;
            margin-right: 15px;
            flex-shrink: 0;
        }}

        .top-repo {{
            display: flex;
            align-items: flex-start;
            gap: 15px;
            padding: 15px;
            border-radius: 10px;
            background: #f8f9fa;
            margin-bottom: 15px;
            transition: all 0.3s ease;
        }}

        .top-repo:hover {{
            background: #e9ecef;
            transform: translateX(5px);
        }}

        .footer {{
            text-align: center;
            color: white;
            margin-top: 40px;
            padding: 20px;
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border-radius: 15px;
        }}

        @media (max-width: 768px) {{
            .stats-grid {{
                grid-template-columns: repeat(2, 1fr);
            }}

            .repo-grid {{
                grid-template-columns: 1fr;
            }}

            .entity-info {{
                flex-direction: column;
                text-align: center;
            }}

            .entity-details {{
                text-align: center;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>GitHub {entity_type.title()} Analysis</h1>
            <div class="entity-info">
                <img src="{entity_info['avatar_url']}" alt="{entity_info['name']}" class="entity-avatar">
                <div class="entity-details">
                    <h2>{html.escape(entity_info['name'])}</h2>
                    <div class="entity-meta">
                        <div>@{entity_info['login']} • {entity_type.title()}</div>
                        <div>{html.escape(entity_info['bio'])}</div>
                        {f"<div>📍 {html.escape(entity_info['location'])}</div>" if entity_info['location'] else ""}
                        {f"<div>🏢 {html.escape(entity_info['company'])}</div>" if entity_info['company'] else ""}
                        <div>📅 Joined {entity_info['created_at']}</div>
                    </div>
                </div>
            </div>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <h3>{len(repos_data)}</h3>
                <p>Total Repositories</p>
            </div>
            <div class="stat-card">
                <h3>{total_stars:,}</h3>
                <p>Total Stars</p>
            </div>
            <div class="stat-card">
                <h3>{total_forks:,}</h3>
                <p>Total Forks</p>
            </div>
            <div class="stat-card">
                <h3>{total_watchers:,}</h3>
                <p>Total Watchers</p>
            </div>
        </div>

        <div class="section">
            <div class="section-header">
                🏆 Most Starred Repositories
            </div>
            <div class="section-content">
                {self._generate_top_repos_html(starred_repos[:10], 'stars')}
            </div>
        </div>

        <div class="section">
            <div class="section-header">
                🍴 Most Forked Repositories
            </div>
            <div class="section-content">
                {self._generate_top_repos_html(forked_repos[:10], 'forks')}
            </div>
        </div>

        <div class="section">
            <div class="section-header">
                📊 Programming Languages
            </div>
            <div class="section-content">
                <div class="language-chart">
                    {self._generate_languages_html(sorted_languages[:12])}
                </div>
            </div>
        </div>

        <div class="section">
            <div class="section-header">
                📁 All Repositories ({len(repos_data)})
            </div>
            <div class="section-content">
                <div class="repo-grid">
                    {self._generate_all_repos_html(repos_data)}
                </div>
            </div>
        </div>

        <div class="footer">
            <p>Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
            <p>Powered by GitHub Organization Analyzer</p>
        </div>
    </div>
</body>
</html>
"""
        return html_template

    def _generate_top_repos_html(self, repos: List[Dict], metric: str) -> str:
        """Generate HTML for top repositories."""
        if not repos:
            return "<p>No repositories found.</p>"

        html_content = ""
        for i, repo in enumerate(repos, 1):
            if repo[metric] == 0:
                continue

            fork_badge = '<span class="badge badge-fork">Fork</span>' if repo['is_fork'] else ''
            private_badge = '<span class="badge badge-private">Private</span>' if repo['is_private'] else ''
            archived_badge = '<span class="badge badge-archived">Archived</span>' if repo['is_archived'] else ''

            metric_icon = "⭐" if metric == "stars" else "🍴"

            html_content += f"""
            <div class="top-repo">
                <div class="rank-number">{i}</div>
                <div style="flex: 1;">
                    <div>
                        <a href="{repo['url']}" class="repo-name" target="_blank">{html.escape(repo['name'])}</a>
                        <div class="repo-badges">
                            {fork_badge}
                            {private_badge}
                            {archived_badge}
                            <span class="badge badge-language">{html.escape(repo['language'])}</span>
                        </div>
                    </div>
                    <div class="repo-description">{html.escape(repo['description'][:150])}{'...' if len(repo['description']) > 150 else ''}</div>
                    <div class="repo-stats">
                        <span class="repo-stat">{metric_icon} {repo[metric]:,}</span>
                        <span class="repo-stat">⭐ {repo['stars']:,}</span>
                        <span class="repo-stat">🍴 {repo['forks']:,}</span>
                        <span class="repo-stat">👁️ {repo['watchers']:,}</span>
                    </div>
                </div>
            </div>
            """

        return html_content

    def _generate_languages_html(self, languages: List[tuple]) -> str:
        """Generate HTML for programming languages."""
        html_content = ""
        for lang, count in languages:
            html_content += f"""
            <div class="language-item">
                <span>{html.escape(lang)}</span>
                <span><strong>{count} repos</strong></span>
            </div>
            """
        return html_content

    def _generate_all_repos_html(self, repos: List[Dict]) -> str:
        """Generate HTML for all repositories."""
        # Sort by stars descending
        sorted_repos = sorted(repos, key=lambda x: x['stars'], reverse=True)

        html_content = ""
        for repo in sorted_repos:
            fork_badge = '<span class="badge badge-fork">Fork</span>' if repo['is_fork'] else ''
            private_badge = '<span class="badge badge-private">Private</span>' if repo['is_private'] else ''
            archived_badge = '<span class="badge badge-archived">Archived</span>' if repo['is_archived'] else ''

            html_content += f"""
            <div class="repo-card">
                <a href="{repo['url']}" class="repo-name" target="_blank">{html.escape(repo['name'])}</a>
                <div class="repo-description">{html.escape(repo['description'][:200])}{'...' if len(repo['description']) > 200 else ''}</div>
                <div class="repo-stats">
                    <span class="repo-stat">⭐ {repo['stars']:,}</span>
                    <span class="repo-stat">🍴 {repo['forks']:,}</span>
                    <span class="repo-stat">👁️ {repo['watchers']:,}</span>
                    <span class="repo-stat">📝 {repo['open_issues']} issues</span>
                </div>
                <div class="repo-badges">
                    {fork_badge}
                    {private_badge}
                    {archived_badge}
                    <span class="badge badge-language">{html.escape(repo['language'])}</span>
                </div>
            </div>
            """

        return html_content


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


def analyze_organization(owner: str, output_dir: str = "./output"):
    """
    Main function to analyze organization repositories.

    Args:
        owner: GitHub organization or username to analyze
        output_dir: Directory to save analysis results
    """
    # Get credentials
    token = get_github_token()
    if not token:
        print("❌ Error: GitHub token required. Set GITHUB_TOKEN or use 'gh auth login'")
        return

    # Initialize analyzer
    analyzer = GitHubOrgAnalyzer(token)

    # Run analysis
    results = analyzer.analyze_organization(owner, output_dir)
    return results


def main():
    """Main entry point for the organization analyzer."""
    parser = argparse.ArgumentParser(
        description="GitHub Organization/User Repository Analyzer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python github_org_analyzer.py microsoft
  python github_org_analyzer.py google --output-dir ~/analysis
  python github_org_analyzer.py torvalds

Environment Variables:
  GITHUB_TOKEN    - Your GitHub personal access token (required)
        """
    )

    parser.add_argument("owner",
                       help="GitHub organization or username to analyze")
    parser.add_argument("--output-dir", default="./output",
                       help="Output directory for analysis results (default: ./output)")

    args = parser.parse_args()

    # Run analysis
    analyze_organization(args.owner, args.output_dir)


if __name__ == "__main__":
    main()