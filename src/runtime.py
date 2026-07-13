import os
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from src.storage import SQLiteRepository


def today_in_shanghai() -> date:
    return datetime.now(ZoneInfo("Asia/Shanghai")).date()


def get_repository() -> SQLiteRepository:
    database_path = Path(os.environ.get("FANTASY_DB_PATH", "data/fantasy.db"))
    return SQLiteRepository(database_path)

