#!/usr/bin/env bash

# GitHub Utilities Runner Script
# Secure script to run GitHub utilities in an isolated virtual environment
# Usage: ./run_github_utils.sh [command] [arguments...]

set -euo pipefail  # Exit on error, undefined vars, pipe failures

# Fix for Windows/WSL compatibility - remove any carriage returns
# Check for WSL or Windows environment
if [[ "$(uname -s)" == *"CYGWIN"* ]] || [[ "$(uname -s)" == *"MINGW"* ]] || [[ -n "${WSL_DISTRO_NAME:-}" ]] || [[ "$(uname -r)" == *"microsoft"* ]] || [[ "$(uname -r)" == *"Microsoft"* ]]; then
    # Running in Windows/WSL environment - fix line endings
    if command -v dos2unix &> /dev/null; then
        dos2unix "$0" 2>/dev/null || true
    else
        # Fallback: remove carriage returns using sed (more aggressive)
        sed -i $'s/\r$//' "$0" 2>/dev/null || true
        # Also fix Python files in the same directory
        find "$(dirname "$0")" -name "*.py" -exec sed -i $'s/\r$//' {} \; 2>/dev/null || true
    fi
fi

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${SCRIPT_DIR}/.venv"
PYTHON_SCRIPT="${SCRIPT_DIR}/github_master.py"
REQUIREMENTS_FILE="${SCRIPT_DIR}/requirements.txt"
PYTHON_VERSION="python3"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if required commands are available
check_dependencies() {
    log_info "Checking system dependencies..."

    # Check Python
    if ! command -v $PYTHON_VERSION &> /dev/null; then
        log_error "Python 3 is not installed or not in PATH"
        exit 1
    fi

    # Check if python3-venv is available (required for creating virtual environments)
    if ! $PYTHON_VERSION -c "import venv" &> /dev/null; then
        log_error "Python venv module is not available. Please install python3-venv:"
        echo "  Ubuntu/Debian: sudo apt install python3-venv"
        echo "  CentOS/RHEL: sudo yum install python3-venv"
        echo "  Or: pip install virtualenv"
        exit 1
    fi

    # Check git
    if ! command -v git &> /dev/null; then
        log_warning "git is not installed - some utilities may not work"
    fi

    log_success "System dependencies check completed"
}

# Create virtual environment if it doesn't exist
setup_virtual_environment() {
    if [[ ! -d "$VENV_DIR" ]]; then
        log_info "Creating virtual environment at $VENV_DIR"

        # Create virtual environment
        if ! $PYTHON_VERSION -m venv "$VENV_DIR"; then
            log_error "Failed to create virtual environment"
            log_info "Trying alternative method with --without-pip..."
            if $PYTHON_VERSION -m venv --without-pip "$VENV_DIR"; then
                log_warning "Virtual environment created without pip, will install it manually"
                # Download and install pip manually
                curl -sS https://bootstrap.pypa.io/get-pip.py | "$VENV_DIR/bin/python"
            else
                log_error "Failed to create virtual environment. Please ensure python3-venv is installed"
                exit 1
            fi
        fi

        log_success "Virtual environment created"
    else
        log_info "Virtual environment already exists"

        # Validate existing virtual environment
        if [[ ! -f "$VENV_DIR/bin/activate" ]]; then
            log_warning "Existing virtual environment appears corrupted (no activate script)"
            log_info "Removing and recreating virtual environment..."
            rm -rf "$VENV_DIR"
            setup_virtual_environment
            return
        fi

        # Test if existing virtual environment works
        if ! source "$VENV_DIR/bin/activate" 2>/dev/null; then
            log_warning "Existing virtual environment cannot be activated"
            log_info "Removing and recreating virtual environment..."
            rm -rf "$VENV_DIR"
            setup_virtual_environment
            return
        fi

        # Test if Python works in the virtual environment
        if ! "$VENV_DIR/bin/python" -c "import sys; print(sys.version)" &>/dev/null; then
            log_warning "Python in existing virtual environment is not functional"
            log_info "Removing and recreating virtual environment..."
            rm -rf "$VENV_DIR"
            setup_virtual_environment
            return
        fi

        # Deactivate for now, will be properly activated later
        deactivate 2>/dev/null || true

        log_success "Existing virtual environment validated and ready to use"
    fi
}

