#!/usr/bin/env python3
"""
GitHub Utilities Master Script
Centralized script for running GitHub utility tools with extensible architecture.
"""

import os
import sys
import json
import argparse
import importlib.util
from pathlib import Path
from typing import Dict, List, Optional, Any
import subprocess


class GitHubUtilityManager:
    """Master manager for GitHub utility scripts."""

    def __init__(self, config_file: Optional[str] = None):
        """Initialize the utility manager."""
        self.base_dir = Path(__file__).parent
        self.config = self._load_config(config_file)
        self.utilities = self._discover_utilities()

    def _load_config(self, config_file: Optional[str] = None) -> Dict[str, Any]:
        """Load configuration from file or use defaults."""
        default_config = {
            "github_token_env": "GITHUB_TOKEN",
            "github_username_env": "GITHUB_USERNAME",
            "default_output_dir": "./output",
            "default_repos_dir": "./repos",
            "utilities": {
                "analyzer": {
                    "name": "Repository Analyzer",
                    "description": "Analyze all GitHub repositories for a user",
                    "script_path": "repo_analyzer/github_repository_analyzer.py",
                    "function": "analyze_repositories"
                },
                "fork_updater": {
                    "name": "Fork Updater",
                    "description": "Update all forked repositories with upstream changes",
                    "script_path": "fork_updater/github_forks_updater.py",
                    "class": "ForkUpdater",
                    "method": "update_all_forks"
                },
                "fork_updater_multithread": {
                    "name": "Multi-Threaded Fork Updater",
                    "description": "Update all forked repositories with upstream changes using concurrent processing",
                    "script_path": "fork_updater_multithread/github_forks_updater_mt.py",
                    "class": "MultiThreadedForkUpdater",
                    "method": "update_all_forks"
                },
                "html_reporter": {
                    "name": "HTML Repository Reporter",
                    "description": "Generate comprehensive HTML report of all repositories",
                    "script_path": "html_reporter/github_html_reporter.py",
                    "function": "generate_html_report"
                },
                "topic_searcher": {
                    "name": "Topic Repository Searcher",
                    "description": "Search for popular repositories by topic and generate HTML report",
                    "script_path": "topic_searcher/github_topic_searcher.py",
                    "function": "search_repositories_by_topic"
                },
                "contributor_searcher": {
                    "name": "Topic Contributor Searcher",
                    "description": "Search for top contributors by topic and generate HTML report",
                    "script_path": "contributor_searcher/github_contributor_searcher.py",
                    "function": "search_contributors_by_topic"
                },
                "visibility_updater": {
                    "name": "Repository Visibility Updater",
                    "description": "Update repository visibility (private/public) for owned or forked repositories",
                    "script_path": "visibility_updater/github_visibility_updater.py",
                    "function": "update_repository_visibility"
                },
                "org_analyzer": {
                    "name": "Organization/User Repository Analyzer",
                    "description": "Analyze all repositories for any GitHub organization or user, highlighting most starred and forked",
                    "script_path": "org_analyzer/github_org_analyzer.py",
                    "function": "analyze_organization"
                },
                "fork_downloader": {
                    "name": "GitHub Fork Downloader",
                    "description": "Download all forked repositories that are missing locally to a specified directory",
                    "script_path": "fork_downloader/github_fork_downloader.py",
                    "function": "download_missing_forks"
                },
                "repo_cloner": {
                    "name": "GitHub Repository Cloner",
                    "description": "List all your repositories, check which exist locally, and clone missing ones",
                    "script_path": "repo_cloner/github_repo_cloner.py",
                    "function": "clone_missing_repositories"
                },
                "online_fork_sync": {
                    "name": "Online Fork Sync",
                    "description": "Sync all forked repositories with upstream using GitHub API (no cloning)",
                    "script_path": "online_fork_sync/github_online_fork_sync.py",
                    "class": "OnlineForkSync",
                    "method": "sync_all_forks"
                },
                "delete_forks": {
                    "name": "Delete Forked Repositories",
                    "description": "⚠️ CAUTION: Permanently delete forked repositories (ONLY forks, never owned repos)",
                    "script_path": "delete_forks/github_delete_forks.py",
                    "function": "delete_forks"
                }
            }
        }

        # Try to load from provided config file or default config.json
        config_to_load = config_file or (self.base_dir / 'config.json')

        if os.path.exists(config_to_load):
            try:
                with open(config_to_load, 'r') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
                print(f"📋 Loaded configuration from {config_to_load}")
            except Exception as e:
                print(f"Warning: Could not load config file {config_to_load}: {e}")
                print("Using default configuration.")

        return default_config

    def _discover_utilities(self) -> Dict[str, Dict[str, Any]]:
        """Discover available utility scripts."""
        utilities = {}

        for util_key, util_config in self.config.get("utilities", {}).items():
            script_path = self.base_dir / util_config["script_path"]

            if script_path.exists():
                utilities[util_key] = {
                    **util_config,
                    "full_path": script_path,
                    "available": True
                }
            else:
                print(f"Warning: Utility script not found: {script_path}")
                utilities[util_key] = {
                    **util_config,
                    "full_path": script_path,
                    "available": False
                }

        return utilities

    def list_utilities(self) -> None:
        """List all available utilities."""
        print("Available GitHub Utilities:")
        print("=" * 50)

        for key, utility in self.utilities.items():
            status = "✅ Available" if utility["available"] else "❌ Not Found"
            print(f"{key}: {utility['name']}")
            print(f"  Description: {utility['description']}")
            print(f"  Status: {status}")
            print(f"  Path: {utility['script_path']}")
            print()

    def _validate_environment(self) -> bool:
        """Validate that required environment variables are set."""
        required_vars = [
            self.config["github_token_env"],
            self.config["github_username_env"]
        ]

        missing_vars = []
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)

        if missing_vars:
            print("❌ Missing required environment variables:")
            for var in missing_vars:
                print(f"  - {var}")
            print("\nPlease set these environment variables before running utilities.")
            return False

        return True

    def _load_module_from_path(self, script_path: Path, module_name: str):
        """Dynamically load a Python module from file path."""
        spec = importlib.util.spec_from_file_location(module_name, script_path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Could not load module from {script_path}")

        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        return module

    def run_analyzer(self, output_dir: Optional[str] = None, **kwargs) -> bool:
        """Run the repository analyzer utility."""
        utility = self.utilities.get("analyzer")
        if not utility or not utility["available"]:
            print("❌ Repository analyzer utility not available.")
            return False

        try:
            # Load the analyzer module
            module = self._load_module_from_path(
                utility["full_path"],
                "github_repository_analyzer"
            )

            if not output_dir:
                output_dir = self.config["default_output_dir"]

            # Call the analyze function
            print("🔍 Running repository analyzer...")
            getattr(module, utility["function"])(output_dir)
            print("✅ Repository analysis completed.")
            return True

        except Exception as e:
            print(f"❌ Error running repository analyzer: {e}")
            return False

    def run_fork_updater(self, repos_dir: Optional[str] = None, use_ssh: bool = False, **kwargs) -> bool:
        """Run the fork updater utility."""
        utility = self.utilities.get("fork_updater")
        if not utility or not utility["available"]:
            print("❌ Fork updater utility not available.")
            return False

        try:
            # Load the fork updater module
            module = self._load_module_from_path(
                utility["full_path"],
                "github_forks_updater"
            )

            # Get required configuration
            github_token = os.getenv(self.config["github_token_env"])
            github_username = os.getenv(self.config["github_username_env"])

            if not repos_dir:
                repos_dir = self.config["default_repos_dir"]

            # Create and run the fork updater
            print("🔄 Running fork updater...")
            updater_class = getattr(module, utility["class"])
            updater = updater_class(github_token, github_username)
            # Pass transport preference to the updater method (defaults remain backwards compatible)
            getattr(updater, utility["method"])(repos_dir, use_ssh=use_ssh)
            print("✅ Fork update completed.")
            return True

        except Exception as e:
            print(f"❌ Error running fork updater: {e}")
            return False

    def run_fork_updater_multithread(self, repos_dir: Optional[str] = None, workers: int = 5, verbose: bool = False, no_color: bool = False, use_ssh: bool = False, **kwargs) -> bool:
        """Run the multi-threaded fork updater utility."""
        utility = self.utilities.get("fork_updater_multithread")
        if not utility or not utility["available"]:
            print("❌ Multi-threaded fork updater utility not available.")
            return False

        try:
            # Load the multi-threaded fork updater module
            module = self._load_module_from_path(
                utility["full_path"],
                "github_forks_updater_mt"
            )

            # Get required configuration
            github_token = os.getenv(self.config["github_token_env"])
            github_username = os.getenv(self.config["github_username_env"])

            if not repos_dir:
                repos_dir = self.config["default_repos_dir"]

            # Create and run the multi-threaded fork updater
            print("🚀 Running multi-threaded fork updater...")
            updater_class = getattr(module, utility["class"])
            updater = updater_class(
                github_token,
                github_username,
                max_workers=workers,
                verbose=verbose,
                colored=not no_color
            )
            # Pass transport preference to the updater method (defaults remain backwards compatible)
            getattr(updater, utility["method"])(repos_dir, use_ssh=use_ssh)
            print("✅ Multi-threaded fork update completed.")
            return True

        except Exception as e:
            print(f"❌ Error running multi-threaded fork updater: {e}")
            return False

    def run_html_reporter(self, output_dir: Optional[str] = None, **kwargs) -> bool:
        """Run the HTML repository reporter utility."""
        utility = self.utilities.get("html_reporter")
        if not utility or not utility["available"]:
            print("❌ HTML reporter utility not available.")
            return False

        try:
            # Load the HTML reporter module
            module = self._load_module_from_path(
                utility["full_path"],
                "github_html_reporter"
            )

            if not output_dir:
                output_dir = self.config["default_output_dir"]

            # Call the HTML reporter function
            print("📄 Running HTML repository reporter...")
            getattr(module, utility["function"])(output_dir)
            print("✅ HTML report generation completed.")
            return True

        except Exception as e:
            print(f"❌ Error running HTML reporter: {e}")
            return False

    def run_topic_searcher(self, topic: Optional[str] = None, output_dir: Optional[str] = None,
                          limit: int = 10, sort_by: str = "stars", **kwargs) -> bool:
        """Run the topic repository searcher utility."""
        utility = self.utilities.get("topic_searcher")
        if not utility or not utility["available"]:
            print("❌ Topic searcher utility not available.")
            return False

        if not topic:
            print("❌ Topic is required for topic searcher.")
            return False

        try:
            # Load the topic searcher module
            module = self._load_module_from_path(
                utility["full_path"],
                "github_topic_searcher"
            )

            if not output_dir:
                output_dir = self.config["default_output_dir"]

            # Call the topic searcher function
            print(f"🔍 Running topic repository searcher for '{topic}'...")
            getattr(module, utility["function"])(topic, output_dir, limit, sort_by)
            print("✅ Topic search completed.")
            return True

        except Exception as e:
            print(f"❌ Error running topic searcher: {e}")
            return False

    def run_contributor_searcher(self, topic: Optional[str] = None, output_dir: Optional[str] = None,
                                limit: int = 10, min_repositories: int = 3, **kwargs) -> bool:
        """Run the contributor searcher utility."""
        utility = self.utilities.get("contributor_searcher")
        if not utility or not utility["available"]:
            print("❌ Contributor searcher utility not available.")
            return False

        if not topic:
            print("❌ Topic is required for contributor searcher.")
            return False

        try:
            # Load the contributor searcher module
            module = self._load_module_from_path(
                utility["full_path"],
                "github_contributor_searcher"
            )

            if not output_dir:
                output_dir = self.config["default_output_dir"]

            # Call the contributor searcher function
            print(f"👥 Running contributor searcher for '{topic}'...")
            getattr(module, utility["function"])(topic, output_dir, limit, min_repositories)
            print("✅ Contributor search completed.")
            return True

        except Exception as e:
            print(f"❌ Error running contributor searcher: {e}")
            return False

    def run_org_analyzer(self, owner: Optional[str] = None, output_dir: Optional[str] = None, **kwargs) -> bool:
        """Run the organization/user repository analyzer utility."""
        utility = self.utilities.get("org_analyzer")
        if not utility or not utility["available"]:
            print("❌ Organization analyzer utility not available.")
            return False

        if not owner:
            print("❌ Owner (organization or username) is required for organization analyzer.")
            return False

        try:
            # Load the organization analyzer module
            module = self._load_module_from_path(
                utility["full_path"],
                "github_org_analyzer"
            )

            if not output_dir:
                output_dir = self.config["default_output_dir"]

            # Call the organization analyzer function
            print(f"🔍 Running organization analyzer for '{owner}'...")
            getattr(module, utility["function"])(owner, output_dir)
            print("✅ Organization analysis completed.")
            return True

        except Exception as e:
            print(f"❌ Error running organization analyzer: {e}")
            return False

    def run_fork_downloader(self, repos_dir: Optional[str] = None, use_ssh: bool = False,
                           output_dir: Optional[str] = None, dry_run: bool = False, **kwargs) -> bool:
        """Run the fork downloader utility."""
        utility = self.utilities.get("fork_downloader")
        if not utility or not utility["available"]:
            print("❌ Fork downloader utility not available.")
            return False

        try:
            # Load the fork downloader module
            module = self._load_module_from_path(
                utility["full_path"],
                "github_fork_downloader"
            )

            if not repos_dir:
                repos_dir = self.config["default_repos_dir"]
            if not output_dir:
                output_dir = self.config["default_output_dir"]

            # Call the fork downloader function
            action = "dry run" if dry_run else "download"
            clone_method = "SSH" if use_ssh else "HTTPS"
            print(f"📥 Running fork downloader ({action}, {clone_method})...")
            getattr(module, utility["function"])(repos_dir, use_ssh, output_dir, dry_run)
            print("✅ Fork download completed.")
            return True

        except Exception as e:
            print(f"❌ Error running fork downloader: {e}")
            return False

    def run_repo_cloner(self, repos_dir: Optional[str] = None, repo_type: str = "all",
                       use_ssh: bool = False, output_dir: Optional[str] = None,
                       dry_run: bool = False, **kwargs) -> bool:
        """Run the repository cloner utility."""
        utility = self.utilities.get("repo_cloner")
        if not utility or not utility["available"]:
            print("❌ Repository cloner utility not available.")
            return False

        try:
            # Load the repository cloner module
            module = self._load_module_from_path(
                utility["full_path"],
                "github_repo_cloner"
            )

            if not repos_dir:
                repos_dir = self.config["default_repos_dir"]
            if not output_dir:
                output_dir = self.config["default_output_dir"]

            # Call the repository cloner function
            action = "dry run" if dry_run else "clone"
            clone_method = "SSH" if use_ssh else "HTTPS"
            print(f"📥 Running repository cloner ({action}, {clone_method}, {repo_type})...")
            getattr(module, utility["function"])(repos_dir, repo_type, use_ssh, output_dir, dry_run)
            print("✅ Repository cloning completed.")
            return True

        except Exception as e:
            print(f"❌ Error running repository cloner: {e}")
            return False

    def run_visibility_updater(self, repo_names: Optional[list] = None, repo_type: str = "all",
                              private: bool = True, dry_run: bool = False, **kwargs) -> bool:
        """Run the repository visibility updater utility."""
        utility = self.utilities.get("visibility_updater")
        if not utility or not utility["available"]:
            print("❌ Repository visibility updater utility not available.")
            return False

        try:
            # Load the visibility updater module
            module = self._load_module_from_path(
                utility["full_path"],
                "github_visibility_updater"
            )

            # Call the visibility updater function
            visibility = "private" if private else "public"
            print(f"🔒 Running repository visibility updater to make repositories {visibility}...")
            getattr(module, utility["function"])(repo_names, repo_type, private, dry_run)
            print("✅ Visibility update completed.")
            return True

        except Exception as e:
            print(f"❌ Error running visibility updater: {e}")
            return False

    def run_stars_followers(self, output_dir: Optional[str] = None, **kwargs) -> bool:
        """Run the stars and followers analyzer utility."""
        utility = self.utilities.get("stars_followers")
        if not utility or not utility["available"]:
            print("❌ Stars & followers analyzer utility not available.")
            return False

        try:
            # Load the stars & followers analyzer module
            module = self._load_module_from_path(
                utility["full_path"],
                "github_stars_followers"
            )

            if not output_dir:
                output_dir = self.config["default_output_dir"]

            # Call the analyzer function
            print("🌟 Running stars & followers analyzer...")
            getattr(module, utility["function"])(output_dir)
            print("✅ Stars & followers analysis completed.")
            return True

        except Exception as e:
            print(f"❌ Error running stars & followers analyzer: {e}")
            return False

    def run_following_repos(self, output_dir: Optional[str] = None, repo_type: str = "all",
                           include_forks: bool = True, min_stars: int = 0,
                           language_filter: Optional[str] = None,
                           days_since_update: Optional[int] = None, **kwargs) -> bool:
        """Run the following repositories analyzer utility."""
        utility = self.utilities.get("following_repos")
        if not utility or not utility["available"]:
            print("❌ Following repositories analyzer utility not available.")
            return False

        try:
            # Load the following repositories analyzer module
            module = self._load_module_from_path(
                utility["full_path"],
                "github_following_repos"
            )

            if not output_dir:
                output_dir = self.config["default_output_dir"]

            # Call the analyzer function
            print("📚 Running following repositories analyzer...")
            getattr(module, utility["function"])(
                output_dir, repo_type, include_forks, min_stars,
                language_filter, days_since_update
            )
            print("✅ Following repositories analysis completed.")
            return True

        except Exception as e:
            print(f"❌ Error running following repositories analyzer: {e}")
            return False

    def run_list_forks(self, output_dir: Optional[str] = None,
                       generate_html: bool = False, **kwargs) -> bool:
        """Run the forked repositories lister utility."""
        utility = self.utilities.get("list_forks")
        if not utility or not utility["available"]:
            print("❌ Forked repositories lister utility not available.")
            return False

        try:
            # Load the forks lister module
            module = self._load_module_from_path(
                utility["full_path"],
                "github_list_forks"
            )

            if not output_dir:
                output_dir = self.config["default_output_dir"]

            # Call the lister function
            print("🍴 Running forked repositories lister...")
            getattr(module, utility["function"])(output_dir, generate_html)
            print("✅ Forked repositories listing completed.")
            return True

        except Exception as e:
            print(f"❌ Error running forked repositories lister: {e}")
            return False

    def run_fork_repositories(self, input_value: str, output_dir: Optional[str] = None,
                             dry_run: bool = False, **kwargs) -> bool:
        """Run the repository forker utility."""
        utility = self.utilities.get("fork_repositories")
        if not utility or not utility["available"]:
            print("❌ Repository forker utility not available.")
            return False

        try:
            # Load the repository forker module
            module = self._load_module_from_path(
                utility["full_path"],
                "github_fork_repositories"
            )

            if not output_dir:
                output_dir = self.config["default_output_dir"]

            # Call the forker function
            print("🍴 Running repository forker...")
            getattr(module, utility["function"])(input_value, output_dir, dry_run)
            print("✅ Repository forking completed.")
            return True

        except Exception as e:
            print(f"❌ Error running repository forker: {e}")
            return False

    def run_delete_forks(self, repos_input: str, output_dir: Optional[str] = None,
                        dry_run: bool = False, skip_confirmation: bool = False, **kwargs) -> bool:
        """Run the forked repositories deleter utility."""
        utility = self.utilities.get("delete_forks")
        if not utility or not utility["available"]:
            print("❌ Forked repositories deleter utility not available.")
            return False

        try:
            # Load the delete forks module
            module = self._load_module_from_path(
                utility["full_path"],
                "github_delete_forks"
            )

            if not output_dir:
                output_dir = self.config["default_output_dir"]

            # Call the deleter function
            if not dry_run:
                print("\n" + "=" * 70)
                print("⚠️  WARNING: This will PERMANENTLY DELETE forked repositories!")
                print("⚠️  Deleted repositories CANNOT be recovered!")
                print("=" * 70 + "\n")

            print("🗑️  Running forked repositories deleter...")
            getattr(module, utility["function"])(repos_input, output_dir, dry_run, skip_confirmation)
            print("✅ Forked repositories deletion completed.")
            return True

        except Exception as e:
            print(f"❌ Error running forked repositories deleter: {e}")
            return False

    def run_online_fork_sync(self, output_dir: Optional[str] = None, branch: Optional[str] = None,
                             workers: int = 5, dry_run: bool = False, no_confirm: bool = False, **kwargs) -> bool:
        """Run the online fork sync utility (no cloning)."""
        utility = self.utilities.get("online_fork_sync")
        if not utility or not utility["available"]:
            print("❌ Online fork sync utility not available.")
            return False

        try:
            module = self._load_module_from_path(
                utility["full_path"],
                "github_online_fork_sync"
            )

            if not output_dir:
                output_dir = self.config["default_output_dir"]

            print("🌐 Running online fork sync…")
            clazz = getattr(module, utility["class"])

            github_token = os.getenv(self.config["github_token_env"])
            github_username = os.getenv(self.config["github_username_env"])

            syncer = clazz(github_token, github_username, max_workers=workers)
            syncer.sync_all_forks(output_dir=output_dir, branch=branch, workers=workers, dry_run=dry_run, no_confirm=no_confirm)
            print("✅ Online fork sync completed.")
            return True
        except Exception as e:
            print(f"❌ Error running online fork sync: {e}")
            return False

    def run_utility(self, utility_name: str, **kwargs) -> bool:
        """Run a specific utility by name."""
        if not self._validate_environment():
            return False

        if utility_name == "analyzer":
            return self.run_analyzer(**kwargs)
        elif utility_name == "fork_updater":
            return self.run_fork_updater(**kwargs)
        elif utility_name == "fork_updater_multithread":
            return self.run_fork_updater_multithread(**kwargs)
        elif utility_name == "html_reporter":
            return self.run_html_reporter(**kwargs)
        elif utility_name == "topic_searcher":
            return self.run_topic_searcher(**kwargs)
        elif utility_name == "contributor_searcher":
            return self.run_contributor_searcher(**kwargs)
        elif utility_name == "visibility_updater":
            return self.run_visibility_updater(**kwargs)
        elif utility_name == "org_analyzer":
            return self.run_org_analyzer(**kwargs)
        elif utility_name == "fork_downloader":
            return self.run_fork_downloader(**kwargs)
        elif utility_name == "repo_cloner":
            return self.run_repo_cloner(**kwargs)
        elif utility_name == "stars_followers":
            return self.run_stars_followers(**kwargs)
        elif utility_name == "following_repos":
            return self.run_following_repos(**kwargs)
        elif utility_name == "list_forks":
            return self.run_list_forks(**kwargs)
        elif utility_name == "online_fork_sync":
            return self.run_online_fork_sync(**kwargs)
        elif utility_name == "fork_repositories":
            return self.run_fork_repositories(**kwargs)
        elif utility_name == "delete_forks":
            return self.run_delete_forks(**kwargs)
        else:
            print(f"❌ Unknown utility: {utility_name}")
            print("Available utilities:", ", ".join(self.utilities.keys()))
            return False


def main():
    """Main entry point for the GitHub utilities master script."""
    parser = argparse.ArgumentParser(
        description="GitHub Utilities Master Script",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python github_master.py list                           # List available utilities
  python github_master.py analyzer                       # Run repository analyzer
  python github_master.py fork_updater                   # Run fork updater
  python github_master.py fork_updater --repos-dir ~/forks  # Custom directory
  python github_master.py html_reporter                  # Generate HTML report
  python github_master.py html_reporter --output-dir ~/reports  # Custom output directory
  python github_master.py topic_searcher --topic python    # Search for Python repositories
  python github_master.py topic_searcher --topic machine-learning --limit 20  # Top 20 ML repos
  python github_master.py contributor_searcher --topic python  # Search for Python contributors
  python github_master.py contributor_searcher --topic react --limit 15 --min-repos 5  # Top React contributors
  python github_master.py org_analyzer --owner microsoft     # Analyze Microsoft's repositories
  python github_master.py fork_downloader --repos-dir ~/forks  # Download missing forks
  python github_master.py repo_cloner --repo-type owned      # Clone all owned repositories
  python github_master.py visibility_updater --repo-type owned --private --dry-run  # Make owned repos private (dry run)
  python github_master.py stars_followers               # Analyze starred repos and followed users
  python github_master.py stars_followers --output-dir ~/reports  # Custom output directory
  python github_master.py following_repos               # List all repos from followed users
  python github_master.py following_repos --repo-type owned --min-stars 10  # Filter repositories
  python github_master.py following_repos --language Python --days-since-update 30  # Recent Python repos
  python github_master.py --config custom_config.json   # Use custom config

Environment Variables:
  GITHUB_TOKEN    - Your GitHub personal access token (required)
  GITHUB_USERNAME - Your GitHub username (required)
        """
    )

    parser.add_argument(
        "--config",
        type=str,
        help="Path to custom configuration file (JSON format)"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # List command
    list_parser = subparsers.add_parser("list", help="List available utilities")

    # Analyzer command
    analyzer_parser = subparsers.add_parser("analyzer", help="Analyze all GitHub repositories for a user")
    analyzer_parser.add_argument("--output-dir", help="Output directory for analysis results")

    # Fork updater command
    fork_updater_parser = subparsers.add_parser("fork_updater", help="Update all forked repositories with upstream changes")
    fork_updater_parser.add_argument("--repos-dir", help="Directory for repositories")
    fork_updater_parser.add_argument("--use-ssh", action='store_true', help="Use SSH for git remotes instead of HTTPS")

    # Multi-threaded fork updater command
    fork_updater_mt_parser = subparsers.add_parser("fork_updater_multithread", help="Update all forked repositories with upstream changes using concurrent processing")
    fork_updater_mt_parser.add_argument("--repos-dir", help="Directory for repositories")
    fork_updater_mt_parser.add_argument("--workers", type=int, default=5, help="Number of worker threads")
    fork_updater_mt_parser.add_argument("--verbose", action='store_true', help="Enable verbose logging")
    fork_updater_mt_parser.add_argument("--no-color", action='store_true', help="Disable colored output")
    fork_updater_mt_parser.add_argument("--use-ssh", action='store_true', help="Use SSH for git remotes instead of HTTPS")

    # HTML reporter command
    html_reporter_parser = subparsers.add_parser("html_reporter", help="Generate comprehensive HTML report of all repositories")
    html_reporter_parser.add_argument("--output-dir", help="Output directory for reports")

    # Topic searcher command
    topic_searcher_parser = subparsers.add_parser("topic_searcher", help="Search for popular repositories by topic and generate HTML report")
    topic_searcher_parser.add_argument("--topic", required=True, help="Topic to search for")
    topic_searcher_parser.add_argument("--output-dir", help="Output directory for reports")
    topic_searcher_parser.add_argument("--limit", type=int, default=10, help="Number of results to find")
    topic_searcher_parser.add_argument("--sort-by", choices=['stars', 'forks', 'updated'], default='stars',
                                      help="Sort criteria for topic search")

    # Contributor searcher command
    contributor_searcher_parser = subparsers.add_parser("contributor_searcher", help="Search for top contributors by topic and generate HTML report")
    contributor_searcher_parser.add_argument("--topic", required=True, help="Topic to search for")
    contributor_searcher_parser.add_argument("--output-dir", help="Output directory for reports")
    contributor_searcher_parser.add_argument("--limit", type=int, default=10, help="Number of results to find")
    contributor_searcher_parser.add_argument("--min-repos", type=int, default=3, help="Minimum repositories per contributor")

    # Organization analyzer command
    org_analyzer_parser = subparsers.add_parser("org_analyzer", help="Analyze all repositories for any GitHub organization or user")
    org_analyzer_parser.add_argument("--owner", required=True, help="GitHub organization or username to analyze")
    org_analyzer_parser.add_argument("--output-dir", help="Output directory for reports")

    # Fork downloader command
    fork_downloader_parser = subparsers.add_parser("fork_downloader", help="Download all forked repositories that are missing locally")
    fork_downloader_parser.add_argument("--repos-dir", help="Directory for repositories")
    fork_downloader_parser.add_argument("--output-dir", help="Output directory for reports")
    fork_downloader_parser.add_argument("--use-ssh", action='store_true', help="Use SSH for cloning instead of HTTPS")
    fork_downloader_parser.add_argument("--dry-run", action='store_true', help="Show what would be downloaded without actually downloading")

    # Repository cloner command
    repo_cloner_parser = subparsers.add_parser("repo_cloner", help="List all your repositories, check which exist locally, and clone missing ones")
    repo_cloner_parser.add_argument("--repos-dir", help="Directory for repositories")
    repo_cloner_parser.add_argument("--output-dir", help="Output directory for reports")
    repo_cloner_parser.add_argument("--repo-type", choices=['owned', 'forked', 'all'], default='all',
                                   help="Type of repositories to process")
    repo_cloner_parser.add_argument("--use-ssh", action='store_true', help="Use SSH for cloning instead of HTTPS")
    repo_cloner_parser.add_argument("--dry-run", action='store_true', help="Show what would be cloned without actually cloning")

    # Visibility updater command
    visibility_updater_parser = subparsers.add_parser("visibility_updater", help="Update repository visibility (private/public)")
    visibility_updater_parser.add_argument("--repo-names", nargs='+', help="Specific repository names to update")
    visibility_updater_parser.add_argument("--repo-type", choices=['owned', 'forked', 'all'], default='all',
                                          help="Type of repositories to update")
    visibility_group = visibility_updater_parser.add_mutually_exclusive_group()
    visibility_group.add_argument("--private", action='store_true', help="Make repositories private")
    visibility_group.add_argument("--public", action='store_true', help="Make repositories public")
    visibility_updater_parser.add_argument("--dry-run", action='store_true', help="Show what would be updated without making changes")

    # Stars & followers analyzer command
    stars_followers_parser = subparsers.add_parser("stars_followers", help="Analyze starred repositories and followed contributors")
    stars_followers_parser.add_argument("--output-dir", help="Output directory for reports")

    # Following repositories analyzer command
    following_repos_parser = subparsers.add_parser("following_repos", help="List all repositories from users and organizations you follow")
    following_repos_parser.add_argument("--output-dir", help="Output directory for reports")
    following_repos_parser.add_argument("--repo-type", choices=['owned', 'forked', 'all'], default='all',
                                       help="Type of repositories to include")
    following_repos_parser.add_argument("--include-forks", action='store_true', default=True,
                                       help="Include forked repositories (default: True)")
    following_repos_parser.add_argument("--exclude-forks", action='store_true',
                                       help="Exclude forked repositories")
    following_repos_parser.add_argument("--min-stars", type=int, default=0,
                                       help="Minimum number of stars")
    following_repos_parser.add_argument("--language", help="Filter by programming language")
    following_repos_parser.add_argument("--days-since-update", type=int,
                                       help="Only include repositories updated within X days")

    # List forks command
    list_forks_parser = subparsers.add_parser("list_forks", help="List all forked repositories with parent information")
    list_forks_parser.add_argument("--output-dir", help="Output directory for reports")
    list_forks_parser.add_argument("--html", action='store_true',
                                   help="Generate HTML report instead of Markdown (default: Markdown)")

    # Online fork sync command (no cloning)
    ofs_parser = subparsers.add_parser("online_fork_sync", help="Sync all forked repositories with upstream using GitHub API (no cloning)")
    ofs_parser.add_argument("--output-dir", help="Output directory for reports")
    ofs_parser.add_argument("--branch", help="Branch in your fork to update (default: repo default branch)")
    ofs_parser.add_argument("--workers", type=int, default=5, help="Number of concurrent workers (1-10)")
    ofs_parser.add_argument("--dry-run", action='store_true', help="Preview only, do not make changes")
    ofs_parser.add_argument("--no-confirm", action='store_true', help="Skip confirmation prompt")

    # Fork repositories command
    fork_repositories_parser = subparsers.add_parser("fork_repositories", help="Fork repositories using GitHub API from single repo, URL, or file list")
    fork_repositories_parser.add_argument("input", help="Repository (owner/repo, URL) or file path (JSON/text) containing repositories")
    fork_repositories_parser.add_argument("--output-dir", help="Output directory for reports")
    fork_repositories_parser.add_argument("--dry-run", action='store_true',
                                         help="Preview what would be forked without actually forking")

    # Delete forks command
    delete_forks_parser = subparsers.add_parser("delete_forks", help="⚠️ CAUTION: Permanently delete forked repositories (ONLY forks)")
    delete_forks_parser.add_argument("repos", help="Repository name or file path (JSON/text) containing list of forked repos to delete")
    delete_forks_parser.add_argument("--output-dir", help="Output directory for reports")
    delete_forks_parser.add_argument("--dry-run", action='store_true',
                                    help="Preview what would be deleted without actually deleting (RECOMMENDED)")
    delete_forks_parser.add_argument("--yes", action='store_true',
                                    help="Skip confirmation prompts (DANGEROUS - use with extreme caution)")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Initialize the utility manager
    try:
        manager = GitHubUtilityManager(args.config)
    except Exception as e:
        print(f"❌ Failed to initialize utility manager: {e}")
        return

    # Execute the requested command
    try:
        if args.command == "list":
            manager.list_utilities()

        elif args.command in manager.utilities:
            # Direct utility commands
            kwargs = {}

            # Common arguments
            if hasattr(args, 'repos_dir') and args.repos_dir:
                kwargs['repos_dir'] = args.repos_dir
            if hasattr(args, 'output_dir') and args.output_dir:
                kwargs['output_dir'] = args.output_dir
            if hasattr(args, 'dry_run') and args.dry_run:
                kwargs['dry_run'] = args.dry_run
            if hasattr(args, 'use_ssh') and args.use_ssh:
                kwargs['use_ssh'] = args.use_ssh

            # Topic searcher/contributor searcher arguments
            if hasattr(args, 'topic') and args.topic:
                kwargs['topic'] = args.topic
            if hasattr(args, 'limit') and args.limit:
                kwargs['limit'] = args.limit
            if hasattr(args, 'sort_by') and args.sort_by:
                kwargs['sort_by'] = args.sort_by
            if hasattr(args, 'min_repos') and args.min_repos:
                kwargs['min_repositories'] = args.min_repos

            # Organization analyzer arguments
            if hasattr(args, 'owner') and args.owner:
                kwargs['owner'] = args.owner

            # Repository cloner/visibility updater arguments
            if hasattr(args, 'repo_type') and args.repo_type:
                kwargs['repo_type'] = args.repo_type

            # Visibility updater arguments
            if hasattr(args, 'repo_names') and args.repo_names:
                kwargs['repo_names'] = args.repo_names
            if hasattr(args, 'private') and args.private:
                kwargs['private'] = True
            elif hasattr(args, 'public') and args.public:
                kwargs['private'] = False

            # Fork updater multithread arguments
            if hasattr(args, 'workers') and args.workers:
                kwargs['workers'] = args.workers
            if hasattr(args, 'verbose') and args.verbose:
                kwargs['verbose'] = args.verbose
            if hasattr(args, 'no_color') and args.no_color:
                kwargs['no_color'] = args.no_color
            if hasattr(args, 'branch') and args.branch:
                kwargs['branch'] = args.branch
            if hasattr(args, 'no_confirm') and args.no_confirm:
                kwargs['no_confirm'] = args.no_confirm

            # Following repositories arguments
            if hasattr(args, 'include_forks') and hasattr(args, 'exclude_forks'):
                kwargs['include_forks'] = args.include_forks and not args.exclude_forks
            if hasattr(args, 'min_stars') and args.min_stars:
                kwargs['min_stars'] = args.min_stars
            if hasattr(args, 'language') and args.language:
                kwargs['language_filter'] = args.language
            if hasattr(args, 'days_since_update') and args.days_since_update:
                kwargs['days_since_update'] = args.days_since_update

            # List forks arguments
            if hasattr(args, 'html') and args.html:
                kwargs['generate_html'] = args.html

            # Fork repositories arguments
            if hasattr(args, 'input') and args.input:
                kwargs['input_value'] = args.input

            # Delete forks arguments
            if hasattr(args, 'repos') and args.repos:
                kwargs['repos_input'] = args.repos
            if hasattr(args, 'yes') and args.yes:
                kwargs['skip_confirmation'] = args.yes

            success = manager.run_utility(args.command, **kwargs)
            sys.exit(0 if success else 1)

        else:
            print(f"❌ Unknown command: {args.command}")
            parser.print_help()
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n❌ Operation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
