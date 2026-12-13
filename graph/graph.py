#!/usr/bin/env python3
"""Draws my last year on GitHub as an SVG. Usage: graph.py out.svg

Needs GITHUB_TOKEN. The letters are shapes rather than text, so the font is the same everywhere."""
import json
import os
import pathlib
import sys
import urllib.request

USER = "GoldenAltrax"
SHADES = {"NONE": "#121826", "FIRST_QUARTILE": "#1e3a6e", "SECOND_QUARTILE": "#2f5bb0", "THIRD_QUARTILE": "#5a86e3", "FOURTH_QUARTILE": "#a4c0ff"}
WIDTH, EDGE, STEP, CELL, TOP = 846, 46, 14.25, 10.75, 92
LETTERS = json.loads((pathlib.Path(__file__).parent / "letters.json").read_text())
QUERY = """query($user: String!) { user(login: $user) { contributionsCollection { contributionCalendar {
  totalContributions weeks { contributionDays { contributionLevel weekday } } } } } }"""


def calendar():
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"user": USER}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "graph"},
    )
    with urllib.request.urlopen(request, timeout=30) as reply:
        return json.load(reply)["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def write(text, size):
    """The text as shapes, and how wide it came out."""
    x, shapes = 0, []
    for letter in text:
        width, outline = LETTERS[letter]
        if outline:
            shapes.append(f'<path transform="translate({x})" d="{outline}"/>')
        x += width - 8  # a little tighter, as on my site
    return "".join(shapes), x * size / 1000


def draw(year):
    total, weeks = year["totalContributions"], year["weeks"]
    said = f"{total:,} contribution{'' if total == 1 else 's'} in the last year"
    height = round(TOP + 7 * STEP + EDGE - (STEP - CELL))
    size = 27
    title, wide = write(said, size)
    left = (WIDTH - len(weeks) * STEP + STEP - CELL) / 2
    columns = []
    for i, week in enumerate(weeks):
        cells = "".join(
            f'<rect x="{left + i * STEP:.2f}" y="{TOP + day["weekday"] * STEP:.2f}" width="{CELL}" height="{CELL}" rx="2.6" fill="{SHADES[day["contributionLevel"]]}"/>'
            for day in week["contributionDays"]
        )
        columns.append(f'<g style="animation-delay:{i * 18}ms">{cells}</g>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" role="img" aria-label="{said}">
<style>g.days g{{animation:rise .9s cubic-bezier(.16,1,.3,1) both}}@keyframes rise{{from{{opacity:0;transform:translateY(6px)}}}}@media(prefers-reduced-motion:reduce){{g.days g{{animation:none}}}}</style>
<defs><linearGradient id="night" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1424"/><stop offset="1" stop-color="#06080d"/></linearGradient></defs>
<rect width="{WIDTH}" height="{height}" rx="14" fill="url(#night)"/>
<g fill="#ecedf1" transform="translate({(WIDTH - wide) / 2:.1f} 57) scale({size / 1000})">{title}</g>
<g class="days">{"".join(columns)}</g>
</svg>
"""


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1])
    out.write_text(draw(calendar()))
    print(f"{out}: {out.stat().st_size} bytes")
