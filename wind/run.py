"""Make today's forecast, score the old ones, and redraw the profile card."""
import datetime as dt
import json
import pathlib
import sys
from zoneinfo import ZoneInfo

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import card  # noqa: E402
import model  # noqa: E402
import page  # noqa: E402

LOG = ROOT / "wind" / "log.json"
GUESSES = ROOT / "wind" / "guesses.json"
YEAR = 365


def standings(log, measured):
    """Who came closer than the model, counted over every scored day."""
    beat, tried = {}, 0
    book = json.loads(GUESSES.read_text()) if GUESSES.exists() else {}
    for day, guesses in book.items():
        if day not in measured or day not in log:
            continue
        for player, value in guesses.items():
            tried += 1
            if abs(value - measured[day]) < abs(log[day] - measured[day]):
                beat[player] = beat.get(player, 0) + 1
    if not tried:
        return "No guesses have been scored yet."
    top = sorted(beat.items(), key=lambda x: (-x[1], x[0].lower()))[:5]
    names = ", ".join(f"[{p}](https://github.com/{p}) ({n})" for p, n in top)
    return (f"Visitors have beaten the model on {sum(beat.values())} of {tried} guesses."
            + (f" Best so far: {names}" if names else ""))


def main():
    today = dt.datetime.now(ZoneInfo("Europe/Berlin")).date()
    dates, rows = model.fetch(today)
    if dates[-1] != today - dt.timedelta(days=1):
        raise SystemExit(f"Yesterday's weather is not in yet (newest day: {dates[-1]}).")

    X, y = model.design(dates, rows), rows[model.WARMUP:, 0]
    n = len(y)
    log = json.loads(LOG.read_text()) if LOG.exists() else {}
    log.setdefault(str(today), round(model.predict(X, y, n), 2))  # a forecast is never changed once made
    LOG.write_text(json.dumps(log, indent=1) + "\n")

    # Days before the page went live are replayed, each trained only on earlier days.
    days = dates[-YEAR:]
    made = np.array([log.get(str(d), model.predict(X, y, n - YEAR + i)) for i, d in enumerate(days)])
    real, before = y[-YEAR:], y[-YEAR - 1:-1]
    miss, naive = abs(made - real).mean(), abs(before - real).mean()
    live = sum(str(d) in log for d in dates)

    state = dict(today=today, forecast=log[str(today)], miss=miss,
                 history=[(d, float(a), float(f)) for d, a, f in zip(days[-14:], real[-14:], made[-14:])])
    for theme in card.THEMES:
        (ROOT / "assets" / f"card-{theme}.svg").write_text(card.svg(theme, state), encoding="utf-8")

    replayed = "" if str(days[-1]) in log else " (replayed)"
    verdict = "so the model is ahead" if miss < naive else "so the simple guess is ahead"
    scored = {0: "The first live forecast will be scored tomorrow.",
              1: "One live forecast has been scored so far."}.get(live, f"{live} live forecasts have been scored so far.")
    text = (f"**Today:** {log[str(today)]:.1f} m/s. **Yesterday:** forecast {made[-1]:.1f}, measured {real[-1]:.1f}{replayed}.\n\n"
            f"Over the past year it missed by {miss:.2f} m/s on average. Guessing \"same as yesterday\" "
            f"missed by {naive:.2f}, {verdict}. {scored}")
    page.update("wind", text)
    page.update("guess", standings(log, {str(d): float(v) for d, v in zip(dates, rows[:, 0])}))
    print(text)


if __name__ == "__main__":
    main()
