"""
Main entry point for FreeBitco.in automation bot with robust success detection.
"""

import asyncio
import logging
import signal
import sys
from pathlib import Path

# Add src directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from bot.freebitcoin_bot_robust import FreeBitcoinBotRobust
from utils.config import Config
from utils.logger import setup_logging


async def main():
    """Main application entry point."""
    # Load configuration
    config = Config()
    
    # Setup logging
    setup_logging(config)
    logger = logging.getLogger(__name__)
    
    logger.info("🚀 Starting FreeBitco.in Bot with Browser MCP (Robust Version)")
    
    # Create bot instance
    bot = FreeBitcoinBotRobust(config)
    
    # Setup signal handlers for graceful shutdown
    def signal_handler(signum, frame):
        logger.info(f"🛑 Received signal {signum}, shutting down...")
        asyncio.create_task(bot.stop())
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Run the bot
        await bot.run()
    except KeyboardInterrupt:
        logger.info("👋 Bot stopped by user")
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}", exc_info=True)
        sys.exit(1)
    finally:
        logger.info("✅ Bot shutdown complete")


if __name__ == "__main__":
    asyncio.run(main())