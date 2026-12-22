"""Generate the profile artwork and README with python3 scripts/build.py.

GH_TOKEN refreshes public activity. Only PROFILE_TOKEN can refresh the totals
including private repos. Otherwise reuse the last totals from stats.svg.
"""

import json
import os
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from textwrap import wrap
from xml.sax.saxutils import escape, quoteattr

from illustrations import INK, PAPER, RED, MUTED, RULE, plate, portrait

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
PROFILE = json.loads((ROOT / "profile.json").read_text())

ACCENT = "#b73116"
BG = PAPER
LINE = RULE

BASE_CSS = """
    text { font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif }
    .mono { font-family: SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace }
    .orbit {animation:expand 5s ease-in-out infinite}
    @keyframes expand {0%,100% {transform:scale(.84);opacity:.8} 50% {transform:scale(1.32);opacity:.22}}
    .pulse {animation:breathe 5s ease-in-out infinite}
    @keyframes breathe {50% {transform:scale(.86)}}
    @media (prefers-reduced-motion: reduce) { * { animation: none !important } }"""


def write(path, svg):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(re.sub(r"\n\s*\n", "\n", svg.strip()) + "\n")


def svg(w, h, title, body, css="", radius=18, padding=0):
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


def building(words):
    """Cycle complete phrases. Static renderers show just the first one."""
    if not words:
        return "", ""
    start = text(63, 400, "BUILDING", 17, ACCENT, 600, 2, True)
    start += f'<path d="M173 384v18" stroke="{MUTED}" opacity=".55"/>'
    labels = [text(192, 401, word, 21, INK, 500) for word in words]
    if len(labels) == 1:
        return start + labels[0], ""
    duration = 4 * len(words)
    frames = f"""
    @keyframes rotateWord {{
      0%, {100*3.4/duration:.3f}% {{opacity:1}}
      {100*3.9/duration:.3f}%, {100*(duration-.1)/duration:.3f}% {{opacity:0}}
      100% {{opacity:1}}
    }}"""
    groups = ''.join(f'<g opacity="{int(i==0)}" style="animation:rotateWord {duration}s {-duration+4*i}s infinite">{word}</g>'
                     for i, word in enumerate(labels))
    return start + groups, frames


def header():
    p = PROFILE
    label = f'{p["name"]}, {p["role"]}. {p["headline"]}'
    ticker, frames = building(p["building"])
    css = frames + """
    .wake {animation:curl 14s ease-in-out infinite;transform-origin:930px 225px}
    @keyframes curl {50% {transform:skewY(-7deg) scaleY(1.09)}}
    .current {animation:flow 10s linear infinite}
    @keyframes flow {to {stroke-dashoffset:-470}}
    @media (max-width:600px) {
      .extra {display:none}
      .role {transform:translate(-112px,5px)}
      .role text {font-size:33px}
      .name {transform:translateY(21px)}
      .name text {font-size:165px}
      .headline {transform:translate(-10px,-21px) scale(1.22)}
    }"""
    return svg(1200, 460, label, f"""
    {portrait()}
    <path fill="{RED}" d="M64 56h8v10l10-10h10L79 69l13 13H81l-9-10v10h-8Z"/>
    <g class="extra">
      {text(106,76,'@'+p['handle'],20,INK,500,0,True)}
      <path d="M202 59l-7 20" stroke="{MUTED}" stroke-width="2"/>
      {ticker}
    </g>
    <g class="role">{text(220,76,p['role'],20,INK,500)}</g>
    <g class="name">{text(52,231,p['name'],165,INK,700,-7)}</g>
    <g class="headline">
      {''.join(text(62,286+44*i,line,39,INK,500,-1.2) for i,line in enumerate(wrap(p['headline'],21)))}
    </g>""", css, 14)


CARD_CSS = """
    .strand {animation:undulate 8s ease-in-out infinite;transform-origin:288px 35px}
    @keyframes undulate {50% {transform:skewX(6deg) scaleY(.94)}}
    .trace {animation:travel 8s ease-in-out infinite}
    @keyframes travel {0% {stroke-dashoffset:26} 35%,100% {stroke-dashoffset:-293}}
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


def card(p, index):
    lines = wrap(p["description"], 47)
    bottom = 316 + max(0, len(lines)-2)*24
    if p["status"] == "private":
        action = f"""
        <g transform="translate(365 {bottom+24})" stroke="{MUTED}" fill="none" stroke-width="1.7">
          <rect x="-7" y="-2" width="14" height="11" rx="2"/>
          <path d="M-4-2v-4a4 4 0 0 1 8 0v4"/>
        </g>
        {text(454,bottom+30,"PRIVATE",15,MUTED,500,1,True,"end")}"""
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
    {text(25,236,p["title"],32,INK,700,-1)}
    {action}
    {copy}
    {text(26,bottom+30,' · '.join(p['tags']),14.5,MUTED,400,0,True)}
    """, CARD_CSS, radius=12, padding=6)


