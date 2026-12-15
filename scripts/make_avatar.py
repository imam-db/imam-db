"""Draw the GitHub avatar: a 24-hour clock of real commit activity (weekday rings) with "v." in the centre.

Reads the cell intensities from imam-db/assets/charts/hours-dark.svg (7 weekdays x 24 hours,
drawn by render_charts.py from 4,318 commits incl. private repos) and writes avatar.svg + avatar.html.
"""
import math
import re
import sys

src, out_dir = sys.argv[1], sys.argv[2]
svg = open(src, encoding="utf-8").read()
cells = re.findall(r'<rect class="rise" x="[^"]+" y="[^"]+" width="13" height="13" rx="2" fill="(#[0-9A-Fa-f]{6})" fill-opacity="([0-9.]+)"', svg)
assert len(cells) == 168, len(cells)
MUTED = "#8A8A8A"
# value 0..1: zero cells are drawn muted; others use opacity 0.2 + 0.8 * v
grid = [[0.0] * 24 for _ in range(7)]
for i, (fill, op) in enumerate(cells):
    d, h = divmod(i, 24)
    grid[d][h] = 0.0 if fill.upper() == MUTED else (float(op) - 0.2) / 0.8

BG, FG, ACCENT = "#060D0A", "#E8E8E8", "#39FF8F"
S = 1000
C = S / 2
inner, ring, gap = 190, 34, 5   # Monday innermost, Sunday outermost


def arc(r0, r1, a0, a1):
    p = lambda r, a: f"{C + r * math.cos(a):.2f} {C + r * math.sin(a):.2f}"
    return f"M{p(r0, a0)} A{r0} {r0} 0 0 1 {p(r0, a1)} L{p(r1, a1)} A{r1} {r1} 0 0 0 {p(r1, a0)} Z"


parts = [f'<rect width="{S}" height="{S}" fill="{BG}"/>']
for d in range(7):
    r0 = inner + d * (ring + gap)
    r1 = r0 + ring
    for h in range(24):
        pad = 0.012
        a0 = h / 24 * 2 * math.pi - math.pi / 2 + pad
        a1 = (h + 1) / 24 * 2 * math.pi - math.pi / 2 - pad
        v = grid[d][h]
        if v <= 0:
            fill, op = MUTED, 0.09
        else:
            fill, op = ACCENT, 0.12 + 0.88 * v ** 1.8
        parts.append(f'<path d="{arc(r0, r1, a0, a1)}" fill="{fill}" fill-opacity="{op:.2f}"/>')
parts.append(f'<text x="{C - 20}" y="{C + 72}" text-anchor="middle" font-family="\'DM Serif Display\', Georgia, serif" '
             f'font-size="230" fill="{FG}">v</text>')
parts.append(f'<circle cx="{C + 70}" cy="{C + 57}" r="20" fill="{ACCENT}"/>')
body = "\n  ".join(parts)
avatar = f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}">\n  {body}\n</svg>\n'
open(f"{out_dir}/avatar.svg", "w", encoding="utf-8").write(avatar)
open(f"{out_dir}/avatar.html", "w", encoding="utf-8").write(
    '<!DOCTYPE html><html><head><meta charset="utf-8">'
    '<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display&display=swap" rel="stylesheet">'
    '<style>html,body{margin:0;background:#060D0A}svg{display:block}</style></head><body>'
    + avatar + "</body></html>")
peak = max((grid[d][h], d, h) for d in range(7) for h in range(24))
print("ok; busiest", ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][peak[1]], f"{peak[2]:02d}:00")
