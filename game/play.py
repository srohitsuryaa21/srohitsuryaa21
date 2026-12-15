"""Turn a GitHub issue title into a move, and write the reply.

The title and the player name come from strangers, so both are matched against
strict patterns and never reach a shell.
"""
import datetime as dt
import json
import os
import pathlib
import re
import sys
from zoneinfo import ZoneInfo

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import connect4 as c4  # noqa: E402
import draw  # noqa: E402
import page  # noqa: E402

REPO = "https://github.com/srohitsuryaa21/srohitsuryaa21"
STATE = HERE / "state.json"
GUESSES = HERE.parent / "wind" / "guesses.json"
BODY = "Just+press+the+green+button.+The+page+updates+in+about+a+minute."
NEW = {"board": [[] for _ in range(c4.COLS)], "over": False, "wins": {"visitors": 0, "bot": 0, "draws": 0}, "recent": []}


def link(title):
    return f"{REPO}/issues/new?title={title.replace('|', '%7C')}&body={BODY}"


def load(path, default):
    return json.loads(path.read_text()) if path.exists() else default


def render(state, status, fresh=None, line=None):
    board = draw.board(state, status, fresh or {}, line, lambda c: link(f"connect4|{c}"))
    names = ", ".join(f"[{p}](https://github.com/{p})" for p in state["recent"])
    page.update("game", board + "\n\n" + (f"Last players: {names}" if names else "Nobody has played yet. Be the first."))
    STATE.write_text(json.dumps(state) + "\n")


def drop(state, col, player):
    """Play one visitor move and the bot's answer. Returns the reply to post."""
    if state["over"]:
        state["board"], state["over"] = [[] for _ in range(c4.COLS)], False
    board, c = state["board"], col - 1
    if len(board[c]) == c4.ROWS:
        return f"Column {col} is full, so nothing changed. Try another one."

    fresh, line, winner = {}, None, None
    board[c].append(c4.VISITOR)
    fresh[(c, len(board[c]) - 1)] = 0
    line, reply = c4.winning_line(board, c), None
    if line:
        winner = "visitors"
    elif not c4.open_columns(board):
        winner = "draws"
    else:
        reply = c4.bot_move(board)
        board[reply].append(c4.BOT)
        fresh[(reply, len(board[reply]) - 1)] = 0.7
        line = c4.winning_line(board, reply)
        winner = "bot" if line else None if c4.open_columns(board) else "draws"

    state["recent"] = ([player] + [p for p in state["recent"] if p != player])[:5]
    said = f"You played column {col}" + (f" and my bot answered in column {reply + 1}." if reply is not None else ".")
    if winner:
        state["over"] = True
        state["wins"][winner] += 1
        result = {"visitors": "You beat my bot!", "bot": "My bot won this one.", "draws": "It's a draw."}[winner]
        render(state, [result.replace("You", "A visitor", 1) if winner == "visitors" else result,
                       "Click a column for a new game."], fresh, line)
        return f"{said} {result} Click any column to start a new game: https://github.com/srohitsuryaa21"
    render(state, [f"Bot played column {reply + 1}.", "Your move: click a column."], fresh)
    return f"{said} Your move: https://github.com/srohitsuryaa21"


def guess(speed, player):
    tomorrow = str(dt.datetime.now(ZoneInfo("Europe/Berlin")).date() + dt.timedelta(days=1))
    book = load(GUESSES, {})
    book.setdefault(tomorrow, {})[player] = speed
    GUESSES.write_text(json.dumps(book, indent=1) + "\n")
    return (f"Got it: {speed} m/s in Fulda on {tomorrow}. Once that day has been measured, "
            "the page shows whether you beat my model. Guess again before midnight in Germany to change it.")


def main(title, player):
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", player):
        raise SystemExit("unexpected player name")
    if m := re.fullmatch(r"connect4\|([1-7])", title.strip()):
        return drop(load(STATE, NEW), int(m[1]), player)
    if m := re.fullmatch(r"wind\|(\d{1,2}(?:\.\d)?)", title.strip()):
        if float(m[1]) <= 40:
            return guess(float(m[1]), player)
    return "I couldn't read that move, so nothing changed. Use the links on https://github.com/srohitsuryaa21"


if __name__ == "__main__":
    if sys.argv[1:] == ["reset"]:
        render(json.loads(json.dumps(NEW)), ["An empty board.", "Click a column to start."])
    else:
        print(main(os.environ["TITLE"], os.environ["PLAYER"]))
