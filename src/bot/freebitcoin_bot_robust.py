"""
Robust FreeBitco.in automation bot with enhanced success detection and immediate Telegram notifications.
FIXED to detect success using multiple methods and send notifications immediately.
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

from browser.mcp_client import BrowserMCPClient
from browser.balance_scraper_robust import RobustBalanceScraper
from utils.config import Config
from utils.telegram import TelegramNotifier


class FreeBitcoinBotRobust:
    """Main automation bot for FreeBitco.in with robust success detection."""
    
    def __init__(self, config: Config):
        """Initialize the bot with configuration."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.browser_client = BrowserMCPClient(config)
        self.balance_scraper = RobustBalanceScraper(self.browser_client)
        self.telegram = TelegramNotifier(config) if config.telegram_enabled else None
        
        # Bot state
        self.running = False
        self.last_roll_time: Optional[datetime] = None
        self.roll_count = 0
        self.error_count = 0
        
    async def run(self):
        """Main bot execution loop."""
        self.logger.info("🎯 FreeBitco.in Bot (Robust) starting...")
        self.running = True
        
        try:
            # Connect to Browser MCP
            await self.browser_client.start()
            self.logger.info("🌐 Browser MCP client connected")
            
            # Send startup notification
            if self.telegram:
                await self.telegram.send_startup_notification()
            
            # Main automation loop
            while self.running:
                try:
                    await self._run_cycle()
                    
                except Exception as e:
                    self.error_count += 1
                    self.logger.error(f"❌ Cycle error: {e}", exc_info=True)
                    
                    # Send error notification
                    if self.telegram:
                        await self.telegram.send_error_notification(str(e), self.error_count)
                    
                    if self.error_count >= self.config.max_retries:
                        self.logger.error("🚨 Too many errors, stopping bot")
                        break
                    
                    # Wait before retry
                    await asyncio.sleep(self.config.retry_delay)
                    
        finally:
            await self._cleanup()
    
    async def _run_cycle(self):
        """Execute one complete automation cycle with robust success detection."""
        self.logger.info("🔄 Starting new automation cycle")
        
        # Navigate to FreeBitco.in
        await self.browser_client.navigate(self.config.target_url)
        await asyncio.sleep(3)
        
        # Try Cloudflare bypass first
        self.logger.info("🛡️ Attempting Cloudflare bypass...")
        cf_success = await self.browser_client.click_element("input[type='checkbox']")
        if cf_success:
            self.logger.info("✅ Cloudflare checkbox clicked")
            await asyncio.sleep(5)
        
        # Get balance before roll (for reference, not required for success detection)
        balance_before = await self.balance_scraper.get_current_balance()
        self.logger.info(f"💰 Balance before roll: {balance_before or 'Unknown'}")
        
        # Attempt to click the ROLL button
        self.logger.info("🎲 Attempting to click roll button...")
        
        # Try to find and click the actual ROLL button
        click_success = await self.browser_client.click_element("input[value='ROLL!']")
        
        if click_success:
            self.logger.info("✅ ROLL button clicked successfully!")
            
            # Wait for page to process the roll
            self.logger.info("⏳ Waiting for roll to process...")
            await asyncio.sleep(8)  # Increased wait time
            
            # ROBUST SUCCESS DETECTION - Use multiple methods
            success_result = await self.balance_scraper.detect_roll_success()
            
            if success_result["success"]:
                # ROLL WAS SUCCESSFUL!
                self.roll_count += 1
                self.last_roll_time = datetime.now()
                self.error_count = 0  # Reset error count on success
                
                detection_method = success_result["method"]
                self.logger.info(f"🎉 ROLL #{self.roll_count} SUCCESSFUL! (Detected via: {detection_method})")
                
                # Get current balance for notification
                balance_after = await self.balance_scraper.get_current_balance()
                current_balance = balance_after or success_result.get("balance", "Unknown")
                
                # Calculate earned amount if possible
                earned_amount = "Unknown"
                if balance_before and balance_after and balance_before != "Unknown" and balance_after != "Unknown":
                    try:
                        before_val = float(balance_before.split()[0]) if 'BTC' in balance_before else float(balance_before)
                        after_val = float(balance_after.split()[0]) if 'BTC' in balance_after else float(balance_after)
                        earned = after_val - before_val
                        if earned > 0:
                            earned_amount = f"{earned:.8f} BTC"
                    except Exception as e:
                        self.logger.debug(f"Could not calculate earned amount: {e}")
                
                self.logger.info(f"💰 Current balance: {current_balance}")
                self.logger.info(f"💎 Earned this roll: {earned_amount}")
                
                # SEND TELEGRAM NOTIFICATION IMMEDIATELY
                if self.telegram:
                    try:
                        await self.telegram.send_success_notification(
                            self.roll_count,
                            current_balance,
                            "60 minutes",
                            earned_amount=earned_amount,
                            detection_method=detection_method
                        )
                        self.logger.info("📱 ✅ Telegram notification sent successfully!")
                    except Exception as e:
                        self.logger.error(f"❌ Failed to send Telegram notification: {e}")
                
                # Success! Wait for next roll (1 hour)
                self.logger.info("😴 Waiting 1 hour for next roll...")
                await asyncio.sleep(3600)  # 1 hour
                
            else:
                # Roll may have failed - check what went wrong
                detection_method = success_result["method"]
                self.logger.warning(f"⚠️ Roll success not detected (Method: {detection_method})")
                
                # Get current page state for debugging
                balance_after = await self.balance_scraper.get_current_balance()
                self.logger.info(f"💰 Balance after attempt: {balance_after or 'Unknown'}")
                
                # Send debug notification if telegram is enabled
                if self.telegram:
                    try:
                        debug_message = f"⚠️ Roll detection failed\n"
                        debug_message += f"Method: {detection_method}\n"
                        debug_message += f"Balance before: {balance_before or 'Unknown'}\n"
                        debug_message += f"Balance after: {balance_after or 'Unknown'}\n"
                        debug_message += f"Will retry in 5 minutes..."
                        
                        await self.telegram.send_message(debug_message)
                    except Exception as e:
                        self.logger.error(f"Failed to send debug message: {e}")
                
                # Wait 5 minutes before retrying
                await asyncio.sleep(300)
        else:
            self.logger.warning("⚠️ Could not click roll button - waiting 5 minutes and retrying...")
            await asyncio.sleep(300)
    
    async def stop(self):
        """Stop the bot gracefully."""
        self.logger.info("🛑 Stopping bot...")
        self.running = False
    
    async def _cleanup(self):
        """Clean up resources."""
        self.logger.info("🧹 Cleaning up resources...")
        
        try:
            # Send shutdown notification
            if self.telegram:
                uptime_hours = 0
                if self.last_roll_time:
                    uptime = datetime.now() - self.last_roll_time
                    uptime_hours = uptime.total_seconds() / 3600
                
                await self.telegram.send_shutdown_notification(self.roll_count, uptime_hours)
            
            await self.browser_client.stop()
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")
        
        self.logger.info("✅ Cleanup complete")
    
    @property
    def stats(self) -> Dict[str, Any]:
        """Get bot statistics."""
        return {
            "running": self.running,
            "roll_count": self.roll_count,
            "error_count": self.error_count,
            "last_roll_time": self.last_roll_time.isoformat() if self.last_roll_time else None,
            "uptime": datetime.now().isoformat()
        }