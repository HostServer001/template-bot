import os
import re
import hashlib
from urllib.parse import quote

from ..core import bot
from ..messages import home_message
from ..buttons import home_buttons
from ..helper_functions import upload_to_tmpfiles,upload_to_myserver
from requests.exceptions import ConnectionError

from ...configurations import config

from telethon import events
from telethon import utils
from telethon.events import CallbackQuery
from telethon.tl.types import (
    KeyboardButtonSimpleWebView,
    ReplyKeyboardMarkup, 
    KeyboardButtonRow
    )
from telethon.tl.types import MessageMediaPhoto, MessageMediaDocument


@bot.on(events.NewMessage(incoming = True, pattern = "/start"))
async def start(event):
    chat = event.chat_id
    sender = await event.get_sender()
    name = sender.first_name
    sender_id = sender.id
    await bot.send_message(
        chat,
        message = home_message(sender_id,name),
        buttons = home_buttons
    )

@bot.on(CallbackQuery(data = re.compile(b"home_section")))
async def home_section_callback(event):
    sender = await event.get_sender()
    name = sender.first_name
    sender_id = sender.id
    await event.edit(
        home_message(sender_id,name),
        buttons = home_buttons
    )


@bot.on(events.NewMessage(incoming=True,func=lambda e: e.photo))
async def add_template_handler(event):
    sender = await event.get_sender()
    user_id = sender.id
    if user_id in config.pending_submissions:
        await bot.send_message(
            user_id,
            "⛔"
        )
        await event.reply(
            "You have a pending submission please give it a name, sumbit it or cancel it"
            )
        return
    response = await event.reply(
        "Uploading..."
        "Wait for the the button to pop"
        )
    image_url = None

    save_folder = "saved_templates"
    os.makedirs(save_folder, exist_ok=True)

    photo_bytes = await event.download_media(bytes)
    
    try:
        image_url = upload_to_myserver(photo_bytes, config.file_server_url)
    except ConnectionError:
        await response.edit("Failed to upload, please upload again")
        return

    md5_hash = hashlib.md5(image_url.encode('utf-8')).hexdigest()
    file_name = f"{md5_hash}.jpg"
    file_path = os.path.join(save_folder, file_name)

    with open(file_path, "wb") as f:
        f.write(photo_bytes)

    base_url = config.mini_app_url

    if image_url:
        encoded = quote(image_url, safe='')
        base_url += f"&image_url={encoded}"


    markup = ReplyKeyboardMarkup(
        rows=[KeyboardButtonRow(buttons=[
            KeyboardButtonSimpleWebView(
                text="🎨 Open Builder",
                url=base_url
            )
        ])],
        resize=True
    )
    await response.delete()
    await event.reply("Build your meme template 👇", buttons=markup)
