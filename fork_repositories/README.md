# Repository Forker

Fork GitHub repositories using the GitHub API without downloading them locally.

## Overview

The Repository Forker allows you to fork one or multiple GitHub repositories directly into your account using the GitHub API. You can fork individual repositories, process lists from files (including JSON output from the `list_forks` tool), or work with text files containing repository names.

## Features

- **Single Repository Forking**: Fork individual repositories by URL or owner/repo format
- **Batch Forking**: Fork multiple repositories from JSON or text files
- **Smart Parsing**: Automatically detects and parses various input formats
- **JSON File Support**: Process JSON files from tools like `list_forks` to fork parent repositories
- **Text File Support**: Process plain text files with repository names/URLs (one per line)
- **Duplicate Detection**: Automatically removes duplicate repositories from the list
- **Already Forked Check**: Skips repositories you've already forked
- **Dry Run Mode**: Preview what would be forked without actually forking
- **Detailed Logging**: Real-time progress with success/failure tracking
- **Error Handling**: Robust error handling with detailed error messages
- **JSON Export**: Complete results exported to JSON for analysis
- **No Local Downloads**: Uses GitHub API only, no local cloning required

## Requirements

- Python 3.7+
- PyGithub library (`pip install PyGithub`)
- GitHub personal access token with **repo permissions** (including fork permission)

## Usage

### Command Line Interface

```bash
# Fork a single repository by name
python github_fork_repositories.py owner/repo

# Fork a single repository by URL
python github_fork_repositories.py https://github.com/owner/repo

# Fork from a JSON file (e.g., from list_forks tool)
python github_fork_repositories.py github_forks_list_20241004_105500.json

# Fork from a text file with repository names
python github_fork_repositories.py repositories.txt

# Dry run (preview without forking)
python github_fork_repositories.py repos.json --dry-run

# Custom output directory
python github_fork_repositories.py owner/repo --output-dir ~/reports

# Using the framework
./run_github_utils.sh fork_repositories owner/repo
./run_github_utils.sh fork_repositories forks.json --dry-run
./run_github_utils.sh fork_repositories repos.txt --output-dir ~/reports
```

### Programmatic Usage

```python
from github_fork_repositories import GitHubRepositoryForker

# Initialize forker
forker = GitHubRepositoryForker(github_token, username)

# Fork a single repository
result = forker.fork_repository("owner/repo", dry_run=False)

# Fork multiple repositories from a file or string
results = forker.fork_repositories("forks.json", "./output", dry_run=False)
```

## Input Formats

### 1. Single Repository

```bash
# Owner/repo format
python github_fork_repositories.py microsoft/vscode

# GitHub URL formats
python github_fork_repositories.py https://github.com/torvalds/linux
python github_fork_repositories.py git@github.com:python/cpython.git
```

### 2. JSON File (from list_forks tool)

The tool automatically parses JSON files from the `list_forks` utility and extracts parent repository information:

```json
{
  "metadata": {
    "total_forks": 5
  },
  "forked_repositories": [
    {
      "name": "my-fork",
      "parent": {
        "full_name": "original-owner/original-repo",
        "url": "https://github.com/original-owner/original-repo"
      }
    }
  ]
}
```

The tool will fork all parent repositories listed in the JSON.

### 3. JSON Array Format

```json
[
  {"full_name": "owner1/repo1"},
  {"full_name": "owner2/repo2"},
  "owner3/repo3"
]
```

### 4. Text File

Create a text file with one repository per line:

```text
# My repositories to fork
microsoft/vscode
torvalds/linux
https://github.com/python/cpython

# Another repository
facebook/react
```

Lines starting with `#` are treated as comments and ignored.

## Output

The forker generates:

1. **Console Output**: Real-time progress with detailed status for each repository
2. **JSON File**: `fork_repositories_YYYYMMDD_HHMMSS.json` with complete results

### Console Output Example

