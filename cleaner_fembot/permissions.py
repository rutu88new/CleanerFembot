
from telegram import ChatMemberAdministrator, ChatMemberOwner

async def bot_has_delete_rights(chat, context) -> bool:
    me = await chat.get_member(context.bot.id)
    if isinstance(me, (ChatMemberAdministrator, ChatMemberOwner)):
        return bool(getattr(me, "can_delete_messages", False) or isinstance(me, ChatMemberOwner))
    return False

async def user_can_delete(chat, user_id: int) -> bool:
    member = await chat.get_member(user_id)
    if isinstance(member, ChatMemberOwner):
        return True
    if isinstance(member, ChatMemberAdministrator):
        return bool(getattr(member, "can_delete_messages", False))
    return False
