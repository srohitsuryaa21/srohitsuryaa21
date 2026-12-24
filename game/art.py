"""Renders the sprites for the sailing game and its README picture. Run: python game/art.py"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from voyage import CAPS, SERIF, curve, lettering, mix, noise, ramp, smooth  # noqa: E402

rng = np.random.default_rng(21)


def loop(w, h, sigmas, sy=1.0):
    """Noise that repeats at the edges."""
    out = 0
    for s, a in sigmas:
        n = gaussian_filter(rng.standard_normal((h, w)), (s * sy, s), mode="wrap")
        out = out + a * n / n.std()
    return out / sum(a * a for _, a in sigmas) ** .5


def rgba(rgb, a):
    return Image.fromarray((np.clip(np.dstack([rgb, a]), 0, 1) * 255).astype("uint8"), "RGBA")


def sea():
    w, h = 1440, 720
    big, mid, rip = loop(w, h, [(90, 1), (40, .6)]), loop(w, h, [(16, 1), (8, .7)], .6), loop(w, h, [(5, 1), (2.4, .7), (1.2, .5)], .5)
    s = .5 + .5 * np.tanh(big * .7)
    c = ramp(s, [(0, "#071d30"), (.5, "#0d3650"), (1, "#175567")])
    c *= (1 + .10 * mid + .13 * rip)[..., None]
    c += smooth(2.1, 4.2, rip + .55 * mid)[..., None] * [.30, .26, .20]
    c += smooth(.9, 2.6, mid + .4 * rip)[..., None] * [.10, .055, .03]
    c = 1 - np.exp(-np.clip(c, 0, 4) * 1.5)
    Image.fromarray((np.clip(c, 0, 1) * 255).astype("uint8")).save(HERE / "sea.jpg", quality=86, optimize=True)


def rocks():
    """Six islets in a row, 300 px each; the coast is 100 px from the centre at most."""
    n, sheet = 300, Image.new("RGBA", (1800, 300))
    for i in range(6):
        y, x = np.mgrid[0:n, 0:n].astype(float)
        u, v = x - n / 2, y - n / 2
        k = 40 + i * 7.3
        q = u + noise(x / 130 + k, y / 130, 4) * 15, v + noise(x / 130, y / 130 + k, 4) * 15
        land = 84 - np.hypot(q[0] / (1.08 if i % 2 else .98), q[1]) + noise(x / 60 + k, y / 60, 5) * 7
        ridge = 1 - np.abs(noise(x / 95 + k, y / 95, 6, .53)) * .9
        ht = gaussian_filter(np.where(land > 0, np.clip(land, 0, 90) ** .92 * (.35 + 1.15 * np.clip(ridge, 0, 1.2) ** 2), 0), .8)
        gy, gx = np.gradient(ht)
        nz = 1 / np.sqrt(1 + 2 * gx ** 2 + 2 * gy ** 2)
        sh = np.clip((gx * .96 + gy * .60 + .60) * nz / .60, 0, 2.2)
        sun = np.ones_like(ht)
        for s in range(2, 60, 2):
            sun = np.minimum(sun, 1 - smooth(0, 5, np.roll(np.roll(ht, round(s * .85), 1), round(s * .52), 0) - ht - s * .75))
        sun = .36 + .64 * gaussian_filter(sun, 1)
        g = ramp(ht + noise(x / 25, y / 25 + k, 4) * 3, [(0, "#a58a63"), (5, "#6d6047"), (14, "#4b5138"), (30, "#4f4a3e"), (60, "#7b6c60"), (85, "#b5a698")])
        g = g * (sh * sun)[..., None] * [1.15, .95, .78]
        w = -land
        water = ramp(np.clip(w, 0, 60), [(0, "#4f9a94"), (14, "#1f6673"), (60, "#0d3650")]) * sun[..., None]
        foam = np.exp(-((w - 3 - noise(x / 22, y / 22 + k, 4) * 2.2) / 3) ** 2) * .85 + np.exp(-((w - 14 - noise(x / 28, y / 28 + k, 4) * 3) / 2.2) ** 2) * .35
        water += foam[..., None] * [.75, .74, .68]
        isl = smooth(-1, 1.4, land)
        a = np.maximum(isl, np.maximum(smooth(48, 4, w) * .75, foam))
        a = np.maximum(a, (1 - sun) * 1.1) * smooth(148, 128, np.hypot(u, v))
        c = 1 - np.exp(-np.clip(mix(water, g, isl), 0, 4) * 1.55)
        sheet.paste(rgba(c, a), (i * n, 0))
    sheet.save(HERE / "rocks.webp", quality=86, method=6)


def ship():
    """From above, heading right. 300 x 170."""
    S, (w, h) = 4, (300, 170)
    m = lambda: Image.new("L", (w * S, h * S))
    up = lambda pts: [(x * S, y * S) for x, y in pts]
    half = lambda a: np.asarray(a.resize((w, h), Image.LANCZOS), float) / 255
    y, x = np.mgrid[0:h, 0:w].astype(float)
    top = curve([(34, 66), (70, 58), (130, 54), (190, 58), (236, 72), (262, 85)])
    out = top + [(a, 170 - b) for a, b in top[::-1]]
    inner = [(150 + (a - 150) * .93, 85 + (b - 85) * .80) for a, b in out]
    hull, deck = m(), m()
    ImageDraw.Draw(hull).polygon(up(out), fill=255)
    ImageDraw.Draw(deck).polygon(up(inner), fill=255)
    hull, deck = half(hull), half(deck)
    img = np.zeros((h, w, 3)) + [.13, .062, .045]
    plank = .85 + .15 * (np.sin(y * 1.5) > -.6) + .10 * noise(x / 60, y / 6, 3)
    img = mix(img, np.array([.46, .27, .15]) * plank[..., None], deck)
    for x0, x1, k in ((34, 74, 1.2), (222, 262, 1.12)):  # stern castle and forecastle
        b = deck * smooth(x0 - 1, x0 + 1, x) * smooth(x1 + 1, x1 - 1, x)
        img = mix(img, img * k + [.03, .018, .01], b)
        for e in (x0, x1):
            img *= (1 - .5 * np.exp(-((x - e) / 1.6) ** 2) * deck)[..., None]
    rail = hull * (1 - deck)
    img += (rail * smooth(85, 60, y))[..., None] * [.42, .22, .10]
    for cx in (92, 206):
        img = mix(img, np.zeros_like(img) + .03, deck * (np.abs(x - cx) < 7) * (np.abs(y - 85) < 6))
    a = hull.copy()
    spar = m()
    d = ImageDraw.Draw(spar)
    d.line(up([(250, 85), (294, 85)]), fill=255, width=5 * S)
    sp = half(spar)
    img, a = mix(img, np.zeros_like(img) + [.20, .10, .06], sp), np.maximum(a, sp)
    for cx, r, b in ((78, 46, 20), (138, 70, 30), (204, 57, 25)):  # sails: canvas bellied towards the bow
        c = m()
        edge = curve([(cx, 85 - r), (cx + b * .72, 85 - r * .62), (cx + b, 85), (cx + b * .72, 85 + r * .62), (cx, 85 + r)])
        back = curve([(cx, 85 + r), (cx - 3, 85), (cx, 85 - r)])
        ImageDraw.Draw(c).polygon(up(edge + back), fill=255)
        c = half(c)
        sh = np.roll(np.roll(gaussian_filter(c, 3), 7, 1), 9, 0) * .55
        img *= (1 - sh * a)[..., None]
        t = np.clip((x - cx) / b, 0, 1)
        lit = .60 + .42 * np.sin(t * 2.6 + .3) - .16 * (y - 85) / r + .05 * noise(x / 24, y / 60, 4)
        lit *= 1 - .20 * np.exp(-((((y - 85) / r * 4.5) % 1 - .5) / .07) ** 2)
        img = mix(img, np.array([1.0, .83, .61]) * lit[..., None], c)
        a = np.maximum(a, c)
        yard = smooth(2.6, 1.6, np.abs(x - cx + 1)) * smooth(r + 7, r + 5, np.abs(y - 85))
        img, a = mix(img, np.zeros_like(img) + [.20, .10, .055], yard), np.maximum(a, yard)
        mast = smooth(5, 3.6, np.hypot(x - cx - 2, y - 85))
        img = mix(img, np.zeros_like(img) + [.40, .22, .12], mast)
    band = smooth(4, 2.6, np.abs(x - 40)) * smooth(17, 15, np.abs(y - 85))
    img = mix(img, np.zeros_like(img) + [.62, .10, .07], band * deck)
    for yy in (68, 102):
        g = np.exp(-((x - 36) ** 2 + (y - yy) ** 2) / 7)
        img, a = img + g[..., None] * [1.4, .9, .4], np.maximum(a, np.clip(g, 0, 1))
    shadow = np.roll(np.roll(gaussian_filter(a, 5), 9, 1), 14, 0) * .55
    f = np.maximum(a, shadow * (1 - a))
    img = np.where((a > .02)[..., None], img * np.clip(a / np.maximum(f, 1e-3), 0, 1)[..., None], 0)
    rgba(img ** .92, f).save(HERE / "ship.webp", quality=90, method=6)


def small():
    """Gold coin, serpent body and serpent head side by side: 96, 96 and 190 wide."""
    im = Image.new("RGBA", (382, 120))
    y, x = np.mgrid[0:96, 0:96].astype(float)
    r = np.hypot(x - 48, y - 48)
    lit = np.clip(.75 - (x - 48) / 70 - (y - 48) / 70, .2, 1.5)
    ringed = lit * (1 - .55 * np.exp(-((r - 23) / 2) ** 2)) + .5 * np.exp(-((r - 28) / 2) ** 2) * lit
    mark = np.minimum(smooth(3, 1.5, np.abs(np.abs(x - 48) + np.abs(y - 48) - 12)), 1)
    c = np.array([1.0, .68, .20]) * (ringed + mark * .35)[..., None] + (np.exp(-((x - 36) ** 2 + (y - 36) ** 2) / 40))[..., None] * .8
    a = np.maximum(smooth(32, 30, r), .55 * np.exp(-(np.maximum(r - 30, 0) / 9) ** 2))
    im.paste(rgba(np.where((r < 32)[..., None], c, [1, .62, .2]), a), (0, 12))
    n = smooth(34, 32, r)
    z = np.sqrt(np.clip(1 - (r / 34) ** 2, 0, 1))
    scale = .78 + .22 * np.sin(x * .62 + np.sin(y * .62) * 1.4) * np.sin(y * .62)
    lt = np.clip(-(x - 48) / 34 * .58 - (y - 48) / 34 * .42 + z * .62, 0, 1.3)
    c = np.array([.10, .30, .29]) * (.25 + 1.3 * lt * scale)[..., None] + (np.exp(-((y - 48) / 4) ** 2) * n)[..., None] * [.46, .13, .06]
    im.paste(rgba(1 - np.exp(-c * 1.6), n), (96, 12))
    S, hd, eye = 4, Image.new("L", (190 * 4, 120 * 4)), Image.new("L", (190 * 4, 120 * 4))
    t = curve([(14, 34), (52, 24), (88, 30), (120, 42), (160, 48), (180, 60)])
    d = ImageDraw.Draw(hd)
    d.polygon([(a * S, b * S) for a, b in t + [(a, 120 - b) for a, b in t[::-1]]], fill=255)
    for q in (-1, 1):
        d.polygon([(a * S, (60 + q * b) * S) for a, b in ((60, 28), (10, 56), (36, 26))], fill=255)
        d.polygon([(a * S, (60 + q * b) * S) for a, b in ((92, 24), (62, 48), (70, 26))], fill=255)
        ImageDraw.Draw(eye).ellipse([106 * S, (60 + q * 14 - 4.5) * S, 120 * S, (60 + q * 14 + 4.5) * S], fill=255)
    hd, eye = (np.asarray(q.resize((190, 120), Image.LANCZOS), float) / 255 for q in (hd, eye))
    y, x = np.mgrid[0:120, 0:190].astype(float)
    hh = gaussian_filter(hd, 9) * 40 - np.abs(np.abs(y - 60) - 9) * .22
    gy, gx = np.gradient(hh)
    lt = np.clip(.62 + gx * .34 + gy * .30, .08, 1.7) * (.82 + .18 * np.sin(x * .6 + np.sin(y * .6)) * np.sin(y * .6))
    c = np.array([.11, .32, .30]) * lt[..., None]
    c = mix(c, np.zeros_like(c) + [1.5, .85, .2], eye)
    im.paste(rgba(1 - np.exp(-c * 1.6), hd), (192, 0))
    im.save(HERE / "bits.webp", quality=92, method=6)


def teaser():
    """The picture at the end of the README, put together from the same sprites."""
    im = Image.open(HERE / "sea.jpg").convert("RGB").crop((0, 60, 1440, 600)).resize((1500, 562), Image.LANCZOS).convert("RGBA")
    sheet, shp, bits = (Image.open(HERE / f).convert("RGBA") for f in ("rocks.webp", "ship.webp", "bits.webp"))
    def put(s, x, y, k=1.0, rot=0):
        s = s.resize((round(s.width * k), round(s.height * k)), Image.LANCZOS)
        s = s.rotate(rot, Image.BICUBIC, expand=True)
        im.alpha_composite(s, (max(0, round(x - s.width / 2)), max(0, round(y - s.height / 2))), (max(0, round(s.width / 2 - x)), max(0, round(s.height / 2 - y))))
    for i, x, y, k in ((0, 1010, 70, .95), (3, 1260, 470, 1.15), (2, 760, 520, .8), (5, 1470, 150, .8)):
        put(sheet.crop((i * 300, 0, i * 300 + 300, 300)), x, y, k, i * 50)
    y, x = np.mgrid[0:562, 0:1500].astype(float)
    wake = np.zeros((562, 1500))
    for s in (-1, 1):
        wake += np.exp(-((y - (300 + (820 - x) * .035) - s * (20 + (820 - x) * .13)) / (4 + (820 - x).clip(0) * .02)) ** 2) * smooth(840, 780, x) * smooth(520, 800, x)
    im = Image.alpha_composite(im, rgba(np.zeros((562, 1500, 3)) + [.92, .90, .84], np.clip(wake * .5, 0, 1)))
    put(shp, 860, 290, .95, 5)
    for i in range(5):
        put(bits.crop((0, 12, 96, 108)), 1040 + i * 62, 292 - 26 * np.sin(i * .8), .62)
    for i in range(12, 0, -1):
        put(bits.crop((96, 12, 192, 108)), 1424 - 34 * np.sin(i * .55), 330 + i * 24 - 60, .5 + .42 * (1 - i / 13))
    put(bits.crop((192, 0, 382, 120)), 1412, 262, .62, 108)
    im = im.convert("RGB")
    px = np.asarray(im, float) / 255
    px = px * (1 - .74 * smooth(760, 180, x))[..., None]
    im = Image.fromarray((np.clip(px, 0, 1) * 255).astype("uint8"))
    lettering(im, "One last run", (62, 228), CAPS, 88, (252, 236, 208), .6)
    lettering(im, "Grab the gold. Mind the serpent.", (66, 290), SERIF, 41, (232, 203, 158), .4)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([66, 340, 262, 408], 34, fill=(243, 205, 137))
    lettering(im, "Play", (164, 386), CAPS, 38, (22, 28, 40), .5, "m")
    im.save(HERE.parent / "assets" / "voyage" / "game.jpg", quality=89, optimize=True, progressive=True)


if __name__ == "__main__":
    for f in (sea, rocks, ship, small, teaser):
        f()
