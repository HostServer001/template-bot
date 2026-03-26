import traceback
from telethon import TelegramClient,events

from ..configurations import config
from ..logger import logger

import traceback
from telethon import TelegramClient, events

class TemplateBot(TelegramClient):
    """
    A custom Telegram bot client for handling meme template submissions.
    
    This class extends the TelegramClient to provide additional functionality
    for logging and error handling specific to the meme template bot.
    """
    def on(self, event): # pyright: ignore[reportIncompatibleMethodOverride]
        """
        Decorator for registering event handlers with logging and error handling.
        
        Args:
            event: The event type to listen for.
        
        Returns:
            A decorator function that wraps the event handler with logging and error handling.
        DevNote:
            This decorator logs all the lisnter fucntions, mini_app_data_handler uses raw telethon
            event. Every time users put somthing mini_app_data_handler will be logged this should not 
            be considered as undefined behaviour
        """
        def decorator(func):
            async def wrapper(e):
                username = "unknown"
                try:
                    if hasattr(e, "get_sender"):
                        sender = await e.get_sender()
                        username = sender.username or sender.first_name or str(sender.id)
                    logger.info(f"{username} triggered `{func.__name__}`")
                    await func(e)
                except events.StopPropagation:
                    raise
                except Exception as err:
                    tb = traceback.format_exc()
                    logger.error(f"Error in `{func.__name__}` (triggered by {username}): {err}\n{tb[-1000:]}")
            self.add_event_handler(wrapper, event)
            return wrapper
        return decorator

bot = TemplateBot(
    "session_name", 
    config.api_id,  # pyright: ignore[reportArgumentType]
    config.api_hash # pyright: ignore[reportArgumentType]
    )