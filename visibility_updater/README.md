# Repository Visibility Updater

## 🔒 Overview

The Repository Visibility Updater provides powerful bulk management of repository visibility settings, allowing you to easily switch repositories between public and private status with comprehensive filtering options and safety features.

## 🎯 Purpose

- **Bulk Visibility Management**: Update multiple repository visibility settings efficiently
- **Selective Updates**: Filter repositories by type, name patterns, or other criteria
- **Privacy Control**: Manage your repository privacy settings systematically
- **Portfolio Management**: Organize your repository portfolio visibility

## ✨ Features

### **Flexible Repository Selection**
- **Repository Type Filtering**: Target owned repositories, forks, or both
- **Pattern Matching**: Use name patterns to select specific repositories
- **Interactive Selection**: Choose repositories interactively from a list
- **Dry Run Mode**: Preview changes before applying them

### **Comprehensive Visibility Options**
- **Make Public**: Convert private repositories to public
- **Make Private**: Convert public repositories to private
- **Batch Operations**: Process multiple repositories in a single operation
- **Status Reporting**: Detailed reporting of changes made

### **Safety Features**
- **Confirmation Prompts**: Interactive confirmation before making changes
- **Backup Recommendations**: Guidance on backing up important repositories
- **Error Handling**: Robust error handling with detailed error messages
- **Rollback Information**: Clear information about reversing changes

### **Advanced Filtering**
- **Repository Age**: Filter by repository creation or modification date
- **Repository Size**: Filter by repository size or activity level
- **Language Filtering**: Target repositories by programming language
- **Topic Filtering**: Select repositories by associated topics

## 🚀 Usage

### **Via Shell Script (Recommended)**
```bash
# Make all owned repositories public
./run_github_utils.sh run visibility_updater --visibility public --type owned

# Make specific repositories private
./run_github_utils.sh run visibility_updater --visibility private --pattern "personal-*"

# Interactive mode - choose repositories manually
./run_github_utils.sh run visibility_updater --interactive

# Dry run - preview changes without applying
./run_github_utils.sh run visibility_updater --visibility public --dry-run

# Update forked repositories only
./run_github_utils.sh run visibility_updater --visibility private --type forks
```

### **Via Master Script**
```bash
# Basic visibility update
python github_master.py run visibility_updater --visibility public --type owned

# Advanced filtering
python github_master.py run visibility_updater --visibility private --pattern "test-*" --dry-run
```

### **Direct Execution**
```bash
# Standalone execution
python visibility_updater/github_visibility_updater.py --visibility public --type owned

# Full configuration
python visibility_updater/github_visibility_updater.py --visibility private --pattern "personal-*" --confirm
```

## 📋 Prerequisites

### **Environment Variables**
```bash
export GITHUB_TOKEN="ghp_your_github_token_here"
export GITHUB_USERNAME="your_github_username"
```

### **Dependencies**
- Python 3.7+
- PyGithub library
- requests library
- Valid GitHub personal access token

### **Token Requirements**
Your GitHub token needs the following permissions:
- `repo` - Full repository access (required for visibility changes)
- `admin:repo_hook` - Repository webhook management (if applicable)

## 🔧 Configuration

### **Command Line Options**
```bash
Usage: github_visibility_updater.py [options]

Required:
  --visibility SETTING    Target visibility: public or private

Options:
  --type TYPE            Repository type: owned, forks, all (default: owned)
  --pattern PATTERN      Name pattern to match (supports wildcards)
  --language LANG        Filter by programming language
  --topic TOPIC          Filter by repository topic
  --interactive          Interactive repository selection
  --dry-run              Preview changes without applying them
  --confirm              Skip confirmation prompts (use with caution)
  --exclude PATTERN      Exclude repositories matching pattern
  -h, --help             Show help message
```

### **Visibility Options**
- **`public`**: Make repositories publicly visible to everyone
- **`private`**: Make repositories private (visible only to you and collaborators)

### **Repository Types**
- **`owned`**: Repositories you own (default)
- **`forks`**: Repositories you've forked from others
- **`all`**: Both owned and forked repositories

### **Pattern Matching**
Supports Unix-style wildcards:
- `*` - Matches any characters
- `?` - Matches single character
- `[abc]` - Matches any character in brackets
- `test-*` - Matches repositories starting with "test-"
- `*-backup` - Matches repositories ending with "-backup"

## 🔄 Operation Modes

