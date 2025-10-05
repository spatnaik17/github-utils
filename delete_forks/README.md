# Delete Forked Repositories

⚠️ **CAUTION**: Permanently delete forked repositories with comprehensive safety checks.

## Overview

The Delete Forked Repositories tool provides a safe and controlled way to permanently delete forked repositories from your GitHub account. This tool includes multiple safety features and **ONLY deletes forked repositories** - it will never touch repositories you own to prevent accidental data loss.

## ⚠️ Critical Safety Information

**THIS TOOL PERMANENTLY DELETES REPOSITORIES!**
- Deleted repositories **CANNOT be recovered**
- All code, issues, pull requests, and wikis are **permanently lost**
- **ALWAYS use --dry-run first** to preview deletions
- The tool will **refuse to delete** any repository that is not a fork

## Features

- **🔒 Safety First**: Only deletes verified forked repositories (never owned repos)
- **✅ Multiple Confirmations**: Requires explicit confirmation before deletion
- **🔍 Dry-Run Mode**: Preview what will be deleted without actually deleting
- **🎯 Flexible Input**: Delete single repository or batch delete from file
- **📋 Verification Checks**: Double-checks that repositories are actually forks
- **📊 Detailed Reports**: JSON reports of all deletion operations
- **🛡️ Deletion Preview**: Shows complete repository details before deletion
- **📝 Smart Parsing**: Accepts repository names, JSON files, or text files
- **🚫 Never Touches Owned Repos**: Built-in protection against deleting owned repositories

## Requirements

- Python 3.7+
- PyGithub library (`pip install PyGithub`)
- GitHub personal access token with **delete_repo** permission

## Usage

### Command Line Interface

```bash
# DRY RUN MODE (RECOMMENDED FIRST!)
# Preview what would be deleted without actually deleting
python github_delete_forks.py my-fork --dry-run

# Delete a single forked repository
python github_delete_forks.py my-fork

# Delete multiple forks from a JSON file (from list_forks)
python github_delete_forks.py forks_list.json

# Delete multiple forks from a text file
python github_delete_forks.py repos_to_delete.txt

# Custom output directory for reports
python github_delete_forks.py my-fork --output-dir ~/deletion_reports

# Skip confirmation prompts (DANGEROUS - use with extreme caution!)
python github_delete_forks.py repos.txt --yes

# Using the framework
./run_github_utils.sh delete_forks my-fork --dry-run
./run_github_utils.sh delete_forks forks_to_delete.json
```

### Programmatic Usage

```python
from github_delete_forks import GitHubForksDeleter

# Initialize deleter
deleter = GitHubForksDeleter(github_token, username)

# Dry run - preview only
results = deleter.delete_forks("my-fork", dry_run=True)

# Actually delete (requires confirmation)
results = deleter.delete_forks("my-fork")

# Batch delete from file
results = deleter.delete_forks("forks_to_delete.json")

# Skip confirmation (use with caution!)
results = deleter.delete_forks("repos.txt", skip_confirmation=True)
```

## Input Formats

### 1. Single Repository Name

```bash
python github_delete_forks.py my-fork-repo
# or
python github_delete_forks.py username/my-fork-repo
```

### 2. JSON File (from list_forks utility)

```json
{
  "metadata": {
    "total_forks": 3
  },
  "forked_repositories": [
    {
      "name": "awesome-python",
      "full_name": "username/awesome-python",
      "parent": {...}
    },
    {
      "name": "flask",
      "full_name": "username/flask",
      "parent": {...}
    }
  ]
}
```

### 3. Simple JSON Array

```json
[
  "my-fork-1",
  "my-fork-2",
  "my-fork-3"
]
```

### 4. Text File (one repository per line)

```text
# Repositories to delete
my-fork-1
my-fork-2
username/my-fork-3

# Comments are ignored
my-fork-4
```

## Safety Features

### 1. Fork Verification

The tool verifies each repository is actually a fork before deletion:

```python
✓ Verified: my-fork is a fork
✗ SAFETY CHECK FAILED: my-repo is NOT a fork! Skipping...
```

### 2. Deletion Preview

Before any deletion, you'll see a detailed preview:

```
======================================================================
⚠️  DELETION PREVIEW - The following repositories will be DELETED:
======================================================================

1. username/awesome-python
   📝 Description: A curated list of awesome Python frameworks
   🍴 Forked from: vinta/awesome-python
   🔒 Visibility: Public
   ⭐ Stars: 2
   📊 Size: 1245 KB
   🔗 URL: https://github.com/username/awesome-python

2. username/flask
   📝 Description: The Python micro framework for building web applications
   🍴 Forked from: pallets/flask
   🔒 Visibility: Private
   ⭐ Stars: 0
   📊 Size: 3456 KB
   🔗 URL: https://github.com/username/flask

======================================================================
```

