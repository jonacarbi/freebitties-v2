"""
Logging configuration for FreeBitco.in automation bot.
"""

import logging
import sys
from pathlib import Path
from typing import Optional
import structlog
from rich.console import Console
from rich.logging import RichHandler

from utils.config import Config


def setup_logging(config: Config) -> logging.Logger:
    """Set up structured logging with rich console output."""
    
    # Create logs directory
    log_file_path = Path(config.log_file)
    log_file_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer() if config.log_format == "json" 
            else structlog.dev.ConsoleRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # Set up root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, config.log_level.upper()))
    
    # Clear existing handlers
    root_logger.handlers.clear()
    
    # Console handler with Rich
    console = Console()
    console_handler = RichHandler(
        console=console,
        show_time=True,
        show_path=True,
        markup=True,
        rich_tracebacks=True,
        tracebacks_show_locals=config.debug_mode
    )
    console_handler.setLevel(getattr(logging, config.log_level.upper()))
    
    # File handler
    file_handler = logging.FileHandler(config.log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    
    # Formatters
    if config.log_format == "json":
        file_formatter = logging.Formatter(
            '{"timestamp": "%(asctime)s", "level": "%(levelname)s", '
            '"logger": "%(name)s", "message": "%(message)s"}'
        )
    else:
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    console_formatter = logging.Formatter('%(message)s')
    
    console_handler.setFormatter(console_formatter)
    file_handler.setFormatter(file_formatter)
    
    # Add handlers
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    
    # Set specific logger levels
    logging.getLogger("playwright").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.WARNING)
    
    # Create main logger
    logger = structlog.get_logger("FreeBitcoinBot")
    
    logger.info("📝 Logging system initialized", 
                log_level=config.log_level,
                log_file=config.log_file,
                debug_mode=config.debug_mode)
    
    return logger


class BotLogger:
    """Enhanced logger for bot operations."""
    
    def __init__(self, name: str):
        """Initialize bot logger."""
        self.logger = structlog.get_logger(name)
    
    def info(self, message: str, **kwargs):
        """Log info message."""
        self.logger.info(message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message."""
        self.logger.warning(message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message."""
        self.logger.error(message, **kwargs)
    
    def debug(self, message: str, **kwargs):
        """Log debug message."""
        self.logger.debug(message, **kwargs)
    
    def success(self, message: str, **kwargs):
        """Log success message."""
        self.logger.info(f"✅ {message}", **kwargs)
    
    def failure(self, message: str, **kwargs):
        """Log failure message."""
        self.logger.error(f"❌ {message}", **kwargs)
    
    def progress(self, message: str, **kwargs):
        """Log progress message."""
        self.logger.info(f"🔄 {message}", **kwargs)
    
    def action(self, message: str, **kwargs):
        """Log action message."""
        self.logger.info(f"🎯 {message}", **kwargs)
    
    def state_change(self, old_state: str, new_state: str, **kwargs):
        """Log state change."""
        self.logger.info(f"🔄 State change: {old_state} → {new_state}", **kwargs)
    
    def metric(self, name: str, value: any, unit: str = "", **kwargs):
        """Log metric."""
        self.logger.info(f"📊 {name}: {value}{unit}", metric_name=name, 
                        metric_value=value, metric_unit=unit, **kwargs)
    
    def timing(self, operation: str, duration: float, **kwargs):
        """Log timing information."""
        self.logger.info(f"⏱️ {operation}: {duration:.2f}s", 
                        operation=operation, duration=duration, **kwargs)