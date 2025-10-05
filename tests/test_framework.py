#!/usr/bin/env python3
"""
Standardized test framework for GitHub utilities
Defines common test patterns and utility-specific configurations.
"""

import os
import sys
from typing import Dict, List, Optional

# Utility-specific test configurations
UTILITY_CONFIGS = {
    "repo_analyzer": {
        "script_path": "repo_analyzer/github_repository_analyzer.py",
        "required_functions": ["get_github_token", "analyze_repositories", "main"],
        "required_classes": ["GitHubRepositoryAnalyzer"],
        "required_imports": ["from github import Github", "import os", "import argparse"],
        "has_main": True,
        "has_argparse": True,
        "main_function": "analyze_repositories",
        "description": "Repository Analyzer"
    },
    "online_fork_sync": {
        "script_path": "online_fork_sync/github_online_fork_sync.py",
        "required_functions": ["online_fork_sync", "main"],
        "required_classes": ["OnlineForkSync"],
        "required_imports": ["import requests", "import argparse"],
        "has_main": True,
        "has_argparse": True,
        "main_function": None,
        "description": "Online Fork Sync"
    },
    "fork_updater": {
        "script_path": "fork_updater/github_forks_updater.py",
        "required_functions": ["main"],
        "required_classes": ["ForkUpdater"],
        "required_imports": ["import requests", "import subprocess", "import os"],
        "has_main": True,
        "has_argparse": True,
        "main_function": None,  # Uses class-based approach
        "description": "Fork Updater"
    },
    "fork_updater_multithread": {
        "script_path": "fork_updater_multithread/github_forks_updater_mt.py",
        "required_functions": ["main"],
        "required_classes": ["MultiThreadedForkUpdater"],
        "required_imports": ["import subprocess", "import os", "from concurrent.futures import ThreadPoolExecutor"],
        "has_main": True,
        "has_argparse": True,
        "main_function": None,  # Uses class-based approach
        "description": "Multi-Threaded Fork Updater"
    },
    "html_reporter": {
        "script_path": "html_reporter/github_html_reporter.py",
        "required_functions": ["get_github_token", "generate_html_report"],
        "required_classes": ["GitHubHTMLReporter"],
        "required_imports": ["from github import Github", "import os", "from datetime import datetime"],
        "has_main": False,
        "has_argparse": True,
        "main_function": "generate_html_report",
        "description": "HTML Repository Reporter"
    },
    "topic_searcher": {
        "script_path": "topic_searcher/github_topic_searcher.py",
        "required_functions": ["get_github_token", "search_repositories_by_topic"],
        "required_classes": ["GitHubTopicSearcher"],
        "required_imports": ["from github import Github", "import os", "import argparse"],
        "has_main": False,
        "has_argparse": True,
        "main_function": "search_repositories_by_topic",
        "description": "Topic Repository Searcher"
    },
    "contributor_searcher": {
        "script_path": "contributor_searcher/github_contributor_searcher.py",
        "required_functions": ["get_github_token", "search_contributors_by_topic"],
        "required_classes": ["GitHubContributorSearcher"],
        "required_imports": ["from github import Github", "import os", "import argparse"],
        "has_main": False,
        "has_argparse": True,
        "main_function": "search_contributors_by_topic",
        "description": "Topic Contributor Searcher"
    },
    "visibility_updater": {
        "script_path": "visibility_updater/github_visibility_updater.py",
        "required_functions": ["get_github_token", "update_repository_visibility", "main"],
        "required_classes": ["VisibilityUpdater"],
        "required_imports": ["from github import Github", "import os", "import argparse"],
        "has_main": True,
        "has_argparse": True,
        "main_function": "update_repository_visibility",
        "description": "Repository Visibility Updater"
    },
    "org_analyzer": {
        "script_path": "org_analyzer/github_org_analyzer.py",
        "required_functions": ["get_github_token", "analyze_organization", "main"],
        "required_classes": ["GitHubOrgAnalyzer"],
        "required_imports": ["from github import Github", "import os", "import argparse"],
        "has_main": True,
        "has_argparse": True,
        "main_function": "analyze_organization",
        "description": "Organization/User Repository Analyzer"
    },
    "fork_downloader": {
        "script_path": "fork_downloader/github_fork_downloader.py",
        "required_functions": ["get_github_token", "download_missing_forks", "main"],
        "required_classes": ["GitHubForkDownloader"],
        "required_imports": ["from github import Github", "import os", "import subprocess"],
        "has_main": True,
        "has_argparse": True,
        "main_function": "download_missing_forks",
        "description": "GitHub Fork Downloader"
    },
    "repo_cloner": {
        "script_path": "repo_cloner/github_repo_cloner.py",
        "required_functions": ["get_github_token", "clone_missing_repositories", "main"],
        "required_classes": ["GitHubRepoCloner"],
        "required_imports": ["from github import Github", "import os", "import subprocess"],
        "has_main": True,
        "has_argparse": True,
        "main_function": "clone_missing_repositories",
        "description": "GitHub Repository Cloner"
    }
}

