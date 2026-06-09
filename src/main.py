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

from bot.freebitcoin_bot import FreeBitcoinBotRobust
from utils.config import Config
from utils.logger import setup_logging


async def main():
    """Main application entry point."""
    # Load configuration
    config = Config.from_env()
    
    # Setup logging
    setup_logging(config)
    logger = logging.getLogger(__name__)
    
    logger.info("🚀 Starting FreeBitco.in Bot with Browser MCP (Robust Version)")
    
    # Create bot instance
    bot = FreeBitcoinBotRobust(config)
    
    # Setup signal handlers for graceful shutdown
    shutdown_event = asyncio.Event()
    shutdown_count = 0
    
    def signal_handler(signum, frame):
        nonlocal shutdown_count
        shutdown_count += 1
        
        if shutdown_count == 1:
            logger.info(f"🛑 Received signal {signum}, shutting down gracefully...")
            shutdown_event.set()
        else:
            logger.info(f"🚨 Force shutdown requested, terminating immediately...")
            # Kill all python processes related to this bot
            import subprocess
            import os
            subprocess.run(['pkill', '-9', '-f', 'run.py'], capture_output=True)
            subprocess.run(['pkill', '-9', '-f', '@browsermcp/mcp'], capture_output=True)
            subprocess.run(['pkill', '-9', '-f', 'main.py'], capture_output=True)
            os._exit(1)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Create bot stop task that can be awaited
    async def shutdown_bot():
        await bot.stop()
        logger.info("🛑 Bot stopped completely")
    
    try:
        # Run the bot with shutdown monitoring
        bot_task = asyncio.create_task(bot.run())
        shutdown_task = asyncio.create_task(shutdown_event.wait())
        
        # Wait for either bot completion or shutdown signal
        done, pending = await asyncio.wait(
            [bot_task, shutdown_task], 
            return_when=asyncio.FIRST_COMPLETED
        )
        
        # If shutdown was triggered, stop the bot
        if shutdown_task in done:
            logger.info("🛑 Shutdown signal received, stopping bot...")
            bot_task.cancel()
            await shutdown_bot()
        
        # Cancel any remaining tasks
        for task in pending:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
                
    except KeyboardInterrupt:
        logger.info("👋 Bot stopped by user")
        await shutdown_bot()
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}", exc_info=True)
        await shutdown_bot()
        sys.exit(1)
    finally:
        logger.info("✅ Bot shutdown complete")


if __name__ == "__main__":
    asyncio.run(main())