# Activate virtual environment
activate_virtual_environment() {
    log_info "Activating virtual environment"

    # Check if activation script exists
    if [[ ! -f "$VENV_DIR/bin/activate" ]]; then
        log_error "Virtual environment activation script not found"
        log_error "Try removing $VENV_DIR and running again"
        exit 1
    fi

    # Source the activation script
    source "$VENV_DIR/bin/activate"

    # Verify we're in the virtual environment
    if [[ "$VIRTUAL_ENV" != "$VENV_DIR" ]]; then
        log_error "Failed to activate virtual environment"
        exit 1
    fi

    log_success "Virtual environment activated: $VIRTUAL_ENV"
}

# Install or update dependencies
install_dependencies() {
    log_info "Installing/updating Python dependencies"

    # Verify we're in virtual environment
    if [[ -z "${VIRTUAL_ENV:-}" ]]; then
        log_error "Virtual environment not activated"
        exit 1
    fi

    # Ensure pip is available in virtual environment
    if ! python -m pip --version &> /dev/null; then
        log_warning "pip not available in virtual environment, installing..."
        curl -sS https://bootstrap.pypa.io/get-pip.py | python
    fi

    # Upgrade pip first
    python -m pip install --upgrade pip

    # Check if dependencies are already installed (for existing venv)
    local needs_install=false
    if [[ -f "$REQUIREMENTS_FILE" ]]; then
        # Check if all requirements are satisfied
        if ! python -m pip check &>/dev/null; then
            needs_install=true
        fi

        # Try installing/upgrading requirements
        if $needs_install || ! python -c "import github, requests" &>/dev/null; then
            log_info "Installing/updating requirements from $REQUIREMENTS_FILE"
            python -m pip install -r "$REQUIREMENTS_FILE"
            log_success "Dependencies installed from $REQUIREMENTS_FILE"
        else
            log_info "All requirements already satisfied"
        fi
    else
        # Check for basic dependencies
        if ! python -c "import github, requests" &>/dev/null; then
            log_info "Installing basic dependencies"
            python -m pip install PyGithub requests
            log_warning "requirements.txt not found, installed basic dependencies"
        else
            log_info "Basic dependencies already available"
        fi
    fi

    log_success "Dependencies validation completed"
}

