#!/usr/bin/env python3
"""
Fork Repository Updater
Updates all forked repositories with their upstream master/main branches.

Requirements:
- pip install requests
- git must be installed and configured
- GitHub personal access token with repo permissions
"""

import os
import subprocess
import requests
import json
from typing import List, Dict, Optional
import time
import shutil
import glob
from datetime import datetime
import html

class ForkUpdater:
    def __init__(self, github_token: str, username: str, remove_ci: bool = True, use_ssh: bool = False):
        """
        Initialize the fork updater.

        Args:
            github_token: GitHub personal access token
            username: Your GitHub username
            remove_ci: Whether to remove CI/CD configuration files (default: True)
        """
        self.token = github_token
        self.username = username
        self.remove_ci = remove_ci
        self.headers = {
            'Authorization': f'token {github_token}',
            'Accept': 'application/vnd.github.v3+json'
        }
        self.base_url = 'https://api.github.com'
        self.sync_results = []  # Track sync results for HTML report
        # Preferred transport for git operations (False uses HTTPS, True uses SSH)
        self._use_ssh_default = use_ssh

        # CI/CD files and directories to remove
        # IMPORTANT: Only CI/CD configuration files, never source code or essential project files
        self.ci_patterns = [
            # GitHub Actions (only workflows directory)
            '.github/workflows/',
            # Travis CI
            '.travis.yml',
            # CircleCI
            '.circleci/',
            # Jenkins
            'Jenkinsfile',
            'jenkins.yml',
            # GitLab CI
            '.gitlab-ci.yml',
            # Azure Pipelines
            'azure-pipelines.yml',
            '.azure/',
            # AppVeyor
            'appveyor.yml',
            '.appveyor.yml',
            # Buildkite
            '.buildkite/',
            # Drone CI
            '.drone.yml',
            # TeamCity
            '.teamcity/',
            # CodeShip
            'codeship-services.yml',
            'codeship-steps.yml',
            # Wercker
            'wercker.yml',
            # Shippable
            'shippable.yml',
            # Semaphore
            '.semaphore/',
            # Codefresh
            'codefresh.yml',
            # Buddy
            'buddy.yml',
            # GitHub Dependabot (CI-related)
            '.github/dependabot.yml',
            '.github/dependabot.yaml',
            # Codecov
            'codecov.yml',
            '.codecov.yml',
            # Bitrise
            'bitrise.yml',
            # Concourse
            'pipeline.yml',
            '.concourse.yml'
        ]
    
    def get_repo_details(self, owner: str, repo_name: str) -> Dict:
        """Get detailed repository information including parent data."""
        url = f"{self.base_url}/repos/{owner}/{repo_name}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()

    def get_forked_repos(self) -> List[Dict]:
        """Get all forked repositories for the user."""
        print(f"Fetching forked repositories for {self.username}...")

        all_forks = []
        page = 1

        # First, get all repositories to find forks
        while True:
            url = f"{self.base_url}/user/repos"
            params = {
                'type': 'owner',
                'per_page': 100,
                'page': page
            }

            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()

            page_repos = response.json()
            if not page_repos:
                break

            # Track all forks for counting
            page_forks = [repo for repo in page_repos if repo['fork']]
            all_forks.extend(page_forks)

            page += 1

        if not all_forks:
            print("No forked repositories found.")
            return []

        print(f"Found {len(all_forks)} forked repositories. Fetching detailed parent information...")

        repos_with_parent_info = []
        failed_repos = []

        # Fetch detailed information for each fork to get parent data
        for i, repo in enumerate(all_forks):
            repo_name = repo['name']
            print(f"  [{i+1}/{len(all_forks)}] Checking {repo_name}...")

            try:
                detailed_repo = self.get_repo_details(self.username, repo_name)

                # Debug: Print sample repo structure for the first fork found
                if i == 0:
                    print(f"  Debug: Sample detailed fork structure for '{detailed_repo['name']}':")
                    print(f"    Has 'parent' key: {'parent' in detailed_repo}")
                    if 'parent' in detailed_repo and detailed_repo['parent']:
                        parent = detailed_repo['parent']
                        print(f"    Parent full_name: {parent.get('full_name', 'MISSING')}")
                        print(f"    Parent clone_url: {parent.get('clone_url', 'MISSING')}")
                    else:
                        print(f"    Parent value: {detailed_repo.get('parent', 'KEY_MISSING')}")

                # Check if parent information is available and complete
                if ('parent' in detailed_repo and detailed_repo['parent'] is not None):
                    parent = detailed_repo['parent']
                    if ('clone_url' in parent and 'owner' in parent and 'name' in parent and
                        parent['owner'] is not None and 'login' in parent['owner']):
                        repos_with_parent_info.append(detailed_repo)
                    else:
                        failed_repos.append(repo_name)
                        print(f"    Warning: Fork '{repo_name}' has incomplete parent data")
                else:
                    failed_repos.append(repo_name)
                    print(f"    Warning: Fork '{repo_name}' has no parent information (may be disconnected)")

                # Small delay to be respectful to GitHub API
                time.sleep(0.1)

            except Exception as e:
                failed_repos.append(repo_name)
                print(f"    Error fetching details for '{repo_name}': {str(e)}")
                continue

        processable_forks = len(repos_with_parent_info)
        failed_forks = len(failed_repos)

        print(f"\nSummary:")
        print(f"  - {processable_forks} processable (have valid parent information)")
        if failed_forks > 0:
            print(f"  - {failed_forks} failed (disconnected or missing parent information)")

        if not repos_with_parent_info:
            print("  Warning: No repositories have valid parent information.")
            print("  This might indicate disconnected forks or API permission issues.")

        return repos_with_parent_info
    
    def get_default_branch(self, owner: str, repo: str) -> str:
        """Get the default branch of a repository."""
        url = f"{self.base_url}/repos/{owner}/{repo}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()['default_branch']
    
    def run_git_command(self, command: List[str], cwd: str) -> subprocess.CompletedProcess:
        """Run a git command and return the result."""
        try:
            result = subprocess.run(
                command, 
                cwd=cwd, 
                capture_output=True, 
                text=True, 
                check=True
            )
            return result
        except subprocess.CalledProcessError as e:
            print(f"Git command failed: {' '.join(command)}")
            print(f"Error: {e.stderr}")
            raise
    
    def _select_clone_url(self, repo: Dict, use_ssh: Optional[bool] = None) -> str:
        """Select appropriate clone URL based on transport preference."""
        transport_ssh = self._use_ssh_default if use_ssh is None else use_ssh
        if transport_ssh and 'ssh_url' in repo and repo['ssh_url']:
            return repo['ssh_url']
        return repo['clone_url']

    def clone_or_update_repo(self, repo: Dict, base_dir: str, use_ssh: Optional[bool] = None) -> bool:
        """Clone repository if it doesn't exist locally, or navigate to existing repo."""
        repo_name = repo['name']
        repo_path = os.path.join(base_dir, repo_name)

        if not os.path.exists(repo_path):
            print(f"  Cloning {repo_name}...")
            clone_url = self._select_clone_url(repo, use_ssh)
            self.run_git_command(['git', 'clone', clone_url], base_dir)
        else:
            print(f"  Repository {repo_name} already exists locally.")

        return True
    
    def setup_upstream(self, repo: Dict, repo_path: str, use_ssh: Optional[bool] = None) -> str:
        """Setup upstream remote and get default branch."""
        # Check if parent information is available
        if 'parent' not in repo or repo['parent'] is None:
            raise ValueError(f"Repository {repo['name']} does not have parent information available. This may be a disconnected fork.")

        parent = repo['parent']
        if 'clone_url' not in parent or 'owner' not in parent or 'name' not in parent:
            raise ValueError(f"Repository {repo['name']} has incomplete parent information.")

        # Choose upstream URL based on transport
        transport_ssh = self._use_ssh_default if use_ssh is None else use_ssh
        if transport_ssh and 'ssh_url' in parent and parent['ssh_url']:
            upstream_url = parent['ssh_url']
        else:
            upstream_url = parent['clone_url']
        upstream_owner = parent['owner']['login']
        upstream_repo = parent['name']
        
        # Check if upstream remote exists
        try:
            result = self.run_git_command(['git', 'remote', 'get-url', 'upstream'], repo_path)
            print(f"  Upstream already configured: {result.stdout.strip()}")
        except subprocess.CalledProcessError:
            print(f"  Adding upstream remote...")
            self.run_git_command(['git', 'remote', 'add', 'upstream', upstream_url], repo_path)
        
        # Get the default branch of the upstream repository
            default_branch = self.get_default_branch(upstream_owner, upstream_repo)
            print(f"  Upstream default branch: {default_branch}")
        
        return default_branch

    def remove_ci_files(self, repo_path: str) -> List[str]:
        """Remove CI/CD configuration files from the repository."""
        if not self.remove_ci:
            print(f"  CI/CD file removal disabled (--no-remove-ci specified)")
            return []

        removed_files = []
        repo_name = os.path.basename(repo_path)
        found_ci_files = []

        print(f"  🔍 Scanning for CI/CD configuration files to remove...")

        # First, scan for existing CI files without removing them
        for pattern in self.ci_patterns:
            full_pattern = os.path.join(repo_path, pattern)

            # Handle directory patterns
            if pattern.endswith('/'):
                if os.path.isdir(full_pattern.rstrip('/')):
                    found_ci_files.append(f"{pattern.rstrip('/')} (directory)")

            # Handle specific file patterns
            else:
                if os.path.exists(full_pattern):
                    if os.path.isdir(full_pattern):
                        found_ci_files.append(f"{pattern} (directory)")
                    else:
                        found_ci_files.append(f"{pattern} (file)")

        if not found_ci_files:
            print(f"  ✅ No CI/CD configuration files found - repository is clean")
            return []

        print(f"  📋 Found {len(found_ci_files)} CI/CD configuration items:")
        for item in found_ci_files:
            print(f"    - {item}")

        print(f"  🗑️  Removing CI/CD configuration files...")

        # Now remove the files
        for pattern in self.ci_patterns:
            full_pattern = os.path.join(repo_path, pattern)

            # Handle directory patterns
            if pattern.endswith('/'):
                if os.path.isdir(full_pattern.rstrip('/')):
                    try:
                        # List contents before removal for detailed logging
                        contents = []
                        for root, dirs, files in os.walk(full_pattern.rstrip('/')):
                            for file in files:
                                rel_path = os.path.relpath(os.path.join(root, file), repo_path)
                                contents.append(rel_path)

                        shutil.rmtree(full_pattern.rstrip('/'))
                        removed_files.append(pattern.rstrip('/'))
                        print(f"    ✅ Removed CI directory: {pattern.rstrip('/')}")
                        if contents:
                            print(f"       📁 Contained {len(contents)} files:")
                            for file_path in contents:
                                print(f"         🗑️  {file_path}")
                        else:
                            print(f"       📁 Directory was empty")
                    except Exception as e:
                        print(f"    ❌ Warning: Could not remove {pattern}: {e}")

            # Handle specific file patterns
            else:
                if os.path.exists(full_pattern):
                    try:
                        if os.path.isdir(full_pattern):
                            # List contents for directories
                            contents = []
                            for root, dirs, files in os.walk(full_pattern):
                                for file in files:
                                    rel_path = os.path.relpath(os.path.join(root, file), repo_path)
                                    contents.append(rel_path)

                            shutil.rmtree(full_pattern)
                            removed_files.append(pattern)
                            print(f"    ✅ Removed CI directory: {pattern}")
                            if contents:
                                print(f"       📁 Contained {len(contents)} files:")
                                for file_path in contents:
                                    print(f"         🗑️  {file_path}")
                            else:
                                print(f"       📁 Directory was empty")
                        else:
                            os.remove(full_pattern)
                            removed_files.append(pattern)
                            print(f"    ✅ Removed CI file: {pattern}")
                            print(f"       🗑️  File path: {os.path.relpath(full_pattern, repo_path)}")
                    except Exception as e:
                        print(f"    ❌ Warning: Could not remove {pattern}: {e}")

        if removed_files:
            print(f"  🎯 Successfully removed {len(removed_files)} CI/CD configuration items")
            print(f"  📝 Removed items: {', '.join(removed_files)}")
        else:
            print(f"  ℹ️  No CI/CD files were removed (may have been warnings above)")

        return removed_files

    def commit_ci_removal(self, repo_path: str, removed_files: List[str]) -> bool:
        """Commit the removal of CI files if any were removed."""
        if not removed_files:
            return False

        print(f"  📝 Creating commit for CI/CD file removal...")

        try:
            # Stage the removed files
            print(f"  📦 Staging {len(removed_files)} removed items for commit...")
            for file_path in removed_files:
                self.run_git_command(['git', 'rm', '-r', '--ignore-unmatch', file_path], repo_path)

            # Check if there are changes to commit
            result = self.run_git_command(['git', 'status', '--porcelain'], repo_path)
            if not result.stdout.strip():
                print(f"  ℹ️  No git changes detected - files may have already been committed")
                return False

            # Commit the changes
            commit_message = f"Remove CI/CD configurations from fork\n\nThis commit removes CI/CD configuration files that were inherited from the upstream repository.\nThese files are not needed in personal forks and may cause unwanted CI/CD pipeline executions.\n\nRemoved {len(removed_files)} CI/CD configuration items:\n" + "\n".join(f"- {f}" for f in removed_files) + f"\n\n🤖 Automated cleanup by Fork Updater"

            self.run_git_command(['git', 'commit', '-m', commit_message], repo_path)
            print(f"  ✅ Successfully committed CI/CD file removal")
            print(f"  📋 Commit includes removal of: {', '.join(removed_files)}")
            return True

        except subprocess.CalledProcessError as e:
            print(f"  ❌ Warning: Could not commit CI removal changes: {e}")
            return False

    def get_commits_info(self, repo_path: str, branch: str, since_commit: Optional[str] = None) -> List[Dict]:
        """Get commit information for reporting."""
        try:
            # Get commit log
            if since_commit:
                cmd = ['git', 'log', f'{since_commit}..HEAD', '--pretty=format:%H|%an|%ae|%ad|%s', '--date=iso']
            else:
                cmd = ['git', 'log', '--pretty=format:%H|%an|%ae|%ad|%s', '--date=iso', '-10']  # Last 10 commits

            result = self.run_git_command(cmd, repo_path)

            commits = []
            for line in result.stdout.strip().split('\n'):
                if line.strip():
                    parts = line.split('|')
                    if len(parts) >= 5:
                        commits.append({
                            'hash': parts[0],
                            'author_name': parts[1],
                            'author_email': parts[2],
                            'date': parts[3],
                            'message': '|'.join(parts[4:])  # Join back in case message had | characters
                        })

            return commits
        except Exception as e:
            print(f"  Warning: Could not get commit info: {e}")
            return []

    def sync_fork(self, repo: Dict, repo_path: str) -> bool:
        """Sync the fork with upstream."""
        try:
            repo_name = repo['name']
            print(f"\nSyncing {repo_name}...")

            # Setup upstream remote and get default branch
            default_branch = self.setup_upstream(repo, repo_path)

            # Get current commit hash for tracking new commits
            pre_merge_result = self.run_git_command(['git', 'rev-parse', 'HEAD'], repo_path)
            pre_merge_commit = pre_merge_result.stdout.strip()

            # Fetch upstream changes
            print(f"  Fetching upstream changes...")
            self.run_git_command(['git', 'fetch', 'upstream'], repo_path)

            # Checkout default branch
            print(f"  Checking out {default_branch}...")
            self.run_git_command(['git', 'checkout', default_branch], repo_path)

            # Check if there are any local changes
            result = self.run_git_command(['git', 'status', '--porcelain'], repo_path)
            if result.stdout.strip():
                print(f"  Warning: Local changes detected in {repo_name}. Stashing...")
                self.run_git_command(['git', 'stash'], repo_path)

            # Merge upstream changes
            print(f"  Merging upstream/{default_branch}...")
            merge_result = self.run_git_command(['git', 'merge', f'upstream/{default_branch}'], repo_path)

            # Get new commits that were merged
            new_commits = self.get_commits_info(repo_path, default_branch, pre_merge_commit)

            # Remove CI/CD files if enabled
            removed_ci_files = self.remove_ci_files(repo_path)
            ci_commit_made = self.commit_ci_removal(repo_path, removed_ci_files)

            # Push changes to origin
            print(f"  Pushing changes to origin...")
            try:
                self.run_git_command(['git', 'push', 'origin', default_branch], repo_path)
            except subprocess.CalledProcessError as e:
                if 'workflow' in e.stderr and 'refusing to allow' in e.stderr:
                    print(f"  ⚠️  Warning: Cannot push workflow files (missing 'workflow' scope in token)")
                    print(f"  📋 Repository {repo_name} updated locally but not pushed due to workflow restrictions")
                    print(f"  💡 To fix: Add 'workflow' scope to your GitHub token at https://github.com/settings/tokens")
                    return False
                else:
                    raise  # Re-raise other git errors

            # Store sync results for HTML report
            parent = repo.get('parent', {})
            sync_info = {
                'repo_name': repo_name,
                'repo_url': repo.get('html_url', f"https://github.com/{self.username}/{repo_name}"),
                'parent_name': parent.get('full_name', 'Unknown') if parent else 'Unknown',
                'parent_url': parent.get('html_url', '') if parent else '',
                'default_branch': default_branch,
                'new_commits': new_commits,
                'ci_files_removed': removed_ci_files,
                'ci_commit_made': ci_commit_made,
                'sync_date': datetime.now().isoformat(),
                'status': 'success'
            }
            self.sync_results.append(sync_info)

            success_message = f"  ✅ Successfully synced {repo_name}"
            if ci_commit_made:
                success_message += " (CI files removed)"
            if new_commits:
                success_message += f" ({len(new_commits)} new commits)"
            print(success_message)
            return True

        except subprocess.CalledProcessError as e:
            # Store failed sync for HTML report
            parent = repo.get('parent', {})
            sync_info = {
                'repo_name': repo_name,
                'repo_url': repo.get('html_url', f"https://github.com/{self.username}/{repo_name}"),
                'parent_name': parent.get('full_name', 'Unknown') if parent else 'Unknown',
                'parent_url': parent.get('html_url', '') if parent else '',
                'default_branch': default_branch if 'default_branch' in locals() else 'unknown',
                'new_commits': [],
                'ci_files_removed': [],
                'ci_commit_made': False,
                'sync_date': datetime.now().isoformat(),
                'status': 'failed',
                'error': str(e)
            }
            self.sync_results.append(sync_info)
            print(f"  ❌ Failed to sync {repo_name}: {str(e)}")
            return False
        except Exception as e:
            # Store failed sync for HTML report
            parent = repo.get('parent', {})
            sync_info = {
                'repo_name': repo_name,
                'repo_url': repo.get('html_url', f"https://github.com/{self.username}/{repo_name}"),
                'parent_name': parent.get('full_name', 'Unknown') if parent else 'Unknown',
                'parent_url': parent.get('html_url', '') if parent else '',
                'default_branch': default_branch if 'default_branch' in locals() else 'unknown',
                'new_commits': [],
                'ci_files_removed': [],
                'ci_commit_made': False,
                'sync_date': datetime.now().isoformat(),
                'status': 'failed',
                'error': str(e)
            }
            self.sync_results.append(sync_info)
            print(f"  ❌ Unexpected error syncing {repo_name}: {str(e)}")
            return False
    
    def display_forks_preview(self, forked_repos: List[Dict]) -> None:
        """Display a preview of all forks that would be updated."""
        print(f"\n📋 The following {len(forked_repos)} forked repositories will be updated:")
        print("=" * 80)

        for i, repo in enumerate(forked_repos, 1):
            repo_name = repo['name']
            parent = repo.get('parent', {})
            upstream_name = parent.get('full_name', 'Unknown') if parent else 'Unknown'

            print(f"{i:3d}. {repo_name}")
            print(f"     ↳ Upstream: {upstream_name}")

        print("=" * 80)

    def confirm_proceed(self) -> bool:
        """Ask user for confirmation before proceeding with updates."""
        while True:
            try:
                response = input("\n🔄 Do you want to proceed with updating these repositories? (y/N): ").strip().lower()
                if response in ['y', 'yes']:
                    return True
                elif response in ['n', 'no', '']:
                    return False
                else:
                    print("Please enter 'y' for yes or 'n' for no.")
            except KeyboardInterrupt:
                print("\n\n⚠️  Operation cancelled by user.")
                return False
            except EOFError:
                print("\n\n⚠️  Input error. Assuming 'no'.")
                return False

    def generate_html_report(self, output_dir: str = "./output") -> Optional[str]:
        """Generate HTML report of sync results."""
        if not self.sync_results:
            print("No sync results to report.")
            return None

        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)

        # Generate report data
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_data = self._prepare_report_data()

        # Generate HTML content
        html_content = self._generate_html_content(report_data)

        # Write HTML file
        html_filename = f"fork_sync_report_{self.username}_{timestamp}.html"
        html_filepath = os.path.join(output_dir, html_filename)

        with open(html_filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)

        # Also save JSON data
        json_filename = f"fork_sync_data_{self.username}_{timestamp}.json"
        json_filepath = os.path.join(output_dir, json_filename)

        with open(json_filepath, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)

        print(f"\n📄 HTML report generated: {html_filepath}")
        print(f"📊 JSON data saved: {json_filepath}")

        return html_filepath

    def _prepare_report_data(self) -> Dict:
        """Prepare data for the HTML report."""
        successful_syncs = [r for r in self.sync_results if r['status'] == 'success']
        failed_syncs = [r for r in self.sync_results if r['status'] == 'failed']

        total_new_commits = sum(len(r['new_commits']) for r in successful_syncs)
        total_ci_removed = sum(len(r['ci_files_removed']) for r in successful_syncs)

        return {
            'generated_at': datetime.now().isoformat(),
            'username': self.username,
            'summary': {
                'total_repositories': len(self.sync_results),
                'successful_syncs': len(successful_syncs),
                'failed_syncs': len(failed_syncs),
                'total_new_commits': total_new_commits,
                'total_ci_files_removed': total_ci_removed
            },
            'sync_results': self.sync_results
        }

    def _generate_html_content(self, data: Dict) -> str:
        """Generate HTML content for the sync report."""
        html_template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Fork Sync Report - {username}</title>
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
            background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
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

        .header p {{
            font-size: 1.1rem;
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
            color: #28a745;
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
        }}

        .section-content {{
            padding: 20px;
        }}

        .repo-card {{
            border: 1px solid #e1e4e8;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
            transition: transform 0.2s, box-shadow 0.2s;
        }}

        .repo-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}

        .repo-card.success {{
            border-left: 4px solid #28a745;
        }}

        .repo-card.failed {{
            border-left: 4px solid #dc3545;
        }}

        .repo-header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 15px;
        }}

        .repo-title {{
            font-size: 1.2rem;
            font-weight: bold;
            color: #0366d6;
            text-decoration: none;
            margin-bottom: 5px;
        }}

        .repo-title:hover {{
            text-decoration: underline;
        }}

        .status-badge {{
            padding: 4px 12px;
            border-radius: 15px;
            font-size: 0.75rem;
            font-weight: bold;
            text-transform: uppercase;
        }}

        .status-success {{
            background-color: #d4edda;
            color: #155724;
        }}

        .status-failed {{
            background-color: #f8d7da;
            color: #721c24;
        }}

        .repo-info {{
            color: #586069;
            margin-bottom: 15px;
        }}

        .commits-section {{
            background-color: #f6f8fa;
            border: 1px solid #e1e4e8;
            border-radius: 5px;
            padding: 15px;
            margin-top: 15px;
        }}

        .commit-item {{
            padding: 10px 0;
            border-bottom: 1px solid #e1e4e8;
        }}

        .commit-item:last-child {{
            border-bottom: none;
        }}

        .commit-hash {{
            font-family: monospace;
            font-size: 0.9rem;
            color: #586069;
        }}

        .commit-message {{
            font-weight: bold;
            margin: 5px 0;
        }}

        .commit-author {{
            font-size: 0.9rem;
            color: #586069;
        }}

        .error-message {{
            background-color: #f8d7da;
            border: 1px solid #f5c6cb;
            border-radius: 5px;
            padding: 10px;
            margin-top: 10px;
            color: #721c24;
        }}

        .footer {{
            text-align: center;
            color: #586069;
            margin-top: 40px;
            padding: 20px;
            border-top: 1px solid #e1e4e8;
        }}

        @media (max-width: 768px) {{
            .container {{
                padding: 10px;
            }}

            .header h1 {{
                font-size: 2rem;
            }}

            .stats-grid {{
                grid-template-columns: repeat(2, 1fr);
            }}

            .repo-header {{
                flex-direction: column;
                align-items: flex-start;
                gap: 10px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔄 Fork Sync Report</h1>
            <p>Repository synchronization results for {username}</p>
            <p>Generated on {generation_date}</p>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <span class="stat-number">{total_repos}</span>
                <div class="stat-label">Total Repositories</div>
            </div>
            <div class="stat-card">
                <span class="stat-number">{successful_syncs}</span>
                <div class="stat-label">Successful Syncs</div>
            </div>
            <div class="stat-card">
                <span class="stat-number">{failed_syncs}</span>
                <div class="stat-label">Failed Syncs</div>
            </div>
            <div class="stat-card">
                <span class="stat-number">{total_commits}</span>
                <div class="stat-label">New Commits Synced</div>
            </div>
            <div class="stat-card">
                <span class="stat-number">{total_ci_removed}</span>
                <div class="stat-label">CI Files Removed</div>
            </div>
        </div>

        {sync_results_section}

        <div class="footer">
            <p>Generated by Fork Updater Tool</p>
            <p>Sync completed on {generation_date}</p>
        </div>
    </div>
</body>
</html>"""

        # Prepare sync results section
        sync_results_html = self._generate_sync_results_html(data['sync_results'])

        # Generate final HTML
        html_content = html_template.format(
            username=html.escape(data['username']),
            generation_date=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            total_repos=data['summary']['total_repositories'],
            successful_syncs=data['summary']['successful_syncs'],
            failed_syncs=data['summary']['failed_syncs'],
            total_commits=data['summary']['total_new_commits'],
            total_ci_removed=data['summary']['total_ci_files_removed'],
            sync_results_section=sync_results_html
        )

        return html_content

    def _generate_sync_results_html(self, sync_results: List[Dict]) -> str:
        """Generate HTML for sync results section."""
        if not sync_results:
            return '<div class="section"><div class="section-content"><p>No sync results available.</p></div></div>'

        successful_syncs = [r for r in sync_results if r['status'] == 'success']
        failed_syncs = [r for r in sync_results if r['status'] == 'failed']

        sections = []

        if successful_syncs:
            success_cards = []
            for result in successful_syncs:
                commits_html = ''
                if result['new_commits']:
                    commit_items = []
                    for commit in result['new_commits'][:5]:  # Show first 5 commits
                        commit_items.append(f"""
                        <div class="commit-item">
                            <div class="commit-hash">{html.escape(commit['hash'][:8])}</div>
                            <div class="commit-message">{html.escape(commit['message'])}</div>
                            <div class="commit-author">{html.escape(commit['author_name'])} - {commit['date']}</div>
                        </div>""")

                    if len(result['new_commits']) > 5:
                        commit_items.append(f'<div class="commit-item"><em>... and {len(result["new_commits"]) - 5} more commits</em></div>')

                    commits_html = f"""
                    <div class="commits-section">
                        <h4>📝 New Commits ({len(result['new_commits'])})</h4>
                        {''.join(commit_items)}
                    </div>"""

                ci_html = ''
                if result['ci_files_removed']:
                    ci_html = f"""
                    <div class="commits-section">
                        <h4>🗑️ CI Files Removed ({len(result['ci_files_removed'])})</h4>
                        <p>{', '.join(result['ci_files_removed'])}</p>
                    </div>"""

                success_cards.append(f"""
                <div class="repo-card success">
                    <div class="repo-header">
                        <div>
                            <a href="{result['repo_url']}" target="_blank" class="repo-title">{html.escape(result['repo_name'])}</a>
                            <div class="repo-info">
                                🍴 Forked from <a href="{result['parent_url']}" target="_blank">{html.escape(result['parent_name'])}</a><br>
                                📅 Synced on {result['sync_date'][:19].replace('T', ' ')}
                            </div>
                        </div>
                        <span class="status-badge status-success">Success</span>
                    </div>
                    {commits_html}
                    {ci_html}
                </div>""")

            sections.append(f"""
            <div class="section">
                <div class="section-header">
                    <h2>✅ Successfully Synced Repositories ({len(successful_syncs)})</h2>
                </div>
                <div class="section-content">
                    {''.join(success_cards)}
                </div>
            </div>""")

        if failed_syncs:
            failed_cards = []
            for result in failed_syncs:
                error_html = ''
                if 'error' in result:
                    error_html = f'<div class="error-message">Error: {html.escape(result["error"])}</div>'

                failed_cards.append(f"""
                <div class="repo-card failed">
                    <div class="repo-header">
                        <div>
                            <a href="{result['repo_url']}" target="_blank" class="repo-title">{html.escape(result['repo_name'])}</a>
                            <div class="repo-info">
                                🍴 Forked from <a href="{result['parent_url']}" target="_blank">{html.escape(result['parent_name'])}</a><br>
                                📅 Attempted on {result['sync_date'][:19].replace('T', ' ')}
                            </div>
                        </div>
                        <span class="status-badge status-failed">Failed</span>
                    </div>
                    {error_html}
                </div>""")

            sections.append(f"""
            <div class="section">
                <div class="section-header">
                    <h2>❌ Failed Sync Attempts ({len(failed_syncs)})</h2>
                </div>
                <div class="section-content">
                    {''.join(failed_cards)}
                </div>
            </div>""")

        return ''.join(sections)

    def update_all_forks(self, base_dir: str = "./repos", use_ssh: bool = False) -> None:
        """Update all forked repositories."""
        # Pre-flight hint for HTTPS if GH CLI / credential helper not configured
        if not use_ssh:
            try:
                import shutil, subprocess
                gh_path = shutil.which('gh')
                gh_ok = False
                if gh_path:
                    try:
                        subprocess.run(['gh', 'auth', 'status'], capture_output=True, text=True, timeout=5, check=True)
                        gh_ok = True
                    except Exception:
                        gh_ok = False
                if not gh_ok:
                    # Check if a credential helper is configured
                    try:
                        result = subprocess.run(['git', 'config', '--get', 'credential.helper'], capture_output=True, text=True, timeout=5)
                        if result.returncode != 0 or not result.stdout.strip():
                            print("💡 Tip: For HTTPS pushes, configure auth once with 'gh auth login' and 'gh auth setup-git', or use --use-ssh.")
                    except Exception:
                        print("💡 Tip: For HTTPS pushes, configure auth once with 'gh auth login' and 'gh auth setup-git', or use --use-ssh.")
            except Exception:
                pass

        # Create base directory if it doesn't exist
        os.makedirs(base_dir, exist_ok=True)

        # Get all forked repositories
        forked_repos = self.get_forked_repos()

        if not forked_repos:
            print("No forked repositories found.")
            return

        # Display preview and ask for confirmation
        self.display_forks_preview(forked_repos)
        if not self.confirm_proceed():
            print("⚠️  Update operation cancelled by user.")
            return

        print(f"\n🚀 Starting update process for {len(forked_repos)} repositories...")
        # Apply chosen transport for the duration of this run
        self._use_ssh_default = use_ssh

        successful_syncs = 0
        failed_syncs = 0
        workflow_restricted = 0
        
        for repo in forked_repos:
            repo_name = repo['name']
            repo_path = os.path.join(base_dir, repo_name)
            
            try:
                # Clone or navigate to existing repository
                self.clone_or_update_repo(repo, base_dir, use_ssh)
                
                # Sync the fork
                # Ensure upstream uses the same transport
                sync_result = self.sync_fork(repo, repo_path)
                if sync_result is True:
                    successful_syncs += 1
                elif sync_result is False:
                    # Check if it was a workflow restriction
                    workflow_restricted += 1
                else:
                    failed_syncs += 1
                    
            except Exception as e:
                print(f"❌ Failed to process {repo_name}: {str(e)}")
                failed_syncs += 1
            
            # Small delay between repositories to be respectful to GitHub API
            time.sleep(1)
        
        print(f"\n🎉 Sync completed!")
        print(f"✅ Successfully synced: {successful_syncs} repositories")
        if workflow_restricted > 0:
            print(f"⚠️  Workflow-restricted: {workflow_restricted} repositories (updated locally, not pushed)")
        if failed_syncs > 0:
            print(f"❌ Failed to sync: {failed_syncs} repositories")
        if workflow_restricted > 0:
            print(f"\n💡 To fix workflow restrictions, add 'workflow' scope to your GitHub token:")
            print(f"   https://github.com/settings/tokens")

        # Generate HTML report
        if self.sync_results:
            try:
                html_report_path = self.generate_html_report()
                if html_report_path:
                    print(f"\n🌐 Open the HTML report to view detailed sync results:")
                    print(f"   {html_report_path}")
            except Exception as e:
                print(f"\n⚠️  Warning: Could not generate HTML report: {e}")

def main():
    """Main function to run the fork updater."""
    import argparse
    
    # Set up command line argument parsing
    parser = argparse.ArgumentParser(
        description="Update all forked repositories with their upstream master/main branches",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python fork_updater.py                           # Uses default ./my_forks directory
  python fork_updater.py -d ~/Projects/forks      # Custom directory
  python fork_updater.py --repos-dir /tmp/repos   # Another custom directory
  
Environment Variables:
  GITHUB_TOKEN    - Your GitHub personal access token (required)
  GITHUB_USERNAME - Your GitHub username (required)
        """
    )
    
    parser.add_argument(
        '-d', '--repos-dir',
        type=str,
        default='./my_forks',
        help='Directory where repositories will be cloned/managed (default: ./my_forks)'
    )

    parser.add_argument(
        '--no-remove-ci',
        action='store_true',
        help='Keep CI/CD configuration files (by default they are removed from forks)'
    )

    parser.add_argument(
        '--version',
        action='version',
        version='Fork Updater 1.0'
    )
    
    args = parser.parse_args()

    # Load configuration from config.json if available
    config = {}
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.json')

    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            print(f"📋 Loaded configuration from {config_path}")
        except Exception as e:
            print(f"⚠️  Warning: Could not load config.json: {e}")

    # Get GitHub credentials (try config.json first, then environment variables)
    if config:
        github_token_env = config.get('github_token_env', 'GITHUB_TOKEN')
        github_username_env = config.get('github_username_env', 'GITHUB_USERNAME')
        GITHUB_TOKEN = os.getenv(github_token_env)
        GITHUB_USERNAME = os.getenv(github_username_env)
    else:
        GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')
        GITHUB_USERNAME = os.getenv('GITHUB_USERNAME')

    if not GITHUB_TOKEN:
        print("❌ Please set the GitHub token environment variable")
        if config:
            token_env = config.get('github_token_env', 'GITHUB_TOKEN')
            print(f"Set environment variable: {token_env}")
        else:
            print("Set environment variable: GITHUB_TOKEN")
        print("Create a personal access token at: https://github.com/settings/tokens")
        print("Token needs 'repo' and 'workflow' permissions")
        return

    if not GITHUB_USERNAME:
        print("❌ Please set the GitHub username environment variable")
        if config:
            username_env = config.get('github_username_env', 'GITHUB_USERNAME')
            print(f"Set environment variable: {username_env}")
        else:
            print("Set environment variable: GITHUB_USERNAME")
        return
    
    # You can also set these directly (not recommended for security):
    # GITHUB_TOKEN = "your_github_token_here"
    # GITHUB_USERNAME = "your_username_here"
    
    # Get the repository directory from command line argument or config
    if args.repos_dir == './my_forks' and config and 'default_repos_dir' in config:
        # Use config default if user didn't specify a custom directory
        REPOS_DIR = os.path.expanduser(config['default_repos_dir'])
    else:
        REPOS_DIR = os.path.expanduser(args.repos_dir)  # Expand ~ to home directory
    
    print(f"📁 Using repository directory: {REPOS_DIR}")
    
    try:
        # Determine if CI removal should be enabled (default: True, unless --no-remove-ci is specified)
        remove_ci = not args.no_remove_ci
        updater = ForkUpdater(GITHUB_TOKEN, GITHUB_USERNAME, remove_ci=remove_ci)
        updater.update_all_forks(REPOS_DIR)
    except requests.exceptions.RequestException as e:
        print(f"❌ GitHub API error: {str(e)}")
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")

if __name__ == "__main__":
    main()
