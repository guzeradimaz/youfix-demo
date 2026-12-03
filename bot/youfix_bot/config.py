from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

BOT_DIR = Path(__file__).resolve().parent.parent


def _ids(raw: str) -> frozenset[int]:
    return frozenset(int(x) for x in raw.replace(" ", "").split(",") if x.strip().lstrip("-").isdigit())


@dataclass(frozen=True)
class Settings:
    bot_token: str = ""
    admin_ids: frozenset[int] = field(default_factory=frozenset)
    demo_mode: bool = True
    data_dir: Path = BOT_DIR.parent / "web" / "data"
    db_path: Path = BOT_DIR / "youfix.db"
    http_host: str = "127.0.0.1"
    http_port: int = 8811
    api_prefix: str = "/demo/youfix/api"
    site_url: str = ""  # пусто -> берётся из config.json (siteUrl)
    trust_proxy: bool = True  # брать IP клиента из X-Real-IP (nginx на том же сервере)
    lead_limit: int = 5  # заявок с одного IP
    lead_window: int = 600  # за N секунд


def load_settings(env_file: str | os.PathLike | None = None) -> Settings:
    load_dotenv(env_file or BOT_DIR / ".env")
    e = os.environ.get
    data_dir = Path(e("DATA_DIR") or BOT_DIR.parent / "web" / "data")
    if not data_dir.is_absolute():
        data_dir = (BOT_DIR / data_dir).resolve()
    db_path = Path(e("DB_PATH") or BOT_DIR / "youfix.db")
    if not db_path.is_absolute():
        db_path = (BOT_DIR / db_path).resolve()
    return Settings(
        bot_token=(e("BOT_TOKEN") or "").strip(),
        admin_ids=_ids(e("ADMIN_IDS") or ""),
        demo_mode=(e("DEMO_MODE") or "1") == "1",
        data_dir=data_dir,
        db_path=db_path,
        http_host=e("HTTP_HOST") or "127.0.0.1",
        http_port=int(e("HTTP_PORT") or 8811),
        api_prefix=(e("API_PREFIX") or "/demo/youfix/api").rstrip("/"),
        site_url=e("SITE_URL") or "",
        trust_proxy=(e("TRUST_PROXY") or "1") == "1",
        lead_limit=int(e("LEAD_LIMIT") or 5),
        lead_window=int(e("LEAD_WINDOW") or 600),
    )
