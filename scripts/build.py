"""Generate the profile artwork and README with python3 scripts/build.py.

GH_TOKEN refreshes public activity. Only PROFILE_TOKEN can refresh the totals
including private repos. Otherwise reuse the last totals from stats.svg.
"""

import json
import os
import re
import urllib.request
from base64 import b64encode
from datetime import datetime, timezone
from pathlib import Path
from textwrap import wrap
from xml.sax.saxutils import escape, quoteattr

from illustrations import HATCH, INK, PAPER, RED, MUTED, RULE, plate, portrait, ring, signal, tasks, thread, workflow
from motion import CYCLE, IN, OUT, bounce, clock, lit, react, rider

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
PROFILE = json.loads((ROOT / "profile.json").read_text())

ACCENT = "#b73116"
BG = PAPER
LINE = RULE
# Titles are ink, descriptions MUTED, and everything else sits back in FAINT.
FAINT = "#6b6c66"

# Bricolage Grotesque ExtraBold, cut down to basic Latin (licence in assets/fonts).
# Images on GitHub can't load other files, so each one carries the font itself.
DISPLAY = b64encode((ASSETS / "fonts" / "bricolage-display.woff2").read_bytes()).decode()

BASE_CSS = f"""
    @font-face {{font-family:Display;font-weight:800;src:url(data:font/woff2;base64,{DISPLAY}) format('woff2')}}""" + """
    text { font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif }
    .display { font-family: Display, 'Helvetica Neue', Helvetica, Arial, sans-serif; font-weight: 800 }
    @media (prefers-reduced-motion: reduce) { * { animation: none !important } }"""


# The drawings are wide, so on phones the block needs extra size to stay visible.
BIG_BLOCK = """
    @media (max-width:600px) { .block {transform:scale(1.7)} }"""


# Swapping paper and ink gives the dark panels without a second set of drawings.
NEGATIVE = {INK: PAPER, PAPER: INK, MUTED: "#aaa9a2", RULE: "#454643", "#454643": "#cfcec7",
            ACCENT: RED, FAINT: "#94948d", "#acaca8": "#62635f", "#aeada7": "#62635f"}


DARK = {1}  # only the lead project, so nothing below competes with it


def negative(markup):
    return re.sub("|".join(NEGATIVE), lambda m: NEGATIVE[m[0]], markup)


def write(path, svg):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(re.sub(r"\n\s*\n", "\n", svg.strip()) + "\n")


def svg(w, h, title, body, css="", radius=12, padding=0):
    view = f"{-padding} {-padding} {w+2*padding} {h+2*padding}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w+2*padding}" height="{h+2*padding}" viewBox="{view}" role="img" aria-label={quoteattr(title)}>
  <title>{escape(title)}</title>
  <style>{BASE_CSS}{css}
  </style>
  <clipPath id="frame"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>
  <g clip-path="url(#frame)">
    <rect width="{w}" height="{h}" fill="{BG}"/>
    {body}
  </g>
  <rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{radius-.5}" stroke="{LINE}" fill="none"/>
