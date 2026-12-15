#!/usr/bin/env python3
"""Draw the profile charts as SVG, in a dark and a light version.

A  contributions per week, last 52 weeks   (GraphQL contribution calendar)
S  the same calendar as squares, with a snake that eats the active days
B  commits by weekday and hour              (commits in the owner's repos, last 12 months)
C  language mix                             (bytes of code per language across the owner's repos)

Standard library only, so the GitHub Action needs no install step.

Environment:
  GH_TOKEN          token for the GitHub API (required for chart A, which uses GraphQL)
  INCLUDE_PRIVATE   "1" to also count private repos in B and C (needs a personal token);
                    only totals end up in the SVGs, never repo names or commit messages
  PROFILE_USER      GitHub login (default imam-db)
  TZ_OFFSET_HOURS   hours from UTC for chart B (default 7, WIB)
"""
import datetime as dt
import json
import os
import urllib.error
import urllib.request
from collections import Counter
from html import escape

USER = os.environ.get("PROFILE_USER", "imam-db")
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
INCLUDE_PRIVATE = os.environ.get("INCLUDE_PRIVATE") == "1"
TZ_HOURS = int(os.environ.get("TZ_OFFSET_HOURS", "7"))
TZ = dt.timezone(dt.timedelta(hours=TZ_HOURS))
TZ_LABEL = {7: "WIB", 8: "WITA", 9: "WIT"}.get(TZ_HOURS, f"UTC{TZ_HOURS:+d}")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "charts")
# Notebook outputs are counted in bytes and would drown out the code itself.
SKIP_LANGS = {"Jupyter Notebook"}

THEMES = {
    "dark": dict(bg="#060D0A", fg="#E8E8E8", muted="#8A8A8A", accent="#39FF8F"),
    "light": dict(bg="#F6F7F3", fg="#0B1410", muted="#5F5E5A", accent="#0E8A4A"),
}
MONO = "'DM Mono', SFMono-Regular, Consolas, 'Courier New', monospace"
SERIF = "'DM Serif Display', Georgia, 'Times New Roman', serif"


# ---------------------------------------------------------------- GitHub API

def api(url, body=None):
    if not url.startswith("http"):
        url = "https://api.github.com" + url
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-charts"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r), r.headers


def paged(path):
    items = []
    url = path + ("&" if "?" in path else "?") + "per_page=100"
    while url:
        data, headers = api(url)
        items += data
        url = None
        for part in (headers.get("Link") or "").split(","):
            if 'rel="next"' in part:
                url = part[part.find("<") + 1:part.find(">")]
    return items


def owned_repos():
    if INCLUDE_PRIVATE:
        repos = paged("/user/repos?affiliation=owner&visibility=all")
    else:
        repos = paged(f"/users/{USER}/repos?type=owner")
    return [r for r in repos if not r["fork"] and r["owner"]["login"].lower() == USER.lower()
            and (INCLUDE_PRIVATE or not r["private"])]


LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def contribution_calendar():
    """Weeks of days, as GitHub draws them: [(first day, [(date, weekday, count, level 0-4), ...]), ...]."""
    query = """query($login: String!) { user(login: $login) { contributionsCollection {
      contributionCalendar { weeks { firstDay contributionDays { date weekday contributionCount contributionLevel } } } } } }"""
    data, _ = api("https://api.github.com/graphql", {"query": query, "variables": {"login": USER}})
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(dt.date.fromisoformat(w["firstDay"]),
             [(dt.date.fromisoformat(d["date"]), d["weekday"], d["contributionCount"], LEVELS[d["contributionLevel"]])
              for d in w["contributionDays"]])
            for w in weeks]


def weekly_contributions(calendar):
    return [(first, sum(d[2] for d in days)) for first, days in calendar][-52:]


def commit_times(repos):
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%SZ")
    grid = Counter()
    for r in repos:
        try:
            commits = paged(f"/repos/{r['full_name']}/commits?author={USER}&since={since}")
        except urllib.error.HTTPError as e:
            if e.code in (409, 404):  # empty or unreachable repo
                continue
            raise
        for c in commits:
            when = dt.datetime.fromisoformat(c["commit"]["author"]["date"].replace("Z", "+00:00")).astimezone(TZ)
            grid[(when.weekday(), when.hour)] += 1
    return grid


def language_bytes(repos):
    total = Counter()
    for r in repos:
        langs, _ = api(f"/repos/{r['full_name']}/languages")
        for name, n in langs.items():
            if name not in SKIP_LANGS:
                total[name] += n
    return total


# ---------------------------------------------------------------- drawing

