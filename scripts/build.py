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

from illustrations import HATCH, INK, PAPER, RED, MUTED, RULE, plate, portrait, signal, tasks, thread, workflow

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
PROFILE = json.loads((ROOT / "profile.json").read_text())

ACCENT = "#b73116"
BG = PAPER
LINE = RULE

# Bricolage Grotesque ExtraBold, cut down to basic Latin (licence in assets/fonts).
# Images on GitHub can't load other files, so each one carries the font itself.
DISPLAY = b64encode((ASSETS / "fonts" / "bricolage-display.woff2").read_bytes()).decode()

BASE_CSS = f"""
    @font-face {{font-family:Display;font-weight:800;src:url(data:font/woff2;base64,{DISPLAY}) format('woff2')}}""" + """
    text { font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif }
    .display { font-family: Display, 'Helvetica Neue', Helvetica, Arial, sans-serif; font-weight: 800 }
    .mono { font-family: SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace }
    .orbit {animation:expand 5s ease-in-out infinite}
    @keyframes expand {0%,100% {transform:scale(.84);opacity:.8} 50% {transform:scale(1.32);opacity:.22}}
    .pulse {animation:breathe 5s ease-in-out infinite}
    @keyframes breathe {50% {transform:scale(.86)}}
    @media (prefers-reduced-motion: reduce) { * { animation: none !important } }"""


# Panels share one clock, so the pulse appears to travel down the whole page.
PANELS = 12
CYCLE = 18


def run_css(order):
    return f"""
    .run {{animation:run {CYCLE}s {order*CYCLE/PANELS:g}s linear infinite backwards}}
    @keyframes run {{0% {{stroke-dashoffset:5}} {100/PANELS:.2f}%,100% {{stroke-dashoffset:-105}}}}"""


# Swapping paper and ink gives the dark panels without a second set of drawings.
NEGATIVE = {INK: PAPER, PAPER: INK, MUTED: "#aaa9a2", RULE: "#454643", "#454643": "#cfcec7",
            ACCENT: RED, "#acaca8": "#62635f", "#aeada7": "#62635f"}


DARK = {1, 3, 4}  # the lead panel, then a checkerboard in the grid below it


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


def text(x, y, label, size, color=INK, weight=400, spacing=0, mono=False, anchor="start"):
    style = ' class="mono"' if mono else ''
    return (f'<text x="{x}" y="{y}"{style} font-size="{size}" font-weight="{weight}" '
            f'letter-spacing="{spacing}" text-anchor="{anchor}" fill="{color}">{escape(str(label))}</text>')


def display(x, y, label, size, spacing=-.3, anchor="start"):
    return (f'<text x="{x}" y="{y}" class="display" font-size="{size}" letter-spacing="{spacing}" '
            f'text-anchor="{anchor}" fill="{INK}">{escape(str(label))}</text>')


def header():
    """The red dot is the dot on the i. The thread runs from it into the eye."""
    p = PROFILE
    # dot_x is the middle of the i at this type size, so it only fits "Krish".
    dot_x, eye_x, y = 362, 776, 183
    css = """
    .wake {animation:curl 14s ease-in-out infinite;transform-origin:930px 225px}
    @keyframes curl {50% {transform:skewY(-7deg) scaleY(1.09)}}
    .current {animation:flow 10s linear infinite}
    @keyframes flow {to {stroke-dashoffset:-470}}
    @media (max-width:600px) {
      .handle {display:none}
      .role {transform:translate(-386px,14px)}
      .role text {font-size:36px}
      .headline text {font-size:58px}
    }"""
    return svg(1200, 558, f'{p["name"]}, {p["role"]}. {p["headline"]}', f"""
    <g transform="translate({eye_x} {y}) scale(1.25) translate(-741 -183)">{portrait()}</g>
    {display(30, 416, p["name"].replace("i", "ı"), 372, -9)}
    {thread(f"M{dot_x} {y}H{eye_x}C912 183 950 282 1081 249S1172 160 1200 140", 3.6)}
    <circle cx="{eye_x}" cy="{y}" r="5.5" fill="{RED}"/>
    <g transform="translate({dot_x} {y})">
      <circle class="orbit" r="47" stroke="{RED}" stroke-width="1.6" fill="none"/>
      <circle class="pulse" r="33" fill="{RED}"/>
    </g>
    <g class="handle">{text(46,50,'@'+p['handle'],19,INK,500,0,True)}</g>
    <g class="role">{text(432,50,p['role'],19,INK,500)}</g>
    <g class="headline">{display(44,500,p['headline'],47,-.8)}</g>""", css + run_css(0), 14)


