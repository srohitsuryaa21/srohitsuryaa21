"""Draw the profile's racing poster and project illustrations using the bundled font."""
from functools import cache
from pathlib import Path
from random import Random
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent
INK, PAPER, RED, CHAR, BLACK = '#131415', '#f2eee3', '#ff4b20', '#303136', '#09090a'


def rect(x, y, w, h, c, r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'


def dot(x, y, r, c):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'


def path(d, c):
    return f'<path d="{d}" fill="{c}"/>'


def line(d, c, w=1):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}"/>'


def group(transform, body, attrs=''):
    return f'<g transform="{transform}" {attrs}>{body}</g>'


@cache
def font(weight):
    return instantiateVariableFont(TTFont(ROOT / "manrope-subset.woff2"), {"wght": weight})


def label(x, y, words, size, color, weight=750, spacing=-.035):
    face = font(weight)
    glyphs = face.getGlyphSet()
    scale = size / face["head"].unitsPerEm
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for ch in words:
        glyph = glyphs[face.getBestCmap()[ord(ch)]]
        glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += glyph.width * scale + spacing * size
    return path(pen.getCommands(), color)


def save(name, w, h, body, title, css=''):
    style = f'<style>@media (prefers-reduced-motion:no-preference){{{css}}}</style>' if css else ''
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
           f'<title>{title}</title>{style}<defs><clipPath id="frame">{rect(0,0,w,h,INK,24)}</clipPath>'
           f'<pattern id="dots" patternUnits="userSpaceOnUse" width="6" height="6">{dot(2,2,1.2,BLACK)}</pattern>'
           f'</defs><g clip-path="url(#frame)">{body}</g></svg>\n')
    (ROOT / 'assets' / f'{name}.svg').write_text(svg, encoding='utf-8')


def mirror(body):
    return body + group('scale(-1 1)', body)


def car():
    # Overhead view, nose at y = -308. Each side shares the same suspension geometry.
    carbon, steel, warm = '#1c1d20', '#696a69', '#c4bcac'
    floor = path('M0 -149L19 -135L36 -87L86 -56L91 99L61 135L55 213L49 263H0Z', BLACK)
    floor += line('M78 -54L83 91L54 133M72 -50L78 78L50 125', CHAR, 3)
    for y in (-201, 192):
        floor += line(f'M10 {y-32}L102 {y}L13 {y+61}M0 {y+4}L97 {y+10}', BLACK, 7)
        floor += line(f'M10 {y-35}L102 {y-3}M11 {y+55}L95 {y+7}', steel, 1.5)
        floor += rect(72, y-16, 24, 36, carbon, 6)
    for y, w in [(-202, 43), (190, 53)]:
        floor += rect(83, y-49, w, 98, BLACK, 10)
        floor += rect(87, y-47, w-8, 94, carbon, 8)
        floor += rect(90, y-42, w-14, 16, '#303033', 4)
        floor += rect(90, y-24, w-14, 3, '#424347')
        floor += rect(89, y+19, w-12, 22, INK, 3)
        floor += rect(83+w-4, y-38, 2, 76, '#98958c')
        floor += rect(84, y-36, 2, 72, RED)
    wing = path('M0 -302Q52 -301 124 -286L128 -253L98 -255L27 -247L0 -236Z', BLACK)
    wing += path('M0 -300Q40 -300 119 -284L118 -274Q44 -287 0 -282Z', PAPER)
    wing += path('M0 -278Q44 -282 117 -270L115 -265L0 -266Z', RED)
    wing += line('M0 -254L91 -262L118 -259', steel, 2)
    wing += rect(120,-291,7,42,RED,2) + rect(70,-293,3,36,BLACK)
    wing += rect(0,237,75,49,BLACK,3) + rect(0,240,70,29,RED)
    wing += rect(0,274,69,4,steel) + rect(70,229,7,60,carbon,2)
    shell = path('M0 -298Q11 -298 11 -287L19 -131Q24 -102 32 -88L29 -67Q36 -76 72 -72Q84 -68 81 -38C79 35 42 63 26 143L20 221H0Z', PAPER)
    shell += path('M0 -294L7 -285L12 -141L19 -95L0 -80Z', RED)
    shell += path('M20 -98L26 -76L24 -41L36 17Q75 -19 77 -63Q85 -16 57 40L30 96L20 146L18 217H0V-83Z', warm)
    shell += path('M27 -49Q42 -65 76 -62L72 -49L33 -34Z', BLACK)
    shell += path('M0 25L24 11Q60 0 72 -39Q56 44 14 136L12 220H0Z', RED)
    shell += path('M0 53L16 44L4 161L0 228Z', '#c52e11')
    shell += line('M26 -64L52 -92L67 -90', BLACK, 4) + rect(54,-97,21,10,RED,3)
    for i in range(6):
        shell += path(f'M{33-i*2} {23+i*8}l20 -13l-3 7l-19 12Z', INK)
    body = mirror(floor + wing + shell)
    body += rect(-21,-78,42,124,BLACK,20) + rect(-14,26,28,26,carbon,10)
    body += dot(0,-10,18,'#ffbd30') + dot(0,-10,13,'#ff761e')
    body += rect(-16,-20,32,10,BLACK,5) + rect(-10,-19,17,3,'#9ca5ab',1)
    body += line('M-26 2Q-38 -53 0 -55Q38 -53 26 2M0 -55V-79', carbon, 7)
    body += line('M-29 -20Q-28 -52 0 -52Q28 -52 29 -20', '#59595b', 2)
    body += label(-13,-112,'21',25,INK,800) + label(-55,262,'S U R Y A A',19,BLACK,800,.04)
    return body


