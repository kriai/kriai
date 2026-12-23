"""The red block that rides the thread, and the timing the drawings react to.

Every image runs the same long loop and waits its turn, so one block appears to
travel down the page. The images stay separate, which keeps each card clickable.
Each image keeps its own clock, so one that loads late runs slightly behind.
Between visits a card shows its finished state, then resets just before the
block arrives.

All times are seconds after the block enters the panel, before SPEED is applied.
"""

import re
from bisect import bisect_left
from math import atan2, cos, degrees, hypot, sin

SPEED = 1.3
OVERLAP = .1  # the next panel starts as the block slips out of this one
# How long the block spends in each panel, in page order.
PANELS = {"header": 3.4, "high-signal": 3.1, "kite-dashboard": 2.6, "evidence-intelligence": 2.6,
          "trove": 2.6, "full-page-screenshot": 2.6, "pixeltasks": 2.6, "design-skill": 2,
          "realtone": 2.2, "how-i-work": 5.7, "stats": 2.6, "footer": 3.6}
CYCLE = round(sum(PANELS.values()) - OVERLAP*len(PANELS) + 1.5, 2)
SCENE = 10  # drawings are timed as a 10 second scene, stretched to fill the loop


def clock(panel):
    names = list(PANELS)
    start = .5 + sum(PANELS[n] - OVERLAP for n in names[:names.index(panel)])
    # Starting part-way through the loop shows the finished state while waiting.
    return f"""
    .go {{animation-duration:{CYCLE/SPEED:.2f}s;animation-delay:{(start-CYCLE)/SPEED:.2f}s;animation-iteration-count:infinite;animation-fill-mode:both}}"""


def hold(t):
    """Resets late in a scene move to the end of the loop."""
    return t + CYCLE - SCENE if 6 < t <= SCENE else t


def react(name, frames, markup="", origin=None, ease="ease-in-out", still="", late=True):
    """Animate markup with (seconds, css) frames. Without animation it shows the still css."""
    if late:
        frames = [(hold(t), css) for t, css in frames]
    keys = "".join(f"{t/CYCLE*100:.5g}% {{{css}}}" for t, css in frames)
    style = f"animation-name:{name};animation-timing-function:{ease}"
    if origin:
        style += f";transform-origin:{origin[0]}px {origin[1]}px"
    if still:
        style += f";{still}"
    return f'<style>@keyframes {name} {{{keys}}}</style><g class="go" style="{style}">{markup}</g>'


def lit(name, at, markup, stay=3.2, still=""):
    """Red that switches on when the block arrives, then cools away."""
    return react(name, [(0, "opacity:0"), (at, "opacity:0"), (at+.12, "opacity:1"),
                        (at+stay, "opacity:1"), (at+stay+2, "opacity:0"),
                        (CYCLE, "opacity:0")], markup, still=still, late=False)


def bounce(name, at, markup, height=9):
    """A small jump, used for the people when the block goes past."""
    return react(name, [(0, "transform:none"), (at, "transform:none"),
                        (at+.16, f"transform:translateY(-{height}px)"), (at+.32, "transform:none"),
                        (at+.44, f"transform:translateY(-{height*.35:.1f}px)"), (at+.56, "transform:none"),
                        (CYCLE, "transform:none")], markup)


