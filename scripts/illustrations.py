"""Kinetic ink drawings for the profile. All coordinates are local to each SVG."""

from math import cos, exp, pi, sin
from random import Random

from motion import CYCLE, IN, OUT, bounce, lit, react, rider

INK = "#191a19"
PAPER = "#f6f5ef"
RED = "#f44623"
MUTED = "#585955"
RULE = "#cfcec7"


def thread(d, width=2.6, color=RED):
    """The line that links every panel. The block rides along it."""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"/>'


def portrait():
    """A face in profile. The scan lines spill out into the margin as a wave."""
    rng = Random(45)
    # Keep the nose, mouth and chin legible even when animations are disabled.
    profile = """M932 484L927 449Q910 418 896 395C879 367 861 346 833 348
       L790 357C764 361 750 353 750 337Q750 328 753 319
       C758 306 738 308 740 298Q741 292 753 289
       Q729 286 736 274Q744 263 740 254C737 248 709 256 708 244
       C706 237 736 211 747 187Q749 182 743 172
       C737 161 744 126 759 99C781 55 832 28 896 29
       C995 28 1061 81 1062 168C1065 243 1019 275 1037 343
       C1048 386 1126 414 1191 484Z"""
    threads = []
    for i in range(82):
        t = i/81
        y = 38 + 370*t
        end = 510*t-30
        curve = f'M{rng.randrange(883,988)} {y:.1f}C1010 {y:.1f} 1080 {end+115*cos(t*7):.1f} 1240 {end:.1f}'
        threads.append(f'<path d="{curve}" stroke-width="{rng.choice([.75,1,1.5,2])}"/>')
    # Two nested curves inside the silhouette give the surface volume.
    lines = []
    for i in range(106):
        y = -20+i*5
        bend = 95*sin((y-100)/110)
        lines.append(f'M684 {y}C817 {y+25} 862 {y+bend:.1f} 1042 {y:.1f}S1160 {y-10} 1220 {y+30}')
    return f"""
    <defs>
      <clipPath id="profile"><path d="{profile}"/></clipPath>
      <linearGradient id="engraving">
        <stop stop-color="#fff" stop-opacity=".05"/>
        <stop offset=".42" stop-color="#fff" stop-opacity=".3"/>
        <stop offset="1" stop-color="#fff"/>
      </linearGradient>
      <linearGradient id="ink" x1="0" x2="1">
        <stop stop-color="{INK}"/><stop offset=".45" stop-color="{INK}"/>
        <stop offset="1" stop-color="{INK}" stop-opacity="0"/>
      </linearGradient>
    </defs>
    <g fill="none" stroke="{INK}" stroke-width="1" opacity=".35">
      <circle cx="879" cy="211" r="220"/>
      <path d="M760 183H1089" stroke-dasharray="2 6"/>
      <path d="M1064 391h16m-8-8v16"/>
    </g>
    <g class="wake" fill="none" stroke="{INK}" opacity=".82">{''.join(threads)}</g>
    <g clip-path="url(#profile)">
      <rect x="682" width="520" height="505" fill="url(#ink)"/>
      <path d="{''.join(lines)}" fill="none" stroke="url(#engraving)" stroke-width="2.6"/>
      <path class="current" d="{''.join(lines[::4])}" fill="none" stroke="{PAPER}" stroke-width="1.8"
            stroke-dasharray="25 445" opacity=".65"/>
    </g>"""


def figure(x, y, height=44, facing=1, walking=False, coat=False):
    """Small, backlit human silhouette anchored at the feet."""
    legs = ('M-9-44L7-43 18-23 8-5 0-5 7-22-1-31-8-16-22-3-27-7-16-24Z'
            'M-28-8l9 5 1 3h-12ZM0-6l7 1 6 5H-2Z' if walking else
            'M-9-47H9L7-4H0L-2-32-5-3H-12ZM-12-5h7l4 5h-12ZM0-6h7l7 6H0Z')
    jacket = ('<path d="M-12 -68Q-12 -55 -20 -27L13 -29 8 -70Z"/>'
              '<circle cx="-8" cy="-96" r="6"/>') if coat else ''
    return f"""
    <g transform="translate({x} {y}) scale({height*facing/100} {height/100})" fill="{INK}">
      <path d="M-5 -83Q-13 -97 -3 -100Q7 -102 8 -95L10 -90H8Q9 -84 3 -84L4 -80
               Q11 -77 11 -68L13 -51 10 -44 8 -61 10 -40Q2 -36 -11 -41L-10 -58
               L-13 -49 -10 -44 -12 -41Q-19 -46 -17 -54L-14 -72Q-13 -78 -5 -80Z"/>
      <path d="{legs}"/>{jacket}
      <path d="M-5 -5L-76 0 -18 1 10 0Z" opacity=".27"/>
    </g>"""