```bash
🍴 GitHub Repository Forker
👤 User: myusername
============================================================
📁 Processing input file: github_forks_list_20241004.json
  📄 Parsed 5 repositories from JSON file

📊 Found 5 unique repository(ies) to fork

[1/5] Processing: torvalds/linux
  🔍 Fetching repository: torvalds/linux
  🍴 Forking repository: torvalds/linux
  ✅ Successfully forked: torvalds/linux → myusername/linux

[2/5] Processing: microsoft/vscode
  ⏭️  Already forked: microsoft/vscode

[3/5] Processing: python/cpython
  🔍 Fetching repository: python/cpython
  🍴 Forking repository: python/cpython
  ✅ Successfully forked: python/cpython → myusername/cpython

============================================================
📋 SUMMARY
============================================================
Total repositories: 5
✅ Successfully forked: 3
⏭️  Already forked: 1
❌ Failed: 1

🎉 Successfully forked 3 repository(ies)!

⚠️  1 repository(ies) failed to fork:
  • private-org/secret-repo: Repository not found (404)

💾 Saving results...
📄 Results saved: ./output/fork_repositories_20241004_112233.json
```

### JSON Output Structure

```json
{
  "metadata": {
    "generated_at": "2024-10-04T11:22:33.123456",
    "user": {
      "login": "myusername",
      "name": "My Name",
      "avatar_url": "https://..."
    },
    "input": "forks.json",
    "dry_run": false
  },
  "repositories": [
    "torvalds/linux",
    "microsoft/vscode"
  ],
  "results": [
    {
      "repository": "torvalds/linux",
      "success": true,
      "already_forked": false,
      "dry_run": false,
      "forked_repo": {
        "name": "linux",
        "full_name": "myusername/linux",
        "url": "https://github.com/myusername/linux",
        "clone_url": "https://github.com/myusername/linux.git",
        "ssh_url": "git@github.com:myusername/linux.git",
        "description": "Linux kernel source tree",
        "language": "C",
        "stars": 0,
        "forks": 0,
        "created_at": "2024-10-04T11:22:35Z"
      },
      "error": null,
      "timestamp": "2024-10-04T11:22:35.123456"
    }
  ],
  "summary": {
    "total": 2,
    "successful": 1,
    "already_forked": 1,
    "failed": 0,
    "dry_run": false
  }
}
```

## Environment Variables

Set these environment variables before running:

```bash
export GITHUB_TOKEN="your_github_token_here"
export GITHUB_USERNAME="your_username_here"
```

**Important**: Your GitHub token must have **repository** permissions, including the ability to fork repositories.

## Use Cases

### 1. Fork Parent Repositories from list_forks Output

```bash
# First, list all your forks and save to JSON
./run_github_utils.sh list_forks

# Then fork all parent repositories
./run_github_utils.sh fork_repositories output/github_forks_list_20241004_105500.json
```

This is useful when you want to ensure you have forks of all the parent repositories.

### 2. Fork Multiple Repositories for Contribution

Create a `repos_to_contribute.txt` file:
```text
facebook/react
vuejs/vue
angular/angular
```

Then fork them all:
```bash
./run_github_utils.sh fork_repositories repos_to_contribute.txt
```

### 3. Preview Before Forking (Dry Run)

```bash
# See what would be forked without actually forking
./run_github_utils.sh fork_repositories repos.json --dry-run
```

### 4. Fork a Single Interesting Repository

```bash
./run_github_utils.sh fork_repositories https://github.com/awesome/project
```

## Dry Run Mode

Use `--dry-run` to preview what would be forked without actually creating any forks:

```bash
python github_fork_repositories.py repos.json --dry-run
```

This is useful for:
- Validating input files before forking
- Checking which repositories would be forked
- Verifying repository names and formats
- Ensuring you don't fork unwanted repositories

## Error Handling

The tool handles various error scenarios:

| Error | Description | Handling |
|-------|-------------|----------|
| **404 Not Found** | Repository doesn't exist or is private | Skipped, logged as failed |
| **403 Forbidden** | Permission denied or rate limit | Skipped, logged with error |
| **422 Unprocessable** | Already forked or repo doesn't allow forks | Skipped, logged as already forked |
| **Already Forked** | You already have a fork | Skipped automatically |
| **Invalid Format** | Cannot parse repository identifier | Skipped with warning |
| **File Not Found** | Input file doesn't exist | Error, exits |
| **Invalid JSON** | JSON file is malformed | Error, logged |

