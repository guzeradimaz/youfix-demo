import json

import pytest

from youfix_bot.api import RateLimiter, create_app

P = "/demo/youfix/api"
GOOD = {"type": "repair", "name": "Андрей", "phone": "+375 29 123-45-67", "model": "iphone-13", "fault": "screen", "comment": "к 20:00"}


@pytest.fixture
def sent():
    return []


@pytest.fixture
async def cli(aiohttp_client, settings, data, db, sent):
    async def notify(lead):
        sent.append(lead)

    return await aiohttp_client(create_app(settings, data, db, notify))


async def test_valid_repair_lead(cli, db, sent):
    r = await cli.post(f"{P}/lead", json=GOOD)
    assert r.status == 200
    body = await r.json()
    lid, key = body["id"].split("-")
    lead = db.get_lead(int(lid))
    assert lead["key"] == key and lead["source"] == "site" and lead["phone"] == "+375291234567"
    assert lead["details"]["range"] == [260, 450]  # цена посчитана на сервере
    assert sent and sent[0]["id"] == lead["id"]


async def test_tradein_estimate_recomputed_on_server(cli, db):
    payload = {"type": "tradein", "name": "Ира", "phone": "80291234567", "model": "iphone-13", "storage": 128,
               "answers": {"screen": "scratch", "body": "ok", "battery": "80", "biometry": "ok", "kit": "full"}, "estimate": "99999"}
    r = await cli.post(f"{P}/lead", json=payload)
    assert r.status == 200
    lead = db.get_lead(int((await r.json())["id"].split("-")[0]))
    assert lead["details"]["estimate"] == 730


async def test_buy_lead(cli):
    r = await cli.post(f"{P}/lead", json={"type": "buy", "name": "Олег", "phone": "+375331112233", "stockId": "u03"})
    assert r.status == 200


@pytest.mark.parametrize(
    "patch,field",
    [
        ({"phone": "123"}, "phone"),
        ({"phone": "+375 29 abc"}, "phone"),
        ({"name": " "}, "name"),
        ({"type": "spam"}, "type"),
        ({"model": "nokia-3310"}, "model"),
        ({"fault": "keyboard"}, "fault"),
    ],
)
async def test_invalid_fields(cli, patch, field):
    r = await cli.post(f"{P}/lead", json={**GOOD, **patch})
    assert r.status == 422
    assert field in (await r.json())["fields"]


async def test_tradein_bad_storage_and_answers(cli):
    base = {"type": "tradein", "name": "Ира", "phone": "+375291234567", "model": "iphone-13"}
    r = await cli.post(f"{P}/lead", json={**base, "storage": 64, "answers": {}})
    assert r.status == 422 and "storage" in (await r.json())["fields"]
    r = await cli.post(f"{P}/lead", json={**base, "storage": 128, "answers": {"screen": "ok"}})
    assert r.status == 422 and "answers" in (await r.json())["fields"]


async def test_wrong_types_and_body(cli):
    r = await cli.post(f"{P}/lead", json=[1, 2])
    assert r.status == 422
    r = await cli.post(f"{P}/lead", json={**GOOD, "name": 123})
    assert r.status == 422
    r = await cli.post(f"{P}/lead", data="{not json", headers={"Content-Type": "application/json"})
    assert r.status == 400
    r = await cli.post(f"{P}/lead", data="name=a", headers={"Content-Type": "application/x-www-form-urlencoded"})
    assert r.status == 415


async def test_size_limit(cli):
    r = await cli.post(f"{P}/lead", data=json.dumps({**GOOD, "comment": "x" * 20000}), headers={"Content-Type": "application/json"})
    assert r.status == 413


async def test_honeypot_not_stored(cli, db, sent):
    r = await cli.post(f"{P}/lead", json={**GOOD, "website": "http://spam"})
    assert r.status == 200
    assert db.leads(None) == [] and sent == []


async def test_rate_limit(cli):
    codes = [(await cli.post(f"{P}/lead", json=GOOD, headers={"X-Real-IP": "1.2.3.4"})).status for _ in range(4)]
    assert codes == [200, 200, 200, 429]  # lead_limit=3 в фикстуре
    r = await cli.post(f"{P}/lead", json=GOOD, headers={"X-Real-IP": "5.6.7.8"})
    assert r.status == 200


async def test_order_endpoint(cli, db):
    r = await cli.get(f"{P}/order/1024")
    assert r.status == 200
    body = await r.json()
    assert body["stage"] == "ready" and "client_phone" not in body
    o = db.create_order(model="iPhone 15", fault="battery", client_phone="+375290000000")
    body = await (await cli.get(f"{P}/order/{o['no']}")).json()
    assert body["stage"] == "accepted" and "+375290000000" not in json.dumps(body)
    assert (await cli.get(f"{P}/order/5")).status == 404
    assert (await cli.get(f"{P}/order/abc")).status == 400


def test_rate_limiter_window():
    rl = RateLimiter(2, 10)
    assert rl.allow("a", 0) and rl.allow("a", 1) and not rl.allow("a", 2)
    assert rl.allow("a", 11.5)
