@echo off
REM GitHub Utilities Windows Installation Script
REM Automated setup for Windows environments

setlocal enabledelayedexpansion

echo ========================================
echo GitHub Utilities Windows Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo.
    echo Please install Python 3.7+ from https://python.org
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

echo [INFO] Python found
python --version

REM Check if Git is installed
git --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Git is not installed
    echo Some features may not work without Git
    echo Download from: https://git-scm.com
    echo.
) else (
    echo [INFO] Git found
    git --version
)

echo.
echo [INFO] Setting up GitHub Utilities...

REM Create virtual environment
if exist ".venv" (
    echo [INFO] Virtual environment already exists, removing old one...
    rmdir /s /q ".venv"
)

echo [INFO] Creating virtual environment...
python -m venv .venv
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)

echo [INFO] Activating virtual environment...
call .venv\Scripts\activate.bat

echo [INFO] Upgrading pip...
python -m pip install --upgrade pip

echo [INFO] Installing requirements...
if exist "requirements.txt" (
    python -m pip install -r requirements.txt
) else (
    echo [WARNING] requirements.txt not found, installing minimal dependencies
    python -m pip install PyGithub requests rich click pyyaml
)

echo.
echo [SUCCESS] Setup completed successfully!
echo.
echo Next steps:
echo 1. Set your GitHub credentials:
echo    set GITHUB_TOKEN=your_token_here
echo    set GITHUB_USERNAME=your_username_here
echo.
echo 2. Or add them to your environment variables permanently:
echo    - Search for "Environment Variables" in Windows Start menu
echo    - Add GITHUB_TOKEN and GITHUB_USERNAME as user variables
echo.
echo 3. Run the utilities:
echo    run_github_utils.bat list
echo    run_github_utils.bat run fork_downloader --repos-dir "C:\Your\Forks"
echo.
echo To create a GitHub token, visit: https://github.com/settings/tokens
echo.
pause