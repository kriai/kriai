"""Kinetic ink drawings for the profile. All coordinates are local to each SVG."""

from math import cos, exp, pi, sin
from random import Random

INK = "#191a19"
PAPER = "#f6f5ef"
RED = "#f44623"
MUTED = "#585955"
RULE = "#cfcec7"


def thread(d, width=2.6, color=RED, pulse=RED):
    """The line that links every panel. A pulse runs along it in page order."""
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"/>'
            f'<path class="run" d="{d}" pathLength="100" fill="none" stroke="{pulse}" '
            f'stroke-width="{width+5:.1f}" stroke-dasharray="4 300" stroke-dashoffset="5"/>')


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
    <path d="M288 35V183" stroke="{RED}" stroke-dasharray="2 4"/>
    <g transform="translate(288 35)">
      <circle r="17" class="orbit" fill="none" stroke="{RED}"/>
      <circle r="8" fill="{RED}"/>
    </g>
    {thread(crest)}
    <path d="M0 174H140L102 205H0Z" fill="{PAPER}"/>
    <path d="M0 173H144L117 185H0Z" fill="{INK}"/>
    {figure(78,174,56,coat=True)}"""


def kite():
    # Each step is a column. The red marker uses the same path as the curve.
    stairs = []
    for i in range(9):
        x, y = 62 + 32*i, 170 - 12*i
        stairs.append(f"""
        <g transform="translate({x} {y})" stroke="{INK}" stroke-width="1.3">
          <path d="M0 0l34-16h26L26 0Z" fill="{PAPER}"/>
          <path d="M0 0h26V{190-y}H0Z" fill="{INK}"/>
          <path d="M26 0l34-16V{174-y}L26 {190-y}Z" fill="{PAPER}"/>
          <path d="M26 0l34-16V{174-y}L26 {190-y}Z" fill="url(#hatch)"/>
        </g>""")
    curve = "M70 141Q205 134 307 22"
    return f"""
    <path d="M35 190H435M56 144L319 16" stroke="{MUTED}" stroke-dasharray="3 5"/>
    <g stroke-linejoin="round">{''.join(stairs)}</g>
    {thread("M0 140.5C30 140.5 45 142 70 141Q205 134 307 22C320 8 345 11 480 11")}
    <g stroke="{RED}" fill="none">
      <path class="returns" d="{curve}" pathLength="100" stroke-width="21"
            stroke-linecap="round" stroke-dasharray=".01 110" stroke-dashoffset="-53"/>
    </g>
    {figure(348,68,48,-1)}"""


def evidence():
    pages = []
    for i in range(4):
        x = 137+i*30
        pages.append(f'<path d="M{x} 76l91-46v105l-91 45Z" fill="{PAPER}" stroke="{INK}" stroke-width="1.7"/>')
    lines = ''.join(f'M239 {79+i*8}l{w} {-w/2}' for i,w in enumerate([40,66,65,60,68,52,64,64,44,62,38]))
    return f"""
    <path d="M43 181H441" stroke="#aeada7"/>
    <path d="M137 181L312 160 410 181Z" fill="url(#hatch)"/>
    {thread("M0 11H262C300 11 306 32 306 62")}
    {''.join(pages)}
    <path d="{lines}" stroke="{INK}" stroke-width="2.4" fill="none"/>
    {thread("M239 119L320 78C362 57 402 118 480 118")}
    <g class="proof">
      <circle cx="305" cy="94" r="46" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>
      <path d="M270 86l55-28m-58 66 78-39m-64 50 58-29" stroke="{INK}" stroke-width="2.5"/>
      <path d="M263 100l74-37 6 14-75 37Z" fill="{RED}"/>
      <path d="M337 127l42 44" stroke="{INK}" stroke-width="7"/>
    </g>
    {figure(101,181,57)}"""


def trove():
    frames = []
    for i in range(30):
        a = i*12
        frames.append(f'<rect x="26" y="-39" width="66" height="87" rx="2" '
                      f'transform="rotate({a})" fill="{PAPER}" stroke="{INK}" stroke-width="1.5"/>')
    return f"""
    <path d="M52 184H430M258 13V187" stroke="{INK}" stroke-width=".8" stroke-dasharray="3 5"/>
    {thread("M0 118C70 118 110 92 180 100S360 106 480 106")}
    <g transform="translate(257 103) scale(.88)">
      <g class="index">{''.join(frames)}</g>
      <circle r="29" fill="{INK}"/>
      <g class="bookmark">
        <path d="M38-41h67v88H38Z" fill="{RED}"/>
        <path d="M74-41h17v34l-8.5-7L74-7Z" fill="{PAPER}"/>
      </g>
    </g>
    {figure(134,184,50,walking=True)}"""


def capture():
    texture = ''.join(f'M144 {65+i*5}c57 26 105-71 168-32' for i in range(3))
    rows = ''.join(f'M144 {90+i*6}c57 26 105-71 168-32' for i in range(12))
    return f"""
    <path d="M138 53C204 96 262-19 329 28V162C260 117 200 231 138 187Z" fill="{INK}"/>
    <path d="M132 48C198 91 256-24 323 23V157C254 112 194 226 132 182Z" stroke="{INK}" stroke-width="1.6" fill="{PAPER}"/>
    <path d="{texture} {rows}" fill="none" stroke="{INK}" stroke-width="1.5"/>
    <path d="M104 86V58h28M330 35h30v28M104 146v30h28m198-14h30v-30" stroke="{INK}" stroke-width="2.5" fill="none"/>
    {thread("M0 106C60 106 104 107.700 144 126c57 26 105-71 168-32C345 114 400 108 480 108")}
    <clipPath id="sheet"><path d="M132 48C198 91 256-24 323 23V157C254 112 194 226 132 182Z"/></clipPath>
    <g clip-path="url(#sheet)">
      <path class="scan" d="M125 107H330V119H125Z" fill="{INK}" opacity=".16"/>
    </g>
    <g class="scan">
      <path d="M90 108H372" stroke="{INK}" stroke-width="2.5"/>
      <path d="M90 102l8 6-8 6ZM372 102l-8 6 8 6Z" fill="{INK}"/>
    </g>
    {figure(410,173,48,-1,walking=True)}"""


def tasks(left=0):
    def cube(x, y, active=False):
        color = RED if active else INK
        return f"""
        <g transform="translate({x} {y})" stroke="{color}" stroke-width="1.5" stroke-linejoin="round">
          <path d="M0-16L32 0 0 16-32 0Z" fill="{'#ff7f58' if active else PAPER}"/>
          <path d="M-32 0L0 16V48L-32 32Z" fill="{color}"/>
          <path d="M32 0L0 16V48L32 32Z" fill="{PAPER}"/>
          <path d="M32 0L0 16V48L32 32Z" fill="{color if active else 'url(#hatch)'}" opacity="{.65 if active else 1}"/>
        </g>"""
    cells = [(i+j, 240+32*(i-j), 70+16*(i+j)) for i in range(3) for j in range(3)]
    base = ''.join(cube(x,y) for _,x,y in sorted(cells))
    return f"""
    <path d="M72 138l168-84 168 84M85 105l155 77 155-77" stroke="#acaca8" fill="none" stroke-dasharray="3 4"/>
    {thread(f"M{left} 108H0C80 108 110 78 180 90S380 118 480 118")}
    {base}
    <path d="M208 36v63m64-63v63" fill="none" stroke="{RED}" stroke-dasharray="3 4"/>
    <g class="stack">{cube(240,34,True)}</g>
    {figure(305,102,58,-1,coat=True)}"""


def workflow():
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
        strands.append(f'<polyline class="give" style="transform-origin:0 {y:.1f}px" points="{pts}"/>')
    line = (f'M0 134C60 134 110 116 178 116C226 60 262 96 268 140S292 {ground} 330 {ground}H640'
            f'C660 {ground} 656 202.6 676 202.6H960')
    return f"""
    <defs>{HATCH}</defs>
    <path d="M36 {ground}H924" stroke="{MUTED}" stroke-dasharray="3 5" opacity=".7"/>
    <g class="knot" fill="none" stroke="{INK}" stroke-width="1.25">{''.join(loops)}</g>
    {figure(62,ground,52)}
    {thread(line)}
    <circle cx="178" cy="116" r="9" fill="{RED}"/>
    <g stroke="{INK}" stroke-width="1.7" stroke-linejoin="round">
      <path d="M388 48l14-14H586V174L572 188Z" fill="{INK}"/>
      <rect x="388" y="48" width="184" height="140" fill="{PAPER}"/>
      <path d="M388 70H572"/>
      <path d="M400 59h.1m9 0h.1m9 0h.1" stroke-width="5" stroke-linecap="round"/>
      <rect x="402" y="84" width="54" height="90" fill="url(#hatch)"/>
      <path d="M470 90h88M470 102h88M470 114h60" stroke-width="2.4"/>
    </g>
    <rect x="470" y="138" width="70" height="32" rx="4" fill="{RED}"/>
    <circle class="ring" cx="504" cy="154" r="30" fill="none" stroke="{RED}" stroke-width="2"/>
    <path class="cursor" d="M512 152v31l8-7 6 13 7-3-6-13h11Z" fill="{INK}" stroke="{PAPER}" stroke-width="2"/>
    <g fill="none" stroke="{INK}" stroke-width="1.5">{''.join(strands)}</g>
    <path d="M676 90V{ground}M924 90V{ground}" stroke="{INK}" stroke-width="5"/>
    <circle class="weight" cx="800" cy="121" r="34" fill="{INK}"/>
    {figure(646,ground,52)}"""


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
