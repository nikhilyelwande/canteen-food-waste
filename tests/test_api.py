"""API tests with fixed orders, so they run without the generated data files."""
from datetime import datetime

import pytest
from fastapi import HTTPException

from api import app as api

MENU = {"Samosa": {"category": "Snacks", "price": 15.0}, "Lassi": {"category": "Drinks", "price": 35.0}}
ORDERS = [{"order_id": "A", "ts": datetime(2026, 8, 3, 12), "student_id": "S001", "item": "Samosa",
           "qty": 2, "payment": "upi", "price": 15.0}]


@pytest.fixture(autouse=True)
def fixed_data(monkeypatch):
    monkeypatch.setattr(api, "menu", lambda: MENU)
    monkeypatch.setattr(api, "orders", lambda: ORDERS)


def test_item_accepts_any_capitals():
    assert api.item("SAMOSA") == {"item": "Samosa", "qty": 2, "revenue": 30.0}


def test_menu_item_nobody_ordered_is_zero():
    assert api.item("lassi") == {"item": "Lassi", "qty": 0, "revenue": 0.0}


def test_unknown_item_is_404():
    with pytest.raises(HTTPException) as error:
        api.item("pizza")
    assert error.value.status_code == 404
