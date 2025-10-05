# Fork Updater

## 🔄 Overview

The Fork Updater is a powerful tool that synchronizes all your forked repositories with their upstream sources, ensuring your forks stay up-to-date with the latest changes from the original repositories.

## 🎯 Purpose

- **Bulk Fork Synchronization**: Update all forked repositories in one command
- **Upstream Tracking**: Automatically configure upstream remotes for proper tracking
- **Branch Management**: Detect and work with default branches (main/master)
- **Change Integration**: Safely merge upstream changes while preserving local modifications

## ✨ Features

### **Automatic Repository Discovery**
- Scans all repositories to identify forks
- Validates parent repository information
- Handles disconnected or incomplete forks gracefully
- Provides detailed progress reporting

### **Smart Upstream Management**
- Automatically detects and configures upstream remotes
- Fetches latest changes from upstream repositories
- Identifies default branch (main/master/develop) automatically
- Respects upstream repository settings

### **Safe Change Integration**
- Stashes local changes before merging to prevent data loss
- Merges upstream changes safely
- Pushes updates to your fork on GitHub
- Handles merge conflicts with informative error messages

### **Authentication & Security**
- Uses GitHub token for secure authentication
- Only pushes to your forks (never to upstream repositories)
- Validates permissions before making changes
- Handles workflow file permission restrictions gracefully

### **CI/CD Configuration Cleanup**
- **Automatic CI Removal**: Automatically removes CI/CD configuration files from forks by default
- **Enhanced Logging**: Detailed output showing exactly what files are being scanned and removed
- **Pre-Removal Scanning**: Lists all CI files found before removing them for user awareness
- **Safety First**: Only targets known CI/CD configuration files, never source code or essential project files
- **Comprehensive Coverage**: Supports 29+ CI/CD platforms including GitHub Actions, Travis CI, CircleCI, Jenkins, GitLab CI, Azure Pipelines, and more
- **Configurable Behavior**: Use `--no-remove-ci` to keep CI files if needed
- **Clean Commits**: Creates dedicated commits for CI file removal with detailed explanatory messages
- **Error Handling**: Graceful handling of permission errors with informative warnings

**Why Remove CI Files from Forks?**
- Prevents unwanted CI pipeline executions on your personal forks
- Avoids consuming CI minutes on your account for inherited workflows
- Eliminates notification spam from CI failures in forked repositories
- Keeps your fork clean and focused on your changes

**Complete List of Supported CI/CD Platforms (29+):**

**Core Platforms:**
- `.github/workflows/` (GitHub Actions)
- `.travis.yml` (Travis CI)
- `.circleci/` (CircleCI)
- `Jenkinsfile`, `jenkins.yml` (Jenkins)
- `.gitlab-ci.yml` (GitLab CI)
- `azure-pipelines.yml`, `.azure/` (Azure Pipelines)

**Additional Platforms:**
- `appveyor.yml`, `.appveyor.yml` (AppVeyor)
- `.buildkite/` (Buildkite)
- `.drone.yml` (Drone CI)
- `.teamcity/` (TeamCity)
- `codeship-services.yml`, `codeship-steps.yml` (CodeShip)
- `wercker.yml` (Wercker)
- `shippable.yml` (Shippable)
- `.semaphore/` (Semaphore)
- `codefresh.yml` (Codefresh)
- `buddy.yml` (Buddy)
- `.github/dependabot.yml`, `.github/dependabot.yaml` (GitHub Dependabot)
- `codecov.yml`, `.codecov.yml` (Codecov)
- `bitrise.yml` (Bitrise)
- `pipeline.yml`, `.concourse.yml` (Concourse)

**Safety Guarantees:**
- ✅ **Source Code Protected**: Never touches `.py`, `.js`, `.java`, or any source code files
- ✅ **Documentation Safe**: Preserves README, LICENSE, and documentation files
- ✅ **Git History Safe**: Preserves all git history and existing commits
- ✅ **Dependencies Safe**: Never touches `package.json`, `requirements.txt`, `Cargo.toml`, etc.
- ✅ **GitHub Features Safe**: Preserves issue templates, PR templates, security policies in `.github/`

