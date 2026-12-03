"""Сторона мастера: карточки заявок, смена статуса, заказ для офлайн-клиента, демо-команды."""
from __future__ import annotations

import logging
from html import escape
from typing import Any

from aiogram import F, Router
from aiogram.filters import Command, CommandObject, Filter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, TelegramObject

from .. import keyboards as kb
from .. import texts
from ..context import AppCtx
from ..db import TransitionError
from ..pricing import search_models

log = logging.getLogger(__name__)
router = Router(name="admin")
demo_router = Router(name="demo")  # без фильтра мастера: /demo_admin и /demo_ready доступны всем при DEMO_MODE=1


class IsAdmin(Filter):
    async def __call__(self, event: TelegramObject, ctx: AppCtx, **_: Any) -> bool:
        user = getattr(event, "from_user", None)
        return ctx.is_admin(user.id if user else None)


class AdminOrder(StatesGroup):
    model = State()
    client = State()


# ---------- демо-команды (DEMO_MODE=1) ----------


@demo_router.message(Command("demo_admin"))
async def demo_admin(message: Message, ctx: AppCtx) -> None:
    if not ctx.settings.demo_mode:
        return
    on = ctx.db.toggle_demo_admin(message.from_user.id)  # type: ignore[union-attr]
    if on:
        await message.answer(
            "🛠 <b>Режим мастера включён</b> (демо).\nНовые заявки с сайта и из бота будут приходить сюда.\n\n"
            "/admin - панель мастера\n/status 1024 - сменить статус заказа\n/demo_ready - уведомление «готово»\n/demo_admin - выключить",
            reply_markup=kb.admin_panel(),
        )
    else:
        await message.answer("Режим мастера выключен. Вы снова видите бота как клиент.", reply_markup=kb.main_menu(False))


@demo_router.message(Command("demo_ready"))
async def demo_ready(message: Message, ctx: AppCtx) -> None:
    """Сразу шлёт «ремонт готов»: берёт последний заказ, на который подписан пользователь, или создаёт демо-заказ."""
    if not ctx.settings.demo_mode:
        return
    uid = message.from_user.id  # type: ignore[union-attr]
    mine = [o for o in ctx.db.orders_of(uid) if o["stage"] != "ready"]
    if mine:
        order = mine[0]
    else:
        order = ctx.db.create_order(model="iPhone 13", fault="screen", client_tg_id=uid, stage="diagnostics", client_name="Демо-клиент")
    order = ctx.db.set_stage(order["no"], "ready")
    await message.answer(f"🛠 <i>(демо) Мастер отметил заказ №{order['no']} готовым. Клиенту ушло:</i>")
    if ctx.notifier:
        await ctx.notifier.stage_changed(order)


# ---------- всё ниже - только для мастеров ----------

router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())


@router.message(Command("admin"))
async def panel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("🛠 <b>Панель мастера</b>", reply_markup=kb.admin_panel())


