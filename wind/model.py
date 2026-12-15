"""Forecast the mean wind speed in Fulda one day ahead.

Ridge regression in plain NumPy. Each forecast is trained only on days before
the one it predicts, so the replayed history is as honest as the live one.
"""
import datetime as dt
import json
import math
import urllib.request

import numpy as np

LAT, LON = 50.55, 9.68
FIELDS = ["wind_speed_10m_mean", "wind_speed_10m_max", "surface_pressure_mean",
          "wind_direction_10m_dominant", "temperature_2m_mean"]
WARMUP = 8  # days of history the features need


def fetch(today, years=6):
    """Daily observations up to yesterday, as (dates, array of FIELDS)."""
    start = today - dt.timedelta(days=365 * years)
    url = ("https://archive-api.open-meteo.com/v1/archive"
           f"?latitude={LAT}&longitude={LON}&start_date={start}&end_date={today - dt.timedelta(days=1)}"
           f"&daily={','.join(FIELDS)}&timezone=Europe%2FBerlin&wind_speed_unit=ms")
    with urllib.request.urlopen(url, timeout=60) as r:
        daily = json.load(r)["daily"]
    rows = np.array([daily[f] for f in FIELDS], dtype=float).T
    dates = [dt.date.fromisoformat(d) for d in daily["time"]]
    while len(rows) and np.isnan(rows[-1]).any():  # the newest day can arrive late
        rows, dates = rows[:-1], dates[:-1]
    if np.isnan(rows).any():
        raise ValueError("gap in the weather history")
    return dates, rows


def features(dates, rows, i):
    """Inputs for day i, using days before i only."""
    day = dates[0] + dt.timedelta(days=i)
    w, gust, p, wd, t = rows[i - WARMUP:i].T
    a = 2 * math.pi * day.timetuple().tm_yday / 365.25
    d = math.radians(wd[-1])
    return [1, w[-1], w[-2], w[-3], w.mean(), gust[-1], p[-1] - 980, p[-1] - p[-2], p[-2] - p[-3],
            abs(p[-1] - p[-2]), math.sin(d), math.cos(d), w[-1] * math.sin(d), w[-1] * math.cos(d),
            t[-1] - t[-2], math.sin(a), math.cos(a)]


def design(dates, rows):
    """Feature rows for every day from WARMUP up to the day after the data ends."""
    return np.array([features(dates, rows, i) for i in range(WARMUP, len(rows) + 1)])


def predict(X, y, n, alpha=10.0):
    """Train on the first n days, then forecast the next one."""
    A, b = X[:n], y[:n]
    mu, sd = A[:, 1:].mean(0), A[:, 1:].std(0)
    Z = (A[:, 1:] - mu) / sd
    coef = np.linalg.solve(Z.T @ Z + alpha * np.eye(Z.shape[1]), Z.T @ (b - b.mean()))
    return max(0.0, float(b.mean() + (X[n, 1:] - mu) / sd @ coef))
