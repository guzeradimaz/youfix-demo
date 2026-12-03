"""Цены ремонта и оценка trade-in. Зеркало web/lib/pricing.ts - правите одно, правьте и другое."""
from __future__ import annotations

import math
import re

from .data import Data

STAGES: list[tuple[str, str]] = [
    ("accepted", "Принят"),
    ("diagnostics", "Диагностика"),
    ("waiting_parts", "Ждём запчасть"),
    ("ready", "Готов"),
]
STAGE_IDS = [s for s, _ in STAGES]
STAGE_LABEL = dict(STAGES)


def search_models(data: Data, query: str, brand: str | None = None) -> list[dict]:
    q = re.sub(r"\s+", " ", query.strip().lower())
    parts = q.split(" ") if q else []
    out = []
    for m in data.models:
        if brand and m["brand"] != brand:
            continue
        hay = f"{m['name']} {m['id'].replace('-', ' ')}".lower()
        if all(p in hay for p in parts):
            out.append(m)
    return out


def repair_range(data: Data, model: dict, fault_id: str) -> tuple[int, int]:
    override = (model.get("prices") or {}).get(fault_id)
    if override:
        return int(override[0]), int(override[1])
    by_class = data.prices["classes"].get(model["class"], {}).get(fault_id)
    if not by_class:
        raise KeyError(f"no price for {model['id']}/{fault_id}")
    return int(by_class[0]), int(by_class[1])


def plural(n: float, one: str, few: str, many: str) -> str:
    if n != int(n):
        return few
    n = int(n)
    m10, m100 = n % 10, n % 100
    if m10 == 1 and m100 != 11:
        return one
    if 2 <= m10 <= 4 and not 12 <= m100 <= 14:
        return few
    return many


def duration_label(fault: dict) -> str:
    hi = fault["minutes"][1]
    if hi >= 1440:
        days = math.ceil(hi / 1440)
        return f"до {days} {'дня' if days == 1 else 'дней'}"
    if hi >= 60:
        hours = round(hi / 60 * 2) / 2
        txt = str(int(hours)) if hours == int(hours) else str(hours).replace(".", ",")
        return f"~{txt} {plural(hours, 'час', 'часа', 'часов')}"
    return f"~{hi} {plural(hi, 'минута', 'минуты', 'минут')}"


def trade_in_estimate(data: Data, model: dict, storage: int, answers: dict[str, str]) -> int:
    base = model["tradeIn"].get(str(storage))
    if base is None:
        raise KeyError(f"no trade-in price for {model['id']} {storage}")
    k = 1.0
    for q in data.questions:
        opt = next((o for o in q["options"] if o["id"] == answers.get(q["id"])), None)
        if opt is None:
            raise KeyError(f"no answer for {q['id']}")
        k *= opt["k"]
    step = data.prices["tradeIn"]["roundTo"]
    # округляем как JS: Math.floor(base*k/step)*step; +1e-9 гасит ошибки float
    return int(math.floor(base * k / step + 1e-9) * step)


def answers_from_code(data: Data, code: str) -> dict[str, str] | None:
    """'00120' -> {screen: ok, ...}; формат deep link с сайта."""
    qs = data.questions
    if len(code) != len(qs) or not code.isdigit():
        return None
    out = {}
    for q, ch in zip(qs, code):
        i = int(ch)
        if i >= len(q["options"]):
            return None
        out[q["id"]] = q["options"][i]["id"]
    return out


def storage_label(gb: int) -> str:
    return f"{gb // 1024} ТБ" if gb >= 1024 else f"{gb} ГБ"


def byn(n: int) -> str:
    return f"{n:,}".replace(",", " ") + " BYN"


def can_transition(current: str, new: str) -> bool:
    """Статус двигается только вперёд (пропускать этапы можно, назад нельзя)."""
    if current not in STAGE_IDS or new not in STAGE_IDS:
        return False
    return STAGE_IDS.index(new) > STAGE_IDS.index(current)
