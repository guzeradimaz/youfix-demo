from __future__ import annotations

from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from .data import Data
from .pricing import STAGE_IDS, STAGE_LABEL, storage_label


class Menu(CallbackData, prefix="m"):
    to: str


class Pr(CallbackData, prefix="p"):  # калькулятор ремонта
    a: str
    v: str = ""


class Tr(CallbackData, prefix="t"):  # trade-in
    a: str
    v: str = ""


class Ld(CallbackData, prefix="l"):  # карточка заявки у мастера
    a: str
    id: int


class St(CallbackData, prefix="s"):  # смена статуса заказа
    no: int
    stage: str


class Ad(CallbackData, prefix="a"):  # панель мастера
    a: str
    v: str = ""


def main_menu(is_admin: bool = False) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="🔧 Узнать цену ремонта", callback_data=Menu(to="price"))
    b.button(text="📦 Статус ремонта", callback_data=Menu(to="status"))
    b.button(text="🔄 Оценить для обмена", callback_data=Menu(to="trade"))
    b.button(text="📍 Адрес и контакты", callback_data=Menu(to="contacts"))
    if is_admin:
        b.button(text="🛠 Панель мастера", callback_data=Ad(a="panel"))
    b.adjust(1, 2, 1, 1)
    return b.as_markup()


def home_button(b: InlineKeyboardBuilder) -> None:
    b.button(text="‹ Меню", callback_data=Menu(to="home"))


def brands(data: Data, cb: type[Pr] | type[Tr]) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for br in data.brands:
        b.button(text=br["name"], callback_data=cb(a="brand", v=br["id"]))
    home_button(b)
    b.adjust(3, 1)
    return b.as_markup()


def models(items: list[dict], cb: type[Pr] | type[Tr], back: bool = True) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for m in items[:20]:
        b.button(text=m["name"], callback_data=cb(a="model", v=m["id"]))
    b.adjust(2)
    if back:
        b.row(InlineKeyboardButton(text="‹ Бренды", callback_data=cb(a="brands").pack()))
    return b.as_markup()


def faults(data: Data, cb_factory=lambda fid: Pr(a="fault", v=fid), back=True) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for f in data.faults:
        b.button(text=f["name"], callback_data=cb_factory(f["id"]))
    b.adjust(2)
    if back:
        b.row(InlineKeyboardButton(text="‹ Другая модель", callback_data=Pr(a="brands").pack()))
    return b.as_markup()


def price_actions() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="✅ Оставить заявку", callback_data=Pr(a="lead"))
    b.button(text="📷 Отправить фото поломки", callback_data=Pr(a="photo"))
    b.button(text="Другая поломка", callback_data=Pr(a="faults"))
    home_button(b)
    b.adjust(1, 1, 2)
    return b.as_markup()


def storages(model: dict) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for s in model["storages"]:
        b.button(text=storage_label(s), callback_data=Tr(a="storage", v=str(s)))
    b.button(text="‹ Другая модель", callback_data=Tr(a="brands"))
    b.adjust(len(model["storages"]), 1)
    return b.as_markup()


def quiz(q: dict, qi: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for oi, o in enumerate(q["options"]):
        b.button(text=o["label"], callback_data=Tr(a="ans", v=f"{qi}.{oi}"))
    b.adjust(1)
    return b.as_markup()


def trade_actions() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="✅ Оставить заявку на обмен", callback_data=Tr(a="lead"))
    b.button(text="Пройти заново", callback_data=Tr(a="brands"))
    home_button(b)
    b.adjust(1, 2)
    return b.as_markup()


def buy_actions(stock_id: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="✅ Отложить для меня", callback_data=Pr(a="buy", v=stock_id))
    home_button(b)
    b.adjust(1)
    return b.as_markup()


def ask_phone() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📞 Отправить мой номер", request_contact=True)], [KeyboardButton(text="Отмена")]],
        resize_keyboard=True,
        one_time_keyboard=True,
        input_field_placeholder="+375 __ ___-__-__",
    )


def lead_card(lead_id: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="✅ Взять в работу", callback_data=Ld(a="take", id=lead_id))
    b.button(text="📞 Перезвонить", callback_data=Ld(a="call", id=lead_id))
    b.adjust(2)
    return b.as_markup()


def stage_buttons(order: dict, demo: bool) -> InlineKeyboardMarkup | None:
    b = InlineKeyboardBuilder()
    cur = STAGE_IDS.index(order["stage"])
    for s in STAGE_IDS[cur + 1 :]:
        label = "✅ Готово" if s == "ready" else f"→ {STAGE_LABEL[s]}"
        b.button(text=label, callback_data=St(no=order["no"], stage=s))
    if demo and order["stage"] != "accepted":
        b.button(text="↺ Сбросить (демо)", callback_data=St(no=order["no"], stage="reset"))
    b.adjust(2)
    return b.as_markup() if list(b.buttons) else None


def admin_panel() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="➕ Заказ для клиента в сервисе", callback_data=Ad(a="new"))
    b.button(text="📥 Новые заявки", callback_data=Ad(a="leads"))
    b.button(text="🔧 Заказы в работе", callback_data=Ad(a="orders"))
    home_button(b)
    b.adjust(1, 2, 1)
    return b.as_markup()
