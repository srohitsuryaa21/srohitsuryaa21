"""Draw six standalone project links for GitHub with a tiny pixel-art renderer."""
from random import Random

from studio import ROOT, group, label, path, rect

INK, WHITE, BLUE = '#070922', '#fffce8', '#5448a2'
ICE, LILAC, GOLD, RED = '#6bfff2', '#d3afff', '#ffcb68', '#ff6179'


def sprite(x, y, art, colors):
    """Compress runs of pixels sharing the same colour into paths."""
    paths = {}
    for j, row in enumerate(art.strip().splitlines()):
        i = 0
        while i < len(row):
            start, char = i, row[i]
            while i < len(row) and row[i] == char:
                i += 1
            if char != '.':
                paths.setdefault(colors[char], []).append(f'M{x+start} {y+j}h{i-start}v1H{x+start}Z')
    return ''.join(path(''.join(v), k) for k, v in paths.items())


def glow(name, content):
    return f'<g class="{name}">{content}</g>'


def stars(seed):
    rand = Random(seed)
    return ''.join(rect(rand.randrange(2,42),rand.randrange(2,21),1,1,
                        rand.choice([BLUE, '#6f77ce', LILAC])) for _ in range(27))


def shop():
    art = """
.............www.............
...........wwaaaww...........
.........wwaabbbbaaww........
........waaab..bbbaaw........
........waab....bbaaw........
........waab....bbaaw........
....wwwwwwwwwwwwwwwwwwwww....
...waaaaaaaaaaaaaaaaaaaaab...
...wacccccccccccccccccccbb...
...waccccwwcccccwwccccccbb...
...waccccbbcccccbbccccccbb...
...wacccccccccccccccccccbb...
...waccccbbcccccbbccccccbb...
...wacccccbbbbbbbcccccccbb...
...wacccccccccccccccccccbb...
...waaaaaaaaaaaaaaaaaaaabb...
...wbbbbbbbbbbbbbbbbbbbbbb...
...bbbbbbbbbbbbbbbbbbbbbbb...
"""
    check = """
......ggggggg......
....ggwwwwwwwgg....
...gwwtttttttwwg...
..gwtttttttttttwg..
..gwttttttttwwtwg..
..gwtttttttwwwtwg..
..gwttwwttwwwttwg..
..gwttwwwwwwtttwg..
...gwttwwwwtttwg...
....ggttwwtttgg....
......ggggggg......
"""
    bag = sprite(5,7,art,dict(w='#ffe5fe', a='#de91ff', b='#642fe0', c='#9a51e9'))
    badge = sprite(23,18,check,dict(g='#185976', t='#00bda3', w=WHITE))
    return rect(8,30,29,2,INK) + glow('bob',bag+badge)


def race():
    body = """
..................wwww....................
.................wyyyy....................
..wwww..........ryyyr...www...............
..rrrrr.......rrryrrr..ycccb..............
...rrr....rrrrrrrddrrrrrbbbb..............
....r...wwwrrrrrrrddddrrrrrrrrrrr.......yy
...rrr.wbbbwwrrryyyyyyyyyyrrrwbbbwrrrrrrry
..rrr.wbbbbbbwrddddddddddddrwbbbbbwrdddrry
..bbbbbbgagbbbbbbbbbbbbbbbbbbbgagbbbbbbbbb
.....bbbayaabb.............bbbayaabb......
.....bbbbbbbb...............bbbbbbb.......
......bbbbbb.................bbbbb........
"""
    strips = rect(0,25,44,2,WHITE) + rect(0,27,44,9,INK)
    strips += glow('rush',''.join(rect(x,25,5,2,RED)+rect(x+3,31,5,1,BLUE) for x in range(0,60,10)))
    return strips + sprite(0,13,body,dict(w=WHITE,y=GOLD,r='#ff542c',b=INK,d='#bb1759',g='#7774a0',a='#ff8e22',c=ICE))


def wind():
    hills = path('M0 22H8V23H14V24H21V25H24V24H31V22H35V21H39V20H44V36H0Z',BLUE)
    hills += path('M0 24H6V25H13V26H21V27H28V26H34V25H39V24H44V36H0Z','#222264')
    hills += path('M0 32H5V31H10V30H22V29H31V28H35V27H44V36H0Z',INK)
    for x,y,k in [(7,20,.50),(36,18,.55),(21,14,1)]:
        rotor = ''.join(group(f'rotate({a})',path('M0 0L-1 -4V-8L0 -13L1 -4Z',WHITE)) for a in (0,120,240))
        turbine = path('M-1 0H1L2 13H-2Z',LILAC)+rect(-1,1,1,12,WHITE)
        hills += group(f'translate({x} {y}) scale({k})',turbine+glow('turn',rotor)+rect(-1,-1,2,2,GOLD))
    return hills


def cargo():
    ship = rect(0,27,44,10,'#202566')
    for i in range(12):
        ship += rect((i*7)%41,28+(i*3)%7,3,1,ICE if i%2 else BLUE)
    hull = path('M3 21H41V23H39V25H37V27H34V28H7V26H5V23H3Z',INK)
    hull += rect(7,26,28,1,RED)+rect(6,12,6,9,WHITE)+rect(5,10,8,4,LILAC)
    hull += rect(6,11,6,2,INK)+rect(8,7,2,3,RED)+rect(11,5,1,5,WHITE)
    for x,y,c in [(13,16,RED),(21,16,GOLD),(29,16,'#8359fc'),(13,11,ICE),(21,11,RED),(21,6,GOLD),(29,11,ICE)]:
        hull += rect(x,y,7,4,c)+''.join(rect(x+i,y+1,1,3,'#442569') for i in (1,3,5))
    return ship + glow('bob',hull)


