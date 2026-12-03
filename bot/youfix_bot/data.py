"""Загрузка тех же JSON, что читает сайт: prices.json, catalog.json, config.json, orders.json."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class Data:
    prices: dict[str, Any]
    catalog: list[dict[str, Any]]
    config: dict[str, Any]
    demo_orders: list[dict[str, Any]]

    @property
    def brands(self) -> list[dict]:
        return self.prices["brands"]

    @property
    def faults(self) -> list[dict]:
        return self.prices["faults"]

    @property
    def models(self) -> list[dict]:
        return self.prices["models"]

    @property
    def questions(self) -> list[dict]:
        return self.prices["tradeIn"]["questions"]

    def model(self, model_id: str) -> dict | None:
        return next((m for m in self.models if m["id"] == model_id), None)

    def fault(self, fault_id: str) -> dict | None:
        return next((f for f in self.faults if f["id"] == fault_id), None)

    def stock(self, stock_id: str) -> dict | None:
        return next((i for i in self.catalog if i["id"] == stock_id), None)

    def brand_name(self, brand_id: str) -> str:
        return next((b["name"] for b in self.brands if b["id"] == brand_id), brand_id)


def load_data(data_dir: Path) -> Data:
    def read(name: str) -> Any:
        with open(Path(data_dir) / name, encoding="utf-8") as f:
            return json.load(f)

    orders_file = Path(data_dir) / "orders.json"
    return Data(
        prices=read("prices.json"),
        catalog=read("catalog.json")["items"],
        config=read("config.json"),
        demo_orders=read("orders.json")["orders"] if orders_file.exists() else [],
    )
