"""
DevNote: Maximum messages that bot sends can be found here
"""

from datetime import datetime, timezone
from ..data_base_manager import leaderboard_db
from .core import bot

no_upload_message = """
You have not uploaded anything!!

Upload some meme templates to show here.

Start your journey to become a templatelord!
"""

leaderboard_err_msg = """
Looks like no one got any crowns.

Submit your template and get it approved
to see your name here
"""

info_msg = """
This Bot is very similar to memefarm bot.

In memefarm bot you have to submit memes
Here you have to submit meme templates.

The caption where the text will come will be your choice.
See the above to know how to use meme builder mini app.
"""

rewards_msg = """
💸 Rewards

How to earn rewards? 
Every accepted meme awards you with 👑 crowns. 
The users who accumulate the most crowns at the end of every month will be rewarded with Telegram Stars⭐️!
"""

def home_message(sender_id,first_name):

    mention = f"tg://user?id={sender_id}"
    message = f"""
🦙 Hey, [{first_name}]({mention})!

Don't miss out on this chance! The @meme community is waiting for you! 🔥

Send your meme template as image, layout the caption space in meme builder,
name your template and submit it!!

Click Info button for video tutorial.

Every template is a step towards becoming the next legendary 🦙 Templatelord!
"""
    return message

def process_template_dict(templates: dict) -> tuple[str, list]:
    now = datetime.now(timezone.utc)

    counts = {"under_review": 0, "accepted": 0, "rejected": 0}
    for t in templates.values():
        status = t.get("status", "")
        if status in counts:
            counts[status] += 1

    status_emoji = {
        "under_review": "⏳",
        "accepted":     "🟢",
        "rejected":     "🔴",
    }
    status_label = {
        "under_review": "Under Review",
        "accepted":     "Accepted",
        "rejected":     "Not Accepted",
    }

    lines = [
        "🖼️ My Templates",
        f"⏳ Under Review: {counts['under_review']}",
        f"🟢 Accepted: {counts['accepted']}",
        f"🔴 Not Accepted: {counts['rejected']}",
        "From newest to oldest (up to 10):",
    ]

    sorted_templates = sorted(
        templates.values(),
        key=lambda t: t["upload_date"],
        reverse=True
    )[:10]

    image_hashes = []

    for t in sorted_templates:
        status = t.get("status", "")
        emoji = status_emoji.get(status, "❓")
        label = status_label.get(status, status)

        delta = now - t["upload_date"]
        total_seconds = int(delta.total_seconds())
        if total_seconds < 3600:
            age = f"{total_seconds // 60}m ago"
        elif total_seconds < 86400:
            age = f"{total_seconds // 3600}h ago"
        else:
            age = f"{total_seconds // 86400}d ago"

        lines.append(f"• {emoji} {label} – {age}")
        image_hashes.append(t["image_hash"])

    return str("\n".join(lines)), image_hashes

async def formated_stats(sender, result_1: dict, result_2: dict, result_3: dict) -> str:

    username = sender.username or sender.first_name or str(sender.id)
    oldest = min(result_1.values(), key=lambda t: t["upload_date"], default=None)
    joined = oldest["upload_date"].strftime("%d.%m.%Y") if oldest else None
    sender_id = sender.id


    total_uploaded = len(result_1)
    total_accepted = sum(1 for t in result_1.values() if t.get("status") == "accepted")
    accepted_rate = round((total_accepted / total_uploaded) * 100) if total_uploaded else 0


    crowns_monthly = result_2.get("current_month")
    crowns_alltime = result_2.get("total_crowns")

    total_memes = len(result_3)
    total_accepted_global = sum(1 for t in result_3.values() if t.get("status") == "accepted")
    avg_accepted_rate = round((total_accepted_global / total_memes) * 100) if total_memes else 0
    total_users = len({t["uploader"] for t in result_3.values() if "uploader" in t})


    all_lb = await leaderboard_db.get()
    # sorted_lb = sorted(all_lb.values(), key=lambda x: x.get("total_crowns", 0), reverse=True)
    user_ids = [uid for uid in all_lb] # pyright: ignore[reportOptionalIterable]
    sorted_ids = sorted(user_ids, key=lambda uid: all_lb[uid].get("total_crowns", 0), reverse=True) # pyright: ignore[reportOptionalSubscript]
    rank = next((i + 1 for i, uid in enumerate(sorted_ids) if uid == sender_id), None)
    leaderboard_str = f"Top {round((rank / total_users) * 100)}%" if rank and total_users else None

    lines = ["📊 My Stats"]
    lines.append(f"👤 Username: [{sender.first_name}](tg://user?id={sender_id})")
    if joined:
        lines.append(f"🗓️ Joined: {joined}")
    lines.append(f"📤 Templates Uploaded: {total_uploaded}")
    lines.append(f"✅ Templates Accepted: {total_accepted}")
    lines.append(f"🎯 Accepted Rate: {accepted_rate}%")
    lines.append("")
    if crowns_monthly is not None:
        lines.append(f"👑 Crowns Monthly: {crowns_monthly}")
    if crowns_alltime is not None:
        lines.append(f"👑 Crowns All-Time: {crowns_alltime}")
    if leaderboard_str:
        lines.append(f"🏆 Leaderboard: {leaderboard_str}")
    lines.append("")
    lines.append(f"🌐 Total Users: {total_users:,}")
    lines.append(f"🌐 Total Templates Uploaded: {total_memes:,}")
    lines.append(f"🌐 Avg. Accepted Rate: {avg_accepted_rate}%")

    return str("\n".join(lines))

