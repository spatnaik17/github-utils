#!/usr/bin/env python3
"""
Test script for the visibility updater utility
Uses the standardized test framework.
"""

import sys
import os
from test_framework import run_utility_test, get_utility_usage_info

def main():
    """Run all tests for the visibility updater."""
    success = run_utility_test("visibility_updater")

    if success:
        print("\nTo use the utility, ensure you have the following:")
        print("1. pip install PyGithub")
        print("2. Set GITHUB_TOKEN environment variable")
        print("3. Set GITHUB_USERNAME environment variable")
        print("\nUsage examples:")
        print(get_utility_usage_info("visibility_updater"))

    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)