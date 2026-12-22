from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from bot.database import db

router = Router(name="utility")


@router.message(CommandStart())
async def cmd_start(message: Message):
    await db.add_user(
        message.from_user.id, message.from_user.username, message.from_user.first_name
    )
    await message.answer(
        f"👋 Привет, <b>{message.from_user.first_name}</b>!\n\n"
        "Я бот-помощник для автоматизации чатов.\n"
        "Команды: /help"
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    text = (
        "📖 <b>Доступные команды</b>\n\n"
        "🔹 <b>Основные</b>\n"
        "/start — запуск\n"
        "/help — помощь\n"
        "/id — показать ID\n"
        "/info — информация о чате\n\n"
        "🔹 <b>Утилиты</b>\n"
        "/ping — проверка пинга\n"
        "/time — текущее время\n"
        "/roll N — бросить кубик\n"
        "/random N M — случайное число\n"
        "/calc выражение — калькулятор\n"
        "/weather город — погода (заглушка)\n\n"
        "🔹 <b>Заметки</b>\n"
        "/save имя текст — сохранить\n"
        "/get имя — получить\n"
        "/notes — список\n"
        "/delnote имя — удалить\n\n"
        "🔹 <b>Автоответы</b>\n"
        "/addfilter триггер ответ\n"
        "/filters — список\n"
        "/delfilter триггер\n\n"
        "🔹 <b>Модерация</b>\n"
        "/warn — предупреждение (ответом)\n"
        "/warns — предупреждения\n"
        "/unwarn — снять\n"
        "/mute N — мут (ответом)\n"
        "/ban — бан (ответом)\n"
        "/kick — кик (ответом)\n"
        "/purge N — очистить N сообщений\n\n"
        "🔹 <b>Карма</b>\n"
        "/karma — карма\n"
        "+ — плюс карма (ответом)\n"
        "- — минус карма (ответом)\n\n"
        "🔹 <b>Развлечения</b>\n"
        "/dice — кубик\n"
        "/coin — монетка\n"
        "/8ball вопрос — магический шар\n"
        "/quote — цитата\n"
        "/joke — шутка"
    )
    await message.answer(text)


@router.message(Command("id"))
async def cmd_id(message: Message):
    uid = message.from_user.id
    cid = message.chat.id
    reply = (
        f"👤 Ваш ID: <code>{uid}</code>\n"
        f"💬 ID чата: <code>{cid}</code>"
    )
    if message.reply_to_message:
        reply += f"\n🎯 ID отвеченного: <code>{message.reply_to_message.from_user.id}</code>"
    await message.answer(reply)


@router.message(Command("info"))
async def cmd_info(message: Message):
    chat = message.chat
    users = await db.get_users_count()
    text = (
        f"📊 <b>Информация о чате</b>\n\n"
        f"🆔 ID: <code>{chat.id}</code>\n"
        f"📌 Тип: {chat.type}\n"
        f"🏷 Название: {chat.title or '—'}\n"
        f"👥 Всего пользователей в боте: {users}"
    )
    await message.answer(text)


@router.message(Command("ping"))
async def cmd_ping(message: Message):
    await message.answer("🏓 Pong!")