## 🚀 Usage

### **Via Shell Script (Recommended)**
```bash
# Update all forks to default directory (CI files removed by default)
./run_github_utils.sh run fork_updater

# Custom repository directory
./run_github_utils.sh run fork_updater --repos-dir ~/my-forks

# Keep CI/CD files in forks
./run_github_utils.sh run fork_updater --no-remove-ci

# Using specific configuration
./run_github_utils.sh run fork_updater --repos-dir /path/to/repos
```

### **Via Master Script**
```bash
# Basic fork update (CI files removed by default)
python github_master.py run fork_updater

# With custom directory
python github_master.py run fork_updater --repos-dir ~/my-forks

# Keep CI/CD files
python github_master.py run fork_updater --no-remove-ci
```

### **Direct Execution**
```bash
# Standalone execution (CI files removed by default)
python fork_updater/github_forks_updater.py

# With custom directory
python fork_updater/github_forks_updater.py -d ~/my-forks

# Keep CI/CD files
python fork_updater/github_forks_updater.py --no-remove-ci
```

## 📋 Prerequisites

### **Environment Variables**
```bash
export GITHUB_TOKEN="ghp_your_github_token_here"
export GITHUB_USERNAME="your_github_username"
```

### **Dependencies**
- Python 3.7+
- Git (must be installed and configured)
- PyGithub library
- requests library
- Valid GitHub personal access token

### **Git Configuration & Authentication**
```bash
# Ensure git is configured
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Recommended: Configure HTTPS authentication via GitHub CLI (no tokens in URLs)
gh auth login
gh auth setup-git

# Alternative: Use SSH for git operations
# Ensure your SSH key is added to GitHub and this test succeeds:
ssh -T git@github.com
```

## 🔧 Configuration

### **Token Requirements**
Your GitHub token needs the following permissions:
- `repo` - Access to repository information and push capabilities
- `workflow` - (Optional) For repositories with GitHub Actions workflows

### **Configuration Options**
From `config.json`:
```json
{
  "default_repos_dir": "./repos",
  "github_token_env": "GITHUB_TOKEN",
  "github_username_env": "GITHUB_USERNAME"
}
```

### **Command Line Options**
```bash
# Available options:
-d, --repos-dir     Directory for repositories (default: ./my_forks)
--no-remove-ci      Keep CI/CD configuration files (by default they are removed)
--version          Show version information
-h, --help         Show help message
```

## 📋 Enhanced Logging Output

### **CI/CD File Removal Logging Example**

The tool provides detailed, step-by-step logging for CI file removal operations:

```
Syncing my-awesome-fork...
  Upstream default branch: main
  Fetching upstream changes...
  Checking out main...
  Merging upstream/main...
  🔍 Scanning for CI/CD configuration files to remove...
  📋 Found 4 CI/CD configuration items:
    - .github/workflows/ (directory)
    - .travis.yml (file)
    - codecov.yml (file)
    - .circleci/ (directory)
  🗑️  Removing CI/CD configuration files...
    ✅ Removed CI directory: .github/workflows/
       📁 Contained 3 files: .github/workflows/ci.yml, .github/workflows/test.yml, .github/workflows/deploy.yml
    ✅ Removed CI file: .travis.yml
    ✅ Removed CI file: codecov.yml
    ✅ Removed CI directory: .circleci/
       📁 Contained 2 files: .circleci/config.yml, .circleci/setup.sh
  🎯 Successfully removed 4 CI/CD configuration items
  📝 Removed items: .github/workflows/, .travis.yml, codecov.yml, .circleci/
  📝 Creating commit for CI/CD file removal...
  📦 Staging 4 removed items for commit...
  ✅ Successfully committed CI/CD file removal
  📋 Commit includes removal of: .github/workflows/, .travis.yml, codecov.yml, .circleci/
  Pushing changes to origin...
  ✅ Successfully synced my-awesome-fork (CI files removed)
```

