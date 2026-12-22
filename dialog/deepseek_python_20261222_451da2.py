import random
import asyncio
from datetime import datetime

from aiogram import Router, F
from aiogram.filters import Command, CommandObject
from aiogram.types import Message

router = Router(name="fun")

JOKES = [
    "— Почему программисты путают Хэллоуин и Рождество?\n— Потому что OCT 31 == DEC 25.",
    "Есть 10 типов людей: те, кто понимает двоичный код, и те, кто нет.",
    "— Сколько программистов нужно, чтобы вкрутить лампочку?\n— Ни одного, это аппаратная проблема.",
    "Код работает — не трогай. Код не работает — не трогай, вдруг заработает.",
]

QUOTES = [
    "«Единственный способ делать великую работу — любить то, что ты делаешь.» — Стив Джобс",
    "«Программы должны быть написаны для людей, чтобы их читали, а не только для машин.» — Харольд Абельсон",
    "«Простота — залог надёжности.» — Эдсгер Дейкстра",
    "«Говорить — дёшево. Покажи мне код.» — Линус Торвальдс",
]

EIGHT_BALL = [
    "Да, определённо ✅",
    "Нет, даже не думай ❌",
    "Возможно 🤔",
    "Спроси позже ⏰",
    "Не могу предсказать сейчас 🔮",
    "Скорее да, чем нет 👍",
    "Скорее нет, чем да 👎",
    "Определённо так! 🎯",
]


@router.message(Command("time"))
async def cmd_time(message: Message):
    now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    await message.answer(f"🕐 Текущее время: <code>{now}</code>")


@router.message(Command("roll"))
async def cmd_roll(message: Message, command: CommandObject):
    try:
        n = int(command.args) if command.args else 6
        if n < 1 or n > 1000:
            raise ValueError
    except ValueError:
        n = 6
    result = random.randint(1, n)
    await message.answer(f"🎲 Выпало: <b>{result}</b> (из {n})")


@router.message(Command("random"))
async def cmd_random(message: Message, command: CommandObject):
    args = (command.args or "").split()
    if len(args) != 2:
        return await message.answer("Использование: /random N M")
    try:
        a, b = int(args[0]), int(args[1])
        if a > b:
            a, b = b, a
    except ValueError:
        return await message.answer("Нужны два числа: /random 1 100")
    await message.answer(f"🎯 Случайное число: <b>{random.randint(a, b)}</b>")


@router.message(Command("calc"))
async def cmd_calc(message: Message, command: CommandObject):
    expr = command.args
    if not expr:
        return await message.answer("Использование: /calc 2+2*2")
    allowed = set("0123456789+-*/().% ")
    if not set(expr) <= allowed:
        return await message.answer("❌ Недопустимые символы")
    try:
        result = eval(expr, {"__builtins__": {}}, {})
        await message.answer(f"🧮 <code>{expr} = {result}</code>")
    except Exception:
        await message.answer("❌ Ошибка в выражении")


@router.message(Command("weather"))
async def cmd_weather(message: Message, command: CommandObject):
    city = command.args or "Москва"
    await message.answer(f"🌤 Погода в <b>{city}</b>: заглушка (подключите API)")


@router.message(Command("dice"))
async def cmd_dice(message: Message):
    dice = await message.answer_dice(emoji="🎲")
    await asyncio.sleep(3)


@router.message(Command("coin"))
async def cmd_coin(message: Message):
    result = random.choice(["Орёл 🦅", "Решка 🪙"])
    await message.answer(f"🪙 {result}")


@router.message(Command("8ball"))
async def cmd_8ball(message: Message, command: CommandObject):
    if not command.args:
        return await message.answer("Задайте вопрос: /8ball Будет ли дождь?")
    answer = random.choice(EIGHT_BALL)
    await message.answer(f"🎱 {answer}")


@router.message(Command("quote"))
async def cmd_quote(message: Message):
    await message.answer(random.choice(QUOTES))


@router.message(Command("joke"))
async def cmd_joke(message: Message):
    await message.answer(random.choice(JOKES))