CARD_CSS = """
    .strand {animation:undulate 8s ease-in-out infinite;transform-origin:288px 35px}
    @keyframes undulate {50% {transform:skewX(6deg) scaleY(.94)}}
    .returns {animation:track 8s ease-in-out infinite}
    @keyframes track {0%,100% {stroke-dashoffset:-12} 50% {stroke-dashoffset:-82}}
    .proof {animation:verify 7s ease-in-out infinite}
    @keyframes verify {35%,55% {transform:translate(-34px,12px)}}
    .index {animation:sort 12s ease-in-out infinite}
    @keyframes sort {40%,60% {transform:rotate(-48deg)}}
    .bookmark {animation:select 12s ease-in-out infinite}
    @keyframes select {35%,65% {transform:translate(26px,-13px) rotate(-6deg)}}
    .scan {animation:scan 7s ease-in-out infinite}
    @keyframes scan {25% {transform:translateY(49px)} 75% {transform:translateY(-49px)}}
    .stack {animation:stack 6s ease-in-out infinite}
    @keyframes stack {40%,60% {transform:translateY(36px)}}"""

STATUS = {"source": "OPEN SOURCE", "live": "LIVE", "store": "CHROME", "private": "PRIVATE"}


def card_label(p):
    return f'{p["title"]} ({STATUS[p["status"]].lower()}). {p["description"]}'


def private_label(x, y):
    return f"""
        <g transform="translate({x-89} {y-6})" stroke="{MUTED}" fill="none" stroke-width="1.7">
          <rect x="-7" y="-2" width="14" height="11" rx="2"/>
          <path d="M-4-2v-4a4 4 0 0 1 8 0v4"/>
        </g>
        {text(x,y,"PRIVATE",15,MUTED,500,1,True,"end")}"""


def wide_label(p, index):
    return f"""
    {text(38,48,f'{index:02}',18,ACCENT,600,1,True)}
    <path d="M73 32l-6 19" stroke="{MUTED}" stroke-width="1.7"/>
    {text(85,48,p['category'].upper(),17,INK,500,1,True)}"""


def lead_card(p, index):
    """First project as a full-width poster."""
    copy = ''.join(text(622, 436+i*28, line, 22, "#454643") for i, line in enumerate(wrap(p["description"], 27)))
    return svg(960, 566, card_label(p), f"""
    <g transform="translate(0 6) scale(2)">{signal()}</g>
    <path d="M0 352H960V566H0Z" fill="{PAPER}"/>
    {wide_label(p, index)}
    {display(34,478,p["title"],132,-3)}
    {copy}
    <path d="M38 516H922" stroke="{LINE}"/>
    {text(38,545,' · '.join(p['tags']),16,MUTED,400,0,True)}
    {text(900,545,p["cta"],16,ACCENT,600,0,True,"end")}
    <path d="M909 545l12-12m-10 0h10v10" stroke="{ACCENT}" stroke-width="2" fill="none"/>""", CARD_CSS + run_css(index))


def closing_card(p, index):
    """Last project at full width, with its art beside the text."""
    copy = ''.join(text(38, 262+i*26, line, 20, "#454643") for i, line in enumerate(wrap(p["description"], 36)))
    return svg(960, 316, card_label(p), f"""
    <defs>{HATCH}</defs>
    <g transform="translate(330 -12) scale(1.5)">{tasks(left=-220)}</g>
    {wide_label(p, index)}
    {display(36,226,p["title"],72,-1.5)}
    {copy}
    {private_label(922, 288)}""", CARD_CSS + run_css(index))


# Full-width versions for desktop. Smaller screens show the regular card.
WIDE = {"high-signal": lead_card, "pixeltasks": closing_card}


def card(p, index):
    lines = wrap(p["description"], 47)
    bottom = 316 + max(0, len(lines)-2)*24
    if p["status"] == "private":
        action = private_label(454, bottom+30)
    else:
        action = f"""
        <path d="M435 236l17-17m-15 0h15v15" fill="none" stroke="{RED}" stroke-width="2.8"/>
        {text(454,bottom+30,p["cta"],15,ACCENT,600,0,True,"end")}"""
    copy = ''.join(text(26, 267+i*24, line, 19, "#454643") for i, line in enumerate(lines))
    return svg(480, bottom+50, card_label(p), f"""
    {plate(p["art"])}
    {text(24,34,f'{index:02}',15,ACCENT,600,1,True)}
    <path d="M55 21l-5 15" stroke="{MUTED}" stroke-width="1.5"/>
    {text(65,34,p['category'].upper(),14,INK,500,1,True)}
    <path d="M445 28h12m-6-6v12" stroke="{MUTED}"/>
    <path d="M26 {bottom}H454" stroke="{LINE}"/>
    {display(25,236,p["title"],43)}
    {action}
    {copy}
    {text(26,bottom+30,' · '.join(p['tags']),14.5,MUTED,400,0,True)}
    """, CARD_CSS + run_css(index), radius=12, padding=3)