async def format_leaderboard(sender_id: int) -> str:
    from datetime import datetime, timezone
    from calendar import monthrange

    all_lb = await leaderboard_db.get()

    sorted_lb = sorted(all_lb.items(), key=lambda x: x[1].get("current_month", 0), reverse=True) # pyright: ignore[reportOptionalMemberAccess]

    caller_rank = next((i + 1 for i, (uid, _) in enumerate(sorted_lb) if uid == sender_id), None)

    top_15 = sorted_lb[:15]

    uids_to_fetch = {uid for uid, _ in top_15}
    if caller_rank and caller_rank > 15:
        uids_to_fetch.add(sender_id)

    async def get_name(uid):

        user = await bot.get_entity(int(uid))
        return f"[{user.first_name}](tg://user?id={uid})" # pyright: ignore[reportAttributeAccessIssue]


    name_map = {uid: await get_name(uid) for uid in uids_to_fetch}

    now = datetime.now(timezone.utc)
    month_name = now.strftime("%B")
    last_day = monthrange(now.year, now.month)[1]
    next_month = (now.replace(day=1) + __import__("datetime").timedelta(days=32)).replace(day=1)
    reset_date = next_month.strftime("%B %d, %Y")

    memelord_id, _ = sorted_lb[0]
    memelord_name = name_map.get(memelord_id) or await get_name(memelord_id)

    lines = [
        f"🏆 Leaderboard {month_name}",
        f"Resets: {reset_date}",
        f"🦙 Templatelord: {memelord_name}",
        "",
        "Top Monthly",
    ]

    def medal(rank):
        return {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, "🏅")

    for i, (uid, data) in enumerate(top_15):
        rank = i + 1
        name = name_map.get(uid, str(uid))
        crowns = data.get("current_month", 0)
        lines.append(f"{medal(rank)} {rank}. {name} 👑 {crowns} crowns")

    if caller_rank and caller_rank > 15:
        caller_data = all_lb[sender_id] # pyright: ignore[reportOptionalSubscript]
        caller_name = name_map.get(sender_id, str(sender_id))
        caller_crowns = caller_data.get("current_month", 0)
        lines.append("...")
        lines.append(f"🏅 {caller_rank}. {caller_name} 👑 {caller_crowns} crowns")

    lines.append("")
    lines.append("Join the ranks of the legendary! Upload templates, earn crowns, and embark on your journey to become the next 🦙 Templatelord! Every Template is a step toward greatness!")

    return str("\n".join(lines))

launch_mini_app_message = """
🚀 Launch the Mini App below to get started!
Capture your meme template and submit it to the community. 🎨
"""

post_capture_message = """
Captured layout succefully!
Please give a name to your template. 👇
"""

usr_confirm_message = """
✅ Your submission has been sent to staff for review.
We'll notify you once it's been approved. Stay tuned! 🦙
"""

usr_cancel_message = """
❌ Submission cancelled.
Feel free to start over whenever you're ready! 🔄
"""

def staff_message(sender_id, sender_entity, data):
    name = getattr(sender_entity, 'first_name', '') or str(sender_id)
    username = getattr(sender_entity, 'username', None)
    mention = f"@{username}" if username else f"tg://user?id={sender_id}"
    message = f"""
📋 New submission from [{name}]({mention})
The above image is preview(compressed version of original template)

[{data["image_hash"]}|{sender_id}]
"""
    return message


accepted_message_user = """
Template Reviewed:

🎉 Congratulations ! 
Your template has been accepted!
It's now live in the @meme community.

You're one step closer to becoming a legendary 🦙 Templatelord!
👑 +20 crowns
"""

rejected_message_user = """
Template Reviewed:

😔 Your template was not accepted this time.

Don't give up — review the guidelines and try again! 🦙
👑 +0 crowns
"""


accepted_message_staff = """
✅ Template has been approved and published to the community.
"""

rejected_message_staff = """
❌ Template has been disapproved and the user has been notified.
"""