def ring(name, x, y, at, radius):
    """A ripple where the block lands."""
    circle = f'<circle cx="{x}" cy="{y}" r="{radius}" fill="none" stroke="{RED}" stroke-width="1.6"/>'
    return react(name, [(0, "transform:scale(.4);opacity:0"), (at, "transform:scale(.4);opacity:0"),
                        (at+.05, "transform:scale(.5);opacity:1"), (at+.8, "transform:scale(2.2);opacity:0"),
                        (CYCLE, "transform:scale(2.2);opacity:0")], circle, (x, y), "ease-out", "opacity:0")


def signal():
    # Delayed traces resolve to one crest under the red marker.
    traces = []
    for i in range(29):
        t = i/28
        pts = []
        for x in range(9, 512, 4):
            u = (x-288-50*t)/44
            y = (135 + 41*t + 8*sin(x/24-3*t)
                 - (96-39*t)*exp(-u*u) - 36*exp(-((u+2.3)**2))
                 - 40*exp(-((u-2.6)**2)))
            pts.append(f'{x},{y:.1f}')
        if not i:
            crest = f"M0 {pts[0].split(',')[1]}L" + " ".join(pts)
        traces.append(f'<polyline class="strand" style="animation-delay:-{i*.12:.2f}s" '
                      f'points="{" ".join(pts)}" opacity="{1-.55*t:.2f}"/>')
    return f"""
    <defs><linearGradient id="fade"><stop stop-color="{PAPER}"/>
      <stop offset=".21" stop-color="{INK}"/><stop offset="1" stop-color="{INK}"/></linearGradient></defs>
    <g stroke="url(#fade)" fill="none" stroke-width="1.25">{''.join(traces)}</g>
    {lit("drop", 1.3, f'<path d="M288 35V183" stroke="{RED}" stroke-dasharray="2 4"/>')}
    {thread(crest)}
    {ring("peak", 288, 29, 1.75, 15)}
    {rider("ride", crest, [(0,IN),(1.3,288),(2,288),(3.1,OUT)], 13, [(1.35,1.8,17,360)], park=288)}
    <path d="M0 174H140L102 205H0Z" fill="{PAPER}"/>
    <path d="M0 173H144L117 185H0Z" fill="{INK}"/>
    {bounce("cheer", .35, figure(78,174,56,coat=True))}"""


def kite():
    # Each step is a column. The red marker uses the same path as the curve.
    stairs = []
    for i in range(9):
        x, y = 62 + 32*i, 170 - 12*i
        stairs.append(f"""
        <g transform="translate({x} {y})" stroke="{INK}" stroke-width="1.3">
          <path d="M0 0l34-16h26L26 0Z" fill="{PAPER}"/>
          <path d="M0 0h26V{190-y}H0Z" fill="{INK}"/>
          {lit(f"step{i}", .45+.15*i, f'<path d="M0 0h26V{190-y}H0Z" fill="{RED}"/>', .5, "opacity:0")}
          <path d="M26 0l34-16V{174-y}L26 {190-y}Z" fill="{PAPER}"/>
          <path d="M26 0l34-16V{174-y}L26 {190-y}Z" fill="url(#hatch)"/>
        </g>""")
    # What the price assumes, less what growth has delivered.
    rungs = []
    for i in range(1, 10):
        t = i/10
        x = 70*(1-t)**2 + 410*t*(1-t) + 307*t*t
        y = 141*(1-t)**2 + 268*t*(1-t) + 22*t*t
        rungs.append(f"M{x:.1f} {y:.1f}V{144-(x-56)*128/263:.1f}")
    gap = (f'<path d="M70 141Q205 134 307 22L70 137Z" fill="{RED}" opacity=".2"/>'
           f'<path d="{"".join(rungs)}" stroke="{RED}" stroke-width="2"/>')
    curve = "M0 140.5C30 140.5 45 142 70 141Q205 134 307 22C320 8 345 11 480 11"
    return f"""
    <path d="M35 190H435" stroke="{MUTED}" stroke-dasharray="3 5"/>
    {lit("gap", 1.5, gap, 5)}
    <path d="M56 144L319 16" stroke="{INK}" stroke-width="1.6" stroke-dasharray="5 4"/>
    <text transform="translate(140 91) rotate(-26)" font-size="15" fill="{MUTED}">priced in</text>
    <g stroke-linejoin="round">{''.join(stairs)}</g>
    {thread(curve)}
    {rider("ride", curve, [(0,IN),(1.7,300),(2.6,OUT)], 18, [(.5,.95,16,90),(1,1.5,16,90)], sit=False, park=205)}
    {bounce("cheer", 1.85, figure(348,68,48,-1))}"""