def luxury():
    art = """
...............wwwwwwwwwwww............
.............waaccccccccaaaw...........
...........waaccccbbcbbbbbaaw..........
..........waacccccbbcbbbbbbaaw.........
.........waaccccccbbcbbbbbbbaaw........
.....wwwwaaaaaaaaaaaaaaaaaaaaaawwww....
..wwwaaaaaaadddddddaaaaaaaaaaaaaaaaw...
.wwwaaaaaaaaaaaaaaaaaaaaaaaaaaaaaarrw..
.wwcaaabbbbaaaaaaaadddddaaaabbbbaaaaw..
.bccabbggggbbaddddddddddddbbggggbbddb..
.bbbbbbgyygbbbbbbbbbbbbbbbbbgyygbbbbb..
......bgwwgb...............bgwwgb......
......bbggbb...............bbggbb......
.......bbbb.................bbbb.......
"""
    car = sprite(2,13,art,dict(w=WHITE,a='#a8a9ec',c=ICE,b=INK,d=BLUE,r=RED,g='#777ac0',y=GOLD))
    return rect(0,26,44,9,INK)+car+glow('flash',path('M1 21H6V23H1V24H0V20H1Z',ICE)+rect(3,29,15,1,BLUE))


def desktop():
    pc = rect(5,5,34,22,INK)+rect(6,4,32,22,LILAC)+rect(7,5,30,18,'#1d1d60')
    pc += rect(7,17,30,6,'#e45b97') + rect(7,15,30,2,'#aa529f')
    pc += rect(24,11,7,8,GOLD) + rect(23,13,9,4,GOLD) + rect(26,10,3,2,GOLD)
    pc += path('M7 17H10V15H13V13H16V11H18V13H20V15H22V17H25V19H29V17H32V15H35V14H37V23H7Z',BLUE)
    pc += path('M7 21H13V20H17V19H23V20H27V21H30V19H34V18H37V23H7Z','#262258')
    pc += rect(20,27,4,2,BLUE)+rect(16,29,12,1,LILAC)+rect(1,30,42,4,INK)
    pc += glow('flash',rect(11,8,3,1,WHITE)+rect(12,7,1,3,WHITE)+rect(32,8,1,1,ICE)+rect(21,24,2,1,ICE))
    pc += sprite(30,17,"""
.b.....b.
.bb...bb.
.bbbbbbb.
.bbybbyb.
..bbbbb..
...bbb...
..bbbbb..
..bbbbb..
.bbbbbbb.
.bbbbbbb.
.bbbbbbb.
.bbbbbbbb
bbbbbbbbb
""",dict(b=INK,y=GOLD))
    return pc


WORK = [
    ('guardcart', 'GuardCart', 'Block overspending', 'TypeScript  /  PayPal', ICE, '#5431b3', shop),
    ('silverstone', 'Silverstone', 'Test a tyre wear theory', 'Python  /  FastF1', '#ff997f', '#c44076', race),
    ('turbine', 'Blade pitch', 'Predict turbine angles', 'Python  /  XGBoost', '#92e6ff', '#f37785', wind),
    ('supply', 'Supply chain', 'Forecast weekly orders', 'SARIMA  /  Dash', GOLD, '#8d45bd', cargo),
    ('concierge', 'Concierge', 'Build a car on budget', 'LangGraph  /  FastAPI', LILAC, '#5355c8', luxury),
    ('portfolio', 'Portfolio', 'Explore the site in EN / DE', 'Astro  /  GSAP', ICE, '#307ec2', desktop),
]

CSS = """
@media (prefers-reduced-motion:no-preference) {
 @keyframes bob { 50% { transform:translateY(-1.4px) } }
 @keyframes turn { to { transform:rotate(360deg) } }
 @keyframes rush { to { transform:translateX(-10px) } }
 @keyframes flash { 50% { opacity:.28 } }
 .bob { animation:bob 3.4s ease-in-out infinite }
 .turn { animation:turn 10s linear infinite }
 .rush { animation:rush .9s linear infinite }
 .flash { animation:flash 2s ease-in-out infinite }
}
"""


def tile(slug, title, goal, tech, accent, sky, draw):
    frame = rect(1,1,638,202,'#433875',16)+rect(3,3,634,198,'#101034',14)
    scene = rect(0,0,44,35,'url(#sky)')+stars(slug)+draw()
    frame += f'<svg x="16" y="15" width="220" height="175" viewBox="0 0 44 35" shape-rendering="crispEdges">{scene}</svg>'
    frame += label(264,74,title,48,WHITE,800,-.045)
    frame += label(266,120,goal,28,'#ddddff',550,-.02)
    frame += label(266,165,tech,24,accent,700,.015)
    frame += path('M580 34H610V64H604V46H598V52H592V58H586V64H580V58H586V52H592V46H598V40H580Z',accent)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="640" height="204" viewBox="0 0 640 204">
<title>{title} | {goal}</title>
<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#101036"/><stop offset=".68" stop-color="{sky}"/><stop offset="1" stop-color="#191441"/></linearGradient></defs>
<style>{CSS}</style>{frame}</svg>
"""
    (ROOT/'assets'/f'play-{slug}.svg').write_text(svg, encoding='utf-8')


if __name__ == '__main__':
    for item in WORK:
        tile(*item)
