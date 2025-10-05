# Forked Repositories Lister

List all forked repositories with their parent information in Markdown or HTML format.

## Overview

The Forked Repositories Lister provides a comprehensive inventory of all your forked repositories, including detailed information about their parent repositories. Generate clean Markdown reports (default) or beautiful HTML reports with full repository details, clone URLs, and statistics.

## Features

- **Complete Forks Listing**: All your forked repositories with parent details
- **Parent Repository Information**: Full details about each parent repository
- **Dual Output Formats**: Markdown (default) or HTML report generation
- **Repository Details**: Names, descriptions, URLs, languages, topics, and licenses
- **Clone Information**: Both HTTPS and SSH clone URLs for parent and fork
- **Repository Statistics**: Stars, forks, watchers for both parent and fork
- **Ownership Information**: Owner details with avatars and profile links
- **Status Badges**: Private and archived repository indicators
- **Professional HTML Design**: Gradient design with responsive layout (optional)
- **Markdown Format**: Clean, readable text format for easy reference (default)
- **Export Capabilities**: JSON data export for further analysis
- **Console Preview**: Shows summary and list of forks in terminal output

## Requirements

- Python 3.7+
- PyGithub library (`pip install PyGithub`)
- GitHub personal access token with read permissions

## Usage

### Command Line Interface

```bash
# Basic usage (generates Markdown report)
python github_list_forks.py

# Generate HTML report instead
python github_list_forks.py --html

# Custom output directory
python github_list_forks.py --output-dir ~/reports

# HTML report with custom output directory
python github_list_forks.py --html --output-dir ~/fork_reports

# Using the framework
./run_github_utils.sh list_forks
./run_github_utils.sh list_forks --html
./run_github_utils.sh list_forks --output-dir ~/reports
```

### Programmatic Usage

```python
from github_list_forks import GitHubForksLister

# Initialize lister
lister = GitHubForksLister(github_token, username)

# Generate Markdown report (default)
results = lister.list_forks("./output", generate_html=False)

# Generate HTML report
results = lister.list_forks("./output", generate_html=True)
```

## Output

The lister generates:

1. **Console Listing**: Preview of all forked repositories with parent names
2. **Markdown Report**: `github_forks_list_YYYYMMDD_HHMMSS.md` with clean, readable format (default)
3. **HTML Report**: `github_forks_list_YYYYMMDD_HHMMSS.html` with beautiful interface (optional)
4. **JSON File**: `github_forks_list_YYYYMMDD_HHMMSS.json` with complete data

### Console Output Example

```bash
📋 SUMMARY
============================================================
🍴 Total Forked Repositories: 15

📚 Your Forks:
  • awesome-python (from vinta/awesome-python)
  • flask (from pallets/flask)
  • django (from django/django)
  • requests (from psf/requests)
  • scikit-learn (from scikit-learn/scikit-learn)
  ... and 10 more repositories

📁 Files generated:
  📄 github_forks_list_20241004_105500.json
  📄 github_forks_list_20241004_105500.md
```

### Markdown Report Example

```markdown
# Forked Repositories for username

Generated on October 4, 2024 at 10:55

**Total Forks:** 15

---

## awesome-python

**Forked from:** [vinta/awesome-python](https://github.com/vinta/awesome-python)

**Parent Description:** A curated list of awesome Python frameworks, libraries, software and resources

**Parent Repository Details:**
- **Owner:** [vinta](https://github.com/vinta)
- **Language:** Python
- **Stars:** 189,456
- **Forks:** 24,567
- **Watchers:** 7,890
- **License:** CC-BY-4.0
- **Topics:** python, awesome, list, resources
- **Clone URL:** `https://github.com/vinta/awesome-python.git`
- **SSH URL:** `git@github.com:vinta/awesome-python.git`

