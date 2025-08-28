
from .config import BOT_NAME, EMOJI_WAVE, EMOJI_BROOM, EMOJI_ROCKET, EMOJI_WARNING

def dm_welcome(user_first: str) -> str:
    return (
        f"{EMOJI_WAVE} Welcome {user_first}!\n\n"
        f"**{BOT_NAME}** keeps your chats tidy. {EMOJI_BROOM}\n"
        f"- Reply `/clean` to a message to purge from there up to recent messages.\n"
        f"- Use `/cleanall` to wipe recent history after a quick confirmation.\n\n"
        f"{EMOJI_ROCKET} Add me to a group and grant *Delete messages*."
    )

def group_start() -> str:
    return (
        f"{EMOJI_BROOM} {BOT_NAME} is online — ready to keep this place clean.\n"
        f"Reply to any message with `/clean` or use `/cleanall` (admins only)."
    )

def help_text() -> str:
    return (
        "**Commands**\n"
        "/help — Show this help.\n"
        "/start — Check bot status.\n"
        "/clean — Reply to a message (or include a Telegram message link) to purge forward.\n"
        "/cleanall — Ask for confirmation to wipe recent chat (admins with delete rights)."
    )

def missing_perms_text(missing: list[str]) -> str:
    nice = ", ".join(missing) if missing else "Delete messages"
    return (
        f"{EMOJI_WARNING} I need admin permission(s) to work: **{nice}**.\n"
        f"Please grant *Delete messages* so I can clean efficiently."
    )

def confirm_cleanall() -> str:
    return (
        f"{EMOJI_WARNING} Are you sure you want to clean the whole recent chat?\n"
        "You won't be able to recover the messages."
    )

def clean_done(count: int) -> str:
    return f"{EMOJI_BROOM} Done. Deleted **{count}** messages."

def nothing_to_do() -> str:
    return "No messages could be deleted. (Check permissions or message age.)"
