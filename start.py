import logging
import logging.handlers
import os
import asyncio
from client import client
from settings import settings

token = settings.get('token')

log = logging.getLogger('start')

def setup_logging():
    formatter = logging.Formatter('%(asctime)s %(levelname)-8s %(name)s: %(message)s')

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    file_handler = logging.handlers.RotatingFileHandler(
        'bot.log', maxBytes=1024 * 1024, backupCount=3, encoding='utf-8'
    )
    file_handler.setFormatter(formatter)

    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(console_handler)
    root.addHandler(file_handler)

    # discord.py internal logging (gateway, heartbeat, HTTP errors, sync errors)
    logging.getLogger('discord').setLevel(logging.INFO)
    logging.getLogger('discord.http').setLevel(logging.WARNING)

async def main():
    setup_logging()
    log.info('Starting bot...')
    await client.setup_cogs()
    try:
        await client.start(token)
    except Exception:
        log.exception('Bot crashed')
        raise

if __name__ == "__main__":
    asyncio.run(main())