def evidence():
    pages = []
    for i in range(4):
        x = 137+i*30
        sheet = f'<path d="M{x} 76l91-46v105l-91 45Z" fill="%s" stroke="{INK}" stroke-width="1.7"/>'
        page = sheet % PAPER
        if i == 1:
            flat, up = "transform:none", "transform:translateY(-13px)"
            page = react("flag", [(0,flat),(1.75,flat),(1.95,"transform:translateY(-17px)"),(2.1,up),(6.5,up),(7.2,flat),(CYCLE,flat)],
                         page + lit("outdated", 1.75, sheet % RED, 4.2), still=up, late=False)
        pages.append(page)
    lines = ''.join(f'M239 {79+i*8}l{w} {-w/2}' for i,w in enumerate([40,66,65,60,68,52,64,64,44,62,38]))
    into = "M0 11H262C300 11 306 32 306 62"
    out = "M239 119L320 78C362 57 402 118 480 118"
    shift = "transform:translate(-34px,12px)"
    return f"""
    <path d="M43 181H441" stroke="#aeada7"/>
    <path d="M137 181L312 160 410 181Z" fill="url(#hatch)"/>
    {thread(into)}
    {rider("ride", into, [(0,IN),(.9,306)], 18, sit=False)}
    {''.join(pages)}
    <path d="{lines}" stroke="{INK}" stroke-width="2.4" fill="none"/>
    {thread(out)}
    {react("find", [(0,shift),(.8,shift),(1.25,"transform:none"),(CYCLE-1.2,"transform:none"),(CYCLE,shift)], f'''
      <circle cx="305" cy="94" r="46" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>
      <path d="M270 86l55-28m-58 66 78-39m-64 50 58-29" stroke="{INK}" stroke-width="2.5"/>
      <path d="M263 100l74-37 6 14-75 37Z" fill="{INK}"/>
      {lit("match", 1.25, f'<path d="M263 100l74-37 6 14-75 37Z" fill="{RED}"/>', 4)}
      <path d="M337 127l42 44" stroke="{INK}" stroke-width="7"/>''')}
    {rider("leave", out, [(1.6,345),(2.6,OUT)], 18, sit=False)}
    {bounce("cheer", 1.35, figure(101,181,57))}"""


