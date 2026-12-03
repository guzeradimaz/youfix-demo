"""Сценарии клиента: цена ремонта, фото поломки, статус заказа, trade-in, deep links с сайта."""
from __future__ import annotations

from html import escape

from aiogram import F, Router
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from .. import keyboards as kb
from .. import texts
from ..context import AppCtx
from ..leads import clean_phone
from ..pricing import answers_from_code, byn, search_models, storage_label, trade_in_estimate

router = Router(name="client")


class PriceFlow(StatesGroup):
    model = State()
    photo = State()


class TradeFlow(StatesGroup):
    model = State()


class StatusFlow(StatesGroup):
    number = State()


class ContactFlow(StatesGroup):
    phone = State()


# ---------- общее ----------


async def show_menu(target: Message | CallbackQuery, ctx: AppCtx, state: FSMContext, edit: bool = False) -> None:
    await state.clear()
    user = target.from_user
    text = texts.welcome(ctx.data)
    markup = kb.main_menu(ctx.is_admin(user.id if user else None))
    if isinstance(target, CallbackQuery):
        await target.answer()
        if edit and target.message:
            try:
                await target.message.edit_text(text, reply_markup=markup)
                return
            except Exception:
                pass
        await target.message.answer(text, reply_markup=markup)  # type: ignore[union-attr]
    else:
        await target.answer(text, reply_markup=markup)


async def ask_contact(message: Message, state: FSMContext, pending: dict) -> None:
    await state.set_state(ContactFlow.phone)
    await state.update_data(pending=pending)
    await message.answer(
        "Оставьте номер - мастер перезвонит и подтвердит цену.\nНажмите кнопку ниже или напишите номер сообщением.",
        reply_markup=kb.ask_phone(),
    )


@router.message(CommandStart())
async def start(message: Message, command: CommandObject, ctx: AppCtx, state: FSMContext) -> None:
    await state.clear()
    arg = (command.args or "").strip()
    data = ctx.data
    uid = message.from_user.id  # type: ignore[union-attr]

    if arg.startswith("order_") and arg[6:].isdigit():
        order = ctx.db.get_order(int(arg[6:]))
        if order:
            ctx.db.subscribe(order["no"], uid)
            await message.answer(texts.order_card(data, order) + "\n\n🔔 Когда статус изменится, напишем сюда.")
            return
        await message.answer("Заказ не найден. Проверьте номер на квитанции.")

    elif arg.startswith("lead_"):
        lead = ctx.db.lead_by_public_id(arg[5:])
        if lead:
            ctx.db.bind_lead_client(lead["id"], uid)
            await message.answer(
                f"Заявка №{lead['id']} у мастера:\n{texts.lead_details(data, lead)}\n\n"
                "Мастер перезвонит. Статус ремонта будет приходить сюда. Можно прислать фото поломки - просто отправьте его в чат.",
            )
            await state.set_state(PriceFlow.photo)
            await state.update_data(lead_id=lead["id"])
            return

    elif arg.startswith("r_"):
        parts = arg.split("_")
        model = data.model(parts[1]) if len(parts) == 3 else None
        fault = data.fault(parts[2]) if len(parts) == 3 else None
        if model and fault:
            await state.update_data(model=model["id"], fault=fault["id"])
            await message.answer("Расчёт с сайта:\n\n" + texts.price_result(data, model, fault), reply_markup=kb.price_actions())
            return

    elif arg.startswith("t_"):
        parts = arg.split("_")
        if len(parts) == 4 and parts[2].isdigit():
            model, storage, answers = data.model(parts[1]), int(parts[2]), answers_from_code(data, parts[3])
            if model and answers and storage in model["storages"]:
                est = trade_in_estimate(data, model, storage, answers)
                await state.update_data(t_model=model["id"], t_storage=storage, t_answers=answers)
                await message.answer("Оценка с сайта:\n\n" + texts.trade_result(data, model, storage, est), reply_markup=kb.trade_actions())
                return

    elif arg.startswith("b_"):
        item = data.stock(arg[2:])
        if item:
            await message.answer(
                f"<b>{escape(item['model'])}, {storage_label(item['storage'])}</b> · {escape(item['color'])}\n"
                f"Состояние: {escape(item['condition'].lower())}, батарея {item['battery']}%\n"
                f"Цена: <b>{byn(item['price'])}</b> (демо)\nГарантия: уточняется",
                reply_markup=kb.buy_actions(item["id"]),
            )
            return

    await show_menu(message, ctx, state)


