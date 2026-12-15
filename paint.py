"""Paint the city: one wide skyline and six project scenes, all as animated SVG."""
import functools, pathlib, random
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
H = pathlib.Path(__file__).parent
WARM = "#ffd08a"

def lerp(a, b, t):
    A, B = [[int(c[i:i+2], 16) for i in (1, 3, 5)] for c in (a, b)]
    return "#" + "".join(f"{round(x+(y-x)*t):02x}" for x, y in zip(A, B))

def R(x, y, w, h, f, **k):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{f}"' + "".join(f' {a.replace("_","-")}="{v}"' for a, v in k.items()) + "/>"
def P(d, f, **k):
    return f'<path d="{d}" fill="{f}"' + "".join(f' {a.replace("_","-")}="{v}"' for a, v in k.items()) + "/>"
def C(x, y, r, f, **k):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{f}"' + "".join(f' {a.replace("_","-")}="{v}"' for a, v in k.items()) + "/>"
def L(d, s, w, **k):
    return P(d, "none", stroke=s, stroke_width=w, stroke_linecap="round", stroke_linejoin="round", **k)

def windows(rnd, x, y, w, h, gx=9, gy=12, lit=.34, c=WARM):
    """Lit windows as one path per brightness, to keep the file small."""
    out = {.95: "", .55: "", .28: ""}
    for i in range(int((w-6)//gx)):
        for j in range(int((h-8)//gy)):
            if rnd.random() < lit:
                out[rnd.choice((.95, .55, .55, .28, .28))] += f"M{x+5+i*gx:.0f} {y+7+j*gy:.0f}h4v5h-4z"
    return "".join(P(d, c, opacity=o) for o, d in out.items() if d)

def tower(rnd, x, g, w, h, c, p, top="flat", lit=.34):
    """One building with a warm edge on the side that faces the sun."""
    s = {"flat": "", "spire": P(f"M{x+w/2-1.5:.1f} {g-h}l1.5 -46 1.5 46z", c),
         "step": R(x+w*.18, g-h-18, w*.64, 19, c)+R(x+w*.36, g-h-34, w*.28, 17, c),
         "slant": P(f"M{x} {g-h+1}V{g-h-26}L{x+w} {g-h+1}z", c)}[top]
    edge = x if x > p["sun"][0] else x+w-3
    return s + R(x, g-h, w, h, c) + R(edge, g-h, 3, h, p["rim"], opacity=.5) + windows(rnd, x, g-h, w, h, lit=lit)

@functools.cache
def face(weight):
    return instantiateVariableFont(TTFont(H/"manrope-subset.woff2"), {"wght": weight})

def text(x, y, words, size, weight, spacing, opacity=1):
    """Lettering as shapes, so it never waits for a font to load."""
    f = face(weight); k = size/f["head"].unitsPerEm; glyphs, cmap = f.getGlyphSet(), f.getBestCmap()
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for ch in words:
        g = glyphs[cmap[ord(ch)]]; g.draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += g.width*k+spacing*size
    return P(pen.getCommands(), "#fff6ee", opacity=opacity)

# ---- landmarks: drawn around x = 0 with the ground at y = 0 ----
def turbine(p, h=270, r=118, dur=14, start=20):
    blade = f"M0 0C{-r*.085:.1f} {-r*.14:.1f} {-r*.075:.1f} {-r*.3:.1f} {-r*.035:.1f} {-r*.5:.1f}L{-r*.008:.1f} {-r}L{r*.012:.1f} {-r}L{r*.04:.1f} {-r*.16:.1f}Z"
    b = "".join(P(blade, "#f7e9ea", transform=f"rotate({a+start})")+P(f"M0 0L{r*.012:.1f} {-r}L{r*.04:.1f} {-r*.16:.1f}Z", "#b79bb8", transform=f"rotate({a+start})") for a in (0, 120, 240))
    k = r/118
    return (P(f"M{-4*k} {-h}H{4*k}L{8*k} 0H{-8*k}Z", "#e9d5dc")+P(f"M{1*k} {-h}H{4*k}L{8*k} 0H{2*k}Z", "#a98bac") +
            f'<g transform="translate(0 {-h})">'+R(-6*k, -6*k, 20*k, 12*k, "#cdb3c6", rx=5*k)+f'<g class="turn" style="animation-duration:{dur}s">{b}</g>'+C(0, 0, 6*k, "#fff4ee")+"</g>")

def port(p, rnd):
    cols = ("#e8553a", "#f2a541", "#3f7fb0", "#d9d2d0", "#7a3f6d", "#2f9a8c")
    s = ""
    def box(x, y, w=44):
        c = rnd.choice(cols); c = lerp(c, p["near"], .22)
        ribs = "".join(f"M{x+i:.0f} {y+3}v13" for i in range(5, w-2, 6))
        return R(x, y, w-1.5, 18.5, c)+L(ribs, "#000", 1.4, opacity=.2)+R(x, y, w-1.5, 2, "#fff", opacity=.25)
    for i, n in enumerate((2, 4, 5, 3, 4, 2)):
        for j in range(n): s += box(-18+i*45, -20*(j+1))
    c = p["crane"]; k = []
    for x in (-150, -78): k += [f"M{x} 0V-196"]
    k += ["M-150 -96H-78", "M-150 0L-78 -96", "M-78 0L-150 -96", "M-150 -96L-78 -196", "M-240 -196H10", "M-114 -258L-230 -198", "M-114 -258L0 -198", "M-150 -196L-114 -258L-78 -196"]
    s += L("".join(k), c, 6)+L("M-240 -203H10", lerp(c, "#ffffff", .25), 2)+R(-196, -192, 26, 16, c)
    s += '<g class="hoist">'+L("M-190 -178V-120M-176 -178V-120", "#f3d9c4", 1.4)+R(-205, -120, 44, 19, "#e8553a")+R(-205, -120, 44, 2, "#fff", opacity=.35)+"</g>"+C(-114, -261, 3, "#ff5a4a", **{"class": "blink"})
    return s

def ship(p, rnd):
    s = P("M-150 -22H150L132 14H-128Z", lerp("#8f2f3f", p["near"], .25))+R(-150, -26, 300, 5, "#f2d9c8", opacity=.8)
    for i in range(5):
        for j in range(rnd.choice((2, 3, 3))):
            c = lerp(rnd.choice(("#e8553a", "#f2a541", "#3f7fb0", "#d9d2d0", "#2f9a8c")), p["near"], .25)
            s += R(-128+i*40, -46-20*j, 38, 18.5, c)
    return s+R(84, -82, 44, 58, "#efe1dc")+R(88, -74, 36, 7, "#39264f")+R(98, -98, 12, 18, "#e8553a")

def factory(p, rnd):
    w, f = p["wall"], p["near"]; s = R(118, -214, 22, 120, w)+R(114, -216, 30, 8, f)+R(150, -184, 18, 90, w)
    s += "".join(C(129+i*13, -232-i*13, 11+i*4, "#ffd9c9", opacity=.22-.05*i) for i in range(4))
    s += "".join(P(f"M{-180+i*60} -104V-146L{-120+i*60} -104Z", w)+P(f"M{-176+i*60} -108V-138L{-168+i*60} -133V-108Z", WARM, opacity=.9) for i in range(6))
    s += R(-180, -105, 360, 105, w)+R(-180, -105, 360, 4, p["rim"], opacity=.6)
    s += R(-158, -84, 236, 72, "#2b1730")+R(-158, -84, 236, 72, "url(#glow)")
    s += R(-158, -24, 236, 12, "#57405f")+C(-40, -34, 17, "#ffd9b0", opacity=.3)+R(-70, -30, 60, 7, "#e7dfe6", rx=2)
    s += L("M-124 -24V-58L-76 -74L-52 -62", "#f2a541", 9)+C(-124, -58, 6, "#fff0d8")+C(-76, -74, 6, "#fff0d8")
    s += L("M-46 -58L-38 -31", "#ff3b2f", 3, **{"class": "laser"})+C(-38, -31, 6, "#ffe3d0", **{"class": "laser"})
    s += "".join(R(10+i*22, -50, 16, 26, "#7d6689")+R(13+i*22, -45, 10, 6, "#9dffd9", opacity=.9) for i in range(3))
    return s+"".join(L(f"M{x} -84V-12", w, 5) for x in (-80, 0))+R(100, -62, 56, 62, "#3a2244")+R(106, -54, 44, 8, WARM, opacity=.8)

def shop(p, rnd):
    w = p["wall"]; s = R(-130, -190, 260, 190, w)+R(-130, -190, 260, 5, p["rim"], opacity=.6)+R(-138, -198, 276, 10, p["near"])
    s += "".join(R(x, -170, 34, 38, WARM, opacity=o)+L(f"M{x+17} -170V-132M{x} -151H{x+34}", w, 3) for x, o in ((-106, .85), (-42, .35), (22, .9), (72, .55)))
    s += R(-114, -92, 150, 78, "#ffdfa6")+R(52, -92, 60, 92, "#ffe9c2")
    s += "".join(R(-108, y, 138, 4, "#b5714c") for y in (-60, -34))
    for y in (-60, -34):
        x = -104
        while x < 18:
            h, b = rnd.randint(9, 19), rnd.randint(9, 15); s += R(x, y-h, b, h, rnd.choice(("#e8553a", "#3f7fb0", "#2f9a8c", "#7a3f6d", "#f2a541")), rx=2); x += b+5
    s += R(-124, -112, 250, 22, "#ff5a36")+"".join(P(f"M{-126+i*18} -112h18l{2 if i>6 else -2} 24a9 9 0 0 1 -18 0z", "#ff5a36" if i % 2 else "#fff1e4") for i in range(14))
    s += R(-60, -128, 120, 18, "#1f1230", rx=3)+L("M-12 -124h5l4 8h12l3 -6h-17", "#fff1e4", 2)+C(-1, -113, 1.6, "#fff1e4")+C(8, -113, 1.6, "#fff1e4")
    # the agent, with its basket and a shield that keeps it inside the budget
    s += R(66, -58, 34, 34, "#f4f0f3", rx=9)+R(71, -50, 24, 13, "#1f1230", rx=6)+C(78, -43.5, 2.6, "#7dffd6")+C(88, -43.5, 2.6, "#7dffd6")+L("M83 -58V-67", "#f4f0f3", 2.5)+C(83, -69, 3, "#ff5a36")
    s += R(70, -23, 26, 18, "#d9cfd8", rx=5)+C(75, -3, 4, "#1f1230")+C(91, -3, 4, "#1f1230")
    return s+P("M112 -38l13 -5 13 5v12c0 9 -7 14 -13 17c-6 -3 -13 -8 -13 -17z", "#2f9a8c")+L("M119 -25l5 5 8 -10", "#fff", 3)

def car(c="#e8553a"):
    return (P("M-112 -14C-112 -27 -96 -31 -74 -34C-52 -50 -30 -57 -4 -57C24 -57 42 -46 62 -35C90 -33 112 -28 114 -14L112 -8H-110Z", c) +
            P("M-62 -35C-46 -47 -28 -52 -8 -52V-35ZM-2 -52C20 -52 34 -44 48 -35H-2Z", "#2a1838")+L("M-104 -22C-60 -31 60 -31 108 -21", "#fff", 1.6, opacity=.5) +
            "".join(C(x, -9, 15, "#160c20")+C(x, -9, 8, "#cdbccb") for x in (-68, 70))+P("M100 -24l12 3v5l-12 -2z", "#fff3cf"))

def showroom(p, rnd):
    s = R(-190, -150, 380, 150, p["wall"])+R(-182, -134, 364, 126, "url(#show)")+R(-200, -162, 400, 14, p["near"])+R(-200, -162, 400, 3, p["rim"], opacity=.8)
    s += "".join(P(f"M{x} -134l-34 112h68z", "#fff3d6", opacity=.13)+C(x, -134, 4, "#fff6e0") for x in (-110, -30, 50, 120))
    s += f'<ellipse cx="0" cy="-14" rx="140" ry="9" fill="#20122e" opacity=".55"/><g transform="translate(0 -9) scale(1.12)">{car()}</g>'
    s += "".join(R(x, -134, 3, 126, p["wall"]) for x in (-92, 89))+R(-182, -8, 364, 8, "#20122e")
    return s+R(-34, -194, 68, 34, p["near"], rx=5)+P("M0 -190l13 10 -13 16 -13 -16z", WARM)+P("M0 -190l13 10h-26z", "#fff3d6")

def control(p, rnd):
    w = p["wall"]
    return (P("M-13 -250H13L20 0H-20Z", w)+P("M-13 -250H-9L-14 0H-20Z", p["rim"], opacity=.5)+P("M-44 -300H44L34 -252H-34Z", p["near"])+P("M-40 -296H40L34 -268H-34Z", WARM, opacity=.95) +
            L("M-20 -296L-17 -268M0 -296V-268M20 -296L17 -268", p["near"], 3)+R(-48, -306, 96, 8, w)+L("M0 -306V-340", w, 3)+C(0, -342, 3.5, "#ff5a4a", **{"class": "blink"}) +
            R(24, -64, 170, 64, w)+R(24, -64, 170, 3, p["rim"], opacity=.6)+"".join(R(34+i*26, -46, 18, 20, WARM, opacity=.5+.4*(i % 2)) for i in range(6)))

def plane(c="#f7e9ea"):
    return P("M-58 -2C-58 -9 -50 -11 -40 -11H36C50 -11 60 -5 62 0C58 5 48 7 34 7H-38C-50 7 -58 4 -58 -2Z", c)+P("M-56 -6L-72 -32H-60L-36 -10Z", "#e8553a")+P("M-4 2L-30 30H-18L22 3Z", "#b79bb8")+P("M2 -9L-12 -24H-4L20 -10Z", "#cdb3c6")+P("".join(f"M{-34+i*9} -5h4v4h-4z" for i in range(9)), "#39264f")

def circuit(p, rnd):
    s = P("M-330 -70L-150 -136V-128L-320 -62Z", p["near"])+P("M-320 -62L-150 -126V0H-320Z", p["wall"])
    for j in range(5):
        for i in range(17):
            x = -314+i*10
            y = -50+j*12-(x+320)*.37*(1-j/6)
            if rnd.random() < .85: s += C(x, y+8, 2.7, rnd.choice(("#f2a541", "#e8553a", "#fff1e4", "#9d7fb5", "#3f7fb0")), opacity=.9)
    s += "".join(L(f"M{x} {-70-(x+330)*.37:.0f}v-36", "#f3d9c4", 2)+P(f"M{x} {-106-(x+330)*.37:.0f}l24 6 -24 8z", c) for x, c in ((-300, "#e8553a"), (-240, "#fff1e4"), (-180, "#3f7fb0")))
    s += R(-92, -164, 12, 164, p["near"])+R(212, -164, 12, 164, p["near"])+R(-98, -176, 328, 34, p["near"])+R(-98, -176, 328, 3, p["rim"], opacity=.7)
    for i in range(5):
        s += R(-14+i*36, -152, 24, 42, "#160c20", rx=5)+C(-2+i*36, -139, 7.5, "#ff2d20", **{"class": "lamp", "style": f"animation-delay:{i*.7}s"})+C(-2+i*36, -122, 7.5, "#ff2d20", **{"class": "lamp", "style": f"animation-delay:{i*.7}s"})
    return s

def street(p, g, lamps):
    """Pavement, road and street lamps for the scenes without water."""
    s = R(0, g, 800, 12, lerp(p["wall"], "#ffffff", .12))+R(0, g+12, 800, 80, lerp(p["near"], "#000000", .15))+"".join(R(20+i*96, g+36, 50, 4, "#ffd9a8", opacity=.55, rx=2) for i in range(9))
    for x in lamps:
        s += f'<circle cx="{x}" cy="{g-128}" r="46" fill="url(#glow)" opacity=".7"/>'+L(f"M{x} {g+6}V{g-128}", p["near"], 5)+R(x-13, g-136, 26, 9, p["near"], rx=3)+R(x-9, g-128, 18, 6, "#fff3cf", rx=2)
    return s

# ---- pictures ----
CSS = f'''.turn{{animation:turn 14s linear infinite}}.blink{{animation:blink 2.4s ease-in-out infinite}}.laser{{animation:blink 1.1s ease-in-out infinite}}
.hoist{{animation:hoist 9s ease-in-out infinite alternate}}.lamp{{animation:lamp 7s linear infinite}}.fly{{animation:fly 38s linear infinite}}.drift{{animation:drift 60s ease-in-out infinite alternate}}.glint{{animation:blink 5s ease-in-out infinite}}
@keyframes turn{{to{{transform:rotate(360deg)}}}}@keyframes blink{{50%{{opacity:.25}}}}@keyframes hoist{{to{{transform:translateY(34px)}}}}
@keyframes lamp{{0%{{opacity:.15}}8%,72%{{opacity:1}}76%,100%{{opacity:.15}}}}@keyframes fly{{from{{transform:translateX(-160px)}}to{{transform:translateX(420px)}}}}@keyframes drift{{to{{transform:translateX(40px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}'''

def frame(w, h, g, p, body, title, radius):
    sky = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in zip((0, .34, .62, .84, 1), p["sky"]))
    sx, sy, sr = p["sun"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><style>{CSS}</style><defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">{sky}</linearGradient>
<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{lerp(p["sky"][3], p["near"], .62)}"/><stop offset="1" stop-color="{lerp(p["near"], "#000000", .25)}"/></linearGradient>
<radialGradient id="halo"><stop offset="0" stop-color="{p["halo"]}" stop-opacity=".85"/><stop offset="1" stop-color="{p["halo"]}" stop-opacity="0"/></radialGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#ffb46b" stop-opacity=".75"/><stop offset="1" stop-color="#ffb46b" stop-opacity=".08"/></radialGradient>
<linearGradient id="show" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a5a78"/><stop offset="1" stop-color="#ffcf92"/></linearGradient>
<clipPath id="r"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath></defs><g clip-path="url(#r)">
<rect width="{w}" height="{g+2}" fill="url(#sky)"/>{C(sx, sy, sr*4.2, "url(#halo)")}{C(sx, sy, sr, p["disc"])}{body}</g></svg>'''

def clouds(rnd, w, top, bottom, p, n=8):
    return '<g class="drift">'+"".join(f'<rect x="{rnd.uniform(-.1, .85)*w:.0f}" y="{rnd.uniform(top, bottom):.0f}" width="{rnd.uniform(.14, .38)*w:.0f}" height="{rnd.uniform(4, 10):.0f}" rx="5" fill="{p["cloud"]}" opacity="{rnd.uniform(.18, .5):.2f}"/>' for _ in range(n))+"</g>"

def stars(rnd, w, h, n):
    return P("".join(f"M{rnd.uniform(0, w):.0f} {rnd.uniform(0, h):.0f}h1.6v1.6h-1.6z" for _ in range(n)), "#fff", opacity=.55)

def skyline(rnd, w, g, p, lo, hi, depth, skip=()):
    s, x = "", -20
    c = lerp(p["near"], p["sky"][2], depth)
    while x < w:
        b, h = rnd.randint(34, 78), rnd.randint(lo, hi)
        if not any(a < x+b/2 < z for a, z in skip):
            s += tower(rnd, x, g, b, h, c, p, rnd.choice(("flat", "flat", "flat", "step", "slant", "spire")), lit=.22 if depth < .5 else .08)
        x += b+rnd.randint(-4, 10)
    return s

def water(rnd, w, g, h, p):
    s = f'<rect y="{g}" width="{w}" height="{h-g}" fill="url(#sea)"/>'
    sx, _, sr = p["sun"]
    for i in range(34):
        y = g+6+(h-g-10)*(i/34)**1.15
        b = rnd.uniform(.25, 1)*sr*(1.1+i/26)
        s += R(sx-b/2+rnd.uniform(-sr, sr)*.45, y, b, 2.6, p["disc"], opacity=f"{rnd.uniform(.25, .8)*(1-i/60):.2f}", rx=1.3, **({"class": "glint"} if i % 4 == 0 else {}))
    return s+P("".join(f"M{rnd.uniform(0, w):.0f} {rnd.uniform(g+8, h):.0f}h{rnd.uniform(14, 60):.0f}v1.6h-30z" for _ in range(40)), "#fff", opacity=.09)

def at(x, y, body, k=1):
    return f'<g transform="translate({x} {y}) scale({k})">{body}</g>'

DUSK = dict(sky=("#1c1d55", "#4a2c7c", "#a8427e", "#f7754f", "#ffb662"), near="#1b1030", wall="#34204e", rim="#ff9a5c", halo="#ffb066", disc="#ffe2a6", cloud="#ffb08f", crane="#e8705a", sun=(1010, 470, 62))

def hero():
    rnd = random.Random(11); w, h, g = 1680, 700, 548; p = DUSK
    b = stars(rnd, w, 230, 90)+clouds(rnd, w, 200, 420, p, 11)
    b += f'<g transform="translate(1120 226)"><g class="fly">'+P("M-560 -1.5L-70 -3V3L-560 1.5Z", "#fff", opacity=.25)+plane()+"</g></g>"
    b += skyline(rnd, w, g, p, 60, 170, .62)
    b += P(f"M-10 {g}V{g-60}C70 {g-126} 190 {g-120} 290 {g-58}S420 {g-12} 470 {g}Z", lerp(p["near"], p["sky"][2], .34))
    b += at(86, g-88, turbine(p, 190, 84, 11, 50))+at(312, g-44, turbine(p, 168, 74, 12, 5))
    b += skyline(rnd, w, g, p, 90, 235, .3, skip=((-50, 450), (640, 700), (900, 1150), (1440, 1700)))
    b += P(f"M-10 {g}V{g-30}C80 {g-70} 220 {g-72} 330 {g-28}S430 {g} 450 {g}Z", lerp(p["near"], p["sky"][1], .2))
    b += at(200, g-56, turbine(p, 300, 132, 15, 20))
    # the tall bank tower
    b += tower(rnd, 846, g, 74, 262, p["wall"], p, "step", .5)+P(f"M883 {g-296}l-2 -44h4z", p["wall"])+C(883, g-342, 3.5, "#ff5a4a", **{"class": "blink"})
    b += at(640, g, port(p, rnd), .98)+at(1208, g, factory(p, rnd), .9)+at(1580, g, control(p, rnd), 1.02)+at(1440, g, shop(p, rnd), .66)
    b += R(0, g-5, w, 9, "#130a22")+water(rnd, w, g+4, h, p)+at(452, g+52, ship(p, rnd), .8)
    b += text(384, 118, "Rohit Suryaa", 88, 700, -.05)+text(389, 166, "Software developer and data scientist", 31, 500, -.012, .92)
    return frame(w, h, g, p, b, "A painted city at dusk. Every landmark is one of Rohit Suryaa's projects.", 18)

def scene(name, line, seed, p, draw, g=436, sea=True, towers=(40, 130), skip=()):
    rnd = random.Random(seed); w, h = 800, 520
    b = (stars(rnd, w, 200, 45) if p.get("night") else "")+clouds(rnd, w, 150, 330, p, 6)+skyline(rnd, w, g, p, *towers, .62, skip)
    ground = R(0, g-4, w, 7, "#130a22")+(water(rnd, w, g+3, h, p) if sea else R(0, g, w, h-g, lerp(p["near"], "#000000", .2)))
    b += draw(p, rnd, g, ground)
    b += text(36, 66, name, 43, 700, -.045)+text(38, 102, line, 25, 500, -.01, .94)
    return frame(w, h, g, p, b, f"{name}. {line}", 14)

pal = lambda **k: {**DUSK, **k}
SCENES = {
 "jumo": ("JUMO Laser Trimming", "Predicting sensor drift before it happens", 3,
   pal(sky=("#2a1a4e", "#6b2a6e", "#c2456a", "#ff7a4d", "#ffbe6b"), sun=(610, 300, 46)), lambda p, r, g, s: at(390, g, factory(p, r), 1.5)+street(p, g, (62, 742)), dict(sea=False, g=462)),
 "guardcart": ("GuardCart", "A shopping agent that can't overspend", 5,
   pal(sky=("#12204f", "#2c3c86", "#6a4d9c", "#c9659a", "#ffac86"), wall="#3a2858", night=1, disc="#fff0d8", halo="#f0b0c0", sun=(640, 190, 34)), lambda p, r, g, s: at(400, g, shop(p, r), 1.56)+street(p, g, (96, 704)), dict(sea=False, g=462)),
 "concierge": ("Luxury Concierge", "Configures the car, respects the budget", 8,
   pal(sky=("#10243f", "#1f4a63", "#4c7a80", "#d79a78", "#ffd39a"), near="#101a2c", wall="#26384e", cloud="#ffd9b8", sun=(640, 280, 44)), lambda p, r, g, s: at(400, g, showroom(p, r), 1.6)+s, dict()),
 "supply": ("Supply Chain Intelligence", "A simple model beat XGBoost", 13,
   pal(sky=("#17305e", "#3a5a94", "#8c74a8", "#f08a6a", "#ffc87c"), near="#15183a", wall="#2b2f5c", sun=(420, 372, 50)), lambda p, r, g, s: at(490, g, port(p, r), 1.12)+s+at(170, g+42, ship(p, r), .9), dict()),
 "windmill": ("Windmill Pitch Prediction", "Built on my IEEE paper from 2023", 21,
   pal(sky=("#1b3a52", "#2f6a72", "#8fa07a", "#f6b25c", "#ffdf94"), near="#14282c", wall="#274a48", cloud="#fff0c8", disc="#fff4cf", halo="#ffe09a", rim="#ffd98a", sun=(300, 380, 54)),
   lambda p, r, g, s: P(f"M0 {g}V{g-60}C140 {g-130} 290 {g-100} 420 {g-60}S680 {g-120} 800 {g-70}V{g}Z", lerp(p["near"], p["sky"][2], .45))+at(150, g-84, turbine(p, 150, 68, 10, 40))+at(392, g-62, turbine(p, 172, 78, 11, 85)) +
     P(f"M0 520V{g-20}C200 {g-66} 420 {g-10} 560 {g-34}S740 {g-50} 800 {g-30}V520Z", lerp(p["near"], p["sky"][1], .18))+at(620, g-30, turbine(p, 262, 124, 14, 12))+P("M0 520V470C180 440 360 500 560 476S740 470 800 482V520Z", p["near"]), dict(sea=False, towers=(10, 34))),
 "silverstone": ("SOC Silverstone", "Does battery use wear out the tyres?", 34,
   pal(sky=("#241347", "#5a1f5e", "#b5304f", "#ff6a3c", "#ffb45e"), near="#1a0d26", wall="#3b1d44", sun=(560, 372, 56)),
   lambda p, r, g, s: at(440, g, circuit(p, r), 1.28)+P(f"M0 {g-2}H800V520H0Z", "#2a1a33")+P(f"M190 520L392 {g}H600L800 520Z", "#3b2a44")+"".join(P(f"M{190+i*25.2:.0f} {520-i*10.5:.0f}l25.2 -10.5h-14l-25.2 10.5z", "#fff1e4" if i % 2 else "#e8553a") for i in range(8)) +
     L(f"M250 520Q420 470 488 {g+3}", "#ff5a36", 5, opacity=.9)+L(f"M290 520Q440 474 494 {g+3}", "#ffd08a", 3, opacity=.9)+L(f"M640 520Q560 474 520 {g+3}", "#fff6ee", 4, opacity=.85), dict(sea=False)),
}
if __name__ == "__main__":
    out = H/"assets"
    (out/"city.svg").write_text(hero(), encoding="utf-8", newline="\n")
    for k, (n, l, s, p, d, o) in SCENES.items():
        (out/f"{k}.svg").write_text(scene(n, l, s, p, d, **o), encoding="utf-8", newline="\n")
    for f in sorted(out.glob("*.svg")): print(f.name, f.stat().st_size//1024, "KB")
