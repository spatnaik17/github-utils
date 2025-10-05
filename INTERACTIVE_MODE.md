# Interactive Mode Guide

## Overview

The GitHub Utilities scripts now support an **Interactive Mode** that provides a user-friendly menu-driven experience for running utilities without needing to remember command-line syntax.

## How to Use Interactive Mode

### Linux/macOS/WSL

Simply run the script without any arguments:

```bash
./run_github_utils.sh
```

### What Happens in Interactive Mode

1. **Environment Setup**
   - Automatically sets up Python virtual environment
   - Installs dependencies

2. **Credential Check**
   - Checks for `GITHUB_TOKEN` environment variable
   - If not found, prompts you to enter it
   - Checks for `GITHUB_USERNAME` environment variable
   - If not found, prompts you to enter it
   - Credentials are set for the current session only

3. **Main Menu**
   - Displays a numbered list of all available utilities
   - Shows brief description for each
   - Allows you to select which utility to run

4. **Parameter Collection**
   - For the selected utility, interactively asks for all required parameters
   - Provides default values where applicable
   - Explains what each parameter does

5. **Execution**
   - Runs the selected utility with your provided parameters
   - Shows results
   - Returns to main menu when complete

## Features

### ✅ Smart Credential Management
- Detects existing environment variables
- Prompts for missing credentials
- Stores them for the session
- Provides helpful links for creating GitHub tokens

### ✅ Comprehensive Menu System
All 14 utilities are available:
1. Repository Analyzer
2. Fork Updater
3. Multi-Threaded Fork Updater
4. HTML Reporter
5. Topic Searcher
6. Contributor Searcher
7. Organization Analyzer
8. Fork Downloader
9. Repository Cloner
10. Visibility Updater
11. Stars & Followers Analyzer
12. Following Repositories
13. List Forks
14. Fork Repositories

Plus:
- List Available Utilities
- Exit

### ✅ Parameter Guidance
For each utility, the interactive mode:
- Explains what the parameter is for
- Shows the default value
- Allows you to accept defaults by pressing Enter
- Validates required fields
- Provides helpful hints (e.g., "RECOMMENDED" for dry-run options)

### ✅ Safe Defaults
- Dry-run options for destructive operations
- Sensible defaults for all parameters
- Warning messages for sensitive operations (e.g., visibility changes)

## Example Interactive Session

```bash
$ ./run_github_utils.sh

╔════════════════════════════════════════════════════════════╗
║        GitHub Utilities - Interactive Mode                 ║
╚════════════════════════════════════════════════════════════╝

[SUCCESS] GitHub token found
[SUCCESS] GitHub username found: octocat

════════════════════════════════════════════════════════════
Select a utility to run:
════════════════════════════════════════════════════════════

  1)  Repository Analyzer         - Analyze all your repositories
  2)  Fork Updater                - Update forked repositories
  3)  Multi-Threaded Fork Updater - Fast concurrent fork updates
  ...
  13)  List Forks                 - List all forked repositories
  14)  Fork Repositories          - Fork repos using GitHub API

  15)  List Available Utilities   - Show detailed list

  0)  Exit

Enter your choice [0-15]: 13

[INFO] List Forks
Output directory (default: ./output):
Generate HTML report? (y/N): y

[INFO] Running list forks...
🍴 GitHub Forked Repositories Lister
...
✅ Forked repositories listing completed.

Press Enter to continue...

[Returns to main menu]
```

## When to Use Interactive Mode

**Use Interactive Mode when:**
- ✅ You're new to the utilities
- ✅ You don't remember command-line syntax
- ✅ You want guided parameter entry
- ✅ You prefer a menu-driven experience
- ✅ You're exploring different utilities
- ✅ You need help with what parameters to use

**Use Command-Line Mode when:**
- ✅ You know exactly what you want to run
- ✅ You're scripting or automating tasks
- ✅ You prefer typing commands directly
- ✅ You're in a CI/CD pipeline

## Utility-Specific Examples

### 1. Repository Analyzer
Prompts for:
- Output directory (default: ./output)

### 2. Fork Updater
Prompts for:
- Repositories directory (default: ./repos)

### 3. Multi-Threaded Fork Updater
Prompts for:
- Repositories directory (default: ./repos)
- Number of workers (default: 5)
- Verbose mode (y/N)

### 4. Topic Searcher
Prompts for:
- Topic to search (required)
- Limit (default: 10)
- Sort by (stars/forks/updated, default: stars)
- Output directory (default: ./output)

### 5. Organization Analyzer
Prompts for:
- Organization or username (required)
- Output directory (default: ./output)

### 6. Fork Downloader
Prompts for:
- Repositories directory (default: ./repos)
- Output directory (default: ./output)
- Use SSH for cloning (y/N)
- Dry run mode (y/N)

### 7. Repository Cloner
Prompts for:
- Repositories directory (default: ./repos)
- Output directory (default: ./output)
- Repository type (owned/forked/all, default: all)
- Use SSH for cloning (y/N)
- Dry run mode (y/N)

### 8. Visibility Updater
Prompts for:
- Repository type (owned/forked/all, default: all)
- Visibility (private/public)
- Output directory (default: ./output)
- Dry run mode (RECOMMENDED - y/N)

⚠️ **Warning displayed**: "This will change repository visibility settings!"

### 9. Following Repositories
Prompts for:
- Output directory (default: ./output)
- Repository type (owned/forked/all, default: all)
- Exclude forks (y/N)
- Minimum stars (default: 0)
- Programming language filter (optional)
- Days since update filter (optional)

### 10. List Forks
Prompts for:
- Output directory (default: ./output)
- Generate HTML report (y/N)

### 11. Fork Repositories
Prompts for:
- Repository or file path (required)
  - Explains: Can be single repo, JSON file, or text file
- Output directory (default: ./output)
- Dry run mode (RECOMMENDED - y/N)

## Tips

1. **First Time Users**: Run without credentials first to see the credential setup process
2. **Testing**: Use dry-run options when trying utilities for the first time
3. **Efficiency**: Once you know what you want, use command-line mode for faster execution
4. **Exploration**: Use option 16 to list all utilities with descriptions before making a choice
5. **Multiple Operations**: After one utility finishes, you're returned to the menu to run another

## Exiting Interactive Mode

Press `0` at the main menu, or use `Ctrl+C` at any time.

## Combining with Command-Line

You can always exit interactive mode and run commands directly:

```bash
# Interactive mode
./run_github_utils.sh

# Direct command
./run_github_utils.sh list_forks --html

# Back to interactive mode
./run_github_utils.sh
```

## Platform Support

**Currently Fully Implemented:**
- ✅ Linux/macOS/WSL (Bash script)

**To be Implemented:**
- ⏳ Windows Command Prompt (Batch script)
- ⏳ Windows PowerShell (PowerShell script)

Windows users can still use WSL (Windows Subsystem for Linux) to access the full interactive mode via the bash script.

## Troubleshooting

### Interactive Mode Not Starting
```bash
# Check script permissions
chmod +x run_github_utils.sh

# Run directly with bash
bash run_github_utils.sh
```

### Credentials Not Saved
Interactive mode sets credentials for the current session only. To persist them:

```bash
# Add to your ~/.bashrc or ~/.zshrc
export GITHUB_TOKEN="your_token_here"
export GITHUB_USERNAME="your_username"

# Or create a .env file and source it
source .env
```

### Menu Not Displaying Correctly
Ensure your terminal supports ANSI color codes. If colors don't display:
- The script still works, just without colors
- Try a different terminal emulator