## 🔐 Security Notes

- Do not embed tokens in git remote URLs (e.g., `https://<token>@github.com/...`).
- Use GH CLI (`gh auth login` and `gh auth setup-git`) for HTTPS auth, or use SSH with `--use-ssh`.

### **Clean Repository Example**

When no CI files are found:

```
Syncing clean-repository...
  Upstream default branch: main
  Fetching upstream changes...
  Checking out main...
  Merging upstream/main...
  🔍 Scanning for CI/CD configuration files to remove...
  ✅ No CI/CD configuration files found - repository is clean
  Pushing changes to origin...
  ✅ Successfully synced clean-repository
```

### **CI Removal Disabled Example**

When using `--no-remove-ci`:

```
Syncing my-fork...
  Upstream default branch: main
  Fetching upstream changes...
  Checking out main...
  Merging upstream/main...
  CI/CD file removal disabled (--no-remove-ci specified)
  Pushing changes to origin...
  ✅ Successfully synced my-fork
```

### **Detailed Commit Message Example**

The tool creates comprehensive commit messages for CI file removal:

```
Remove CI/CD configurations from fork

This commit removes CI/CD configuration files that were inherited from the upstream repository.
These files are not needed in personal forks and may cause unwanted CI/CD pipeline executions.

Removed 4 CI/CD configuration items:
- .github/workflows/
- .travis.yml
- codecov.yml
- .circleci/

🤖 Automated cleanup by Fork Updater
```

## 🔄 Operation Flow

### **Step 1: Repository Discovery**
```
🔍 Fetching forked repositories for username...
Found 25 forked repositories. Fetching detailed parent information...
[1/25] my-awesome-fork - Valid parent info
[2/25] old-project-fork - No parent info (disconnected)
...
Summary:
  - 23 processable (have valid parent information)
  - 2 failed (disconnected or missing parent information)
```

### **Step 2: Repository Processing**
For each valid fork:

1. **Clone/Access Repository**
   ```
   Cloning my-awesome-fork...
   ```

2. **Upstream Configuration**
   ```
   Adding upstream remote...
   Upstream default branch: main
   ```

3. **Fetch and Merge**
   ```
   Fetching upstream changes...
   Checking out main...
   Merging upstream/main...
   ```

4. **Push Updates**
   ```
   Pushing changes to origin...
   ✅ Successfully synced my-awesome-fork
   ```

### **Step 3: Completion Summary**
```
🎉 Sync completed!
✅ Successfully synced: 21 repositories
⚠️  Workflow-restricted: 2 repositories (updated locally, not pushed)
❌ Failed to sync: 2 repositories
```

## 📊 Output Examples

### **Successful Sync**
```
🔄 Running fork updater...
Fetching forked repositories for spatnaik17...
Found 25 forked repositories. Fetching detailed parent information...

Summary:
  - 23 processable (have valid parent information)
  - 2 failed (disconnected or missing parent information)

Syncing my-awesome-fork...
  Cloning my-awesome-fork...
  Adding upstream remote...
  Upstream default branch: main
  Fetching upstream changes...
  Checking out main...
  Merging upstream/main...
  Pushing changes to origin...
  ✅ Successfully synced my-awesome-fork

Syncing react-project-fork...
  Repository react-project-fork already exists locally.
  Upstream already configured: https://github.com/original/react-project.git
  Upstream default branch: main
  Fetching upstream changes...
  Checking out main...
  Warning: Local changes detected in react-project-fork. Stashing...
  Merging upstream/main...
  Pushing changes to origin...
  ✅ Successfully synced react-project-fork

🎉 Sync completed!
✅ Successfully synced: 21 repositories
⚠️  Workflow-restricted: 2 repositories (updated locally, not pushed)
❌ Failed to sync: 2 repositories
```

