"""
Action handlers for FreeBitco.in automation bot.
Handles all user interactions and automation tasks.
"""

import asyncio
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional

from browser.mcp_client import BrowserMCPClient
from utils.config import Config


class ActionHandlers:
    """Handles all automation actions for FreeBitco.in."""
    
    def __init__(self, config: Config):
        """Initialize action handlers."""
        self.config = config
        self.logger = logging.getLogger(__name__)
    
    async def load_cookies(self, browser: BrowserMCPClient) -> bool:
        """Load cookies from file if available."""
        try:
            cookies_file = Path(self.config.cookies_file)
            if not cookies_file.exists():
                self.logger.info("🍪 No cookies file found")
                return False
            
            with open(cookies_file, 'r') as f:
                cookies = json.load(f)
            
            await browser.set_cookies(cookies)
            self.logger.info(f"🍪 Loaded {len(cookies)} cookies")
            
            # Refresh page to apply cookies
            await browser.refresh()
            await asyncio.sleep(2)
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Error loading cookies: {e}")
            return False
    
    async def save_cookies(self, browser: BrowserMCPClient) -> bool:
        """Save current cookies to file."""
        try:
            cookies = await browser.get_cookies()
            
            cookies_file = Path(self.config.cookies_file)
            cookies_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(cookies_file, 'w') as f:
                json.dump(cookies, f, indent=2)
            
            self.logger.info(f"🍪 Saved {len(cookies)} cookies")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Error saving cookies: {e}")
            return False
    
    async def handle_cloudflare_challenge(self, browser: BrowserMCPClient) -> bool:
        """Handle Cloudflare challenge with multiple strategies."""
        self.logger.info("🛡️ Handling Cloudflare challenge...")
        
        strategies = [
            self._wait_for_manual_solve,
            self._attempt_automated_solve,
            self._refresh_and_retry
        ]
        
        for i, strategy in enumerate(strategies, 1):
            self.logger.info(f"🔄 Trying strategy {i}/{len(strategies)}: {strategy.__name__}")
            
            try:
                success = await strategy(browser)
                if success:
                    self.logger.info(f"✅ Strategy {i} successful!")
                    return True
                else:
                    self.logger.warning(f"❌ Strategy {i} failed")
            except Exception as e:
                self.logger.error(f"❌ Strategy {i} error: {e}")
        
        self.logger.error("🚨 All Cloudflare strategies failed")
        return False
    
    async def _wait_for_manual_solve(self, browser: BrowserMCPClient) -> bool:
        """Wait for manual Cloudflare challenge solving."""
        self.logger.info("👤 Waiting for manual Cloudflare challenge solving...")
        self.logger.info("🔍 Please solve the challenge manually in the browser")
        
        timeout = self.config.cloudflare_timeout
        start_time = asyncio.get_event_loop().time()
        
        while (asyncio.get_event_loop().time() - start_time) < timeout:
            # Check if challenge is resolved
            cf_container = await browser.find_element('#freeplay_form_cf_turnstile')
            if not cf_container:
                # Check if roll button appeared
                roll_button = await browser.find_element('#free_play_form_button')
                if roll_button:
                    button_value = await browser.get_element_attribute(roll_button, 'value')
                    if button_value and button_value.upper() == 'ROLL!':
                        self.logger.info("✅ Manual challenge solving detected!")
                        return True
            
            await asyncio.sleep(5)
        
        self.logger.warning("⏰ Manual solving timeout")
        return False
    
    async def _attempt_automated_solve(self, browser: BrowserMCPClient) -> bool:
        """Attempt automated Cloudflare challenge solving."""
        self.logger.info("🤖 Attempting automated challenge solving...")
        
        try:
            # Look for Turnstile iframe
            turnstile_iframe = await browser.find_element('iframe[src*="turnstile"]')
            if turnstile_iframe:
                self.logger.info("🎯 Found Turnstile iframe")
                
                # Switch to iframe and look for checkbox
                await browser.switch_to_frame(turnstile_iframe)
                
                # Wait for checkbox to appear
                await asyncio.sleep(3)
                
                checkbox = await browser.find_element('input[type="checkbox"]')
                if checkbox:
                    self.logger.info("☑️ Found Turnstile checkbox")
                    await browser.click_element(checkbox)
                    
                    # Switch back to main frame
                    await browser.switch_to_default_content()
                    
                    # Wait for processing
                    await asyncio.sleep(10)
                    
                    # Check if solved
                    roll_button = await browser.find_element('#free_play_form_button')
                    if roll_button:
                        return True
                
                # Switch back to main frame if still in iframe
                await browser.switch_to_default_content()
            
            return False
            
        except Exception as e:
            self.logger.error(f"Automated solving error: {e}")
            return False
    
    async def _refresh_and_retry(self, browser: BrowserMCPClient) -> bool:
        """Refresh page and retry."""
        self.logger.info("🔄 Refreshing page and retrying...")
        
        try:
            await browser.refresh()
            await asyncio.sleep(5)
            
            # Check if challenge is gone after refresh
            cf_container = await browser.find_element('#freeplay_form_cf_turnstile')
            return cf_container is None
            
        except Exception as e:
            self.logger.error(f"Refresh retry error: {e}")
            return False
    
    async def click_roll_button(self, browser: BrowserMCPClient) -> bool:
        """Click the roll button with verification."""
        self.logger.info("🎲 Attempting to click roll button...")
        
        try:
            # Find roll button
            roll_button = await browser.find_element('#free_play_form_button')
            if not roll_button:
                self.logger.error("❌ Roll button not found")
                return False
            
            # Verify button value
            button_value = await browser.get_element_attribute(roll_button, 'value')
            if not button_value or button_value.upper() != 'ROLL!':
                self.logger.error(f"❌ Wrong button value: {button_value}")
                return False
            
            # Verify button is enabled and visible
            is_enabled = await browser.is_element_enabled(roll_button)
            is_visible = await browser.is_element_visible(roll_button)
            
            if not is_enabled or not is_visible:
                self.logger.error("❌ Roll button not clickable")
                return False
            
            # Scroll button into view
            await browser.scroll_to_element(roll_button)
            await asyncio.sleep(1)
            
            # Click the button
            self.logger.info("🖱️ Clicking roll button...")
            await browser.click_element(roll_button)
            
            # Wait for form submission
            await asyncio.sleep(3)
            
            # Verify roll was successful
            success = await self._verify_roll_success(browser)
            
            if success:
                self.logger.info("✅ Roll button clicked successfully!")
                # Save cookies after successful roll
                await self.save_cookies(browser)
                return True
            else:
                self.logger.warning("⚠️ Roll click may have failed")
                return False
            
        except Exception as e:
            self.logger.error(f"❌ Error clicking roll button: {e}")
            return False
    
    async def _verify_roll_success(self, browser: BrowserMCPClient) -> bool:
        """Verify that the roll was successful."""
        try:
            # Wait a bit for page to update
            await asyncio.sleep(5)
            
            # Check for time remaining element (indicates successful roll)
            time_element = await browser.find_element('#time_remaining')
            if time_element:
                time_text = await browser.get_element_text(time_element)
                if time_text and ('minutes' in time_text.lower() or 'hour' in time_text.lower()):
                    self.logger.info("✅ Roll success verified - time remaining found")
                    return True
            
            # Alternative: Check if roll button is no longer available
            roll_button = await browser.find_element('#free_play_form_button')
            if not roll_button:
                self.logger.info("✅ Roll success verified - button disappeared")
                return True
            
            # Check button value changed
            if roll_button:
                button_value = await browser.get_element_attribute(roll_button, 'value')
                if button_value and button_value.upper() != 'ROLL!':
                    self.logger.info("✅ Roll success verified - button changed")
                    return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Error verifying roll success: {e}")
            return False
    
    async def close_popups(self, browser: BrowserMCPClient) -> bool:
        """Close any popups or modal dialogs."""
        try:
            popup_selectors = [
                'button:contains("NO THANKS")',
                'button:contains("Close")',
                'button:contains("×")',
                '.modal .close',
                '.popup .close'
            ]
            
            closed_count = 0
            for selector in popup_selectors:
                try:
                    popup = await browser.find_element(selector)
                    if popup and await browser.is_element_visible(popup):
                        await browser.click_element(popup)
                        closed_count += 1
                        await asyncio.sleep(1)
                except Exception:
                    continue
            
            if closed_count > 0:
                self.logger.info(f"🚫 Closed {closed_count} popups")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error closing popups: {e}")
            return False