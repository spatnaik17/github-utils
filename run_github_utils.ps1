#Requires -Version 5.1
<#
.SYNOPSIS
    GitHub Utilities Runner Script for Windows PowerShell

.DESCRIPTION
    Secure script to run GitHub utilities in an isolated virtual environment.
    Provides the same functionality as the bash script but for Windows.

.PARAMETER Command
    The command to execute (list, run, run-all, setup, clean, help)

.PARAMETER Utility
    The utility to run (when Command is 'run')

.PARAMETER Arguments
    Additional arguments to pass to the utility

.EXAMPLE
    .\run_github_utils.ps1 list

.EXAMPLE
    .\run_github_utils.ps1 run fork_downloader -ReposDir "C:\GitHub\Forked"

.EXAMPLE
    .\run_github_utils.ps1 run org_analyzer -Owner microsoft
#>

[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [ValidateSet('list', 'run', 'run-all', 'setup', 'clean', 'help')]
    [string]$Command = 'help',

    [Parameter(Position = 1)]
    [string]$Utility,

    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$Arguments
)

# Configuration
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvDir = Join-Path $ScriptDir ".venv"
$PythonScript = Join-Path $ScriptDir "github_master.py"
$RequirementsFile = Join-Path $ScriptDir "requirements.txt"

# Color functions for better output
function Write-Info {
    param([string]$Message)
    Write-Host "[INFO] $Message" -ForegroundColor Cyan
}

function Write-Success {
    param([string]$Message)
    Write-Host "[SUCCESS] $Message" -ForegroundColor Green
}

function Write-ErrorMsg {
    param([string]$Message)
    Write-Host "[ERROR] $Message" -ForegroundColor Red
}

function Write-Warning {
    param([string]$Message)
    Write-Host "[WARNING] $Message" -ForegroundColor Yellow
}

function Test-Dependencies {
    Write-Info "Checking system dependencies..."

    # Check Python
    try {
        $pythonVersion = & python --version 2>&1
        if ($LASTEXITCODE -ne 0) {
            Write-ErrorMsg "Python is not installed or not in PATH"
            Write-ErrorMsg "Please install Python 3.7+ from https://python.org"
            return $false
        }
    }
    catch {
        Write-ErrorMsg "Python is not installed or not in PATH"
        Write-ErrorMsg "Please install Python 3.7+ from https://python.org"
        return $false
    }

    # Check pip
    try {
        & python -m pip --version 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) {
            Write-ErrorMsg "pip is not available"
            Write-ErrorMsg "Please ensure pip is installed with Python"
            return $false
        }
    }
    catch {
        Write-ErrorMsg "pip is not available"
        Write-ErrorMsg "Please ensure pip is installed with Python"
        return $false
    }

    # Check git (optional)
    try {
        & git --version 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) {
            Write-Warning "Git is not installed - some features may not work"
            Write-Warning "Install Git from https://git-scm.com for full functionality"
        }
    }
    catch {
        Write-Warning "Git is not installed - some features may not work"
        Write-Warning "Install Git from https://git-scm.com for full functionality"
    }

    Write-Success "System dependencies check completed"
    return $true
}

function Initialize-VirtualEnvironment {
    if (Test-Path $VenvDir) {
        Write-Info "Virtual environment already exists"
    }
    else {
        Write-Info "Creating virtual environment at $VenvDir"
        & python -m venv $VenvDir
        if ($LASTEXITCODE -ne 0) {
            Write-ErrorMsg "Failed to create virtual environment"
            return $false
        }
        Write-Success "Virtual environment created"
    }

    # Activate virtual environment
    $activateScript = Join-Path $VenvDir "Scripts\Activate.ps1"
    if (Test-Path $activateScript) {
        Write-Info "Activating virtual environment"
        & $activateScript
        Write-Success "Virtual environment activated: $VenvDir"
    }
    else {
        Write-ErrorMsg "Virtual environment activation script not found"
        return $false
    }

    # Install/update dependencies
    Write-Info "Installing/updating Python dependencies"

    # Upgrade pip
    & python -m pip install --upgrade pip --quiet
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Failed to upgrade pip, continuing with current version"
    }

    if (Test-Path $RequirementsFile) {
        Write-Info "Installing/updating requirements from $RequirementsFile"
        & python -m pip install -r $RequirementsFile --upgrade --quiet
        if ($LASTEXITCODE -ne 0) {
            Write-ErrorMsg "Failed to install requirements"
            return $false
        }
        Write-Success "Dependencies installed from $RequirementsFile"
    }
    else {
        Write-Warning "Requirements file not found, installing minimal dependencies"
        & python -m pip install PyGithub requests --upgrade --quiet
        if ($LASTEXITCODE -ne 0) {
            Write-ErrorMsg "Failed to install minimal dependencies"
            return $false
        }
    }

    Write-Success "Dependencies validation completed"
    return $true
}

