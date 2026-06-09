#!/usr/bin/env python3
"""
Startup script for FreeBitco.in automation bot.
Provides easy startup with environment checking.
"""

import os
import sys
import subprocess
from pathlib import Path


def check_requirements():
    """Check if all requirements are met."""
    print("🔍 Checking requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}")
    
    # Check if .env exists
    if not Path(".env").exists():
        print("❌ .env file not found. Please copy .env.example to .env and configure it.")
        return False
    
    print("✅ .env file found")
    
    # Check if required packages are installed (REMOVED PLAYWRIGHT CHECK)
    try:
        import structlog
        import rich
        import aiohttp  # For telegram integration
        print("✅ Required packages installed")
    except ImportError as e:
        print(f"❌ Missing package: {e.name}")
        print("Run: pip install -r requirements.txt")
        return False
    
    # REMOVED: Playwright browser check since we don't use Playwright
    print("✅ Browser MCP will be used (no Playwright needed)")
    
    return True


def check_browser_mcp():
    """Check if Browser MCP server is available."""
    print("🌐 Checking Browser MCP server...")
    
    try:
        result = subprocess.run(
            ["npx", "@browsermcp/mcp@latest", "--version"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            print("✅ Browser MCP server available")
            return True
        else:
            print("⚠️  Browser MCP server not responding")
            return False
    except (FileNotFoundError, subprocess.TimeoutExpired):
        print("❌ Browser MCP server not found")
        print("Run: npm install -g @browsermcp/mcp@latest")
        return False


def create_directories():
    """Create necessary directories."""
    print("📁 Creating directories...")
    
    directories = ["logs", "config"]
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ {directory}/ directory ready")


def main():
    """Main startup function."""
    print("🚀 FreeBitco.in Automation Bot Startup")
    print("=" * 50)
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Requirements check failed. Please fix the issues above.")
        sys.exit(1)
    
    # Check Browser MCP
    mcp_available = check_browser_mcp()
    if not mcp_available:
        print("\n⚠️  Browser MCP server not available. Bot may not work properly.")
        response = input("Continue anyway? (y/N): ")
        if response.lower() != 'y':
            sys.exit(1)
    
    # Create directories
    create_directories()
    
    print("\n✅ All checks passed!")
    print("🎯 Starting FreeBitco.in Bot...")
    print("=" * 50)
    
    # Change to src directory and run main.py
    os.chdir("src")
    
    try:
        # Run the bot
        subprocess.run([sys.executable, "main.py"], check=True)
    except KeyboardInterrupt:
        print("\n👋 Bot stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Bot exited with error code: {e.returncode}")
        sys.exit(e.returncode)


if __name__ == "__main__":
    main()