# Validate environment variables
validate_environment() {
    log_info "Validating environment variables"

    local missing_vars=()

    if [[ -z "${GITHUB_TOKEN:-}" ]]; then
        missing_vars+=("GITHUB_TOKEN")
    fi

    if [[ -z "${GITHUB_USERNAME:-}" ]]; then
        missing_vars+=("GITHUB_USERNAME")
    fi

    if [[ ${#missing_vars[@]} -gt 0 ]]; then
        log_error "Missing required environment variables:"
        for var in "${missing_vars[@]}"; do
            echo "  - $var"
        done
        echo ""
        echo "Please set these environment variables:"
        echo "  export GITHUB_TOKEN='your_token_here'"
        echo "  export GITHUB_USERNAME='your_username_here'"
        echo ""
        echo "To create a GitHub token, visit:"
        echo "  https://github.com/settings/tokens"
        exit 1
    fi

    log_success "Environment variables validated"
}

# Run the Python script with arguments
run_github_utilities() {
    log_info "Running GitHub utilities with arguments: $*"

    # Check if Python script exists
    if [[ ! -f "$PYTHON_SCRIPT" ]]; then
        log_error "GitHub utilities script not found: $PYTHON_SCRIPT"
        exit 1
    fi

    # Make sure the script is executable
    chmod +x "$PYTHON_SCRIPT"

    # Run the Python script with all passed arguments
    python "$PYTHON_SCRIPT" "$@"
}

# Clean up function
cleanup() {
    if [[ -n "${VIRTUAL_ENV:-}" ]]; then
        log_info "Deactivating virtual environment"
        deactivate
    fi
}

# Setup trap for cleanup
trap cleanup EXIT

# Show usage information
show_usage() {
    echo "GitHub Utilities Runner"
    echo "======================"
    echo ""
    echo "Usage: $0 [command] [arguments...]"
    echo ""
    echo "Commands:"
    echo "  list                        List available utilities"
    echo "  <utility>                   Run a specific utility directly"
    echo "  run-all                     Run all available utilities"
    echo "  setup                       Setup virtual environment only"
    echo "  clean                       Remove virtual environment"
    echo "  help                        Show this help message"
    echo ""
    echo "Available utilities:"
    echo "  analyzer                    Analyze all your GitHub repositories"
    echo "  fork_updater               Update all forked repositories"
    echo "  fork_updater_multithread   Multi-threaded fork updater"
    echo "  html_reporter              Generate HTML repository report"
    echo "  topic_searcher             Search repositories by topic"
    echo "  contributor_searcher       Search contributors by topic"
    echo "  org_analyzer               Analyze organization/user repositories"
    echo "  fork_downloader            Download missing forked repositories"
    echo "  repo_cloner                Clone all missing repositories"
    echo "  visibility_updater         Update repository visibility (private/public)"
    echo "  stars_followers            Analyze starred repositories and followed users"
    echo "  following_repos            List repositories from users you follow"
    echo "  list_forks                 List all forked repositories with parent info"
    echo "  fork_repositories          Fork repositories using GitHub API (single/batch)"
    echo "  online_fork_sync           Sync forks with upstream via API (no cloning)"
    echo "  delete_forks               ⚠️ PERMANENTLY delete forked repositories (ONLY forks)"
    echo ""
    echo "Examples:"
    echo "  $0 list"
    echo "  $0 analyzer"
    echo "  $0 fork_updater --repos-dir ~/my_forks"
    echo "  $0 fork_updater_multithread --workers 8 --verbose"
    echo "  $0 org_analyzer microsoft"
    echo "  $0 repo_cloner --repo-type owned --use-ssh"
    echo "  $0 list_forks --html"
    echo "  $0 fork_repositories owner/repo"
    echo "  $0 fork_repositories forks.json --dry-run"
    echo "  $0 online_fork_sync --workers 8 --no-confirm"
    echo "  $0 delete_forks my-fork --dry-run"
    echo "  $0 delete_forks forks_to_delete.json"
    echo "  $0 run-all"
    echo ""
    echo "Run without arguments for interactive mode"
    echo ""
    echo "Environment Variables Required:"
    echo "  GITHUB_TOKEN     - Your GitHub personal access token"
    echo "  GITHUB_USERNAME  - Your GitHub username"
    echo ""
    echo "For more detailed help on specific utilities:"
    echo "  $0 <utility> --help"
}

# Interactive mode
interactive_mode() {
    echo ""
    echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║${NC}        ${GREEN}GitHub Utilities - Interactive Mode${NC}             ${BLUE}║${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
    echo ""

    # Check environment variables
    local token_set=false
    local username_set=false

    if [[ -n "${GITHUB_TOKEN:-}" ]]; then
        token_set=true
        log_success "GitHub token found"
    fi

    if [[ -n "${GITHUB_USERNAME:-}" ]]; then
        username_set=true
        log_success "GitHub username found: ${GITHUB_USERNAME}"
    fi

    # Prompt for missing credentials
    if [[ "$token_set" == false ]]; then
        echo ""
        log_warning "GitHub token not found in environment"
        echo "To create a token, visit: https://github.com/settings/tokens"
        echo ""
        read -p "Enter your GitHub token (or press Enter to skip): " user_token
        if [[ -n "$user_token" ]]; then
            export GITHUB_TOKEN="$user_token"
            token_set=true
            log_success "GitHub token set for this session"
        fi
    fi

    if [[ "$username_set" == false ]]; then
        echo ""
        read -p "Enter your GitHub username (or press Enter to skip): " user_name
        if [[ -n "$user_name" ]]; then
            export GITHUB_USERNAME="$user_name"
            username_set=true
            log_success "GitHub username set for this session"
        fi
    fi

    if [[ "$token_set" == false ]] || [[ "$username_set" == false ]]; then
        echo ""
        log_warning "Some credentials are missing. Some utilities may not work."
        echo ""
    fi

    # Show main menu
    while true; do
        echo ""
        echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
        echo -e "${GREEN}Select a utility to run:${NC}"
        echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
        echo ""
        echo -e "  ${YELLOW}1)${NC}  Repository Analyzer         - Analyze all your repositories"
        echo -e "  ${YELLOW}2)${NC}  Fork Updater                - Update forked repositories"
        echo -e "  ${YELLOW}3)${NC}  Multi-Threaded Fork Updater - Fast concurrent fork updates"
        echo -e "  ${YELLOW}4)${NC}  HTML Reporter               - Generate HTML repository report"
        echo -e "  ${YELLOW}5)${NC}  Topic Searcher              - Search repositories by topic"
        echo -e "  ${YELLOW}6)${NC}  Contributor Searcher        - Search contributors by topic"
        echo -e "  ${YELLOW}7)${NC}  Organization Analyzer       - Analyze org/user repositories"
        echo -e "  ${YELLOW}8)${NC}  Fork Downloader             - Download missing forked repos"
        echo -e "  ${YELLOW}9)${NC}  Repository Cloner           - Clone all missing repositories"
        echo -e " ${YELLOW}10)${NC}  Visibility Updater          - Update repository visibility"
        echo -e " ${YELLOW}11)${NC}  Stars & Followers           - Analyze stars and followers"
        echo -e " ${YELLOW}12)${NC}  Following Repos             - List repos from followed users"
        echo -e " ${YELLOW}13)${NC}  List Forks                  - List all forked repositories"
        echo -e " ${YELLOW}14)${NC}  Fork Repositories           - Fork repos using GitHub API"
        echo -e " ${YELLOW}15)${NC}  Online Fork Sync            - Sync forks with upstream (no cloning)"
        echo -e " ${RED}16)${NC}  Delete Forks                - ⚠️ PERMANENTLY delete forked repos"
        echo ""
        echo -e " ${YELLOW}17)${NC}  List Available Utilities    - Show detailed list"
        echo ""
        echo -e "  ${RED}0)${NC}  Exit"
        echo -e "  ${RED}q)${NC}  Quit"
        echo ""
        read -p "Enter your choice [0-17, q]: " choice

        case "$choice" in
            1)
                interactive_analyzer
                ;;
            2)
                interactive_fork_updater
                ;;
            3)
                interactive_fork_updater_multithread
                ;;
            4)
                interactive_html_reporter
                ;;
            5)
                interactive_topic_searcher
                ;;
            6)
                interactive_contributor_searcher
                ;;
            7)
                interactive_org_analyzer
                ;;
            8)
                interactive_fork_downloader
                ;;
            9)
                interactive_repo_cloner
                ;;
            10)
                interactive_visibility_updater
                ;;
            11)
                interactive_stars_followers
                ;;
            12)
                interactive_following_repos
                ;;
            13)
                interactive_list_forks
                ;;
            14)
                interactive_fork_repositories
                ;;
            15)
                interactive_online_fork_sync
                ;;
            16)
                interactive_delete_forks
                ;;
            17)
                run_github_utilities list
                echo ""
                read -p "Press Enter to continue..."
                ;;
            0|q|Q|quit|exit)
                echo ""
                log_info "Exiting interactive mode. Goodbye!"
                exit 0
                ;;
            *)
                log_error "Invalid choice. Please select 0-16 or q to quit."
                ;;
        esac
    done
}

