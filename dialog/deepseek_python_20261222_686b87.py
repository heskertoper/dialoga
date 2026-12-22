import aiosqlite
from bot.config import DB_PATH


class Database:
    def __init__(self):
        self.path = DB_PATH

    async def init(self):
        async with aiosqlite.connect(self.path) as db:
            await db.executescript("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id INTEGER,
                    name TEXT,
                    content TEXT,
                    UNIQUE(chat_id, name)
                );
                CREATE TABLE IF NOT EXISTS filters (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id INTEGER,
                    trigger TEXT,
                    response TEXT,
                    UNIQUE(chat_id, trigger)
                );
                CREATE TABLE IF NOT EXISTS settings (
                    chat_id INTEGER,
                    key TEXT,
                    value TEXT,
                    PRIMARY KEY (chat_id, key)
                );
                CREATE TABLE IF NOT EXISTS warns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id INTEGER,
                    user_id INTEGER,
                    reason TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS karma (
                    chat_id INTEGER,
                    user_id INTEGER,
                    score INTEGER DEFAULT 0,
                    PRIMARY KEY (chat_id, user_id)
                );
            """)
            await db.commit()

    # ---------- Пользователи ----------
    async def add_user(self, user_id, username, first_name):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "INSERT OR IGNORE INTO users (user_id, username, first_name) VALUES (?, ?, ?)",
                (user_id, username, first_name),
            )
            await db.execute(
                "UPDATE users SET username=?, first_name=? WHERE user_id=?",
                (username, first_name, user_id),
            )
            await db.commit()

    async def get_users_count(self):
        async with aiosqlite.connect(self.path) as db:
            async with db.execute("SELECT COUNT(*) FROM users") as cur:
                row = await cur.fetchone()
                return row[0] if row else 0

    # ---------- Заметки ----------
    async def save_note(self, chat_id, name, content):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "INSERT OR REPLACE INTO notes (chat_id, name, content) VALUES (?, ?, ?)",
                (chat_id, name, content),
            )
            await db.commit()

    async def get_note(self, chat_id, name):
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT content FROM notes WHERE chat_id=? AND name=?",
                (chat_id, name),
            ) as cur:
                row = await cur.fetchone()
                return row[0] if row else None

    async def list_notes(self, chat_id):
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT name FROM notes WHERE chat_id=?", (chat_id,)
            ) as cur:
                return [r[0] for r in await cur.fetchall()]

    async def delete_note(self, chat_id, name):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "DELETE FROM notes WHERE chat_id=? AND name=?", (chat_id, name)
            )
            await db.commit()

    # ---------- Фильтры (автоответы) ----------
    async def add_filter(self, chat_id, trigger, response):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "INSERT OR REPLACE INTO filters (chat_id, trigger, response) VALUES (?, ?, ?)",
                (chat_id, trigger.lower(), response),
            )
            await db.commit()

    async def get_filters(self, chat_id):
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT trigger, response FROM filters WHERE chat_id=?", (chat_id,)
            ) as cur:
                return await cur.fetchall()

    async def delete_filter(self, chat_id, trigger):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "DELETE FROM filters WHERE chat_id=? AND trigger=?",
                (chat_id, trigger.lower()),
            )
            await db.commit()

    # ---------- Настройки чата ----------
    async def set_setting(self, chat_id, key, value):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "INSERT OR REPLACE INTO settings (chat_id, key, value) VALUES (?, ?, ?)",
                (chat_id, key, str(value)),
            )
            await db.commit()

    async def get_setting(self, chat_id, key, default=None):
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT value FROM settings WHERE chat_id=? AND key=?",
                (chat_id, key),
            ) as cur:
                row = await cur.fetchone()
                return row[0] if row else default

    # ---------- Варны ----------
    async def add_warn(self, chat_id, user_id, reason):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "INSERT INTO warns (chat_id, user_id, reason) VALUES (?, ?, ?)",
                (chat_id, user_id, reason),
            )
            await db.commit()

    async def get_warns(self, chat_id, user_id):
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT COUNT(*) FROM warns WHERE chat_id=? AND user_id=?",
                (chat_id, user_id),
            ) as cur:
                row = await cur.fetchone()
                return row[0] if row else 0

    async def clear_warns(self, chat_id, user_id):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "DELETE FROM warns WHERE chat_id=? AND user_id=?",
                (chat_id, user_id),
            )
            await db.commit()

    # ---------- Карма ----------
    async def change_karma(self, chat_id, user_id, delta):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "INSERT INTO karma (chat_id, user_id, score) VALUES (?, ?, ?) "
                "ON CONFLICT(chat_id, user_id) DO UPDATE SET score = score + ?",
                (chat_id, user_id, delta, delta),
            )
            await db.commit()
            async with db.execute(
                "SELECT score FROM karma WHERE chat_id=? AND user_id=?",
                (chat_id, user_id),
            ) as cur:
                row = await cur.fetchone()
                return row[0] if row else 0

    async def get_karma(self, chat_id, user_id):
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT score FROM karma WHERE chat_id=? AND user_id=?",
                (chat_id, user_id),
            ) as cur:
                row = await cur.fetchone()
                return row[0] if row else 0


db = Database()