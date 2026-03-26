"""
This module handles user interactions for template submissions, including
confirmation and cancellation of submissions.
"""

import os
import re
from datetime import datetime as dt
from datetime import timezone as tz

from ..core import bot
from ..buttons import usr_template_conform_buttons, okay_button
from ..helper_functions import send_to_staff
from ..messages import usr_confirm_message, usr_cancel_message

from ...configurations import config
from ...data_base_manager import template_db

from telethon import events
from telethon.events import CallbackQuery

@bot.on(events.NewMessage(func=lambda e: config.user_state.get(e.sender_id)))
async def name_handler(event):
    """
    Handles new messages from users who are in the process of namming a template.
    Prompts the user to confirm the name of the template.

    Args:
        event: The event object containing the user's message and metadata.
    """
    if not event.message.media:
        await event.reply(
            f"{event.text} name of the template?",
            buttons = usr_template_conform_buttons
        )

# - end mini app data lisnter

# - start usr_template_conform_buttons callback listners
@bot.on(CallbackQuery(data=re.compile(b"usr_submit")))
async def user_confirm_callback(event):
    """
    Handles the callback when a user confirms their template submission.
    Submits the template to staff for review and updates the database.

    Args:
        event: The callback query event triggered by the user's confirmation.
    """
    user_id = event.sender_id
    data = config.pending_submissions.get(user_id)

    if not data:
        await event.answer("⚠️ Session expired. Please start over.", alert=True)
        return

    await event.answer("✅ Submitting...")

    sender = await event.get_sender()

    await send_to_staff(data, bot, user_id, sender)

    approval_dict = config.pending_submissions[user_id]
    approval_dict["status"] = "under_review"
    approval_dict["upload_date"] = dt.now(tz.utc)
    approval_dict["uploader"] = user_id

    await template_db.add(approval_dict["image_hash"], approval_dict)

    if user_id in config.pending_submissions:
        del config.pending_submissions[user_id]
        
    if user_id in config.user_state:
        del config.user_state[user_id]

    await event.edit(
        usr_confirm_message,
        buttons = okay_button
    )

@bot.on(CallbackQuery(data=re.compile(b"usr_cancel")))
async def user_cancel_callback(event):
    """
    Handles the callback when a user cancels their template submission.
    Removes the pending submission and cleans up associated files.

    Args:
        event: The callback query event triggered by the user's cancellation.
    """
    user_id = event.sender_id
    img_hash = config.pending_submissions[user_id]["image_hash"]
    os.remove(
        f"saved_templates/{img_hash}.jpg"
    )
    if user_id in config.pending_submissions:
        del config.pending_submissions[user_id]
        
    if user_id in config.user_state:
        del config.user_state[user_id]

    await event.answer("Cancelled.")
    await event.edit(
        usr_cancel_message,
        buttons = okay_button
    )