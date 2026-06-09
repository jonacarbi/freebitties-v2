"""
Robust FreeBitco.in automation bot with enhanced success detection and immediate Telegram notifications.
FIXED to detect success using multiple methods and send notifications immediately.
"""

import asyncio
import logging
import random
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

from browser.mcp_client import BrowserMCPClient
from browser.balance_scraper_robust import RobustBalanceScraper
from utils.config import Config
from utils.telegram import TelegramNotifierEnhanced
from utils.human_behavior import HumanBehaviorSimulator
from utils.page_wake_system import PageWakeSystem


class FreeBitcoinBotRobust:
    """Main automation bot for FreeBitco.in with robust success detection."""
    
    def __init__(self, config: Config):
        """Initialize the bot with configuration."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.browser_client = BrowserMCPClient(config)
        self.balance_scraper = RobustBalanceScraper(self.browser_client)
        self.human_behavior = HumanBehaviorSimulator(config)
        self.page_wake_system = PageWakeSystem(config)
        
        # Debug Telegram initialization
        self.logger.info(f"🔧 Config telegram_enabled: {config.telegram_enabled}")
        if config.telegram_enabled:
            self.telegram = TelegramNotifierEnhanced(config)
            self.logger.info(f"🔧 Telegram object created: {self.telegram is not None}")
        else:
            self.telegram = None
            self.logger.info("🔧 Telegram disabled in config")
        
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
                    # Check for daily sleep period first
                    if self.human_behavior.should_start_daily_sleep():
                        await self.human_behavior.perform_daily_sleep()
                        continue  # Skip this cycle and check again
                    
                    await self._run_cycle()
                    
                except asyncio.CancelledError:
                    self.logger.info("🛑 Bot cycle cancelled")
                    break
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
        
        # Focus tab immediately after navigation for human-like behavior
        self.logger.info("🔍 Focusing FreeBitco.in tab after navigation...")
        focus_success = await self.browser_client.focus_tab()
        
        if not focus_success:
            self.logger.error("❌ CRITICAL: Could not focus FreeBitco.in tab after navigation - stopping cycle")
            raise Exception("Tab focus failed after navigation - cannot continue without proper browser setup")
        
        # SIMPLIFIED: Just scroll to ROLL button (wake happens before clicking)
        self.logger.info("📜 Scrolling to ROLL button...")
        scroll_success = await self.browser_client.scroll_to_roll_button()
        if scroll_success:
            self.logger.info("✅ Successfully scrolled to ROLL button")
        else:
            self.logger.warning("⚠️ Could not scroll to ROLL button")
        
        # Check for Cloudflare and wait if needed
        self.logger.info("🛡️ Checking for Cloudflare...")
        cloudflare_detected = await self._check_for_cloudflare()
        await asyncio.sleep(3)  # Wait for any Cloudflare processing
        
        # Check if there's already a countdown timer (previous roll or manual click)
        initial_check = await self.balance_scraper.detect_roll_success()
        if initial_check["success"] and "remaining_minutes" in initial_check:
            remaining_time = initial_check["remaining_minutes"]
            self.logger.info(f"⏰ Found existing countdown: {remaining_time} minutes remaining")
            self.logger.info(f"😴 Waiting {remaining_time} minutes for next roll opportunity...")
            
            # Return to previous tab since we're just waiting
            await self.browser_client.return_to_previous_tab()
            
            # Wait for the countdown to finish
            wait_seconds = remaining_time * 60
            try:
                remaining_seconds = wait_seconds
                while remaining_seconds > 0 and self.running:
                    sleep_chunk = min(10, remaining_seconds)
                    await asyncio.sleep(sleep_chunk)
                    remaining_seconds -= sleep_chunk
            except asyncio.CancelledError:
                self.logger.info("🛑 Countdown wait interrupted by shutdown")
                raise
            
            # After countdown finished, continue with normal clicking flow
            self.logger.info("⏰ Countdown finished, ready to roll again!")
            # Don't return here - continue to the clicking logic below
        
        # Get balance before roll (for reference, not required for success detection)
        balance_before = await self.balance_scraper.get_current_balance()
        self.logger.info(f"💰 Balance before roll: {balance_before or 'Unknown'}")
        
        # Human-like page interaction wait
        wait_seconds = random.uniform(0.7, 8.1)
        self.logger.info(f"⏳ Human-like page interaction wait: {wait_seconds:.1f} seconds...")
        try:
            await asyncio.sleep(wait_seconds)
        except asyncio.CancelledError:
            self.logger.info("🛑 Page interaction wait interrupted by shutdown")
            raise
        
        # Ensure tab is still focused before interactions (tab may have been switched during wait)
        self.logger.info("🔍 Re-confirming FreeBitco.in tab focus...")
        focus_success = await self.browser_client.focus_tab()
        
        if not focus_success:
            self.logger.error("❌ CRITICAL: Could not focus FreeBitco.in tab - stopping cycle to prevent bot-like behavior")
            raise Exception("Tab focus failed - cannot continue without proper browser setup")
        
        # Fast path after Cloudflare - human-like but quicker delay
        if cloudflare_detected:
            fast_delay = random.uniform(2.5, 6.0)
            self.logger.info(f"⚡ Post-Cloudflare human timing: waiting {fast_delay:.1f}s before scroll/click")
            await asyncio.sleep(fast_delay)
        else:
            # Normal human behavior for regular page loads
            pause_delay = random.uniform(1.5, 3.0)
            await asyncio.sleep(pause_delay)  # Human-like pause after focusing
            await self.human_behavior.random_pre_roll_actions(self.browser_client)
        
        # CRITICAL: Preventive wake before interaction to ensure page is responsive
        self.logger.info("🛡️ Preventive wake before ROLL button interaction...")
        await self.page_wake_system.preventive_wake_before_interaction(self.browser_client)
        
        # Attempt to click the ROLL button with immediate retries
        self.logger.info("🎲 Attempting to click roll button...")
        
        click_success = False
        max_immediate_retries = 3
        
        for retry_attempt in range(max_immediate_retries):
            if retry_attempt > 0:
                retry_delay = random.uniform(2.0, 5.0)
                self.logger.info(f"🔄 Click retry {retry_attempt}/{max_immediate_retries-1} - waiting {retry_delay:.1f}s for Cloudflare refresh...")
                await asyncio.sleep(retry_delay)
                
                # Re-focus tab for retry
                await self.browser_client.focus_tab()
                
                # Small delay after re-focusing
                refocus_delay = random.uniform(0.5, 1.0)
                await asyncio.sleep(refocus_delay)
            
            # Only re-scroll on retry attempts (not initial attempt)
            if retry_attempt > 0:
                self.logger.info(f"📜 Re-scrolling to ROLL button (retry {retry_attempt})...")
                scroll_success = await self.browser_client.scroll_to_roll_button()
                if not scroll_success:
                    self.logger.warning("⚠️ Could not scroll to ROLL button, trying to click anyway...")
                
                # Human-like delay after scrolling (time to visually locate button)
                scroll_pause = random.uniform(1.5, 4.0)
                await asyncio.sleep(scroll_pause)
            
            # Add delay before click to ensure Cloudflare bypass completes
            if cloudflare_detected or retry_attempt > 0:
                pre_click_delay = random.uniform(0.3, 0.9)
                self.logger.info(f"⏳ Pre-click delay: {pre_click_delay:.1f}s to ensure Cloudflare bypass...")
                await asyncio.sleep(pre_click_delay)
            
            # FIXED: Only click the actual ROLL button, skip failed selectors
            click_success = await self.browser_client.click_element("button[ROLL!]")
            
            if click_success:
                self.logger.info(f"✅ ROLL button clicked successfully on attempt {retry_attempt + 1}!")
                break
            else:
                if retry_attempt < max_immediate_retries - 1:
                    self.logger.warning(f"⚠️ Click attempt {retry_attempt + 1} failed, retrying immediately...")
                else:
                    self.logger.warning(f"⚠️ All {max_immediate_retries} immediate click attempts failed")
        
        if click_success:
            self.logger.info("✅ ROLL button clicked successfully!")
            
            # Wait for page to process the roll - human-like timing
            self.logger.info("⏳ Waiting for roll to process...")
            try:
                process_delay = random.uniform(6.0, 12.0)
                await asyncio.sleep(process_delay)
            except asyncio.CancelledError:
                self.logger.info("🛑 Roll processing wait interrupted by shutdown")
                raise
            
            # ROBUST SUCCESS DETECTION - Use multiple methods
            success_result = await self.balance_scraper.detect_roll_success()
            
            if success_result["success"]:
                # ROLL WAS SUCCESSFUL!
                self.roll_count += 1
                self.last_roll_time = datetime.now()
                self.error_count = 0  # Reset error count on success
                
                detection_method = success_result["method"]
                self.logger.info(f"🎉 ROLL #{self.roll_count} SUCCESSFUL! (Detected via: {detection_method})")
                
                # Check if we have countdown timer info (manual click or automatic)
                if "remaining_minutes" in success_result:
                    actual_remaining = success_result["remaining_minutes"]
                    self.logger.info(f"⏰ Detected {actual_remaining} minutes remaining until next roll")
                    # Use actual countdown instead of random wait
                    wait_minutes = actual_remaining
                    wait_seconds = wait_minutes * 60
                    # Return to previous tab since we have accurate countdown
                    await self.browser_client.return_to_previous_tab()
                else:
                    # No countdown detected, use random timing between 60 minutes and 60 minutes 45 seconds
                    wait_seconds = random.randint(3600, 3645)  # 60min to 60min45s
                    wait_minutes = wait_seconds / 60
                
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
                
                # Perform human-like actions after successful roll
                await self.human_behavior.random_post_roll_actions(self.browser_client)
                
                # Log the wait time (already calculated above based on countdown or random)
                self.logger.info(f"🎲 Wait time: {wait_minutes} minutes ({wait_seconds} seconds)")
                
                # SEND TELEGRAM NOTIFICATION IMMEDIATELY
                if self.telegram:
                    try:
                        self.logger.info("📱 Attempting to send Telegram notification...")
                        next_roll_time = f"{wait_minutes} minutes"
                        success = await self.telegram.send_success_notification(
                            self.roll_count,
                            current_balance,
                            next_roll_time,
                            earned_amount=earned_amount,
                            detection_method=detection_method
                        )
                        if success:
                            self.logger.info("📱 ✅ Telegram notification sent successfully!")
                        else:
                            self.logger.warning("📱 ⚠️ Telegram notification failed to send")
                    except Exception as e:
                        self.logger.error(f"❌ Failed to send Telegram notification: {e}")
                else:
                    self.logger.warning("📱 Telegram not configured or disabled")
                
                # Return to previous tab now that we're done with FreeBitco.in
                self.logger.info("👤 Returning to previous browser tab...")
                await self.browser_client.return_to_previous_tab()
                
                # Success! Wait for next roll with keep-alive to prevent page sleep
                self.logger.info(f"😴 Waiting {wait_minutes} minutes for next roll with keep-alive...")
                try:
                    # CRITICAL FIX: Use continuous keep-alive to prevent page from sleeping
                    await self.page_wake_system.continuous_keep_alive(self.browser_client, wait_minutes)
                except asyncio.CancelledError:
                    self.logger.info("🛑 Wait interrupted by shutdown")
                    raise
                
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
                
                # Wait 5 minutes before retrying with keep-alive
                try:
                    self.logger.info("😴 5-minute retry wait with keep-alive...")
                    await self.page_wake_system.continuous_keep_alive(self.browser_client, 5)
                except asyncio.CancelledError:
                    self.logger.info("🛑 Retry wait interrupted by shutdown")
                    raise
        else:
            # IMMEDIATE RETRIES with page refresh - RESTORED
            self.logger.warning("⚠️ Could not click roll button - trying immediate retries with refresh...")
            
            # Try 2 more immediate retries with page refresh and perfect human timing
            max_refresh_retries = 2
            retry_success = False
            
            for refresh_retry in range(max_refresh_retries):
                self.logger.info(f"🔄 Immediate refresh retry {refresh_retry + 1}/{max_refresh_retries}")
                
                # Refresh the page to clear any issues
                self.logger.info("🔄 Refreshing page to clear potential issues...")
                await self.browser_client.refresh()
                
                # Perfect human timing after refresh - wait for page to fully load
                post_refresh_delay = random.uniform(4.5, 8.2)
                self.logger.info(f"⏳ Post-refresh wait: {post_refresh_delay:.1f}s for page stabilization...")
                await asyncio.sleep(post_refresh_delay)
                
                # Re-focus tab after refresh
                self.logger.info("🔍 Re-focusing tab after refresh...")
                focus_success = await self.browser_client.focus_tab()
                if focus_success:
                    # Human timing after focus
                    focus_delay = random.uniform(1.2, 2.8)
                    await asyncio.sleep(focus_delay)
                    
                    # Scroll to ROLL button with human timing
                    self.logger.info("📜 Re-scrolling to ROLL button after refresh...")
                    scroll_success = await self.browser_client.scroll_to_roll_button()
                    if scroll_success:
                        # Perfect human timing after scroll - time to visually locate button
                        scroll_settle_delay = random.uniform(2.1, 4.7)
                        self.logger.info(f"👀 Visual location time: {scroll_settle_delay:.1f}s...")
                        await asyncio.sleep(scroll_settle_delay)
                        
                        # Preventive wake before clicking
                        await self.page_wake_system.preventive_wake_before_interaction(self.browser_client)
                        
                        # Final pre-click human timing
                        pre_click_delay = random.uniform(0.8, 1.9)
                        self.logger.info(f"🎯 Pre-click preparation: {pre_click_delay:.1f}s...")
                        await asyncio.sleep(pre_click_delay)
                        
                        # Try clicking again
                        click_success = await self.browser_client.click_element("button[ROLL!]")
                        if click_success:
                            self.logger.info(f"✅ ROLL button clicked successfully on refresh retry {refresh_retry + 1}!")
                            retry_success = True
                            break
                        else:
                            self.logger.warning(f"⚠️ Click failed on refresh retry {refresh_retry + 1}")
                    else:
                        self.logger.warning(f"⚠️ Could not scroll to button on refresh retry {refresh_retry + 1}")
                else:
                    self.logger.warning(f"⚠️ Could not focus tab on refresh retry {refresh_retry + 1}")
                
                # If not the last retry, wait between refresh attempts
                if refresh_retry < max_refresh_retries - 1:
                    between_retry_delay = random.uniform(3.2, 6.8)
                    self.logger.info(f"⏳ Between retry delay: {between_retry_delay:.1f}s...")
                    await asyncio.sleep(between_retry_delay)
            
            if not retry_success:
                self.logger.warning("⚠️ All immediate refresh retries failed - waiting 5 minutes...")
                try:
                    remaining_seconds = 300
                    while remaining_seconds > 0 and self.running:
                        sleep_chunk = min(10, remaining_seconds)
                        await asyncio.sleep(sleep_chunk)
                        remaining_seconds -= sleep_chunk
                except asyncio.CancelledError:
                    self.logger.info("🛑 Retry wait interrupted by shutdown")
                    raise
            else:
                # Process the successful click like normal
                self.logger.info("✅ Immediate retry successful! Processing roll...")
                
                # Wait for page to process the roll - human-like timing
                self.logger.info("⏳ Waiting for roll to process...")
                try:
                    process_delay = random.uniform(6.0, 12.0)
                    await asyncio.sleep(process_delay)
                except asyncio.CancelledError:
                    self.logger.info("🛑 Roll processing wait interrupted by shutdown")
                    raise
                
                # Continue with success detection...
                success_result = await self.balance_scraper.detect_roll_success()
                
                if success_result["success"]:
                    # Handle successful roll (copy the success logic from above)
                    self.roll_count += 1
                    self.last_roll_time = datetime.now()
                    self.error_count = 0
                    detection_method = success_result["method"]
                    self.logger.info(f"🎉 ROLL #{self.roll_count} SUCCESSFUL! (Detected via: {detection_method})")
                    
                    # Get wait time
                    if "remaining_minutes" in success_result:
                        wait_minutes = success_result["remaining_minutes"]
                        wait_seconds = wait_minutes * 60
                        await self.browser_client.return_to_previous_tab()
                    else:
                        wait_seconds = random.randint(3600, 3645)
                        wait_minutes = wait_seconds / 60
                    
                    # Get balance and send notifications (same as above)
                    balance_after = await self.balance_scraper.get_current_balance()
                    current_balance = balance_after or success_result.get("balance", "Unknown")
                    
                    if self.telegram:
                        try:
                            await self.telegram.send_success_notification(
                                self.roll_count, current_balance, f"{wait_minutes} minutes",
                                earned_amount="Unknown", detection_method=detection_method
                            )
                        except Exception as e:
                            self.logger.error(f"❌ Failed to send Telegram notification: {e}")
                    
                    await self.browser_client.return_to_previous_tab()
                    
                    # Wait for next roll
                    try:
                        await self.page_wake_system.continuous_keep_alive(self.browser_client, wait_minutes)
                    except asyncio.CancelledError:
                        self.logger.info("🛑 Wait interrupted by shutdown")
                        raise
    
    async def stop(self):
        """Stop the bot gracefully."""
        self.logger.info("🛑 Stopping bot...")
        self.running = False
        
        # Also stop the browser client
        try:
            await self.browser_client.stop()
        except Exception as e:
            self.logger.error(f"Error stopping browser client: {e}")
    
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
    
    async def _check_for_cloudflare(self) -> bool:
        """Check if Cloudflare challenge is present on the page."""
        try:
            # Get page snapshot to check for Cloudflare indicators
            snapshot_result = await self.browser_client._call_mcp_tool("browser_snapshot")
            
            if not snapshot_result or "error" in snapshot_result:
                return False
            
            content = snapshot_result.get("content", [])
            if not content:
                return False
            
            page_text = content[0].get("text", "").lower()
            
            # Check for common Cloudflare indicators
            cloudflare_indicators = [
                "just a moment",
                "checking your browser", 
                "please wait while we check your browser",
                "verifying you are human",
                "cloudflare ray id",
                "turnstile",
                "challenge",
                "security check"
            ]
            
            for indicator in cloudflare_indicators:
                if indicator in page_text:
                    self.logger.info(f"🛡️ Cloudflare detected: '{indicator}' found in page")
                    return True
            
            return False
            
        except Exception as e:
            self.logger.debug(f"Cloudflare check failed: {e}")
            return False
    
    async def _human_like_scroll_to_button(self) -> None:
        """Human-like scrolling behavior - random, imperfect, with corrections."""
        try:
            # Start with random scrolling behavior patterns
            scroll_patterns = [
                "overshoot_correct",  # Scroll too far, then come back
                "undershoot_correct", # Scroll too little, then scroll more
                "interval_scroll",    # Scroll in small intervals
                "direct_with_pause"   # More direct but with pauses
            ]
            
            pattern = random.choice(scroll_patterns)
            self.logger.info(f"📜 Using human scroll pattern: {pattern}")
            
            if pattern == "overshoot_correct":
                # Scroll too far down first
                overshoot_distance = random.randint(800, 1500)
                self.logger.info(f"📜 Overshooting by {overshoot_distance}px...")
                await self._scroll_page_smooth(overshoot_distance)
                await asyncio.sleep(random.uniform(1.0, 2.5))
                
                # Realize we went too far, scroll back up
                correction_distance = random.randint(300, 600)
                self.logger.info(f"📜 Correcting - scrolling back up {correction_distance}px...")
                await self._scroll_page_smooth(-correction_distance)
                await asyncio.sleep(random.uniform(0.8, 1.8))
                
            elif pattern == "undershoot_correct":
                # Scroll too little first
                undershoot_distance = random.randint(100, 300)
                self.logger.info(f"📜 Initial scroll {undershoot_distance}px...")
                await self._scroll_page_smooth(undershoot_distance)
                await asyncio.sleep(random.uniform(1.2, 2.0))
                
                # Realize we need to scroll more
                additional_distance = random.randint(200, 500)
                self.logger.info(f"📜 Scrolling more - additional {additional_distance}px...")
                await self._scroll_page_smooth(additional_distance)
                await asyncio.sleep(random.uniform(0.9, 1.7))
                
            elif pattern == "interval_scroll":
                # Scroll in multiple small chunks with pauses
                total_distance = random.randint(400, 800)
                intervals = random.randint(3, 5)
                chunk_size = total_distance // intervals
                
                self.logger.info(f"📜 Interval scrolling in {intervals} chunks...")
                for i in range(intervals):
                    variation = random.randint(-50, 50)
                    scroll_amount = chunk_size + variation
                    self.logger.info(f"📜 Interval {i+1}/{intervals}: {scroll_amount}px")
                    await self._scroll_page_smooth(scroll_amount)
                    if i < intervals - 1:  # Don't pause after last scroll
                        await asyncio.sleep(random.uniform(0.5, 1.3))
                        
            else:  # direct_with_pause
                # More direct approach but still with human pauses
                scroll_distance = random.randint(400, 700)
                self.logger.info(f"📜 Direct scrolling {scroll_distance}px with pause...")
                await self._scroll_page_smooth(scroll_distance)
                await asyncio.sleep(random.uniform(1.5, 3.0))
            
            # Ensure ROLL button is visible after human-like scrolling
            self.logger.info("📜 Checking if ROLL button is visible after human scrolling...")
            button_found = await self._check_roll_button_visible()
            
            if not button_found:
                self.logger.info("📜 ROLL button not visible, making final adjustment...")
                await self._find_roll_button_precisely()
            
            # Final pause after scrolling behavior
            final_pause = random.uniform(1.0, 2.5)
            self.logger.info(f"📜 Final scroll pause: {final_pause:.1f}s")
            await asyncio.sleep(final_pause)
            
        except Exception as e:
            self.logger.warning(f"⚠️ Human-like scrolling failed: {e}")
    
    async def _scroll_page_smooth(self, distance: int) -> None:
        """Smooth scrolling with human-like timing."""
        try:
            # Use the existing scroll_page method from browser client
            await self.browser_client.scroll_page(distance)
            # Additional small delay for human-like feel
            await asyncio.sleep(random.uniform(0.2, 0.5))
        except Exception as e:
            self.logger.debug(f"Smooth scroll failed: {e}")
    
    async def _check_roll_button_visible(self) -> bool:
        """Check if ROLL button is currently visible on page."""
        try:
            snapshot_result = await self.browser_client._call_mcp_tool("browser_snapshot")
            if not snapshot_result or "error" in snapshot_result:
                return False
            
            content = snapshot_result.get("content", [])
            if not content:
                return False
            
            page_text = content[0].get("text", "")
            return 'button "ROLL!"' in page_text
            
        except Exception as e:
            self.logger.debug(f"Roll button visibility check failed: {e}")
            return False
    
    async def _find_roll_button_precisely(self) -> None:
        """Make precise adjustments to find ROLL button."""
        try:
            self.logger.info("📜 Making precise scroll adjustments to find ROLL button...")
            
            # Try a few precise scroll attempts
            for attempt in range(3):
                # Small scroll down
                await self.browser_client.scroll_page(150)
                await asyncio.sleep(0.5)
                
                if await self._check_roll_button_visible():
                    self.logger.info(f"✅ ROLL button found after {attempt + 1} precise adjustment(s)")
                    return
            
            # If still not found, try going back to top and scrolling methodically
            self.logger.info("📜 Button not found, resetting to top and scrolling methodically...")
            await self.browser_client._call_mcp_tool("browser_execute_script", {"script": "window.scrollTo(0, 0);"})
            await asyncio.sleep(1.0)
            
            # Methodical scroll down
            for scroll_step in range(5):
                await self.browser_client.scroll_page(200)
                await asyncio.sleep(0.6)
                
                if await self._check_roll_button_visible():
                    self.logger.info(f"✅ ROLL button found after methodical scroll step {scroll_step + 1}")
                    return
                    
        except Exception as e:
            self.logger.warning(f"⚠️ Precise scroll adjustment failed: {e}")