@router.message(Command("menu"))
async def cmd_menu(message: Message, ctx: AppCtx, state: FSMContext) -> None:
    await show_menu(message, ctx, state)


@router.callback_query(kb.Menu.filter())
async def on_menu(cq: CallbackQuery, callback_data: kb.Menu, ctx: AppCtx, state: FSMContext) -> None:
    to = callback_data.to
    msg = cq.message
    if to == "home":
        return await show_menu(cq, ctx, state, edit=True)
    await cq.answer()
    if to == "price":
        await state.set_state(PriceFlow.model)
        await msg.edit_text(  # type: ignore[union-attr]
            "🔧 <b>Цена ремонта</b>\nВыберите бренд или напишите модель сообщением, например: <code>13 pro</code>",
            reply_markup=kb.brands(ctx.data, kb.Pr),
        )
    elif to == "trade":
        await state.set_state(TradeFlow.model)
        await msg.edit_text(  # type: ignore[union-attr]
            "🔄 <b>Оценка для обмена</b>\nМодель, память и 5 вопросов о состоянии. Выберите бренд или напишите модель.",
            reply_markup=kb.brands(ctx.data, kb.Tr),
        )
    elif to == "status":
        await state.set_state(StatusFlow.number)
        mine = ctx.db.orders_of(cq.from_user.id)
        head = ""
        if mine:
            head = "\n\n".join(texts.order_card(ctx.data, o) for o in mine[:3]) + "\n\n"
        await msg.answer(head + "Напишите номер заказа с квитанции.\n<i>Демо: попробуйте 1024, 1025 или 1026.</i>")  # type: ignore[union-attr]
    elif to == "contacts":
        c = ctx.data.config
        from urllib.parse import quote

        await msg.answer(  # type: ignore[union-attr]
            texts.contacts(ctx.data) + f"\n\n<a href=\"https://www.google.com/maps/search/?api=1&query={quote(c['mapsQuery'])}\">Открыть на карте</a>",
            disable_web_page_preview=True,
        )


# ---------- калькулятор ремонта ----------


@router.callback_query(kb.Pr.filter(F.a.in_({"brands", "brand", "model", "fault", "faults"})))
async def price_steps(cq: CallbackQuery, callback_data: kb.Pr, ctx: AppCtx, state: FSMContext) -> None:
    data, a, v = ctx.data, callback_data.a, callback_data.v
    msg = cq.message
    await cq.answer()
    if a == "brands":
        await state.set_state(PriceFlow.model)
        await msg.edit_text("Выберите бренд или напишите модель сообщением:", reply_markup=kb.brands(data, kb.Pr))  # type: ignore[union-attr]
    elif a == "brand":
        await state.set_state(PriceFlow.model)
        await msg.edit_text(  # type: ignore[union-attr]
            f"<b>{escape(data.brand_name(v))}</b>: выберите модель или напишите её название.",
            reply_markup=kb.models(search_models(data, "", v), kb.Pr),
        )
    elif a == "model":
        model = data.model(v)
        if not model:
            return
        await state.update_data(model=v)
        await state.set_state(None)
        await msg.edit_text(f"<b>{escape(model['name'])}</b>\nЧто случилось?", reply_markup=kb.faults(data))  # type: ignore[union-attr]
    elif a == "faults":
        st = await state.get_data()
        model = data.model(st.get("model", ""))
        if model:
            await msg.edit_text(f"<b>{escape(model['name'])}</b>\nЧто случилось?", reply_markup=kb.faults(data))  # type: ignore[union-attr]
    elif a == "fault":
        st = await state.get_data()
        model, fault = data.model(st.get("model", "")), data.fault(v)
        if not model or not fault:
            await msg.answer("Сначала выберите модель.", reply_markup=kb.brands(data, kb.Pr))  # type: ignore[union-attr]
            return
        await state.update_data(fault=v)
        await msg.edit_text(texts.price_result(data, model, fault), reply_markup=kb.price_actions())  # type: ignore[union-attr]