### **Standard Mode**
```bash
# Update specific repositories with confirmation
./run_github_utils.sh run visibility_updater --visibility private --pattern "personal-*"

Output:
Found 5 repositories matching pattern 'personal-*':
1. personal-notes (currently public)
2. personal-scripts (currently public)
3. personal-config (currently private) - no change needed
4. personal-diary (currently public)
5. personal-backup (currently public)

This will make 4 repositories private.
Are you sure? (y/N): y

Processing repositories...
✅ personal-notes: public → private
✅ personal-scripts: public → private
⏭️  personal-config: already private
✅ personal-diary: public → private
✅ personal-backup: public → private

Summary: 4 repositories updated, 1 skipped
```

### **Interactive Mode**
```bash
# Choose repositories manually
./run_github_utils.sh run visibility_updater --interactive

Output:
Select repositories to update:
[1] ☐ awesome-project (public)
[2] ☐ personal-notes (public)
[3] ☐ test-repository (private)
[4] ☐ my-fork (public, fork)
[5] ☐ experimental-code (public)

Enter numbers separated by commas (e.g., 1,3,5): 2,5
Selected 2 repositories.

Choose target visibility:
[1] Make public
[2] Make private
Enter choice (1-2): 2

Confirm: Make 2 repositories private? (y/N): y
```

### **Dry Run Mode**
```bash
# Preview changes without applying
./run_github_utils.sh run visibility_updater --visibility public --type owned --dry-run

Output:
DRY RUN MODE - No changes will be made

Found 12 owned repositories:
✅ Changes needed for 8 repositories:
   - private-project-1: private → public
   - private-project-2: private → public
   - personal-notes: private → public
   [... more repositories ...]

⏭️  No changes needed for 4 repositories:
   - public-project-1: already public
   - public-project-2: already public
   [... more repositories ...]

Summary: 8 repositories would be updated, 4 would be skipped
Run without --dry-run to apply changes.
```

## 📊 Detailed Output Examples

### **Successful Batch Update**
```
🔒 Repository Visibility Updater
================================

Configuration:
- Target visibility: private
- Repository type: owned
- Pattern filter: personal-*
- Total repositories found: 5

Repository Analysis:
===================
✅ Repositories requiring updates: 4
⏭️  Repositories already correct: 1

Repositories to update:
1. personal-notes (public → private)
2. personal-scripts (public → private)
3. personal-diary (public → private)
4. personal-backup (public → private)

Repositories already correct:
1. personal-config (already private)

⚠️  This action will change repository visibility for 4 repositories.
⚠️  Private repositories are only visible to you and collaborators.
⚠️  Public repositories are visible to everyone on GitHub.

Are you sure you want to continue? (y/N): y

Processing Updates:
==================
[1/4] Updating personal-notes...
✅ Successfully changed personal-notes: public → private

[2/4] Updating personal-scripts...
✅ Successfully changed personal-scripts: public → private

[3/4] Updating personal-diary...
✅ Successfully changed personal-diary: public → private

[4/4] Updating personal-backup...
✅ Successfully changed personal-backup: public → private

🎉 Update Summary:
=================
✅ Successfully updated: 4 repositories
⏭️  Skipped (no change needed): 1 repository
❌ Failed updates: 0 repositories

All repository visibility updates completed successfully!
```

### **Error Handling Example**
```
Processing Updates:
==================
[1/3] Updating private-project...
✅ Successfully changed private-project: private → public

[2/3] Updating restricted-repo...
❌ Failed to update restricted-repo:
   Error: Repository has branch protection rules that prevent visibility changes
   Solution: Remove branch protection rules first, then retry

[3/3] Updating old-project...
❌ Failed to update old-project:
   Error: Insufficient permissions
   Solution: Ensure your token has 'repo' scope permissions

🎉 Update Summary:
=================
✅ Successfully updated: 1 repository
⏭️  Skipped (no change needed): 0 repositories
❌ Failed updates: 2 repositories

Some updates failed. Check error messages above for solutions.
```

## ⚠️ Important Considerations

### **Visibility Change Implications**

#### **Making Repositories Public**
- **Exposure**: Code becomes visible to everyone on the internet
- **Search Indexing**: Repositories may appear in search engines
- **Forks**: Others can fork and contribute to your repositories
- **Issues/PRs**: Anyone can open issues and pull requests
- **Notifications**: You may receive more notifications

#### **Making Repositories Private**
- **Access Restriction**: Only you and collaborators can access
- **Collaboration**: Need to explicitly invite collaborators
- **Forks**: Existing forks remain but become disconnected
- **GitHub Pages**: Public GitHub Pages sites will become inaccessible
- **API Access**: Some integrations may lose access

### **Safety Recommendations**

