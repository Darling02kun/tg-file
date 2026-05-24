#(©)Codexbotz

from aiohttp import web
from plugins import web_server

import pyromod.listen
from pyrogram import Client
from pyrogram.enums import ParseMode
import sys
from datetime import datetime

from config import API_HASH, APP_ID, LOGGER, TG_BOT_TOKEN, TG_BOT_WORKERS, FORCE_SUB_CHANNELS, FORCE_SUB_CONFIG, CHANNEL_ID, PORT

class Bot(Client):
    def __init__(self):
        super().__init__(
            name="Bot",
            api_hash=API_HASH,
            api_id=APP_ID,
            plugins={
                "root": "plugins"
            },
            workers=TG_BOT_WORKERS,
            bot_token=TG_BOT_TOKEN
        )
        self.LOGGER = LOGGER

    async def start(self):
        await super().start()
        usr_bot_me = await self.get_me()
        self.uptime = datetime.now()

        # Use manually provided invite links from config
        self.invitelinks = []
        for channel_id in FORCE_SUB_CHANNELS:
            if channel_id in FORCE_SUB_CONFIG:
                self.invitelinks.append(FORCE_SUB_CONFIG[channel_id])
                self.LOGGER(__name__).info(f"Using provided invite link for channel {channel_id}")
            else:
                self.LOGGER(__name__).warning(f"No invite link found in config for channel {channel_id}")
                # Fallback to public URL format if no link provided
                fallback_link = f"https://t.me/c/{str(channel_id).replace('-100', '')}"
                self.invitelinks.append(fallback_link)
        
        if not self.invitelinks:
            self.LOGGER(__name__).error("No valid force subscription channels configured.")
            self.LOGGER(__name__).info("\nBot Stopped. Please configure FORCE_SUB_CONFIG in your environment variables.")
            sys.exit(1)
        try:
            db_channel = await self.get_chat(CHANNEL_ID)
            self.db_channel = db_channel
            test = await self.send_message(chat_id = db_channel.id, text = "Test Message")
            await test.delete()
        except Exception as e:
            self.LOGGER(__name__).warning(e)
            self.LOGGER(__name__).warning(f"Make Sure bot is Admin in DB Channel, and Double check the CHANNEL_ID Value, Current Value {CHANNEL_ID}")
            self.LOGGER(__name__).info("\nBot Stopped. Join https://t.me/CodeXBotzSupport for support")
            sys.exit()

        self.set_parse_mode(ParseMode.HTML)
        self.LOGGER(__name__).info("Bot Running..! Created by https://t.me/CodeXBotz")
        self.username = usr_bot_me.username
        #web-response
        app = web.AppRunner(await web_server())
        await app.setup()
        bind_address = "0.0.0.0"
        await web.TCPSite(app, bind_address, PORT).start()

    async def stop(self, *args):
        await super().stop()
        self.LOGGER(__name__).info("Bot stopped.")
