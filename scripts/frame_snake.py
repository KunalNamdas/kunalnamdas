#!/usr/bin/env python3
"""Puts the Platane/snk contribution snake inside the profile's red/black frame.

    python scripts/frame_snake.py dist/snake.svg profile/snake.svg
"""
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
raw = open(src, encoding="utf-8").read()
m = re.search(r"<svg\b([^>]*)>", raw)
attrs = m.group(1)
vb = re.search(r'viewBox="([^"]+)"', attrs)
_, _, vw, vh = (float(v) for v in vb.group(1).split()) if vb else (0, 0, 880, 192)
inner = raw[m.end(): raw.rfind("</svg>")]

W = 1200
pad_x, top, bottom = 40, 62, 34
iw = W - 2 * pad_x
ih = iw * vh / vw
H = int(top + ih + bottom)
RED = "#e10600"
corners = "".join(
    f'<path d="M{x} {y + dy * 22}V{y}H{x + dx * 22}" fill="none" stroke="{RED}" stroke-width="2"/>'
    for x, y, dx, dy in [(10, 10, 1, 1), (W - 10, 10, -1, 1), (10, H - 10, 1, -1), (W - 10, H - 10, -1, -1)]
)
out = (
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
    f'aria-label="Contribution graph eaten by a red snake"><title>Contribution graph eaten by a red snake</title>'
    f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="#050505" stroke="{RED}" stroke-opacity="0.35"/>'
    f"{corners}"
    f'<text x="40" y="44" font-family="Consolas,Menlo,monospace" font-size="14" fill="#a1a1aa" letter-spacing="2">'
    f"CONTRIBUTION GRAPH · LAST 12 MONTHS</text>"
    f'<svg x="{pad_x}" y="{top}" width="{iw}" height="{ih:.0f}" viewBox="{vb.group(1) if vb else f"0 0 {vw} {vh}"}">{inner}</svg>'
    "</svg>\n"
)
open(dst, "w", encoding="utf-8", newline="\n").write(out)
print("framed", dst, W, H)