def poster(night):
    bg, fg = (INK,PAPER) if night else (PAPER,INK)
    scene = rect(0,0,1280,490,bg)
    for i in range(3):
        scene += path(f'M{62+i*22} 75l13 -28h14l-13 28Z', RED)
    scene += label(155,69,'FULDA  /  GERMANY',21,fg,760,.12)
    scene += label(55,215,'Rohit',154,fg,800,-.065)
    scene += label(55,355,'Suryaa',154,fg,800,-.065)
    scene += dot(559,341,15,RED)
    scene += label(64,433,'Software developer  /  Data scientist',29,fg,620,-.02)
    # Painted kerbs and timing lines move as one belt behind the car.
    road = rect(-214,-1000,430,2000,RED)
    road += rect(-257,-1000,28,2000,RED) + rect(-271,-1000,6,2000,RED)
    road += rect(227,-1000,15,2000,RED)
    road += rect(-207,-1000,41,2000,'url(#dots)')
    road += rect(150,-1000,53,2000,'url(#dots)')
    rnd = Random(21)
    for _ in range(65):
        road += rect(rnd.randrange(-204,210),rnd.randrange(-640,640),rnd.choice([1,2,4]),rnd.randrange(16,230),rnd.choice(['#ff6943','#ed4016']))
    ticks = ''.join(rect(-256,i,26,44,PAPER)+rect(228,i+55,13,35,fg)+rect(171,i,5,84,PAPER) for i in range(-720,721,120))
    road += group('translate(0 0)',ticks,'class="pace"')
    road += group('translate(18 17) scale(.77)',path('M-121 -280H124V-150H94V-250H24V-69H81V144H131V240H70V286H-69V243H-132V142H-78V-65H-20V-253H-86V-149H-121Z','#c63414'))
    road += group('scale(.77)',car())
    scene += group('translate(1010 251) rotate(26)',road)
    save('grid-dark' if night else 'grid-light',1280,490,scene,'Rohit Suryaa | Software developer and data scientist in Fulda, Germany',
         '@keyframes pace{to{transform:translateY(120px)}}.pace{animation:pace 2s linear infinite}')


def panels():
    """Three linked, small-format prints for the selected work section."""
    def print_panel(name, title, bg, fg, artwork):
        body = rect(0,0,500,370,bg) + artwork
        body += rect(0,278,500,92,bg)
        body += line('M28 278H472',fg,2)
        body += label(26,341,title,50,fg,780,-.046)
        body += line('M431 338L466 303M432 303H466V337',fg,6)
        save(name,500,370,body,title)

    # A chip card and a shield for GuardCart.
    card = rect(-151,-91,302,182,BLACK,17) + rect(-151,-97,302,178,PAPER,17)
    card += rect(-150,-66,300,36,INK) + rect(-120,-9,58,42,'#ffac42',8)
    card += line('M-120 12H-62M-103 -9V33M-81 -9V33','#a85428',2)
    for i in range(4):
        card += rect(-119+62*i,51,46,7,INK,3)
    art = path('M0 200L500 5V100L0 300Z','url(#dots)')
    art += group('translate(225 142) rotate(-15)',card)
    badge = 'M0 -83L75 -53V-3Q75 58 0 91Q-75 58 -75 -3V-53Z'
    art += group('translate(352 160) rotate(10)',path(badge,BLACK)+group('scale(.89)',path(badge,RED))+
                 line('M-36 -6L-9 23L38 -30',PAPER,17))
    print_panel('spend','GuardCart',RED,BLACK,art)

    # A laser trimming a serpentine thin-film resistor.
    art = ''.join(line(f'M{i} 278l350 -295','#343537',1.8) for i in range(-340,520,36))
    chip = rect(-144,-89,288,194,'#706d66',10) + rect(-144,-96,288,183,PAPER,10)
    chip += line('M-140 54H-105V-51H-70V54H-35V-51H0V54H35V-51H70V54H105V-51H144',INK,16)
    chip += rect(-145,20,30,58,'#ffad38') + rect(115,-81,30,58,'#ffad38')
    art += group('translate(236 172) matrix(.95 .26 -.76 .6 0 0)',chip)
    spark = 'M0 -75L6 -9L55 -26L11 0L55 25L6 10L0 62L-7 10L-61 27L-12 0L-58 -27L-7 -10Z'
    art += line('M405 -10L271 195',RED,22) + line('M405 -10L271 195',PAPER,5)
    art += group('translate(271 195)',path(spark,RED)+group('scale(.60)',path(spark,'#fffcd7'))+dot(0,0,9,'white'))
    print_panel('laser','Laser trim',INK,PAPER,art)

    # Hill shapes, rotor hubs and blades drawn at three scales.
    art = dot(321,136,109,RED) + path('M0 183Q140 225 252 194T500 149V280H0Z','url(#dots)')
    art += path('M0 165Q130 173 265 232T500 204V278H0Z','#adaba0')
    art += path('M0 253Q202 221 306 224T500 188V278H0Z',INK)
    for x,y,s,a in [(85,142,.50,42),(435,150,.42,22),(246,130,.97,-14)]:
        blades = ''.join(group(f'rotate({i+a})',path('M-3 0Q-15 -29 -8 -57L0 -124L5 -36L2 0Z',INK)) for i in (0,120,240))
        art += group(f'translate({x} {y}) scale({s})',path('M-4 0H4L10 205H-10Z',INK)+blades+dot(0,0,11,INK)+dot(0,0,5,PAPER))
    print_panel('pitch','Blade pitch',PAPER,INK,art)


if __name__ == '__main__':
    for dark in [False, True]:
        poster(dark)
    panels()
