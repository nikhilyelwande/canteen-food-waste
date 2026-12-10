"""Tests for the tricky cases: dates, duplicates, ties and days without orders."""
from datetime import datetime

from canteen.analysis import busiest_hour, clean, top_items
from canteen.forecast import forecast
from canteen.methods import daily_table

MENU = {"Samosa": {"category": "Snacks", "price": 15.0}, "Lassi": {"category": "Drinks", "price": 35.0}}


def row(order_id, ts="2026-08-14 12:00", item="Samosa", qty="1", payment="upi"):
    return {"order_id": order_id, "timestamp": ts, "student_id": "S001", "item": item, "qty": qty,
            "price": "15", "payment": payment, "feedback": ""}


def order(day, item="Samosa", qty=2, hour=12):
    return {"order_id": f"{day}{item}{hour}", "ts": datetime(2026, 8, day, hour), "student_id": "S001",
            "item": item, "qty": qty, "payment": "upi", "price": 15.0}


def test_slash_date_is_day_first():
    assert clean([row("A", ts="03/08/2026 09:15")], MENU)[0]["ts"] == datetime(2026, 8, 3, 9, 15)


def test_impossible_date_bad_qty_and_bad_payment_are_dropped():
    rows = [row("A", ts="32/13/2026 25:61"), row("B", qty="-1"), row("C", qty="1.5"),
            row("D", qty=""), row("E", payment="cheque")]
    assert clean(rows, MENU) == []


def test_later_copy_of_a_broken_order_is_still_a_duplicate():
    assert clean([row("A", qty="0"), row("A", qty="2")], MENU) == []


def test_ties():
    orders = [order(1, "Samosa", hour=13), order(1, "Lassi", hour=9)]
    assert top_items(orders, 2) == [("Lassi", 2), ("Samosa", 2)]
    assert busiest_hour(orders) == 9


def test_day_without_orders_counts_as_zero():
    _, _, table = daily_table([order(1), order(3)])
    assert table[:, 0].tolist() == [2, 0, 2]


def test_forecast_works_with_very_little_data():
    fc = forecast([order(1), order(2)], days=7)
    assert len(fc) == 7 and all(q >= 0 for day in fc.values() for q in day.values())


def test_row_with_missing_fields_is_dropped():
    short = {"order_id": "A", "timestamp": None, "student_id": "S001", "item": None, "qty": None, "payment": None}
    assert clean([short], MENU) == []