# Interactive utility functions
interactive_analyzer() {
    echo ""
    log_info "Repository Analyzer"
    read -p "Output directory (default: ./output): " output_dir
    output_dir=${output_dir:-./output}

    echo ""
    log_info "Running repository analyzer..."
    run_github_utilities analyzer --output-dir "$output_dir"
    echo ""
    read -p "Press Enter to continue..."
}

interactive_fork_updater() {
    echo ""
    log_info "Fork Updater"
    read -p "Repositories directory (default: ./repos): " repos_dir
    repos_dir=${repos_dir:-./repos}
    read -p "Use SSH for git remotes? (y/N): " use_ssh

    echo ""
    log_info "Running fork updater..."
    if [[ "$use_ssh" =~ ^[Yy]$ ]]; then
        run_github_utilities fork_updater --repos-dir "$repos_dir" --use-ssh
    else
        run_github_utilities fork_updater --repos-dir "$repos_dir"
    fi
    echo ""
    read -p "Press Enter to continue..."
}

interactive_fork_updater_multithread() {
    echo ""
    log_info "Multi-Threaded Fork Updater"
    read -p "Repositories directory (default: ./repos): " repos_dir
    repos_dir=${repos_dir:-./repos}
    read -p "Number of workers (default: 5): " workers
    workers=${workers:-5}
    read -p "Verbose mode? (y/N): " verbose
    read -p "Use SSH for git remotes? (y/N): " use_ssh

    echo ""
    log_info "Running multi-threaded fork updater..."
    if [[ "$verbose" =~ ^[Yy]$ ]]; then
        if [[ "$use_ssh" =~ ^[Yy]$ ]]; then
            run_github_utilities fork_updater_multithread --repos-dir "$repos_dir" --workers "$workers" --verbose --use-ssh
        else
            run_github_utilities fork_updater_multithread --repos-dir "$repos_dir" --workers "$workers" --verbose
        fi
    else
        if [[ "$use_ssh" =~ ^[Yy]$ ]]; then
            run_github_utilities fork_updater_multithread --repos-dir "$repos_dir" --workers "$workers" --use-ssh
        else
            run_github_utilities fork_updater_multithread --repos-dir "$repos_dir" --workers "$workers"
        fi
    fi
    echo ""
    read -p "Press Enter to continue..."
}