async def _model_search(message: Message, ctx: AppCtx, cb: type[kb.Pr] | type[kb.Tr]) -> None:
    found = search_models(ctx.data, message.text or "")
    if not found:
        await message.answer("Не нашёл такую модель. Попробуйте короче (например <code>s23</code>) или выберите бренд:", reply_markup=kb.brands(ctx.data, cb))
        return
    await message.answer(f"Нашёл {len(found)}:" if len(found) > 1 else "Эта?", reply_markup=kb.models(found, cb))


@router.message(PriceFlow.model, F.text)
async def price_model_text(message: Message, ctx: AppCtx) -> None:
    await _model_search(message, ctx, kb.Pr)


@router.callback_query(kb.Pr.filter(F.a == "lead"))
async def price_lead(cq: CallbackQuery, ctx: AppCtx, state: FSMContext) -> None:
    st = await state.get_data()
    await cq.answer()
    if not (st.get("model") and st.get("fault")):
        return await show_menu(cq, ctx, state)
    await ask_contact(cq.message, state, {"type": "repair", "model": st["model"], "fault": st["fault"]})  # type: ignore[arg-type]


@router.callback_query(kb.Pr.filter(F.a == "photo"))
async def price_photo(cq: CallbackQuery, state: FSMContext) -> None:
    await cq.answer()
    await state.set_state(PriceFlow.photo)
    await cq.message.answer("📷 Пришлите одно фото поломки - мастер посмотрит и уточнит цену.")  # type: ignore[union-attr]


@router.message(PriceFlow.photo, F.photo)
async def got_photo(message: Message, ctx: AppCtx, state: FSMContext) -> None:
    st = await state.get_data()
    file_id = message.photo[-1].file_id  # type: ignore[index]
    if st.get("lead_id"):  # фото к заявке с сайта
        lead = ctx.db.get_lead(st["lead_id"])
        await state.clear()
        if lead and ctx.notifier:
            for chat_id in ctx.admin_chat_ids():
                if ctx.notifier.bot:
                    await ctx.notifier.bot.send_photo(chat_id, file_id, caption=f"📷 Фото к заявке №{lead['id']} ({escape(lead['name'] or '')})")
        await message.answer("Фото у мастера 👍", reply_markup=kb.main_menu(ctx.is_admin(message.from_user.id)))  # type: ignore[union-attr]
        return
    pending = {"type": "repair", "model": st.get("model"), "fault": st.get("fault"), "photo": file_id}
    await ask_contact(message, state, pending)


@router.message(PriceFlow.photo)
async def photo_expected(message: Message) -> None:
    await message.answer("Жду фото поломки 📷 (или /menu)")


@router.callback_query(kb.Pr.filter(F.a == "buy"))
async def buy_lead(cq: CallbackQuery, callback_data: kb.Pr, state: FSMContext) -> None:
    await cq.answer()
    await ask_contact(cq.message, state, {"type": "buy", "stockId": callback_data.v})  # type: ignore[arg-type]


# ---------- trade-in ----------


async def _send_question(msg: Message, ctx: AppCtx, qi: int, edit: bool = True) -> None:
    q = ctx.data.questions[qi]
    text = f"Вопрос {qi + 1}/{len(ctx.data.questions)}\n<b>{escape(q['title'])}</b>"
    if edit:
        await msg.edit_text(text, reply_markup=kb.quiz(q, qi))
    else:
        await msg.answer(text, reply_markup=kb.quiz(q, qi))


