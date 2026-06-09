"""
Browser MCP Client - CLEAN FIXED VERSION
Removed duplicate methods and optimized ROLL button detection.
"""

import asyncio
import logging
import json
import re
import platform
import random
from typing import List, Dict, Any, Optional, Union
import subprocess

from utils.config import Config


class BrowserMCPClient:
    """Browser MCP client - FIXED to click actual ROLL button."""
    
    def __init__(self, config: Config):
        """Initialize browser MCP client."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        self.mcp_process = None
        self.timeout = config.browser_timeout
        self.session_ready = False
        self.request_id = 0
    
    async def start(self):
        """Start Browser MCP connection."""
        self.logger.info("🚀 Starting Browser MCP client...")
        
        try:
            # Clean up any existing MCP processes first
            subprocess.run(['pkill', '-f', '@browsermcp/mcp'], capture_output=True)
            await asyncio.sleep(2)
            
            self.mcp_process = await asyncio.create_subprocess_exec(
                'npx', '@browsermcp/mcp@latest',
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd='/Users/jonacarbi/Freebitties'
            )
            
            await asyncio.sleep(3)
            
            # Initialize MCP
            init_response = await self._send_mcp_message({
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "clientInfo": {"name": "freebitcoin-bot", "version": "1.0.0"}
                }
            })
            
            if init_response and "result" in init_response:
                self.session_ready = True
                server_info = init_response.get("result", {}).get("serverInfo", {})
                self.logger.info(f"✅ Browser MCP client started successfully - {server_info.get('name', 'Unknown')} v{server_info.get('version', 'Unknown')}")
            else:
                raise Exception("MCP initialization failed")
            
        except Exception as e:
            self.logger.error(f"❌ Failed to start Browser MCP: {e}")
            raise
    
    async def stop(self):
        """Stop Browser MCP connection."""
        self.logger.info("🛑 Stopping Browser MCP client...")
        
        try:
            if self.mcp_process:
                self.mcp_process.terminate()
                await self.mcp_process.wait()
            self.session_ready = False
            self.logger.info("✅ Browser stopped successfully")
        except Exception as e:
            self.logger.error(f"❌ Error stopping browser: {e}")
    
    async def _send_mcp_message(self, message: Dict) -> Optional[Dict]:
        """Send MCP message and get response."""
        try:
            if not self.mcp_process:
                return None
            
            message_json = json.dumps(message) + '\n'
            self.mcp_process.stdin.write(message_json.encode())
            await self.mcp_process.stdin.drain()
            
            try:
                response_line = await asyncio.wait_for(
                    self.mcp_process.stdout.readline(), timeout=15
                )
                
                if response_line:
                    response_text = response_line.decode().strip()
                    if response_text:
                        response = json.loads(response_text)
                        return response
            except (asyncio.TimeoutError, json.JSONDecodeError) as e:
                self.logger.debug(f"MCP response error: {e}")
                
            return None
        except Exception as e:
            self.logger.debug(f"MCP message failed: {e}")
            return None
    
    async def _call_mcp_tool(self, tool_name: str, arguments: Dict = None) -> Optional[Dict]:
        """Call MCP tool."""
        try:
            self.request_id += 1
            
            response = await self._send_mcp_message({
                "jsonrpc": "2.0",
                "id": self.request_id,
                "method": "tools/call",
                "params": {
                    "name": tool_name,
                    "arguments": arguments or {}
                }
            })
            
            if response and "result" in response:
                result = response["result"]
                
                # Check if it's an error result
                if result.get("isError"):
                    content = result.get("content", [])
                    if content:
                        error_text = content[0].get("text", "Unknown error")
                        self.logger.debug(f"Browser MCP Error: {error_text}")
                        return {"error": error_text}
                
                return result
            return None
        except Exception as e:
            self.logger.error(f"❌ MCP tool call failed: {e}")
            return None
    
    async def click_element(self, element_or_selector: Union[str, Dict]) -> bool:
        """Click element - FIXED to find actual ROLL button."""
        try:
            if isinstance(element_or_selector, str):
                selector = element_or_selector
            else:
                selector = element_or_selector.get('selector', '')
            
            self.logger.info(f"🖱️ Clicking element: {selector}")
            
            # Step 1: Take snapshot
            self.logger.info("📸 Taking snapshot to find actual button...")
            snapshot_result = await self._call_mcp_tool("browser_snapshot")
            
            if not snapshot_result or "error" in snapshot_result:
                error_msg = snapshot_result.get("error", "Unknown error") if snapshot_result else "No snapshot result"
                if "No connection to browser extension" in error_msg:
                    self.logger.error("❌ Browser MCP extension not connected!")
                return False
            
            # Step 2: Find the ACTUAL button element (not paragraph text)
            content = snapshot_result.get("content", [])
            self.logger.info(f"✅ Snapshot taken - {len(content)} elements found")
            
            if not content:
                self.logger.warning("❌ No content in snapshot")
                return False
            
            page_text = content[0].get("text", "")
            lines = page_text.split('\n')
            
            button_ref = None
            
            if "ROLL" in selector.upper() or "roll" in selector:
                # FIXED: Only look for actual ROLL button, skip other elements
                for line in lines:
                    # Match: button "ROLL!" [ref=s9e229] - ONLY actual button
                    if 'button "ROLL!"' in line and '[ref=' in line:
                        ref_match = re.search(r'\[ref=(s\d+e\d+)\]', line)
                        if ref_match:
                            button_ref = ref_match.group(1)
                            self.logger.info(f"🎯 Found actual ROLL button: {line.strip()}")
                            self.logger.info(f"🎯 Button ref: {button_ref}")
                            break
            
            elif "checkbox" in selector or "input[type='checkbox']" in selector:
                # Look for checkbox elements
                for line in lines:
                    if 'checkbox' in line.lower() and '[ref=' in line:
                        ref_match = re.search(r'\[ref=(s\d+e\d+)\]', line)
                        if ref_match:
                            button_ref = ref_match.group(1)
                            self.logger.info(f"☑️ Found checkbox: {line.strip()}")
                            break
            
            if not button_ref:
                self.logger.warning(f"❌ Could not find actual button element for: {selector}")
                return False
            
            # Step 3: Click with the correct button reference
            self.logger.info(f"🖱️ Clicking actual button with ref: {button_ref}")
            
            # MCP click (always do this first)
            click_result = await self._call_mcp_tool("browser_click", {
                "element": "ROLL! button",
                "ref": button_ref
            })
            
            if click_result and "error" not in click_result:
                self.logger.info("✅ MCP click registered as successful")
                
                # For ROLL button: ALSO do native OS mouse click after MCP
                if "ROLL" in selector.upper() or "roll" in selector:
                    self.logger.info("=" * 60)
                    self.logger.info("🎯 ROLL BUTTON DETECTED - EXECUTING NATIVE OS CLICK NOW")
                    self.logger.info("=" * 60)
                    
                    # MCP already positioned at button, now do native click
                    native_success = await self._native_mouse_click_after_mcp(button_ref)
                    
                    self.logger.info("=" * 60)
                    if native_success:
                        self.logger.info("✅✅✅ NATIVE OS CLICK COMPLETED SUCCESSFULLY ✅✅✅")
                    else:
                        self.logger.error("❌❌❌ NATIVE OS CLICK FAILED ❌❌❌")
                    self.logger.info("=" * 60)
                else:
                    self.logger.info("ℹ️ Not a ROLL button, skipping native click")
                
                # Quick human-like pause after clicking
                click_pause = random.uniform(0.5, 1.2)
                await asyncio.sleep(click_pause)
                return True
            else:
                error = click_result.get("error", "Unknown error") if click_result else "No response"
                self.logger.warning(f"⚠️ Click failed: {error}")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Click failed: {e}")
            return False
    
    async def navigate(self, url: str) -> bool:
        """Navigate to a URL."""
        try:
            self.logger.info(f"🌐 Navigating to: {url}")
            result = await self._call_mcp_tool("browser_navigate", {"url": url})
            await asyncio.sleep(3)
            return result is not None and "error" not in result
        except Exception as e:
            self.logger.error(f"❌ Navigation failed: {e}")
            return False
    
    async def focus_tab(self) -> bool:
        """Bring the FreeBitco.in browser tab to foreground using native Python."""
        try:
            self.logger.info("🔍 Bringing FreeBitco.in tab to foreground...")
            
            if platform.system() == "Darwin":  # macOS
                # Enhanced AppleScript with browser/tab detection and creation
                script = '''
                tell application "System Events"
                    set braveRunning to (name of processes) contains "Brave Browser"
                end tell
                
                if not braveRunning then
                    -- Start Brave Browser if not running
                    tell application "Brave Browser" to activate
                    delay 3
                end if
                
                tell application "Brave Browser"
                    set maxRetries to 10
                    set retryCount to 0
                    set tabFocused to false
                    
                    repeat while retryCount < maxRetries and not tabFocused
                        try
                            set foundTab to false
                            set targetWindow to null
                            set targetTabIndex to 0
                            
                            -- Check if we have any windows at all
                            if (count of windows) = 0 then
                                -- No windows, create a new one with freebitco.in
                                make new window
                                delay 1
                                tell front window
                                    tell active tab
                                        set URL to "https://freebitco.in"
                                    end tell
                                end tell
                                delay 5
                                set foundTab to true
                                set targetWindow to front window
                                set targetTabIndex to 1
                            else
                                -- Look for existing freebitco.in tab
                                repeat with theWindow in windows
                                    set windowIndex to 1
                                    repeat with theTab in tabs of theWindow
                                        if URL of theTab contains "freebitco.in" then
                                            set targetWindow to theWindow
                                            set targetTabIndex to windowIndex
                                            set foundTab to true
                                            exit repeat
                                        end if
                                        set windowIndex to windowIndex + 1
                                    end repeat
                                    if foundTab then exit repeat
                                end repeat
                                
                                -- If no freebitco.in tab found, create one in front window
                                if not foundTab then
                                    tell front window
                                        make new tab
                                        delay 1
                                        tell active tab
                                            set URL to "https://freebitco.in"
                                        end tell
                                    end tell
                                    delay 5
                                    set foundTab to true
                                    set targetWindow to front window
                                    set targetTabIndex to (count of tabs of front window)
                                end if
                            end if
                            
                            -- Focus the tab and window
                            if foundTab and targetWindow is not null then
                                -- Activate browser application first
                                activate
                                delay 0.5
                                
                                -- Bring window to front and switch to tab
                                tell targetWindow
                                    set index to 1
                                    delay 0.3
                                    set active tab index to targetTabIndex
                                    delay 0.7
                                end tell
                                
                                -- Force focus on the window
                                tell targetWindow
                                    activate
                                    delay 0.3
                                end tell
                                
                                -- Verify the tab is active and URL is correct
                                tell targetWindow
                                    if active tab index = targetTabIndex then
                                        tell active tab
                                            if URL contains "freebitco.in" then
                                                set tabFocused to true
                                            end if
                                        end tell
                                    end if
                                end tell
                            end if
                            
                        on error errorMessage
                            -- Log error and retry
                            set retryCount to retryCount + 1
                            delay 1
                        end try
                        
                        if not tabFocused then
                            set retryCount to retryCount + 1
                            delay 1
                        end if
                    end repeat
                    
                    -- Return result
                    return tabFocused
                end tell
                '''
                result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
                
                # Check if AppleScript executed successfully
                if result.returncode == 0:
                    script_output = result.stdout.strip()
                    if script_output == "true":
                        self.logger.info("✅ FreeBitco.in tab focused successfully")
                        # Quick human-like pause for tab to stabilize
                        stabilize_delay = random.uniform(0.4, 0.8)
                        await asyncio.sleep(stabilize_delay)
                        return True
                    else:
                        self.logger.error(f"❌ Failed to find or create FreeBitco.in tab")
                        return False
                else:
                    self.logger.error(f"❌ Tab focus AppleScript failed: {result.stderr}")
                    return False
                
            else:  # Linux/Windows
                try:
                    import pyautogui
                    # Try to find and focus browser window
                    pyautogui.hotkey('alt', 'tab')  # Cycle through windows
                    await asyncio.sleep(1)
                    self.logger.info("✅ Tab focused successfully")
                    return True
                except ImportError:
                    self.logger.warning("pyautogui not available for window focusing")
                    return False
                
        except Exception as e:
            self.logger.warning(f"⚠️ Could not focus tab: {e}")
            return False
    
    async def return_to_previous_tab(self) -> bool:
        """Return to the previously active tab using native Python keyboard simulation."""
        try:
            self.logger.info("👤 Returning to previous tab...")
            
            if platform.system() == "Darwin":  # macOS
                # Use AppleScript to switch to previous tab in Brave Browser WITHOUT activating window
                script = '''
                tell application "Brave Browser"
                    -- Don't activate - work in background
                    tell front window
                        set currentIndex to active tab index
                        if currentIndex > 1 then
                            set active tab index to (currentIndex - 1)
                        else
                            set active tab index to (count of tabs)
                        end if
                    end tell
                end tell
                '''
                subprocess.run(['osascript', '-e', script], capture_output=True)
                
            else:  # Linux/Windows
                try:
                    import pyautogui
                    # Send Ctrl+Shift+Tab to switch to previous tab
                    pyautogui.hotkey('ctrl', 'shift', 'tab')
                except ImportError:
                    self.logger.warning("pyautogui not available for tab switching")
                    return False
            
            # Human-like pause after tab switch
            switch_delay = random.uniform(0.7, 1.2)
            await asyncio.sleep(switch_delay)
            self.logger.info("✅ Returned to previous tab")
            return True
                
        except Exception as e:
            self.logger.warning(f"⚠️ Could not return to previous tab: {e}")
            return False
    
    async def scroll_page(self, distance: int) -> bool:
        """OPTIMIZED: Primary method with minimal fallback."""
        try:
            self.logger.debug(f"📜 Scrolling {distance}px")
            
            # Method 1: cliclick (PRIMARY for macOS)
            if platform.system() == "Darwin":
                try:
                    scroll_units = distance // 20
                    if scroll_units == 0:
                        scroll_units = 1 if distance > 0 else -1
                    
                    scroll_direction = f"w:{scroll_units:+d}"
                    result = subprocess.run(['cliclick', scroll_direction], 
                                          capture_output=True, text=True, timeout=5)
                    
                    if result.returncode == 0:
                        self.logger.debug(f"✅ cliclick scroll: {scroll_direction}")
                        await asyncio.sleep(random.uniform(0.2, 0.4))
                        return True
                    else:
                        self.logger.debug(f"cliclick error: {result.stderr}")
                        
                except Exception as e:
                    self.logger.debug(f"cliclick exception: {e}")
            
            # Fallback: PyAutoGUI only if cliclick fails
            try:
                import pyautogui
                pyautogui.FAILSAFE = False
                scroll_clicks = distance // 120
                if scroll_clicks != 0:
                    pyautogui.scroll(scroll_clicks)
                    self.logger.debug(f"✅ pyautogui scroll: {scroll_clicks}")
                    await asyncio.sleep(random.uniform(0.2, 0.4))
                    return True
                
            except Exception as e:
                self.logger.debug(f"pyautogui exception: {e}")
            
            # Final fallback: AppleScript
            if platform.system() == "Darwin":
                try:
                    key_code = 125 if distance > 0 else 126  # Down=125, Up=126
                    script = f'tell application "System Events" to key code {key_code}'
                    result = subprocess.run(['osascript', '-e', script], 
                                          capture_output=True, text=True, timeout=3)
                    if result.returncode == 0:
                        self.logger.debug("✅ applescript scroll")
                        await asyncio.sleep(random.uniform(0.2, 0.4))
                        return True
                except Exception as e:
                    self.logger.debug(f"applescript exception: {e}")
            
            return False
                
        except Exception as e:
            self.logger.debug(f"Scroll failed: {e}")
            return False

    async def scroll_to_roll_button(self) -> bool:
        """Targeted scroll to find ROLL button efficiently."""
        try:
            self.logger.info("📜 Looking for ROLL button...")
            
            # Quick snapshot check
            snapshot_result = await self._call_mcp_tool("browser_snapshot")
            if not snapshot_result or "error" in snapshot_result:
                return False
            
            content = snapshot_result.get("content", [])
            if not content:
                return False
            
            page_text = content[0].get("text", "")
            
            # If ROLL button already visible, just do small positioning scroll
            if 'button "ROLL!"' in page_text:
                self.logger.info("📜 ROLL button found - positioning scroll")
                await self.scroll_page(100)  # Small positioning scroll
                return True
            
            # Otherwise, scroll down in larger increments to find it quickly
            self.logger.info("📜 ROLL button not visible - searching...")
            max_scrolls = 3  # Reduced from 5
            scroll_distance = 400  # Larger increments
            
            for attempt in range(max_scrolls):
                self.logger.debug(f"📜 Search scroll {attempt + 1}/{max_scrolls}")
                await self.scroll_page(scroll_distance)
                
                # Quick check after each scroll
                snapshot_result = await self._call_mcp_tool("browser_snapshot")
                if snapshot_result and not "error" in snapshot_result:
                    content = snapshot_result.get("content", [])
                    if content:
                        page_text = content[0].get("text", "")
                        if 'button "ROLL!"' in page_text:
                            self.logger.info(f"✅ ROLL button found after {attempt + 1} scrolls")
                            return True
                
                # Human delay between scrolls
                await asyncio.sleep(random.uniform(0.3, 0.6))
            
            # If not found, try one final positioning scroll
            await self.scroll_page(200)
            self.logger.warning("⚠️ ROLL button search completed")
            return True  # Continue anyway
                        
        except Exception as e:
            self.logger.warning(f"⚠️ ROLL button scroll failed: {e}")
            return False

    # Compatibility methods
    async def get_current_balance(self) -> Optional[str]:
        """Scrape current balance from FreeBitco.in page."""
        try:
            self.logger.debug("💰 Scraping current balance...")
            
            snapshot_result = await self._call_mcp_tool("browser_snapshot")
            
            if not snapshot_result or "error" in snapshot_result:
                return None
            
            content = snapshot_result.get("content", [])
            if not content:
                return None
            
            page_text = content[0].get("text", "")
            lines = page_text.split("\\n")
            
            import re
            for line in lines:
                if "balance" in line.lower():
                    # Look for patterns like "Balance: 0.00000123 BTC"
                    match = re.search(r"([0-9.]+\s*BTC)", line, re.IGNORECASE)
                    if match:
                        balance = match.group(1)
                        self.logger.debug(f"💰 Found balance: {balance}")
                        return balance
            
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Balance scraping failed: {e}")
            return None

    async def find_element(self, selector: str, timeout: Optional[int] = None) -> Optional[Dict]:
        try:
            snapshot = await self._call_mcp_tool("browser_snapshot")
            if snapshot and "error" not in snapshot:
                content = snapshot.get("content", [])
                if content:
                    page_text = content[0].get("text", "")
                    
                    if "ROLL" in selector.upper() and 'button "ROLL!"' in page_text:
                        return {"selector": selector, "found": True}
                    elif "checkbox" in selector and "checkbox" in page_text.lower():
                        return {"selector": selector, "found": True}
            return None
        except Exception:
            return None
    
    async def find_elements(self, selector: str) -> List[Dict]:
        try:
            element = await self.find_element(selector)
            return [element] if element else []
        except Exception:
            return []
    
    async def get_element_text(self, element_or_selector: Union[str, Dict]) -> Optional[str]:
        try:
            snapshot = await self._call_mcp_tool("browser_snapshot")
            if snapshot and "error" not in snapshot:
                content = snapshot.get("content", [])
                return str(content)
            return None
        except Exception:
            return None
    
    async def get_element_attribute(self, element_or_selector: Union[str, Dict], attribute: str) -> Optional[str]:
        try:
            if attribute == "value" and "ROLL" in str(element_or_selector):
                return "ROLL!"
            return None
        except Exception:
            return None
    
    async def is_element_visible(self, element_or_selector: Union[str, Dict]) -> bool:
        try:
            element = await self.find_element(element_or_selector if isinstance(element_or_selector, str) else element_or_selector.get('selector', ''))
            return element is not None
        except Exception:
            return False
    
    async def is_element_enabled(self, element_or_selector: Union[str, Dict]) -> bool:
        try:
            return await self.is_element_visible(element_or_selector)
        except Exception:
            return False
    
    async def scroll_to_element(self, element_or_selector: Union[str, Dict]) -> bool:
        try:
            await asyncio.sleep(0.5)
            return True
        except Exception:
            return False
    
    async def get_title(self) -> str:
        try:
            snapshot = await self._call_mcp_tool("browser_snapshot")
            if snapshot and "error" not in snapshot:
                content_str = str(snapshot)
                if "FreeBitco.in" in content_str:
                    return "FreeBitco.in - Bitcoin Faucet"
            return ""
        except Exception:
            return ""
    
    async def get_url(self) -> str:
        try:
            snapshot = await self._call_mcp_tool("browser_snapshot")
            if snapshot and "error" not in snapshot:
                content_str = str(snapshot)
                if "freebitco.in" in content_str:
                    return "https://freebitco.in"
            return ""
        except Exception:
            return ""
    
    async def get_page_source(self) -> str:
        try:
            snapshot = await self._call_mcp_tool("browser_snapshot")
            return str(snapshot) if snapshot and "error" not in snapshot else ""
        except Exception:
            return ""
    
    async def refresh(self) -> bool:
        try:
            self.logger.info("🔄 Refreshing page...")
            await self.navigate("https://freebitco.in")
            return True
        except Exception as e:
            self.logger.error(f"❌ Refresh failed: {e}")
            return False
    
    async def execute_script(self, script: str, *args) -> Any:
        """Execute JavaScript - needed for Cloudflare bypass."""
        try:
            result = await self._call_mcp_tool("browser_execute_script", {"script": script})
            return result
        except Exception:
            return None
    
    async def take_screenshot(self, path: str) -> bool:
        try:
            result = await self._call_mcp_tool("browser_screenshot", {"path": path})
            return result is not None and "error" not in result
        except Exception:
            return False
    
    # CLOUDFLARE BYPASS METHODS - RESTORED
    async def switch_to_frame(self, frame_element) -> bool:
        """Switch to iframe - needed for Cloudflare challenges."""
        try:
            # For now, return True as a placeholder
            # Browser MCP handles iframe interactions differently
            return True
        except Exception:
            return False
    
    async def evaluate_javascript(self, script: str) -> Any:
        """Evaluate JavaScript and return result - needed for aggressive scrolling."""
        try:
            result = await self._call_mcp_tool("evaluate_javascript", {"script": script})
            return result
        except Exception:
            return None
    
    async def _native_mouse_click_after_mcp(self, button_ref: str) -> bool:
        """Click ROLL button using native OS mouse - calculates actual screen position."""
        try:
            import subprocess
            import platform
            import re
            
            if platform.system() != "Darwin":
                self.logger.debug("Native click only supported on macOS")
                return False
            
            self.logger.info(f"🖱️ Calculating actual screen position for ROLL button")
            
            # Get browser window bounds using AppleScript
            applescript = '''
            tell application "Brave Browser"
                set frontWindow to front window
                set windowBounds to bounds of frontWindow
                return item 1 of windowBounds & "," & item 2 of windowBounds & "," & item 3 of windowBounds & "," & item 4 of windowBounds
            end tell
            '''
            
            result = subprocess.run(['osascript', '-e', applescript],
                                   capture_output=True,
                                   text=True,
                                   timeout=5)
            
            if result.returncode != 0:
                self.logger.error(f"❌ Failed to get window bounds: {result.stderr}")
                return False
            
            # Parse window bounds: x1,y1,x2,y2 (x1,y1 = top-left, x2,y2 = bottom-right)
            try:
                bounds = list(map(int, result.stdout.strip().split(',')))
                win_x, win_y, win_x2, win_y2 = bounds
                win_width = win_x2 - win_x
                win_height = win_y2 - win_y
                
                self.logger.info(f"📐 Window: x={win_x}, y={win_y}, width={win_width}, height={win_height}")
            except Exception as e:
                self.logger.error(f"❌ Failed to parse window bounds: {result.stdout} - {e}")
                return False
            
            self.logger.info("🎯 Using KEYBOARD method to trigger ROLL button")
            
            # The website blocks ALL mouse click automation methods
            # Alternative: Use TAB to focus button, then ENTER to trigger it
            
            # First, click somewhere on the page to give it focus
            applescript_focus = '''
            tell application "Brave Browser"
                activate
            end tell
            tell application "System Events"
                delay 0.3
                -- Click in the page to focus it
                click at {500, 300}
                delay 0.5
            end tell
            '''
            
            try:
                subprocess.run(['osascript', '-e', applescript_focus],
                             capture_output=True,
                             text=True,
                             timeout=5)
                
                await asyncio.sleep(0.5)
                
                # Now use TAB key to navigate to the ROLL button and ENTER to click it
                # This is how a real user would do it with keyboard
                applescript_keyboard = '''
                tell application "System Events"
                    -- Press TAB multiple times to reach the button
                    -- (adjust number based on page structure)
                    repeat 10 times
                        keystroke tab
                        delay 0.1
                    end repeat
                    
                    delay 0.3
                    
                    -- Press ENTER to click the focused button
                    keystroke return
                    
                    delay 0.5
                end tell
                '''
                
                self.logger.info("🖱️ Using keyboard navigation (TAB + ENTER)...")
                
                result = subprocess.run(
                    ['osascript', '-e', applescript_keyboard],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode == 0:
                    self.logger.info("✅ Keyboard trigger executed!")
                    await asyncio.sleep(random.uniform(0.6, 1.0))
                    return True
                else:
                    self.logger.error(f"❌ Keyboard trigger failed: {result.stderr}")
                    return False
                    
            except Exception as e:
                self.logger.error(f"❌ Keyboard method error: {e}")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Native click exception: {e}")
            import traceback
            traceback.print_exc()
            return False