"""
Page interaction utilities for FreeBitco.in automation.
Provides high-level page interaction methods.
"""

import asyncio
import logging
from typing import Optional, List, Dict, Any

from browser.mcp_client import BrowserMCPClient


class PageInteractions:
    """High-level page interaction utilities."""
    
    def __init__(self, browser: BrowserMCPClient):
        """Initialize page interactions."""
        self.browser = browser
        self.logger = logging.getLogger(__name__)
    
    async def wait_for_element(self, selector: str, timeout: int = 30) -> Optional[Any]:
        """Wait for element to appear with timeout."""
        self.logger.debug(f"⏳ Waiting for element: {selector}")
        
        start_time = asyncio.get_event_loop().time()
        
        while (asyncio.get_event_loop().time() - start_time) < timeout:
            element = await self.browser.find_element(selector)
            if element:
                self.logger.debug(f"✅ Element found: {selector}")
                return element
            
            await asyncio.sleep(1)
        
        self.logger.warning(f"⏰ Timeout waiting for element: {selector}")
        return None
    
    async def wait_for_element_to_disappear(self, selector: str, timeout: int = 30) -> bool:
        """Wait for element to disappear."""
        self.logger.debug(f"⏳ Waiting for element to disappear: {selector}")
        
        start_time = asyncio.get_event_loop().time()
        
        while (asyncio.get_event_loop().time() - start_time) < timeout:
            element = await self.browser.find_element(selector)
            if not element:
                self.logger.debug(f"✅ Element disappeared: {selector}")
                return True
            
            await asyncio.sleep(1)
        
        self.logger.warning(f"⏰ Timeout waiting for element to disappear: {selector}")
        return False
    
    async def click_with_retry(self, selector: str, max_retries: int = 3) -> bool:
        """Click element with retry logic."""
        for attempt in range(max_retries):
            try:
                element = await self.browser.find_element(selector)
                if element and await self.browser.is_element_visible(element):
                    await self.browser.scroll_to_element(element)
                    await asyncio.sleep(0.5)
                    
                    success = await self.browser.click_element(element)
                    if success:
                        self.logger.debug(f"✅ Click successful on attempt {attempt + 1}")
                        return True
                
            except Exception as e:
                self.logger.warning(f"❌ Click attempt {attempt + 1} failed: {e}")
            
            if attempt < max_retries - 1:
                await asyncio.sleep(2)
        
        self.logger.error(f"❌ All click attempts failed for: {selector}")
        return False
    
    async def safe_get_text(self, selector: str) -> Optional[str]:
        """Safely get text content from element."""
        try:
            element = await self.browser.find_element(selector)
            if element:
                text = await self.browser.get_element_text(element)
                return text.strip() if text else None
            return None
            
        except Exception as e:
            self.logger.error(f"Error getting text from {selector}: {e}")
            return None
    
    async def safe_get_attribute(self, selector: str, attribute: str) -> Optional[str]:
        """Safely get attribute value from element."""
        try:
            element = await self.browser.find_element(selector)
            if element:
                return await self.browser.get_element_attribute(element, attribute)
            return None
            
        except Exception as e:
            self.logger.error(f"Error getting attribute {attribute} from {selector}: {e}")
            return None
    
    async def check_element_state(self, selector: str) -> Dict[str, bool]:
        """Check various states of an element."""
        try:
            element = await self.browser.find_element(selector)
            if not element:
                return {
                    'exists': False,
                    'visible': False,
                    'enabled': False
                }
            
            return {
                'exists': True,
                'visible': await self.browser.is_element_visible(element),
                'enabled': await self.browser.is_element_enabled(element)
            }
            
        except Exception as e:
            self.logger.error(f"Error checking element state {selector}: {e}")
            return {
                'exists': False,
                'visible': False,
                'enabled': False
            }
    
    async def wait_for_page_load(self, timeout: int = 30) -> bool:
        """Wait for page to fully load."""
        try:
            # Wait for document ready state
            script = "return document.readyState === 'complete'"
            
            start_time = asyncio.get_event_loop().time()
            
            while (asyncio.get_event_loop().time() - start_time) < timeout:
                ready = await self.browser.execute_script(script)
                if ready:
                    # Additional wait for dynamic content
                    await asyncio.sleep(2)
                    return True
                
                await asyncio.sleep(1)
            
            return False
            
        except Exception as e:
            self.logger.error(f"Error waiting for page load: {e}")
            return False
    
    async def scroll_to_top(self) -> bool:
        """Scroll to top of page."""
        try:
            await self.browser.execute_script("window.scrollTo(0, 0)")
            await asyncio.sleep(1)
            return True
            
        except Exception as e:
            self.logger.error(f"Error scrolling to top: {e}")
            return False
    
    async def scroll_to_bottom(self) -> bool:
        """Scroll to bottom of page."""
        try:
            await self.browser.execute_script("window.scrollTo(0, document.body.scrollHeight)")
            await asyncio.sleep(1)
            return True
            
        except Exception as e:
            self.logger.error(f"Error scrolling to bottom: {e}")
            return False
    
    async def get_page_info(self) -> Dict[str, str]:
        """Get basic page information."""
        try:
            return {
                'title': await self.browser.get_title(),
                'url': await self.browser.get_url(),
                'ready_state': await self.browser.execute_script("return document.readyState") or "unknown"
            }
            
        except Exception as e:
            self.logger.error(f"Error getting page info: {e}")
            return {
                'title': '',
                'url': '',
                'ready_state': 'error'
            }