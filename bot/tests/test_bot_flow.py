"""Сценарии бота через dispatcher с фейковой сессией: ни одного запроса в Telegram."""
import datetime as dt

import pytest
from aiogram import Bot
from aiogram.client.session.base import BaseSession
from aiogram.methods import AnswerCallbackQuery, EditMessageCaption, EditMessageText, SendMessage, SendPhoto, TelegramMethod
from aiogram.types import CallbackQuery, Chat, Message, Update, User

from youfix_bot import keyboards as kb
from youfix_bot.main import build
from youfix_bot.notifier import Notifier

ADMIN, CLIENT = 111, 222


class FakeSession(BaseSession):
    def __init__(self):
        super().__init__()
        self.calls: list[TelegramMethod] = []

    async def close(self):
        pass

    async def stream_content(self, *a, **kw):  # pragma: no cover
        yield b""

    async def make_request(self, bot, method, timeout=None):
        self.calls.append(method)
        if isinstance(method, (SendMessage, SendPhoto, EditMessageText, EditMessageCaption)):
            chat_id = getattr(method, "chat_id", None) or 0
            return Message(message_id=len(self.calls), date=dt.datetime.now(), chat=Chat(id=chat_id, type="private"),
                           text=getattr(method, "text", None) or getattr(method, "caption", None))
        return True

    def texts_to(self, chat_id):
        return [m.text for m in self.calls if isinstance(m, SendMessage) and m.chat_id == chat_id]


@pytest.fixture
def env(settings, tmp_path):
    from youfix_bot.handlers import admin, client

    for r in (admin.demo_router, admin.router, client.router):  # роутеры модульные: отцепляем от прошлого теста
        r._parent_router = None
    ctx, dp, _ = build(settings, tmp_path / "flow.db")
    session = FakeSession()
    bot = Bot("123456:" + "A" * 35, session=session)
    ctx.notifier = Notifier(ctx, bot)
    ctx.bot_username = "YoufixDemoBot"
    return ctx, dp, bot, session


def _user(uid):
    return User(id=uid, is_bot=False, first_name=f"U{uid}")


def msg(uid, text):
    return Update(update_id=1, message=Message(message_id=1, date=dt.datetime.now(), chat=Chat(id=uid, type="private"), from_user=_user(uid), text=text))


def cb(uid, data):
    m = Message(message_id=5, date=dt.datetime.now(), chat=Chat(id=uid, type="private"), text="x")
    return Update(update_id=2, callback_query=CallbackQuery(id="c", from_user=_user(uid), chat_instance="i", data=data.pack(), message=m))


async def test_price_flow_creates_lead_and_card(env):
    ctx, dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "/start"))
    await dp.feed_update(bot, cb(CLIENT, kb.Menu(to="price")))
    await dp.feed_update(bot, msg(CLIENT, "13 pro max"))  # поиск модели текстом
    await dp.feed_update(bot, cb(CLIENT, kb.Pr(a="model", v="iphone-13")))
    await dp.feed_update(bot, cb(CLIENT, kb.Pr(a="fault", v="screen")))
    edited = [m.text for m in s.calls if isinstance(m, EditMessageText)]
    assert any("от 260 до" in t for t in edited)
    await dp.feed_update(bot, cb(CLIENT, kb.Pr(a="lead")))
    await dp.feed_update(bot, msg(CLIENT, "+375 29 123-45-67"))
    lead = ctx.db.leads("new")[0]
    assert lead["type"] == "repair" and lead["client_tg_id"] == CLIENT and lead["source"] == "bot"
    assert any("заявка №" in (t or "").lower() for t in s.texts_to(ADMIN))  # карточка мастеру


async def test_master_takes_lead_then_ready_notifies_client(env):
    ctx, dp, bot, s = env
    lead = ctx.db.create_lead(source="site", type="repair", name="Андрей", phone="+375291234567",
                              details={"model": "iphone-13", "modelName": "iPhone 13", "fault": "screen", "faultName": "Экран", "range": [260, 450]})
    # клиент перешёл с сайта по deep link
    await dp.feed_update(bot, msg(CLIENT, f"/start lead_{lead['id']}-{lead['key']}"))
    assert ctx.db.get_lead(lead["id"])["client_tg_id"] == CLIENT
    # мастер берёт в работу -> заказ, клиенту уведомление
    await dp.feed_update(bot, cb(ADMIN, kb.Ld(a="take", id=lead["id"])))
    no = ctx.db.get_lead(lead["id"])["order_no"]
    assert no and ctx.db.get_order(no)["stage"] == "accepted"
    assert any(f"Заказ №{no} принят" in t for t in s.texts_to(CLIENT))
    # мастер ставит "готово"
    await dp.feed_update(bot, cb(ADMIN, kb.St(no=no, stage="ready")))
    assert ctx.db.get_order(no)["stage"] == "ready"
    assert any("Готово, можно забирать до 00:00" in t for t in s.texts_to(CLIENT))


async def test_non_admin_cannot_change_stage(env):
    ctx, dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, kb.St(no=1025, stage="ready")))
    assert ctx.db.get_order(1025)["stage"] == "diagnostics"


async def test_demo_admin_and_demo_ready(env):
    ctx, dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "/demo_admin"))
    assert ctx.is_admin(CLIENT)
    await dp.feed_update(bot, msg(CLIENT, "/demo_ready"))
    texts = s.texts_to(CLIENT)
    assert any("Готово, можно забирать до 00:00" in t for t in texts)
    await dp.feed_update(bot, msg(CLIENT, "/demo_admin"))
    assert not ctx.is_admin(CLIENT)


async def test_status_by_number_subscribes(env):
    ctx, dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, kb.Menu(to="status")))
    await dp.feed_update(bot, msg(CLIENT, "1025"))
    assert CLIENT in ctx.db.subscribers(1025)
    await dp.feed_update(bot, cb(ADMIN, kb.St(no=1025, stage="waiting_parts")))
    assert any("ждём запчасть" in t for t in s.texts_to(CLIENT))


async def test_trade_quiz(env):
    ctx, dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, kb.Menu(to="trade")))
    await dp.feed_update(bot, cb(CLIENT, kb.Tr(a="model", v="iphone-13")))
    await dp.feed_update(bot, cb(CLIENT, kb.Tr(a="storage", v="128")))
    for qi, oi in enumerate([1, 0, 1, 0, 0]):
        await dp.feed_update(bot, cb(CLIENT, kb.Tr(a="ans", v=f"{qi}.{oi}")))
    assert any("до 730 BYN" in (m.text or "") for m in s.calls if isinstance(m, EditMessageText))


async def test_offline_order_by_master(env):
    ctx, dp, bot, s = env
    await dp.feed_update(bot, cb(ADMIN, kb.Ad(a="new")))
    await dp.feed_update(bot, msg(ADMIN, "s23"))
    await dp.feed_update(bot, cb(ADMIN, kb.Ad(a="fault", v="port")))
    await dp.feed_update(bot, msg(ADMIN, "Ольга +375 29 765-43-21"))
    out = "\n".join(s.texts_to(ADMIN))
    assert "Заказ №1100" in out and "status/?order=1100" in out and "start=order_1100" in out
    o = ctx.db.get_order(1100)
    assert o["model"] == "Galaxy S23" and o["client_name"] == "Ольга"
