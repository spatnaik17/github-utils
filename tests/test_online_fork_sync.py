#!/usr/bin/env python3
"""
Test script for the Online Fork Sync utility
Uses the standardized test framework.
"""

import sys
from test_framework import run_utility_test, get_utility_usage_info


def main():
    success = run_utility_test("online_fork_sync")

    if success:
        print("\nUsage examples:")
        print(get_utility_usage_info("online_fork_sync"))

    return success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

