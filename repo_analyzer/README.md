# GitHub Repository Analyzer

Comprehensive analysis of all GitHub repositories owned by a user.

## Overview

The Repository Analyzer provides detailed insights into your GitHub repository portfolio, including statistics, language distribution, and repository rankings.

## Features

- ✅ **Complete Repository Analysis**: Analyze all repositories you own
- 📊 **Detailed Statistics**: Stars, forks, issues, sizes, and activity metrics
- 🔤 **Language Distribution**: Breakdown of programming languages used
- 📈 **Repository Rankings**: Sort repositories by popularity and activity
- 📄 **JSON Export**: Export detailed data for further analysis
- 🏷️ **Topic Analysis**: Track repository topics and categories
- 📅 **Activity Tracking**: Monitor creation and update timestamps
- 🔒 **Privacy Awareness**: Distinguish between public and private repositories

## Requirements

- Python 3.7+
- PyGithub library (`pip install PyGithub`)
- GitHub personal access token with `repo` permissions

## Usage

### Command Line Interface

```bash
# Basic usage
python github_repository_analyzer.py

# Custom output directory
python github_repository_analyzer.py --output-dir ~/reports

# Using the framework
./run_github_utils.sh analyzer
./run_github_utils.sh analyzer --output-dir ~/reports
```

### Programmatic Usage

```python
from github_repository_analyzer import GitHubRepositoryAnalyzer

# Initialize analyzer
analyzer = GitHubRepositoryAnalyzer(github_token, username)

# Run analysis
results = analyzer.analyze_repositories("./output")
```

## Output

The analyzer generates:

1. **Console Report**: Real-time analysis progress and summary statistics
2. **JSON File**: `github_repos_YYYYMMDD_HHMMSS.json` with complete repository data

### JSON Structure

```json
{
  "metadata": {
    "generated_at": "ISO timestamp",
    "total_repositories": 42,
    "user_info": {...}
  },
  "repositories": [
    {
      "name": "repository-name",
      "full_name": "username/repository-name",
      "description": "Repository description",
      "url": "https://github.com/username/repository-name",
      "is_private": false,
      "is_fork": false,
      "is_archived": false,
      "language": "Python",
      "size_kb": 1024,
      "stars": 42,
      "forks": 5,
      "open_issues": 3,
      "created_at": "ISO timestamp",
      "updated_at": "ISO timestamp",
      "topics": ["python", "cli", "tool"],
      "license": "MIT License"
    }
  ],
  "statistics": {
    "total_repositories": 42,
    "total_stars": 150,
    "total_forks": 25,
    "language_distribution": {
      "Python": 15,
      "JavaScript": 10,
      "Go": 5
    },
    "repository_types": {
      "owned": 35,
      "forked": 7,
      "private": 5,
      "archived": 2
    }
  }
}
```

## Environment Variables

Set these environment variables before running:

```bash
export GITHUB_TOKEN="your_github_token_here"
export GITHUB_USERNAME="your_username_here"
```

## Examples

### Basic Analysis
```bash
$ python github_repository_analyzer.py
Analyzing repositories for: your_username
--------------------------------------------------
✓ my-awesome-project (15 ⭐, Python)
✓ web-app (8 ⭐, JavaScript, Fork)
✓ data-analysis (3 ⭐, Python, Private)
...

Summary:
📚 Total Repositories: 42
⭐ Total Stars: 150
🍴 Total Forks: 25
🔤 Top Language: Python (15 repos)
📄 Report saved: github_repos_20231201_143022.json
```

### Integration with Other Tools
```bash
# Analyze repositories and generate HTML report
./run_github_utils.sh analyzer
./run_github_utils.sh html_reporter

# Chain with fork operations
./run_github_utils.sh analyzer
./run_github_utils.sh fork_updater
```

## Error Handling

The analyzer handles common issues gracefully:

- **API Rate Limits**: Automatic retry with exponential backoff
- **Network Issues**: Retry failed requests
- **Authentication**: Clear error messages for token issues
- **Repository Access**: Skip repositories that can't be accessed

## Performance

- **Speed**: Analyzes ~100 repositories per minute
- **Memory**: Low memory footprint, streams data processing
- **Rate Limits**: Respects GitHub API rate limits (5000 requests/hour)

## Common Use Cases

1. **Portfolio Review**: Get an overview of all your repositories
2. **Language Analysis**: Understand your programming language usage
3. **Activity Monitoring**: Track repository activity and maintenance
4. **Data Export**: Export repository data for external analysis
5. **Repository Cleanup**: Identify archived or unused repositories
6. **Statistics Tracking**: Monitor growth of your repository portfolio

## Troubleshooting

### Common Issues

1. **"Bad credentials" error**: Check your GitHub token
2. **"Not found" errors**: Ensure token has proper repository permissions
3. **Rate limit exceeded**: Wait or use a token with higher limits
4. **Empty results**: Verify the username is correct

### Getting More Information

```bash
# Enable verbose output (if supported)
python github_repository_analyzer.py --verbose

# Check token permissions at:
# https://github.com/settings/tokens
```

## Related Tools

- **HTML Reporter**: Generate visual HTML reports from analysis data
- **Fork Updater**: Update forked repositories found in analysis
- **Repository Cloner**: Clone repositories based on analysis results
- **Visibility Updater**: Manage repository privacy settings