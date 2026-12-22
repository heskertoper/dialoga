import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]
DB_PATH = os.getenv("DB_PATH", "bot.db")

# Настройки антиспама
ANTISPAM_MESSAGES = 5      # макс. сообщений
ANTISPAM_INTERVAL = 10     # за N секунд
ANTISPAM_MUTE = 60         # мут на N секунд

# Настройки приветствий
DEFAULT_WELCOME = "👋 Добро пожаловать, {name}!"

# Максимальная длина сообщения
MAX_MESSAGE_LEN = 4096