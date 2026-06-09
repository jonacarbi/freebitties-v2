"""
State management for FreeBitco.in automation bot.
Handles page state detection and monitoring.
"""

import logging
import re
from typing import Dict, Any, Optional
from dataclasses import dataclass

from browser.mcp_client import BrowserMCPClient
from utils.config import Config


@dataclass
class PageState:
    """Represents the current state of the FreeBitco.in page."""
    cloudflare_challenge: bool = False
    roll_ready: bool = False
    roll_completed: bool = False
    error_page: bool = False
    time_remaining_minutes: Optional[int] = None
    balance: Optional[str] = None
    page_title: str = ""
    url: str = ""


class StateManager:
    """Manages page state detection and monitoring."""
    
    def __init__(self, config: Config):
        """Initialize state manager."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Selectors for different elements
        self.selectors = {
            'roll_button': 'input[value="ROLL!"]',
            'time_remaining': '.free_play_time_remaining',
            'balance': '.free_play_balance',
            'cloudflare_container': '#freeplay_form_cf_turnstile',
            'error_indicators': ['.error', '.alert-danger', '#error']
        }
        
        # Cloudflare challenge indicators
        self.cf_indicators = [
            'just a moment',
            'checking your browser',
            'please wait while we check your browser',
            'verifying you are human',
            'cloudflare ray id',
            'ddos protection by cloudflare',
            'enable javascript and cookies',
            'cf-browser-verification',
            'challenge-form',
            'turnstile'
        ]
    
    async def detect_page_state(self, browser: BrowserMCPClient) -> PageState:
        """Detect and return current page state."""
        self.logger.debug("🔍 Detecting page state...")
        
        state = PageState()
        
        try:
            # Get basic page info
            state.page_title = await browser.get_title()
            state.url = await browser.get_url()
            
            # Check for Cloudflare challenge
            state.cloudflare_challenge = await self._check_cloudflare_challenge(browser)
            
            # Check for error page
            state.error_page = await self._check_error_page(browser)
            
            # If no challenge or error, check roll state
            if not state.cloudflare_challenge and not state.error_page:
                state.roll_ready = await self._check_roll_ready(browser)
                state.roll_completed = await self._check_roll_completed(browser)
                
                # Get additional info
                state.time_remaining_minutes = await self.get_time_remaining(browser)
                state.balance = await self.get_balance(browser)
            
            self.logger.debug(f"📊 Detected state: {state}")
            return state
            
        except Exception as e:
            self.logger.error(f"❌ Error detecting page state: {e}")
            state.error_page = True
            return state
    
    async def _check_cloudflare_challenge(self, browser: BrowserMCPClient) -> bool:
        """Check if page shows Cloudflare challenge."""
        try:
            # Check page title and content for CF indicators
            title = (await browser.get_title()).lower()
            page_source = str(await browser.get_page_source() or "")
            page_content = page_source.lower()
            
            # Text-based detection
            for indicator in self.cf_indicators:
                if indicator in title or indicator in page_content:
                    self.logger.debug(f"🛡️ CF indicator found: {indicator}")
                    return True
            
            # Element-based detection
            cf_container = await browser.find_element(self.selectors['cloudflare_container'])
            if cf_container:
                self.logger.debug("🛡️ CF container element found")
                return True
            
            # Check for CF iframes
            cf_iframes = []  # await browser.find_elements('iframe[src*="turnstile"], iframe[src*="cloudflare"]')
            if cf_iframes:
                self.logger.debug(f"🛡️ CF iframes found: {len(cf_iframes)}")
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Error checking CF challenge: {e}")
            return False
    
    async def _check_roll_ready(self, browser: BrowserMCPClient) -> bool:
        """Check if roll button is ready for clicking."""
        try:
            roll_button = await browser.find_element(self.selectors['roll_button'])
            if not roll_button:
                return False
            
            # Verify button value
            button_value = await browser.get_element_attribute(roll_button, 'value')
            if button_value and button_value.upper() == 'ROLL!':
                # Check if button is enabled and visible
                is_enabled = await browser.is_element_enabled(roll_button)
                is_visible = await browser.is_element_visible(roll_button)
                
                return is_enabled and is_visible
            
            return False
            
        except Exception as e:
            self.logger.error(f"Error checking roll ready: {e}")
            return False
    
    async def _check_roll_completed(self, browser: BrowserMCPClient) -> bool:
        """Check if roll has been completed (time remaining visible)."""
        try:
            time_element = await browser.find_element(self.selectors['time_remaining'])
            if not time_element:
                return False
            
            time_text = await browser.get_element_text(time_element)
            if time_text and ('minutes' in time_text.lower() or 'hour' in time_text.lower()):
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Error checking roll completed: {e}")
            return False
    
    async def _check_error_page(self, browser: BrowserMCPClient) -> bool:
        """Check if page shows an error."""
        try:
            # Check for error indicators
            for selector in self.selectors['error_indicators']:
                error_element = await browser.find_element(selector)
                if error_element and await browser.is_element_visible(error_element):
                    return True
            
            # Check for 500 error in title or content
            title = await browser.get_title()
            if '500' in title or 'error' in title.lower():
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Error checking error page: {e}")
            return False
    
    async def get_time_remaining(self, browser: BrowserMCPClient) -> Optional[int]:
        """Get time remaining until next roll in minutes."""
        try:
            time_element = await browser.find_element(self.selectors['time_remaining'])
            if not time_element:
                return None
            
            time_text = await browser.get_element_text(time_element)
            if not time_text:
                return None
            
            # Extract minutes from text like "59 Minutes 30 Seconds"
            minutes_match = re.search(r'(\d+)\s*minutes?', time_text.lower())
            if minutes_match:
                return int(minutes_match.group(1))
            
            # Check for hours
            hours_match = re.search(r'(\d+)\s*hours?', time_text.lower())
            if hours_match:
                return int(hours_match.group(1)) * 60
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error getting time remaining: {e}")
            return None
    
    async def get_balance(self, browser: BrowserMCPClient) -> Optional[str]:
        """Get current balance from the page."""
        try:
            balance_element = await browser.find_element(self.selectors['balance'])
            if not balance_element:
                return None
            
            balance_text = await browser.get_element_text(balance_element)
            return balance_text.strip() if balance_text else None
            
        except Exception as e:
            self.logger.error(f"Error getting balance: {e}")
            return None
    
    async def wait_for_state_change(self, browser: BrowserMCPClient, 
                                  expected_state: str, timeout: int = 30) -> bool:
        """Wait for a specific state change."""
        self.logger.info(f"⏳ Waiting for state change to: {expected_state}")
        
        import asyncio
        start_time = asyncio.get_event_loop().time()
        
        while (asyncio.get_event_loop().time() - start_time) < timeout:
            current_state = await self.detect_page_state(browser)
            
            if expected_state == 'roll_ready' and current_state.roll_ready:
                return True
            elif expected_state == 'no_challenge' and not current_state.cloudflare_challenge:
                return True
            elif expected_state == 'roll_completed' and current_state.roll_completed:
                return True
            
            await asyncio.sleep(2)
        
        self.logger.warning(f"⏰ Timeout waiting for state: {expected_state}")
        return False