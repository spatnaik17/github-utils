#!/usr/bin/env python3
"""
Master test runner for all GitHub utilities
Runs all individual test scripts and provides a comprehensive report.
"""

import sys
import os
import subprocess
from pathlib import Path

def run_test(test_file):
    """Run a single test file and return the result."""
    test_path = Path("tests") / test_file

    if not test_path.exists():
        return False, f"Test file {test_file} not found"

    try:
        result = subprocess.run([sys.executable, str(test_path)],
                              capture_output=True, text=True, timeout=30)

        if result.returncode == 0:
            return True, "PASSED"
        else:
            return False, f"FAILED\n{result.stdout}\n{result.stderr}"

    except subprocess.TimeoutExpired:
        return False, "TIMEOUT"
    except Exception as e:
        return False, f"ERROR: {e}"

def main():
    """Run all tests and provide a comprehensive report."""
    print("GitHub Utilities Test Suite")
    print("=" * 60)

    # List of all test files
    test_files = [
        "test_repo_analyzer.py",
        "test_fork_updater.py",
        "test_html_reporter.py",
        "test_topic_searcher.py",
        "test_contributor_searcher.py",
        "test_org_analyzer.py",
        "test_fork_downloader.py",
        "test_repo_cloner.py",
        "test_visibility_updater.py",
        "test_stars_followers.py",
        "test_following_repos.py",
        "test_list_forks.py",
        "test_fork_repositories.py",
        "test_online_fork_sync.py"
    ]

    results = {}
    passed_count = 0
    total_count = len(test_files)

    print(f"Running {total_count} test suites...\n")

    for test_file in test_files:
        utility_name = test_file.replace("test_", "").replace(".py", "")
        print(f"🔍 Testing {utility_name}...")

        success, message = run_test(test_file)
        results[utility_name] = (success, message)

        if success:
            print(f"✅ {utility_name}: PASSED")
            passed_count += 1
        else:
            print(f"❌ {utility_name}: FAILED")
            if "PASSED" not in message:  # Don't show details for timeouts/errors
                print(f"   Details: {message[:200]}...")

        print()

    # Summary report
    print("=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    for utility_name, (success, message) in results.items():
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{utility_name:<20} : {status}")

    print(f"\n📊 Overall Results: {passed_count}/{total_count} test suites passed")

    if passed_count == total_count:
        print("\n🎉 All utilities passed their tests!")
        print("\nNext steps:")
        print("1. Install required dependencies (pip install PyGithub requests)")
        print("2. Set up environment variables (GITHUB_TOKEN, GITHUB_USERNAME)")
        print("3. Run utilities using: python github_master.py list")
    else:
        print(f"\n⚠️  {total_count - passed_count} utilities have test failures.")
        print("Please check the individual test outputs above for details.")

    return passed_count == total_count

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
