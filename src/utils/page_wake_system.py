"""
Page Wake System - Comprehensive solution for waking up sleeping pages/Cloudflare.
This addresses the CRITICAL issue where FreeBitco.in/Cloudflare goes to sleep after the first roll.
"""

import asyncio
import logging
import random
import subprocess
import platform
from typing import Optional, Dict, Any


class PageWakeSystem:
    """Comprehensive page wake system using multiple methods to ensure page stays active."""
    
    def __init__(self, config):
        """Initialize the page wake system."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        
    async def wake_page_comprehensive(self, browser_client) -> bool:
        """
        Fast page wake using ONE random method.
        This is the MAIN solution for the sleeping page issue.
        """
        self.logger.info("🔥 FAST PAGE WAKE - Using single random method")
        
        # Choose ONE random method for efficiency
        methods = [
            ("native_scroll", self._native_scroll_wake),
            ("browser_activation", lambda: self._browser_activation_wake(browser_client)),
            ("human_scroll", lambda: self._human_scroll_pattern(browser_client)),
        ]
        
        # Randomly select one method
        method_name, method_func = random.choice(methods)
        self.logger.info(f"🎲 Selected wake method: {method_name}")
        
        try:
            success = await method_func()
            if success:
                self.logger.info(f"✅ Page wake successful using: {method_name}")
                return True
            else:
                self.logger.warning(f"⚠️ Wake method {method_name} had limited success")
                return False
        except Exception as e:
            self.logger.warning(f"⚠️ Wake method {method_name} failed: {e}")
            return False
    
    async def _native_scroll_wake(self) -> bool:
        """Use native OS scrolling to wake the page - MOST RELIABLE method."""
        try:
            self.logger.debug("🔥 Native OS scrolling wake")
            
            if platform.system() == "Darwin":  # macOS
                # Method 1A: cliclick scrolling - SINGLE COMMAND
                try:
                    # Just one scroll command for speed
                    cmd = "w:+3"  # Simple scroll down
                    result = subprocess.run(['cliclick', cmd], 
                                          capture_output=True, text=True, timeout=3)
                    if result.returncode == 0:
                        self.logger.debug(f"✅ cliclick wake: {cmd}")
                        await asyncio.sleep(random.uniform(0.2, 0.5))
                        return True
                    
                except FileNotFoundError:
                    self.logger.debug("cliclick not found - trying alternative")
                except Exception as e:
                    self.logger.debug(f"cliclick failed: {e}")
                
                # Method 1B: AppleScript key simulation - SINGLE KEY
                try:
                    # Single key press for speed
                    script = '''
                    tell application "System Events"
                        key code 125
                    end tell
                    '''
                    result = subprocess.run(['osascript', '-e', script], 
                                          capture_output=True, text=True, timeout=3)
                    if result.returncode == 0:
                        self.logger.debug("✅ AppleScript wake")
                        await asyncio.sleep(random.uniform(0.2, 0.4))
                        return True
                    
                except Exception as e:
                    self.logger.debug(f"AppleScript wake failed: {e}")
                
                # Method 1C: Quartz CGEvent (low-level) - SINGLE EVENT
                try:
                    import Quartz
                    
                    # Single scroll event for speed
                    event = Quartz.CGEventCreateScrollWheelEvent(
                        None, Quartz.kCGScrollEventUnitPixel, 1, 100
                    )
                    Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)
                    
                    self.logger.debug("✅ Quartz CGEvent wake")
                    await asyncio.sleep(random.uniform(0.2, 0.4))
                    return True
                    
                except ImportError:
                    self.logger.debug("Quartz not available")
                except Exception as e:
                    self.logger.debug(f"Quartz wake failed: {e}")
            
            else:  # Linux/Windows
                try:
                    import pyautogui
                    pyautogui.FAILSAFE = False
                    
                    # Multiple scroll actions
                    for i in range(5):
                        pyautogui.scroll(3)  # Scroll down
                        await asyncio.sleep(0.2)
                        pyautogui.scroll(-2)  # Scroll up
                        await asyncio.sleep(0.3)
                    
                    return True
                    
                except Exception as e:
                    self.logger.debug(f"PyAutoGUI wake failed: {e}")
            
            return False
            
        except Exception as e:
            self.logger.debug(f"Native scroll wake failed: {e}")
            return False
    
    async def _browser_activation_wake(self, browser_client) -> bool:
        """Wake page using browser activation and focus."""
        try:
            self.logger.debug("🔥 Browser activation wake")
            
            # Force browser tab focus
            if hasattr(browser_client, 'focus_tab'):
                focus_success = await browser_client.focus_tab()
                if focus_success:
                    self.logger.debug("✅ Browser tab focused")
                    await asyncio.sleep(random.uniform(0.3, 0.6))
                    
                    # Single scroll for wake
                    if hasattr(browser_client, 'scroll_page'):
                        await browser_client.scroll_page(200)
                    
                    return True
            
            return False
            
        except Exception as e:
            self.logger.debug(f"Browser activation wake failed: {e}")
            return False
    
    async def _mouse_presence_wake(self) -> bool:
        """Simulate mouse presence to wake page."""
        try:
            self.logger.info("🔥 Method 3: Mouse presence wake")
            
            if platform.system() == "Darwin":  # macOS
                try:
                    # Get current mouse position
                    result = subprocess.run(['cliclick', 'p'], capture_output=True, text=True)
                    if result.returncode == 0:
                        current_pos = result.stdout.strip()
                        
                        # Small mouse movements around current position
                        movements = [
                            "m:+10,+5",   # Move slightly right and down
                            "m:-15,-8",   # Move left and up
                            "m:+8,+3",    # Move right and down
                            "m:-3,-2",    # Return close to original
                        ]
                        
                        for movement in movements:
                            subprocess.run(['cliclick', movement], capture_output=True, timeout=2)
                            await asyncio.sleep(random.uniform(0.2, 0.5))
                        
                        # Optional: gentle click in safe area
                        safe_click_script = '''
                        tell application "System Events"
                            tell application process "Brave Browser"
                                click at {100, 100}
                            end tell
                        end tell
                        '''
                        subprocess.run(['osascript', '-e', safe_click_script], 
                                     capture_output=True, timeout=3)
                        
                        return True
                
                except Exception as e:
                    self.logger.debug(f"Mouse movement wake failed: {e}")
            
            else:  # Linux/Windows
                try:
                    import pyautogui
                    pyautogui.FAILSAFE = False
                    
                    # Get current position and make small movements
                    current_x, current_y = pyautogui.position()
                    
                    movements = [(5, 3), (-8, -5), (4, 2), (-1, 0)]
                    for dx, dy in movements:
                        pyautogui.moveTo(current_x + dx, current_y + dy, duration=0.1)
                        await asyncio.sleep(0.3)
                    
                    return True
                    
                except Exception as e:
                    self.logger.debug(f"PyAutoGUI mouse wake failed: {e}")
            
            return False
            
        except Exception as e:
            self.logger.debug(f"Mouse presence wake failed: {e}")
            return False
    
    async def _keyboard_wake(self) -> bool:
        """Use keyboard simulation to wake page."""
        try:
            self.logger.info("🔥 Method 4: Keyboard wake")
            
            if platform.system() == "Darwin":  # macOS
                # Multiple keyboard wake patterns
                key_patterns = [
                    ["key code 125", "key code 126"],  # Down, Up arrows
                    ["key code 34", "key code 33"],    # Page Down, Page Up
                    ["key code 125", "delay 0.2", "key code 125"],  # Two downs
                ]
                
                for pattern in key_patterns:
                    script_commands = []
                    for command in pattern:
                        script_commands.append(command)
                    
                    script = f'''
                    tell application "System Events"
                        {chr(10).join(script_commands)}
                    end tell
                    '''
                    
                    subprocess.run(['osascript', '-e', script], 
                                 capture_output=True, timeout=3)
                    await asyncio.sleep(random.uniform(0.5, 1.0))
                
                return True
                
            else:  # Linux/Windows
                try:
                    import pyautogui
                    
                    keys = ['down', 'up', 'pagedown', 'pageup', 'down']
                    for key in keys:
                        pyautogui.press(key)
                        await asyncio.sleep(0.3)
                    
                    return True
                    
                except Exception as e:
                    self.logger.debug(f"PyAutoGUI keyboard wake failed: {e}")
            
            return False
            
        except Exception as e:
            self.logger.debug(f"Keyboard wake failed: {e}")
            return False
    
    async def _human_scroll_pattern(self, browser_client) -> bool:
        """Human-like scroll pattern to wake page."""
        try:
            self.logger.debug("🔥 Human scroll wake")
            
            if hasattr(browser_client, 'scroll_page'):
                # Quick human-like scroll - just 2 actions
                await browser_client.scroll_page(200)
                await asyncio.sleep(random.uniform(0.3, 0.6))
                await browser_client.scroll_page(-100)
                await asyncio.sleep(random.uniform(0.2, 0.4))
                
                return True
            
            return False
            
        except Exception as e:
            self.logger.debug(f"Human scroll pattern wake failed: {e}")
            return False
    
    async def preventive_wake_before_interaction(self, browser_client) -> None:
        """
        Quick preventive wake with double click and targeted scroll.
        """
        self.logger.info("🛡️ Quick wake before interaction")
        
        # Double mouse click to ensure nothing is sleeping
        await self._quick_double_click()
        
        # Single targeted scroll to find ROLL button
        if hasattr(browser_client, 'scroll_page'):
            await browser_client.scroll_page(200)
            await asyncio.sleep(random.uniform(0.2, 0.4))
    
    async def continuous_keep_alive(self, browser_client, duration_minutes: int = 60) -> None:
        """
        Continuous keep-alive during long waits between rolls.
        Prevents page from going to sleep during the 60-minute wait periods.
        """
        self.logger.info(f"💤 Starting continuous keep-alive for {duration_minutes} minutes")
        
        duration_seconds = duration_minutes * 60
        wake_interval = random.uniform(300, 600)  # Wake every 5-10 minutes
        
        elapsed = 0
        while elapsed < duration_seconds:
            sleep_time = min(wake_interval, duration_seconds - elapsed)
            
            self.logger.debug(f"💤 Keep-alive sleep for {sleep_time/60:.1f} minutes")
            await asyncio.sleep(sleep_time)
            elapsed += sleep_time
            
            # Perform mini-wake
            self.logger.debug("💤 Keep-alive mini-wake")
            await self._native_scroll_wake()
            
            # Random interval for next wake
            wake_interval = random.uniform(300, 600)
        
        self.logger.info("💤 Keep-alive completed")
    
    async def _quick_double_click(self) -> None:
        """Quick double mouse click to wake page."""
        try:
            if platform.system() == "Darwin":  # macOS
                try:
                    # Get current mouse position and double click
                    result = subprocess.run(['cliclick', 'p'], capture_output=True, text=True, timeout=2)
                    if result.returncode == 0:
                        # Double click at current position
                        subprocess.run(['cliclick', 'c:.'], capture_output=True, timeout=1)
                        await asyncio.sleep(0.1)
                        subprocess.run(['cliclick', 'c:.'], capture_output=True, timeout=1)
                        self.logger.debug("✅ Double click wake")
                except Exception as e:
                    self.logger.debug(f"Double click failed: {e}")
            else:
                try:
                    import pyautogui
                    pyautogui.doubleClick()
                    self.logger.debug("✅ Double click wake")
                except Exception as e:
                    self.logger.debug(f"Double click failed: {e}")
        except Exception as e:
            self.logger.debug(f"Quick double click failed: {e}")