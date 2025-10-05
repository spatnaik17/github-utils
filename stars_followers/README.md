# Stars & Followers Analyzer

List all starred repositories and followed contributors with detailed information.

## Overview

The Stars & Followers Analyzer provides a comprehensive inventory of your GitHub stars and follows, creating beautiful HTML reports and detailed listings of all repositories you've starred and users you follow.

## Features

- **Complete Starred Repository Listing**: All your starred repositories in organized format
- **Complete Followed Users Listing**: All users you follow with their details
- **Individual Repository Details**: Name, description, stars, language, topics, and owner info
- **Individual User Profiles**: Bio, company, location, follower count, and top repositories
- **Sorted Listings**: Alphabetically sorted for easy browsing
- **Interactive HTML Report**: Professional gradient design with responsive layout
- **Repository Cards**: Detailed cards with metadata, topics, and owner information
- **User Profiles**: Complete user profiles with bio, company, location, and top repositories
- **Repository Insights**: Fork relationships, license information, and activity metrics
- **Export Capabilities**: JSON data export for further analysis
- **Mobile-Friendly**: Responsive design works on all devices
- **Console Preview**: Shows first 10 repositories and users in terminal output

## Requirements

- Python 3.7+
- PyGithub library (`pip install PyGithub`)
- GitHub personal access token with read permissions

## Usage

### Command Line Interface

```bash
# Basic usage
python github_stars_followers.py

# Custom output directory
python github_stars_followers.py --output-dir ~/reports

# Using the framework
./run_github_utils.sh stars_followers
./run_github_utils.sh stars_followers --output-dir ~/reports
```

### Programmatic Usage

```python
from github_stars_followers import GitHubStarsFollowersAnalyzer

# Initialize analyzer
analyzer = GitHubStarsFollowersAnalyzer(github_token, username)

# Run analysis
results = analyzer.analyze_stars_and_followers("./output")
```

## Output

The analyzer generates:

1. **Console Listing**: Preview of first 10 starred repositories and followed users
2. **HTML Report**: `github_stars_followers_YYYYMMDD_HHMMSS.html` with beautiful interface
3. **JSON File**: `github_stars_followers_YYYYMMDD_HHMMSS.json` with complete data

### Console Output Example

```bash
=Ë SUMMARY
============================================================
P Starred Repositories: 45

=Ú Your Starred Repositories:
  " microsoft/vscode (150,234 P)
  " facebook/react (201,567 P)
  " torvalds/linux (156,789 P)
  ... and 42 more repositories

=e Followed Users: 23

=d Users You Follow:
  " torvalds (Linus Torvalds) - 189,456 followers
  " gaearon (Dan Abramov) - 94,123 followers
  " sindresorhus (Sindre Sorhus) - 78,901 followers
  ... and 20 more users

=Á Files generated:
  =Ä github_stars_followers_20241201_143022.json
  < github_stars_followers_20241201_143022.html
```

### JSON Structure

```json
{
  "metadata": {
    "generated_at": "ISO timestamp",
    "user": {
      "login": "username",
      "name": "Display Name",
      "avatar_url": "https://..."
    },
    "total_starred_repos": 45,
    "total_followed_users": 23
  },
  "starred_repositories": {
    "total_count": 45,
    "repositories": [
      {
        "name": "vscode",
        "full_name": "microsoft/vscode",
        "description": "Visual Studio Code",
        "url": "https://github.com/microsoft/vscode",
        "stars": 150234,
        "language": "TypeScript",
        "topics": ["editor", "typescript"],
        "owner": {
          "login": "microsoft",
          "avatar_url": "https://...",
          "type": "Organization"
        },
        "created_at": "2015-09-03T21:40:36Z",
        "updated_at": "2024-01-15T10:30:00Z"
      }
    ]
  },
  "followed_users": {
    "total_count": 23,
    "users": [
      {
        "login": "torvalds",
        "name": "Linus Torvalds",
        "bio": "Creator of Linux",
        "followers": 189456,
        "public_repos": 4,
        "avatar_url": "https://...",
        "top_repositories": [...]
      }
    ]
  }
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
- **Repository Cards**: Each starred repository displayed as an interactive card
- **User Profiles**: Complete profiles for each followed user
- **Sorted Display**: Alphabetical ordering for easy browsing
- **Rich Metadata**: Full repository and user information
- **Professional Styling**: Modern gradient design with smooth animations

## Perfect For

- Getting a complete list of all your starred repositories
- Reviewing all the developers and organizations you follow
- Creating a comprehensive inventory of your GitHub interests
- Browsing your starred repositories in a beautiful interface
- Exporting your GitHub stars and follows for backup or analysis
- Discovering repositories you starred but forgot about

## Performance

- **Speed**: Processes ~50 starred repos and users per minute
- **Memory**: Low memory footprint with efficient data streaming
- **Rate Limits**: Respects GitHub API rate limits
- **Caching**: No caching - always fetches fresh data

## Common Use Cases

1. **Portfolio Inventory**: Document all repositories you've found interesting
2. **Follow Management**: Review who you're following and their activity
3. **Interest Tracking**: Understand your GitHub browsing patterns
4. **Backup Creation**: Export your stars and follows for safekeeping
5. **Discovery**: Rediscover repositories you starred in the past
6. **Network Analysis**: Understand your GitHub social network

## Troubleshooting

### Common Issues

1. **"Bad credentials" error**: Check your GitHub token
2. **"Rate limit exceeded"**: Wait for rate limit reset
3. **Empty results**: Verify the username is correct
4. **Slow processing**: Large numbers of stars/follows take time

### Getting More Information

```bash
# Check token permissions at:
# https://github.com/settings/tokens

# Verify your starred repositories:
# https://github.com/username?tab=stars

# Check who you're following:
# https://github.com/username?tab=following
```

## Related Tools

- **Following Repositories Analyzer**: Analyze repositories from users you follow
- **Repository Analyzer**: Analyze your own repositories
- **Topic Searcher**: Discover new repositories by topic
- **Contributor Searcher**: Find contributors in specific topics
