
import asyncio
import os
from typing import Optional

from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
)
from telegram.constants import ChatType
from telegram.ext import (
    ApplicationBuilder, CommandHandler, ContextTypes,
    CallbackQueryHandler, ChatMemberHandler,
)
from telegram.error import RetryAfter, TimedOut, BadRequest

from .config import BOT_TOKEN, BOT_NAME, BOT_USERNAME, MAX_DELETE_PER_CLEAN, MAX_DELETE_PER_CLEANALL, CONCURRENCY, DELETE_SLEEP_SECS, ERROR_BACKOFF_SECS
from .texts import dm_welcome, group_start, help_text, missing_perms_text, confirm_cleanall, clean_done, nothing_to_do
from .permissions import bot_has_delete_rights, user_can_delete
from .utils import extract_message_id_from_text

def add_to_group_keyboard() -> InlineKeyboardMarkup:
    url = f"https://t.me/{BOT_USERNAME}?startgroup=true"
    return InlineKeyboardMarkup([[InlineKeyboardButton("➕ Add me to a group", url=url)]])

def confirm_cleanall_keyboard(requester_id: int, chat_id: int) -> InlineKeyboardMarkup:
    data_clean = f"cleanall:confirm:{chat_id}:{requester_id}"
    data_cancel = f"cleanall:cancel:{chat_id}:{requester_id}"
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🧹 Clean", callback_data=data_clean),
         InlineKeyboardButton("✖️ Cancel", callback_data=data_cancel)]
    ])

async def _delete_message_safe(context: ContextTypes.DEFAULT_TYPE, chat_id: int, message_id: int) -> bool:
    try:
        await context.bot.delete_message(chat_id, message_id)
        if DELETE_SLEEP_SECS:
            await asyncio.sleep(DELETE_SLEEP_SECS)
        return True
    except BadRequest:
        return False
    except RetryAfter as e:
        await asyncio.sleep(float(getattr(e, "retry_after", ERROR_BACKOFF_SECS)) or ERROR_BACKOFF_SECS)
        return await _delete_message_safe(context, chat_id, message_id)
    except TimedOut:
        await asyncio.sleep(ERROR_BACKOFF_SECS)
        return await _delete_message_safe(context, chat_id, message_id)

async def purge_from(context: ContextTypes.DEFAULT_TYPE, chat_id: int, start_msg_id: int, max_delete: int) -> int:
    count = 0
    sem = asyncio.Semaphore(CONCURRENCY)

    async def worker(mid: int):
        nonlocal count
        async with sem:
            ok = await _delete_message_safe(context, chat_id, mid)
            if ok:
                count += 1

    tasks = [asyncio.create_task(worker(mid)) for mid in range(start_msg_id, start_msg_id + max_delete)]
    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)
    return count

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type == ChatType.PRIVATE:
        user = update.effective_user
        await update.effective_message.reply_text(
            dm_welcome(user.first_name or "there"),
            parse_mode="Markdown",
            reply_markup=add_to_group_keyboard(),
            disable_web_page_preview=True,
        )
    else:
        await update.effective_message.reply_text(group_start())

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(help_text(), parse_mode="Markdown")

async def clean(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    msg = update.effective_message
    user = update.effective_user

    if not await user_can_delete(chat, user.id):
        await msg.reply_text("Only admins with *Delete messages* can use /clean.", parse_mode="Markdown")
        return
    if not await bot_has_delete_rights(chat, context):
        await msg.reply_text(missing_perms_text(["Delete messages"]), parse_mode="Markdown")
        return

    start_id: Optional[int] = None
    if msg.reply_to_message:
        start_id = msg.reply_to_message.message_id
    else:
        text = msg.text or msg.caption or ""
        start_id = extract_message_id_from_text(text)

    if not start_id:
        await msg.reply_text("Reply to a message with /clean or include a Telegram message link.")
        return

    deleted = await purge_from(context, chat.id, start_id, MAX_DELETE_PER_CLEAN)
    if deleted:
        await msg.reply_text(clean_done(deleted), parse_mode="Markdown")
    else:
        await msg.reply_text(nothing_to_do())

async def cleanall(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    msg = update.effective_message
    user = update.effective_user

    if not await user_can_delete(chat, user.id):
        await msg.reply_text("Only admins with *Delete messages* can use /cleanall.", parse_mode="Markdown")
        return
    if not await bot_has_delete_rights(chat, context):
        await msg.reply_text(missing_perms_text(["Delete messages"]), parse_mode="Markdown")
        return

    kb = confirm_cleanall_keyboard(user.id, chat.id)
    await msg.reply_text(confirm_cleanall(), parse_mode="Markdown", reply_markup=kb)

async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data or ""

    try:
        action, decision, chat_id_str, requester_str = data.split(":", 3)
    except ValueError:
        return
    if action != "cleanall":
        return

    chat_id = int(chat_id_str)
    requester_id = int(requester_str)

    if q.from_user.id != requester_id:
        await q.edit_message_text("Only the requesting admin can confirm this action.")
        return

    chat = await context.bot.get_chat(chat_id)
    if decision == "cancel":
        await q.edit_message_text("Cancelled.")
        return

    if not await user_can_delete(chat, requester_id):
        await q.edit_message_text("You no longer have delete rights.")
        return
    if not await bot_has_delete_rights(chat, context):
        await q.edit_message_text(missing_perms_text(["Delete messages"]), parse_mode="Markdown")
        return

    command_msg_id = q.message.message_id
    start_from = max(1, command_msg_id - MAX_DELETE_PER_CLEANALL)
    deleted = await purge_from(context, chat.id, start_from, MAX_DELETE_PER_CLEANALL + 200)
    if deleted:
        await q.edit_message_text(clean_done(deleted), parse_mode="Markdown")
    else:
        await q.edit_message_text(nothing_to_do())

async def on_my_chat_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
        return
    has = await bot_has_delete_rights(chat, context)
    if not has:
        await context.bot.send_message(chat.id, missing_perms_text(["Delete messages"]), parse_mode="Markdown")

def main():
    token = BOT_TOKEN or os.getenv("BOT_TOKEN", "")
    if not token:
        raise SystemExit("BOT_TOKEN is required. Set it via environment variable.")

    app = ApplicationBuilder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("clean", clean))
    app.add_handler(CommandHandler("cleanall", cleanall))
    app.add_handler(CallbackQueryHandler(on_callback, pattern=r"^cleanall:"))
    app.add_handler(ChatMemberHandler(on_my_chat_member, ChatMemberHandler.MY_CHAT_MEMBER))

    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
