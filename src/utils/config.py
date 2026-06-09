"""
Configuration management for FreeBitco.in automation bot.
"""

import os
from pathlib import Path
from typing import Optional
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class Config:
    """Configuration class for the bot."""
    
    # Browser settings
    browser_headless: bool = False
    browser_timeout: int = 30
    browser_user_agent: str = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    
    # FreeBitco.in settings
    target_url: str = "https://freebitco.in"
    cookies_file: str = "config/cookies.json"
    roll_interval: int = 3600
    max_retries: int = 3
    retry_delay: int = 5
    cloudflare_timeout: int = 300
    
    # Telegram settings
    telegram_enabled: bool = False
    telegram_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    telegram_thread_id: Optional[str] = None
    telegram_parse_mode: str = "HTML"
    
    # Logging settings
    log_level: str = "INFO"
    log_file: str = "logs/freebitcoin.log"
    log_format: str = "json"
    log_rotation: str = "daily"
    
    # Debug settings
    debug_mode: bool = False
    
    # Human behavior settings
    human_behavior_enabled: bool = True
    daily_sleep_enabled: bool = True
    daily_sleep_start_hour: int = 23  # 11 PM UTC-3
    daily_sleep_end_hour: int = 8     # 8 AM UTC-3
    daily_sleep_duration_min: int = 6
    daily_sleep_duration_max: int = 9
    random_actions_enabled: bool = True
    pre_roll_delay_min: float = 0.0
    pre_roll_delay_max: float = 9.0
    post_roll_delay_min: float = 0.0
    post_roll_delay_max: float = 4.5
    mouse_clicks_enabled: bool = True
    page_scrolling_enabled: bool = True
    scroll_distance_min: int = 100
    scroll_distance_max: int = 800
    
    
    @classmethod
    def from_env(cls) -> "Config":
        """Create configuration from environment variables."""
        # Load .env file if it exists - try current and parent directories
        env_paths = [Path(".env"), Path("../.env"), Path("Freebitties/.env")]
        for env_file in env_paths:
            if env_file.exists():
                load_dotenv(env_file)
                break
        
        return cls(
            # Browser settings
            browser_headless=os.getenv("BROWSER_HEADLESS", "false").lower() == "true",
            browser_timeout=int(os.getenv("BROWSER_TIMEOUT", "30")),
            browser_user_agent=os.getenv("BROWSER_USER_AGENT", cls.browser_user_agent),
            
            # FreeBitco.in settings
            target_url=os.getenv("TARGET_URL", "https://freebitco.in"),
            cookies_file=os.getenv("COOKIES_FILE", "config/cookies.json"),
            roll_interval=int(os.getenv("ROLL_INTERVAL", "3600")),
            max_retries=int(os.getenv("MAX_RETRIES", "3")),
            retry_delay=int(os.getenv("RETRY_DELAY", "5")),
            cloudflare_timeout=int(os.getenv("CLOUDFLARE_TIMEOUT", "300")),
            
            # Telegram settings
            telegram_enabled=os.getenv("TELEGRAM_ENABLED", "false").lower() == "true",
            telegram_token=os.getenv("TELEGRAM_TOKEN"),
            telegram_chat_id=os.getenv("TELEGRAM_CHAT_ID"),
            telegram_thread_id=os.getenv("TELEGRAM_THREAD_ID"),
            telegram_parse_mode=os.getenv("TELEGRAM_PARSE_MODE", "HTML"),
            
            # Logging settings
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            log_file=os.getenv("LOG_FILE", "logs/freebitcoin.log"),
            log_format=os.getenv("LOG_FORMAT", "json"),
            log_rotation=os.getenv("LOG_ROTATION", "daily"),
            
            # Debug settings
            debug_mode=os.getenv("DEBUG_MODE", "false").lower() == "true",
            
            # Human behavior settings
            human_behavior_enabled=os.getenv("HUMAN_BEHAVIOR_ENABLED", "true").lower() == "true",
            daily_sleep_enabled=os.getenv("DAILY_SLEEP_ENABLED", "true").lower() == "true",
            daily_sleep_start_hour=int(os.getenv("DAILY_SLEEP_START_HOUR", "23")),
            daily_sleep_end_hour=int(os.getenv("DAILY_SLEEP_END_HOUR", "8")),
            daily_sleep_duration_min=int(os.getenv("DAILY_SLEEP_DURATION_MIN", "6")),
            daily_sleep_duration_max=int(os.getenv("DAILY_SLEEP_DURATION_MAX", "9")),
            random_actions_enabled=os.getenv("RANDOM_ACTIONS_ENABLED", "true").lower() == "true",
            pre_roll_delay_min=float(os.getenv("PRE_ROLL_DELAY_MIN", "0.0")),
            pre_roll_delay_max=float(os.getenv("PRE_ROLL_DELAY_MAX", "9.0")),
            post_roll_delay_min=float(os.getenv("POST_ROLL_DELAY_MIN", "0.0")),
            post_roll_delay_max=float(os.getenv("POST_ROLL_DELAY_MAX", "4.5")),
            mouse_clicks_enabled=os.getenv("MOUSE_CLICKS_ENABLED", "true").lower() == "true",
            page_scrolling_enabled=os.getenv("PAGE_SCROLLING_ENABLED", "true").lower() == "true",
            scroll_distance_min=int(os.getenv("SCROLL_DISTANCE_MIN", "100")),
            scroll_distance_max=int(os.getenv("SCROLL_DISTANCE_MAX", "800"))
        )
    
    def validate(self) -> bool:
        """Validate configuration."""
        errors = []
        
        # Validate Telegram settings if enabled
        if self.telegram_enabled:
            if not self.telegram_token:
                errors.append("TELEGRAM_TOKEN is required when Telegram is enabled")
            if not self.telegram_chat_id:
                errors.append("TELEGRAM_CHAT_ID is required when Telegram is enabled")
        
        # Validate timeouts
        if self.browser_timeout <= 0:
            errors.append("BROWSER_TIMEOUT must be positive")
        if self.cloudflare_timeout <= 0:
            errors.append("CLOUDFLARE_TIMEOUT must be positive")
        
        # Validate retry settings
        if self.max_retries < 0:
            errors.append("MAX_RETRIES must be non-negative")
        if self.retry_delay < 0:
            errors.append("RETRY_DELAY must be non-negative")
        
        if errors:
            raise ValueError(f"Configuration validation failed: {'; '.join(errors)}")
        
        return True
    
    def create_directories(self):
        """Create necessary directories."""
        # Create logs directory
        log_dir = Path(self.log_file).parent
        log_dir.mkdir(parents=True, exist_ok=True)
        
        # Create config directory
        config_dir = Path(self.cookies_file).parent
        config_dir.mkdir(parents=True, exist_ok=True)


# Global configuration instance
def get_config() -> Config:
    """Get global configuration instance."""
    config = Config.from_env()
    config.validate()
    config.create_directories()
    return config