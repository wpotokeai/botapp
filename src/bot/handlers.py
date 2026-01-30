"""Bot message and command handlers."""

import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from telegram.constants import ParseMode, ChatAction

from src.config import settings
from src.llm import get_llm_client, SYSTEM_PROMPT
from src.storage import InMemoryStorage
from .commands import WELCOME_MESSAGE, HELP_MESSAGE, ERROR_MESSAGES
from .rate_limiter import RateLimiter

logger = logging.getLogger(__name__)

# Initialize components
memory = InMemoryStorage()
rate_limiter = RateLimiter()
llm_client = None  # Will be initialized lazily


def get_or_create_llm_client():
    """Get or create LLM client (lazy initialization)."""
    global llm_client
    if llm_client is None:
        llm_client = get_llm_client()
    return llm_client


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start command."""
    user = update.effective_user
    logger.info(f"User {user.id} ({user.username}) started the bot")
    
    await update.message.reply_text(
        WELCOME_MESSAGE,
        parse_mode=ParseMode.MARKDOWN
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help command."""
    await update.message.reply_text(
        HELP_MESSAGE,
        parse_mode=ParseMode.MARKDOWN
    )


async def clear_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /clear command."""
    user_id = update.effective_user.id
    await memory.clear_history(user_id)
    
    await update.message.reply_text(
        "🗑️ История диалога очищена. Начнём с чистого листа!",
        parse_mode=ParseMode.MARKDOWN
    )


async def prompt_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /prompt command (admin only)."""
    user_id = update.effective_user.id
    
    if user_id not in settings.admin_ids:
        await update.message.reply_text(
            "⛔ Эта команда доступна только администраторам."
        )
        return
    
    await update.message.reply_text(
        f"📝 *Текущий системный промпт:*\n\n```\n{SYSTEM_PROMPT}\n```",
        parse_mode=ParseMode.MARKDOWN
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming text messages."""
    user = update.effective_user
    user_message = update.message.text
    
    logger.info(f"Message from {user.id}: {user_message[:50]}...")
    
    # Check rate limit
    if not rate_limiter.is_allowed(user.id):
        await update.message.reply_text(ERROR_MESSAGES["rate_limit"])
        return
    
    # Record request for rate limiting
    rate_limiter.record_request(user.id)
    
    # Show typing indicator
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action=ChatAction.TYPING
    )
    
    try:
        # Get LLM client
        client = get_or_create_llm_client()
        
        # Add user message to history
        await memory.add_message(user.id, "user", user_message)
        
        # Get conversation history
        history = await memory.get_history(user.id)
        
        # Generate response
        response = await client.generate_response(
            messages=history,
            system_prompt=SYSTEM_PROMPT,
            max_tokens=settings.max_tokens,
            temperature=settings.temperature
        )
        
        # Add assistant response to history
        await memory.add_message(user.id, "assistant", response)
        
        # Send response (split if too long)
        if len(response) > 4096:
            # Split long messages
            for i in range(0, len(response), 4096):
                chunk = response[i:i+4096]
                await update.message.reply_text(
                    chunk,
                    parse_mode=ParseMode.MARKDOWN
                )
        else:
            await update.message.reply_text(
                response,
                parse_mode=ParseMode.MARKDOWN
            )
            
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        await update.message.reply_text(ERROR_MESSAGES["invalid_token"])
        
    except TimeoutError:
        logger.error("API timeout")
        await update.message.reply_text(ERROR_MESSAGES["api_timeout"])
        
    except Exception as e:
        logger.error(f"Error processing message: {e}", exc_info=True)
        
        # Try to determine error type
        error_str = str(e).lower()
        if "rate" in error_str or "limit" in error_str:
            await update.message.reply_text(ERROR_MESSAGES["rate_limit"])
        elif "timeout" in error_str:
            await update.message.reply_text(ERROR_MESSAGES["api_timeout"])
        elif "auth" in error_str or "key" in error_str or "token" in error_str:
            await update.message.reply_text(ERROR_MESSAGES["invalid_token"])
        else:
            await update.message.reply_text(ERROR_MESSAGES["unknown_error"])


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle errors in the dispatcher."""
    logger.error(f"Exception while handling an update: {context.error}", exc_info=True)


def setup_handlers(application: Application) -> None:
    """Register all handlers with the application.
    
    Args:
        application: Telegram bot application instance
    """
    # Command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("clear", clear_command))
    application.add_handler(CommandHandler("prompt", prompt_command))
    
    # Message handler for text messages (not commands)
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )
    
    # Error handler
    application.add_error_handler(error_handler)
    
    logger.info("Handlers registered successfully")