</svg>"""


def text(x, y, label, size, color=INK, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{color}">{escape(str(label))}</text>')


def display(x, y, label, size, spacing=-.3, anchor="start"):
    return (f'<text x="{x}" y="{y}" class="display" font-size="{size}" letter-spacing="{spacing}" '
            f'text-anchor="{anchor}" fill="{INK}">{escape(str(label))}</text>')


def header():
    """The red dot is the dot on the i. The thread runs from it into the eye."""
    p = PROFILE
    # dot_x is the middle of the i at this type size, so it only fits "Krish".
    dot_x, eye_x, y = 362, 776, 183
    line = f"M{dot_x} {y}H{eye_x}C912 183 950 282 1081 249S1172 160 1200 140"
    css = """
    .wake {animation:curl 14s ease-in-out infinite;transform-origin:930px 225px}
    @keyframes curl {50% {transform:skewY(-7deg) scaleY(1.09)}}
    @media (max-width:600px) {
      .role {transform:translateY(14px)}
      .role text {font-size:36px}
      .headline text {font-size:58px}
    }"""
    squash = [(0, "transform:none"), (.12, "transform:scale(1.18,.8)"), (.3, "transform:scale(.88,1.12)"),
              (.5, "transform:none"), (CYCLE, "transform:none")]
    return svg(1200, 558, f'{p["name"]}, {p["role"]}. {p["headline"]}', f"""
    <g transform="translate({eye_x} {y}) scale(1.25) translate(-741 -183)">{portrait()}</g>
    {display(30, 416, p["name"].replace("i", "ı"), 372, -9)}
    {thread(line, 3.6)}
    {ring("seen", eye_x, y, 1.6, 20)}
    <circle cx="{eye_x}" cy="{y}" r="5.5" fill="{RED}"/>
    {rider("ride", line, [(.15,dot_x),(1.5,eye_x),(2,eye_x),(3.4,OUT)], 32, [(.2,1,46,180),(1.5,1.95,30,180)], park=640)}
    {react("launch", squash, f'<circle cx="{dot_x}" cy="{y}" r="33" fill="{RED}"/>', (dot_x, y+33))}
    <g class="role">{text(46,50,p['role'],19,MUTED)}</g>
    <g class="headline">{display(44,500,p['headline'],47,-.8)}</g>""", css + clock("header") + BIG_BLOCK, 14)


CARD_CSS = """
    .strand {animation:undulate 8s ease-in-out infinite;transform-origin:288px 35px}
    @keyframes undulate {50% {transform:skewX(6deg) scaleY(.94)}}"""

STATUS = {"source": "OPEN SOURCE", "live": "LIVE", "store": "CHROME", "private": "PRIVATE"}


def card_label(p):
    return f'{p["title"]} ({STATUS[p["status"]].lower()}). {p["description"]}'


def card_action(p, x, y, size):
    if p["status"] == "private":
        return text(x, y, "Private", size, FAINT, anchor="end")
    return (text(x-18, y, p["cta"], size, ACCENT, 600, "end")
            + f'<path d="M{x-11} {y}l10-10m-9 0h9v9" stroke="{ACCENT}" stroke-width="2" fill="none"/>')


def lead_card(p):
    """First project as a full-width poster."""
    copy = ''.join(text(622, 436+i*28, line, 22, MUTED) for i, line in enumerate(wrap(p["description"], 27)))
    return svg(960, 562, card_label(p), f"""
    <g transform="translate(0 6) scale(2)">{signal()}</g>
    <path d="M0 352H960V562H0Z" fill="{PAPER}"/>
    {display(34,478,p["title"],132,-3)}
    {copy}
    {text(38,530,' · '.join(p['tags']),16,FAINT)}
    {card_action(p, 922, 530, 17)}""", CARD_CSS + clock(p["slug"]))


def closing_card(p):
    """Last project at full width, with its art beside the text."""
    copy = ''.join(text(38, 196+i*27, line, 21, MUTED) for i, line in enumerate(wrap(p["description"], 36)))
    return svg(960, 316, card_label(p), f"""
    <defs>{HATCH}</defs>
    <g transform="translate(330 -12) scale(1.5)">{tasks(left=-220, size=17)}</g>
    {display(36,116,p["title"],72,-1.5)}
    {copy}
    {text(38,284,' · '.join(p['tags']),16,FAINT)}
    {card_action(p, 922, 284, 16)}""", CARD_CSS + clock(p["slug"]))


# Full-width versions for desktop. Smaller screens show the regular card.
WIDE = {"high-signal": lead_card, "pixeltasks": closing_card}


def card(p):
    lines = wrap(p["description"], 47)
    foot = 316 + max(0, len(lines)-2)*24 + 20
    copy = ''.join(text(26, 270+i*24, line, 19, MUTED) for i, line in enumerate(lines))
    return svg(480, foot+24, card_label(p), f"""
    {plate(p["art"])}
    {display(25,238,p["title"],43)}
    {copy}
    {text(26,foot,' · '.join(p['tags']),15,FAINT)}
    {card_action(p, 454, foot, 15)}
    """, CARD_CSS + clock(p["slug"]), radius=12, padding=3)


def edited_lines():
    """Writing with its clichés struck out. The lines then close up."""
    # Each row is (bar before, cliché, its width, bar after).
    rows = [(26, "delve", 38, 26), (0, "tapestry", 58, 36), (14, "leverage", 64, 12), (60, "", 0, 20)]
    out = []
    for i, (before, word, width, after) in enumerate(rows):
        y = 42+19*i
        bar = f'<rect x="%s" y="{y-9}" width="%s" height="8" rx="1" fill="{INK}"/>'
        x = 26
        if before:
            out.append(bar % (x, before))
            x += before+7
        if not word:
            out.append(bar % (x, after))
            continue
        at = .5+.3*i
        strike = react(f"strike{i}", [(0,"transform:scaleX(0)"),(at,"transform:scaleX(0)"),(at+.2,"transform:none"),(CYCLE,"transform:none")],
                       f'<path d="M{x-2} {y-4}h{width+4}" stroke="{RED}" stroke-width="3"/>', (x-2, y))
        label = (f'<text x="{x}" y="{y}" font-size="15" textLength="{width}" lengthAdjust="spacingAndGlyphs" '
                 f'fill="{MUTED}">{word}</text>')
        out.append(react(f"cut{i}", [(0,"opacity:1"),(at+.8,"opacity:1"),(at+1.1,"opacity:0"),(6.5,"opacity:0"),
                                     (6.51,"opacity:0"),(CYCLE-.6,"opacity:0"),(CYCLE,"opacity:1")], label+strike))
        shut = f"transform:translateX(-{width+7}px)"
        out.append(react(f"close{i}", [(0,"transform:none"),(at+1.1,"transform:none"),(at+1.4,shut),(CYCLE-1,shut),
                                       (CYCLE-.6,"transform:none"),(CYCLE,"transform:none")], bar % (x+width+7, after)))
    return "".join(out)


def skill_card(skill):
    public = skill["status"] == "source"
    action = "View on GitHub" if public else "Private for now"
    lines = wrap(skill["description"], 34)
    copy = ''.join(text(156,75+24*i,line,18,MUTED) for i,line in enumerate(lines))
    if skill["art"] == "swatches":
        sheets = ''.join(f'<rect x="79" y="28" width="36" height="108" transform="rotate({a} 98 124)" fill="{PAPER}" stroke="{INK}" stroke-width="1.7"/>'
                         for a in range(-37, 1, 5))
        shut = "transform:rotate(18deg)"
        fan = react("fan", [(0,shut),(.3,shut),(.75,"transform:rotate(-8deg)"),(.95,"transform:none"),
                            (CYCLE-1.5,"transform:none"),(CYCLE,shut)], sheets, (98,124))
        icon = f'{fan}<rect x="79" y="28" width="36" height="108" fill="{INK}"/><circle cx="97" cy="49" r="13" fill="{PAPER}"/><circle cx="97" cy="124" r="3" fill="{PAPER}"/>'
    else:
        icon = edited_lines()
    line = ("M0 118H480" if skill["art"] == "swatches" else
            "M0 118C18 118 22 124 48 122S112 115 150 118H480")
    # On the writing card the block slows down to edit.
    route = [(0,IN),(2,OUT)] if skill["art"] == "swatches" else [(0,IN),(.35,30),(1.35,140),(2.2,OUT)]
    return svg(480, 168, card_label(skill), f"""
      {thread(line)}
      {rider("ride", line, route, 18, sit=False, park=440)}
      {icon}
      {display(155,44,skill["title"],34)}
      {copy}
      {text(156,146,action,15,ACCENT if public else FAINT,600 if public else 400)}
    """, clock(skill["slug"]), radius=12, padding=3)


def how_i_work():
    # The block jumps under the net and throws the weight up.
    def jolt(name, up, down, again):
        frames = [(0, "none"), (4.4, "none"), (4.65, up), (4.95, down), (5.2, again), (5.5, "none"), (CYCLE, "none")]
        return f"    @keyframes {name} {{" + "".join(f"{t/CYCLE*100:.4g}% {{transform:{v}}}" for t, v in frames) + "}\n"

    css = """
    .give {animation-name:give}
    .weight {animation-name:drop}
