"""Валидация заявок с сайта. Цену/оценку пересчитываем на сервере, клиенту не доверяем."""
from __future__ import annotations

import re
from typing import Any

from .data import Data
from .pricing import repair_range, storage_label, trade_in_estimate

LEAD_TYPES = {"repair", "tradein", "buy"}


class LeadError(ValueError):
    def __init__(self, errors: dict[str, str]):
        super().__init__(", ".join(f"{k}: {v}" for k, v in errors.items()))
        self.errors = errors


def clean_phone(raw: Any) -> str | None:
    if not isinstance(raw, str) or len(raw) > 25:
        return None
    if re.search(r"[^\d\s()+\-]", raw):
        return None
    digits = re.sub(r"\D", "", raw)
    if not 9 <= len(digits) <= 15:
        return None
    return ("+" if raw.strip().startswith("+") else "") + digits


def _text(raw: Any, max_len: int) -> str:
    if raw is None:
        return ""
    if not isinstance(raw, str):
        raise TypeError
    return re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", raw).strip()[:max_len]


def build_details(data: Data, payload: dict[str, Any]) -> dict[str, Any]:
    """Проверяет модель/поломку/память/ответы и возвращает детали заявки. Бросает LeadError."""
    t = payload.get("type")
    errors: dict[str, str] = {}
    details: dict[str, Any] = {}
    if t == "repair":
        model = data.model(str(payload.get("model", "")))
        fault = data.fault(str(payload.get("fault", "")))
        if not model:
            errors["model"] = "unknown"
        if not fault:
            errors["fault"] = "unknown"
        if model and fault:
            lo, hi = repair_range(data, model, fault["id"])
            details = {"model": model["id"], "modelName": model["name"], "fault": fault["id"], "faultName": fault["name"], "range": [lo, hi]}
    elif t == "tradein":
        model = data.model(str(payload.get("model", "")))
        storage = payload.get("storage")
        answers = payload.get("answers")
        if not model:
            errors["model"] = "unknown"
        elif not isinstance(storage, int) or storage not in model["storages"]:
            errors["storage"] = "invalid"
        if not isinstance(answers, dict):
            errors["answers"] = "required"
        if not errors:
            try:
                est = trade_in_estimate(data, model, storage, {k: str(v) for k, v in answers.items()})  # type: ignore[union-attr,arg-type]
            except KeyError:
                errors["answers"] = "invalid"
            else:
                details = {
                    "model": model["id"],  # type: ignore[index]
                    "modelName": model["name"],  # type: ignore[index]
                    "storage": storage,
                    "storageLabel": storage_label(storage),  # type: ignore[arg-type]
                    "answers": {q["id"]: answers[q["id"]] for q in data.questions},  # type: ignore[index]
                    "estimate": est,
                }
    elif t == "buy":
        item = data.stock(str(payload.get("stockId", "")))
        if not item:
            errors["stockId"] = "unknown"
        else:
            details = {"stockId": item["id"], "modelName": item["model"], "storage": item["storage"], "price": item["price"]}
    else:
        errors["type"] = "invalid"
    if errors:
        raise LeadError(errors)
    return details


def validate_site_lead(data: Data, payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise LeadError({"body": "object expected"})
    errors: dict[str, str] = {}
    try:
        name = _text(payload.get("name"), 60)
        comment = _text(payload.get("comment"), 500)
    except TypeError:
        raise LeadError({"body": "bad field types"})
    if len(name) < 2:
        errors["name"] = "required"
    phone = clean_phone(payload.get("phone"))
    if not phone:
        errors["phone"] = "invalid"
    if payload.get("type") not in LEAD_TYPES:
        errors["type"] = "invalid"
    if errors:
        raise LeadError(errors)
    details = build_details(data, payload)
    return {"type": payload["type"], "name": name, "phone": phone, "comment": comment or None, "details": details}
