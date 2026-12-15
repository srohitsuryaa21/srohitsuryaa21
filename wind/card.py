"""Draw the animated profile card as a self-contained SVG."""
import base64
import datetime as dt
import pathlib

HERE = pathlib.Path(__file__).parent
FONT = base64.b64encode((HERE / "manrope-subset.woff2").read_bytes()).decode()
INK, CREAM, RED = "#0d0d0c", "#ece8df", "#ff4d1f"
THEMES = {"dark": dict(bg=INK, fg=CREAM, dim="#a39e92", line="#33322e"),
          "light": dict(bg=CREAM, fg=INK, dim="#625e55", line="#cbc5b7")}


def day(d):
    return f"{d.day} {d:%b}"


def svg(theme, s):
    """s: today, forecast, history [(date, measured, forecast)], miss, naive."""
    c = THEMES[theme]
    hist = s["history"]
    x0, x1, y0, y1 = 372, 780, 306, 396
    top = max([v for _, a, f in hist for v in (a, f)] + [s["forecast"]]) * 1.08
    px = lambda i: x0 + (x1 - x0) * i / len(hist)
    py = lambda v: y1 - (y1 - y0) * v / top
    pts = " ".join(f"{px(i):.1f},{py(a):.1f}" for i, (_, a, _) in enumerate(hist))
    dots = "".join(f'<circle cx="{px(i):.1f}" cy="{py(a):.1f}" r="3" fill="{c["fg"]}"/>'
                   for i, (_, a, _) in enumerate(hist))
    rings = "".join(f'<circle cx="{px(i):.1f}" cy="{py(f):.1f}" r="5" fill="none" stroke="{RED}" stroke-width="2"/>'
                    for i, (_, _, f) in enumerate(hist))
    tx, ty = px(len(hist)), py(s["forecast"])
    turn = min(40, 26 / max(s["forecast"], 0.3))  # seconds per turn: more wind, faster rotor
    blade = "M0 0C-5 -9 -5 -18 -2.6 -30L-.6 -62 .8 -62 2.6 -10Z"
    blades = "".join(f'<path d="{blade}" transform="rotate({a})"/>' for a in (0, 120, 240))
    last_day, last_actual, last_forecast = hist[-1]
    label = (f"I build the model and the system it lives in. Wind forecast for Fulda on {day(s['today'])}: "
             f"{s['forecast']:.1f} metres per second.")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 488" role="img" aria-label="{label}">
<style>
@font-face{{font-family:M;src:url(data:font/woff2;base64,{FONT}) format("woff2");font-weight:200 800}}
text{{font-family:M,system-ui,sans-serif;fill:{c["fg"]};font-size:16px;font-weight:500}}
.h{{font-size:44px;font-weight:600;letter-spacing:-.045em}}
.n{{font-size:68px;font-weight:600;letter-spacing:-.05em}}
.d{{fill:{c["dim"]}}}.b{{font-weight:700}}
.rotor{{animation:turn {turn:.1f}s linear infinite}}
.pulse{{transform-box:fill-box;transform-origin:center;animation:pulse 2.6s ease-out infinite}}
.sun{{animation:drop 1.5s cubic-bezier(.3,0,.5,1) both}}
@keyframes turn{{to{{transform:rotate(360deg)}}}}
@keyframes pulse{{from{{transform:scale(1);opacity:.6}}to{{transform:scale(3.2);opacity:0}}}}
@keyframes drop{{0%{{transform:translateY(-190px)}}45%{{transform:none}}64%{{transform:translateY(-40px)}}82%{{transform:none}}91%{{transform:translateY(-8px)}}100%{{transform:none}}}}
@media (prefers-reduced-motion:reduce){{.rotor,.pulse,.sun{{animation:none}}}}
</style>
<rect width="840" height="488" fill="{c["bg"]}"/>
<text class="h" x="46" y="90">I build the model and</text>
<text class="h" x="46" y="140">the system it lives in.</text>
<text class="d" x="48" y="184" style="font-size:18px">Software developer &amp; data scientist</text>
<text x="48" y="212" style="font-size:18px">rohitsuryaa.com</text>
<svg x="604" y="48" width="188" height="188" viewBox="0 0 188 188">
<rect width="188" height="188" fill="{c["fg"]}"/>
<circle class="sun" cx="132" cy="142" r="46" fill="{RED}"/>
<path d="M69.6 76h4.8l2.6 112h-10z" fill="{c["bg"]}"/>
<g transform="translate(72 74)" fill="{c["bg"]}"><g class="rotor">{blades}</g><circle r="5"/></g>
</svg>
<path d="M48 268H792" stroke="{c["line"]}"/>
<text class="d" x="48" y="304">Wind in Fulda, {day(s["today"])}</text>
<text class="n" x="44" y="370">{s["forecast"]:.1f}<tspan dx="10" style="font-size:24px;letter-spacing:0">m/s</tspan></text>
<text class="d" x="48" y="402">My model's forecast for today</text>
<path d="M{x0} {y1}H{x1 + 12}" stroke="{c["line"]}"/>
<polyline points="{pts}" fill="none" stroke="{c["fg"]}" stroke-width="2" stroke-linejoin="round"/>
{dots}{rings}
<circle class="pulse" cx="{tx:.1f}" cy="{ty:.1f}" r="7" fill="{RED}"/>
<circle cx="{tx:.1f}" cy="{ty:.1f}" r="7" fill="{RED}"/>
<circle cx="{x0}" cy="415" r="3" fill="{c["fg"]}"/><text class="d" x="{x0 + 11}" y="421">measured</text>
<circle cx="{x0 + 104}" cy="415" r="5" fill="none" stroke="{RED}" stroke-width="2"/><text class="d" x="{x0 + 117}" y="421">forecast</text>
<text class="d" x="792" y="421" text-anchor="end">today</text>
<text x="48" y="456">{day(last_day)}: forecast {last_forecast:.1f}, measured {last_actual:.1f}.</text>
<text class="d" x="792" y="456" text-anchor="end">Average miss over a year: <tspan class="b" fill="{c["fg"]}">{s["miss"]:.2f} m/s</tspan></text>
</svg>
'''
