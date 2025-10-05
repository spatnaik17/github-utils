# GitHub Organization/User Repository Analyzer

Analyzes all repositories for a given GitHub organization or user, highlighting most starred and forked repositories.

## Overview

The Organization/User Repository Analyzer provides comprehensive analysis of any GitHub organization or user's public repositories, generating beautiful HTML reports with repository rankings, statistics, and detailed metadata.

## Features

- **Organization Analysis**: Analyze any GitHub organization's repositories
- **User Analysis**: Analyze any individual user's repositories
- **Repository Rankings**: Highlight most starred and forked repositories
- **Comprehensive Statistics**: Detailed metrics and repository metadata
- **Beautiful HTML Reports**: Professional reports with rankings and statistics
- **JSON Export**: Machine-readable data export for further analysis
- **Public Repository Focus**: Analyzes all publicly accessible repositories
- **Detailed Metadata**: Language, license, topics, and activity information
- **Top Repository Highlights**: Showcase the most popular repositories

## Requirements

- Python 3.7+
- PyGithub library (`pip install PyGithub`)
- GitHub personal access token with read permissions

## Usage

### Command Line Interface

```bash
# Analyze a GitHub organization
python github_org_analyzer.py --owner microsoft

# Analyze a GitHub user
python github_org_analyzer.py --owner torvalds

# Custom output directory
python github_org_analyzer.py --owner google --output-dir ~/analysis

# Using the framework
./run_github_utils.sh org_analyzer --owner microsoft
./run_github_utils.sh org_analyzer --owner facebook --output-dir ~/reports
```

### Programmatic Usage

```python
from github_org_analyzer import GitHubOrgAnalyzer

# Initialize analyzer
analyzer = GitHubOrgAnalyzer(github_token)

# Analyze organization
results = analyzer.analyze_organization("microsoft", "./output")

# Analyze user
results = analyzer.analyze_organization("torvalds", "./output")
```

## Command Line Options

```bash
Required:
  --owner OWNER        GitHub organization or username to analyze

Optional:
  --output-dir DIR     Output directory for reports (default: ./output)
  -h, --help          Show help message
```

## Output

The analyzer generates:

1. **Console Report**: Real-time analysis progress and summary statistics
2. **HTML Report**: `github_org_analysis_OWNER_YYYYMMDD_HHMMSS.html` with beautiful interface
3. **JSON File**: `github_org_analysis_OWNER_YYYYMMDD_HHMMSS.json` with complete data

### Console Output Example

```bash
$ python github_org_analyzer.py --owner microsoft
=
 Analyzing repositories for: microsoft
================================================

=Ê Repository Analysis:
 vscode (P 162,000, <t 28,000, TypeScript)
 TypeScript (P 99,000, <t 13,000, TypeScript)
 PowerToys (P 108,000, <t 6,200, C#)
 terminal (P 95,000, <t 8,300, C++)
 playwright (P 65,000, <t 3,500, TypeScript)
... (analyzing 150+ repositories)

=È Analysis Summary:
====================
<â Organization: Microsoft
=Ú Total Repositories: 156
P Total Stars: 1,234,567
<t Total Forks: 234,567
=$ Top Language: TypeScript (45 repos)
=Ä Most Common License: MIT (89 repos)

<Æ Top 5 Most Starred:
1. vscode - 162,000 P
2. PowerToys - 108,000 P
3. TypeScript - 99,000 P
4. terminal - 95,000 P
5. playwright - 65,000 P

=Á Files generated:
  =Ä github_org_analysis_microsoft_20241201_143022.json
  < github_org_analysis_microsoft_20241201_143022.html
```

### JSON Structure

```json
{
  "metadata": {
    "owner": "microsoft",
    "owner_type": "Organization",
    "generated_at": "2024-01-15T14:30:45Z",
    "total_repositories": 156
  },
  "owner_info": {
    "login": "microsoft",
    "name": "Microsoft",
    "bio": "Open source projects and samples from Microsoft",
    "avatar_url": "https://avatars.githubusercontent.com/u/6154722",
    "html_url": "https://github.com/microsoft",
    "type": "Organization",
    "public_repos": 156,
    "followers": 45678,
    "created_at": "2014-02-07T21:15:30Z"
  },
  "statistics": {
    "total_repositories": 156,
    "total_stars": 1234567,
    "total_forks": 234567,
    "total_watchers": 456789,
    "total_open_issues": 12345,
    "language_distribution": {
      "TypeScript": 45,
      "C#": 32,
      "JavaScript": 28,
      "Python": 21,
      "C++": 18
    },
    "license_distribution": {
      "MIT": 89,
      "Apache-2.0": 23,
      "Other": 44
    },
    "repository_types": {
      "original": 142,
      "forked": 14,
      "archived": 8
    }
  },
  "repositories": [
    {
      "rank": 1,
      "name": "vscode",
      "full_name": "microsoft/vscode",
      "description": "Visual Studio Code",
      "html_url": "https://github.com/microsoft/vscode",
      "homepage": "https://code.visualstudio.com",
      "language": "TypeScript",
      "stargazers_count": 162000,
      "forks_count": 28000,
      "watchers_count": 162000,
      "size": 50000,
      "open_issues_count": 5000,
      "created_at": "2015-09-03T21:40:36Z",
      "updated_at": "2024-01-15T10:30:00Z",
      "topics": ["editor", "typescript", "electron"],
      "license": {
        "name": "MIT License",
        "spdx_id": "MIT"
      },
      "is_fork": false,
      "is_archived": false
    }
  ],
  "top_repositories": {
    "by_stars": [/* top 10 by stars */],
    "by_forks": [/* top 10 by forks */],
    "by_issues": [/* top 10 by issues */],
    "recent_activity": [/* top 10 by recent updates */]
  }
}
```