interactive_html_reporter() {
    echo ""
    log_info "HTML Repository Reporter"
    read -p "Output directory (default: ./output): " output_dir
    output_dir=${output_dir:-./output}

    echo ""
    log_info "Running HTML reporter..."
    run_github_utilities html_reporter --output-dir "$output_dir"
    echo ""
    read -p "Press Enter to continue..."
}

interactive_topic_searcher() {
    echo ""
    log_info "Topic Repository Searcher"
    read -p "Topic to search (required): " topic
    if [[ -z "$topic" ]]; then
        log_error "Topic is required"
        read -p "Press Enter to continue..."
        return
    fi

    read -p "Limit (default: 10): " limit
    limit=${limit:-10}
    read -p "Sort by (stars/forks/updated, default: stars): " sort_by
    sort_by=${sort_by:-stars}
    read -p "Output directory (default: ./output): " output_dir
    output_dir=${output_dir:-./output}

    echo ""
    log_info "Running topic searcher..."
    run_github_utilities topic_searcher --topic "$topic" --limit "$limit" --sort-by "$sort_by" --output-dir "$output_dir"
    echo ""
    read -p "Press Enter to continue..."
}

interactive_contributor_searcher() {
    echo ""
    log_info "Topic Contributor Searcher"
    read -p "Topic to search (required): " topic
    if [[ -z "$topic" ]]; then
        log_error "Topic is required"
        read -p "Press Enter to continue..."
        return
    fi

    read -p "Limit (default: 10): " limit
    limit=${limit:-10}
    read -p "Minimum repositories (default: 3): " min_repos
    min_repos=${min_repos:-3}
    read -p "Output directory (default: ./output): " output_dir
    output_dir=${output_dir:-./output}

    echo ""
    log_info "Running contributor searcher..."
    run_github_utilities contributor_searcher --topic "$topic" --limit "$limit" --min-repos "$min_repos" --output-dir "$output_dir"
    echo ""
    read -p "Press Enter to continue..."
}

interactive_org_analyzer() {
    echo ""
    log_info "Organization/User Repository Analyzer"
    read -p "Organization or username to analyze (required): " owner
    if [[ -z "$owner" ]]; then
        log_error "Organization/username is required"
        read -p "Press Enter to continue..."
        return
    fi

    read -p "Output directory (default: ./output): " output_dir
    output_dir=${output_dir:-./output}

    echo ""
    log_info "Running organization analyzer..."
    run_github_utilities org_analyzer "$owner" --output-dir "$output_dir"
    echo ""
    read -p "Press Enter to continue..."
}

interactive_fork_downloader() {
    echo ""
    log_info "Fork Downloader"
    read -p "Repositories directory (default: ./repos): " repos_dir
    repos_dir=${repos_dir:-./repos}
    read -p "Output directory (default: ./output): " output_dir
    output_dir=${output_dir:-./output}
    read -p "Use SSH for cloning? (y/N): " use_ssh
    read -p "Dry run (preview only)? (y/N): " dry_run

    echo ""
    log_info "Running fork downloader..."
    local cmd_args=(fork_downloader --repos-dir "$repos_dir" --output-dir "$output_dir")
    [[ "$use_ssh" =~ ^[Yy]$ ]] && cmd_args+=(--use-ssh)
    [[ "$dry_run" =~ ^[Yy]$ ]] && cmd_args+=(--dry-run)

    run_github_utilities "${cmd_args[@]}"
    echo ""
    read -p "Press Enter to continue..."
}

