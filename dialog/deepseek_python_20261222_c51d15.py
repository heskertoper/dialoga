from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from bot.database import db
from bot.utils.filters import IsGroup
from bot.config import DEFAULT_WELCOME

router = Router(name="auto")
router.message.filter(IsGroup())


# ---------- Заметки ----------
@router.message(Command("save"))
async def cmd_save(message: Message):
    args = (message.text or "").split(maxsplit=2)
    if len(args) < 3:
        return await message.answer("Использование: /save имя текст")
    name, content = args[1], args[2]
    await db.save_note(message.chat.id, name.lower(), content)
    await message.answer(f"✅ Заметка <b>{name}</b> сохранена")


@router.message(Command("get"))
async def cmd_get(message: Message):
    args = (message.text or "").split(maxsplit=1)
    if len(args) < 2:
        return await message.answer("Использование: /get имя")
    content = await db.get_note(message.chat.id, args[1].lower())
    if content:
        await message.answer(content)
    else:
        await message.answer("❌ Заметка не найдена")


@router.message(Command("notes"))
async def cmd_notes(message: Message):
    notes = await db.list_notes(message.chat.id)
    if not notes:
        return await message.answer("📭 Заметок нет")
    text = "📝 <b>Заметки:</b>\n" + "\n".join(f"• {n}" for n in notes)
    await message.answer(text)


@router.message(Command("delnote"))
async def cmd_delnote(message: Message):
    args = (message.text or "").split(maxsplit=1)
    if len(args) < 2:
        return await message.answer("Использование: /delnote имя")
    await db.delete_note(message.chat.id, args[1].lower())
    await message.answer("🗑 Заметка удалена")


# ---------- Фильтры (автоответы) ----------
@router.message(Command("addfilter"))
async def cmd_addfilter(message: Message):
    args = (message.text or "").split(maxsplit=2)
    if len(args) < 3:
        return await message.answer("Использование: /addfilter триггер ответ")
    trigger, response = args[1].lower(), args[2]
    await db.add_filter(message.chat.id, trigger, response)
    await message.answer(f"✅ Автоответ на <b>{trigger}</b> добавлен")


@router.message(Command("filters"))
async def cmd_filters(message: Message):
    filters = await db.get_filters(message.chat.id)
    if not filters:
        return await message.answer("📭 Автоответов нет")
    text = "🔧 <b>Автоответы:</b>\n" + "\n".join(
        f"• <code>{t}</code> → {r}" for t, r in filters
    )
    await message.answer(text)


@router.message(Command("delfilter"))
async def cmd_delfilter(message: Message):
    args = (message.text or "").split(maxsplit=1)
    if len(args) < 2:
        return await message.answer("Использование: /delfilter триггер")
    await db.delete_filter(message.chat.id, args[1].lower())
    await message.answer("🗑 Автоответ удалён")


# ---------- Автообработка сообщений ----------
@router.message(F.text)
async def handle_text(message: Message):
    if not message.text or message.text.startswith("/"):
        return

    text = message.text.lower()

    # Приветствие
    if "привет" in text:
        welcome = await db.get_setting(message.chat.id, "welcome", DEFAULT_WELCOME)
        name = message.from_user.first_name
        await message.answer(welcome.format(name=name))

    # Автоответы
    filters = await db.get_filters(message.chat.id)
    for trigger, response in filters:
        if trigger in text:
            await message.answer(response)
            return