def test_utility_structure(utility_name: str) -> bool:
    """Test that a utility has the expected structure."""
    if utility_name not in UTILITY_CONFIGS:
        print(f"❌ Unknown utility: {utility_name}")
        return False

    config = UTILITY_CONFIGS[utility_name]
    script_path = config["script_path"]

    # Handle relative paths when running from tests directory
    if not os.path.exists(script_path):
        script_path = os.path.join("..", script_path)

    if not os.path.exists(script_path):
        print(f"❌ Utility script not found: {config['script_path']}")
        return False

    try:
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for required functions
        missing_functions = []
        for func in config["required_functions"]:
            if f"def {func}" not in content:
                missing_functions.append(func)

        if missing_functions:
            print(f"❌ Missing functions: {missing_functions}")
            return False

        # Check for required classes
        missing_classes = []
        for cls in config["required_classes"]:
            if f"class {cls}" not in content:
                missing_classes.append(cls)

        if missing_classes:
            print(f"❌ Missing classes: {missing_classes}")
            return False

        print("✅ All required components found")

        # Check for proper imports
        missing_imports = []
        for imp in config["required_imports"]:
            if imp not in content:
                missing_imports.append(imp)

        if missing_imports:
            print(f"❌ Missing imports: {missing_imports}")
            return False

        print("✅ All required imports found")

        # Check for main function if expected
        if config["has_main"]:
            if 'if __name__ == "__main__":' not in content:
                print("❌ Missing main function entry point")
                return False

        # Check for argparse if expected
        if config["has_argparse"]:
            if "argparse.ArgumentParser" not in content:
                print("❌ Missing argument parser")
                return False

        print("✅ All structural requirements met")
        return True

    except Exception as e:
        print(f"❌ Error reading utility: {e}")
        return False

def test_master_integration(utility_name: str) -> bool:
    """Test that a utility is properly integrated into the master script."""
    if utility_name not in UTILITY_CONFIGS:
        print(f"❌ Unknown utility: {utility_name}")
        return False

    config = UTILITY_CONFIGS[utility_name]

    try:
        # Handle relative paths when running from tests directory
        master_path = 'github_master.py'
        if not os.path.exists(master_path):
            master_path = '../github_master.py'

        with open(master_path, 'r') as f:
            master_content = f.read()

        # Special case mapping for utilities with different names in master script
        name_mapping = {
            "repo_analyzer": "analyzer"
        }

        master_name = name_mapping.get(utility_name, utility_name)

        integration_checks = [
            f'"{master_name}"',
            f'run_{master_name}',
            config["description"],
            config["script_path"]
        ]

        missing_integration = []
        for check in integration_checks:
            if check not in master_content:
                missing_integration.append(check)

        if missing_integration:
            print(f"❌ Missing master script integration: {missing_integration}")
            return False

        print("✅ Utility properly integrated into master script")
        return True

    except Exception as e:
        print(f"❌ Error checking master integration: {e}")
        return False

def run_utility_test(utility_name: str) -> bool:
    """Run all tests for a specific utility."""
    if utility_name not in UTILITY_CONFIGS:
        print(f"❌ Unknown utility: {utility_name}")
        return False

    config = UTILITY_CONFIGS[utility_name]
    print(f"Testing {config['description']}")
    print("=" * 50)

    tests = [
        ("Utility Structure", lambda: test_utility_structure(utility_name)),
        ("Master Integration", lambda: test_master_integration(utility_name))
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"\n🔍 Running {test_name} test...")
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} test failed")

    print(f"\n{'='*50}")
    print(f"Test Results: {passed}/{total} tests passed")

    if passed == total:
        print(f"✅ All tests passed for {utility_name}!")
        return True
    else:
        print(f"❌ Some tests failed for {utility_name}.")
        return False

def get_utility_usage_info(utility_name: str) -> str:
    """Get usage information for a utility."""
    if utility_name not in UTILITY_CONFIGS:
        return "Unknown utility"

    config = UTILITY_CONFIGS[utility_name]

    usage_examples = {
        "repo_analyzer": [
            "python github_master.py analyzer",
            "python github_master.py analyzer --output-dir ~/analysis",
            "python repo_analyzer/github_repository_analyzer.py --output-dir ~/analysis"
        ],
        "fork_updater": [
            "python github_master.py fork_updater",
            "python github_master.py fork_updater --repos-dir ~/forks"
        ],
        "fork_updater_multithread": [
            "python github_master.py fork_updater_multithread",
            "python github_master.py fork_updater_multithread --workers 8 --verbose"
        ],
        "html_reporter": [
            "python github_master.py html_reporter",
            "python github_master.py html_reporter --output-dir ~/reports"
        ],
        "topic_searcher": [
            "python github_master.py topic_searcher --topic python",
            "python github_master.py topic_searcher --topic machine-learning --limit 20"
        ],
        "contributor_searcher": [
            "python github_master.py contributor_searcher --topic python",
            "python github_master.py contributor_searcher --topic react --limit 15 --min-repos 5"
        ],
        "visibility_updater": [
            "python github_master.py visibility_updater --repo-type owned --private --dry-run",
            "python github_master.py visibility_updater --repo-type forked --public"
        ],
        "org_analyzer": [
            "python github_master.py org_analyzer microsoft",
            "python github_master.py org_analyzer torvalds --output-dir ~/analysis"
        ],
        "fork_downloader": [
            "python github_master.py fork_downloader",
            "python github_master.py fork_downloader --repos-dir ~/forks --use-ssh --dry-run"
        ],
        "repo_cloner": [
            "python github_master.py repo_cloner",
            "python github_master.py repo_cloner --repo-type owned --use-ssh --repos-dir ~/projects"
        ],
        "online_fork_sync": [
            "python github_master.py online_fork_sync",
            "python github_master.py online_fork_sync --workers 8 --no-confirm",
            "python github_master.py online_fork_sync --branch main --output-dir ./output"
        ]
    }

    examples = usage_examples.get(utility_name, ["No examples available"])
    return "\n".join([f"  {example}" for example in examples])

if __name__ == "__main__":
    if len(sys.argv) > 1:
        utility_name = sys.argv[1]
        success = run_utility_test(utility_name)
        sys.exit(0 if success else 1)
    else:
        print("Usage: python test_framework.py <utility_name>")
        print("Available utilities:", ", ".join(UTILITY_CONFIGS.keys()))
        sys.exit(1)
