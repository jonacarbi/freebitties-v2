"""
Enhanced Telegram notifier with support for detection methods and robust notifications.
"""

import asyncio
import logging
from typing import Optional
from datetime import datetime

try:
    from telegram import Bot
    from telegram.error import TelegramError
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False


class TelegramNotifierEnhanced:
    """Enhanced Telegram notifier for FreeBitco.in bot."""
    
    def __init__(self, config):
        """Initialize Telegram notifier."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.bot = None
        
        if not TELEGRAM_AVAILABLE:
            self.logger.warning("⚠️ python-telegram-bot not installed. Telegram notifications disabled.")
            return
        
        if not config.telegram_enabled:
            self.logger.info("📱 Telegram notifications disabled in config")
            return
        
        if not config.telegram_token or not config.telegram_chat_id:
            self.logger.warning("⚠️ Telegram token or chat ID missing. Notifications disabled.")
            return
        
        try:
            # Simple Bot initialization for stable version 20.3
            self.bot = Bot(token=config.telegram_token)
            self.chat_id = config.telegram_chat_id
            self.thread_id = getattr(config, 'telegram_thread_id', None)
            self.parse_mode = getattr(config, 'telegram_parse_mode', 'HTML')
            self.logger.info("📱 Telegram notifier initialized")
        except Exception as e:
            self.logger.error(f"❌ Failed to initialize Telegram bot: {e}")
            self.bot = None
    
    async def send_message(self, message: str, parse_mode: str = None) -> bool:
        """Send a message via Telegram."""
        if not self.bot:
            return False
        
        try:
            parse_mode = parse_mode or self.parse_mode
            
            # Initialize bot context for async operations
            async with self.bot:
                kwargs = {
                    'chat_id': self.chat_id,
                    'text': message,
                    'parse_mode': parse_mode
                }
                
                if self.thread_id:
                    kwargs['message_thread_id'] = self.thread_id
                
                await self.bot.send_message(**kwargs)
            return True
            
        except TelegramError as e:
            self.logger.error(f"❌ Telegram error: {e}")
            return False
        except Exception as e:
            self.logger.error(f"❌ Failed to send Telegram message: {e}")
            return False
    
    async def send_startup_notification(self) -> bool:
        """Send bot startup notification."""
        message = (
            "🚀 <b>FreeBitco.in Bot Started</b>\n\n"
            f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"🎯 Target: {self.config.target_url}\n"
            f"🔄 Roll interval: {self.config.roll_interval / 60:.0f} minutes\n"
            f"📱 Notifications: Enabled\n\n"
            f"🎲 Ready to start rolling for free Bitcoin!"
        )
        
        success = await self.send_message(message)
        if success:
            self.logger.info("📱 Startup notification sent")
        return success
    
    async def send_success_notification(
        self, 
        roll_number: int, 
        current_balance: str, 
        next_roll_time: str,
        earned_amount: str = "Unknown",
        detection_method: str = "balance_change"
    ) -> bool:
        """Send successful roll notification with detection method info."""
        
        # Format detection method for display
        method_display = {
            "success_message_congratulations": "🎉 Success Message",
            "success_message_you won": "🏆 Win Message", 
            "success_message_you earned": "💰 Earn Message",
            "countdown_timer": "⏰ Countdown Timer",
            "balance_detected": "💰 Balance Update",
            "button_state_changed": "🔘 Button State",
            "balance_change": "📊 Balance Change"
        }.get(detection_method, f"🔍 {detection_method}")
        
        message = (
            f"🎉 <b>ROLL #{roll_number} SUCCESSFUL!</b>\n\n"
            f"💰 Current Balance: <code>{current_balance}</code>\n"
            f"💎 Earned: <code>{earned_amount}</code>\n"
            f"🔍 Detected via: {method_display}\n"
            f"⏰ Next roll in: {next_roll_time}\n"
            f"📅 Time: {datetime.now().strftime('%H:%M:%S')}\n\n"
            f"🎲 Keep rolling for more free Bitcoin!"
        )
        
        success = await self.send_message(message)
        if success:
            self.logger.info(f"📱 Success notification sent for roll #{roll_number}")
        return success
    
    async def send_error_notification(self, error_message: str, error_count: int) -> bool:
        """Send error notification."""
        message = (
            f"❌ <b>Bot Error #{error_count}</b>\n\n"
            f"🚨 Error: <code>{error_message}</code>\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            f"🔄 Bot will retry automatically..."
        )
        
        success = await self.send_message(message)
        if success:
            self.logger.info(f"📱 Error notification sent")
        return success
    
    async def send_shutdown_notification(self, total_rolls: int, uptime_hours: float) -> bool:
        """Send bot shutdown notification."""
        message = (
            f"🛑 <b>FreeBitco.in Bot Stopped</b>\n\n"
            f"📊 Total rolls: {total_rolls}\n"
            f"⏰ Uptime: {uptime_hours:.1f} hours\n"
            f"📅 Stopped at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            f"👋 Bot session ended."
        )
        
        success = await self.send_message(message)
        if success:
            self.logger.info("📱 Shutdown notification sent")
        return success
    
    async def send_debug_notification(self, debug_info: str) -> bool:
        """Send debug information."""
        message = (
            f"🔧 <b>Debug Information</b>\n\n"
            f"<code>{debug_info}</code>\n\n"
            f"📅 Time: {datetime.now().strftime('%H:%M:%S')}"
        )
        
        success = await self.send_message(message)
        if success:
            self.logger.info("📱 Debug notification sent")
        return success