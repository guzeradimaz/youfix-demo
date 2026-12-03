"""Отправка карточек мастеру и уведомлений клиенту. Без токена (dry run) только пишет в лог."""
from __future__ import annotations

import logging

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError

from . import keyboards as kb
from . import texts
from .context import AppCtx

log = logging.getLogger(__name__)


class Notifier:
    def __init__(self, ctx: AppCtx, bot: Bot | None):
        self.ctx, self.bot = ctx, bot

    async def _send(self, chat_id: int, text: str, **kw) -> None:
        if not self.bot:
            log.info("[dry] -> %s: %s", chat_id, text.replace("\n", " | ")[:200])
            return
        try:
            await self.bot.send_message(chat_id, text, **kw)
        except TelegramAPIError as e:
            log.warning("send to %s failed: %s", chat_id, e)

    async def new_lead(self, lead: dict) -> None:
        """Карточка новой заявки всем мастерам (ADMIN_IDS + включившие /demo_admin)."""
        admins = self.ctx.admin_chat_ids()
        if not admins:
            log.warning("lead #%s: нет ни одного мастера (ADMIN_IDS пуст, /demo_admin никто не включал)", lead["id"])
        card = texts.lead_card(self.ctx.data, lead)
        for chat_id in admins:
            if lead.get("photo_file_id") and self.bot:
                try:
                    await self.bot.send_photo(chat_id, lead["photo_file_id"], caption=card, reply_markup=kb.lead_card(lead["id"]))
                    continue
                except TelegramAPIError as e:
                    log.warning("photo card to %s failed: %s", chat_id, e)
            await self._send(chat_id, card, reply_markup=kb.lead_card(lead["id"]))

    async def to_client(self, tg_id: int | None, text: str, **kw) -> None:
        if tg_id:
            await self._send(tg_id, text, **kw)

    async def stage_changed(self, order: dict) -> None:
        targets = set(self.ctx.db.subscribers(order["no"]))
        if order.get("client_tg_id"):
            targets.add(order["client_tg_id"])
        text = texts.stage_notification(self.ctx.data, order)
        for tg_id in targets:
            await self._send(tg_id, text)
