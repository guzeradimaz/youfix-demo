"""SQLite: заявки, заказы, подписки на статус, режим мастера в демо."""
from __future__ import annotations

import json
import secrets
import sqlite3
import time
from pathlib import Path
from typing import Any

from .pricing import STAGE_IDS, can_transition

SCHEMA = """
CREATE TABLE IF NOT EXISTS leads (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  key TEXT NOT NULL,
  source TEXT NOT NULL,              -- site | bot
  type TEXT NOT NULL,                -- repair | tradein | buy
  name TEXT, phone TEXT, comment TEXT,
  details TEXT NOT NULL DEFAULT '{}',
  photo_file_id TEXT,
  client_tg_id INTEGER,
  status TEXT NOT NULL DEFAULT 'new', -- new | in_work | callback
  taken_by INTEGER,
  order_no INTEGER,
  created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS orders (
  no INTEGER PRIMARY KEY,
  model TEXT NOT NULL,
  fault TEXT NOT NULL,
  stage TEXT NOT NULL DEFAULT 'accepted',
  eta TEXT,
  client_name TEXT, client_phone TEXT,
  client_tg_id INTEGER,
  lead_id INTEGER,
  demo INTEGER NOT NULL DEFAULT 0,
  created_at REAL NOT NULL,
  updated_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS subs (
  order_no INTEGER NOT NULL,
  tg_id INTEGER NOT NULL,
  PRIMARY KEY (order_no, tg_id)
);
CREATE TABLE IF NOT EXISTS demo_admins (tg_id INTEGER PRIMARY KEY);
"""

FIRST_ORDER_NO = 1100


class TransitionError(ValueError):
    pass


