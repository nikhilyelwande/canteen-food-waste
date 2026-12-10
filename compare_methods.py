"""Prints the numbers for RESEARCH.md, then next week's forecast and cooking plan.

    python compare_methods.py
"""
from __future__ import annotations

from datetime import timedelta
from pathlib import Path

from canteen.analysis import clean, load_menu, load_orders
from canteen.forecast import cooking_plan, forecast, mae
from canteen.methods import METHODS, daily_table

DATA = Path(__file__).resolve().parent / "data"
TEST_WEEKS = 6


def backtest(orders: list[dict], method, weeks_back: int) -> float:
    """Hide one week (1 = the last week), forecast it from earlier orders, return the MAE."""
    first, items, table = daily_table(orders)
    start = len(table) - 7 * weeks_back
    cutoff = first + timedelta(days=start)
    past = [o for o in orders if o["ts"].date() < cutoff]
    actual = {(cutoff + timedelta(days=i)).isoformat(): {item: int(q) for item, q in zip(items, table[start + i])}
              for i in range(7)}
    return mae(forecast(past, 7, method), actual)


def describe(orders: list[dict]) -> None:
    first, _, table = daily_table(orders)
    totals = table.sum(axis=1)
    last = first + timedelta(days=len(totals) - 1)
    print(f"{len(orders)} clean orders, {first} to {last}")
    print(f"Hidden week: {last - timedelta(days=6)} to {last}")
    print("\nAverage items sold per weekday:")
    for offset in sorted(range(7), key=lambda i: (first + timedelta(days=i)).weekday()):
        print(f"  {(first + timedelta(days=offset)).strftime('%a')}: {totals[offset::7].mean():.1f}")
    print("\nTotal items sold per week (oldest first):")
    print(" ", [int(totals[i:i + 7].sum()) for i in range(len(totals) % 7, len(totals), 7)])


def main() -> None:
    orders = clean(load_orders(DATA / "orders.csv"), load_menu(DATA / "menu.csv"))
    describe(orders)
    print(f"\n{'Method':36}{'last week':>10}{f'avg of {TEST_WEEKS} weeks':>16}")
    for name, method in METHODS.items():
        errors = [backtest(orders, method, w) for w in range(1, TEST_WEEKS + 1)]
        print(f"{name:36}{errors[0]:10.2f}{sum(errors) / TEST_WEEKS:16.2f}")
    print("\nCooking plan:")
    print("\n".join(cooking_plan(forecast(orders))))


if __name__ == "__main__":
    main()