interactive_repo_cloner() {
    echo ""
    log_info "Repository Cloner"
    read -p "Repositories directory (default: ./repos): " repos_dir
    repos_dir=${repos_dir:-./repos}
    read -p "Output directory (default: ./output): " output_dir
    output_dir=${output_dir:-./output}
    read -p "Repository type (owned/forked/all, default: all): " repo_type
    repo_type=${repo_type:-all}
    read -p "Use SSH for cloning? (y/N): " use_ssh
    read -p "Dry run (preview only)? (y/N): " dry_run

    echo ""
    log_info "Running repository cloner..."
    local cmd_args=(repo_cloner --repos-dir "$repos_dir" --output-dir "$output_dir" --repo-type "$repo_type")
    [[ "$use_ssh" =~ ^[Yy]$ ]] && cmd_args+=(--use-ssh)
    [[ "$dry_run" =~ ^[Yy]$ ]] && cmd_args+=(--dry-run)

    run_github_utilities "${cmd_args[@]}"
    echo ""
    read -p "Press Enter to continue..."
}

interactive_visibility_updater() {
    echo ""
    log_info "Repository Visibility Updater"
    log_warning "This will change repository visibility settings!"

    read -p "Repository type (owned/forked/all, default: all): " repo_type
    repo_type=${repo_type:-all}
    read -p "Make repositories private or public? (private/public): " visibility
    read -p "Output directory (default: ./output): " output_dir
    output_dir=${output_dir:-./output}
    read -p "Dry run (preview only)? (RECOMMENDED - y/N): " dry_run

    echo ""
    log_info "Running visibility updater..."
    local cmd_args=(visibility_updater --repo-type "$repo_type" --output-dir "$output_dir")

    if [[ "$visibility" == "private" ]]; then
        cmd_args+=(--private)
    elif [[ "$visibility" == "public" ]]; then
        cmd_args+=(--public)
    else
        log_error "Invalid visibility choice"
        read -p "Press Enter to continue..."
        return
    fi

    [[ "$dry_run" =~ ^[Yy]$ ]] && cmd_args+=(--dry-run)

    run_github_utilities "${cmd_args[@]}"
    echo ""
    read -p "Press Enter to continue..."
}

interactive_stars_followers() {
    echo ""
    log_info "Stars & Followers Analyzer"
    read -p "Output directory (default: ./output): " output_dir
    output_dir=${output_dir:-./output}

    echo ""
    log_info "Running stars & followers analyzer..."
    run_github_utilities stars_followers --output-dir "$output_dir"
    echo ""
    read -p "Press Enter to continue..."
}

interactive_following_repos() {
    echo ""
    log_info "Following Repositories Analyzer"
    read -p "Output directory (default: ./output): " output_dir
    output_dir=${output_dir:-./output}
    read -p "Repository type (owned/forked/all, default: all): " repo_type
    repo_type=${repo_type:-all}
    read -p "Exclude forks? (y/N): " exclude_forks
    read -p "Minimum stars (default: 0): " min_stars
    min_stars=${min_stars:-0}
    read -p "Programming language filter (or press Enter to skip): " language
    read -p "Days since update filter (or press Enter to skip): " days_update

    echo ""
    log_info "Running following repositories analyzer..."
    local cmd_args=(following_repos --output-dir "$output_dir" --repo-type "$repo_type" --min-stars "$min_stars")

    [[ "$exclude_forks" =~ ^[Yy]$ ]] && cmd_args+=(--exclude-forks)
    [[ -n "$language" ]] && cmd_args+=(--language "$language")
    [[ -n "$days_update" ]] && cmd_args+=(--days-since-update "$days_update")

    run_github_utilities "${cmd_args[@]}"
    echo ""
    read -p "Press Enter to continue..."
}

interactive_list_forks() {
    echo ""
    log_info "List Forks"
    read -p "Output directory (default: ./output): " output_dir
    output_dir=${output_dir:-./output}
    read -p "Generate HTML report? (y/N): " html_report

    echo ""
    log_info "Running list forks..."
    if [[ "$html_report" =~ ^[Yy]$ ]]; then
        run_github_utilities list_forks --output-dir "$output_dir" --html
    else
        run_github_utilities list_forks --output-dir "$output_dir"
    fi
    echo ""
    read -p "Press Enter to continue..."
}

