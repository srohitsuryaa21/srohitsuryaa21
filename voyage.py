"""Renders the profile artwork: the splash scene, the bounty poster and the 15 chart panels.

Run: python voyage.py [splash|poster|chart]   (needs numpy, scipy and pillow)
Everything is computed here: sky, sea, ship, terrain, paper. Original work, a fan's nod to One Piece.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates, zoom

HERE = Path(__file__).parent
OUT = HERE / "assets" / "voyage"
WIN = "C:/Windows/Fonts/"
SERIF, CAPS, SLAB = WIN + "GOUDOS.TTF", WIN + "GOUDOSB.TTF", WIN + "ROCKEB.TTF"
rng = np.random.default_rng(12)
TILE = gaussian_filter(rng.standard_normal((512, 512)), 1.1, mode="wrap")
TILE /= TILE.std()


def noise(x, y, octaves=5, gain=.5):
    out, a, t = 0, 1, 0
    for o in range(octaves):
        out = out + a * map_coordinates(TILE, [np.asarray(y) * 2 ** o * 2 + 37 * o, np.asarray(x) * 2 ** o * 2 + 91 * o], order=1, mode="grid-wrap")
        t, a = t + a * a, a * gain
    return out / t ** .5


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(x, stops):
    p, c = [s[0] for s in stops], np.array([[int(s[1][i:i + 2], 16) / 255 for i in (1, 3, 5)] for s in stops])
    return np.stack([np.interp(x, p, c[:, k]) for k in range(3)], -1)


def mix(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


def picture(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype("uint8"))


def lettering(im, s, xy, path, size, fill, track=0, anchor="l", alpha=1.0):
    """Letter-spaced text with real antialiasing."""
    f = ImageFont.truetype(path, size)
    w = sum(f.getlength(c) + track for c in s) - track
    x, y = xy[0] - {"l": 0, "m": w / 2, "r": w}[anchor], xy[1]
    layer = Image.new("RGBA", im.size, (*fill, 0))
    d = ImageDraw.Draw(layer)
    for c in s:
        d.text((x, y), c, font=f, fill=(*fill, round(255 * alpha)), anchor="ls")
        x += f.getlength(c) + track
    im.paste(Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB"))
    return w


# ------------------------------------------------------------------ splash
W, H, HZ = 1800, 800, 540
SUN = (1180, 486)
SS = 3


def curve(pts, n=24):
    """Catmull-Rom through the points."""
    p = np.array([pts[0], *pts, pts[-1]], float)
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(q) for q in out] + [tuple(p[-1])]


def galleon():
    """Alpha masks for solid timber and for backlit canvas; 760 x 700 units, waterline at y = 640."""
    S = SS
    timber, canvas, seams = (Image.new("L", (760 * S, 700 * S)) for _ in range(3))
    T, C, M = map(ImageDraw.Draw, (timber, canvas, seams))
    up = lambda pts: [(x * S, y * S) for x, y in pts]
    ln = lambda pts, w: T.line(up(pts), fill=255, width=max(1, round(w * S)), joint="curve")
    hull = curve([(92, 442), (112, 520), (138, 590), (176, 650), (300, 668), (460, 664), (560, 640), (622, 580), (664, 530)]) + curve([(664, 530), (628, 541), (586, 545), (560, 543)]) + [(560, 526), (520, 530), (516, 552)] + curve([(516, 552), (400, 562), (300, 554)]) + [(298, 528), (232, 512), (230, 488), (166, 474), (164, 452), (92, 430)]
    T.polygon(up(hull), fill=255)
    for a, b in (((92, 430), (166, 446)), ((166, 470), (232, 484)), ((232, 508), (300, 524)), ((520, 526), (566, 520))):
        ln([(a[0], a[1] - 9), (b[0], b[1] - 9)], 2)
        for t in np.linspace(0, 1, 9):
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            ln([(x, y + 4), (x, y - 9)], 1.4)
    for t in np.linspace(0, 1, 26):
        ln([(300 + 218 * t, 556 - 4 * (1 - 4 * (t - .5) ** 2)), (300 + 218 * t, 541)], 1.2)
    ln([(300, 541), (410, 545), (518, 540)], 2)
    ln([(600, 548), (752, 462)], 7)
    ln([(640, 536), (690, 512)], 3)
    T.polygon(up(curve([(650, 532), (676, 520), (694, 500), (690, 526), (664, 546)])), fill=255)
    for x, y in ((90, 408), (110, 412)):  # stern lanterns
        T.ellipse([(x - 7) * S, (y - 8) * S, (x + 7) * S, (y + 8) * S], fill=255)
        ln([(x, y), (x + 2, 440)], 2.4)
    masts = [(196, 470, 214, 176, 4), (358, 556, 368, 44, 6.5), (500, 545, 512, 104, 5.5)]
    for x0, y0, x1, y1, w in masts:
        ln([(x0, y0), (x1, y1)], w)
        ln([(x1, y1 + 60), (x1 + .6, y1 - 20)], w * .5)
    for (mx, my), foot in (((364, 212), (286, 332, 436)), ((508, 238), (436, 488, 570)), ((206, 300), (150, 206, 262))):  # shrouds and ratlines
        base = 548 if mx > 300 else 484
        for side in (0, 2):
            fx = [foot[side] + (18 * k if side == 0 else -18 * k) for k in range(4)]
            for q in fx:
                ln([(mx, my), (q, base)], .8)
            for t in np.linspace(.3, .97, 20):
                y = my + (base - my) * t
                ln([(mx + (fx[0] - mx) * t, y), (mx + (fx[3] - mx) * t, y)], .6)

    def square(cx, y0, y1, w0, w1, b):
        """A square sail filled from the left, seen from the lee side."""
        l = curve([(cx - w0, y0), (cx - w0 + b * .55, y0 + (y1 - y0) * .35), (cx - w1 + b * .62, y0 + (y1 - y0) * .75), (cx - w1 - 3, y1)])
        r = curve([(cx + w0, y0 - 6), (cx + w0 + b, y0 + (y1 - y0) * .33), (cx + w1 + b * 1.05, y0 + (y1 - y0) * .72), (cx + w1 + 5, y1 - 7)])
        foot = curve([l[-1], (cx + b * .3, y1 - 17), r[-1]])
        C.polygon(up(l + foot + r[::-1]), fill=255)
        for t in np.linspace(.12, .88, 7):
            M.line(up([(l[i][0] * (1 - t) + r[i][0] * t, l[i][1] * (1 - t) + r[i][1] * t) for i in range(0, len(l), 4)]), fill=110, width=S)
        for q in (.36, .7):
            i = int(len(l) * q)
            M.line(up([l[i], r[i]]), fill=130, width=S)
        M.line(up(l), fill=230, width=2 * S), M.line(up(foot), fill=230, width=2 * S), M.line(up(r), fill=200, width=2 * S)
        ln([(cx - w0 - 12, y0 + 1), (cx + w0 + 12, y0 - 7)], 3.6)

    square(366, 330, 508, 96, 104, 34), square(368, 190, 322, 76, 92, 30), square(368, 92, 182, 50, 70, 21)
    square(505, 344, 500, 74, 80, 30), square(509, 226, 336, 60, 72, 26), square(512, 142, 218, 40, 56, 18)
    square(208, 218, 300, 36, 50, 16)
    lat = curve([(120, 414), (190, 398), (262, 382)]) + curve([(262, 382), (246, 352), (232, 306)]) + [(120, 414)]
    C.polygon(up(lat), fill=255), M.line(up(lat), fill=220, width=2 * S), ln([(112, 424), (240, 292)], 3)
    for a, b, c in (((516, 176), (738, 470), (612, 520)), ((514, 250), (690, 498), (590, 520))):  # jibs
        j = curve([a, ((a[0] + b[0]) / 2 + 6, (a[1] + b[1]) / 2), b]) + curve([b, ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2 - 12), c]) + curve([c, ((a[0] + c[0]) / 2 + 26, (a[1] + c[1]) / 2), a])
        C.polygon(up(j), fill=205), M.line(up(j), fill=230, width=2 * S)
    for a, b in (((512, 90), (750, 463)), ((368, 40), (510, 180)), ((214, 176), (360, 120)), ((368, 60), (120, 440)), ((214, 180), (94, 436))):
        ln([a, b], .9)
    fl = curve([(368, 26), (340, 16), (312, 30), (280, 20)]) + curve([(284, 62), (312, 70), (340, 56), (368, 66)])
    T.polygon(up(fl), fill=255)
    lights = [(x, y) for x, y in ((92, 408), (111, 412))] + [(104 + 15 * k, 470 + 3.4 * k) for k in range(4)] + [(116 + 15 * k, 502 + 3 * k) for k in range(4)]
    f = lambda im: np.asarray(im.resize((760, 700), Image.LANCZOS), float) / 255
    return f(timber), f(canvas), f(seams), lights


def captain(size=(300, 420)):
    """The figure on the headland from behind: hat, long coat in the wind. 300 x 420, feet at y = 400."""
    S, im = 4, Image.new("L", (300 * 4, 420 * 4))
    d = ImageDraw.Draw(im)
    poly = lambda pts: d.polygon([(x * S, y * S) for x, y in pts], fill=255)
    poly(curve([(172, 250), (168, 330), (160, 398)]) + [(146, 404), (182, 404)] + curve([(182, 398), (190, 330), (196, 250)]))
    poly(curve([(198, 250), (204, 330), (202, 398)]) + [(196, 404), (228, 404)] + curve([(218, 396), (224, 330), (222, 250)]))
    poly(curve([(188, 88), (168, 98), (152, 112), (150, 150), (160, 196), (150, 240), (122, 292), (84, 330), (40, 344), (66, 352), (58, 366), (100, 360), (110, 372), (150, 346), (176, 322), (190, 330), (206, 320), (228, 326), (232, 270), (228, 214), (234, 160), (232, 118), (222, 102), (204, 92), (196, 86)]))
    poly(curve([(224, 104), (244, 124), (256, 160), (250, 196), (232, 212), (226, 198), (236, 180), (238, 160), (226, 138)]))
    poly(curve([(158, 108), (138, 134), (130, 172), (136, 206), (148, 236), (160, 232), (152, 200), (150, 172), (160, 140)]))
    d.ellipse([174 * S, 52 * S, 212 * S, 98 * S], fill=255)
    poly(curve([(174, 66), (166, 82), (172, 96), (180, 90), (188, 102), (198, 92), (208, 98), (214, 82), (212, 64)]))
    poly(curve([(136, 66), (160, 56), (193, 53), (228, 58), (252, 70), (226, 76), (193, 77), (158, 74)]))
    poly(curve([(163, 66), (166, 44), (176, 29), (194, 25), (212, 30), (222, 46), (225, 68)]))
    return np.asarray(im.resize(size, Image.LANCZOS), float) / 255


def blit(img, mask, x, y, color):
    h, w = mask.shape
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, img.shape[1]), min(y + h, img.shape[0])
    m = mask[y0 - y:y1 - y, x0 - x:x1 - x]
    c = np.asarray(color)
    c = c[y0 - y:y1 - y, x0 - x:x1 - x] if c.ndim == 3 else c
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - m[..., None]) + c * m[..., None]


def splash():
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    e = np.clip((HZ - yy) / HZ, 0, 1)
    dist = np.hypot((xx - SUN[0]) / 1.25, yy - SUN[1])
    sky = ramp(e, [(0, "#e08a4c"), (.07, "#cf6a42"), (.2, "#8f4048"), (.4, "#4a2c4e"), (.68, "#1d1d3a"), (1, "#0a0f22")])
    sky *= (.5 + .62 * np.exp(-(dist / 620) ** 1.4))[..., None]
    sky += np.exp(-dist / 150)[..., None] * [1.0, .56, .24] * .95 + np.exp(-dist / 430)[..., None] * [.55, .22, .08] * .7
    stars = (np.random.default_rng(5).random((H, W)) > .9994) * smooth(.45, .95, e) * smooth(500, 900, dist)
    sky += gaussian_filter(stars, .6)[..., None] * 2.2
    disc = smooth(64, 60, np.hypot(xx - SUN[0], yy - SUN[1]))
    sky = mix(sky, np.ones((H, W, 3)) * [1.25, .93, .6], disc)
    # cloud decks on a plane overhead, lit from the sun's side
    el = np.maximum(HZ - yy, 1) / 520
    for scale, cover, seed, dens in ((.55, .1, 3.0, .95), (.23, .34, 40.0, .85)):
        z = 1 / (el + .1)
        px, pz = (xx - W / 2) / 900 * z * scale * 6 + seed, z * scale * 9 + seed
        wx = noise(px * .5, pz * .5, 3) * .8
        d0 = noise(px + wx, pz, 6, .55)
        toward = noise(px + wx + np.sign(SUN[0] - xx) * .10, pz + .16, 5, .55)
        a = smooth(cover, cover + 1.15, d0) * dens * smooth(.0, .06, el) * smooth(1.25, .7, el * .8)
        lit = np.clip(.38 + (d0 - toward) * .75, 0, 1) * np.exp(-dist / 620)
        body = mix(ramp(e, [(0, "#93463f"), (.3, "#4d2b45"), (1, "#12152c")]), np.ones((H, W, 3)) * [1.18, .56, .3], np.clip(lit * 1.5, 0, 1))
        rim = np.exp(-((a - .22) / .16) ** 2) * np.exp(-dist / 330)
        sky = mix(sky, body, a * (1 - disc * .5)) + rim[..., None] * [.75, .38, .15] * .55
    img = sky.copy()
    img[HZ:] = 0

    def haze(mask, near, amount):
        far = sky * .9 + np.array([.10, .05, .04])
        c = far * amount + np.array(near) * (1 - amount)
        img[:] = mix(img, c, mask * (yy < HZ))

    # islands and the serpent, each layer closer and darker
    ridge = lambda c, w, h, s, r=.45: HZ - h * np.exp(-np.abs((xx - c) / w) ** 1.7) * (1 + r * noise(xx / 260 + s, xx * 0 + s, 6, .58))
    haze(smooth(-1, 1.5, yy - ridge(760, 170, 92, 3)), [.05, .03, .07], .72)
    haze(smooth(-1, 1.5, yy - ridge(1660, 210, 176, 9)), [.05, .03, .07], .62)
    serpent = Image.new("L", (W * 2, H * 2))
    sd = ImageDraw.Draw(serpent)

    def tube(pts, r):
        for i, (x, y) in enumerate(pts):
            q = r(i / len(pts))
            sd.ellipse([(x - q) * 2, (y - q) * 2, (x + q) * 2, (y + q) * 2], fill=255)
    for cx, w, h, r in ((598, 74, 118, 17), (452, 52, 62, 12), (344, 34, 28, 8)):
        th = np.linspace(-.12, np.pi + .12, 260)
        arch = [(cx + w * np.cos(t), HZ + 10 - h * np.sin(t)) for t in th]
        tube(arch, lambda t: r)
        for i in range(24, 236, 13):
            t = th[i]
            nx, ny = np.cos(t), -np.sin(t)
            bx, by = arch[i]
            k = r * (1.15 + .55 * np.sin(i * .9) ** 2) + 5
            sd.polygon([((bx + ny * 8) * 2, (by - nx * 8) * 2), ((bx - ny * 8) * 2, (by + nx * 8) * 2), ((bx + nx * (r + k * .7) + 6) * 2, (by + ny * (r + k * .7)) * 2)], fill=255)
    neck = curve([(716, HZ + 24), (724, 470), (752, 408), (748, 340), (716, 296), (734, 262), (776, 262)], 60)
    tube(neck, lambda t: 25 - 9 * t)
    sd.polygon([(x * 2, y * 2) for x, y in curve([(748, 240), (782, 236), (812, 248), (856, 262), (850, 270), (812, 272), (846, 284), (838, 292), (798, 290), (762, 292), (742, 272)])], fill=255)
    for a, b, c in (((744, 250), (706, 212), (764, 240)), ((752, 246), (730, 200), (776, 240)), ((738, 270), (690, 262), (744, 286))):
        sd.polygon([(q[0] * 2, q[1] * 2) for q in (a, b, c)], fill=255)
    for i in range(70, 330, 17):
        (x, y), (x2, y2) = neck[i], neck[i + 4]
        nx, ny = y2 - y, x - x2
        k = np.hypot(nx, ny)
        nx, ny = nx / k, ny / k
        sd.polygon([((x - nx * 8) * 2, (y - 10 - ny * 8) * 2), ((x - nx * 8) * 2, (y + 12 - ny * 8) * 2), ((x - nx * 40) * 2, (y - 14 - ny * 40) * 2)], fill=255)
    haze(gaussian_filter(np.asarray(serpent.resize((W, H), Image.LANCZOS), float) / 255, .7), [.05, .03, .08], .52)
    band = np.exp(-((HZ - yy) / 34) ** 2) * (yy < HZ)
    img = mix(img, np.minimum(sky * 1.05 + [.12, .06, .03], 1.3), band * .55 * np.exp(-dist / 900))

    # the ship
    timber, canvas, seams, lights = galleon()
    k = .80
    rs = lambda a: np.asarray(Image.fromarray((a * 255).astype("uint8")).resize((round(760 * k), round(700 * k)), Image.LANCZOS), float) / 255
    timber, canvas, seams = map(rs, (timber, canvas, seams))
    sh, sw = timber.shape
    sx, sy = 960, HZ + 30 - round(645 * k)
    gy, gx = np.mgrid[0:sh, 0:sw]
    near = np.exp(-np.hypot(gx + sx - SUN[0], (gy + sy - SUN[1]) * .8) / 210)
    fold = .82 + .16 * noise(gx / 70, gy / 230, 4)
    glow = (np.array([.34, .14, .10]) + near[..., None] * [1.75, .80, .33]) * fold[..., None]
    glow *= (1 - seams * .62)[..., None]
    blit(img, canvas, sx, sy, glow)
    plank = np.array([.030, .017, .024]) + .02 * near[..., None] * [1, .4, .2] * (np.sin(gy * 1.25) > .8)[..., None]
    blit(img, timber, sx, sy, plank)
    edge = np.clip(timber - np.roll(timber, 2, 0), 0, 1)
    img[sy:sy + sh, sx:sx + sw] += (edge * near)[..., None] * [.9, .42, .16] * .55
    for lx, ly in lights:
        x, y = sx + lx * k, sy + ly * k
        r2 = (xx - x) ** 2 + (yy - y) ** 2
        img += np.exp(-r2 / 3.2)[..., None] * [1.4, .95, .45] + np.exp(-r2 / 150)[..., None] * [.5, .24, .07] * .5
    for bx, by, s in ((880, 178, .9), (914, 160, .65), (944, 184, .75), (1540, 210, 1.1), (1580, 190, .8), (1618, 222, .65)):
        for g in (-1, 1):
            u = (xx - bx) * g / (17 * s)
            wing = np.abs(yy - by + 7 * s * np.sin(np.clip(u, 0, 1) * 2.6)) - 1.5 * s * (1.2 - u)
            img = mix(img, img * 0 + [.04, .025, .05], smooth(.8, -.6, wing) * (u > 0) * (u < 1))

    # water: a mirror broken up by waves
    d = np.maximum(yy - HZ, .5)
    z = 1 / (d / 260 + .012)
    X, Z = (xx - W / 2) / 900 * z, z
    swell = noise(X * 1.5 + 5, Z * 3.1, 3) * .9
    chop = noise(X * 6 + 9 + swell * .1, Z * 13, 4, .6)
    fine = noise(X * 22, Z * 46, 3, .6)
    slope = swell * .8 + chop * .7 + fine * .28 * smooth(0, 60, d)
    fall = smooth(0, 34, d)
    my = HZ - d * (1.0 + .0 * d) * .95 - slope * (3 + d * .34) - d * d / 900
    mx = xx + chop * (2 + d * .10) + swell * d * .05
    refl = np.stack([map_coordinates(img[..., c], [np.clip(my, 0, HZ - 2), np.clip(mx, 0, W - 1)], order=1) for c in range(3)], -1)
    deep = ramp(np.clip(d / 260, 0, 1), [(0, "#7a3a3a"), (.12, "#3a2338"), (.45, "#141730"), (1, "#060914")])
    fres = np.clip(.86 - .5 * (d / 260) ** .55 + slope * .13, .1, .95)
    sea = deep * (1 - fres[..., None]) + refl * fres[..., None] * [.92, .88, .92]
    path = np.exp(-((xx - SUN[0]) / (52 + d * .75)) ** 2)
    spark = smooth(.75, 2.3, slope + .5 * fine) * path
    sea += spark[..., None] * [1.2, .62, .26] * (.95 - .5 * (d / 260))[..., None] + (path * np.exp(-d / 46))[..., None] * [.55, .27, .1] * .6
    crest = smooth(1.5, 2.6, swell + chop * .8) * smooth(20, 120, d)
    sea += crest[..., None] * [.12, .09, .12]
    wake = np.exp(-((yy - (HZ + 26 + 3 * chop)) / 5) ** 2) * smooth(sx + 90, sx + 160, xx) * smooth(sx + 580, sx + 500, xx)
    sea += wake[..., None] * [.42, .25, .17]
    under = yy >= HZ + 24 + chop * 2
    hullmask = np.zeros((H, W))
    hullmask[sy:sy + sh, sx:sx + sw] = timber
    ship_low = (yy >= HZ) & ~under & (hullmask > .5)
    img = np.where((yy >= HZ)[..., None] & ~ship_low[..., None], sea, img)

    # the headland
    top = 560 + 26 * noise(xx / 240, xx * 0 + 4, 6, .55) * .5 + 260 * smooth(300, 560, xx) ** 1.5 - 18 * smooth(300, 0, xx)
    rock = smooth(-1, 1.5, yy - top)
    facets = noise(xx / 90 + yy / 260, yy / 150, 6, .6)
    grad = facets - noise(xx / 90 + yy / 260 + .05, yy / 150 - .05, 6, .6)
    rc = np.array([.045, .032, .055]) * (1 + .5 * facets[..., None]) + np.clip(grad, 0, 1)[..., None] * [.34, .15, .08] * smooth(170, 0, yy - top)[..., None]
    img = mix(img, rc, rock) + (np.exp(-((yy - top - 1.5) / 2.2) ** 2) * smooth(60, 420, xx))[..., None] * [.85, .4, .16] * .55
    cap = captain()
    cap = np.asarray(Image.fromarray((cap * 255).astype("uint8")).resize((214, 300), Image.LANCZOS), float) / 255
    cx, cy = 176, int(top[0, 312]) - 283
    blit(img, cap, cx, cy, [.035, .024, .042])
    rim = np.clip(cap - np.roll(np.roll(cap, -3, 1), 1, 0), 0, 1)
    img[cy:cy + 300, cx:cx + 214] += rim[..., None] * [1.1, .5, .2] * .8
    hy, hx = np.mgrid[0:300, 0:214]
    hatm = cap * smooth(56, 52, hy)
    img[cy:cy + 300, cx:cx + 214] += (hatm * smooth(80, 190, hx))[..., None] * [.34, .19, .07] * .8
    band = hatm * smooth(41, 43, hy) * smooth(50, 48, hy) * smooth(114, 118, hx) * smooth(162, 158, hx)
    img[cy:cy + 300, cx:cx + 214] += band[..., None] * [.34, .01, .02]

    bloom = np.clip(img - .72, 0, 2)
    img = img + gaussian_filter(bloom, (22, 22, 0)) * .75 + gaussian_filter(bloom, (70, 70, 0)) * .55
    img = 1 - np.exp(-img * 1.34)
    img = np.clip(img, 0, 1) ** .94 * (1 - .34 * smooth(.55, 1.15, np.hypot((xx - W / 2) / W * 1.6, (yy - H / 2) / H * 1.35)))[..., None]
    img += np.random.default_rng(1).normal(0, .010, (H, W, 1))
    im = picture(img)
    lettering(im, "ROHIT SURYAA", (74, 128), CAPS, 92, (250, 232, 204), 8)
    lettering(im, "Software developer and data scientist", (80, 182), SERIF, 36, (240, 210, 178), .6)
    im.save(OUT / "splash.jpg", quality=90, optimize=True, progressive=True)


# ------------------------------------------------------------------ poster
def plate(w, h):
    """The portrait as light and dark: the captain from behind, a low sun, a ship on the horizon."""
    y, x = np.mgrid[0:h, 0:w].astype(float)
    sx, sy, hz = w * .53, h * .47, h * .80
    d = np.hypot(x - sx, y - sy)
    rays = np.sin(np.arctan2(y - sy, x - sx) * 40 + .6 * np.sin(np.arctan2(y - sy, x - sx) * 7))
    v = .70 - .42 * smooth(h * .36, h * .98, d) + .13 * rays * smooth(h * .38, h * .5, d)
    v = np.where(d < h * .355, 1.3, v)
    cl = smooth(.5, 1.8, noise(x / 420 + 2, y / 95 + 6, 5, .5)) * smooth(h * .12, h * .3, np.abs(y - sy) + np.abs(x - sx) * .3)
    v = v - .22 * cl * (y < hz)
    wav = np.sin(y * .55 + 2.2 * noise(x / 90, y / 24, 4))
    v = np.where(y > hz, .34 + .16 * wav + .45 * np.exp(-((x - sx) / (90 + (y - hz))) ** 2) * (wav > -.2), v)
    t, c, m, _ = galleon()
    small = lambda q, k: np.asarray(Image.fromarray((q * 255).astype("uint8")).resize((round(760 * k), round(700 * k)), Image.LANCZOS), float) / 255
    k = .30
    t, c = small(t, k), small(c, k)
    x0, y0 = 18, round(hz + 8 - 645 * k)
    reg = np.s_[y0:y0 + t.shape[0], x0:x0 + t.shape[1]]
    v[reg] = v[reg] * (1 - c) + .62 * c
    v[reg] = v[reg] * (1 - t)
    q = 1.62
    cap = captain((round(300 * q), round(420 * q)))
    ch, cw = cap.shape
    cx, cy = round(w * .53 - 193 * q), 34
    cap = cap[:h - cy]
    n = cap.shape[0]
    yy, xx = np.mgrid[0:n, 0:cw] / q
    soft = gaussian_filter(cap, 5)
    gx = np.gradient(soft, axis=1) * 9
    folds = .5 + .5 * np.sin(xx * .30 + (yy - 90) * .05 + 1.5 * noise(xx / 60, yy / 160, 3))
    tone = .06 + .22 * folds ** 5 * smooth(110, 200, yy) + np.clip(-gx, 0, 1) * 1.5
    hat = yy < 78
    straw = .74 - .34 * smooth(150, 240, xx) + .10 * np.sin((yy + .0016 * (xx - 194) ** 2) * 2.1)
    tone = np.where(hat & (xx > 130), straw, tone)
    tone = np.where((np.abs(yy - 53 + .0012 * (xx - 194) ** 2) < 6.5) & (np.abs(xx - 194) < 31), .04, tone)
    tone = np.where((yy > 74) & (yy < 104) & (np.abs(xx - 193) < 24), .03, tone)
    x1 = slice(max(cx, 0), min(cx + cw, w))
    part = np.s_[:, x1.start - cx:x1.stop - cx]
    v[cy:cy + n, x1] = v[cy:cy + n, x1] * (1 - cap[part]) + tone[part] * cap[part]
    halo = np.zeros((h, w))
    halo[cy:cy + n, x1] = cap[part]
    v += np.clip(gaussian_filter(halo, 3) - halo, 0, 1) * 1.6
    return v


def poster():
    w, h = 900, 1254
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    n1, n2, n3 = noise(xx / 420, yy / 420, 6, .6), noise(xx / 60, yy / 60, 4), noise(xx / 7, yy / 90, 3)
    edge = np.minimum.reduce([xx - 20, w - 20 - xx, yy - 20, h - 20 - yy]) + noise(xx / 90 + 3, yy / 90, 6, .62) * 7
    alpha = smooth(-1, 1.5, edge)
    paper = ramp(.5 + n1 * .17 + n2 * .035 + n3 * .02, [(0, "#8f6a3c"), (.3, "#bd975c"), (.6, "#d8b981"), (1, "#ead6a8")])
    burn = np.exp(-np.maximum(edge, 0) / (26 + 12 * n2.clip(-1, 2)))
    paper *= (1 - .72 * burn)[..., None] * [1, .97, .92]
    for cx, amp in ((w * .5, 1), (None, 1)):  # folds
        q = (xx - cx) if cx else (yy - h * .52)
        q = q + n2 * 1.2
        paper *= (1 + .10 * np.exp(-((q + 3) / 3) ** 2) - .20 * np.exp(-(q / 1.8) ** 2) - .05 * np.exp(-np.abs(q) / 40))[..., None]
    ring = np.abs(np.hypot(xx - 742, yy - 1086) - 74 + n2 * 1.5)
    paper *= (1 - .20 * np.exp(-(ring / 3.4) ** 2) * smooth(-1.2, .8, n1 + n2 * .4))[..., None]

    ink = Image.new("L", (w * 2, h * 2))
    d = ImageDraw.Draw(ink)

    def put(s, y, path, size, track=0, width=None, x=w / 2, anchor="m"):
        f = ImageFont.truetype(path, size * 2)
        if width:
            track = (width * 2 - sum(f.getlength(c) for c in s)) / (len(s) - 1) / 2
        tot = sum(f.getlength(c) for c in s) + track * 2 * (len(s) - 1)
        q = x * 2 - {"m": tot / 2, "l": 0, "r": tot}[anchor]
        for c in s:
            d.text((q, y * 2), c, font=f, fill=255, anchor="ls")
            q += f.getlength(c) + track * 2
    put("WANTED", 206, SLAB, 162, width=724)
    put("WERKSTUDENT OR INTERN", 262, CAPS, 43, width=700)
    px, py, pw, ph = 100, 296, 700, 520
    d.rectangle([(px - 11) * 2, (py - 11) * 2, (px + pw + 11) * 2, (py + ph + 11) * 2], outline=255, width=8)
    d.rectangle([(px - 3) * 2, (py - 3) * 2, (px + pw + 3) * 2, (py + ph + 3) * 2], outline=255, width=2)
    put("FOR DATA SCIENCE AND AI", 878, CAPS, 38, width=700)
    put("ROHIT SURYAA", 978, SLAB, 98, width=716)
    d.rectangle([100 * 2, 1004 * 2, 800 * 2, 1007 * 2], fill=255)
    put("REWARD", 1078, SLAB, 44, 1, x=100, anchor="l")
    put("one hard problem", 1078, SERIF, 56, x=800, anchor="r")
    put("CHENNAI TO FULDA, GERMANY", 1146, CAPS, 27, 4)
    ink = np.asarray(ink.resize((w, h), Image.LANCZOS), float) / 255

    # engraving: hatch lines whose weight follows the light
    by, bx = np.mgrid[0:ph, 0:pw].astype(float)
    tone = plate(pw, ph)
    warp = gaussian_filter(tone, 12) * 9
    a = .5 + .5 * np.sin((by + warp) * 2 * np.pi / 4.4)
    b = .5 + .5 * np.sin((bx * .72 + by * .7) * 2 * np.pi / 4.8)
    plate_ink = np.maximum(smooth(-.13, .13, a - tone * 1.12), smooth(-.13, .13, b - .42 - tone * 1.5))
    ink[py:py + ph, px:px + pw] = np.maximum(plate_ink * .94, .08)
    wear = np.clip(.95 - .16 * smooth(.7, 2.2, n2) - .10 * smooth(.9, 2, n3), .55, 1)
    img = mix(paper, np.ones((h, w, 3)) * [.155, .082, .052], ink * wear)
    img *= (1 + np.random.default_rng(2).normal(0, .022, (h, w)))[..., None]
    im = picture(img).convert("RGBA")
    im.putalpha(Image.fromarray((alpha * 255).astype("uint8")))
    im.resize((640, 892), Image.LANCZOS).save(OUT / "wanted.webp", quality=88, method=6)


# ------------------------------------------------------------------ chart
TW, TH, COLS = 600, 440, 3
ISLANDS = [  # file, title, line
    ("finguard", "FinGuard PayOps", "Block a risky payment"), ("guardcart", "GuardCart", "Stop an AI from overspending"), ("windmill", "Wind Turbine", "Send a gust at the blades"),
    ("silverstone", "SOC Silverstone", "Did speed cost them tyres?"), ("supply", "Supply Chain", "Forecast next week’s orders"), ("concierge", "Luxury Concierge", "Fit a car into a budget"),
    ("aviation", "Flight Delays", "Search 63,029 flights"), ("attrition", "Employee Attrition", "What makes people leave?"), ("powerco", "PowerCo Churn", "Pick who to call first"),
    ("airline", "Airline Analytics", "Fill the airport lounge"), ("chatbot", "Finance Chatbot", "Every answer has a source"), ("mcp", "MCP Chat", "Take Claude’s seat"),
    ("farmer", "Farmer Platform", "Try to cheat a blockchain"), ("aerolink", "AeroLink", "Stream video between tabs"), ("vehicle", "Vehicle Control", "Drive it, then trip the alarm")]
TRACK = curve([(-150, 20), (-120, -52), (-52, -70), (-20, -28), (30, -34), (62, -82), (126, -70), (152, -6), (112, 52), (44, 44), (4, 22), (-44, 62), (-108, 66), (-150, 20)], 30)


def seg(u, v, a, b):
    t = np.clip(((u - a[0]) * (b[0] - a[0]) + (v - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2), 0, 1)
    return np.hypot(u - a[0] - t * (b[0] - a[0]), v - a[1] - t * (b[1] - a[1]))


def blob(u, v, cx, cy, rx, ry):
    return (1 - np.hypot((u - cx) / rx, (v - cy) / ry)) * min(rx, ry)


def shape(name, u, v):
    """Distance inside the coast in pixels, positive on land. The plan of each island hints at its project."""
    r, th = np.hypot(u, v), np.arctan2(v, u)
    if name == "finguard":  # a bastion fort
        w, t2 = np.pi / 5, np.arctan2(v - 8, u * .92)
        k = np.abs(((t2 + np.pi / 2) / (2 * w) + .5) % 1 - .5) * 2 * w
        edge = 146 * 84 * np.sin(w) / (84 * np.sin(np.maximum(w - k, 0)) + 146 * np.sin(k) + 1e-9)
        return (edge - np.hypot(u * .92, v - 8)) * .72
    if name == "guardcart":  # a lagoon with one guarded gate
        ring = 34 - np.abs(np.hypot(u * .78, v) - 82)
        return np.maximum(np.minimum(ring, seg(u, v, (60, 50), (200, 160)) - 15), blob(u, v, 0, 0, 26, 22))
    if name == "windmill":  # three blades
        out = 20 - r
        for a in (-1.57, .52, 2.62):
            q = (u * np.cos(a) + v * np.sin(a)) / 138
            s = -u * np.sin(a) + v * np.cos(a)
            out = np.maximum(out, np.where((q > 0) & (q < 1), 34 * np.sin(np.pi * np.clip(q, 0, 1) ** .6) * (1.1 - .5 * q) + 5 * (1 - q) - np.abs(s - 14 * np.sin(q * 3)), -np.abs(s) - np.maximum(q - 1, 0) * 138 - np.maximum(-q, 0) * 138))
        return out
    if name == "silverstone":
        return blob(u, v, 0, -6, 196, 122)
    if name == "supply":  # stepping stones on a trade lane
        return np.maximum.reduce([blob(u, v, *c) for c in ((-160, 40, 60, 40), (-60, -34, 72, 52), (48, 26, 58, 46), (140, -46, 62, 46), (-20, 92, 30, 20), (170, 60, 34, 24))])
    if name == "concierge":  # a sheltered bay
        return np.minimum(blob(u, v, 0, -4, 186, 118), np.hypot((u - 26) / 1.25, v - 86) - 62)
    if name == "aviation":  # a high plateau
        return blob(u, v, 0, -10, 150, 88)
    if name == "attrition":  # pieces drifting off
        return np.maximum.reduce([blob(u, v, -70, 0, 120, 96), blob(u, v, 70, -52, 40, 30), blob(u, v, 100, 26, 34, 25), blob(u, v, 150, -30, 24, 17), blob(u, v, 176, 36, 17, 12), blob(u, v, 206, -14, 11, 8)])
    if name == "powerco":  # a storm cape, a lightning-shaped ridge
        return np.maximum(44 - np.minimum.reduce([seg(u, v, (40, -120), (-44, -10)), seg(u, v, (-44, -10), (44, -4)), seg(u, v, (44, -4), (-34, 112))]) * 1.05, -60)
    if name == "airline":  # an atoll
        return np.maximum(20 - np.abs(np.hypot(u * .62, v) - 92 - 8 * np.sin(th * 3)), blob(u, v, -10, 4, 92, 24))
    if name == "chatbot":  # nine islets, one for each filing
        return np.maximum.reduce([blob(u, v, -118 + 118 * i, -72 + 72 * j, 50 - 5 * ((i + j) % 2), 31 - 3 * ((i * 2 + j) % 3)) for i in range(3) for j in range(3)])
    if name == "mcp":  # client and server, a narrow strait between
        return np.maximum(np.minimum(blob(u, v, 0, 0, 198, 112), np.abs(u + v * .35) - 21), -90)
    if name == "farmer":
        return blob(u, v, 0, -4, 178, 116)
    if name == "aerolink":
        return np.maximum(blob(u, v, -126, 18, 92, 76), blob(u, v, 128, -26, 88, 72))
    return np.maximum(blob(u, v, -30, 0, 150, 104), blob(u, v, 120, 20, 74, 60))


def chart():
    rows = len(ISLANDS) // COLS
    CWd, CHt = TW * COLS, TH * rows
    yy, xx = np.mgrid[0:CHt, 0:CWd].astype(float)
    big, mid = noise(xx / 520, yy / 520, 5), noise(xx / 95 + 8, yy / 95, 6, .55)
    wx, wy = noise(xx / 150 + 3, yy / 150, 4) * 11, noise(xx / 150, yy / 150 + 7, 4) * 11
    ridg = 1 - np.abs(noise(xx / 120 + 20, yy / 120, 6, .52)) * .95
    land = np.full((CHt, CWd), -120.0)
    height = np.zeros((CHt, CWd))
    lights = np.zeros((CHt, CWd))
    warm = Image.new("L", (CWd, CHt))
    wd = ImageDraw.Draw(warm)
    centre = lambda i: ((i % COLS) * TW + 300, (i // COLS) * TH + 176)
    rnd = np.random.default_rng(8)
    for i, (name, *_) in enumerate(ISLANDS):
        cx, cy = centre(i)
        sl = np.s_[(i // COLS) * TH:(i // COLS + 1) * TH, (i % COLS) * TW:(i % COLS + 1) * TW]
        u, v = xx[sl] - cx, yy[sl] - cy
        crisp = .25 if name == "finguard" else .6 if name in ("windmill", "powerco", "airline", "mcp") else 1
        s = shape(name, u + wx[sl] * crisp, v + wy[sl] * crisp) + mid[sl] * 7 * crisp
        land[sl] = s
        rise = {"aviation": 1.3, "airline": .22, "finguard": .45, "guardcart": .8, "windmill": .8, "supply": .75, "vehicle": .55, "chatbot": .75, "concierge": .8, "farmer": .7}.get(name, 1)
        hh = np.clip(s, 0, 200) ** .86 * (.42 + .95 * np.clip(ridg[sl], 0, 1.1) ** 2) * rise
        r = np.hypot(u, v)
        if name == "silverstone":  # a volcano inside the circuit
            q = np.hypot(u + 84, v - 4) + mid[sl] * 3 + 3 * np.sin(np.arctan2(v - 4, u + 84) * 9)
            hh = np.minimum(hh, 9 + 4 * ridg[sl]) + np.clip(46 - q, 0, None) * 1.75 - 3.4 * np.clip(13 - q, 0, None)
            lights[sl] += np.exp(-(q / 6) ** 2) * .5
        if name == "farmer":  # terraces
            q = np.clip(s + big[sl] * 12, 0, 200) ** .9 * .092
            hh = (np.floor(q) + smooth(.70, 1, q % 1)) * 11 * (s > 0)
        if name == "aviation":
            hh = np.minimum(hh * 2.2, 62 + 5 * ridg[sl]) * (s > 0)
        if name == "finguard":
            hh = np.where(s > 0, 9 + 17 * smooth(9, 12, s) - 13 * smooth(20, 23, s) + 26 * smooth(40, 44, s) - 9 * smooth(52, 55, s), 0) + mid[sl] * .8
        height[sl] = np.where(s > 0, hh, 0)
        # towns: more light where the ground is low and near the coast
        towns = {"finguard": 90, "guardcart": 70, "windmill": 30, "silverstone": 26, "supply": 130, "concierge": 230, "aviation": 50, "attrition": 60, "powerco": 70, "airline": 80, "chatbot": 50, "mcp": 80, "farmer": 40, "aerolink": 60, "vehicle": 80}[name]
        ys, xs = np.where((s > 5) & (height[sl] < 34))
        if len(ys):
            seeds = rnd.choice(len(ys), 5)
            wgt = sum(np.exp(-((xs - xs[k]) ** 2 + (ys - ys[k]) ** 2) / 900) for k in seeds) + .004
            for k in rnd.choice(len(ys), towns, p=wgt / wgt.sum()):
                lights[sl][ys[k], xs[k]] += rnd.uniform(.5, 1.4)
    line = lambda pts, i, w=1, f=255: wd.line([(centre(i)[0] + a, centre(i)[1] + b) for a, b in pts], fill=f, width=w, joint="curve")
    idx = {n[0]: k for k, n in enumerate(ISLANDS)}
    line(TRACK, idx["silverstone"], 3)
    line([(-84, 6), (66, 2)], idx["airline"], 3)
    line([(-50, -26), (52, -30)], idx["aviation"], 3)
    for a in (-1.57, .52, 2.62):
        line([(0, 0), (118 * np.cos(a), 118 * np.sin(a))], idx["windmill"], 1, 150)
    warm = np.asarray(warm, float) / 255

    height = gaussian_filter(height, .8)
    gy, gx = np.gradient(height)
    L = np.array([-.68, -.42, .60])
    nz = 1 / np.sqrt(1 + (gx * 1.25) ** 2 + (gy * 1.25) ** 2)
    shade = np.clip((-gx * 1.25 * L[0] - gy * 1.25 * L[1] + L[2]) * nz / .60, 0, 2.1)
    sun = np.ones_like(height)
    for k in range(2, 58, 2):  # cast shadows, low sun in the north-west
        sun = np.minimum(sun, 1 - smooth(0, 5, np.roll(np.roll(height, round(k * .85), 1), round(k * .52), 0) - height - k * .72))
    sun = .42 + .58 * gaussian_filter(sun, .8)
    isl = smooth(-1, 1.4, land)
    ground = ramp(height + mid * 3.4 + big * 2, [(0, "#c9a877"), (3, "#b39263"), (7, "#66703f"), (22, "#4a5c38"), (42, "#5d5a43"), (60, "#7a6a58"), (84, "#a8988a"), (104, "#e6dcd2")])
    ground = ground * (shade * sun)[..., None] * [1.12, .95, .78] + (1 - sun)[..., None] * ground * [.05, .10, .24]
    dep = np.clip(-land + big * 7 + mid * 4, 0, 130)
    sea = ramp(dep, [(0, "#3f8d8a"), (7, "#256d78"), (20, "#154b62"), (46, "#0c3049"), (90, "#082136"), (130, "#061a2c")])
    rip = noise(xx / 16 + big, yy / 9, 4, .6)
    sea = sea * (1 + .10 * rip + .08 * big)[..., None] + smooth(1.6, 3, rip + .4 * big)[..., None] * [.10, .09, .07]
    surf = np.exp(-((land + 3 + mid * 1.2) / 2.3) ** 2) * .5 + np.exp(-((land + 11 + mid * 2.4) / 1.6) ** 2) * .16
    sea = sea * (.55 + .45 * np.roll(np.roll(sun, 0, 1), 0, 0))[..., None] + surf[..., None] * [.80, .80, .74]
    img = mix(sea, ground, isl)
    lava = np.zeros_like(img)
    glow = gaussian_filter(lights, .75) * 3.4 + gaussian_filter(lights, 5) * 9
    img += glow[..., None] * [1.0, .62, .24]
    img = mix(img, np.ones_like(img) * [1.0, .80, .48], warm * .95) + gaussian_filter(warm, 5)[..., None] * [.75, .34, .10]
    # cloud drifting over the sea, with its shadow; a storm around PowerCo, a cloud sea under Flight Delays
    cd = noise(xx / 330 + 11, yy / 230 + 4, 6, .56)
    a = smooth(1.7, 3.2, cd) * .5 * (yy > TH)
    for name, amt in (("aviation", 1), ("powerco", 1)):
        cx, cy = centre(idx[name])
        r = np.hypot((xx - cx) / 1.45, yy - cy)
        puff = noise(xx / 170 + 5, yy / 130, 6, .5)
        ringm = np.exp(-((r - (124 if name == "aviation" else 168)) / (34 if name == "aviation" else 46)) ** 2)
        a = np.maximum(a, np.clip(ringm * (1.15 + .55 * puff), 0, .97) * amt * (np.abs(xx - cx) < 296) * smooth(218, 190, np.abs(yy - cy)))
    img *= (1 - .5 * np.roll(np.roll(a, 26, 1), 18, 0) * (1 - a))[..., None]
    cs = np.clip(.74 + 1.0 * (noise(xx / 170 + 5, yy / 130, 5, .5) - noise(xx / 170 + 5.08, yy / 130 + .07, 5, .5)), .35, 1.2)
    tint = np.ones_like(img) * [.93, .80, .72]
    pcx, pcy = centre(idx["powerco"])
    storm = smooth(330, 150, np.hypot((xx - pcx) / 1.3, yy - pcy))
    tint = mix(tint, np.ones_like(img) * [.20, .23, .33], storm)
    img = mix(img, tint * cs[..., None], a)
    bolt = Image.new("L", (CWd, CHt))
    bd, br = ImageDraw.Draw(bolt), np.random.default_rng(4)
    for x0, y0, x1, y1 in ((pcx - 170, pcy - 60, pcx - 70, pcy + 40), (pcx + 196, pcy - 40, pcx + 120, pcy + 70)):
        p = np.linspace([x0, y0], [x1, y1], 13)
        p[1:-1] += br.normal(0, 7, (11, 2))
        bd.line([tuple(q) for q in p], fill=255, width=2)
        for k in (4, 7):
            bd.line([tuple(p[k]), tuple(p[k] + br.normal(0, 16, 2) + [0, 14]), tuple(p[k] + br.normal(0, 14, 2) + [6, 34])], fill=170, width=1)
    bolt = np.asarray(bolt, float) / 255
    img += bolt[..., None] * [1.1, 1.1, 1.2] + gaussian_filter(bolt, 12)[..., None] * [1.6, 1.9, 2.8]

    # chart work: course, compass, graticule
    S = 2
    ov = Image.new("L", (CWd * S, CHt * S))
    od = ImageDraw.Draw(ov)
    order = [r * COLS + (c if r % 2 == 0 else COLS - 1 - c) for r in range(rows) for c in range(COLS)]
    pts = []
    for n, i in enumerate(order):
        cx, cy = centre(i)
        pts += [(cx - 192 * (1 if (i // COLS) % 2 == 0 else -1), cy + 62), (cx, cy + 142), (cx + 192 * (1 if (i // COLS) % 2 == 0 else -1), cy + 58)]
    path = np.array(curve(pts, 40))
    seglen = np.r_[0, np.cumsum(np.hypot(*np.diff(path, axis=0).T))]
    for s0 in np.arange(0, seglen[-1], 15):
        q = np.array([[np.interp(k, seglen, path[:, j]) for j in (0, 1)] for k in (s0, s0 + 8)]) * S
        od.line([tuple(q[0]), tuple(q[1])], fill=215, width=3)
    for x in range(0, CWd + 1, 150):
        od.line([(x * S, 0), (x * S, CHt * S)], fill=70 if x % TW == 0 else 22, width=2)
    for y in range(0, CHt + 1, 110):
        od.line([(0, y * S), (CWd * S, y * S)], fill=70 if y % TH == 0 else 22, width=2)
    ov = np.asarray(ov.resize((CWd, CHt), Image.LANCZOS), float) / 255
    ov = ov * (1 - .72 * smooth(318, 345, yy % TH) * smooth(428, 418, yy % TH))
    img = mix(img, np.ones_like(img) * [.93, .76, .47], ov * (1 - .75 * a))
    # quiet water behind the names
    ty = yy % TH
    img *= (1 - .60 * smooth(292, 392, ty))[..., None]
    img = 1 - np.exp(-np.clip(img, 0, 4) * 1.55)
    img = img + np.random.default_rng(3).normal(0, .008, (CHt, CWd, 1))
    full = picture(img)
    for n, i in enumerate(order):
        name, title, sub = ISLANDS[i]
        r, c = divmod(i, COLS)
        t = full.crop((c * TW, r * TH, (c + 1) * TW, (r + 1) * TH))
        lettering(t, title, (30, 378), CAPS, 47, (252, 236, 208), .4)
        lettering(t, sub, (31, 415), SERIF, 31, (232, 203, 158), .3)
        lettering(t, ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV"][n], (572, 48), CAPS, 30, (243, 205, 137), 1, "r")
        t.save(OUT / f"{name}.jpg", quality=88, optimize=True, progressive=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    todo = sys.argv[1:] or ["splash", "poster", "chart"]
    for job in todo:
        {"splash": splash, "poster": poster, "chart": chart}[job]()
    print({f.name: f.stat().st_size // 1024 for f in OUT.glob("*.*g*") if f.suffix != ".svg"})
