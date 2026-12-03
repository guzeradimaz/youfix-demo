from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from .config import Settings
from .data import Data
from .db import DB

if TYPE_CHECKING:
    from .notifier import Notifier

log = logging.getLogger(__name__)


@dataclass
class AppCtx:
    settings: Settings
    data: Data
    db: DB
    notifier: "Notifier | None" = None
    bot_username: str = ""
    extra: dict = field(default_factory=dict)

    @property
    def site_url(self) -> str:
        url = self.settings.site_url or self.data.config.get("siteUrl", "")
        return url if url.endswith("/") else url + "/"

    @property
    def username(self) -> str:
        return self.bot_username or self.data.config.get("botUsername", "")

    def deep_link(self, payload: str) -> str:
        return f"https://t.me/{self.username}?start={payload}"

    def status_url(self, no: int) -> str:
        return f"{self.site_url}status/?order={no}"

    def is_admin(self, tg_id: int | None) -> bool:
        if tg_id is None:
            return False
        if tg_id in self.settings.admin_ids:
            return True
        return self.settings.demo_mode and self.db.is_demo_admin(tg_id)

    def admin_chat_ids(self) -> list[int]:
        ids = set(self.settings.admin_ids)
        if self.settings.demo_mode:
            ids.update(self.db.demo_admins())
        return sorted(ids)