@router.callback_query(kb.Ad.filter(F.a == "panel"))
async def panel_cb(cq: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await cq.answer()
    await cq.message.answer("🛠 <b>Панель мастера</b>", reply_markup=kb.admin_panel())  # type: ignore[union-attr]


async def _order_message(target: Message, ctx: AppCtx, order: dict) -> None:
    await target.answer(texts.order_card(ctx.data, order, for_admin=True), reply_markup=kb.stage_buttons(order, ctx.settings.demo_mode))


@router.message(Command("status"))
async def cmd_status(message: Message, command: CommandObject, ctx: AppCtx) -> None:
    arg = (command.args or "").strip().lstrip("№#")
    if not arg:
        orders = ctx.db.active_orders()
        if not orders:
            await message.answer("Заказов в работе нет. /status <номер>")
            return
        for o in orders[:8]:
            await _order_message(message, ctx, o)
        return
    order = ctx.db.get_order(int(arg)) if arg.isdigit() and len(arg) <= 8 else None
    if not order:
        await message.answer(f"Заказ {escape(arg)} не найден.")
        return
    await _order_message(message, ctx, order)


@router.callback_query(kb.St.filter())
async def set_stage(cq: CallbackQuery, callback_data: kb.St, ctx: AppCtx) -> None:
    no, stage = callback_data.no, callback_data.stage
    if stage == "reset":
        if not ctx.settings.demo_mode:
            return await cq.answer()
        ctx.db.reset_stage(no, "accepted")
        order = ctx.db.get_order(no)
        await cq.answer("Сброшено на «Принят»")
    else:
        try:
            order = ctx.db.set_stage(no, stage)
        except TransitionError:
            await cq.answer("Статус уже сменили", show_alert=True)
            return
        await cq.answer("Клиент получил уведомление" if (ctx.db.subscribers(no) or order.get("client_tg_id")) else "Статус обновлён")
        if ctx.notifier:
            await ctx.notifier.stage_changed(order)
    if order and cq.message:
        text = texts.order_card(ctx.data, order, for_admin=True)
        markup = kb.stage_buttons(order, ctx.settings.demo_mode)
        try:
            if cq.message.photo:  # type: ignore[union-attr]
                await cq.message.edit_caption(caption=text, reply_markup=markup)  # type: ignore[union-attr]
            else:
                await cq.message.edit_text(text, reply_markup=markup)  # type: ignore[union-attr]
        except Exception as e:  # message not modified и т.п.
            log.debug("edit failed: %s", e)


# ---------- заявки ----------


async def _edit_card(cq: CallbackQuery, text: str, markup=None) -> None:
    msg = cq.message
    try:
        if msg.photo:  # type: ignore[union-attr]
            await msg.edit_caption(caption=text, reply_markup=markup)  # type: ignore[union-attr]
        else:
            await msg.edit_text(text, reply_markup=markup)  # type: ignore[union-attr]
    except Exception as e:
        log.debug("edit failed: %s", e)


@router.callback_query(kb.Ld.filter())
async def lead_action(cq: CallbackQuery, callback_data: kb.Ld, ctx: AppCtx) -> None:
    lead = ctx.db.get_lead(callback_data.id)
    if not lead:
        return await cq.answer("Заявка не найдена", show_alert=True)
    uid = cq.from_user.id
    if callback_data.a == "call":
        ctx.db.set_lead_status(lead["id"], "callback", by=uid)
        lead = ctx.db.get_lead(lead["id"])
        await cq.answer(f"Перезвонить: {lead['phone']}", show_alert=True)  # type: ignore[index]
        await _edit_card(cq, texts.lead_card(ctx.data, lead), kb.lead_card(lead["id"]))  # type: ignore[index,arg-type]
        return

    if lead["status"] == "in_work":
        return await cq.answer("Уже в работе", show_alert=True)
    order = None
    if lead["type"] == "repair":
        d = lead["details"]
        order = ctx.db.create_order(
            model=d["modelName"],
            fault=d["fault"],
            client_name=lead["name"],
            client_phone=lead["phone"],
            client_tg_id=lead["client_tg_id"],
            lead_id=lead["id"],
        )
    ctx.db.set_lead_status(lead["id"], "in_work", by=uid, order_no=order["no"] if order else None)
    lead = ctx.db.get_lead(lead["id"])
    await cq.answer(f"Заказ №{order['no']} создан" if order else "Взято в работу")
    text = texts.lead_card(ctx.data, lead)  # type: ignore[arg-type]
    if order:
        text += f"\n\nСсылка для клиента: {ctx.status_url(order['no'])}"
    await _edit_card(cq, text, kb.stage_buttons(order, ctx.settings.demo_mode) if order else None)
    if ctx.notifier and lead and lead.get("client_tg_id"):
        if order:
            await ctx.notifier.to_client(lead["client_tg_id"], texts.stage_notification(ctx.data, order))
        else:
            await ctx.notifier.to_client(lead["client_tg_id"], f"👍 Мастер взял заявку №{lead['id']} и скоро перезвонит.")


@router.callback_query(kb.Ad.filter(F.a == "leads"))
async def list_leads(cq: CallbackQuery, ctx: AppCtx) -> None:
    await cq.answer()
    leads = ctx.db.leads("new", limit=5)
    if not leads:
        await cq.message.answer("Новых заявок нет 👌")  # type: ignore[union-attr]
        return
    for lead in reversed(leads):
        await cq.message.answer(texts.lead_card(ctx.data, lead), reply_markup=kb.lead_card(lead["id"]))  # type: ignore[union-attr]


@router.callback_query(kb.Ad.filter(F.a == "orders"))
async def list_orders(cq: CallbackQuery, ctx: AppCtx) -> None:
    await cq.answer()
    orders = ctx.db.active_orders()
    if not orders:
        await cq.message.answer("Заказов в работе нет.")  # type: ignore[union-attr]
        return
    for o in orders[:8]:
        await _order_message(cq.message, ctx, o)  # type: ignore[arg-type]


# ---------- заказ для клиента, который пришёл в сервис ----------


@router.callback_query(kb.Ad.filter(F.a == "new"))
async def new_order(cq: CallbackQuery, state: FSMContext) -> None:
    await cq.answer()
    await state.set_state(AdminOrder.model)
    await cq.message.answer("➕ Новый заказ. Какая модель? Напишите, например: <code>iPhone 13</code>")  # type: ignore[union-attr]


@router.message(AdminOrder.model, F.text)
async def new_order_model(message: Message, ctx: AppCtx, state: FSMContext) -> None:
    raw = (message.text or "").strip()[:60]
    found = search_models(ctx.data, raw)
    name = found[0]["name"] if len(found) == 1 else raw
    await state.update_data(o_model=name)
    await message.answer(
        f"Модель: <b>{escape(name)}</b>. Что ремонтируем?",
        reply_markup=kb.faults(ctx.data, cb_factory=lambda fid: kb.Ad(a="fault", v=fid), back=False),
    )


@router.callback_query(kb.Ad.filter(F.a == "fault"))
async def new_order_fault(cq: CallbackQuery, callback_data: kb.Ad, state: FSMContext) -> None:
    await cq.answer()
    await state.update_data(o_fault=callback_data.v)
    await state.set_state(AdminOrder.client)
    await cq.message.answer("Имя и телефон клиента одной строкой, или «-», если не нужно.")  # type: ignore[union-attr]


@router.message(AdminOrder.client, F.text)
async def new_order_client(message: Message, ctx: AppCtx, state: FSMContext) -> None:
    st = await state.get_data()
    await state.clear()
    if not st.get("o_model") or not ctx.data.fault(st.get("o_fault", "")):
        await message.answer("Сбилось, начните заново: /admin")
        return
    raw = (message.text or "").strip()
    client_name, client_phone = None, None
    if raw != "-":
        digits_at = next((i for i, ch in enumerate(raw) if ch.isdigit() or ch == "+"), len(raw))
        client_name, client_phone = raw[:digits_at].strip(" ,")[:60] or None, raw[digits_at:].strip()[:25] or None
    order = ctx.db.create_order(model=st["o_model"], fault=st["o_fault"], client_name=client_name, client_phone=client_phone)
    no = order["no"]
    await message.answer(
        f"✅ <b>Заказ №{no}</b> создан.\n\n"
        f"Дайте клиенту ссылку на статус (или QR на квитанции):\n{ctx.status_url(no)}\n\n"
        f"Уведомления в Telegram:\n{ctx.deep_link(f'order_{no}')}",
        disable_web_page_preview=True,
    )
    await _order_message(message, ctx, order)
