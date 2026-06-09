"""
Human behavior simulation for FreeBitco.in automation bot.
Implements daily sleep cycles and random human-like actions.
"""

import asyncio
import logging
import random
from datetime import datetime, timedelta
from typing import Optional

try:
    from zoneinfo import ZoneInfo
except ImportError:
    # Fallback for Python < 3.9
    try:
        from backports.zoneinfo import ZoneInfo
    except ImportError:
        # Final fallback - use UTC offset manually
        ZoneInfo = None

from utils.config import Config


class HumanBehaviorSimulator:
    """Simulates human-like behavior patterns."""
    
    def __init__(self, config: Config):
        """Initialize human behavior simulator."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Set up UTC-3 timezone (Suriname)
        if ZoneInfo:
            self.timezone = ZoneInfo("America/Paramaribo")  # UTC-3 (Suriname)
        else:
            # Fallback: use UTC with manual offset
            self.timezone = None
            self.utc_offset_hours = -3
            
        self.last_sleep_date: Optional[datetime] = None
        
    def get_current_time_utc_minus_3(self) -> datetime:
        """Get current time in UTC-3 timezone."""
        if self.timezone:
            return datetime.now(self.timezone)
        else:
            # Fallback: manual UTC-3 calculation
            utc_now = datetime.utcnow()
            return utc_now + timedelta(hours=self.utc_offset_hours)
    
    def is_sleep_time(self) -> bool:
        """Check if it's currently sleep time (11 PM - 8 AM UTC-3)."""
        if not self.config.daily_sleep_enabled:
            return False
            
        current_time = self.get_current_time_utc_minus_3()
        current_hour = current_time.hour
        
        start_hour = self.config.daily_sleep_start_hour
        end_hour = self.config.daily_sleep_end_hour
        
        # Handle overnight sleep period (e.g., 23:00 to 08:00)
        if start_hour > end_hour:
            return current_hour >= start_hour or current_hour < end_hour
        else:
            return start_hour <= current_hour < end_hour
    
    def should_start_daily_sleep(self) -> bool:
        """Check if bot should start daily sleep period."""
        if not self.config.daily_sleep_enabled:
            self.logger.debug("Daily sleep disabled in configuration")
            return False
            
        current_time = self.get_current_time_utc_minus_3()
        current_date = current_time.date()
        current_hour = current_time.hour
        
        # Only sleep once per day AND only at the start of sleep window (around 23:00)
        if self.last_sleep_date == current_date:
            return False
        
        # Only start sleep at the beginning of sleep window (23:00), not during entire window
        start_hour = self.config.daily_sleep_start_hour
        if current_hour != start_hour:
            return False
            
        return True
    
    async def perform_daily_sleep(self) -> None:
        """Perform daily sleep period."""
        if not self.config.daily_sleep_enabled:
            return
            
        current_time = self.get_current_time_utc_minus_3()
        self.last_sleep_date = current_time.date()
        
        # Random sleep duration between min and max hours
        sleep_hours = random.uniform(
            self.config.daily_sleep_duration_min,
            self.config.daily_sleep_duration_max
        )
        sleep_seconds = sleep_hours * 3600
        
        self.logger.info(f"😴 Starting daily sleep period: {sleep_hours:.1f} hours")
        self.logger.info(f"😴 Sleep time: {current_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        
        wake_time = current_time + timedelta(seconds=sleep_seconds)
        self.logger.info(f"😴 Wake up time: {wake_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        
        try:
            # Sleep in chunks to allow for graceful shutdown
            remaining_seconds = sleep_seconds
            while remaining_seconds > 0:
                chunk_size = min(60, remaining_seconds)  # 1-minute chunks
                await asyncio.sleep(chunk_size)
                remaining_seconds -= chunk_size
                
                # Log progress every hour
                if remaining_seconds % 3600 < 60:
                    hours_left = remaining_seconds / 3600
                    self.logger.info(f"😴 Still sleeping... {hours_left:.1f} hours remaining")
                    
        except asyncio.CancelledError:
            self.logger.info("😴 Sleep interrupted by shutdown")
            raise
            
        self.logger.info("☀️ Daily sleep period completed - resuming bot activity")
    
    async def random_pre_roll_actions(self, browser_client) -> None:
        """Perform random human-like actions before rolling."""
        if not self.config.random_actions_enabled:
            return
            
        # Random delay before actions
        delay = random.uniform(self.config.pre_roll_delay_min, self.config.pre_roll_delay_max)
        if delay > 0:
            self.logger.info(f"🎭 Pre-roll human behavior: waiting {delay:.1f}s")
            await asyncio.sleep(delay)
            
        # Random scrolling
        if self.config.page_scrolling_enabled and random.choice([True, False]):
            await self._random_scroll(browser_client, "pre-roll")
            
        # Random clicks on safe areas
        if self.config.mouse_clicks_enabled and random.choice([True, False]):
            await self._random_click(browser_client, "pre-roll")
    
    async def random_post_roll_actions(self, browser_client) -> None:
        """Perform random human-like actions after rolling."""
        if not self.config.random_actions_enabled:
            return
            
        # Random scrolling
        if self.config.page_scrolling_enabled and random.choice([True, False]):
            await self._random_scroll(browser_client, "post-roll")
            
        # Random clicks on safe areas  
        if self.config.mouse_clicks_enabled and random.choice([True, False]):
            await self._random_click(browser_client, "post-roll")
            
        # Random delay after actions
        delay = random.uniform(self.config.post_roll_delay_min, self.config.post_roll_delay_max)
        if delay > 0:
            self.logger.info(f"🎭 Post-roll human behavior: waiting {delay:.1f}s")
            await asyncio.sleep(delay)
    
    async def _random_scroll(self, browser_client, context: str) -> None:
        """Perform random page scrolling."""
        try:
            # Random scroll direction and distance
            scroll_up = random.choice([True, False])
            distance = random.randint(
                self.config.scroll_distance_min,
                self.config.scroll_distance_max
            )
            
            direction = "up" if scroll_up else "down"
            self.logger.info(f"🎭 {context}: Random scroll {direction} {distance}px")
            
            success = await browser_client.scroll_page(distance if not scroll_up else -distance)
            if success:
                # Small delay after scrolling
                await asyncio.sleep(random.uniform(0.5, 1.5))
                
        except Exception as e:
            self.logger.debug(f"Random scroll failed: {e}")
    
    async def _random_click(self, browser_client, context: str) -> None:
        """Perform random click on safe page areas."""
        try:
            # Click on safe areas that won't interfere with automation
            safe_areas = [
                "body",  # General page area
                "header", # Page header
                ".footer", # Footer area
            ]
            
            area = random.choice(safe_areas)
            self.logger.info(f"🎭 {context}: Random click on {area}")
            
            success = await browser_client.click_safe_area(area)
            if success:
                # Small delay after clicking
                await asyncio.sleep(random.uniform(0.3, 1.0))
                
        except Exception as e:
            self.logger.debug(f"Random click failed: {e}")