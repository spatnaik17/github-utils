# Following Repositories Analyzer

List all repositories from users and organizations you follow with detailed information and filtering.

## Overview

The Following Repositories Analyzer discovers and catalogs all repositories from every user and organization you follow on GitHub, providing comprehensive filtering options and beautiful reporting to help you explore your network's projects.

## Features

- =Ú **Complete Repository Listing**: All repositories from every user/organization you follow
- = **Advanced Filtering**: Filter by repository type, stars, language, and recent activity
- =e **User Organization**: Groups repositories by their owners with user profiles
- =Ê **Individual Repository Details**: Full metadata including description, stats, topics, and licenses
- =d **User Profiles**: Complete information about each followed user/organization
- ð **Activity Filtering**: Show only repositories updated within specified timeframe
- =$ **Language Filtering**: Focus on repositories in specific programming languages
- P **Star Filtering**: Filter by minimum star count to find popular repositories
- <t **Fork Handling**: Choose to include or exclude forked repositories
- <¨ **Interactive HTML Report**: Professional responsive design with user sections
- =Ê **Repository Cards**: Detailed cards with all metadata and statistics
- =Á **Export Capabilities**: JSON data export for further analysis
- =ñ **Mobile-Friendly**: Responsive design works on all devices
- =» **Console Preview**: Shows summary and top repositories in terminal output

## Requirements

- Python 3.7+
- PyGithub library (`pip install PyGithub`)
- GitHub personal access token with read permissions

## Usage

### Command Line Interface

```bash
# Basic usage - list all repositories
python github_following_repos.py

# Filter by repository type and minimum stars
python github_following_repos.py --repo-type owned --min-stars 10

# Filter by language and recent activity
python github_following_repos.py --language Python --days-since-update 30

# Using the framework
./run_github_utils.sh following_repos
./run_github_utils.sh following_repos --repo-type owned --min-stars 10
./run_github_utils.sh following_repos --language Python --days-since-update 30
```

## Environment Variables

Set these environment variables before running:

```bash
export GITHUB_TOKEN="your_github_token_here"
export GITHUB_USERNAME="your_username_here"
```

## Related Tools

- **Stars & Followers Analyzer**: Analyze your starred repositories and followed users
- **Repository Analyzer**: Analyze your own repositories
- **Topic Searcher**: Discover repositories by topic
- **Contributor Searcher**: Find contributors in specific technologies