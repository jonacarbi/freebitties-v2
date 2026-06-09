"""
Robust balance scraper with multiple detection methods for FreeBitco.in
"""

import re
import logging
from typing import Optional, Dict, Any


class RobustBalanceScraper:
    """Enhanced balance scraper with multiple detection methods."""
    
    def __init__(self, mcp_client):
        self.mcp_client = mcp_client
        self.logger = logging.getLogger(__name__)
    
    async def get_current_balance(self) -> Optional[str]:
        """Scrape current balance using multiple methods."""
        try:
            self.logger.debug("💰 Scraping current balance...")
            
            # Take snapshot to get current page state
            snapshot_result = await self.mcp_client._call_mcp_tool("browser_snapshot")
            
            if not snapshot_result or "error" in snapshot_result:
                return None
            
            content = snapshot_result.get("content", [])
            if not content:
                return None
            
            page_text = content[0].get("text", "")
            
            # Method 1: Find balance in main balance display
            balance = self._find_main_balance(page_text)
            if balance:
                return balance
            
            # Method 2: Find balance in any BTC format
            balance = self._find_any_btc_balance(page_text)
            if balance:
                return balance
            
            # Method 3: Find balance in account section
            balance = self._find_account_balance(page_text)
            if balance:
                return balance
            
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Balance scraping failed: {e}")
            return None
    
    def _find_main_balance(self, page_text: str) -> Optional[str]:
        """Find balance in main balance display with accurate formatting."""
        # Look for the specific FreeBitco.in balance format
        patterns = [
            r'BALANCE\s*([0-9]+\.[0-9]{8})\s*BTC',  # FreeBitco.in format
            r'Balance:\s*([0-9]+\.[0-9]{8})\s*BTC',
            r'([0-9]+\.[0-9]{8})\s*BTC',  # 8 decimal places (satoshi precision)
            r'Balance[:\s]*([0-9]+\.[0-9]+)\s*BTC',
            r'Your balance[:\s]*([0-9]+\.[0-9]+)\s*BTC'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, page_text, re.IGNORECASE)
            if match:
                balance_value = match.group(1)
                # Validate it's a realistic BTC amount (less than 21M BTC total supply)
                try:
                    float_val = float(balance_value)
                    if 0 <= float_val <= 21000000:  # Valid BTC range
                        self.logger.debug(f"💰 Found main balance: {balance_value} BTC")
                        return f"{balance_value} BTC"
                except ValueError:
                    continue
        
        return None
    
    def _find_any_btc_balance(self, page_text: str) -> Optional[str]:
        """Find any BTC amount that looks like a balance."""
        # Look for decimal numbers followed by BTC with realistic values
        patterns = [
            r'([0-9]+\.[0-9]{8})\s*BTC',  # 8 decimal precision
            r'([0-9]+\.[0-9]{6,8})\s*BTC',  # 6-8 decimal precision
        ]
        
        valid_amounts = []
        for pattern in patterns:
            matches = re.findall(pattern, page_text, re.IGNORECASE)
            for match in matches:
                try:
                    float_val = float(match)
                    # Only consider realistic BTC amounts (0 to 1000 BTC max for user balance)
                    if 0 <= float_val <= 1000:
                        valid_amounts.append(match)
                except ValueError:
                    continue
        
        if valid_amounts:
            # Take the largest valid amount (likely to be the main balance)
            largest = max(valid_amounts, key=float)
            self.logger.debug(f"💰 Found BTC balance: {largest} BTC")
            return f"{largest} BTC"
        
        return None
    
    def _find_account_balance(self, page_text: str) -> Optional[str]:
        """Find balance in account/profile section."""
        lines = page_text.split('\n')
        
        for i, line in enumerate(lines):
            if any(keyword in line.lower() for keyword in ['account', 'balance', 'btc']):
                # Check this line and next few lines for BTC amount
                for j in range(max(0, i-2), min(len(lines), i+3)):
                    check_line = lines[j]
                    match = re.search(r'([0-9.]+)\s*BTC', check_line, re.IGNORECASE)
                    if match:
                        balance_value = match.group(1)
                        self.logger.debug(f"💰 Found account balance: {balance_value} BTC")
                        return f"{balance_value} BTC"
        
        return None
    
    async def detect_roll_success(self) -> Dict[str, Any]:
        """Detect if roll was successful using multiple indicators."""
        try:
            snapshot_result = await self.mcp_client._call_mcp_tool("browser_snapshot")
            
            if not snapshot_result or "error" in snapshot_result:
                return {"success": False, "method": "snapshot_failed"}
            
            content = snapshot_result.get("content", [])
            if not content:
                return {"success": False, "method": "no_content"}
            
            page_text = content[0].get("text", "")
            
            # First check for countdown timer (indicates recent roll)
            countdown_minutes = self._extract_countdown_timer(page_text)
            if countdown_minutes is not None:
                return {
                    "success": True, 
                    "method": "countdown_timer", 
                    "remaining_minutes": countdown_minutes
                }
            
            # Method 1: Look for success messages
            success_indicators = [
                "congratulations",
                "you won",
                "you have won",
                "roll result",
                "you earned",
                "bitcoin reward",
                "your reward"
            ]
            
            for indicator in success_indicators:
                if indicator in page_text.lower():
                    self.logger.info(f"✅ Success detected: Found '{indicator}' in page")
                    return {"success": True, "method": f"success_message_{indicator}"}
            
            # Method 2: Look for countdown timer (appears after successful roll)
            countdown_patterns = [
                r'(\d+)\s*minutes?\s*(\d+)\s*seconds?',
                r'next\s*roll\s*in\s*(\d+)',
                r'come\s*back\s*in\s*(\d+)',
                r'(\d+):\d+\s*remaining'
            ]
            
            for pattern in countdown_patterns:
                if re.search(pattern, page_text, re.IGNORECASE):
                    self.logger.info(f"✅ Success detected: Found countdown timer")
                    return {"success": True, "method": "countdown_timer"}
            
            # Method 3: Look for balance update (any BTC amount)
            current_balance = await self.get_current_balance()
            if current_balance and current_balance != "Unknown":
                self.logger.info(f"✅ Success detected: Balance found ({current_balance})")
                return {"success": True, "method": "balance_detected", "balance": current_balance}
            
            # Method 4: Check if ROLL button is disabled/changed
            if "roll!" not in page_text.lower() or "come back" in page_text.lower():
                self.logger.info(f"✅ Success detected: ROLL button changed state")
                return {"success": True, "method": "button_state_changed"}
            
            return {"success": False, "method": "no_indicators_found"}
            
        except Exception as e:
            self.logger.error(f"❌ Success detection failed: {e}")
            return {"success": False, "method": "detection_error"}
    
    def _extract_countdown_timer(self, page_text: str) -> Optional[int]:
        """Extract remaining minutes from countdown timer on page."""
        import re
        
        # Look for specific countdown patterns - must be very precise to avoid false positives
        countdown_patterns = [
            r'(\d+):(\d+)\s*(?:remaining|left|until)',  # "59:45 remaining"
            r'next\s*free\s*roll\s*in\s*(\d+)\s*minutes?',  # "Next free roll in 59 minutes"
            r'come\s*back\s*in\s*(\d+)\s*minutes?',  # "Come back in 59 minutes"
            r'(\d+)\s*minutes?\s*and\s*(\d+)\s*seconds?\s*(?:remaining|left|until)',  # "59 minutes and 45 seconds remaining"
            r'time\s*remaining[:\s]*(\d+):(\d+)',  # "Time remaining: 59:45"
        ]
        
        for pattern in countdown_patterns:
            matches = re.findall(pattern, page_text, re.IGNORECASE)
            if matches:
                match = matches[0]
                if isinstance(match, tuple) and len(match) == 2:
                    # Handle "MM:SS" or "minutes seconds" format
                    try:
                        minutes = int(match[0])
                        seconds = int(match[1])
                        # Convert to total minutes (round up if seconds > 0)
                        total_minutes = minutes + (1 if seconds > 0 else 0)
                        if 0 <= total_minutes <= 60:  # Valid countdown range
                            return total_minutes
                    except ValueError:
                        continue
                elif isinstance(match, str):
                    # Handle single number (minutes only)
                    try:
                        minutes = int(match)
                        if 0 <= minutes <= 60:  # Valid countdown range
                            return minutes
                    except ValueError:
                        continue
        
        return None