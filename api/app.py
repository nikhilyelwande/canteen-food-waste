"""Part C (stretch): a small API over your cleaned data.

    uvicorn api.app:app --reload      then open http://127.0.0.1:8000/docs
"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException

from canteen.analysis import (busiest_hour, clean, load_menu, load_orders, normalise_name,
                              top_items, total_revenue)

ROOT = Path(__file__).resolve().parents[1]
app = FastAPI(title="Canteen")


def menu() -> dict[str, dict]:
    return load_menu(ROOT / "data" / "menu.csv")


def orders() -> list[dict]:
    return clean(load_orders(ROOT / "data" / "orders.csv"), menu())


@app.get("/summary")
def summary() -> dict:
    """Total revenue, the busiest hour and the top 3 items."""
    sold = orders()
    return {
        "total_revenue": total_revenue(sold),
        "busiest_hour": busiest_hour(sold),
        "top_items": [{"item": item, "qty": qty} for item, qty in top_items(sold, 3)],
    }


@app.get("/items/{name}")
def item(name: str) -> dict:
    """Quantity and revenue for one menu item (any capitals); 404 when it isn't on the menu."""
    wanted = normalise_name(name)
    match = next((m for m in menu() if normalise_name(m) == wanted), None)
    if match is None:
        raise HTTPException(404, f"{name} is not on the menu")
    sold = [o for o in orders() if o["item"] == match]
    return {"item": match, "qty": sum(o["qty"] for o in sold), "revenue": total_revenue(sold)}
