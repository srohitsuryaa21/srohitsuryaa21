"""Render an editorial lap chart from the public Silverstone project, in milliseconds."""
from studio import ROOT, dot, label, line, path

SOURCE = ('https://github.com/srohitsuryaa21/SOC-Silverstone-2026/blob/'
          '4e3d885d308c31fd28aac0c7fdce7c39634e6eff/data/processed/stint_laps.csv')

# Race, first stint on mediums. Omit the standing start. Columns are lap, LEC, HAM.
TIMES = [
    (2, 93916, 94226),
    (3, 93995, 94050),
    (4, 93737, 93943),
    (5, 94320, 94755),
    (6, 94069, 94672),
    (7, 94660, 94735),
    (8, 94342, 94651),
    (9, 94452, 95009),
    (10, 94302, 94986),
    (11, 94614, 95741),
    (12, 94346, 94641),
    (13, 94460, 94778),
    (14, 94149, 94431),
    (15, 93964, 94761),
    (16, 94403, 95372),
    (17, 94238, 95107),
    (18, 94567, 94887),
    (19, 94660, 94606),
    (20, 94330, 94395),
    (21, 94291, 94801),
]


def coords(lap, ms):
    return round(94 + (lap-2)*56), round(338 - (ms-94000)*.121, 2)


def series(column):
    return 'M' + 'L'.join(f'{x} {y}' for x, y in
                          (coords(row[0], row[column]) for row in TIMES))


def render(dark):
    ink, grey, rule, accent, blue = (
        ('#f1f0e9','#a9b3be','#303740','#ff7859','#afbdd5') if dark else
        ('#1c2025','#555f6b','#dce0e4','#d73816','#526987')
    )
    chart = label(7,44,'Silverstone 2026',41,ink,770,-.05)
    for left, name, col in [(755,'Leclerc',accent),(969,'Hamilton',blue)]:
        chart += line(f'M{left} 34h39',col,5)
        chart += label(left+51,42,name,25,ink,630,-.015)
    for second in [94, 95, 96]:
        _, y = coords(2,second * 1000)
        chart += label(8,y+8,str(second)+'s',24,grey,540)
        chart += line(f'M86 {y}H1174',rule,1.5)
    for lap in range(2,22):
        x, _ = coords(lap,0)
        chart += line(f'M{x} 397v6',grey,1.5)
        if lap in (2,5,8,11,14,17,19,21):
            chart += label(x-13 if lap>9 else x-7,438,str(lap),24,accent if lap==19 else grey,740 if lap==19 else 550)
    chart += label(8,438,'Lap',24,grey,600)
    # The shaded area is the gap between observations. Never smooth across laps.
    pair = series(1)+'L'+'L'.join(f'{x} {y}' for x,y in (coords(r[0],r[2]) for r in reversed(TIMES)))+'Z'
    traces = f'<g opacity=".09">{path(pair,accent)}</g>'
    for index, color in [(2,blue),(1,accent)]:
        traces += line(series(index),color,4.5)
        traces += ''.join(dot(*coords(r[0],r[index]),5,color) for r in TIMES)
    x,y = coords(19,94606)
    focus = f'<path d="M{x} {y-20}V164" stroke="{grey}" stroke-dasharray="4 6" stroke-width="2"/>'
    focus += f'<circle cx="{x}" cy="{y+3}" r="18" fill="none" stroke="{accent}" stroke-width="2.5"/>'
    focus += label(x-46,142,'0.054s',31,ink,760,-.04)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1190 462" width="1190" height="462">
<title>Silverstone 2026. Leclerc set the faster time on 19 of 20 laps.</title>
<desc>Both Ferrari drivers used medium tyres. Hamilton was quicker only on lap 19, by 54 milliseconds. Lower is faster.</desc>
<style>
@media (prefers-reduced-motion:no-preference) {{
 @keyframes reveal {{from {{transform:scaleX(0)}} to {{transform:scaleX(1)}}}}
 @keyframes appear {{from {{opacity:0}} to {{opacity:1}}}}
 #sweep {{animation:reveal 2.6s cubic-bezier(.22,.52,.39,1) both}}
 #focus {{animation:appear .5s 2.25s both}}
}}
</style>
<defs><clipPath id="window"><rect id="sweep" width="1190" height="462"/></clipPath></defs>
{chart}
<g clip-path="url(#window)" stroke-linejoin="round" stroke-linecap="round">{traces}</g>
<g id="focus">{focus}</g>
</svg>
"""
    suffix = 'dark' if dark else 'light'
    (ROOT/'assets'/f'laps-{suffix}.svg').write_text(svg,encoding='utf-8')


if __name__ == '__main__':
    assert [r[0] for r in TIMES] == list(range(2,22))
    assert [(lap,lec-ham) for lap,lec,ham in TIMES if ham<lec] == [(19,54)]
    for theme in [True,False]:
        render(theme)