def svg(width, height, theme, title, body):
    t = THEMES[theme]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">
  <title>{escape(title)}</title>
  <style>
    .fg {{ fill: {t['fg']}; }} .muted {{ fill: {t['muted']}; }} .accent {{ fill: {t['accent']}; }}
    .mono {{ font-family: {MONO}; }} .serif {{ font-family: {SERIF}; }}
    .rule {{ stroke: {t['muted']}; stroke-opacity: .25; }}
    .draw {{ stroke-dasharray: 2400; animation: draw 2.2s ease-out .2s backwards; }}
    .rise {{ animation: rise .6s ease-out backwards; }}
    @keyframes draw {{ from {{ stroke-dashoffset: 2400; }} to {{ stroke-dashoffset: 0; }} }}
    @keyframes rise {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{ .draw, .rise {{ animation: none; }} }}
  </style>
  <rect width="{width}" height="{height}" rx="12" fill="{t['bg']}"/>
{body}
</svg>
"""


def header(x, title, subtitle):
    return (f'  <text class="serif fg" x="{x}" y="38" font-size="24">{escape(title)}</text>\n'
            f'  <text class="mono muted" x="{x}" y="60" font-size="12">{escape(subtitle)}</text>\n')


def chart_weekly(weeks, theme):
    t = THEMES[theme]
    W, H, left, right, top, bottom = 860, 260, 48, 24, 84, 36
    pw, ph = W - left - right, H - top - bottom
    values = [v for _, v in weeks]
    total, peak = sum(values), max(values) if values else 0
    ymax = max(peak, 1)
    n = max(len(values) - 1, 1)
    X = lambda i: left + i * pw / n
    Y = lambda v: top + ph - v / ymax * ph
    pts = [(X(i), Y(v)) for i, v in enumerate(values)]
    line = " ".join(("M" if i == 0 else "L") + f"{x:.1f} {y:.1f}" for i, (x, y) in enumerate(pts))
    area = line + f" L{pts[-1][0]:.1f} {top + ph} L{pts[0][0]:.1f} {top + ph} Z" if pts else ""

    body = header(left, "Contributions per week", f"last 52 weeks · {total:,} contributions · peak {peak} in one week")
    for frac in (0, .5, 1):
        y = top + ph - frac * ph
        body += f'  <line class="rule" x1="{left}" x2="{W - right}" y1="{y:.1f}" y2="{y:.1f}"/>\n'
        body += f'  <text class="mono muted" x="{left - 8}" y="{y + 4:.1f}" font-size="11" text-anchor="end">{round(frac * ymax)}</text>\n'
    seen = set()
    for i, (day, _) in enumerate(weeks):
        key = (day.year, day.month)
        if day.day <= 7 and key not in seen:
            seen.add(key)
            body += f'  <text class="mono muted" x="{X(i):.1f}" y="{H - 14}" font-size="11">{day.strftime("%b")}</text>\n'
    body += f'  <path class="rise" d="{area}" fill="{t["accent"]}" fill-opacity=".1" style="animation-delay:1.4s"/>\n'
    body += f'  <path class="draw" d="{line}" fill="none" stroke="{t["accent"]}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>\n'
    if values:
        i = values.index(peak)
        x, y = pts[i]
        anchor = "end" if x > W - 160 else "start"
        dx = -10 if anchor == "end" else 10
        body += f'  <circle class="rise accent" cx="{x:.1f}" cy="{y:.1f}" r="5" style="animation-delay:2.2s"/>\n'
        body += (f'  <text class="mono fg rise" x="{x + dx:.1f}" y="{y + 4:.1f}" font-size="12" text-anchor="{anchor}" '
                 f'style="animation-delay:2.3s">week of {weeks[i][0].strftime("%d %b")}</text>\n')
    return svg(W, H, theme, "Contributions per week, last 52 weeks", body)


def chart_hours(grid, theme):
    t = THEMES[theme]
    W, H, left, top, cell = 420, 260, 44, 82, 15
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    total = sum(grid.values())
    peak = max(grid.values()) if grid else 0
    body = header(16, "When I code", f"{total:,} commits by weekday and hour ({TZ_LABEL}), last 12 months")
    for d, name in enumerate(days):
        y = top + d * cell
        body += f'  <text class="mono muted" x="{left - 8}" y="{y + 11}" font-size="10" text-anchor="end">{name}</text>\n'
        for h in range(24):
            c = grid.get((d, h), 0)
            op = 0.07 if c == 0 else 0.2 + 0.8 * (c / peak) ** 0.7
            fill = t["muted"] if c == 0 else t["accent"]
            delay = (h * 7 + d) * 0.006
            body += (f'  <rect class="rise" x="{left + h * cell}" y="{y}" width="{cell - 2}" height="{cell - 2}" rx="2" '
                     f'fill="{fill}" fill-opacity="{op:.2f}" style="animation-delay:{delay:.2f}s"/>\n')
    for h in (0, 6, 12, 18):
        body += f'  <text class="mono muted" x="{left + h * cell}" y="{top + 7 * cell + 14}" font-size="10">{h:02d}:00</text>\n'
    if grid:
        (d, h), _ = grid.most_common(1)[0]
        body += (f'  <text class="mono fg" x="{left}" y="{H - 18}" font-size="12">most often: '
                 f'<tspan class="accent">{days[d]} {h:02d}:00</tspan></text>\n')
    lx = W - 16 - 5 * 14
    body += f'  <text class="mono muted" x="{lx - 6}" y="{H - 18}" font-size="10" text-anchor="end">less</text>\n'
    for k, op in enumerate((0.07, 0.3, 0.55, 0.8, 1)):
        fill = t["muted"] if k == 0 else t["accent"]
        body += f'  <rect x="{lx + k * 14}" y="{H - 28}" width="12" height="12" rx="2" fill="{fill}" fill-opacity="{op}"/>\n'
    body += f'  <text class="mono muted" x="{W - 16}" y="{H - 6}" font-size="10" text-anchor="end">more</text>\n'
    return svg(W, H, theme, "Commits by weekday and hour", body)


def chart_languages(langs, repo_count, theme):
    t = THEMES[theme]
    W, H, top, row = 420, 260, 84, 24
    total = sum(langs.values()) or 1
    top6 = langs.most_common(6)
    other = total - sum(n for _, n in top6)
    rows = [(name, n / total) for name, n in top6]
    if other > 0:
        rows.append(("Other", other / total))
    body = header(16, "Language mix", f"share of code across {repo_count} repos")
    bar_x, bar_w = 130, 230
    widest = max((p for _, p in rows), default=1)
    for i, (name, p) in enumerate(rows):
        y = top + i * row
        w = max(bar_w * p / widest, 2)
        op = 1 if i == 0 else max(0.35, 1 - i * 0.12)
        body += f'  <text class="mono fg" x="16" y="{y + 12}" font-size="12">{escape(name)}</text>\n'
        body += (f'  <rect class="rise" x="{bar_x}" y="{y + 1}" width="{w:.1f}" height="14" rx="2" fill="{t["accent"]}" '
                 f'fill-opacity="{op:.2f}" style="animation-delay:{i * 0.12:.2f}s"/>\n')
        body += f'  <text class="mono muted" x="{bar_x + w + 8:.1f}" y="{y + 12}" font-size="11">{p * 100:.0f}%</text>\n'
    return svg(W, H, theme, "Language mix across repos", body)


def blend(hex_fg, hex_bg, alpha):
    fg = [int(hex_fg[i:i + 2], 16) for i in (1, 3, 5)]
    bg = [int(hex_bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(f * alpha + b * (1 - alpha)):02x}" for f, b in zip(fg, bg))


def snake_route(targets):
    """greedy walk over the grid: always head for the nearest uneaten active day, one square at a time.
    Returns the squares visited and, for each eaten day, the step at which the head reaches it."""
    left = set(targets)
    pos = (0, 0)
    route, eaten = [pos], {}
    if pos in left:
        left.discard(pos)
        eaten[pos] = 0
    while left:
        goal = min(left, key=lambda c: (abs(c[0] - pos[0]) + abs(c[1] - pos[1]), c))
        while pos != goal:
            if pos[0] != goal[0]:
                pos = (pos[0] + (1 if goal[0] > pos[0] else -1), pos[1])
            else:
                pos = (pos[0], pos[1] + (1 if goal[1] > pos[1] else -1))
            route.append(pos)
            if pos in left:
                left.discard(pos)
                eaten[pos] = len(route) - 1
    return route, eaten


def chart_snake(calendar, theme):
    t = THEMES[theme]
    W, H, left, top, cell, size = 860, 236, 44, 84, 15, 12
    segments = 5
    days = {(wi, wd): (count, level) for wi, (_, week) in enumerate(calendar) for _, wd, count, level in week}
    total = sum(c for c, _ in days.values())
    route, eaten = snake_route([k for k, (_, level) in days.items() if level > 0])
    moves = max(len(route) - 1, 1)
    step = max(0.02, min(0.06, 45 / moves))
    loop = (moves + segments - 1) * step + 2.5
    empty = blend(t["muted"], t["bg"], 0.07)
    shade = {0: 0.07, 1: 0.3, 2: 0.55, 3: 0.8, 4: 1}

    body = header(16, "A year of contributions", f"{total:,} contributions · every square is a day · the snake eats the green ones")
    body += "  <style>@media (prefers-reduced-motion: reduce) { .snake, .bites { display: none; } }</style>\n"
    seen = set()
    for wi, (first, _) in enumerate(calendar):
        if first.day <= 7 and (first.year, first.month) not in seen:
            seen.add((first.year, first.month))
            body += f'  <text class="mono muted" x="{left + wi * cell}" y="{top - 8}" font-size="10">{first.strftime("%b")}</text>\n'
    for wd, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        body += f'  <text class="mono muted" x="{left - 8}" y="{top + wd * cell + 10}" font-size="10" text-anchor="end">{name}</text>\n'
    for (wi, wd), (count, level) in sorted(days.items()):
        fill = t["accent"] if level else t["muted"]
        body += (f'  <rect x="{left + wi * cell}" y="{top + wd * cell}" width="{size}" height="{size}" rx="2" '
                 f'fill="{fill}" fill-opacity="{shade[level]}"/>\n')
    body += '  <g class="bites">\n'
    for (wi, wd), i in sorted(eaten.items(), key=lambda kv: kv[1]):
        at = i * step / loop
        body += (f'    <rect x="{left + wi * cell}" y="{top + wd * cell}" width="{size}" height="{size}" rx="2" fill="{empty}" opacity="0">'
                 f'<animate attributeName="opacity" values="0;1" keyTimes="0;{at:.5f}" calcMode="discrete" dur="{loop:.2f}s" repeatCount="indefinite"/></rect>\n')
    body += "  </g>\n"
    # One path through the square centres; straight runs are merged, which keeps the file small.
    pts = [(left + wi * cell + size / 2, top + wd * cell + size / 2) for wi, wd in route]
    keep = [pts[0]] + [b for a, b, c in zip(pts, pts[1:], pts[2:])
                       if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1])] + [pts[-1]]
    path = "M" + " L".join(f"{x:g} {y:g}" for x, y in keep)
    body += '  <g class="snake">\n'
    for k in reversed(range(segments)):
        start, end = k * step / loop, (k * step + moves * step) / loop
        if k == 0:
            timing = f'keyPoints="0;1;1" keyTimes="0;{end:.5f};1"'
        else:
            timing = f'keyPoints="0;0;1;1" keyTimes="0;{start:.5f};{end:.5f};1"'
        r = size / 2 - (0 if k == 0 else 1)
        body += (f'    <rect x="{-r}" y="{-r}" width="{2 * r}" height="{2 * r}" rx="3" fill="{t["accent"]}" opacity="{1 - k * 0.15:.2f}">'
                 f'<animateMotion path="{path}" dur="{loop:.2f}s" repeatCount="indefinite" calcMode="linear" {timing}/></rect>\n')
    body += "  </g>\n"
    lx = W - 16 - 5 * 14
    body += f'  <text class="mono muted" x="{lx - 6}" y="{H - 14}" font-size="10" text-anchor="end">less</text>\n'
    for k in range(5):
        fill = t["muted"] if k == 0 else t["accent"]
        body += f'  <rect x="{lx + k * 14}" y="{H - 24}" width="12" height="12" rx="2" fill="{fill}" fill-opacity="{shade[k]}"/>\n'
    body += f'  <text class="mono muted" x="{left}" y="{H - 14}" font-size="10">{len(eaten)} active days eaten, {moves:,} squares crawled</text>\n'
    return svg(W, H, theme, "Contribution calendar with a snake eating the active days", body)


def main():
    os.makedirs(OUT, exist_ok=True)
    repos = owned_repos()
    calendar = contribution_calendar()
    weeks = weekly_contributions(calendar)
    grid = commit_times(repos)
    langs = language_bytes(repos)
    for theme in THEMES:
        for name, content in (("contributions", chart_weekly(weeks, theme)),
                              ("snake", chart_snake(calendar, theme)),
                              ("hours", chart_hours(grid, theme)),
                              ("languages", chart_languages(langs, len(repos), theme))):
            with open(os.path.join(OUT, f"{name}-{theme}.svg"), "w", encoding="utf-8", newline="\n") as f:
                f.write(content)
    print(f"repos={len(repos)} private={'yes' if INCLUDE_PRIVATE else 'no'} "
          f"weeks={len(weeks)} commits={sum(grid.values())} languages={len(langs)}")


if __name__ == "__main__":
    main()