interactive_fork_repositories() {
    echo ""
    log_info "Fork Repositories"
    echo "Input can be:"
    echo "  - Single repository (owner/repo or URL)"
    echo "  - JSON file (e.g., from list_forks)"
    echo "  - Text file with repository list"
    echo ""
    read -p "Repository or file path (required): " input_value

    if [[ -z "$input_value" ]]; then
        log_error "Input is required"
        read -p "Press Enter to continue..."
        return
    fi

    read -p "Output directory (default: ./output): " output_dir
    output_dir=${output_dir:-./output}
    read -p "Dry run (preview only)? (RECOMMENDED - y/N): " dry_run

    echo ""
    log_info "Running fork repositories..."
    if [[ "$dry_run" =~ ^[Yy]$ ]]; then
        run_github_utilities fork_repositories "$input_value" --output-dir "$output_dir" --dry-run
    else
        run_github_utilities fork_repositories "$input_value" --output-dir "$output_dir"
    fi
    echo ""
    read -p "Press Enter to continue..."
}

interactive_online_fork_sync() {
    echo ""
    log_info "Online Fork Sync (no cloning)"
    read -p "Output directory (default: ./output): " output_dir
    output_dir=${output_dir:-./output}
    read -p "Branch to update (press Enter for repo default): " branch
    read -p "Number of workers (default: 5): " workers
    workers=${workers:-5}
    read -p "Dry run (preview only)? (y/N): " dry_run
    read -p "Skip confirmation? (y/N): " no_confirm

    echo ""
    log_info "Running online fork sync..."
    args=(online_fork_sync --output-dir "$output_dir" --workers "$workers")
    [[ -n "$branch" ]] && args+=(--branch "$branch")
    [[ "$dry_run" =~ ^[Yy]$ ]] && args+=(--dry-run)
    [[ "$no_confirm" =~ ^[Yy]$ ]] && args+=(--no-confirm)

    run_github_utilities "${args[@]}"
    echo ""
    read -p "Press Enter to continue..."
}

interactive_delete_forks() {
    echo ""
    echo -e "${RED}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${RED}║          ⚠️  DELETE FORKED REPOSITORIES ⚠️               ║${NC}"
    echo -e "${RED}╚════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    log_warning "This tool PERMANENTLY DELETES forked repositories!"
    log_warning "Deleted repositories CANNOT be recovered!"
    log_warning "This tool ONLY deletes FORKED repositories (never owned repos)"
    echo ""
    echo "Input can be:"
    echo "  - Single repository name (e.g., my-fork)"
    echo "  - JSON file from list_forks utility"
    echo "  - Text file with repository names (one per line)"
    echo ""
    read -p "Repository name or file path (required): " input_value

    if [[ -z "$input_value" ]]; then
        log_error "Input is required"
        read -p "Press Enter to continue..."
        return
    fi

    read -p "Output directory (default: ./output): " output_dir
    output_dir=${output_dir:-./output}
    read -p "Dry run (preview only)? (STRONGLY RECOMMENDED - y/N): " dry_run

    echo ""
    if [[ "$dry_run" =~ ^[Yy]$ ]]; then
        log_info "Running delete forks in DRY RUN mode..."
        run_github_utilities delete_forks "$input_value" --output-dir "$output_dir" --dry-run
    else
        log_warning "Running delete forks in LIVE mode - repositories will be DELETED!"
        run_github_utilities delete_forks "$input_value" --output-dir "$output_dir"
    fi
    echo ""
    read -p "Press Enter to continue..."
}

# Handle special commands
case "${1:-}" in
    "help"|"-h"|"--help")
        show_usage
        exit 0
        ;;
    "setup")
        log_info "Setting up virtual environment..."
        check_dependencies
        setup_virtual_environment
        activate_virtual_environment
        install_dependencies
        log_success "Setup completed successfully"
        exit 0
        ;;
    "clean")
        if [[ -d "$VENV_DIR" ]]; then
            log_info "Removing virtual environment at $VENV_DIR"
            rm -rf "$VENV_DIR"
            log_success "Virtual environment removed"
        else
            log_info "No virtual environment to clean"
        fi
        exit 0
        ;;
    "")
        # No arguments - enter interactive mode
        check_dependencies
        setup_virtual_environment
        activate_virtual_environment
        install_dependencies
        interactive_mode
        exit 0
        ;;
esac

# Main execution flow
main() {
    log_info "Starting GitHub Utilities Runner"

    # Run all setup steps
    check_dependencies
    setup_virtual_environment
    activate_virtual_environment
    install_dependencies
    validate_environment

    # Run the utilities with all arguments
    run_github_utilities "$@"

    log_success "GitHub utilities execution completed"
}

# Run main function with all arguments
main "$@"
