#!/usr/bin/env python3
"""
Test script for the fork downloader utility
Uses the standardized test framework.
"""

import sys
import os
from test_framework import run_utility_test, get_utility_usage_info

def main():
    """Run all tests for the fork downloader."""
    success = run_utility_test("fork_downloader")

    if success:
        print("\nTo use the utility, ensure you have the following:")
        print("1. pip install PyGithub")
        print("2. git installed and configured")
        print("3. Set GITHUB_TOKEN environment variable")
        print("4. Set GITHUB_USERNAME environment variable")
        print("\nUsage examples:")
        print(get_utility_usage_info("fork_downloader"))

    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)