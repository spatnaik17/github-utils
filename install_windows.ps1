#Requires -Version 5.1
<#
.SYNOPSIS
    GitHub Utilities Windows Installation Script

.DESCRIPTION
    Automated setup for Windows PowerShell environments.
    Sets up virtual environment and installs all dependencies.

.EXAMPLE
    .\install_windows.ps1
#>

[CmdletBinding()]
param()

# Color functions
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

Write-Host "========================================" -ForegroundColor Blue
Write-Host "GitHub Utilities Windows Setup" -ForegroundColor Blue
Write-Host "========================================" -ForegroundColor Blue
Write-Host ""

# Check PowerShell execution policy
$executionPolicy = Get-ExecutionPolicy
if ($executionPolicy -eq 'Restricted') {
    Write-Warning "PowerShell execution policy is Restricted"
    Write-Host "To use PowerShell scripts, run this command as Administrator:"
    Write-Host "Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope LocalMachine"
    Write-Host ""
}

# Check Python
try {
    $pythonVersion = & python --version 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-ErrorMsg "Python is not installed or not in PATH"
        Write-Host ""
        Write-Host "Please install Python 3.7+ from https://python.org"
        Write-Host "Make sure to check 'Add Python to PATH' during installation"
        Read-Host "Press Enter to exit"
        exit 1
    }
    Write-Info "Python found"
    Write-Host "  $pythonVersion" -ForegroundColor Gray
}
catch {
    Write-ErrorMsg "Python is not installed or not in PATH"
    Write-Host ""
    Write-Host "Please install Python 3.7+ from https://python.org"
    Write-Host "Make sure to check 'Add Python to PATH' during installation"
    Read-Host "Press Enter to exit"
    exit 1
}

# Check Git
try {
    $gitVersion = & git --version 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Git is not installed"
        Write-Host "Some features may not work without Git"
        Write-Host "Download from: https://git-scm.com"
    }
    else {
        Write-Info "Git found"
        Write-Host "  $gitVersion" -ForegroundColor Gray
    }
}
catch {
    Write-Warning "Git is not installed"
    Write-Host "Some features may not work without Git"
    Write-Host "Download from: https://git-scm.com"
}

Write-Host ""
Write-Info "Setting up GitHub Utilities..."

# Remove existing virtual environment
if (Test-Path ".venv") {
    Write-Info "Virtual environment already exists, removing old one..."
    Remove-Item -Recurse -Force ".venv"
}

# Create virtual environment
Write-Info "Creating virtual environment..."
& python -m venv .venv
if ($LASTEXITCODE -ne 0) {
    Write-ErrorMsg "Failed to create virtual environment"
    Read-Host "Press Enter to exit"
    exit 1
}

# Activate virtual environment
Write-Info "Activating virtual environment..."
$activateScript = ".\.venv\Scripts\Activate.ps1"
if (Test-Path $activateScript) {
    & $activateScript
}
else {
    Write-ErrorMsg "Failed to find activation script"
    Read-Host "Press Enter to exit"
    exit 1
}

# Upgrade pip
Write-Info "Upgrading pip..."
& python -m pip install --upgrade pip --quiet

# Install requirements
Write-Info "Installing requirements..."
if (Test-Path "requirements.txt") {
    & python -m pip install -r requirements.txt --quiet
    if ($LASTEXITCODE -ne 0) {
        Write-ErrorMsg "Failed to install requirements"
        Read-Host "Press Enter to exit"
        exit 1
    }
}
else {
    Write-Warning "requirements.txt not found, installing minimal dependencies"
    & python -m pip install PyGithub requests rich click pyyaml --quiet
    if ($LASTEXITCODE -ne 0) {
        Write-ErrorMsg "Failed to install minimal dependencies"
        Read-Host "Press Enter to exit"
        exit 1
    }
}

Write-Host ""
Write-Success "Setup completed successfully!"
Write-Host ""

Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Set your GitHub credentials:" -ForegroundColor White
Write-Host "   `$env:GITHUB_TOKEN = 'your_token_here'" -ForegroundColor Gray
Write-Host "   `$env:GITHUB_USERNAME = 'your_username_here'" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Or add them to your environment variables permanently:" -ForegroundColor White
Write-Host "   - Search for 'Environment Variables' in Windows Start menu" -ForegroundColor Gray
Write-Host "   - Add GITHUB_TOKEN and GITHUB_USERNAME as user variables" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Run the utilities:" -ForegroundColor White
Write-Host "   .\run_github_utils.ps1 list" -ForegroundColor Gray
Write-Host "   .\run_github_utils.ps1 run fork_downloader -repos-dir 'C:\Your\Forks'" -ForegroundColor Gray
Write-Host ""
Write-Host "To create a GitHub token, visit: https://github.com/settings/tokens" -ForegroundColor Cyan
Write-Host ""

Read-Host "Press Enter to exit"