def skill_card(skill, order):
    css = """
    .fan {animation:fan 7s ease-in-out infinite;transform-origin:98px 124px}
    @keyframes fan {40%,60% {transform:rotate(24deg)}}"""
    public = skill["status"] == "source"
    action = "view on GitHub" if public else "private for now"
    lines = wrap(skill["description"], 34)
    copy = ''.join(text(156,75+24*i,line,18,'#454643') for i,line in enumerate(lines))
    if skill["art"] == "swatches":
        sheets = ''.join(f'<rect x="79" y="28" width="36" height="108" transform="rotate({a} 98 124)" fill="{PAPER}" stroke="{INK}" stroke-width="1.7"/>'
                         for a in range(-37, 1, 5))
        icon = f'<g class="fan">{sheets}</g><rect x="79" y="28" width="36" height="108" fill="{INK}"/><circle cx="97" cy="49" r="13" fill="{RED}"/><circle cx="97" cy="124" r="3" fill="{PAPER}"/>'
    else:
        icon = f"""
        <text x="29" y="108" fill="{INK}" font-size="89" style="font-family:Georgia,serif;font-style:italic;letter-spacing:-5px">Aa</text>"""
    # The thread doubles as the rule between the description and the status.
    line = ("M0 118H480" if skill["art"] == "swatches" else
            "M0 118C18 118 22 131 48 126S112 113 150 118H480")
    return svg(480, 168, card_label(skill), f"""
      {thread(line)}
      {icon}
      {display(155,44,skill["title"],34)}
      {copy}
      {text(156,144,action,15,ACCENT if public else MUTED,500,0,True)}
    """, css + run_css(order), radius=12, padding=3)


def how_i_work():
    css = """
    .knot {transform-origin:178px 116px;animation:turn 40s linear infinite}
    @keyframes turn {to {transform:rotate(360deg)}}
    .cursor {animation:click 7s ease-in-out infinite}
    @keyframes click {
      0%,30%,80%,100% {transform:translate(34px,24px)}
      44%,60% {transform:none}
      48% {transform:translate(-2px,-3px)}
    }
    .ring {transform-origin:504px 154px;opacity:0;animation:ring 7s ease-out infinite}
    @keyframes ring {
      0%,47% {transform:scale(.5);opacity:0}
      49% {opacity:.9}
      62%,100% {transform:scale(1.5);opacity:0}
    }
    .give {animation:give 7s ease-in-out infinite}
    @keyframes give {0%,58%,100% {transform:scaleY(.72)} 76% {transform:none}}
    .weight {animation:drop 7s ease-in-out infinite}
    @keyframes drop {0%,58%,100% {transform:translateY(-16.8px)} 76% {transform:none}}
    @media (max-width:600px) {
      .detail {display:none}
      .step {transform:translateY(14px)}
      .step text {font-size:42px}
    }"""
    steps = [(160, "Find the friction", "A problem worth a bet"),
             (480, "Make it clickable", "A prototype, not a deck"),
             (800, "Try to break it", "See what happens when it fails")]
    labels = "".join(f"""
      <g class="step">{display(x,264,title,34,anchor='middle')}</g>
      <g class="detail">{text(x,295,detail,18,MUTED,anchor='middle')}</g>""" for x, title, detail in steps)
    return svg(960, 324, "How I work: find the friction, make it clickable, try to break it.",
               workflow() + labels, css + run_css(9))


def stats(data):
    tiles = [(data["repos"], "Repositories"), (data["live"], "With a site"),
             (data["languages"], "Languages"), (data["since"], "Building since")]
    label = (f'{data["repos"]} repos, {data["live"]} with a site, {data["languages"]} languages, '
             f'building since {data["since"]}')
    parts = [thread("M0 15H960")]
    for i, (value, name) in enumerate(tiles):
        x = 120 + i*240
        if i:
            parts.append(f'<path d="M{x-120} 28v76" stroke="{LINE}"/>')
        parts.append(display(x, 71, value, 54, anchor="middle"))
        parts.append(f'<g class="caption">{text(x, 100, name, 18, MUTED, anchor="middle")}</g>')
    css = """
    @media (max-width:600px) {
      .caption text {font-size:29px;transform:translateY(6px)}
    }"""
    return negative(svg(960, 132, label, ''.join(parts), css + run_css(10)))


def footer():
    """The thread ends as a question mark whose dot is the one from the header."""
    message = "Every repo here started as a question."
    css = """
    @media (max-width:600px) { .line text {font-size:78px} .line {transform:translateY(4px)} }"""
    line = "M0 204H610C700 204 716 176 716 112C716 58 752 30 800 30S884 62 884 104C884 158 800 150 800 206"
    return svg(960, 280, message, f"""
    <rect width="960" height="280" fill="{RED}"/>
    {thread(line, 13, PAPER, INK)}
    <g transform="translate(800 242)">
      <circle class="orbit" r="24" stroke="{PAPER}" stroke-width="1.6" fill="none"/>
      <circle class="pulse" r="15" fill="{PAPER}"/>
    </g>
    <g class="line">
      {display(46,96,"Every repo here",68)}
      {display(46,156,"started as a question",68)}
    </g>""", css + run_css(11))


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
        write(ASSETS / "cards" / f"{p['slug']}.svg", tone(card(p, i)))
        if wide := WIDE.get(p["slug"]):
            write(ASSETS / "cards" / f"{p['slug']}-wide.svg", tone(wide(p, i)))
    for order, skill in enumerate(PROFILE["skills"], len(PROFILE["projects"]) + 1):
        write(ASSETS / "cards" / f"{skill['slug']}.svg", skill_card(skill, order))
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
