# GitHub Repository Analyzer

## Features
Comprehensive Data Collection:

- Repository metadata (name, description, URLs)
- Statistics (stars, forks, issues, size)
- Language information and distribution
- Dates (created, updated, last push)
- Repository settings (private, archived, template)
- Fork relationships (parent/source repositories)
- Advanced metrics (commits, branches, releases, contributors)

Export Formats:

- JSON: Complete structured data with metadata
- CSV: Tabular format for spreadsheet analysis
- Console: Human-readable summary with statistics

Analysis Features:

- Language distribution
- Repository popularity rankings
- Activity timelines
- Fork vs. original repository breakdown
- Size and engagement metrics

Rate Limiting:

- Automatic GitHub API rate limit handling
- Retry logic for failed requests
- Progress indicators for long-running analyses


# Basic analysis with summary and export
python github_analyzer.py

# Exclude forks and private repos
python github_analyzer.py --no-forks --no-private

# Export to specific files
python github_analyzer.py --json my_repos.json --csv my_repos.csv

# Just show summary
python github_analyzer.py --summary-only

# Use specific token
python github_analyzer.py --token your_token_here