@echo off
REM GitHub Utilities Runner Script for Windows
REM Secure script to run GitHub utilities in an isolated virtual environment
REM Usage: run_github_utils.bat [command] [arguments...]

setlocal enabledelayedexpansion

REM Color codes for Windows
set "COLOR_BLUE=[94m"
set "COLOR_GREEN=[92m"
set "COLOR_RED=[91m"
set "COLOR_YELLOW=[93m"
set "COLOR_RESET=[0m"

REM Configuration
set "SCRIPT_DIR=%~dp0"
set "VENV_DIR=%SCRIPT_DIR%.venv"
set "PYTHON_SCRIPT=%SCRIPT_DIR%github_master.py"
set "REQUIREMENTS_FILE=%SCRIPT_DIR%requirements.txt"

REM Function to print colored messages
goto :main

:print_info
echo %COLOR_BLUE%[INFO]%COLOR_RESET% %~1
goto :eof

:print_success
echo %COLOR_GREEN%[SUCCESS]%COLOR_RESET% %~1
goto :eof

:print_error
echo %COLOR_RED%[ERROR]%COLOR_RESET% %~1
goto :eof

:print_warning
echo %COLOR_YELLOW%[WARNING]%COLOR_RESET% %~1
goto :eof

:check_dependencies
call :print_info "Checking system dependencies..."

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    call :print_error "Python is not installed or not in PATH"
    call :print_error "Please install Python 3.7+ from https://python.org"
    exit /b 1
)

REM Check if pip is available
python -m pip --version >nul 2>&1
if errorlevel 1 (
    call :print_error "pip is not available"
    call :print_error "Please ensure pip is installed with Python"
    exit /b 1
)

REM Check if git is available (optional but recommended)
git --version >nul 2>&1
if errorlevel 1 (
    call :print_warning "Git is not installed - some features may not work"
    call :print_warning "Install Git from https://git-scm.com for full functionality"
)

call :print_success "System dependencies check completed"
goto :eof

:setup_venv
if exist "%VENV_DIR%" (
    call :print_info "Virtual environment already exists"
    goto :validate_venv
)

call :print_info "Creating virtual environment at %VENV_DIR%"
python -m venv "%VENV_DIR%"
if errorlevel 1 (
    call :print_error "Failed to create virtual environment"
    exit /b 1
)
call :print_success "Virtual environment created"

:validate_venv
call :print_info "Activating virtual environment"
if exist "%VENV_DIR%\Scripts\activate.bat" (
    call "%VENV_DIR%\Scripts\activate.bat"
    call :print_success "Virtual environment activated: %VENV_DIR%"
) else (
    call :print_error "Virtual environment activation script not found"
    exit /b 1
)

REM Install/update dependencies
call :print_info "Installing/updating Python dependencies"

REM Upgrade pip first
python -m pip install --upgrade pip --quiet
if errorlevel 1 (
    call :print_warning "Failed to upgrade pip, continuing with current version"
)

if exist "%REQUIREMENTS_FILE%" (
    call :print_info "Installing/updating requirements from %REQUIREMENTS_FILE%"
    python -m pip install -r "%REQUIREMENTS_FILE%" --upgrade --quiet
    if errorlevel 1 (
        call :print_error "Failed to install requirements"
        exit /b 1
    )
    call :print_success "Dependencies installed from %REQUIREMENTS_FILE%"
) else (
    call :print_warning "Requirements file not found, installing minimal dependencies"
    python -m pip install PyGithub requests --upgrade --quiet
    if errorlevel 1 (
        call :print_error "Failed to install minimal dependencies"
        exit /b 1
    )
)

call :print_success "Dependencies validation completed"
goto :eof

:validate_environment
call :print_info "Validating environment variables"

if "%GITHUB_TOKEN%"=="" (
    set "missing_vars=GITHUB_TOKEN"
)

if "%GITHUB_USERNAME%"=="" (
    if defined missing_vars (
        set "missing_vars=%missing_vars%, GITHUB_USERNAME"
    ) else (
        set "missing_vars=GITHUB_USERNAME"
    )
)

