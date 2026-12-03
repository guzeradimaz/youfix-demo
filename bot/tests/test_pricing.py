import pytest

from youfix_bot.pricing import (
    answers_from_code,
    byn,
    duration_label,
    plural,
    repair_range,
    search_models,
    storage_label,
    trade_in_estimate,
)


def test_every_model_has_every_fault_price(data):
    for m in data.models:
        for f in data.faults:
            lo, hi = repair_range(data, m, f["id"])
            assert 0 < lo < hi, (m["id"], f["id"])


def test_model_override_beats_class(data):
    assert repair_range(data, data.model("iphone-13"), "screen") == (260, 450)  # override
    assert repair_range(data, data.model("iphone-14"), "screen") == tuple(data.prices["classes"]["flagship"]["screen"])


def test_price_grows_with_class(data):
    cls = data.prices["classes"]
    order = ["budget", "mid", "flagship", "premium"]
    for f in data.faults:
        lows = [cls[c][f["id"]][0] for c in order]
        assert lows == sorted(lows), f["id"]


def test_unknown_fault_raises(data):
    with pytest.raises(KeyError):
        repair_range(data, data.model("iphone-13"), "nope")


@pytest.mark.parametrize(
    "minutes,label",
    [([20, 40], "~40 минут"), ([30, 60], "~1 час"), ([40, 90], "~1,5 часа"), ([90, 180], "~3 часа"), ([60, 300], "~5 часов"),
     ([1440, 4320], "до 3 дней"), ([60, 2880], "до 2 дней"), ([60, 1440], "до 1 дня"), ([10, 21], "~21 минута")],
)
def test_duration_label(minutes, label):
    assert duration_label({"minutes": minutes}) == label


def test_plural():
    assert [plural(n, "час", "часа", "часов") for n in (1, 2, 5, 11, 21, 22, 1.5)] == ["час", "часа", "часов", "часов", "час", "часа", "часа"]


def test_trade_in_best_and_worst(data):
    m = data.model("iphone-13")
    best = {"screen": "ok", "body": "ok", "battery": "90", "biometry": "ok", "kit": "full"}
    worst = {"screen": "broken", "body": "dent", "battery": "low", "biometry": "no", "kit": "phone"}
    assert trade_in_estimate(data, m, 128, best) == 840  # 820 * 1.03 = 844.6 -> 840
    assert trade_in_estimate(data, m, 128, worst) == 250  # 820*.6*.8*.85*.75 = 250.92 -> 250


def test_trade_in_matches_site_example(data):
    # тот же расчёт, что показывает сайт (скриншот калькулятора): iPhone 13 128 ГБ -> до 730 BYN
    answers = {"screen": "scratch", "body": "ok", "battery": "80", "biometry": "ok", "kit": "full"}
    assert trade_in_estimate(data, data.model("iphone-13"), 128, answers) == 730


def test_trade_in_more_storage_more_money(data):
    a = {"screen": "ok", "body": "ok", "battery": "90", "biometry": "ok", "kit": "phone"}
    for m in data.models:
        vals = [trade_in_estimate(data, m, s, a) for s in m["storages"]]
        assert vals == sorted(vals) and len(set(vals)) == len(vals), m["id"]


def test_trade_in_errors(data):
    m = data.model("iphone-13")
    with pytest.raises(KeyError):
        trade_in_estimate(data, m, 64, {})  # нет такой памяти
    with pytest.raises(KeyError):
        trade_in_estimate(data, m, 128, {"screen": "ok"})  # не все ответы


def test_answers_from_code(data):
    assert answers_from_code(data, "10101") == {"screen": "scratch", "body": "ok", "battery": "80", "biometry": "ok", "kit": "phone"}
    assert answers_from_code(data, "1010") is None
    assert answers_from_code(data, "90000") is None
    assert answers_from_code(data, "abcde") is None


def test_search_models(data):
    assert [m["id"] for m in search_models(data, "13 pro max")] == ["iphone-13-pro-max"]
    assert {m["id"] for m in search_models(data, "S23")} == {"galaxy-s23"}
    assert len(search_models(data, "", "apple")) == 17
    assert search_models(data, "nokia") == []


def test_labels():
    assert storage_label(1024) == "1 ТБ" and storage_label(256) == "256 ГБ"
    assert byn(2690) == "2 690 BYN"
