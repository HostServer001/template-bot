from telethon import Button
from ..configurations import config

# Home section buttons for the main menu
home_buttons = [
    (Button.inline("My Templates", data="my_templates"),Button.inline("My Stats", data="my_stats")),
    (Button.inline("Leaderboard",data="leader_board"),Button.inline("Rewards",data="rewards")),
    (Button.inline("Info",data="info"),Button.inline("Credits",data="credits"))
]


# Buttons for staff to approve, edit, or reject a template
staff_primary_buttons = [
    Button.inline(text="✅",data="template_approved"),
    Button.inline(text="✏️",data="template_edit"),
    Button.inline(text="❌",data="template_rejected")
]

# Buttons for users to confirm or cancel their template submission after they give name
usr_template_conform_buttons = [
    Button.inline("✅ Submit",data="usr_submit"),
    Button.inline("❌ Cancel",data="usr_cancel")
]

# Button for users to acknowledge a message and return to the home section
okay_button = [
    Button.inline("Okay!",data="home_section")
]

# Button to return to the home section
back_to_home_button = [
    (Button.inline("‹ Back",data="home_section"),)
]