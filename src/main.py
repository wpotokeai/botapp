"""Main entry point for LLM Telegram Assistant bot."""

import logging
import asyncio
from telegram.ext import ApplicationBuilder

from src.config import settings
from src.bot import setup_handlers, COMMANDS

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# Reduce verbosity of httpx and telegram loggers
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("telegram").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)


async def post_init(application) -> None:
    """Post-initialization callback to set up bot commands menu."""
    await application.bot.set_my_commands(COMMANDS)
    logger.info("Bot commands menu set up successfully")


def main() -> None:
    """Run the bot."""
    logger.info("Starting LLM Telegram Assistant...")
    logger.info(f"Using LLM provider: {settings.llm_provider}")
    
    # Build application
    application = (
        ApplicationBuilder()
        .token(settings.telegram_bot_token)
        .post_init(post_init)
        .build()
    )
    
    # Setup handlers
    setup_handlers(application)
    
    # Start polling
    logger.info("Bot is starting polling...")
    application.run_polling(
        allowed_updates=["message"],
        drop_pending_updates=True
    )


if __name__ == "__main__":
    main()