class DB:
    def __init__(self, path: str | Path = ":memory:"):
        self.conn = sqlite3.connect(str(path), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.executescript(SCHEMA)

    # ---------- заявки ----------
    def create_lead(
        self,
        *,
        source: str,
        type: str,
        name: str | None,
        phone: str | None,
        details: dict[str, Any],
        comment: str | None = None,
        client_tg_id: int | None = None,
        photo_file_id: str | None = None,
    ) -> dict:
        key = secrets.token_urlsafe(6).replace("_", "x").replace("-", "y")[:8]
        cur = self.conn.execute(
            "INSERT INTO leads(key, source, type, name, phone, comment, details, client_tg_id, photo_file_id, created_at)"
            " VALUES (?,?,?,?,?,?,?,?,?,?)",
            (key, source, type, name, phone, comment, json.dumps(details, ensure_ascii=False), client_tg_id, photo_file_id, time.time()),
        )
        self.conn.commit()
        return self.get_lead(cur.lastrowid)  # type: ignore[return-value]

    def get_lead(self, lead_id: int) -> dict | None:
        row = self.conn.execute("SELECT * FROM leads WHERE id=?", (lead_id,)).fetchone()
        if not row:
            return None
        d = dict(row)
        d["details"] = json.loads(d["details"] or "{}")
        return d

    def lead_by_public_id(self, public_id: str) -> dict | None:
        """public id = '<id>-<key>' (так сайт передаёт его в deep link)."""
        lid, _, key = public_id.partition("-")
        if not lid.isdigit():
            return None
        lead = self.get_lead(int(lid))
        if not lead or not secrets.compare_digest(lead["key"], key):
            return None
        return lead

    def bind_lead_client(self, lead_id: int, tg_id: int) -> None:
        self.conn.execute("UPDATE leads SET client_tg_id=? WHERE id=? AND client_tg_id IS NULL", (tg_id, lead_id))
        self.conn.commit()

    def set_lead_status(self, lead_id: int, status: str, by: int | None = None, order_no: int | None = None) -> None:
        self.conn.execute(
            "UPDATE leads SET status=?, taken_by=COALESCE(?, taken_by), order_no=COALESCE(?, order_no) WHERE id=?",
            (status, by, order_no, lead_id),
        )
        self.conn.commit()

    def leads(self, status: str | None = "new", limit: int = 10) -> list[dict]:
        q = "SELECT id FROM leads" + (" WHERE status=?" if status else "") + " ORDER BY id DESC LIMIT ?"
        args = (status, limit) if status else (limit,)
        return [self.get_lead(r["id"]) for r in self.conn.execute(q, args).fetchall()]  # type: ignore[misc]

    # ---------- заказы ----------
    def seed_demo_orders(self, orders: list[dict]) -> None:
        now = time.time()
        for o in orders:
            self.conn.execute(
                "INSERT OR IGNORE INTO orders(no, model, fault, stage, eta, demo, created_at, updated_at) VALUES (?,?,?,?,?,1,?,?)",
                (o["no"], o["model"], o["fault"], o["stage"], o.get("eta"), now, now),
            )
        self.conn.commit()

    def create_order(
        self,
        *,
        model: str,
        fault: str,
        client_name: str | None = None,
        client_phone: str | None = None,
        client_tg_id: int | None = None,
        lead_id: int | None = None,
        stage: str = "accepted",
        eta: str | None = None,
    ) -> dict:
        if stage not in STAGE_IDS:
            raise TransitionError(stage)
        row = self.conn.execute("SELECT MAX(no) AS m FROM orders WHERE demo=0").fetchone()
        no = max(FIRST_ORDER_NO, (row["m"] or 0) + 1)
        now = time.time()
        self.conn.execute(
            "INSERT INTO orders(no, model, fault, stage, eta, client_name, client_phone, client_tg_id, lead_id, created_at, updated_at)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (no, model, fault, stage, eta, client_name, client_phone, client_tg_id, lead_id, now, now),
        )
        if client_tg_id:
            self.conn.execute("INSERT OR IGNORE INTO subs(order_no, tg_id) VALUES (?,?)", (no, client_tg_id))
        self.conn.commit()
        return self.get_order(no)  # type: ignore[return-value]

    def get_order(self, no: int) -> dict | None:
        row = self.conn.execute("SELECT * FROM orders WHERE no=?", (no,)).fetchone()
        return dict(row) if row else None

    def set_stage(self, no: int, stage: str) -> dict:
        order = self.get_order(no)
        if not order:
            raise TransitionError(f"order {no} not found")
        if not can_transition(order["stage"], stage):
            raise TransitionError(f"{order['stage']} -> {stage}")
        self.conn.execute("UPDATE orders SET stage=?, updated_at=? WHERE no=?", (stage, time.time(), no))
        self.conn.commit()
        return self.get_order(no)  # type: ignore[return-value]

    def reset_stage(self, no: int, stage: str) -> None:
        """Только для демо: откатить заказ, чтобы показать сценарий ещё раз."""
        self.conn.execute("UPDATE orders SET stage=?, updated_at=? WHERE no=?", (stage, time.time(), no))
        self.conn.commit()

    def active_orders(self, limit: int = 15) -> list[dict]:
        rows = self.conn.execute("SELECT * FROM orders WHERE stage!='ready' ORDER BY updated_at DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]

    def subscribe(self, no: int, tg_id: int) -> None:
        self.conn.execute("INSERT OR IGNORE INTO subs(order_no, tg_id) VALUES (?,?)", (no, tg_id))
        self.conn.commit()

    def subscribers(self, no: int) -> list[int]:
        return [r["tg_id"] for r in self.conn.execute("SELECT tg_id FROM subs WHERE order_no=?", (no,)).fetchall()]

    def orders_of(self, tg_id: int) -> list[dict]:
        rows = self.conn.execute(
            "SELECT o.* FROM orders o JOIN subs s ON s.order_no=o.no WHERE s.tg_id=? ORDER BY o.updated_at DESC", (tg_id,)
        ).fetchall()
        return [dict(r) for r in rows]

    # ---------- режим мастера (DEMO_MODE) ----------
    def toggle_demo_admin(self, tg_id: int) -> bool:
        if self.is_demo_admin(tg_id):
            self.conn.execute("DELETE FROM demo_admins WHERE tg_id=?", (tg_id,))
            on = False
        else:
            self.conn.execute("INSERT INTO demo_admins(tg_id) VALUES (?)", (tg_id,))
            on = True
        self.conn.commit()
        return on

    def is_demo_admin(self, tg_id: int) -> bool:
        return self.conn.execute("SELECT 1 FROM demo_admins WHERE tg_id=?", (tg_id,)).fetchone() is not None

    def demo_admins(self) -> list[int]:
        return [r["tg_id"] for r in self.conn.execute("SELECT tg_id FROM demo_admins").fetchall()]
