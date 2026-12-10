"""Part A: clean the canteen's orders and answer the manager's questions."""
from __future__ import annotations

import csv
from collections import Counter
from datetime import datetime
from pathlib import Path

PAYMENTS = ("cash", "upi", "card")
TIMESTAMP_FORMATS = ("%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M")


def load_menu(path: str | Path) -> dict[str, dict]:
    """The menu as {item: {"category": str, "price": float}}."""
    with open(path, newline="", encoding="utf-8") as f:
        return {r["item"]: {"category": r["category"], "price": float(r["price"])} for r in csv.DictReader(f)}


def load_orders(path: str | Path) -> list[dict]:
    """Every row of the raw orders CSV as a dict of strings, in file order."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _parse_timestamp(text: str) -> datetime | None:
    for fmt in TIMESTAMP_FORMATS:
        try:
            return datetime.strptime(text.strip(), fmt)
        except ValueError:
            continue
    return None


def _parse_qty(text: str) -> int | None:
    text = text.strip()
    if not text.isdecimal() or int(text) == 0:
        return None
    return int(text)


def normalise_name(name: str) -> str:
    """Lower case with single spaces, so differently typed names compare equal."""
    return " ".join(name.split()).lower()


def clean(rows: list[dict], menu: dict[str, dict]) -> list[dict]:
    """The orders you can trust, in file order (duplicates and broken rows removed)."""
    names = {normalise_name(item): item for item in menu}
    seen_ids: set[str] = set()
    orders = []
    for row in rows:
        order_id = row["order_id"]
        if order_id in seen_ids:
            continue
        seen_ids.add(order_id)

        ts = _parse_timestamp(row["timestamp"] or "")
        qty = _parse_qty(row["qty"] or "")
        item = names.get(normalise_name(row["item"] or ""))
        payment = (row["payment"] or "").strip().lower()
        if ts is None or qty is None or item is None or payment not in PAYMENTS:
            continue

        orders.append({"order_id": order_id, "ts": ts, "student_id": row["student_id"], "item": item,
                       "qty": qty, "payment": payment, "price": menu[item]["price"]})
    return orders


def total_revenue(orders: list[dict]) -> float:
    """The sum of qty * price, rounded to 2 decimals."""
    return round(float(sum(o["qty"] * o["price"] for o in orders)), 2)


def top_items(orders: list[dict], n: int = 3) -> list[tuple[str, int]]:
    """The n items sold most by quantity; a tie goes in alphabetical order."""
    totals: Counter = Counter()
    for o in orders:
        totals[o["item"]] += o["qty"]
    return sorted(totals.items(), key=lambda pair: (-pair[1], pair[0]))[:n]


def busiest_hour(orders: list[dict]) -> int:
    """The hour with the most orders; a tie gives the earlier hour."""
    counts = Counter(o["ts"].hour for o in orders)
    return min(counts, key=lambda hour: (-counts[hour], hour))


def revenue_by_day(orders: list[dict]) -> dict[str, float]:
    """Money taken per day, in date order."""
    totals: dict[str, float] = {}
    for o in orders:
        day = o["ts"].date().isoformat()
        totals[day] = totals.get(day, 0.0) + o["qty"] * o["price"]
    return {day: round(totals[day], 2) for day in sorted(totals)}
