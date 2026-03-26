import asyncio
from .bot.core import bot
from .configurations import config

async def main():
    """
    Main entry point for the bot.
    
    This function initializes the bot with the provided token and starts
    listening for incoming events. The bot will run until it is manually
    disconnected or an error occurs.
    """
    await bot.start(
        bot_token = config.bot_token # type: ignore
    )
    await bot.run_until_disconnected() # pyright: ignore[reportGeneralTypeIssues]

asyncio.run(main())