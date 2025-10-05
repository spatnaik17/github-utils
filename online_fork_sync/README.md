# Online Fork Sync (No Cloning)

Sync all your forked repositories with their upstream parents using the GitHub API — without cloning locally.

## Overview

- Uses `POST /repos/{owner}/{repo}/merge-upstream` to update your fork’s branch from the parent.
- Multi-threaded for speed (1–10 workers). Default: 5.
- Preview and confirmation before executing, or `--dry-run`/`--no-confirm` for CI.
- Writes a JSON report with per-repository results (success/conflict/error).

## Requirements

- `GITHUB_TOKEN` environment variable (with `repo` scope for private repos).
- `GITHUB_USERNAME` environment variable.
- Python dependencies: `requests`.

## Usage

- Interactive Runner
  - From the main menu, select “Online Fork Sync (no cloning)”.
  - Provide output directory, optional branch, worker count, and dry-run/confirmation options.

- CLI (wrapper)
  - `./run_github_utils.sh online_fork_sync [--output-dir DIR] [--branch NAME] [--workers N] [--dry-run] [--no-confirm]`

- Python (master script)
  - `python github_master.py online_fork_sync --output-dir ./output --workers 8 --no-confirm`

## Parameters

- `--output-dir`: Directory for JSON report (default: `./output`).
- `--branch`: Specific branch in your fork to update (default: the repository’s default branch).
- `--workers`: Concurrent workers for sync (1–10; default 5).
- `--dry-run`: Show preview only; no API calls.
- `--no-confirm`: Skip confirmation prompt (useful for CI).

## Output

- JSON file saved to `--output-dir` with structure:
  - `summary`: totals, duration, branch, timestamp
  - `results`: list of `{repo, branch, status: success|conflict|error, parent, response|error}`

## Notes & Limitations

- Conflicts: Server-side merge will fail with `409 Conflict`; manual resolution is required (e.g., via PR or a local merge).
- Policies: Protected branches or repository rules may block upstream merges.
- Rate Limits: The tool uses a conservative rate limiter; adjust workers if you hit API limits.

## Security

- No tokens embedded in Git URLs — operations happen via HTTPS API calls using `Authorization: token ...`.
- Store your token via environment variables or GH CLI and export as needed.

## Examples

```bash
# Preview only
./run_github_utils.sh online_fork_sync --dry-run

# Fast run with 8 workers, skip confirmation
./run_github_utils.sh online_fork_sync --workers 8 --no-confirm

# Update main branch only
./run_github_utils.sh online_fork_sync --branch main --output-dir ~/reports
```