### **Workflow Permission Warning**
```
Syncing github-actions-fork...
  Fetching upstream changes...
  Checking out main...
  Merging upstream/main...
  Pushing changes to origin...
  ⚠️  Warning: Cannot push workflow files (missing 'workflow' scope in token)
  📋 Repository github-actions-fork updated locally but not pushed due to workflow restrictions
  💡 To fix: Add 'workflow' scope to your GitHub token at https://github.com/settings/tokens
```

## ⚠️ Important Safety Features

### **Repository Safety**
- **Never pushes to upstream**: Only pushes to your fork (origin)
- **Stashes local changes**: Preserves uncommitted work
- **Validates permissions**: Checks access before making changes
- **Error isolation**: One failed repository doesn't stop others

### **CI/CD File Removal Safety**
- **Pre-Removal Scanning**: Always shows what files will be removed before deletion
- **Source Code Protection**: Never removes `.py`, `.js`, `.java`, `.c`, `.cpp`, `.go`, `.rs`, or any source code files
- **Documentation Preservation**: Preserves README, LICENSE, CHANGELOG, and documentation files
- **Dependencies Safety**: Never touches `package.json`, `requirements.txt`, `Cargo.toml`, `pom.xml`, etc.
- **GitHub Features Safe**: Preserves issue templates, PR templates, security policies, funding files
- **Only CI/CD Targets**: Removes only known CI/CD configuration files from established platforms
- **Detailed Logging**: Shows exactly what files are being removed and their contents
- **User Control**: `--no-remove-ci` flag allows keeping CI files when needed
- **Committed Changes**: All CI removals are properly committed with descriptive messages

### **What Files Are NEVER Removed**
```
✅ SAFE - These files are NEVER touched:
- Source code files (*.py, *.js, *.java, *.c, *.cpp, *.go, *.rs, etc.)
- Documentation (README*, LICENSE*, CHANGELOG*, *.md in root)
- Configuration files (package.json, requirements.txt, Cargo.toml, etc.)
- .gitignore and .gitattributes
- Issue templates (.github/ISSUE_TEMPLATE/)
- PR templates (.github/pull_request_template.md)
- Security policies (.github/SECURITY.md)
- Funding files (.github/FUNDING.yml)
- Any file not explicitly in the CI patterns list
```

### **What Files ARE Removed (CI/CD Only)**
```
🗑️ REMOVED - Only these CI/CD configuration files:
- .github/workflows/ (GitHub Actions workflows only)
- .travis.yml (Travis CI)
- .circleci/ (CircleCI configuration)
- Jenkinsfile, jenkins.yml (Jenkins)
- .gitlab-ci.yml (GitLab CI)
- azure-pipelines.yml, .azure/ (Azure Pipelines)
- appveyor.yml, .appveyor.yml (AppVeyor)
- And 20+ other CI/CD platform configurations
```

### **Data Protection**
- **Backup recommendation**: Consider backing up important local changes
- **Stash management**: Local changes are stashed, not deleted
- **Conflict handling**: Merge conflicts are reported for manual resolution
- **Git history preserved**: All git history remains intact
- **Reversible changes**: CI file removal can be reverted from git history

## 🐛 Troubleshooting

### **Common Issues**

1. **Missing Parent Information**
   ```
   Warning: Fork 'repo-name' has no parent information (disconnected)
   Solution: This fork is disconnected from its parent. Cannot be synced.
   ```

2. **Git Authentication Issues**
   ```
   Git command failed: git push origin main
   Error: Permission denied
   Solution: Ensure GITHUB_TOKEN is set and has 'repo' permissions
   ```

3. **Merge Conflicts**
   ```
   Git command failed: git merge upstream/main
   Error: Automatic merge failed; fix conflicts and then commit
   Solution: Manually resolve conflicts in the repository
   ```