**Your Fork:** [username/awesome-python](https://github.com/username/awesome-python)
- **Description:** A curated list of awesome Python frameworks, libraries, software and resources
- **Private:** No
- **Archived:** No
- **Language:** Python
- **Clone URL:** `https://github.com/username/awesome-python.git`
- **SSH URL:** `git@github.com:username/awesome-python.git`

---
```

### JSON Structure

```json
{
  "metadata": {
    "generated_at": "2024-10-04T10:55:00.123456",
    "user": {
      "login": "username",
      "name": "Display Name",
      "avatar_url": "https://..."
    },
    "total_forks": 15
  },
  "forked_repositories": [
    {
      "name": "awesome-python",
      "full_name": "username/awesome-python",
      "description": "A curated list of awesome Python frameworks",
      "url": "https://github.com/username/awesome-python",
      "clone_url": "https://github.com/username/awesome-python.git",
      "ssh_url": "git@github.com:username/awesome-python.git",
      "is_private": false,
      "is_archived": false,
      "language": "Python",
      "stars": 2,
      "forks": 0,
      "parent": {
        "name": "awesome-python",
        "full_name": "vinta/awesome-python",
        "description": "A curated list of awesome Python frameworks",
        "url": "https://github.com/vinta/awesome-python",
        "clone_url": "https://github.com/vinta/awesome-python.git",
        "ssh_url": "git@github.com:vinta/awesome-python.git",
        "owner": {
          "login": "vinta",
          "avatar_url": "https://...",
          "html_url": "https://github.com/vinta",
          "type": "User"
        },
        "stars": 189456,
        "forks": 24567,
        "language": "Python",
        "topics": ["python", "awesome", "list"],
        "license": "CC-BY-4.0"
      }
    }
  ]
}
```

## Environment Variables

Set these environment variables before running:

```bash
export GITHUB_TOKEN="your_github_token_here"
export GITHUB_USERNAME="your_username_here"
```

## HTML Report Features

- **Responsive Design**: Works on desktop, tablet, and mobile
- **Repository Cards**: Each fork displayed with parent and fork sections
- **Parent Information**: Detailed parent repository information with stats
- **Fork Details**: Your fork information and modifications
- **Status Badges**: Visual indicators for private/archived repositories
- **Clone URLs**: Easy copy-paste for both HTTPS and SSH
- **Professional Styling**: Modern gradient design with smooth animations
- **Sorted Display**: Alphabetical by parent repository name

## Markdown Report Features

- **Clean Format**: Easy-to-read Markdown structure
- **GitHub Compatible**: Renders perfectly on GitHub
- **Copyable URLs**: Clone URLs in code blocks for easy copying
- **Hierarchical Structure**: Clear parent → fork relationship
- **Comprehensive Details**: All repository metadata included
- **Quick Reference**: Perfect for documentation or wikis

## Perfect For

- Getting a complete inventory of all your forked repositories
- Quick reference to parent repository information
- Finding clone URLs for parent repositories
- Tracking which repositories you've forked
- Creating documentation of your forked projects
- Comparing your fork with the parent repository details
- Planning fork updates and syncs
- Repository portfolio documentation

## Performance

- **Speed**: Processes ~30-40 forked repositories per minute
- **Memory**: Low memory footprint with efficient data streaming
- **Rate Limits**: Respects GitHub API rate limits
- **Caching**: No caching - always fetches fresh data

## Common Use Cases

1. **Fork Inventory**: Document all repositories you've forked
2. **Parent Reference**: Quick access to original repository information
3. **Clone URL Access**: Get HTTPS and SSH URLs for parent repositories
4. **Fork Documentation**: Create reports for your forked projects
5. **Update Planning**: Identify forks that may need upstream updates
6. **Portfolio Management**: Track your open source contributions

## Troubleshooting

### Common Issues

1. **"Bad credentials" error**: Check your GitHub token
2. **"Rate limit exceeded"**: Wait for rate limit reset
3. **No forks found**: Verify you have forked repositories
4. **Parent unavailable**: Parent repository may have been deleted or made private

### Getting More Information

```bash
# Check token permissions at:
# https://github.com/settings/tokens

# Verify your forked repositories:
# https://github.com/username?tab=repositories&q=&type=fork

# Check a specific fork's parent:
# Look for "forked from" on repository page
```

## Related Tools

- **Fork Updater**: Bulk update all forked repositories with upstream changes
- **Multi-Threaded Fork Updater**: High-performance concurrent repository syncing
- **Fork Downloader**: Download all forked repositories that are missing locally
- **Repository Cloner**: Clone all your repositories (owned + forked)
- **Repository Analyzer**: Analyze all your repositories with statistics

## Output Format Comparison

| Feature | Markdown | HTML |
|---------|----------|------|
| **File Size** | Small (~50KB for 50 forks) | Larger (~200KB for 50 forks) |
| **Readability** | Excellent in editors | Excellent in browsers |
| **Portability** | High - plain text | Medium - needs browser |
| **GitHub Rendering** | Native support | Requires hosting |
| **Visual Appeal** | Clean and simple | Professional and colorful |
| **Search/Filter** | Use text search | No built-in search |
| **Copy/Paste** | Easy URLs in code blocks | Easy with select/copy |
| **Best For** | Documentation, wikis, notes | Presentations, reports |

## Tips

1. **Use Markdown for documentation**: Best for adding to wikis or project docs
2. **Use HTML for presentations**: Great for sharing visual reports
3. **Regular snapshots**: Run periodically to track fork changes
4. **Combine with Fork Updater**: First list, then update needed forks
5. **JSON for automation**: Use JSON output for scripts and tools
