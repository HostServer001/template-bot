import asyncio
import aiosqlite
import json
import datetime
from typing import Union

_lock = asyncio.Lock()

class DateTimeEncoder(json.JSONEncoder):
    def default(self, obj): # pyright: ignore[reportIncompatibleMethodOverride]
        if isinstance(obj, datetime.datetime):
            return {"__datetime__": obj.isoformat()}
        if isinstance(obj, datetime.date):
            return {"__date__": obj.isoformat()}
        return super().default(obj)

def datetime_decoder(obj: dict):
    """Restores datetime objects on load."""
    if "__datetime__" in obj:
        return datetime.datetime.fromisoformat(obj["__datetime__"])
    if "__date__" in obj:
        return datetime.date.fromisoformat(obj["__date__"])
    return obj

class DatabaseManager:
    def __init__(self, filepath: str):
        self.filepath = (
            filepath.replace(".json", ".db")
            if filepath.endswith(".json")
            else filepath + ".db"
        )
        self._initialized = False

    async def _ensure_file(self) -> None:
        if self._initialized:
            return
        async with aiosqlite.connect(self.filepath) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS store (
                    key   TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
            """)
            await db.commit()
        self._initialized = True

    def _serialize(self, value) -> str:
        return json.dumps(value, cls=DateTimeEncoder)

    def _deserialize(self, raw: str):
        return json.loads(raw, object_hook=datetime_decoder)

    async def add(self, key: str, value) -> None:
        await self._ensure_file()
        async with _lock:
            async with aiosqlite.connect(self.filepath) as db:
                await db.execute(
                    "INSERT INTO store (key, value) VALUES (?, ?)"
                    " ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                    (key, self._serialize(value))
                )
                await db.commit()

    async def delete(self, key: str) -> bool:
        await self._ensure_file()
        async with _lock:
            async with aiosqlite.connect(self.filepath) as db:
                cursor = await db.execute(
                    "DELETE FROM store WHERE key = ?", (key,)
                )
                await db.commit()
                return cursor.rowcount > 0

    async def get(self, key: Union[str, None] = None, default=None):
        await self._ensure_file()
        async with aiosqlite.connect(self.filepath) as db:
            if key is None:
                async with db.execute("SELECT key, value FROM store") as cursor:
                    rows = await cursor.fetchall()
                return {row[0]: self._deserialize(row[1]) for row in rows}
            else:
                async with db.execute(
                    "SELECT value FROM store WHERE key = ?", (key,)
                ) as cursor:
                    row = await cursor.fetchone()
                return self._deserialize(row[0]) if row else default

    async def exists(self, key: str) -> bool:
        await self._ensure_file()
        async with aiosqlite.connect(self.filepath) as db:
            async with db.execute(
                "SELECT 1 FROM store WHERE key = ?", (key,)
            ) as cursor:
                return await cursor.fetchone() is not None

    async def search(self, field: str, value, exact: bool = True) -> dict:
        all_data = await self.get()
        results = {}
        for key, record in all_data.items(): # pyright: ignore[reportOptionalMemberAccess]
            if not isinstance(record, dict) or field not in record:
                continue
            stored = record[field]
            if exact:
                if stored == value:
                    results[key] = record
            else:
                if (
                    isinstance(stored, str)
                    and isinstance(value, str)
                    and value.lower() in stored.lower()
                ):
                    results[key] = record
        return results

    async def update(self, key: str, updates: dict) -> bool:
        current = await self.get(key)
        if not isinstance(current, dict):
            return False
        current.update(updates)
        await self.add(key, current)
        return True