### 3. Confirmation Prompts

**For single repository:**
```
⚠️  Are you sure you want to delete this forked repository? (yes/no):
```

**For multiple repositories:**
```
⚠️  WARNING: You are about to DELETE 5 forked repositories!
⚠️  This action CANNOT be undone!
⚠️  All code, issues, pull requests, and wikis will be PERMANENTLY DELETED!

Type 'DELETE 5 FORKS' to confirm: DELETE 5 FORKS

⚠️  Final confirmation - type 'YES' to proceed: YES
```

## Output

The tool generates:

1. **Console Output**: Real-time deletion progress with status
2. **Deletion Report**: `github_forks_deletion_report_YYYYMMDD_HHMMSS.json`
3. **Dry-Run Report**: `dryrun_github_forks_deletion_report_YYYYMMDD_HHMMSS.json` (if --dry-run)

### Console Output Example

```bash
🗑️  GitHub Forks Deleter for: username
======================================================================
🔍 Fetching all forked repositories...
  🍴 Found: username/awesome-python (from vinta/awesome-python)
  🍴 Found: username/flask (from pallets/flask)
🍴 Total forked repositories found: 2

✓ Verified: awesome-python is a fork
✓ Verified: flask is a fork

[Deletion preview shown]

🗑️  Deleting repositories...
======================================================================
  🗑️  Deleting: username/awesome-python... ✅ Deleted
  🗑️  Deleting: username/flask... ✅ Deleted

💾 Saving deletion report...
📄 Report saved: ./output/github_forks_deletion_report_20241004_112500.json

======================================================================
📋 DELETION SUMMARY
======================================================================
✅ Successfully deleted: 2 repositories
❌ Failed to delete: 0 repositories

Deleted:
  ✓ username/awesome-python (was forked from vinta/awesome-python)
  ✓ username/flask (was forked from pallets/flask)

📁 Report file: ./output/github_forks_deletion_report_20241004_112500.json
```

### Deletion Report JSON Structure

```json
{
  "metadata": {
    "generated_at": "2024-10-04T11:25:00.123456",
    "user": "username",
    "dry_run": false,
    "total_attempted": 2,
    "successful": 2,
    "failed": 0
  },
  "successful_deletions": [
    {
      "name": "username/awesome-python",
      "parent": "vinta/awesome-python",
      "success": true,
      "error": null,
      "dry_run": false,
      "deleted_at": "2024-10-04T11:25:10.789012"
    },
    {
      "name": "username/flask",
      "parent": "pallets/flask",
      "success": true,
      "error": null,
      "dry_run": false,
      "deleted_at": "2024-10-04T11:25:15.345678"
    }
  ],
  "failed_deletions": []
}
```

## Environment Variables

Set these environment variables before running:

```bash
export GITHUB_TOKEN="your_github_token_here"  # Must have delete_repo permission!
export GITHUB_USERNAME="your_username_here"
```

⚠️ **Important**: Your GitHub token must have the `delete_repo` permission scope.

## Dry-Run Mode (RECOMMENDED)

**ALWAYS use dry-run mode first** to preview what will be deleted:

```bash
# Preview deletion
python github_delete_forks.py my-fork --dry-run

# Output shows what WOULD be deleted
🔍 DRY RUN MODE - No repositories will be actually deleted
...
🔍 [DRY RUN] Would delete: username/my-fork
...
🔍 DRY RUN - Would delete: 1 repositories
```

## Perfect For

- Cleaning up old or unused forked repositories
- Removing forks after merging contributions back to parent
- Managing repository inventory and reducing clutter
- Batch cleanup of multiple forked repositories
- Removing forks of archived or deleted parent repositories
- Repository portfolio maintenance

## Common Use Cases

1. **Post-Contribution Cleanup**: Delete forks after your PR is merged
2. **Old Fork Removal**: Clean up forks you no longer need
3. **Batch Cleanup**: Remove multiple unused forks at once
4. **Orphaned Forks**: Delete forks whose parents are gone
5. **Repository Organization**: Maintain a clean repository list
6. **Storage Management**: Free up GitHub storage space

## Workflow Examples

### Example 1: Single Fork Cleanup

```bash
# Step 1: Preview
python github_delete_forks.py my-old-fork --dry-run

# Step 2: Review the output

# Step 3: Actually delete
python github_delete_forks.py my-old-fork
```

