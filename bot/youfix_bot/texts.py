"""Тексты сообщений (HTML parse mode)."""
from __future__ import annotations

from html import escape

from .data import Data
from .pricing import STAGE_IDS, STAGE_LABEL, byn, duration_label, repair_range, storage_label

TYPE_TITLE = {"repair": "🔧 Ремонт", "tradein": "🔄 Обмен (trade-in)", "buy": "📱 Б/у из наличия"}
LEAD_STATUS = {"new": "🆕 новая", "in_work": "✅ в работе", "callback": "📞 перезвонить"}


def welcome(data: Data) -> str:
    c = data.config
    return (
        f"<b>{escape(c['brand'])}</b> · {escape(c['signName'])}\n"
        f"Ремонт и обмен смартфонов, {escape(c['address'])}, {escape(c['landmark'])}. Работаем {escape(c['hours'])}.\n\n"
        "Что нужно?\n\n"
        "<i>Демо-концепт, не официальный бот. Цены примерные.</i>"
    )


def contacts(data: Data) -> str:
    c = data.config
    return (
        f"📍 {escape(c['city'])}, {escape(c['address'])} ({escape(c['landmark'])})\n"
        f"🕛 {escape(c['hours'])}\n"
        f"📞 {escape(c['phone'])}\n"
        f"⭐ {c['rating']} - {c['reviews']} отзыва в {escape(c['reviewsSource'])}"
    )


def price_result(data: Data, model: dict, fault: dict) -> str:
    lo, hi = repair_range(data, model, fault["id"])
    note = "Точная цена - после диагностики, при вас." if fault.get("needsDiagnostics") else "Диапазон - от аналога до оригинальной запчасти."
    return (
        f"<b>{escape(model['name'])} · {escape(fault['name'].lower())}</b>\n\n"
        f"💰 от {lo} до <b>{byn(hi)}</b>\n"
        f"⏱ срок {duration_label(fault)}\n\n"
        f"{note}\n<i>Цены примерные (демо), мастер подтвердит.</i>"
    )


def trade_result(data: Data, model: dict, storage: int, estimate: int) -> str:
    return (
        f"<b>{escape(model['name'])}, {storage_label(storage)}</b>\n\n"
        f"Предварительно дадим <b>до {byn(estimate)}</b>.\n"
        "Окончательная цена - после осмотра в сервисе.\n<i>Оценка примерная (демо).</i>"
    )


def lead_details(data: Data, lead: dict) -> str:
    d = lead["details"]
    if lead["type"] == "repair":
        return f"{escape(d['modelName'])} · {escape(d['faultName'])}\nпо калькулятору: {d['range'][0]}-{d['range'][1]} BYN"
    if lead["type"] == "tradein":
        answers = []
        for q in data.questions:
            opt = next((o for o in q["options"] if o["id"] == d["answers"].get(q["id"])), None)
            answers.append(f"{q['title']}: {opt['label'].lower() if opt else '?'}")
        return f"{escape(d['modelName'])}, {escape(d['storageLabel'])}\n" + "\n".join(answers) + f"\nоценка: до {byn(d['estimate'])}"
    if lead["type"] == "buy":
        return f"{escape(d['modelName'])}, {storage_label(d['storage'])} · {byn(d['price'])}"
    return ""


def lead_card(data: Data, lead: dict) -> str:
    src = "с сайта" if lead["source"] == "site" else "из бота"
    lines = [
        f"<b>{TYPE_TITLE.get(lead['type'], lead['type'])} · заявка №{lead['id']}</b> ({src})",
        "",
        lead_details(data, lead),
        "",
        f"👤 {escape(lead['name'] or 'без имени')}",
        f"📞 {escape(lead['phone'] or 'нет телефона')}",
    ]
    if lead.get("comment"):
        lines.append(f"💬 {escape(lead['comment'])}")
    if lead.get("client_tg_id"):
        lines.append("✈️ клиент в Telegram - получит уведомления")
    lines.append(f"\nСтатус: {LEAD_STATUS.get(lead['status'], lead['status'])}")
    if lead.get("order_no"):
        lines.append(f"Заказ №{lead['order_no']}")
    return "\n".join(lines)


def stage_line(stage: str) -> str:
    idx = STAGE_IDS.index(stage)
    return " → ".join(f"<b>{STAGE_LABEL[s]}</b>" if i == idx else (STAGE_LABEL[s] if i < idx else f"<i>{STAGE_LABEL[s]}</i>") for i, s in enumerate(STAGE_IDS))


def order_card(data: Data, order: dict, *, for_admin: bool = False) -> str:
    fault = data.fault(order["fault"])
    lines = [
        f"<b>Заказ №{order['no']}</b> · {escape(order['model'])} · {escape(fault['name'].lower() if fault else order['fault'])}",
        stage_line(order["stage"]),
    ]
    if order["stage"] == "ready":
        lines.append(f"\n✅ Готово, можно забирать до {escape(data.config['closeTime'])}.")
    elif order.get("eta"):
        lines.append(f"\nОриентир: {escape(order['eta'])}")
    if for_admin and (order.get("client_name") or order.get("client_phone")):
        lines.append(f"\n👤 {escape(order.get('client_name') or '')} {escape(order.get('client_phone') or '')}".rstrip())
    return "\n".join(lines)


def stage_notification(data: Data, order: dict) -> str:
    c = data.config
    no, stage = order["no"], order["stage"]
    if stage == "ready":
        return (
            f"✅ <b>Готово, можно забирать до {escape(c['closeTime'])}</b>\n"
            f"Заказ №{no}, {escape(order['model'])}.\n📍 {escape(c['address'])}, {escape(c['landmark'])}"
        )
    if stage == "diagnostics":
        return f"🔍 Заказ №{no}: мастер начал диагностику. Напишем, как будет понятно."
    if stage == "waiting_parts":
        return f"📦 Заказ №{no}: ждём запчасть. Сообщим сразу, как приедет."
    return f"📝 Заказ №{no} принят: {escape(order['model'])}. Статус будет приходить сюда."
