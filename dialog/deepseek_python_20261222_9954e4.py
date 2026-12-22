from datetime import datetime, timedelta

from aiogram import Router, F
from aiogram.filters import Command, CommandObject
from aiogram.types import Message, ChatPermissions
from bot.database import db
from bot.utils.filters import IsAdmin, IsGroup

router = Router(name="moderation")
router.message.filter(IsGroup(), IsAdmin())

# ---------- Варны ----------
@router.message(Command("warn"))
async def cmd_warn(message: Message, command: CommandObject):
    if not message.reply_to_message:
        return await message.answer("Ответьте на сообщение пользователя")
    target = message.reply_to_message.from_user
    reason = command.args or "не указана"
    await db.add_warn(message.chat.id, target.id, reason)
    count = await db.get_warns(message.chat.id, target.id)
    await message.answer(
        f"⚠️ <b>{target.first_name}</b> получил предупреждение ({count})\n"
        f"Причина: {reason}"
    )


@router.message(Command("warns"))
async def cmd_warns(message: Message):
    target = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    count = await db.get_warns(message.chat.id, target.id)
    await message.answer(f"⚠️ У <b>{target.first_name}</b>: {count} предупреждений")


@router.message(Command("unwarn"))
async def cmd_unwarn(message: Message):
    if not message.reply_to_message:
        return await message.answer("Ответьте на сообщение пользователя")
    target = message.reply_to_message.from_user
    await db.clear_warns(message.chat.id, target.id)
    await message.answer(f"✅ Предупреждения <b>{target.first_name}</b> сняты")


# ---------- Мут / бан / кик ----------
@router.message(Command("mute"))
async def cmd_mute(message: Message, command: CommandObject):
    if not message.reply_to_message:
        return await message.answer("Ответьте на сообщение пользователя")
    target = message.reply_to_message.from_user
    try:
        minutes = int(command.args) if command.args else 60
    except ValueError:
        minutes = 60
    until = datetime.now() + timedelta(minutes=minutes)
    try:
        await message.chat.restrict(
            target.id,
            permissions=ChatPermissions(can_send_messages=False),
            until_date=until,
        )
        await message.answer(
            f"🔇 <b>{target.first_name}</b> замучен на {minutes} мин."
        )
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@router.message(Command("ban"))
async def cmd_ban(message: Message):
    if not message.reply_to_message:
        return await message.answer("Ответьте на сообщение пользователя")
    target = message.reply_to_message.from_user
    try:
        await message.chat.ban(target.id)
        await message.answer(f"🚫 <b>{target.first_name}</b> забанен")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@router.message(Command("kick"))
async def cmd_kick(message: Message):
    if not message.reply_to_message:
        return await message.answer("Ответьте на сообщение пользователя")
    target = message.reply_to_message.from_user
    try:
        await message.chat.ban(target.id)
        await message.chat.unban(target.id)
        await message.answer(f"👟 <b>{target.first_name}</b> кикнут")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@router.message(Command("purge"))
async def cmd_purge(message: Message, command: CommandObject):
    try:
        n = int(command.args) if command.args else 10
        n = min(n, 100)
    except ValueError:
        n = 10
    deleted = 0
    ids = []
    for i in range(1, n + 1):
        ids.append(message.message_id - i)
    for mid in ids:
        try:
            await message.chat.delete_message(mid)
            deleted += 1
        except Exception:
            pass
    await message.answer(f"🧹 Удалено сообщений: {deleted}")