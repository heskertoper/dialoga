from aiogram.filters import BaseFilter
from aiogram.types import Message
from bot.config import ADMIN_IDS


class IsAdmin(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        if message.from_user is None:
            return False
        if message.from_user.id in ADMIN_IDS:
            return True
        if message.chat.type != "private":
            member = await message.chat.get_member(message.from_user.id)
            return member.status in ("administrator", "creator")
        return False


class IsGroup(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        return message.chat.type in ("group", "supergroup")