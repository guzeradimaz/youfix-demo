"""Точка входа: Telegram-бот (long polling) + HTTP API для сайта в одном процессе.

    python -m youfix_bot.main            # обычный запуск
    python -m youfix_bot.main --check    # сухая проверка без токена и без Telegram
"""
from __future__ import annotations

import argparse
import asyncio
import json
import logging
import sys
import tempfile
from pathlib import Path

from aiohttp import ClientSession, web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from .api import create_app
from .config import Settings, load_settings
from .context import AppCtx
from .data import load_data
from .db import DB
from .handlers import admin, client
from .notifier import Notifier

log = logging.getLogger("youfix")


def build(settings: Settings, db_path: Path | str | None = None) -> tuple[AppCtx, Dispatcher, web.Application]:
    data = load_data(settings.data_dir)
    db = DB(db_path or settings.db_path)
    db.seed_demo_orders(data.demo_orders)
    ctx = AppCtx(settings=settings, data=data, db=db)
    dp = Dispatcher(storage=MemoryStorage())
    dp["ctx"] = ctx
    dp.include_routers(admin.demo_router, admin.router, client.router)

    async def notify(lead: dict) -> None:
        if ctx.notifier:
            await ctx.notifier.new_lead(lead)

    app = create_app(settings, data, db, notify)
    return ctx, dp, app


async def start_http(app: web.Application, host: str, port: int) -> web.AppRunner:
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    await web.TCPSite(runner, host, port).start()
    return runner


async def run(settings: Settings) -> None:
    ctx, dp, app = build(settings)
    runner = await start_http(app, settings.http_host, settings.http_port)
    log.info("HTTP API: http://%s:%s%s/", settings.http_host, settings.http_port, settings.api_prefix)
    if not settings.bot_token:
        ctx.notifier = Notifier(ctx, None)
        log.warning("BOT_TOKEN не задан: работает только HTTP API, заявки сохраняются в базу без отправки в Telegram")
        try:
            await asyncio.Event().wait()
        finally:
            await runner.cleanup()
        return
    bot = Bot(settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML, link_preview_is_disabled=True))
    ctx.notifier = Notifier(ctx, bot)
    me = await bot.get_me()
    ctx.bot_username = me.username or ""
    log.info("bot @%s started, admins=%s, demo_mode=%s", ctx.bot_username, sorted(settings.admin_ids), settings.demo_mode)
    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Меню"),
            BotCommand(command="status", description="Статус заказа (мастер)"),
            BotCommand(command="demo_ready", description="Демо: уведомление «готово»"),
            BotCommand(command="demo_admin", description="Демо: режим мастера вкл/выкл"),
        ]
    )
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await runner.cleanup()
        await bot.session.close()


async def dry_check(settings: Settings) -> int:
    """Без токена и без сети Telegram: грузит данные, БД, роутеры, поднимает HTTP и шлёт тестовую заявку."""
    tmp = Path(tempfile.mkdtemp()) / "check.db"
    ctx, dp, app = build(settings, tmp)
    ctx.notifier = Notifier(ctx, None)
    print(f"data: {len(ctx.data.models)} models, {len(ctx.data.faults)} faults, {len(ctx.data.catalog)} in stock ({settings.data_dir})")
    print(f"routers: {[r.name for r in dp.sub_routers]}, handlers: {sum(len(r.message.handlers) + len(r.callback_query.handlers) for r in dp.sub_routers)}")
    port = 18811
    runner = await start_http(app, "127.0.0.1", port)
    base = f"http://127.0.0.1:{port}{settings.api_prefix}"
    ok = True
    async with ClientSession() as s:
        async with s.get(f"{base}/health") as r:
            print("GET health:", r.status)
            ok &= r.status == 200
        lead = {"type": "repair", "name": "Проверка", "phone": "+375 29 000-00-00", "model": "iphone-13", "fault": "screen"}
        async with s.post(f"{base}/lead", json=lead) as r:
            body = await r.json()
            print("POST lead:", r.status, json.dumps(body))
            ok &= r.status == 200
        async with s.get(f"{base}/order/1024") as r:
            print("GET order/1024:", r.status, json.dumps(await r.json(), ensure_ascii=False))
            ok &= r.status == 200
    await runner.cleanup()
    print("DRY CHECK", "OK" if ok else "FAILED")
    return 0 if ok else 1


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="сухая проверка без токена")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    settings = load_settings()
    if args.check:
        sys.exit(asyncio.run(dry_check(settings)))
    asyncio.run(run(settings))


if __name__ == "__main__":
    main()