if defined missing_vars (
    call :print_error "Missing required environment variables:"
    if "%GITHUB_TOKEN%"=="" call :print_error "  - GITHUB_TOKEN"
    if "%GITHUB_USERNAME%"=="" call :print_error "  - GITHUB_USERNAME"
    echo.
    echo Please set these environment variables:
    echo   set GITHUB_TOKEN=your_token_here
    echo   set GITHUB_USERNAME=your_username_here
    echo.
    echo To create a GitHub token, visit:
    echo   https://github.com/settings/tokens
    exit /b 1
)

call :print_success "Environment variables validated"
goto :eof

:run_python_script
call :print_info "Running GitHub utilities with arguments: %*"

if not exist "%PYTHON_SCRIPT%" (
    call :print_error "Python script not found: %PYTHON_SCRIPT%"
    exit /b 1
)

python "%PYTHON_SCRIPT%" %*
set "exit_code=%errorlevel%"

if %exit_code% equ 0 (
    call :print_success "GitHub utilities execution completed"
) else (
    call :print_error "GitHub utilities execution failed with exit code %exit_code%"
)

exit /b %exit_code%

:clean_venv
call :print_info "Removing virtual environment at %VENV_DIR%"
if exist "%VENV_DIR%" (
    rmdir /s /q "%VENV_DIR%"
    call :print_success "Virtual environment removed"
) else (
    call :print_warning "Virtual environment does not exist"
)
goto :eof

:show_help
echo GitHub Utilities Runner for Windows
echo ===================================
echo.
echo Usage: run_github_utils.bat [command] [arguments...]
echo.
echo Commands:
echo   list                        List available utilities
echo   ^<utility^>                   Run a specific utility directly
echo   run-all                     Run all available utilities
echo   setup                       Setup virtual environment only
echo   clean                       Remove virtual environment
echo   help                        Show this help message
echo.
echo Available utilities:
echo   analyzer                    Analyze all your GitHub repositories
echo   fork_updater               Update all forked repositories
echo   fork_updater_multithread   Multi-threaded fork updater
echo   html_reporter              Generate HTML repository report
echo   topic_searcher             Search repositories by topic
echo   contributor_searcher       Search contributors by topic
echo   org_analyzer               Analyze organization/user repositories
echo   fork_downloader            Download missing forked repositories
echo   repo_cloner                Clone all missing repositories
echo   visibility_updater         Update repository visibility (private/public)
echo   stars_followers            Analyze starred repositories and followed users
echo   following_repos            List repositories from users you follow
echo   list_forks                 List all forked repositories with parent info
echo   fork_repositories          Fork repositories using GitHub API (single/batch)
echo.
echo Examples:
echo   run_github_utils.bat list
echo   run_github_utils.bat analyzer
echo   run_github_utils.bat fork_updater --repos-dir C:\Projects\forks
echo   run_github_utils.bat fork_downloader --repos-dir C:\GitHub\Forked
echo   run_github_utils.bat org_analyzer --owner microsoft
echo   run_github_utils.bat repo_cloner --repo-type owned --use-ssh
echo   run_github_utils.bat list_forks --html
echo   run_github_utils.bat fork_repositories owner/repo
echo   run_github_utils.bat fork_repositories forks.json --dry-run
echo   run_github_utils.bat run-all
echo.
echo Environment Variables Required:
echo   GITHUB_TOKEN     - Your GitHub personal access token
echo   GITHUB_USERNAME  - Your GitHub username
echo.
echo For more detailed help on specific utilities:
echo   run_github_utils.bat ^<utility^> --help
goto :eof

:main
REM Parse command line arguments
if "%~1"=="" goto :show_help
if "%~1"=="help" goto :show_help
if "%~1"=="-h" goto :show_help
if "%~1"=="--help" goto :show_help

if "%~1"=="clean" (
    call :clean_venv
    goto :end
)

if "%~1"=="setup" (
    call :check_dependencies
    if errorlevel 1 goto :end
    call :setup_venv
    goto :end
)

REM For all other commands, ensure environment is ready
call :print_info "Starting GitHub Utilities Runner"
call :check_dependencies
if errorlevel 1 goto :end

call :setup_venv
if errorlevel 1 goto :end

call :validate_environment
if errorlevel 1 goto :end

call :run_python_script %*

:end
REM Deactivate virtual environment if it was activated
if defined VIRTUAL_ENV (
    call :print_info "Deactivating virtual environment"
    deactivate 2>nul
)

exit /b %errorlevel%