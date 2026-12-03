from pathlib import Path

import pytest

from youfix_bot.config import Settings
from youfix_bot.data import load_data
from youfix_bot.db import DB

DATA_DIR = Path(__file__).resolve().parents[2] / "web" / "data"


@pytest.fixture
def data():
    return load_data(DATA_DIR)


@pytest.fixture
def db(data):
    d = DB(":memory:")
    d.seed_demo_orders(data.demo_orders)
    return d


@pytest.fixture
def settings(tmp_path):
    return Settings(bot_token="", admin_ids=frozenset({111}), demo_mode=True, data_dir=DATA_DIR, db_path=tmp_path / "t.db", lead_limit=3, lead_window=600)
