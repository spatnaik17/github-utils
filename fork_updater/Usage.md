# GitHub Forks Updater

## What it does for each fork:

Clones the repository locally (if not already present)
Adds the original repository as an "upstream" remote
Fetches the latest changes from upstream
Switches to the default branch (master/main)
Merges upstream changes
Pushes the updated code back to your fork

The script will create a my_forks directory where all repositories will be managed. You can customize this location by modifying the REPOS_DIR variable in the main function.

## Safety Features:

Stashes local changes before syncing
Handles errors gracefully and continues with other repos
Provides detailed status updates
Respects API rate limits with small delays


## Script Usage
usage: fork_updater.py [-h] [-d REPOS_DIR] [--version]

Update all forked repositories with their upstream master/main branches

optional arguments:
  -h, --help            show this help message and exit
  -d REPOS_DIR, --repos-dir REPOS_DIR
                        Directory where repositories will be cloned/managed (default: ./my_forks)
  --version             show program version number and exit

Examples:
  python fork_updater.py                           # Uses default ./my_forks directory
  python fork_updater.py -d ~/Projects/forks      # Custom directory
  python fork_updater.py --repos-dir /tmp/repos   # Another custom directory
  
Environment Variables:
  GITHUB_TOKEN    - Your GitHub personal access token (required)
  GITHUB_USERNAME - Your GitHub username (required)



## Usage Examples:
Default behavior (creates ./my_forks): 
python fork_updater.py


## Specify a custom directory:
python fork_updater.py -d ~/Projects/my-github-forks
python fork_updater.py --repos-dir /home/user/repositories
python fork_updater.py -d ../forks


## Using full paths:
python fork_updater.py -d /tmp/github-repos
python fork_updater.py --repos-dir ~/Desktop/forks


## Features Added:
Command-line argument parsing using argparse
Help message - run python fork_updater.py --help to see usage
Home directory expansion - ~ gets expanded to your home directory automatically
Version flag - python fork_updater.py --version
Clear feedback showing which directory will be used


## Benefits:
Flexible directory choice - no need to modify the script
Path expansion - ~ automatically becomes your home directory
Better organization - you can organize your forks however you prefer
Multiple environments - easily use different directories for different purposes