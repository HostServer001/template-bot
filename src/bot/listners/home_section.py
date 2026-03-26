import pprint
import re

from ..core import bot
from ..buttons import back_to_home_button
from ..messages import (
    process_template_dict,
    formated_stats,
    format_leaderboard,
    no_upload_message,
    leaderboard_err_msg,
    rewards_msg,
    info_msg
    )

from ...configurations import config
from ...data_base_manager import template_db,leaderboard_db

from telethon.events import CallbackQuery


@bot.on(CallbackQuery(data=re.compile(b"my_templates")))
async def my_templates(event):
    sender = await event.get_sender()
    sender_id = sender.id
    result = await template_db.search("uploader", sender_id)
    msg, hashes = process_template_dict(result)
    try:
        res = await bot.send_message(
            sender_id,
            message = msg,
            file=[open(f"saved_templates/{i}.jpg", "rb") for i in hashes]
        )
    except TypeError:
        await event.edit(
            no_upload_message,
            buttons = back_to_home_button
        )

@bot.on(CallbackQuery(data=re.compile(b"my_stats")))
async def my_stats(event):
    sender = await event.get_sender()
    sender_id = sender.id
    try:
        result_1 = await template_db.search("uploader", sender_id)
        result_2 = await leaderboard_db.get(sender_id)
        result_3 = await template_db.get()

        msg = await formated_stats(
            sender=sender,
            result_1=result_1,
            result_2=result_2, # pyright: ignore[reportArgumentType]
            result_3=result_3, # pyright: ignore[reportArgumentType]
        )

        await event.edit(
            msg,
            buttons = back_to_home_button
            )
    except AttributeError:
        await event.edit(
            no_upload_message,
            buttons = back_to_home_button
        )

@bot.on(CallbackQuery(data=re.compile(b"leader_board")))
async def leaderboard(event):
    sender = await event.get_sender()
    sender_id = sender.id
    try:
        msg = await format_leaderboard(sender_id)
        await event.edit(
            msg,
            buttons=back_to_home_button
        )
    except IndexError:
        await event.edit(
            leaderboard_err_msg,
            buttons = back_to_home_button
        )

@bot.on(CallbackQuery(data=re.compile(b"rewards")))
async def rewards(event):
    msg = rewards_msg
    await event.edit(
        msg,
        buttons=back_to_home_button
    )


@bot.on(CallbackQuery(data=re.compile(b"info")))
async def info(event):
    if config.info_msg_id:
        host_msg = await bot.get_messages("csdjvknekvnekvn", ids=config.info_msg_id)
    else:
        host_msg = await bot.send_message(
            config.staff_group_id,
            file = open("res/info_v3.mp4","rb")
                )
        config.info_msg_id = host_msg.id # pyright: ignore[reportAttributeAccessIssue]

    msg = info_msg
    await event.respond(
        msg,
        file = host_msg.media, # type: ignore
        # buttons=back_to_home_button
    )


@bot.on(CallbackQuery(data=re.compile(b"credits")))
async def credits(event):
    msg = """
Thanks to

@tgats,
@J_K_Here,
and all the @meme community
"""
    await event.answer(
        msg,
        alert = True

    )