def sample(d):
    """Points along a path, keyed by distance. Handles absolute M, H, L, C, S and Q."""
    tokens = re.findall(r"[A-Za-z]|-?\d*\.?\d+", d)
    pts, i, cmd, x, y, ctrl = [], 0, "", 0, 0, None
    size = {"M": 2, "L": 2, "H": 1, "C": 6, "S": 4, "Q": 4}
    while i < len(tokens):
        if tokens[i].isalpha():
            cmd, i = tokens[i], i+1
        v = [float(t) for t in tokens[i:i+size[cmd]]]
        i += size[cmd]
        if cmd in "MLH":
            end = (v[0], y if cmd == "H" else v[1])
            curve, ctrl = None, end
            steps = [end]
        else:
            if cmd == "Q":
                a = (x+2/3*(v[0]-x), y+2/3*(v[1]-y))
                b = (v[2]+2/3*(v[0]-v[2]), v[3]+2/3*(v[1]-v[3]))
                end = (v[2], v[3])
            else:
                a = (2*x-ctrl[0], 2*y-ctrl[1]) if cmd == "S" else (v[0], v[1])
                b, end = (v[-4], v[-3]), (v[-2], v[-1])
            steps = []
            for k in range(1, 41):
                t = k/40
                w = ((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3)
                steps.append(tuple(w[0]*p+w[1]*q+w[2]*r+w[3]*s for p, q, r, s in zip((x, y), a, b, end)))
            ctrl = b
        pts += steps
        x, y = end
        if cmd == "M":
            cmd = "L"
    dist = [0]
    for p, q in zip(pts, pts[1:]):
        dist.append(dist[-1] + hypot(q[0]-p[0], q[1]-p[1]))
    return pts, dist


def locate(pts, dist, s):
    """Position and heading at distance s, running straight on past both ends."""
    k = min(max(bisect_left(dist, s), 1), len(pts)-1)
    while dist[k] == dist[k-1]:
        k += 1
    u = (s-dist[k-1])/(dist[k]-dist[k-1])
    (ax, ay), (bx, by) = pts[k-1], pts[k]
    return ax+u*(bx-ax), ay+u*(by-ay), atan2(by-ay, bx-ax)


IN, OUT = "in", "out"


def rider(name, d, route, size=22, hops=(), sit=True, park=None, color="#f44623"):
    """Send the block along path d.

    route: (seconds, place) pairs, where place is an x position, IN or OUT.
    Repeating a place makes it wait. It appears or vanishes at an x-position end.
    hops: (from, to, height, degrees) jumps. park: where it sits without animation.
    """
    pts, dist = sample(d)
    margin = size*1.6

    def along(place):
        if place == IN:
            return -margin
        if place == OUT:
            return dist[-1]+margin
        return dist[min(range(len(pts)), key=lambda i: abs(pts[i][0]-place))]

    # A straight run has few points, so subdivide it before looking up places.
    fine = [0]
    while fine[-1] + 3 < dist[-1]:
        fine.append(fine[-1]+3)
    pts, dist = zip(*[(locate(pts, dist, s)[:2], s) for s in fine + [dist[-1]]])
    stops = [(t, along(p)) for t, p in route]
    last = len(stops)-1

    def progress(t):
        for i in range(last):
            (t0, a), (t1, b) = stops[i], stops[i+1]
            if t <= t1:
                u = (t-t0)/(t1-t0)
                start = i == 0 and route[0][1] == IN or i and stops[i-1][1] != a
                end = i+1 == last and route[-1][1] == OUT or i+1 < last and stops[i+2][1] != b
                if not start and not end:
                    u = u*u*(3-2*u)
                elif not end:
                    u = 1-(1-u)**1.7
                elif not start:
                    u = u**1.7
                return a+(b-a)*u
        return stops[-1][1]

    def pose(s, t=None):
        x, y, a = locate(pts, dist, s)
        lift, spin = size/2 if sit else 0, 0
        if t is not None:
            for t0, t1, height, turn in hops:
                if t0 <= t <= t1:
                    u = (t-t0)/(t1-t0)
                    lift += height*4*u*(1-u)
                    spin = turn*u*u*(3-2*u)
        return x+sin(a)*lift, y-cos(a)*lift, degrees(a)+spin

    begin, finish = stops[0][0], stops[-1][0]
    times = {begin, finish, *(t for t, _ in stops), *(t for h in hops for t in h[:2])}
    n = int((finish-begin)/.06)
    times |= {round(begin+(finish-begin)*k/n, 3) for k in range(n)}
    keys = []
    pop_in, pop_out = route[0][1] != IN, route[-1][1] != OUT
    for t in sorted(times):
        x, y, a = pose(progress(t), t)
        k = 1
        if pop_in:
            k = min(k, (t-begin)/.18)
        if pop_out:
            k = min(k, (finish-t)/.18)
        keys.append((t, f"transform:translate({x:.1f}px,{y:.1f}px) rotate({a:.1f}deg) scale({max(k, 0):.2f})"))
    # A finished hop has turned by whole quarter turns, which look identical on a square.
    keys = [(0, keys[0][1])]*(begin > 0) + keys + [(CYCLE, keys[-1][1])]
    if park is None:
        still = 'display="none"'
        guard = f"@media (prefers-reduced-motion:no-preference) {{.{name} {{display:inline}}}}"
    else:
        x, y, a = pose(along(park))
        still, guard = f'transform="translate({x:.1f} {y:.1f}) rotate({a:.1f})"', ""
    frames = "".join(f"{t/CYCLE*100:.5g}% {{{css}}}" for t, css in keys)
    return (f'<style>@keyframes {name} {{{frames}}}{guard}</style>'
            f'<g class="go {name}" {still} style="animation-name:{name};animation-timing-function:linear">'
            f'<rect class="block" x="{-size/2}" y="{-size/2}" width="{size}" height="{size}" '
            f'rx="{size*.14:.1f}" fill="{color}"/></g>')
