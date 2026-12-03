"""HTTP API для сайта: POST <prefix>/lead, GET <prefix>/order/<no>, GET <prefix>/health.

На VPS nginx проксирует https://guzerchuk.site/demo/youfix/api/ -> http://127.0.0.1:8811/demo/youfix/api/
"""
from __future__ import annotations

import json
import logging
import time
from collections import defaultdict, deque
from typing import Awaitable, Callable

from aiohttp import web

from .config import Settings
from .data import Data
from .db import DB
from .leads import LeadError, validate_site_lead

log = logging.getLogger(__name__)

MAX_BODY = 8 * 1024
NotifyFn = Callable[[dict], Awaitable[None]]


class RateLimiter:
    def __init__(self, limit: int, window: float):
        self.limit, self.window = limit, window
        self.hits: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str, now: float | None = None) -> bool:
        now = time.monotonic() if now is None else now
        q = self.hits[key]
        while q and now - q[0] > self.window:
            q.popleft()
        if len(q) >= self.limit:
            return False
        q.append(now)
        if len(self.hits) > 10_000:  # не даём словарю расти бесконечно
            for k in [k for k, v in self.hits.items() if not v]:
                del self.hits[k]
        return True


def client_ip(request: web.Request, trust_proxy: bool) -> str:
    if trust_proxy:
        ip = request.headers.get("X-Real-IP") or request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
        if ip:
            return ip
    return request.remote or "?"


def public_order(order: dict) -> dict:
    """Без персональных данных: только то, что нужно странице статуса."""
    return {
        "no": order["no"],
        "model": order["model"],
        "fault": order["fault"],
        "stage": order["stage"],
        "eta": order.get("eta"),
        "updated": int(order["updated_at"]),
    }


def create_app(settings: Settings, data: Data, db: DB, notify: NotifyFn | None = None) -> web.Application:
    lead_rl = RateLimiter(settings.lead_limit, settings.lead_window)
    read_rl = RateLimiter(60, 60)
    p = settings.api_prefix

    def err(status: int, code: str, **extra) -> web.Response:
        return web.json_response({"ok": False, "error": code, **extra}, status=status)

    async def post_lead(request: web.Request) -> web.Response:
        if request.content_length is not None and request.content_length > MAX_BODY:
            return err(413, "too_large")
        if "json" not in (request.content_type or ""):
            return err(415, "json_expected")
        ip = client_ip(request, settings.trust_proxy)
        if not lead_rl.allow(ip):
            return err(429, "rate_limited")
        raw = await request.content.read(MAX_BODY + 1)
        if len(raw) > MAX_BODY:
            return err(413, "too_large")
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return err(400, "bad_json")
        if isinstance(payload, dict) and payload.get("website"):  # honeypot: делаем вид, что всё ок
            return web.json_response({"ok": True, "id": "0-0"})
        try:
            clean = validate_site_lead(data, payload)
        except LeadError as e:
            return err(422, "invalid", fields=e.errors)
        lead = db.create_lead(source="site", **clean)
        log.info("site lead #%s (%s) from %s", lead["id"], lead["type"], ip)
        if notify:
            try:
                await notify(lead)
            except Exception:  # заявка уже сохранена, падение Telegram не должно ломать ответ сайту
                log.exception("notify failed for lead %s", lead["id"])
        return web.json_response({"ok": True, "id": f"{lead['id']}-{lead['key']}"})

    async def get_order(request: web.Request) -> web.Response:
        if not read_rl.allow(client_ip(request, settings.trust_proxy)):
            return err(429, "rate_limited")
        raw = request.match_info["no"]
        if not raw.isdigit() or len(raw) > 8:
            return err(400, "bad_number")
        order = db.get_order(int(raw))
        if not order:
            return err(404, "not_found")
        return web.json_response(public_order(order))

    async def health(_: web.Request) -> web.Response:
        return web.json_response({"ok": True})

    app = web.Application(client_max_size=MAX_BODY)
    app.router.add_post(f"{p}/lead", post_lead)
    app.router.add_get(f"{p}/order/{{no}}", get_order)
    app.router.add_get(f"{p}/health", health)
    return app