def trove():
    frames = []
    for i in range(30):
        a = i*12
        frames.append(f'<rect x="26" y="-39" width="66" height="87" rx="2" '
                      f'transform="rotate({a})" fill="{PAPER}" stroke="{INK}" stroke-width="1.5"/>')
    line = "M0 118C70 118 110 92 180 100S360 106 480 106"
    away = "transform:translateX(-90px) scale(.5)"
    sucked = "transform:translate(166px,38px) scale(.1);opacity:0"
    return f"""
    <path d="M52 184H430M258 13V187" stroke="{INK}" stroke-width=".8" stroke-dasharray="3 5"/>
    {thread(line)}
    {rider("ride", line, [(0,IN),(.9,250),(1.6,250),(2.6,OUT)], sit=False)}
    {react("recall", [(0,"transform:none"),(.45,"transform:none"),(.95,sucked),(8.6,sucked),(8.61,"transform:translateY(6px);opacity:0"),(9.1,"transform:none;opacity:1"),(CYCLE,"transform:none")], f'''
      <g font-size="17" fill="{MUTED}" font-style="italic"><text x="26" y="52">that long read</text><text x="40" y="74">about tea…?</text></g>''', (90,64), ease="ease-in")}
    <g transform="translate(257 103) scale(.88)">
      {react("sort", [(0,"transform:none"),(.6,"transform:none"),(1.7,"transform:rotate(360deg)"),(CYCLE,"transform:rotate(360deg)")], ''.join(frames))}
      <circle r="24" fill="{PAPER}" stroke="{INK}" stroke-width="1.5"/><circle r="6" fill="{INK}"/>
      {react("pull", [(0,away+";opacity:0"),(1.1,away+";opacity:0"),(1.2,away+";opacity:1"),(1.6,"transform:translateX(8px)"),(1.75,"transform:none;opacity:1"),(7.5,"transform:none;opacity:1"),(8.3,away+";opacity:0"),(CYCLE,away+";opacity:0")], f'''
        <path d="M72-46h72v94H72Z" fill="{RED}"/>
        <path d="M120-46h14v30l-7-6-7 6Z" fill="{PAPER}"/>
        <path d="M82-32h26M82-20h26M82-4h52M82 8h52M82 20h52M82 32h32" stroke="{PAPER}" stroke-width="3"/>''', (108,0))}
    </g>
    {bounce("cheer", 1.5, figure(134,184,50,walking=True))}"""


def capture():
    """A page far taller than its browser window. The block redacts one line."""
    line = "M0 106H400C430 106 450 108 480 108"
    corners = '<path d="M160 28V6h22M298 6h22v22M160 166v22h22m116 0h22v-22" stroke="%s" stroke-width="2.6" fill="none"/>'
    tight = "transform:scale(.94)"
    top, bottom = "transform:none", "transform:translateY(104px)"
    page = f"""
      <path d="M180 14H300V180H180Z" fill="{PAPER}" stroke="{INK}" stroke-width="1.7"/>
      <path d="M190 24h34M270 24h20M190 72h60M190 80h48" stroke="{INK}" stroke-width="3"/>
      <rect x="190" y="34" width="100" height="28" fill="url(#hatch)" stroke="{INK}" stroke-width="1.2"/>
      <path d="M190 92h100M190 99h78M190 113h92M190 120h60" stroke="{INK}" stroke-width="2"/>
      <path d="M190 130h46v26h-46ZM244 130h46v26h-46Z" fill="url(#hatch)" stroke="{INK}" stroke-width="1.2"/>
      <path d="M190 165h100M190 172h64" stroke="{INK}" stroke-width="2"/>"""
    window = f"""
      <path d="M170 10H310V84H170Z" fill="none" stroke="{INK}" stroke-width="2.6"/>
      <path d="M170 10H310V23H170Z" fill="{INK}"/>
      <path d="M178 16.5h.1m8 0h.1m8 0h.1" stroke="{PAPER}" stroke-width="4" stroke-linecap="round"/>"""
    return f"""
    <path d="M60 188H420" stroke="{MUTED}" stroke-dasharray="3 5"/>
    <path d="M300 14l7 6V187H187l-7-7H300Z" fill="{INK}"/>
    {page}
    {react("develop", [(0,"transform:none"),(.4,"transform:none"),(1.6,"transform:scaleY(0)"),(8.4,"transform:scaleY(0)"),(9.4,"transform:none"),(CYCLE,"transform:none")],
           f'<rect x="181" y="15" width="118" height="164" fill="{PAPER}" opacity=".68"/>', (240,179), still="transform:scaleY(0)")}
    {react("snap", [(0,"transform:none"),(1.65,"transform:none"),(1.8,tight),(2.05,"transform:none"),(CYCLE,"transform:none")], corners % INK + lit("focus", 1.7, corners % RED, 3), (240,97))}
    {react("view", [(0,top),(.4,top),(1.6,bottom),(8.4,bottom),(9.4,top),(CYCLE,top)], window, still="transform:translateY(52px)")}
    <path d="M0 106H180M307 106H400C430 106 450 108 480 108" stroke="{RED}" stroke-width="2.6" fill="none"/>
    {react("redact", [(0,"transform:scaleX(0)"),(.85,"transform:scaleX(0)"),(1.6,"transform:none;opacity:1"),(7.4,"transform:none;opacity:1"),(8.2,"transform:none;opacity:0"),(CYCLE,"transform:scaleX(0);opacity:0")],
           f'<rect x="190" y="101" width="100" height="10" fill="{RED}"/>', (190,106), "linear")}
    {rider("ride", line, [(0,IN),(.8,190),(1.65,290),(2.6,OUT)], 20, sit=False, park=360)}
    {bounce("cheer", 2, figure(376,188,52,-1))}"""


