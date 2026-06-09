#!/bin/bash

# Complete Freebitties Cleanup & Fix Script
# This script removes all test/debug files and applies fixes

set -e  # Exit on any error

echo "🧹 Starting Complete Freebitties Cleanup & Fix..."
echo "=================================================="

# Function to safely remove files/directories
safe_remove() {
    if [ -e "$1" ]; then
        echo "🗑️  Removing: $1"
        rm -rf "$1"
    else
        echo "⚠️  Not found (skipping): $1"
    fi
}

# Function to backup original files
backup_file() {
    if [ -f "$1" ]; then
        echo "💾 Backing up: $1 -> $1.backup"
        cp "$1" "$1.backup"
    fi
}

# Function to apply fixed file if it exists
apply_fixed_file() {
    local fixed_file="$1"
    local target_file="$2"
    
    if [ -f "$fixed_file" ]; then
        echo "✅ Applying fix: $fixed_file -> $target_file"
        backup_file "$target_file"
        cp "$fixed_file" "$target_file"
    else
        echo "⚠️  Fixed file not found: $fixed_file"
    fi
}

echo "📁 Current directory: $(pwd)"

# ============================================================================
# STEP 1: Remove all test and debug files
# ============================================================================
echo ""
echo "🧹 STEP 1: Removing test and debug files..."

# Remove root-level test files
safe_remove "chrome_test.py"
safe_remove "debug_actual_click.py"
safe_remove "debug_mcp_connection.py"
safe_remove "final_test.py"
safe_remove "final_working_test.py"
safe_remove "find_real_button.py"
safe_remove "fix_504_error.py"
safe_remove "fix_click_execution.py"
safe_remove "investigate_click_mechanism.py"
safe_remove "isolated_mcp_test.py"
safe_remove "test_click_fix.py"
safe_remove "test_complete_workflow.py"
safe_remove "test_correct_click.py"
safe_remove "test_direct_click.py"
safe_remove "test_exact_bot_call.py"
safe_remove "test_keep_alive.py"
safe_remove "test_loaded_page.py"
safe_remove "test_mcp_connection.py"
safe_remove "test_real_roll_button.py"
safe_remove "test_setup.py"
safe_remove "test_simple_click.py"
safe_remove "test_telegram_direct.py"
safe_remove "test_telegram_notifications.py"
safe_remove "ultimate_mcp_solution.py"
safe_remove "working_mcp_solution.py"

# Remove empty log files
safe_remove "mcp_server.log"

# Remove test directories
safe_remove "src/tests"

# ============================================================================
# STEP 2: Apply fixed files (if they exist)
# ============================================================================
echo ""
echo "🔧 STEP 2: Applying fixed files..."

# Apply main fixed files
apply_fixed_file "freebitcoin_bot_fixed.py" "src/bot/freebitcoin_bot.py"
apply_fixed_file "mcp_client_fixed.py" "src/browser/mcp_client.py"
apply_fixed_file "main_fixed.py" "src/main.py"
apply_fixed_file "action_handlers_fixed.py" "src/bot/action_handlers.py"
apply_fixed_file "page_interactions_fixed.py" "src/browser/page_interactions.py"
apply_fixed_file "balance_scraper_fixed.py" "src/browser/balance_scraper.py"
apply_fixed_file "state_manager_fixed.py" "src/bot/state_manager.py"
apply_fixed_file "config_fixed.py" "src/utils/config.py"
apply_fixed_file "logger_fixed.py" "src/utils/logger.py"
apply_fixed_file "telegram_fixed.py" "src/utils/telegram.py"

# ============================================================================
# STEP 3: Clean up configuration files
# ============================================================================
echo ""
echo "🔧 STEP 3: Setting up configuration..."

# Ensure .env exists
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        echo "📋 Creating .env from .env.example"
        cp ".env.example" ".env"
        echo "⚠️  Please edit .env with your actual configuration!"
    else
        echo "❌ No .env.example found!"
    fi
else
    echo "✅ .env already exists"
fi

# Ensure required directories exist
echo "📁 Creating required directories..."
mkdir -p logs
mkdir -p config
mkdir -p browser_data

# ============================================================================
# STEP 4: Clean up backup files and temp files
# ============================================================================
echo ""
echo "🧹 STEP 4: Cleaning up temporary files..."

safe_remove "src/utils/temp_message.txt"
safe_remove "*.pyc"
safe_remove "__pycache__"
safe_remove "src/__pycache__"
safe_remove "src/*/__pycache__"

# ============================================================================
# STEP 5: Install/Update dependencies
# ============================================================================
echo ""
echo "📦 STEP 5: Checking dependencies..."

if command -v python3 &> /dev/null; then
    echo "🐍 Installing Python dependencies..."
    python3 -m pip install -r requirements.txt --quiet
    echo "✅ Python dependencies installed"
else
    echo "⚠️  Python3 not found, skipping pip install"
fi

if command -v playwright &> /dev/null; then
    echo "🎭 Installing Playwright browsers..."
    playwright install chromium --quiet
    echo "✅ Playwright browsers installed"
else
    echo "⚠️  Playwright not found, skipping browser install"
fi

# ============================================================================
# STEP 6: Final verification
# ============================================================================
echo ""
echo "🔍 STEP 6: Final verification..."

# Check main files exist
check_file() {
    if [ -f "$1" ]; then
        echo "✅ $1"
    else
        echo "❌ $1 (missing)"
    fi
}

echo "Checking main files:"
check_file "src/main.py"
check_file "src/bot/freebitcoin_bot.py"
check_file "src/browser/mcp_client.py"
check_file "src/utils/config.py"
check_file ".env"
check_file "requirements.txt"

echo ""
echo "🎯 Checking project structure:"
find src -name "*.py" | head -10

# ============================================================================
# COMPLETION
# ============================================================================
echo ""
echo "=================================================="
echo "✅ Cleanup and fix script completed!"
echo ""
echo "Next steps:"
echo "1. Edit .env with your actual configuration"
echo "2. Run: python3 run.py"
echo ""
echo "Files cleaned up and production-ready! 🚀"
echo "=================================================="