1. **Backup Important Data**: Ensure important repositories are backed up
2. **Review Dependencies**: Check if other projects depend on your public repositories
3. **Check Integrations**: Verify external integrations won't break
4. **Notify Collaborators**: Inform team members of visibility changes
5. **Use Dry Run**: Always test with `--dry-run` first

## 🔍 Advanced Filtering Examples

### **Language-Based Filtering**
```bash
# Make all Python repositories private
./run_github_utils.sh run visibility_updater --visibility private --language python

# Make all JavaScript projects public
./run_github_utils.sh run visibility_updater --visibility public --language javascript
```

### **Topic-Based Filtering**
```bash
# Make all tutorial repositories public
./run_github_utils.sh run visibility_updater --visibility public --topic tutorial

# Make all personal projects private
./run_github_utils.sh run visibility_updater --visibility private --topic personal
```

### **Complex Pattern Matching**
```bash
# Make test repositories private
./run_github_utils.sh run visibility_updater --visibility private --pattern "test-*"

# Make backup repositories private, exclude important ones
./run_github_utils.sh run visibility_updater --visibility private --pattern "*-backup" --exclude "important-*"

# Interactive selection for archived projects
./run_github_utils.sh run visibility_updater --pattern "*-archived" --interactive
```

## 🐛 Troubleshooting

### **Common Issues**

1. **Permission Denied**
   ```
   Error: 403 Forbidden - Repository visibility cannot be changed
   Solution: Ensure token has 'repo' scope, check repository settings
   ```

2. **Branch Protection Rules**
   ```
   Error: Repository has branch protection rules preventing changes
   Solution: Temporarily disable branch protection, update visibility, re-enable
   ```

3. **Organization Restrictions**
   ```
   Error: Organization policy prevents visibility changes
   Solution: Contact organization admin or use personal repositories
   ```

4. **Repository Not Found**
   ```
   Error: 404 Not Found
   Solution: Check repository name, ensure you have access rights
   ```

## 💡 Use Cases

### **Privacy Management**
```bash
# Make all personal projects private
./run_github_utils.sh run visibility_updater --visibility private --pattern "personal-*"

# Make all experimental code private
./run_github_utils.sh run visibility_updater --visibility private --topic experimental
```

### **Open Source Preparation**
```bash
# Make selected projects public for open source release
./run_github_utils.sh run visibility_updater --visibility public --interactive

# Make documentation repositories public
./run_github_utils.sh run visibility_updater --visibility public --topic documentation
```

### **Repository Cleanup**
```bash
# Make test repositories private
./run_github_utils.sh run visibility_updater --visibility private --pattern "*test*"

# Make archived projects private
./run_github_utils.sh run visibility_updater --visibility private --pattern "*-archived"
```

### **Portfolio Management**
```bash
# Make showcase projects public
./run_github_utils.sh run visibility_updater --visibility public --topic showcase

# Make work-in-progress projects private
./run_github_utils.sh run visibility_updater --visibility private --topic wip
```

## 🔗 Integration

### **With Other Tools**
- **Repository Analyzer**: Analyze repository portfolio before visibility changes
- **HTML Reporter**: Generate reports showing visibility distribution
- **Fork Updater**: Coordinate with repository synchronization workflows

### **Automation Integration**
- **CI/CD Pipelines**: Automate visibility changes based on development lifecycle
- **Scheduled Jobs**: Regular privacy audits and updates
- **Git Hooks**: Trigger visibility changes based on repository events

## 📝 Best Practices

### **Planning Changes**
1. **Use Dry Run**: Always preview changes with `--dry-run`
2. **Start Small**: Test with a few repositories before bulk changes
3. **Document Changes**: Keep records of visibility changes
4. **Communicate**: Inform collaborators of planned changes

### **Security Considerations**
1. **Review Content**: Ensure no sensitive data in repositories going public
2. **Check Dependencies**: Verify no hardcoded secrets or credentials
3. **License Compliance**: Ensure proper licensing for public repositories
4. **Access Control**: Review collaborator access after visibility changes

### **Maintenance**
1. **Regular Audits**: Periodically review repository visibility settings
2. **Cleanup Unused**: Remove or archive unused repositories
3. **Monitor Activity**: Track access and activity on public repositories
4. **Update Documentation**: Keep repository documentation current

## 🌟 Pro Tips

- **Combine Filters**: Use multiple filters for precise repository selection
- **Batch Similar Changes**: Group related repositories for bulk updates
- **Monitor Impact**: Watch for changes in repository activity after visibility updates
- **Use Interactive Mode**: For complex selections, interactive mode provides better control
- **Keep Backups**: Always maintain backups of important repositories
- **Document Rationale**: Keep notes on why specific repositories have certain visibility settings