def tasks(left=0, size=22):
    """A messy pasted list goes in and tidy tasks come out."""
    line = f"M{left} 108H0C50 108 80 92 125 92S200 104 240 104S380 118 480 118"
    ground = 172
    scrawl = [(102,62,-9,"M0 0q7-6 13 0t13-1 13 2 14-3"), (98,84,7,"M0 0q6 5 12 0t12 1 11-2 9 2"),
              (104,104,-5,"M0 0q8-5 14 1t14-2 13 1 9-2"), (100,126,10,"M0 0q6-5 11 0t12 0 9-1")]
    notes = "".join(f'<path d="{d}" transform="translate({x} {y}) rotate({a})"/>' for x, y, a, d in scrawl)
    tiles = []
    for i, y in enumerate((26, 74, 122)):
        at = 1.15 + .28*i
        sx, sy, a, _ = scrawl[i]
        start = f"transform:translate({sx-272}px,{sy-y-16}px) rotate({a}deg) scale(.45);opacity:0"
        width = (58, 44, 52)[i]
        done = lit(f"done{i}", at+.25, f'<rect x="281" y="{y+10}" width="16" height="16" rx="2" fill="{RED}"/><path d="M285 {y+18}l3 4 6-8" fill="none" stroke="{PAPER}" stroke-width="2.2"/>', 5)
        card = f"""
          <path d="M272 {y}h112l7 7v36H279l-7-7Z" fill="{INK}"/>
          <path d="M272 {y}h112v36H272Z" fill="{PAPER}" stroke="{INK}" stroke-width="1.7"/>
          <path d="M306 {y+14}h{width}M306 {y+23}h{width*.6:.0f}" stroke="{INK}" stroke-width="2.6"/>
          <rect x="282" y="{y+11}" width="14" height="14" rx="2" fill="{PAPER}" stroke="{INK}" stroke-width="1.7"/>
          {done}"""
        tiles.append(react(f"task{i}", [(0,start),(at-.4,start),(at-.32,start.replace("opacity:0","opacity:1")),
                                        (at,"transform:translateY(-6px)"),(at+.12,"transform:translateY(3px)"),
                                        (at+.24,"transform:none;opacity:1"),(8.6,"transform:none;opacity:1"),
                                        (9.1,"transform:translateX(24px);opacity:0"),(CYCLE,start)], card, (272,y+16)))
    sheet = f"""
      <g transform="rotate(-6 125 92)">
        <path d="M92 40l66-3 5 8-2 48 4 54-70 3-4-9 3-50Z" fill="{INK}"/>
        <path d="M88 36l64-3 7 9-3 47 4 53-70 4-3-8 4-49Z" fill="{PAPER}" stroke="{INK}" stroke-width="1.7" stroke-linejoin="round"/>
        <g fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round">{notes}</g>
      </g>"""
    slots = "".join(f'<path d="M272 {y}h112v36H272Z" fill="none" stroke="{MUTED}" stroke-dasharray="3 4"/>' for y in (26,74,122))
    return f"""
    <path d="M60 {ground}H420" stroke="{MUTED}" stroke-dasharray="3 5"/>
    {thread(line)}
    {rider("ride", line, [(0,IN),(.75,125),(1.1,125),(1.6,232),(2.6,OUT)], size, [(1.15,1.55,14,180)])}
    {react("shake", [(0,"transform:none"),(.7,"transform:none"),(.8,"transform:rotate(-5deg)"),(.95,"transform:rotate(4deg)"),(1.1,"transform:rotate(-2deg)"),(1.3,"transform:none"),(CYCLE,"transform:none")], sheet, (125,150))}
    {slots}
    {"".join(tiles)}
    {bounce("cheer", 1.4, figure(216,ground,54,coat=True))}"""