## HTML Report Features

The HTML report includes:

- **Owner Profile**: Complete organization/user information with avatar
- **Statistics Dashboard**: Summary cards with key metrics
- **Repository Rankings**: Top repositories by stars, forks, and activity
- **Repository Grid**: All repositories displayed as interactive cards
- **Language Distribution**: Visual breakdown of programming languages
- **License Distribution**: Overview of license usage
- **Responsive Design**: Works perfectly on all devices
- **Professional Styling**: Modern design with smooth animations

## Environment Variables

Set this environment variable before running:

```bash
export GITHUB_TOKEN="your_github_token_here"
```

Note: GITHUB_USERNAME is not required for this tool since you're analyzing other organizations/users.

## Examples

### Analyze Popular Organizations

```bash
# Technology companies
./run_github_utils.sh org_analyzer --owner microsoft
./run_github_utils.sh org_analyzer --owner google
./run_github_utils.sh org_analyzer --owner facebook
./run_github_utils.sh org_analyzer --owner apple
./run_github_utils.sh org_analyzer --owner amazon

# Open source organizations
./run_github_utils.sh org_analyzer --owner kubernetes
./run_github_utils.sh org_analyzer --owner docker
./run_github_utils.sh org_analyzer --owner apache
./run_github_utils.sh org_analyzer --owner mozilla
./run_github_utils.sh org_analyzer --owner eclipse
```

### Analyze Individual Developers

```bash
# Famous developers
./run_github_utils.sh org_analyzer --owner torvalds
./run_github_utils.sh org_analyzer --owner gaearon
./run_github_utils.sh org_analyzer --owner sindresorhus
./run_github_utils.sh org_analyzer --owner tj
./run_github_utils.sh org_analyzer --owner addyosmani
```

### Research Use Cases

```bash
# Competitive analysis
./run_github_utils.sh org_analyzer --owner competitor-org --output-dir ~/research

# Technology research
./run_github_utils.sh org_analyzer --owner pytorch
./run_github_utils.sh org_analyzer --owner tensorflow

# Open source project analysis
./run_github_utils.sh org_analyzer --owner reactjs
./run_github_utils.sh org_analyzer --owner vuejs
```

## Perfect For

- **Competitive Analysis**: Research competitors' open source projects
- **Technology Research**: Explore what technologies organizations use
- **Open Source Discovery**: Find interesting projects from organizations
- **Developer Research**: Analyze individual developer portfolios
- **Market Research**: Understand open source landscape in your domain
- **Learning**: Discover high-quality projects for learning
- **Due Diligence**: Research organizations' technical capabilities

## Performance

- **Speed**: Analyzes ~50-100 repositories per minute
- **Memory**: Efficient processing of large organizations
- **Rate Limits**: Respects GitHub API rate limits
- **Public Access**: Only analyzes publicly accessible repositories

## Common Use Cases

1. **Competitive Intelligence**: Analyze competitor organizations
2. **Technology Assessment**: Evaluate organizations' tech stacks
3. **Open Source Research**: Discover popular projects
4. **Developer Analysis**: Research individual developers
5. **Market Research**: Understand technology trends
6. **Learning Resources**: Find high-quality educational repositories

## Limitations

- **Public Repositories Only**: Cannot analyze private repositories
- **Rate Limits**: Subject to GitHub API rate limits
- **Large Organizations**: Very large organizations may take time to process
- **Authentication Required**: Requires GitHub token for API access

## Troubleshooting

### Common Issues

1. **"User/Organization not found"**: Verify the owner name is correct
2. **"Rate limit exceeded"**: Wait for rate limit reset
3. **Empty results**: Organization/user has no public repositories
4. **Slow processing**: Large organizations take more time

### Performance Tips

- Use specific output directories for different analyses
- Run analyses during off-peak hours for better performance
- Consider running multiple smaller analyses rather than one large one

## Related Tools

- **Repository Analyzer**: Analyze your own repositories
- **HTML Reporter**: Generate reports for your own repositories
- **Topic Searcher**: Discover repositories by topic
- **Contributor Searcher**: Find contributors in specific technologies