4. **Workflow Permission Issues**
   ```
   refusing to allow a Personal Access Token to create or update workflow
   Solution: Add 'workflow' scope to your GitHub token
   ```

5. **Rate Limit Exceeded**
   ```
   403 Client Error: Forbidden for url: https://api.github.com/user/repos
   Solution: Wait for rate limit reset or reduce API calls
   ```

### **CI Removal Issues**

6. **CI Files Not Being Removed**
   ```
   Output: ✅ No CI/CD configuration files found - repository is clean
   But you know there are CI files
   Solution: Check if files are in subdirectories not covered by patterns.
   Use --verbose for detailed scanning information.
   ```

7. **Permission Denied Removing Files**
   ```
   ❌ Warning: Could not remove .github/workflows/: Permission denied
   Solution: Check file permissions. May need to change file attributes:
   chmod -R 755 .github/workflows/
   ```

8. **CI Removal Disabled Unexpectedly**
   ```
   CI/CD file removal disabled (--no-remove-ci specified)
   But you didn't use --no-remove-ci
   Solution: Check your shell aliases or configuration. The flag might be set automatically.
   ```

9. **Want to Restore Removed CI Files**
   ```
   Issue: Accidentally removed CI files, want them back
   Solution: CI removal creates commits. You can revert them:
   git log --oneline | grep "Remove CI/CD configurations"
   git revert <commit-hash>
   ```

10. **Too Many CI Files Being Removed**
    ```
    Issue: Tool is removing files you want to keep
    Solution: Use --no-remove-ci to disable, then manually remove only unwanted CI files
    Or modify the ci_patterns list if you're comfortable editing the code
    ```

## 🎯 Use Cases

### **Regular Maintenance**
- Keep all forks synchronized with upstream changes
- Ensure you have the latest bug fixes and features
- Maintain fork relevance for potential contributions

### **Development Workflow**
- Sync before starting new feature development
- Get latest changes before submitting pull requests
- Keep local development environment current

### **Repository Management**
- Bulk update multiple forks efficiently
- Identify and handle disconnected forks
- Maintain clean fork portfolio

## 🔗 Git Operations Performed

### **Remote Management**
```bash
# Check for existing upstream
git remote get-url upstream

# Add upstream if missing
git remote add upstream https://github.com/original/repo.git
```

### **Branch Operations**
```bash
# Fetch latest changes
git fetch upstream

# Switch to default branch
git checkout main

# Stash local changes if needed
git stash

# Merge upstream changes
git merge upstream/main
```

### **Authentication Setup (Recommended)**
```bash
# HTTPS via GitHub CLI (recommended)
gh auth login
gh auth setup-git

# or use SSH remotes
ssh -T git@github.com

# Push updates
git push origin main
```

## ⚡ Performance Considerations

### **Processing Time**
- Sequential processing (one repository at a time)
- Network-dependent (GitHub API and git operations)
- Typical: 30-60 seconds per repository

### **Resource Usage**
- Moderate CPU usage for git operations
- Network bandwidth for cloning/fetching
- Disk space for local repository copies

### **Optimization Tips**
- Use fast internet connection for better performance
- Consider using the multi-threaded fork updater for better performance
- Run during off-peak hours to avoid rate limits

## 🔗 Integration

### **With Other Tools**
- **Multi-Threaded Fork Updater**: Higher performance alternative
- **Repository Analyzer**: Analyze forks before/after updates
- **HTML Reporter**: Generate reports including fork status

### **Automation**
- Can be integrated into CI/CD pipelines
- Supports scheduled execution via cron jobs
- Scriptable with custom workflows

## 📝 Notes

- Always ensure you have proper backups of important local changes
- The tool respects GitHub API rate limits and includes delays
- Disconnected forks (orphaned from parent) cannot be synchronized
- Workflow files require special 'workflow' token permissions to update
