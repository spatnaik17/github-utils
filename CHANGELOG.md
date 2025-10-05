# Changelog

All notable changes to this project will be documented in this file.

Format follows Keep a Changelog guidelines where helpful and uses dates in YYYY-MM-DD.

## [2025-10-04]

Security and Git Transport
- Removed PAT-in-URL usage across Git operations (clone/push) in:
  - fork_updater (single-thread)
  - fork_updater_multithread
  - repo_cloner
  - fork_downloader
- Added support for SSH transport:
  - New `--use-ssh` flag for fork updaters; interactive runner prompts for SSH usage.
  - Upstream remotes now respect transport selection (SSH vs HTTPS) without embedding tokens.
- Added HTTPS pre-flight hints in updaters to recommend:
  - `gh auth login` and `gh auth setup-git` if a credential helper isn’t configured.

Documentation
- Added an “Authentication” section to README covering GH CLI (HTTPS) and SSH usage.
- Clarified that `GITHUB_TOKEN` is required for API calls but not embedded in Git remote URLs.

Testing and Hygiene
- Updated tests to use `TemporaryDirectory` for automatic cleanup of temp resources.
- Ensured write-dependent tests skip gracefully in read-only environments.
- Added safe import stubs to PyGithub-dependent modules to allow structural tests without full dependency installation (for constrained CI/containers):
  - list_forks, fork_repositories, stars_followers, following_repos.
- Added `.test-tmp/` to `.gitignore` to ignore local test artifacts.

Orchestrator and Runners
- github_master: Added `--use-ssh` to fork updater commands and forwarded to implementation.
- run_github_utils.sh: Interactive prompts for SSH selection and passes `--use-ssh`.



