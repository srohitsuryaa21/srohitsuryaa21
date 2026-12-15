"""Draw the board as seven clickable column images plus a score panel."""
import base64
import hashlib
import pathlib

from connect4 import BOT, COLS, ROWS

HERE = pathlib.Path(__file__).resolve().parent
FONT = base64.b64encode((HERE.parent / "wind" / "manrope-subset.woff2").read_bytes()).decode()
INK, CREAM, RED, DIM, HOLE = "#0d0d0c", "#ece8df", "#ff4d1f", "#a39e92", "#22211e"
W, CELL, TOP, H, PANEL = 60, 54, 64, 400, 428


def cell_y(row):
    return TOP + CELL * (ROWS - 1 - row) + CELL / 2


def column(board, c, fresh, line):
    """One column. Discs dropped in the newest turn fall into place."""
    parts = []
    for r in range(ROWS):
        y = cell_y(r)
        parts.append(f'<circle cx="30" cy="{y}" r="22" fill="{HOLE}"/>')
        if r < len(board[c]):
            who = board[c][r]
            delay = fresh.get((c, r))
            move = f' class="fall" style="--d:{-y:.0f}px;animation-delay:{delay}s"' if delay is not None else ""
            parts.append(f'<g{move}><circle cx="30" cy="{y}" r="22" fill="{RED if who == BOT else CREAM}"/>')
            if line and (c, r) in line:
                parts.append(f'<circle cx="30" cy="{y}" r="8" fill="{INK}"/>')
            parts.append("</g>")
    arrow = "" if len(board[c]) == ROWS and not line else \
        f'<path d="M21 27l9 9 9-9" fill="none" stroke="{RED}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><style>
.fall{{animation:fall .55s cubic-bezier(.5,0,.8,.6) both}}
@keyframes fall{{from{{transform:translateY(var(--d))}}}}
@media (prefers-reduced-motion:reduce){{.fall{{animation:none}}}}
</style><rect width="{W}" height="{H}" fill="{INK}"/>{arrow}{"".join(parts)}</svg>'''


def panel(status, wins):
    score = "".join(
        f'<text x="{x}" y="318" style="font-size:58px;font-weight:600;letter-spacing:-.04em" fill="{colour}">{wins[key]}</text>'
        f'<text x="{x}" y="348" fill="{DIM}">{name}</text>'
        for x, key, name, colour in ((40, "visitors", "Visitors", CREAM), (168, "bot", "My bot", RED), (296, "draws", "Draws", DIM)))
    lines = "".join(f'<text x="40" y="{170 + 28 * i}" fill="{CREAM}">{t}</text>' for i, t in enumerate(status))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PANEL} {H}"><style>
@font-face{{font-family:M;src:url(data:font/woff2;base64,{FONT}) format("woff2");font-weight:200 800}}
text{{font-family:M,system-ui,sans-serif;font-size:20px;font-weight:500}}
</style><rect width="{PANEL}" height="{H}" fill="{INK}"/>
<text x="38" y="76" fill="{CREAM}" style="font-size:40px;font-weight:600;letter-spacing:-.045em">Beat my bot</text>
<text x="40" y="110" fill="{DIM}">You're cream. It's orange.</text>{lines}{score}</svg>'''


def save(name, svg, out):
    """Name files by content, so GitHub's image cache never shows an old board."""
    path = out / f"{name}-{hashlib.sha256(svg.encode()).hexdigest()[:8]}.svg"
    path.write_text(svg, encoding="utf-8", newline="\n")
    return path.name


def board(state, status, fresh, line, link):
    out = HERE / "board"
    out.mkdir(exist_ok=True)
    for old in out.glob("*.svg"):
        old.unlink()
    html = ""
    for c in range(COLS):
        name = save(f"c{c + 1}", column(state["board"], c, fresh, line), out)
        html += f'<a href="{link(c + 1)}"><img src="game/board/{name}" width="7%" align="top" alt="Drop in column {c + 1}"></a>'
    name = save("panel", panel(status, state["wins"]), out)
    return html + f'<img src="game/board/{name}" width="50%" align="top" alt="{" ".join(status)}">'
