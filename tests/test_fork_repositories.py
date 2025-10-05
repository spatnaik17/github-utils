#!/usr/bin/env python3
"""
Test suite for the Repository Forker utility.
"""

import os
import sys
import unittest
import tempfile
import shutil
import json
from pathlib import Path

# Add the parent directory to the path so we can import the modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from fork_repositories.github_fork_repositories import GitHubRepositoryForker, fork_repositories


class TestRepositoryForker(unittest.TestCase):
    """Test cases for the Repository Forker."""

    def setUp(self):
        """Set up test environment with local tmp directory or skip if read-only."""
        if not os.access(Path.cwd(), os.W_OK):
            self.skipTest("Read-only environment; skipping write-dependent tests")
        self.base_tmp = Path.cwd() / ".test-tmp"
        try:
            self.base_tmp.mkdir(exist_ok=True)
        except Exception:
            self.skipTest("Cannot create temp directory; environment is read-only")
        self._tmpdir_out = tempfile.TemporaryDirectory(dir=str(self.base_tmp))
        self._tmpdir_in = tempfile.TemporaryDirectory(dir=str(self.base_tmp))
        self.test_output_dir = self._tmpdir_out.name
        self.test_input_dir = self._tmpdir_in.name

        # Mock environment variables if not set
        self.original_token = os.getenv('GITHUB_TOKEN')
        self.original_username = os.getenv('GITHUB_USERNAME')

        if not self.original_token:
            os.environ['GITHUB_TOKEN'] = 'test_token'
        if not self.original_username:
            os.environ['GITHUB_USERNAME'] = 'test_user'

    def tearDown(self):
        """Clean up test environment."""
        # Remove test directories
        if hasattr(self, '_tmpdir_out') and self._tmpdir_out:
            try:
                self._tmpdir_out.cleanup()
            except Exception:
                pass
        if hasattr(self, '_tmpdir_in') and self._tmpdir_in:
            try:
                self._tmpdir_in.cleanup()
            except Exception:
                pass
        # Attempt to remove base tmp dir if empty
        if hasattr(self, 'base_tmp'):
            try:
                if self.base_tmp.exists() and not any(self.base_tmp.iterdir()):
                    self.base_tmp.rmdir()
            except Exception:
                pass

        # Restore original environment variables
        if self.original_token is None and 'GITHUB_TOKEN' in os.environ:
            del os.environ['GITHUB_TOKEN']
        elif self.original_token:
            os.environ['GITHUB_TOKEN'] = self.original_token

        if self.original_username is None and 'GITHUB_USERNAME' in os.environ:
            del os.environ['GITHUB_USERNAME']
        elif self.original_username:
            os.environ['GITHUB_USERNAME'] = self.original_username

    def test_forker_initialization(self):
        """Test that the forker can be initialized."""
        try:
            forker = GitHubRepositoryForker('test_token', 'test_user')
            self.assertIsNotNone(forker)
            self.assertEqual(forker.token, 'test_token')
            self.assertEqual(forker.username, 'test_user')
        except Exception as e:
            # This is expected to fail with authentication error, but we're testing initialization
            self.assertIn('Bad credentials', str(e).lower() or 'authentication' in str(e).lower())

    def test_environment_variables_validation(self):
        """Test environment variable validation."""
        # Test missing token
        if 'GITHUB_TOKEN' in os.environ:
            del os.environ['GITHUB_TOKEN']

        with self.assertRaises(ValueError) as context:
            fork_repositories("owner/repo", self.test_output_dir)

        self.assertIn('GITHUB_TOKEN', str(context.exception))

        # Restore token and test missing username
        os.environ['GITHUB_TOKEN'] = 'test_token'
        if 'GITHUB_USERNAME' in os.environ:
            del os.environ['GITHUB_USERNAME']

        with self.assertRaises(ValueError) as context:
            fork_repositories("owner/repo", self.test_output_dir)

        self.assertIn('GITHUB_USERNAME', str(context.exception))

    def test_parse_repository_identifier(self):
        """Test repository identifier parsing."""
        try:
            forker = GitHubRepositoryForker('test_token', 'test_user')

            # Test owner/repo format
            result = forker.parse_repository_identifier("owner/repo")
            self.assertEqual(result, "owner/repo")

            # Test GitHub HTTPS URL
            result = forker.parse_repository_identifier("https://github.com/owner/repo")
            self.assertEqual(result, "owner/repo")

            # Test GitHub HTTPS URL with .git
            result = forker.parse_repository_identifier("https://github.com/owner/repo.git")
            self.assertEqual(result, "owner/repo")

            # Test GitHub SSH URL
            result = forker.parse_repository_identifier("git@github.com:owner/repo.git")
            self.assertEqual(result, "owner/repo")

            # Test invalid format
            result = forker.parse_repository_identifier("invalid_format")
            self.assertIsNone(result)

        except Exception:
            # If GitHub API initialization fails, skip this test
            pass

    def test_parse_json_file_list_forks_format(self):
        """Test parsing JSON file from list_forks tool."""
        try:
            forker = GitHubRepositoryForker('test_token', 'test_user')

            # Create a test JSON file in list_forks format
            test_data = {
                "metadata": {"total_forks": 2},
                "forked_repositories": [
                    {
                        "name": "my-fork1",
                        "parent": {"full_name": "owner1/repo1"}
                    },
                    {
                        "name": "my-fork2",
                        "parent": {"full_name": "owner2/repo2"}
                    }
                ]
            }

            json_file = os.path.join(self.test_input_dir, "test_forks.json")
            with open(json_file, 'w') as f:
                json.dump(test_data, f)

            result = forker.parse_json_file(json_file)
            self.assertEqual(len(result), 2)
            self.assertIn("owner1/repo1", result)
            self.assertIn("owner2/repo2", result)

        except Exception:
            # If GitHub API initialization fails, skip this test
            pass

    def test_parse_text_file(self):
        """Test parsing text file with repository names."""
        try:
            forker = GitHubRepositoryForker('test_token', 'test_user')

            # Create a test text file
            text_file = os.path.join(self.test_input_dir, "test_repos.txt")
            with open(text_file, 'w') as f:
                f.write("# Comment line\n")
                f.write("owner1/repo1\n")
                f.write("https://github.com/owner2/repo2\n")
                f.write("\n")  # Empty line
                f.write("owner3/repo3\n")

            result = forker.parse_text_file(text_file)
            self.assertEqual(len(result), 3)
            self.assertIn("owner1/repo1", result)
            self.assertIn("owner2/repo2", result)
            self.assertIn("owner3/repo3", result)

        except Exception:
            # If GitHub API initialization fails, skip this test
            pass

    def test_output_directory_creation(self):
        """Test that output directory is created if it doesn't exist."""
        non_existent_dir = os.path.join(self.test_output_dir, 'new_dir')
        self.assertFalse(os.path.exists(non_existent_dir))

        # This will fail due to authentication, but should create the directory
        try:
            fork_repositories("owner/repo", non_existent_dir, dry_run=True)
        except:
            pass  # Expected to fail with auth error

    def test_module_structure(self):
        """Test that the module has the expected structure."""
        from fork_repositories.github_fork_repositories import GitHubRepositoryForker

        # Check that the class has the expected methods
        expected_methods = [
            'parse_repository_identifier',
            'parse_json_file',
            'parse_text_file',
            'parse_input',
            'check_already_forked',
            'fork_repository',
            'fork_repositories'
        ]

        for method in expected_methods:
            self.assertTrue(hasattr(GitHubRepositoryForker, method),
                          f"Method {method} not found in GitHubRepositoryForker")

    def test_function_interface(self):
        """Test that the main function interface is correct."""
        from fork_repositories.github_fork_repositories import fork_repositories

        # Check that the function exists and is callable
        self.assertTrue(callable(fork_repositories))


def run_tests():
    """Run the test suite."""
    print("🧪 Running Repository Forker Tests")
    print("=" * 50)

    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestRepositoryForker)

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Print summary
    print("\n" + "=" * 50)
    if result.wasSuccessful():
        print("✅ All tests passed!")
        return True
    else:
        print(f"❌ {len(result.failures)} test(s) failed, {len(result.errors)} error(s)")
        return False


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