@router.callback_query(kb.Tr.filter())
async def trade_steps(cq: CallbackQuery, callback_data: kb.Tr, ctx: AppCtx, state: FSMContext) -> None:
    data, a, v = ctx.data, callback_data.a, callback_data.v
    msg: Message = cq.message  # type: ignore[assignment]
    await cq.answer()
    st = await state.get_data()
    if a == "brands":
        await state.set_state(TradeFlow.model)
        await msg.edit_text("🔄 Выберите бренд или напишите модель:", reply_markup=kb.brands(data, kb.Tr))
    elif a == "brand":
        await state.set_state(TradeFlow.model)
        await msg.edit_text(f"<b>{escape(data.brand_name(v))}</b>: какой телефон сдаёте?", reply_markup=kb.models(search_models(data, "", v), kb.Tr))
    elif a == "model":
        model = data.model(v)
        if not model:
            return
        await state.set_state(None)
        await state.update_data(t_model=v, t_answers={})
        await msg.edit_text(f"<b>{escape(model['name'])}</b>\nСколько памяти?", reply_markup=kb.storages(model))
    elif a == "storage":
        await state.update_data(t_storage=int(v), t_answers={})
        await _send_question(msg, ctx, 0)
    elif a == "ans":
        qi, oi = (int(x) for x in v.split("."))
        qs = data.questions
        answers = dict(st.get("t_answers") or {})
        answers[qs[qi]["id"]] = qs[qi]["options"][oi]["id"]
        await state.update_data(t_answers=answers)
        if qi + 1 < len(qs):
            await _send_question(msg, ctx, qi + 1)
            return
        model = data.model(st.get("t_model", ""))
        if not model or not st.get("t_storage"):
            return await show_menu(cq, ctx, state)
        est = trade_in_estimate(data, model, st["t_storage"], answers)
        await msg.edit_text(texts.trade_result(data, model, st["t_storage"], est), reply_markup=kb.trade_actions())
    elif a == "lead":
        if not (st.get("t_model") and st.get("t_storage") and st.get("t_answers")):
            return await show_menu(cq, ctx, state)
        await ask_contact(msg, state, {"type": "tradein", "model": st["t_model"], "storage": st["t_storage"], "answers": st["t_answers"]})


@router.message(TradeFlow.model, F.text)
async def trade_model_text(message: Message, ctx: AppCtx) -> None:
    await _model_search(message, ctx, kb.Tr)


# ---------- контакт и создание заявки ----------


@router.message(ContactFlow.phone, F.text.casefold() == "отмена")
async def contact_cancel(message: Message, ctx: AppCtx, state: FSMContext) -> None:
    await message.answer("Ок, отменил.", reply_markup=ReplyKeyboardRemove())
    await show_menu(message, ctx, state)


@router.message(ContactFlow.phone, F.contact | F.text)
async def contact_got(message: Message, ctx: AppCtx, state: FSMContext) -> None:
    from ..leads import LeadError, build_details

    raw = message.contact.phone_number if message.contact else (message.text or "")
    phone = clean_phone(raw if raw.startswith("+") or not message.contact else "+" + raw)
    if not phone:
        await message.answer("Не похоже на номер. Пример: +375 29 123-45-67")
        return
    st = await state.get_data()
    pending = dict(st.get("pending") or {})
    photo = pending.pop("photo", None)
    user = message.from_user
    try:
        details = build_details(ctx.data, pending)
    except LeadError:
        await message.answer("Что-то сбилось в расчёте, начнём заново.", reply_markup=ReplyKeyboardRemove())
        return await show_menu(message, ctx, state)
    lead = ctx.db.create_lead(
        source="bot",
        type=pending["type"],
        name=(message.contact.first_name if message.contact else None) or (user.full_name if user else None),
        phone=phone,
        details=details,
        client_tg_id=user.id if user else None,
        photo_file_id=photo,
    )
    await state.clear()
    await message.answer(
        f"✅ Заявка №{lead['id']} у мастера. Перезвоним в рабочее время ({escape(ctx.data.config['hours'])}).\n"
        "Статус ремонта будет приходить сюда.",
        reply_markup=ReplyKeyboardRemove(),
    )
    await message.answer("Что-то ещё?", reply_markup=kb.main_menu(ctx.is_admin(user.id if user else None)))
    if ctx.notifier:
        await ctx.notifier.new_lead(lead)


# ---------- статус ----------


@router.message(StatusFlow.number, F.text)
async def status_number(message: Message, ctx: AppCtx, state: FSMContext) -> None:
    digits = "".join(ch for ch in message.text or "" if ch.isdigit())
    order = ctx.db.get_order(int(digits)) if digits and len(digits) <= 8 else None
    if not order:
        await message.answer("Не нашёл такой заказ. Проверьте номер на квитанции (демо: 1024).")
        return
    ctx.db.subscribe(order["no"], message.from_user.id)  # type: ignore[union-attr]
    await state.clear()
    await message.answer(
        texts.order_card(ctx.data, order) + "\n\n🔔 Подписал на уведомления: напишем, когда статус изменится.",
        reply_markup=kb.main_menu(ctx.is_admin(message.from_user.id)),  # type: ignore[union-attr]
    )
