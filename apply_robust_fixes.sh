#!/bin/bash

echo "🔧 Applying Robust Success Detection Fixes"
echo "=========================================="

# Navigate to project directory
cd "$(dirname "$0")"

echo "📍 Working directory: $(pwd)"

echo ""
echo "💾 Step 1: Creating backups..."
mkdir -p backups_robust
cp src/bot/freebitcoin_bot.py backups_robust/freebitcoin_bot.py.original 2>/dev/null
cp src/utils/telegram.py backups_robust/telegram.py.original 2>/dev/null
cp src/main.py backups_robust/main.py.original 2>/dev/null
echo "✅ Backups created in ./backups_robust/"

echo ""
echo "🔧 Step 2: Applying robust fixes..."

# Update the main bot to use robust version
echo "   📄 Updating main bot logic..."
cp src/bot/freebitcoin_bot_robust.py src/bot/freebitcoin_bot.py
echo "   ✅ Applied robust bot logic"

# Update telegram notifier
echo "   📱 Updating Telegram notifier..."
cp src/utils/telegram_enhanced.py src/utils/telegram.py
echo "   ✅ Applied enhanced Telegram notifier"

# Update main entry point
echo "   🚀 Updating main entry point..."
cp src/main_robust.py src/main.py
echo "   ✅ Applied robust main.py"

echo ""
echo "📦 Step 3: Installing any missing dependencies..."
python3 -m pip install python-telegram-bot --quiet --upgrade
echo "✅ Dependencies updated"

echo ""
echo "✅ ROBUST FIXES APPLIED SUCCESSFULLY!"
echo ""
echo "🔧 What was fixed:"
echo "   🎯 Multiple success detection methods (not just balance change)"
echo "   🔍 Enhanced balance scraping with fallback patterns"
echo "   📱 Immediate Telegram notifications on ANY success detection"
echo "   🛡️ Robust error handling and retry logic"
echo "   📊 Detection method reporting in notifications"
echo ""
echo "🚀 Your bot now uses:"
echo "   ✅ Success message detection (congratulations, you won, etc.)"
echo "   ✅ Countdown timer detection (next roll timer appears)"
echo "   ✅ Balance update detection (any BTC amount found)"
echo "   ✅ Button state detection (ROLL button changes after success)"
echo "   ✅ Enhanced balance scraping with multiple patterns"
echo ""
echo "🎯 To test the fixes:"
echo "   python3 run.py"
echo ""
echo "📱 You should now get Telegram notifications immediately after successful rolls!"
echo "=========================================="