def skill_card(skill):
    css = """
    .fan {animation:fan 7s ease-in-out infinite;transform-origin:98px 124px}
    @keyframes fan {40%,60% {transform:rotate(24deg)}}
    .stroke {animation:draw 6s ease-in-out infinite;stroke-dasharray:105 115}
    @keyframes draw {0%,100% {stroke-dashoffset:95} 40%,60% {stroke-dashoffset:0}}"""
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
        <text x="29" y="108" fill="{INK}" font-size="89" style="font-family:Georgia,serif;font-style:italic;letter-spacing:-5px">Aa</text>
        <path class="stroke" d="M30 124Q74 109 130 115" stroke="{RED}" stroke-width="4" fill="none"/>"""
    return svg(480, 168, card_label(skill), f"""
      {icon}
      {text(155,44,skill["title"],28,INK,700,-.75)}
      {copy}
      {text(156,144,action,15,ACCENT if public else MUTED,500,0,True)}
    """, css, radius=12, padding=6)


def pipeline():
    """Illustrate the decision to replace the current High Signal feed."""
    css = """
    .packet {stroke-dasharray:14 340;animation:travel 5s linear infinite}
    .fallback {animation-delay:-2.5s}
    @keyframes travel {from {stroke-dashoffset:14} to {stroke-dashoffset:-340}}
    @media (max-width:600px) {
      .detail {display:none}
      .stage text {font-size:30px}
      .output text {font-size:29px}
    }"""
    branches = []
    for y, label, color, icon in [
        (56, "Publish new feed", "#262725", "M-9 0l6 6 12-13"),
        (152, "Keep last feed", "#d63c1b", "M-9 1a9 9 0 1 1 3 6M-9-7v8h8"),
    ]:
        path = f"M490 104H535Q555 104 555 {104+(y-104)//2}T579 {y}H626"
        delay = " fallback" if y > 104 else ""
        branches.append(f"""
        <path d="{path}" stroke="{color}" stroke-opacity=".45" stroke-width="2" fill="none"/>
        <path class="packet{delay}" d="{path}" stroke="{color}" stroke-width="4" fill="none"/>
        <rect x="626" y="{y-32}" width="307" height="64" rx="14" fill="{color}" fill-opacity=".065" stroke="{color}" stroke-opacity=".5"/>
        <g transform="translate(657 {y})" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none">
          <path d="{icon}"/>
        </g>
        <g class="output">{text(684,y+9,label,25,INK,600,-.5)}</g>""")
    return svg(960, 208, "High Signal checks each refresh before publishing. A failed check keeps the previous feed.", f"""
      <path d="M198 104H298m-10-9 10 9-10 9" stroke="{MUTED}" stroke-width="2.5" fill="none"/>
      <g fill="none" stroke="{ACCENT}" stroke-width="3" stroke-linecap="round">
        <circle cx="110" cy="68" r="22"/>
        <path d="M110 55v14l10 6"/>
        <path d="M371 67h12l7-15 10 33 8-18h16"/>
      </g>
      <g class="stage">
        {text(110,132,'Fetch',27,INK,700,-.6,anchor='middle')}
        {text(397,132,'Validate',27,INK,700,-.6,anchor='middle')}
      </g>
      <g class="detail">
        {text(110,164,'Hourly job',19,MUTED,anchor='middle')}
        {text(397,164,'Source coverage',19,MUTED,anchor='middle')}
      </g>
      {''.join(branches)}""", css)


def stats(data):
    tiles = [(data["repos"], "Repositories"), (data["live"], "With a site"),
             (data["languages"], "Languages"), (data["since"], "Building since")]
    label = (f'{data["repos"]} repos, {data["live"]} with a site, {data["languages"]} languages, '
             f'building since {data["since"]}')
    parts = [f'<path d="M28 15H932" stroke="{LINE}" stroke-dasharray="2 6"/>',
             f'<path class="index-line" d="M28 15H932" stroke="{RED}" stroke-width="3" stroke-dasharray="42 910"/>']
    for i, (value, name) in enumerate(tiles):
        x = 120 + i*240
        if i:
            parts.append(f'<path d="M{x-120} 28v76" stroke="{LINE}"/>')
        parts.append(text(x, 69, value, 44, INK, 700, -1.5, anchor="middle"))
        parts.append(f'<g class="caption">{text(x, 100, name, 18, MUTED, anchor="middle")}</g>')
    css = """
    .index-line {animation:read 12s ease-in-out infinite}
    @keyframes read {50% {stroke-dashoffset:-862}}
    @media (max-width:600px) {
      .caption text {font-size:29px;transform:translateY(6px)}
    }"""
    return svg(960, 132, label, ''.join(parts), css)


def footer():
    message = "Every repo here started as a question."
    css = """
    .axis path {animation:flow 5s linear infinite}
    @keyframes flow {to {stroke-dashoffset:-36}}
    @media (max-width:600px) { text {font-size:33px;transform:translateY(6px)} .axis {display:none} }"""
    return svg(960, 90, message, f"""
    <g class="axis">
      <path d="M0 45H228M732 45H960" stroke="{INK}" stroke-width="1" stroke-dasharray="3 6"/>
      <circle cx="235" cy="45" r="5" fill="{RED}"/>
      <circle cx="725" cy="45" r="5" fill="{RED}"/>
    </g>
    {text(480,52,message,19,INK,500,-.4,True,'middle')}""", css)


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
    # GitHub caps each image at the available width. Fixed widths let the
    # inline images wrap to one per row without shrinking the type by half.
    cells = []
    for p in items:
        img = f'<img src="assets/cards/{p["slug"]}.svg" width="352" alt={quoteattr(card_label(p))}/>'
        # GitHub links bare images to their own file; <picture> prevents that.
        cells.append(f'<a href={quoteattr(p["url"])}>{img}</a>' if p["status"] != "private" else f"<picture>{img}</picture>")
    return '<p align="center">\n' + "\n".join(cells) + '\n</p>'


def replace_section(text, name, body):
    pattern = re.compile(rf"(<!-- {name}:start -->).*?(<!-- {name}:end -->)", re.S)
    return pattern.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(2)}", text)


def main():
    write(ASSETS / "header.svg", header())
    write(ASSETS / "pipeline.svg", pipeline())
    write(ASSETS / "footer.svg", footer())
    for i, p in enumerate(PROFILE["projects"], 1):
        write(ASSETS / "cards" / f"{p['slug']}.svg", card(p, i))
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
