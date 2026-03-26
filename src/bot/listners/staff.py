import os
import re
import hashlib
from urllib.parse import quote


from ..core import bot
from ..buttons import okay_button
from ..helper_functions import custom_message_parser,upload_to_myserver,get_pil_image_buffer
from ..messages import (
    accepted_message_user,
    accepted_message_staff,
    rejected_message_user,
    rejected_message_staff
)

from ...configurations import config
from ...data_base_manager import template_db,leaderboard_db
from ...image_manipulation import make_zones

from telethon import Button
from telethon.events import CallbackQuery
from telethon.tl.types import MessageEntitySpoiler
from telethon.tl.types import (
    KeyboardButtonSimpleWebView,
    ReplyKeyboardMarkup, 
    KeyboardButtonRow
    )

# - start staff_primary_buttons lisnters
@bot.on(CallbackQuery(data=re.compile(b"template_approved")))
async def template_approved_callback(event):
    msg = await event.get_message()

    img_hash,uploader = custom_message_parser(msg.message)
    current_dict = await template_db.get(img_hash)
    current_dict["status"] = "accepted" # pyright: ignore[reportOptionalSubscript]
    lb_data = await leaderboard_db.get(uploader) # pyright: ignore[reportArgumentType]

    if lb_data:
        lb_data["total_crowns"] += 20
        lb_data["current_month"] += 20
        lb_data["total_uploads"] += 1
        await leaderboard_db.update(uploader,lb_data) # pyright: ignore[reportArgumentType]
    else:
        lb_data = {
            "total_crowns":20,
            "current_month":20,
            "total_uploads":1
        }
        await leaderboard_db.add(uploader,lb_data) # pyright: ignore[reportArgumentType]


    await template_db.update(img_hash,current_dict) # pyright: ignore[reportArgumentType]

    await event.edit(
        accepted_message_staff,
    )
    
    zoned_img = make_zones(await template_db.get(img_hash))
    img_buf = get_pil_image_buffer(zoned_img)

    await bot.send_message(
        uploader, # pyright: ignore[reportArgumentType]
        message = accepted_message_user,
        file = img_buf,
        buttons = okay_button,
        formatting_entities=[
        MessageEntitySpoiler(
            offset=20,
            length=len(accepted_message_user)-20+2
        )
        ]
    )


@bot.on(CallbackQuery(data=re.compile(b"template_rejected")))
async def template_rejected_callback(event):
    msg = await event.get_message()

    img_hash,uploader = custom_message_parser(msg.message)

    current_dict = await template_db.get(img_hash)
    current_dict["status"] = "rejected" # pyright: ignore[reportOptionalSubscript]
    
    await template_db.update(img_hash,current_dict) # pyright: ignore[reportArgumentType]

    lb_data = await leaderboard_db.get(uploader) # pyright: ignore[reportArgumentType]
    
    if lb_data:
        lb_data["total_uploads"] += 1
        await leaderboard_db.update(uploader,lb_data) # pyright: ignore[reportArgumentType]
    else:
        lb_data = {
            "total_crowns":0,
            "current_month":0,
            "total_uploads":1
        }
        await leaderboard_db.add(uploader,lb_data) # pyright: ignore[reportArgumentType]

    await event.edit(
        rejected_message_staff,

    )
    zoned_img = make_zones(await template_db.get(img_hash))
    img_buf = get_pil_image_buffer(zoned_img)

    await bot.send_message(
        uploader, # pyright: ignore[reportArgumentType]
        message = rejected_message_user,
        file = img_buf,
        buttons = okay_button,
        formatting_entities=[
        MessageEntitySpoiler(
            offset=20,
            length=len(rejected_message_user)-20+2
        )
        ]
    )



@bot.on(CallbackQuery(data=re.compile(b"template_edit")))
async def template_edit_callback(event):
    sender = await event.get_sender()
    msg = await event.get_message()
    img_hash, uploader = custom_message_parser(msg.message)

    file_path = f"saved_templates/{img_hash}.jpg"
    if not os.path.exists(file_path):
        await event.answer("⚠️ Template file not found locally.", alert=True)
        return

    with open(file_path, "rb") as f:
        photo_bytes = f.read()

    response = await event.answer("Starting Edit...")

    try:
        image_url = upload_to_myserver(photo_bytes, config.file_server_url)
    except ConnectionError:
        await event.edit("Failed to upload")
        return

    base_url = config.mini_app_url
    encoded = quote(image_url, safe='')
    base_url += f"&image_url={encoded}&image_hash={img_hash}&uploader={uploader}"

    markup = ReplyKeyboardMarkup(
        rows=[KeyboardButtonRow(buttons=[
            KeyboardButtonSimpleWebView(
                text="🎨 Edit Zones",
                url=base_url
            )
        ])],
        resize=True
    )

    sender = await event.get_sender()
    sender_name = sender.first_name
    sender_id = sender.id
    
    # await response.delete()
    msg = f"""
[{sender_name}](tg://user?id={sender_id})
Please meet me in dm for editing.
"""
    await event.edit(
        msg
    )
    await bot.send_message(
        sender.id,
        "Edit the zones for this template 👇",
        buttons=markup
    )


    # await event.delete()