"""The forecasting methods compared in RESEARCH.md.

Each method takes `history` (one row per day, one column per item) and the date of the
first row, and returns an array with one row per future day.
"""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np


def daily_table(orders: list[dict]) -> tuple[date, list[str], np.ndarray]:
    """Quantity sold per (day, item). Days without orders stay 0."""
    first = min(o["ts"] for o in orders).date()
    last = max(o["ts"] for o in orders).date()
    items = sorted({o["item"] for o in orders})
    column = {item: i for i, item in enumerate(items)}
    table = np.zeros(((last - first).days + 1, len(items)))
    for o in orders:
        table[(o["ts"].date() - first).days, column[o["item"]]] += o["qty"]
    return first, items, table


def last_week(history: np.ndarray, first: date, days: int) -> np.ndarray:
    """The simple guess: repeat the last 7 days."""
    week = history[-7:]
    return np.array([week[i % len(week)] for i in range(days)])


def weekday_average(history: np.ndarray, first: date, days: int, weeks: int = 4) -> np.ndarray:
    """Average of the same weekday over the last few weeks."""
    result = []
    for step in range(days):
        same_day = history[(len(history) + step) % 7::7]
        result.append(same_day[-weeks:].mean(axis=0) if len(same_day) else history.mean(axis=0))
    return np.array(result)


def _weekday_trend(series: np.ndarray, first: date, days: int) -> np.ndarray:
    """Least-squares fit of a straight-line trend plus one level per weekday."""
    def features(t: int) -> list[float]:
        weekday = (first + timedelta(days=t)).weekday()
        return [t] + [1.0 if weekday == d else 0.0 for d in range(7)]

    past = np.array([features(t) for t in range(len(series))])
    future = np.array([features(t) for t in range(len(series), len(series) + days)])
    weights = np.linalg.lstsq(past, series, rcond=None)[0]
    return np.clip(future @ weights, 0, None)


def item_regression(history: np.ndarray, first: date, days: int) -> np.ndarray:
    """A separate trend + weekday regression for every item."""
    if len(history) < 14:   # too little data to tell a trend from a weekday
        return weekday_average(history, first, days)
    return _weekday_trend(history, first, days)


def total_regression(history: np.ndarray, first: date, days: int) -> np.ndarray:
    """Regression on the canteen's total, then split by each item's share of sales."""
    if len(history) < 14:
        return weekday_average(history, first, days)
    total = _weekday_trend(history.sum(axis=1), first, days)
    share = history.sum(axis=0) / history.sum()
    return np.outer(total, share)


METHODS = {
    "Simple guess (last week)": last_week,
    "Same-weekday average (4 weeks)": weekday_average,
    "Regression per item": item_regression,
    "Regression on total x item share": total_regression,
}