### Example 2: Batch Cleanup with list_forks

```bash
# Step 1: List all your forks
python github_list_forks.py --output-dir ./cleanup

# Step 2: Review forks_list.json and decide which to delete

# Step 3: Create filtered list (manual or script)
# Edit the JSON to keep only forks you want to delete

# Step 4: Dry run
python github_delete_forks.py filtered_forks.json --dry-run

# Step 5: Actually delete
python github_delete_forks.py filtered_forks.json
```

### Example 3: Text File Batch Delete

```bash
# Step 1: Create text file with repo names
cat > repos_to_delete.txt << EOF
old-fork-1
old-fork-2
old-fork-3
EOF

# Step 2: Dry run
python github_delete_forks.py repos_to_delete.txt --dry-run

# Step 3: Delete
python github_delete_forks.py repos_to_delete.txt
```

## Troubleshooting

### Common Issues

1. **"SAFETY CHECK FAILED: repo is NOT a fork!"**
   - The tool will NEVER delete owned repositories
   - Only forked repositories can be deleted
   - This is a safety feature, not an error

2. **"Bad credentials" error**
   - Check your GitHub token
   - Ensure token has `delete_repo` permission

3. **"Resource not accessible by integration"**
   - Token lacks `delete_repo` scope
   - Create new token with proper permissions

4. **"Not Found" error**
   - Repository may already be deleted
   - Check repository name spelling
   - Verify repository exists in your account

### Checking Token Permissions

```bash
# Visit: https://github.com/settings/tokens
# Your token MUST have:
# - ✅ repo (Full control of private repositories)
#   - ✅ delete_repo (Delete repositories)
```

## Related Tools

- **List Forks**: List all your forked repositories before deletion
- **Fork Updater**: Update forks before deciding to delete
- **Repository Analyzer**: Analyze repositories to decide what to keep
- **Repository Cloner**: Backup repositories before deletion

## Best Practices

1. **✅ ALWAYS use --dry-run first**
2. **📋 Review deletion preview carefully**
3. **💾 Backup important data before deletion**
4. **📊 Use list_forks to audit first**
5. **🎯 Start with single repository deletions**
6. **📝 Keep deletion reports for records**
7. **⏰ Don't rush - repositories are permanently deleted**
8. **🔍 Verify repository is truly a fork**

## Command-Line Options

| Option | Description |
|--------|-------------|
| `repos` | Repository name or file path (required) |
| `--output-dir` | Directory for deletion reports (default: ./output) |
| `--dry-run` | Preview deletions without actually deleting |
| `--yes` | Skip confirmation prompts (DANGEROUS!) |

## Performance

- **Speed**: ~5-10 deletions per minute (GitHub API rate limits)
- **Memory**: Low memory footprint
- **Rate Limits**: Respects GitHub API rate limits
- **Verification**: Double-checks each repository before deletion

## Exit Codes

- `0`: Success (all deletions completed or dry-run successful)
- `1`: Error (authentication, permissions, or API errors)
- `130`: Cancelled by user (Ctrl+C)

## Security Notes

- Token is never logged or stored in reports
- Deletion reports contain repository names only
- All API calls use HTTPS
- Confirmations prevent accidental deletions
- Fork verification prevents owned repo deletion

## Tips

1. **Use list_forks first**: Generate a complete inventory before deletion
2. **Check parent status**: Some forks may be of deleted parents
3. **Export before delete**: Download important code first
4. **Dry-run everything**: Always preview before actual deletion
5. **One at a time**: Start with single deletions to gain confidence
6. **Keep reports**: Deletion reports serve as audit trail
7. **Verify backups**: Ensure you have backups of important code

## Limitations

- Cannot delete repositories that aren't forks
- Cannot recover deleted repositories
- Subject to GitHub API rate limits
- Requires delete_repo permission on token
- Cannot undo deletions (this is by design!)

## FAQ

**Q: Can I recover a deleted repository?**
A: No, deletions are permanent and cannot be undone.

**Q: Will this delete my owned repositories?**
A: No, the tool ONLY deletes forked repositories. It will refuse to delete owned repos.

**Q: What happens if I cancel during deletion?**
A: Press Ctrl+C to stop. Repositories deleted before cancellation cannot be recovered.

**Q: Can I delete repositories selectively from a large list?**
A: Yes, edit the JSON or text file to include only repositories you want to delete.

**Q: Is there a confirmation for each repository?**
A: For single repos, yes. For batch operations, one confirmation covers all deletions.

**Q: What if a repository fails to delete?**
A: The error is logged in the report and the tool continues with remaining repositories.
