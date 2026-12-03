import pytest

from youfix_bot.db import FIRST_ORDER_NO, TransitionError
from youfix_bot.pricing import can_transition


@pytest.mark.parametrize(
    "cur,new,ok",
    [
        ("accepted", "diagnostics", True),
        ("diagnostics", "waiting_parts", True),
        ("waiting_parts", "ready", True),
        ("accepted", "ready", True),  # пропуск этапов можно
        ("diagnostics", "accepted", False),  # назад нельзя
        ("ready", "diagnostics", False),
        ("ready", "ready", False),
        ("accepted", "issued", False),  # неизвестный статус
    ],
)
def test_can_transition(cur, new, ok):
    assert can_transition(cur, new) is ok


def test_demo_orders_seeded(db):
    assert db.get_order(1024)["stage"] == "ready"
    assert db.get_order(1025)["stage"] == "diagnostics"
    assert db.get_order(1026)["stage"] == "waiting_parts"


def test_order_numbers_and_stage_flow(db):
    o1 = db.create_order(model="iPhone 13", fault="screen", client_tg_id=5)
    o2 = db.create_order(model="Galaxy S23", fault="port")
    assert o1["no"] == FIRST_ORDER_NO and o2["no"] == FIRST_ORDER_NO + 1
    assert db.subscribers(o1["no"]) == [5]
    assert db.set_stage(o1["no"], "diagnostics")["stage"] == "diagnostics"
    assert db.set_stage(o1["no"], "ready")["stage"] == "ready"
    with pytest.raises(TransitionError):
        db.set_stage(o1["no"], "diagnostics")
    with pytest.raises(TransitionError):
        db.set_stage(99999, "ready")


def test_subscribe_idempotent(db):
    db.subscribe(1025, 7)
    db.subscribe(1025, 7)
    assert db.subscribers(1025) == [7]
    assert [o["no"] for o in db.orders_of(7)] == [1025]


def test_lead_public_id(db):
    lead = db.create_lead(source="site", type="buy", name="A", phone="+375290000000", details={"stockId": "u01"})
    assert db.lead_by_public_id(f"{lead['id']}-{lead['key']}")["id"] == lead["id"]
    assert db.lead_by_public_id(f"{lead['id']}-wrong") is None
    assert db.lead_by_public_id("x-y") is None
    db.bind_lead_client(lead["id"], 42)
    db.bind_lead_client(lead["id"], 43)  # второй раз не перезаписывает
    assert db.get_lead(lead["id"])["client_tg_id"] == 42


def test_demo_admin_toggle(db):
    assert db.toggle_demo_admin(9) is True and db.is_demo_admin(9)
    assert db.toggle_demo_admin(9) is False and not db.is_demo_admin(9)