def workflow(size=26):
    """One red thread runs from a tangle, past a prototype, to a load test."""
    ground = 208
    loops = []
    for k in range(9):
        pts = []
        for i in range(241):
            t = 2*pi*i/240
            r = (36+k*4.2)*(1 + .3*sin(5*t+k) + .16*cos(8*t-k*1.7))
            pts.append(f'{178+.98*r*cos(2*t+k*.45):.1f},{116+.82*r*sin(3*t+k*.3):.1f}')
        loops.append(f'<polyline points="{" ".join(pts)}"/>')
    # The top strand sags most and the bottom one stays straight.
    strands = []
    for i in range(17):
        y = 96+i*6.6
        sag = 60*(1-i/16)**1.25
        pts = ' '.join(f'{x},{y+sag*exp(-((x-800)/46)**2):.1f}' for x in range(676, 925, 4))
        strands.append(f'<polyline class="go give" style="transform-origin:0 {y:.1f}px" points="{pts}"/>')
    line = (f'M0 134C60 134 110 116 178 116C226 60 262 96 268 140S292 {ground} 330 {ground}H640'
            f'C660 {ground} 656 202.6 676 202.6H960')
    off = "transform:translate(34px,24px)"
    return f"""
    <defs>{HATCH}</defs>
    <path d="M36 {ground}H924" stroke="{MUTED}" stroke-dasharray="3 5" opacity=".7"/>
    {react("untangle", [(0,"transform:none"),(.8,"transform:none"),(2,"transform:rotate(150deg)"),(CYCLE,"transform:rotate(360deg)")],
           f'<g fill="none" stroke="{INK}" stroke-width="1.25">{"".join(loops)}</g>', (178,116))}
    {bounce("cheer", .35, figure(62,ground,52))}
    {thread(line)}
    {rider("ride", line, [(0,IN),(1,178),(1.7,178),(2.7,505)], size, [(1.05,1.65,10,360)], sit=False)}
    <g stroke="{INK}" stroke-width="1.7" stroke-linejoin="round">
      <path d="M388 48l14-14H586V174L572 188Z" fill="{INK}"/>
      <rect x="388" y="48" width="184" height="140" fill="{PAPER}"/>
      <path d="M388 70H572"/>
      <path d="M400 59h.1m9 0h.1m9 0h.1" stroke-width="5" stroke-linecap="round"/>
      <rect x="402" y="84" width="54" height="90" fill="url(#hatch)"/>
      <path d="M470 90h88M470 102h88M470 114h60" stroke-width="2.4"/>
    </g>
    <rect x="470" y="138" width="70" height="32" rx="4" fill="{PAPER}" stroke="{INK}" stroke-width="1.7"/>
    {lit("press", 3.05, f'<rect x="469" y="137" width="72" height="34" rx="4" fill="{RED}"/>', 4)}
    {ring("click", 504, 154, 3.05, 24)}
    {react("point", [(0,off),(2.5,off),(2.95,"transform:none"),(3.05,"transform:translate(-2px,-3px)"),(3.2,"transform:none"),(4,"transform:none"),(4.8,off),(CYCLE,off)],
           f'<path d="M512 152v31l8-7 6 13 7-3-6-13h11Z" fill="{INK}" stroke="{PAPER}" stroke-width="2"/>')}
    <g fill="none" stroke="{INK}" stroke-width="1.5">{''.join(strands)}</g>
    <path d="M676 90V{ground}M924 90V{ground}" stroke="{INK}" stroke-width="5"/>
    <circle class="go weight" cx="800" cy="121" r="34" fill="{INK}"/>
    {rider("go-on", line, [(3.2,505),(4.2,800),(4.7,800),(5.7,OUT)], size, [(4.2,4.65,22,180)])}
    {bounce("startle", 4.5, figure(646,ground,52))}"""


SCENES = {"signal": signal, "kite": kite, "evidence": evidence,
          "trove": trove, "capture": capture, "tasks": tasks}


HATCH = f"""<pattern id="hatch" width="5" height="5" patternUnits="userSpaceOnUse">
        <path d="M-1 1l2-2M0 5l5-5M4 6l2-2" stroke="{INK}" stroke-width="1.1"/>
      </pattern>"""


def plate(kind):
    return f"""
    <defs>
      <clipPath id="art"><path d="M0 0H480V201H0Z"/></clipPath>
      {HATCH}
    </defs>
    <g clip-path="url(#art)">{SCENES[kind]()}</g>"""