## Perfect For

- Forking parent repositories from your existing forks
- Batch forking multiple repositories for contribution
- Creating a curated collection of repository forks
- Forking repositories for study or reference
- Setting up development environments with specific forks
- Contributing to multiple open source projects
- Creating backups through forks

## Performance

- **Speed**: Forks ~10-20 repositories per minute (limited by GitHub API)
- **Memory**: Low memory footprint, processes repositories one at a time
- **Rate Limits**: Respects GitHub API rate limits
- **Concurrency**: Sequential processing to avoid rate limit issues

## Troubleshooting

### Common Issues

1. **"Permission denied (403)"**
   - Check that your GitHub token has `repo` scope/permissions
   - Verify you haven't hit API rate limits (wait an hour)
   - Check at: https://github.com/settings/tokens

2. **"Repository not found (404)"**
   - Repository may be private or deleted
   - Check repository name spelling
   - Verify you have access to view the repository

3. **"Cannot fork (422)"**
   - You may have already forked this repository
   - The repository owner may have disabled forks
   - Your account may have restrictions

4. **Rate Limit Exceeded**
   - Wait for rate limit to reset (check remaining quota)
   - Use authenticated requests (token should do this automatically)
   - Consider spacing out large batch operations

### Checking Token Permissions

```bash
# Visit GitHub to check/update token permissions
# https://github.com/settings/tokens

# Required scopes:
# - repo (or public_repo for public repos only)
```

### Getting More Information

```bash
# Check your current forks
# https://github.com/username?tab=repositories&type=fork

# Check API rate limit status
curl -H "Authorization: token YOUR_TOKEN" https://api.github.com/rate_limit
```

## Related Tools

- **list_forks**: List all your forked repositories with parent info
- **Fork Downloader**: Download forked repositories to local disk
- **Fork Updater**: Update existing forks with upstream changes
- **Multi-Threaded Fork Updater**: High-performance fork synchronization
- **Repository Cloner**: Clone all your repositories locally

## Workflow Examples

### Complete Fork Management Workflow

```bash
# 1. List all your current forks
./run_github_utils.sh list_forks

# 2. Review the parent repositories
cat output/github_forks_list_*.json

# 3. Fork parent repositories you don't have yet (dry run first)
./run_github_utils.sh fork_repositories output/github_forks_list_*.json --dry-run

# 4. Actually fork them
./run_github_utils.sh fork_repositories output/github_forks_list_*.json

# 5. Download the new forks locally
./run_github_utils.sh fork_downloader

# 6. Update all forks with latest upstream changes
./run_github_utils.sh fork_updater_multithread
```

### Contributing to Multiple Projects

```bash
# Create a list of repositories to contribute to
cat > contribute.txt << EOF
facebook/react
vuejs/vue
angular/angular
sveltejs/svelte
EOF

# Fork them all
./run_github_utils.sh fork_repositories contribute.txt

# Download them locally for development
./run_github_utils.sh fork_downloader --repos-dir ~/open-source

# Keep them updated
cd ~/open-source
./run_github_utils.sh fork_updater --repos-dir ~/open-source
```

## Tips

1. **Use Dry Run First**: Always test with `--dry-run` when working with large lists
2. **Check Already Forked**: The tool automatically skips repositories you've already forked
3. **Combine with list_forks**: Use `list_forks` to get parent repo info, then fork them
4. **Rate Limits**: For large batches (>50 repos), consider running in multiple sessions
5. **JSON Output**: Use the JSON output for further processing or automation
6. **Error Review**: Check failed forks in the summary and retry if needed

## Limitations

- Cannot fork private repositories you don't have access to
- Respects GitHub's forking limitations (can't fork your own repos)
- Subject to GitHub API rate limits (5000 requests/hour for authenticated users)
- Sequential processing (no parallel forking to respect rate limits)
- Cannot customize fork settings (name, description) via this tool