""" + jolt("give", "scaleY(.3)", "scaleY(1.12)", "scaleY(.8)") + jolt("drop", "translateY(-42px)", "translateY(7px)", "translateY(-10px)") + """    @media (max-width:600px) {
      .detail {display:none}
      .step {transform:translateY(14px)}
      .step text {font-size:42px}
    }"""
    steps = [(160, "Find the friction", "A problem worth a bet"),
             (480, "Make it clickable", "A prototype, not a deck"),
             (800, "Try to break it", "See what happens when it fails")]
    labels = "".join(f"""
      <g class="step">{display(x,264,title,32,anchor='middle')}</g>
      <g class="detail">{text(x,294,detail,17,FAINT,anchor='middle')}</g>""" for x, title, detail in steps)
    return svg(960, 324, "How I work: find the friction, make it clickable, try to break it.",
               workflow() + labels, css + clock("how-i-work") + BIG_BLOCK)


def stats(data):
    tiles = [(data["repos"], "Repositories"), (data["live"], "With a site"),
             (data["languages"], "Languages"), (data["since"], "Building since")]
    label = (f'{data["repos"]} repos, {data["live"]} with a site, {data["languages"]} languages, '
             f'building since {data["since"]}')
    line = "M0 28H960"
    parts = [thread(line), rider("ride", line, [(0, IN), (2.6, OUT)], 18, park=120)]
    for i, (value, name) in enumerate(tiles):
        x = 120 + i*240
        parts.append(bounce(f"hop{i}", .3+i*.64, display(x, 82, value, 42, anchor="middle"), 7))
        parts.append(f'<g class="caption">{text(x, 110, name, 17, FAINT, anchor="middle")}</g>')
    css = """
    @media (max-width:600px) {
      .caption text {font-size:29px;transform:translateY(8px)}
    }"""
    return svg(960, 136, label, ''.join(parts), css + clock("stats") + BIG_BLOCK)


def footer():
    """The thread ends as a question mark whose dot is the one from the header."""
    message = "Every repo here started as a question."
    css = """
    @media (max-width:600px) { .line text {font-size:78px} .line {transform:translateY(4px)} }"""
    line = "M0 204H610C700 204 716 176 716 112C716 58 752 30 800 30S884 62 884 104C884 158 800 150 800 206"
    # The block drops off the end of the line and lands as the dot.
    gone = "transform:translateY(-34px) scale(.3);opacity:0"
    dot = [(0, gone), (2.85, gone), (2.95, "transform:translateY(-34px);opacity:1"),
           (3.15, "transform:scale(1.3,.7)"), (3.35, "transform:translateY(-10px)"),
           (3.55, "transform:none;opacity:1"), (9, "transform:none;opacity:1"), (9.4, gone), (CYCLE, gone)]
    return svg(960, 280, message, f"""
    <rect width="960" height="280" fill="{RED}"/>
    {thread(line, 13, PAPER)}
    {rider("ride", line, [(0,IN),(3,800)], 30, sit=False, color=INK)}
    {react("dot", dot, f'<circle cx="800" cy="242" r="16" fill="{INK}"/>', (800,258))}
    <g class="line">
      {display(46,96,"Every repo here",68)}
      {display(46,156,"started as a question",68)}
    </g>""", css + clock("footer") + BIG_BLOCK)


def cached_stats():
    """Numbers from the last stats.svg, so restyles apply without a PROFILE_TOKEN."""
    path = ASSETS / "stats.svg"
    m = path.exists() and re.search(
        r'aria-label="(\d+) repos, (\d+) (?:live deployments|with a site), (\d+) languages, building since ([^"]+)"', path.read_text())
    return m and {"repos": m[1], "live": m[2], "languages": m[3], "since": m[4]}


# --------------------------------------------------------------------------- github data

def gh(path, token):
    req = urllib.request.Request(f"https://api.github.com{path}", headers={
        "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


def fetch_repos(token, private):
    path = "/user/repos?affiliation=owner&per_page=100" if private else f"/users/{PROFILE['handle']}/repos?per_page=100"
    repos, page = [], 1
    while batch := gh(f"{path}&page={page}", token):
        repos += batch
        page += 1
    return [r for r in repos if not r["fork"]]


def stats_data(repos):
    first = min(datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")) for r in repos)
    return {
        "repos": len(repos),
        "live": sum(1 for r in repos if r.get("homepage")),
        "languages": len({r["language"] for r in repos if r["language"]}),
        "since": first.strftime("%b %Y"),
    }


def recent_markdown(repos):
    """Only feature public pushes from projects selected for the profile."""
    for r in sorted(repos, key=lambda r: r["pushed_at"] or "", reverse=True):
        if (not r["pushed_at"] or r["private"] or r["archived"]
                or r["name"] not in PROFILE["activity_repos"]):
            continue
        when = datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")).strftime("%d %b %Y")
        return (f'<p align="center"><sub>Recent push · '
                f'<a href={quoteattr(r["html_url"])}>{escape(r["name"])}</a> · {when}</sub></p>')
    return ""


def cards_markdown(items):
    # Two cards fill the same width as the header on desktop. Below 1120px each
    # card takes the full row, which keeps its text readable. The pair plus the
    # space between them must stay under 100%, or the second card wraps.
    cells = []
    for p in items:
        src = f'assets/cards/{p["slug"]}.svg'
        large, width = (src.replace(".svg", "-wide.svg"), "100%") if p["slug"] in WIDE else (src, "49.6%")
        # GitHub links bare images to their own file; <picture> prevents that.
        cell = (f'<picture><source media="(min-width: 1120px)" srcset="{large}" width="{width}"/>'
                f'<img src="{src}" width="100%" alt={quoteattr(card_label(p))}/></picture>')
        cells.append(f'<a href={quoteattr(p["url"])}>{cell}</a>' if p["status"] != "private" else cell)
    return '<p align="center">\n' + "\n".join(cells) + '\n</p>'


def replace_section(text, name, body):
    pattern = re.compile(rf"(<!-- {name}:start -->).*?(<!-- {name}:end -->)", re.S)
    return pattern.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(2)}", text)


def main():
    write(ASSETS / "header.svg", header())
    write(ASSETS / "how-i-work.svg", how_i_work())
    write(ASSETS / "footer.svg", footer())
    for i, p in enumerate(PROFILE["projects"], 1):
        tone = negative if i in DARK else str
        write(ASSETS / "cards" / f"{p['slug']}.svg", tone(card(p)))
        if wide := WIDE.get(p["slug"]):
            write(ASSETS / "cards" / f"{p['slug']}-wide.svg", tone(wide(p)))
    for skill in PROFILE["skills"]:
        write(ASSETS / "cards" / f"{skill['slug']}.svg", skill_card(skill))
    if cached := cached_stats():
        write(ASSETS / "stats.svg", stats(cached))

    readme_path = ROOT / "README.md"
    readme = replace_section(readme_path.read_text(), "cards", cards_markdown(PROFILE["projects"]))
    readme = replace_section(readme, "skills", cards_markdown(PROFILE["skills"]))

    profile_token, token = os.environ.get("PROFILE_TOKEN"), os.environ.get("GH_TOKEN")
    if profile_token or token:
        all_repos = fetch_repos(profile_token, private=True) if profile_token else None
        public = [r for r in (all_repos or fetch_repos(token, private=False)) if not r["private"]]
        readme = replace_section(readme, "recent", recent_markdown(public))
        if all_repos and not any(r["private"] for r in all_repos):
            print("PROFILE_TOKEN can't see private repos; keeping existing stats. "
                  "Give the token access to all repositories.")
        elif all_repos:
            write(ASSETS / "stats.svg", stats(stats_data(all_repos)))
            readme = re.sub(r"<!-- updated -->.*?<!-- /updated -->",
                            f"<!-- updated -->{datetime.now(timezone.utc):%d %b %Y}<!-- /updated -->", readme)
    readme_path.write_text(readme)


if __name__ == "__main__":
    main()