function Test-EnvironmentVariables {
    Write-Info "Validating environment variables"

    $missingVars = @()

    if (-not $env:GITHUB_TOKEN) {
        $missingVars += "GITHUB_TOKEN"
    }

    if (-not $env:GITHUB_USERNAME) {
        $missingVars += "GITHUB_USERNAME"
    }

    if ($missingVars.Count -gt 0) {
        Write-ErrorMsg "Missing required environment variables:"
        foreach ($var in $missingVars) {
            Write-ErrorMsg "  - $var"
        }
        Write-Host ""
        Write-Host "Please set these environment variables:"
        Write-Host "  `$env:GITHUB_TOKEN = 'your_token_here'"
        Write-Host "  `$env:GITHUB_USERNAME = 'your_username_here'"
        Write-Host ""
        Write-Host "To create a GitHub token, visit:"
        Write-Host "  https://github.com/settings/tokens"
        return $false
    }

    Write-Success "Environment variables validated"
    return $true
}

function Invoke-PythonScript {
    param([string[]]$Arguments)

    Write-Info "Running GitHub utilities with arguments: $($Arguments -join ' ')"

    if (-not (Test-Path $PythonScript)) {
        Write-ErrorMsg "Python script not found: $PythonScript"
        return $false
    }

    & python $PythonScript @Arguments
    $exitCode = $LASTEXITCODE

    if ($exitCode -eq 0) {
        Write-Success "GitHub utilities execution completed"
    }
    else {
        Write-ErrorMsg "GitHub utilities execution failed with exit code $exitCode"
    }

    return ($exitCode -eq 0)
}

function Remove-VirtualEnvironment {
    Write-Info "Removing virtual environment at $VenvDir"
    if (Test-Path $VenvDir) {
        Remove-Item -Recurse -Force $VenvDir
        Write-Success "Virtual environment removed"
    }
    else {
        Write-Warning "Virtual environment does not exist"
    }
}

function Show-Help {
    Write-Host @"
GitHub Utilities Runner for Windows PowerShell
==============================================

Usage: .\run_github_utils.ps1 [command] [arguments...]

Commands:
  list                        List available utilities
  <utility>                   Run a specific utility directly
  run-all                     Run all available utilities
  setup                       Setup virtual environment only
  clean                       Remove virtual environment
  help                        Show this help message

Available utilities:
  analyzer                    Analyze all your GitHub repositories
  fork_updater               Update all forked repositories
  fork_updater_multithread   Multi-threaded fork updater
  html_reporter              Generate HTML repository report
  topic_searcher             Search repositories by topic
  contributor_searcher       Search contributors by topic
  org_analyzer               Analyze organization/user repositories
  fork_downloader            Download missing forked repositories
  repo_cloner                Clone all missing repositories
  visibility_updater         Update repository visibility (private/public)
  stars_followers            Analyze starred repositories and followed users
  following_repos            List repositories from users you follow
  list_forks                 List all forked repositories with parent info
  fork_repositories          Fork repositories using GitHub API (single/batch)

Examples:
  .\run_github_utils.ps1 list
  .\run_github_utils.ps1 analyzer
  .\run_github_utils.ps1 fork_updater -repos-dir "C:\Projects\forks"
  .\run_github_utils.ps1 fork_downloader -repos-dir "C:\GitHub\Forked"
  .\run_github_utils.ps1 org_analyzer -owner microsoft
  .\run_github_utils.ps1 repo_cloner -repo-type owned -use-ssh
  .\run_github_utils.ps1 list_forks -html
  .\run_github_utils.ps1 fork_repositories owner/repo
  .\run_github_utils.ps1 fork_repositories forks.json -dry-run
  .\run_github_utils.ps1 run-all

Environment Variables Required:
  GITHUB_TOKEN     - Your GitHub personal access token
  GITHUB_USERNAME  - Your GitHub username

Setting Environment Variables:
  `$env:GITHUB_TOKEN = "your_token_here"
  `$env:GITHUB_USERNAME = "your_username_here"

For more detailed help on specific utilities:
  .\run_github_utils.ps1 <utility> --help
"@
}

# Main execution logic
try {
    switch ($Command) {
        'help' {
            Show-Help
            exit 0
        }

        'clean' {
            Remove-VirtualEnvironment
            exit 0
        }

        'setup' {
            if (-not (Test-Dependencies)) { exit 1 }
            if (-not (Initialize-VirtualEnvironment)) { exit 1 }
            exit 0
        }

        default {
            Write-Info "Starting GitHub Utilities Runner"

            if (-not (Test-Dependencies)) { exit 1 }
            if (-not (Initialize-VirtualEnvironment)) { exit 1 }
            if (-not (Test-EnvironmentVariables)) { exit 1 }

            # Build arguments array
            $scriptArgs = @($Command)
            if ($Utility) { $scriptArgs += $Utility }
            if ($Arguments) { $scriptArgs += $Arguments }

            if (-not (Invoke-PythonScript $scriptArgs)) { exit 1 }
        }
    }
}
finally {
    # Deactivate virtual environment if it was activated
    if ($env:VIRTUAL_ENV) {
        Write-Info "Deactivating virtual environment"
        deactivate 2>$null
    }
}