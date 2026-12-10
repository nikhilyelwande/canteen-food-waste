"""Part D: forecast how much of each item the canteen will sell, and turn it into a cooking plan."""
from __future__ import annotations

from datetime import date, timedelta

from canteen.methods import daily_table, total_regression


def forecast(orders: list[dict], days: int = 7, method=total_regression) -> dict[str, dict[str, int]]:
    """{"YYYY-MM-DD": {item: quantity}} for the `days` days after the last order date."""
    if not orders:
        return {}
    first, items, history = daily_table(orders)
    predicted = method(history, first, days)
    start = first + timedelta(days=len(history))
    return {
        (start + timedelta(days=i)).isoformat(): {item: int(round(float(q))) for item, q in zip(items, row)}
        for i, row in enumerate(predicted)
    }


def cooking_plan(fc: dict[str, dict[str, int]]) -> list[str]:
    """One line per item for the cook, in alphabetical order."""
    items = sorted({item for day in fc.values() for item in day})
    lines = []
    for item in items:
        per_day = {day: quantities.get(item, 0) for day, quantities in fc.items()}
        best = max(per_day, key=per_day.get)
        label = date.fromisoformat(best).strftime("%a")
        lines.append(f"{item}: cook {sum(per_day.values())} over the next {len(fc)} days, "
                     f"most on {label} {best} ({per_day[best]})")
    return lines


def mae(fc: dict[str, dict[str, int]], actual: dict[str, dict[str, int]]) -> float:
    """Mean absolute error over every (date, item) in `actual`. Lower is better."""
    errors = [abs(fc.get(d, {}).get(i, 0) - q) for d in actual for i, q in actual[d].items()]
    return sum(errors) / len(errors)
