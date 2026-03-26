import json
import pprint

from ..core import bot
from ..messages import post_capture_message
from ..helper_functions import get_pil_image_buffer,send_to_staff

from ...data_base_manager import template_db
from ...configurations import config
from ...image_manipulation import make_zones
from telethon.tl.types import (
    UpdateNewMessage, 
    MessageService, 
    MessageActionWebViewDataSentMe,
    ReplyKeyboardHide
    )

from telethon import events

@bot.on(events.Raw(UpdateNewMessage))
async def mini_app_data_handler(update):
    msg = update.message

    if not isinstance(msg, MessageService):
        return
    if not isinstance(msg.action, MessageActionWebViewDataSentMe):
        return

    data = json.loads(msg.action.data)
    if data["uploader"]:
        zoned_img = make_zones(data)
        img_buf = get_pil_image_buffer(zoned_img)
        await bot.send_message(
            msg.peer_id,
            message = "Edit done",
            file = img_buf,
            buttons = ReplyKeyboardHide()
            )

        data_old = await template_db.get(data["image_hash"])
        data_old["text_zones"] = data["text_zones"] # pyright: ignore[reportOptionalSubscript]
        await template_db.update(data["image_hash"],data_old) # pyright: ignore[reportArgumentType]
        sender = await bot.get_entity(int(data["uploader"]))
        await send_to_staff(data, bot, data["uploader"], sender)

    else:
        # pprint.pprint(data)
        # template_photo = open(f"saved_templates/{data["image_hash"]}.jpg","rb")

        user_id = msg.peer_id.user_id # pyright: ignore[reportAttributeAccessIssue]
        

        config.pending_submissions[user_id] = data

        zoned_img = make_zones(data)
        img_buf = get_pil_image_buffer(zoned_img)

        config.user_state[user_id] = "tmp_name"
        await bot.send_message(
            msg.peer_id,
            message = post_capture_message,
            file = img_buf,
            buttons = ReplyKeyboardHide()
            )