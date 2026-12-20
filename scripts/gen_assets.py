#!/usr/bin/env python3
"""Generates the animated red/black SVG assets for Kunal Namdas' GitHub profile README.

Pure SVG + CSS/SMIL (no JavaScript, no external fonts or requests), so everything
animates inside GitHub's <img> sandbox. Same look as https://kunalnamdas.github.io.
Motion stops for visitors who prefer reduced motion.

    python scripts/gen_assets.py            # writes ./assets
"""
import html
import math
import os
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
os.makedirs(OUT, exist_ok=True)

SITE = "https://kunalnamdas.github.io"
BG, PANEL, PANEL2 = "#050505", "#0b0b0d", "#111114"
RED, RED2, REDL = "#e10600", "#ff2a2a", "#ff5a5a"
TEXT, MUTED, DIM, LINE = "#f4f4f5", "#a1a1aa", "#5b5b63", "#26262b"
ORANGE, AMBER, GREEN = "#ff7a1a", "#f5b400", "#3ddc84"
MONO = ("'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'SFMono-Regular',Menlo,"
        "'DejaVu Sans Mono','Liberation Mono','Courier New',monospace")
SANS = "'Space Grotesk','Inter','Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif"
CW = 0.6  # monospace advance width (em)

SHIELD = "M32 4 L54 11.5 V31 C54 45 44.5 54.5 32 60 C19.5 54.5 10 45 10 31 V11.5 Z"
BARS = "M17.5 17 V41 M27.5 17 L19.5 29 L27.5 41"
SLASH = "M34.5 41 V17 L46 41 V17"


def esc(s):
    return html.escape(s, quote=True)


def mono_w(text, size):
    return len(text) * size * CW


def svg(w, h, body, css="", title=""):
    base = (
        f"text{{font-family:{MONO}}}"
        ".sans{font-family:" + SANS + "}"
        "@media (prefers-reduced-motion: reduce){*{animation:none!important}.mo{display:none}}"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
        f"<style>{base}{css}</style>{body}</svg>\n"
    )


def defs_common(uid):
    return f"""<defs>
<pattern id="{uid}g" width="40" height="40" patternUnits="userSpaceOnUse">
<path d="M40 0H0V40" fill="none" stroke="#ffffff" stroke-opacity="0.045"/></pattern>
<radialGradient id="{uid}glow"><stop offset="0" stop-color="{RED}" stop-opacity="0.45"/>
<stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>
<linearGradient id="{uid}txt" x1="0" x2="1"><stop offset="0" stop-color="{REDL}"/>
<stop offset="1" stop-color="{RED}"/></linearGradient>
<linearGradient id="{uid}scan" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{RED}" stop-opacity="0"/>
<stop offset="1" stop-color="{RED}" stop-opacity="0.25"/></linearGradient>
<filter id="{uid}blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>
</defs>"""


def frame(w, h, uid, glow=None, radius=18):
    g = ""
    if glow:
        gx, gy, gr = glow
        g = f'<circle cx="{gx}" cy="{gy}" r="{gr}" fill="url(#{uid}glow)"/>'
    corners = ""
    L = 22
    for x, y, dx, dy in [(10, 10, 1, 1), (w - 10, 10, -1, 1), (10, h - 10, 1, -1), (w - 10, h - 10, -1, -1)]:
        corners += f'<path d="M{x} {y + dy * L}V{y}H{x + dx * L}" fill="none" stroke="{RED}" stroke-width="2"/>'
    return (
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{radius}" fill="{BG}"/>'
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{radius}" fill="url(#{uid}g)"/>'
        f"{g}"
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{radius}" fill="none" stroke="{RED}" stroke-opacity="0.35"/>'
        f"{corners}"
    )


def scanline(w, h, uid, dur=6):
    return (
        f'<g class="mo"><rect x="2" y="0" width="{w - 4}" height="70" fill="url(#{uid}scan)" opacity="0.5">'
        f'<animate attributeName="y" values="-70;{h}" dur="{dur}s" repeatCount="indefinite"/></rect></g>'
    )


def logo(x, y, scale, uid):
    sw = 4.2
    return f"""<g transform="translate({x} {y}) scale({scale})">
<path d="{SHIELD}" fill="{RED}" fill-opacity="0.12" stroke="{RED}" stroke-width="{sw}" stroke-linejoin="round"
 stroke-dasharray="190" class="draw"/>
<path d="{BARS}" fill="none" stroke="{TEXT}" stroke-width="{sw}" stroke-linecap="square"/>
<path d="{SLASH}" fill="none" stroke="{RED2}" stroke-width="{sw}" stroke-linecap="square"/>
</g>"""


def typing(x, y, size, phrases, slot, color, cursor=True, char_t=0.065, del_t=0.025, uid="t"):
    """Cycles phrases with a typed/deleted effect using SMIL (discrete clip width)."""
    n = len(phrases)
    T = slot * n
    out = []
    for i, p in enumerate(phrases):
        start = i * slot
        cw = size * CW
        pts = [(0.0, 0.0)]
        t = start
        for k in range(1, len(p) + 1):
            t += char_t
            pts.append((t, k * cw))
        hold_end = start + slot - (len(p) * del_t) - 0.25
        t = max(t + 0.6, hold_end)
        for k in range(len(p) - 1, -1, -1):
            t += del_t
            pts.append((t, k * cw))
        if i < n - 1:
            pts.append(((i + 1) * slot, 0.0))  # hand over: this phrase and its cursor switch off
        # make keyTimes strictly increasing and normalised
        times, vals = [], []
        for tt, vv in pts:
            kt = min(tt / T, 0.9999)
            if times and kt <= times[-1]:
                kt = times[-1] + 1e-5
            times.append(kt)
            vals.append(vv)
        if times[0] != 0:
            times[0] = 0.0
        kt = ";".join(f"{v:.5f}" for v in times)
        vw = ";".join(f"{v:.1f}" for v in vals)
        vx = ";".join(f"{x + v + 2:.1f}" for v in vals)
        cid = f"{uid}c{i}"
        out.append(
            f'<clipPath id="{cid}"><rect x="{x}" y="{y - size}" height="{size * 1.4}" width="0">'
            f'<animate attributeName="width" values="{vw}" keyTimes="{kt}" dur="{T}s" calcMode="discrete" repeatCount="indefinite"/>'
            f"</rect></clipPath>"
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" clip-path="url(#{cid})">{esc(p)}</text>'
        )
        if cursor:
            out.append(
                f'<rect x="{x + 2}" y="{y - size * 0.85}" width="{size * 0.55:.1f}" height="{size * 1.05:.1f}" fill="{RED2}" opacity="0">'
                f'<animate attributeName="x" values="{vx}" keyTimes="{kt}" dur="{T}s" calcMode="discrete" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="{";".join("1" if (start / T) <= v < ((i + 1) * slot / T) else "0" for v in times)}" '
                f'keyTimes="{kt}" dur="{T}s" calcMode="discrete" repeatCount="indefinite"/></rect>'
            )
    return "".join(out)


def radar(cx, cy, r, uid, labels=None, core="LLM", packets=True, label_size=13):
    """Mini attack-surface map: rings, sweep, spokes with packets, LLM core."""
    labels = labels or []
    s = []
    for rr, op, dash in [(r, 0.08, ""), (r * 0.94, 0.45, "2 10"), (r * 0.74, 0.07, "4 6"), (r * 0.48, 0.08, "")]:
        stroke = RED if dash == "2 10" else "#ffffff"
        cls = ' class="spin-slow"' if dash == "2 10" else ""
        d = f' stroke-dasharray="{dash}"' if dash else ""
        s.append(f'<circle{cls} cx="{cx}" cy="{cy}" r="{rr:.1f}" fill="none" stroke="{stroke}" stroke-opacity="{op}"{d}/>')
    a = math.radians(40)
    ex, ey = cx + r * math.sin(a), cy - r * math.cos(a)
    s.append(
        f'<g class="spin"><path d="M{cx} {cy}L{cx} {cy - r}A{r} {r} 0 0 1 {ex:.1f} {ey:.1f}Z" fill="{RED}" fill-opacity="0.13"/>'
        f'<line x1="{cx}" y1="{cy}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{REDL}" stroke-opacity="0.6"/></g>'
    )
    for i, (lab, ang) in enumerate(labels):
        rad = math.radians(ang)
        ox, oy = cx + r * math.sin(rad), cy - r * math.cos(rad)
        ix, iy = cx + r * 0.24 * math.sin(rad), cy - r * 0.24 * math.cos(rad)
        nx, ny = cx + r * 0.74 * math.sin(rad), cy - r * 0.74 * math.cos(rad)
        path = f"M{ox:.1f} {oy:.1f}L{ix:.1f} {iy:.1f}"
        s.append(f'<path d="{path}" stroke="{RED}" stroke-opacity="0.25" stroke-dasharray="3 5"/>')
        if packets:
            s.append(
                f'<g class="mo"><circle r="7" fill="{RED}" opacity="0.5" filter="url(#{uid}blur)">'
                f'<animateMotion dur="3.2s" begin="{i * 0.55:.2f}s" repeatCount="indefinite" path="{path}"/></circle>'
                f'<circle r="3" fill="{REDL}"><animateMotion dur="3.2s" begin="{i * 0.55:.2f}s" repeatCount="indefinite" path="{path}"/></circle></g>'
            )
        w = len(lab) * label_size * CW + 30
        s.append(
            f'<rect x="{nx - w / 2:.1f}" y="{ny - label_size - 2:.1f}" width="{w:.1f}" height="{label_size * 2 + 4}" rx="8" fill="{PANEL}" stroke="{RED}" stroke-opacity="0.5"/>'
            f'<circle cx="{nx - w / 2 + 12:.1f}" cy="{ny:.1f}" r="3.2" fill="{REDL}" class="blink" style="animation-delay:{i * 0.3:.1f}s"/>'
            f'<text x="{nx - w / 2 + 21:.1f}" y="{ny + label_size * 0.36:.1f}" font-size="{label_size}" fill="{TEXT}">{esc(lab)}</text>'
        )
    cr = r * 0.17
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{r * 0.42:.1f}" fill="url(#{uid}glow)"/>')
    s.append(
        f'<g class="mo"><circle cx="{cx}" cy="{cy}" r="{cr:.1f}" fill="none" stroke="{REDL}" stroke-width="1.5">'
        f'<animate attributeName="r" values="{cr:.1f};{r * 0.45:.1f}" dur="2.4s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.7;0" dur="2.4s" repeatCount="indefinite"/></circle></g>'
    )
    pin = cr * 1.25
    for d in (-0.55, -0.18, 0.18, 0.55):
        o = d * cr * 1.6
        s.append(
            f'<g stroke="{RED}" stroke-width="2"><line x1="{cx + o:.1f}" y1="{cy - pin:.1f}" x2="{cx + o:.1f}" y2="{cy - cr:.1f}"/>'
            f'<line x1="{cx + o:.1f}" y1="{cy + cr:.1f}" x2="{cx + o:.1f}" y2="{cy + pin:.1f}"/>'
            f'<line x1="{cx - pin:.1f}" y1="{cy + o:.1f}" x2="{cx - cr:.1f}" y2="{cy + o:.1f}"/>'
            f'<line x1="{cx + cr:.1f}" y1="{cy + o:.1f}" x2="{cx + pin:.1f}" y2="{cy + o:.1f}"/></g>'
        )
    s.append(
        f'<rect x="{cx - cr:.1f}" y="{cy - cr:.1f}" width="{cr * 2:.1f}" height="{cr * 2:.1f}" rx="{cr * 0.3:.1f}" fill="#0b0b0d" stroke="{RED}" stroke-width="1.5"/>'
        f'<text x="{cx}" y="{cy + cr * 0.2:.1f}" text-anchor="middle" font-size="{cr * 0.55:.1f}" font-weight="700" fill="#fff">{esc(core)}</text>'
        f'<text x="{cx}" y="{cy + cr * 0.62:.1f}" text-anchor="middle" font-size="{cr * 0.2:.1f}" letter-spacing="2" fill="{REDL}">TARGET</text>'
    )
    return "".join(s)


RADAR_CSS = (
    ".spin{transform-box:view-box;animation:spin 9s linear infinite}"
    ".spin-slow{transform-box:view-box;animation:spin 80s linear infinite reverse}"
    "@keyframes spin{to{transform:rotate(360deg)}}"
    ".blink{animation:blink 1.6s ease-in-out infinite}@keyframes blink{50%{opacity:.25}}"
)


def spin_origin(cx, cy):
    return f".spin,.spin-slow{{transform-origin:{cx}px {cy}px}}"


# ───────────────────────────────── header ─────────────────────────────────
def header():
    W, H, u = 1200, 430, "h"
    cx, cy, r = 985, 225, 165
    roles = [
        "LLM Penetration Tester",
        "AI Red Teamer",
        "Agentic AI & MCP Security",
        "Red Team Operator",
        "Web, API & Cloud Pentester",
    ]
    body = defs_common(u) + frame(W, H, u, glow=(cx, cy, 330)) + scanline(W, H, u)
    body += (
        f'<circle cx="38" cy="40" r="5" fill="{RED2}" class="blink"/>'
        f'<text x="52" y="45" font-size="14" fill="{MUTED}">REC · kunal@kn:~ · session 0x4B4E</text>'
        f'<text x="{W - 40}" y="45" font-size="14" fill="{REDL}" text-anchor="end">TARGET CLASS: AI / LLM SYSTEMS</text>'
    )
    body += logo(48, 108, 1.75, u)
    body += (
        f'<g class="glitch"><text x="178" y="178" class="sans" font-size="76" font-weight="700" fill="{RED2}" opacity="0.55">KUNAL NAMDAS</text></g>'
        f'<text x="175" y="175" class="sans" font-size="76" font-weight="700" fill="{TEXT}" letter-spacing="-1">KUNAL NAMDAS</text>'
        f'<text x="178" y="214" font-size="17" fill="{REDL}" letter-spacing="3.5">AI &amp; LLM SECURITY · AI RED TEAMING · PENTESTING</text>'
        f'<text x="48" y="282" class="sans" font-size="38" font-weight="700" fill="{TEXT}">Securing AI. '
        f'<tspan fill="url(#{u}txt)">Simulating adversaries.</tspan></text>'
    )
    prompt = "kunal@kn:~$ whoami → "
    body += (
        f'<text x="48" y="336" font-size="20"><tspan fill="{GREEN}">kunal@kn</tspan>'
        f'<tspan fill="{MUTED}">:~$ whoami → </tspan></text>'
    )
    body += typing(48 + mono_w(prompt, 20), 336, 20, roles, 3.6, TEXT, uid=u)
    chips = ["● AVAILABLE FOR ENGAGEMENTS", "MAHARASHTRA, INDIA", "kunalnamdas.github.io"]
    x = 48
    for i, c in enumerate(chips):
        w = mono_w(c, 13) + 28
        col = REDL if i == 0 else MUTED
        body += (
            f'<rect x="{x}" y="368" width="{w:.0f}" height="30" rx="15" fill="{RED}" fill-opacity="{0.12 if i == 0 else 0.04}" '
            f'stroke="{RED if i == 0 else LINE}" stroke-opacity="{0.6 if i == 0 else 1}"/>'
            f'<text x="{x + 14}" y="388" font-size="13" fill="{col}">{esc(c)}</text>'
        )
        x += w + 12
    body += radar(cx, cy, r, u, [("Prompts", 300), ("RAG", 0), ("Agents", 60), ("MCP", 120), ("APIs", 180), ("Cloud", 240)], label_size=12)
    css = RADAR_CSS + spin_origin(cx, cy) + (
        ".draw{animation:draw 2.4s ease-out both}@keyframes draw{from{stroke-dashoffset:190}to{stroke-dashoffset:0}}"
        ".glitch{animation:glitch 5s steps(1) infinite}"
        "@keyframes glitch{0%,86%,100%{transform:translate(0,0);opacity:0}"
        "87%{transform:translate(-4px,2px);opacity:1}89%{transform:translate(5px,-2px);opacity:1}"
        "91%{transform:translate(-2px,0);opacity:1}93%{opacity:0}}"
    )
    return svg(W, H, body, css, "Kunal Namdas — AI & LLM Security, AI Red Teaming, Penetration Testing. Securing AI. Simulating adversaries.")


# ───────────────────────────────── ticker ─────────────────────────────────
def ticker():
    W, H, u = 1200, 54, "k"
    items = [
        "350+ PENETRATION TESTS & SECURITY ASSESSMENTS",
        "5.0★ ON EVERY RATED CLIENT REVIEW",
        "CRTOM — RED TEAM LEADERS",
        "NASA VDP LETTER OF APPRECIATION",
        "OWASP LLM TOP 10 · MITRE ATT&CK · MITRE ATLAS",
        "MANUAL-FIRST TESTING",
        "FREE RETEST",
        "NDA BY DEFAULT",
    ]
    line = "   ✦   ".join(items) + "   ✦   "
    fs = 15
    lw = mono_w(line, fs)
    body = defs_common(u) + f'<rect width="{W}" height="{H}" rx="12" fill="{PANEL}"/>'
    body += f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="none" stroke="{RED}" stroke-opacity="0.4"/>'
    body += (
        f'<clipPath id="kclip"><rect x="150" y="0" width="{W - 150}" height="{H}"/></clipPath>'
        f'<g clip-path="url(#kclip)"><g class="roll">'
        f'<text x="160" y="33" font-size="{fs}" fill="{TEXT}" xml:space="preserve">{esc(line)}</text>'
        f'<text x="{160 + lw:.1f}" y="33" font-size="{fs}" fill="{TEXT}" xml:space="preserve">{esc(line)}</text>'
        f"</g></g>"
        f'<rect x="10" y="11" width="128" height="32" rx="7" fill="{RED}"/>'
        f'<circle cx="28" cy="27" r="5" fill="#fff" class="blink"/>'
        f'<text x="40" y="32" font-size="14" font-weight="700" fill="#fff">LIVE FEED</text>'
    )
    dur = lw / 70
    css = (
        f".roll{{animation:roll {dur:.1f}s linear infinite}}@keyframes roll{{to{{transform:translateX(-{lw:.1f}px)}}}}"
        ".blink{animation:blink 1.2s ease-in-out infinite}@keyframes blink{50%{opacity:.2}}"
    )
    return svg(W, H, body, css, "Live feed: " + " · ".join(items))


# ───────────────────────────────── engage ─────────────────────────────────
def engage():
    W, H, u = 1200, 560, "e"
    cx, cy, r = 285, 290, 225
    body = defs_common(u) + frame(W, H, u, glow=(cx, cy, 300))
    body += f'<text x="40" y="52" font-size="14" fill="{MUTED}" letter-spacing="2">ATTACK SURFACE MAP · AI APPLICATION</text>'
    body += radar(cx, cy, r, u, [("Prompts", 300), ("RAG", 0), ("Agents", 60), ("MCP tools", 120), ("APIs", 180), ("Cloud", 240)], label_size=14)
    # terminal
    tx, ty, tw, th = 590, 70, 570, 440
    body += (
        f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="14" fill="{PANEL}" stroke="{LINE}"/>'
        f'<rect x="{tx}" y="{ty}" width="{tw}" height="40" rx="14" fill="{PANEL2}"/>'
        f'<rect x="{tx}" y="{ty + 26}" width="{tw}" height="14" fill="{PANEL2}"/>'
        f'<line x1="{tx}" y1="{ty + 40}" x2="{tx + tw}" y2="{ty + 40}" stroke="{LINE}"/>'
        f'<circle cx="{tx + 22}" cy="{ty + 20}" r="6" fill="{RED}"/><circle cx="{tx + 42}" cy="{ty + 20}" r="6" fill="#3f3f46"/>'
        f'<circle cx="{tx + 62}" cy="{ty + 20}" r="6" fill="#3f3f46"/>'
        f'<text x="{tx + 84}" y="{ty + 25}" font-size="13" fill="{MUTED}">kunal · llm-engagement KN-DEMO</text>'
        f'<rect x="{tx + tw - 74}" y="{ty + 9}" width="58" height="22" rx="11" fill="{RED}" fill-opacity="0.15" stroke="{RED}"/>'
        f'<circle cx="{tx + tw - 60}" cy="{ty + 20}" r="4" fill="{RED2}" class="blink"/>'
        f'<text x="{tx + tw - 51}" y="{ty + 25}" font-size="12" fill="{REDL}">LIVE</text>'
    )
    lines = [
        ("$ kn-llm-probe --target chat.client.example", TEXT, True),
        ("› 3 tools · RAG over docs · 2 MCP servers", MUTED, False),
        ("[CRITICAL] Indirect prompt injection via PDF", RED2, False),
        ("[HIGH]     Agent tool call exfiltrates tickets", ORANGE, False),
        ("[HIGH]     System prompt + API key disclosed", ORANGE, False),
        ("[MEDIUM]   No limit on /chat token spend", AMBER, False),
        ("✓ mapped: LLM01 · LLM02 · LLM06 · LLM07 · LLM10", GREEN, False),
        ("$ kn-report --retest", TEXT, True),
        ("✓ 4/4 fixed · retest letter issued", GREEN, False),
    ]
    T = 16.0
    t = 0.4
    fs = 15.5
    for i, (txt, col, typed) in enumerate(lines):
        y = ty + 80 + i * 38
        x = tx + 24
        dur_type = len(txt) * 0.045 if typed else 0.05
        on, full = t, t + dur_type
        end = T - 0.6
        k = lambda v: f"{v / T:.4f}"
        cid = f"el{i}"
        w = mono_w(txt, fs) + 6
        body += (
            f'<clipPath id="{cid}"><rect x="{x}" y="{y - fs}" height="{fs * 1.5}" width="0">'
            f'<animate attributeName="width" values="0;0;{w:.0f};{w:.0f};0" keyTimes="0;{k(on)};{k(full)};{k(end)};1" '
            f'dur="{T}s" repeatCount="indefinite"/></rect></clipPath>'
            f'<text x="{x}" y="{y}" font-size="{fs}" fill="{col}" clip-path="url(#{cid})" xml:space="preserve">{esc(txt)}</text>'
        )
        t = full + (0.55 if typed else 0.45)
    body += (
        f'<line x1="{tx}" y1="{ty + th - 40}" x2="{tx + tw}" y2="{ty + th - 40}" stroke="{LINE}"/>'
        f'<text x="{tx + 24}" y="{ty + th - 15}" font-size="12" fill="{DIM}">Illustrative demo · fictional target · real methodology</text>'
    )
    css = RADAR_CSS + spin_origin(cx, cy)
    return svg(W, H, body, css, "Attack surface map of an AI application (prompts, RAG, agents, MCP tools, APIs, cloud) and a live LLM engagement terminal finding prompt injection, data exfiltration and key disclosure, then a verified retest.")


# ───────────────────────────────── impact ─────────────────────────────────
def impact():
    W, H, u = 1200, 230, "i"
    stats = [
        ("350+", "Penetration tests &", "security assessments"),
        ("5.0★", "On every rated", "client review"),
        ("14", "Open-source security", "projects"),
        ("100%", "Findings manually", "verified"),
    ]
    body = defs_common(u) + frame(W, H, u)
    cw = (W - 80 - 3 * 20) / 4
    for i, (num, a, b) in enumerate(stats):
        x = 40 + i * (cw + 20)
        d = i * 0.35
        body += (
            f'<g class="card" style="animation-delay:{d:.2f}s">'
            f'<rect x="{x:.0f}" y="32" width="{cw:.0f}" height="166" rx="14" fill="{PANEL}" stroke="{LINE}"/>'
            f'<rect x="{x:.0f}" y="32" width="{cw:.0f}" height="166" rx="14" fill="none" stroke="{RED}" class="pulse" style="animation-delay:{d:.2f}s"/>'
            f'<text x="{x + 24:.0f}" y="106" class="sans" font-size="54" font-weight="700" fill="url(#{u}txt)">{esc(num)}</text>'
            f'<text x="{x + 24:.0f}" y="144" font-size="15" fill="{TEXT}">{esc(a)}</text>'
            f'<text x="{x + 24:.0f}" y="166" font-size="15" fill="{MUTED}">{esc(b)}</text>'
            f'<rect x="{x + 24:.0f}" y="180" width="{cw - 48:.0f}" height="3" rx="1.5" fill="{LINE}"/>'
            f'<rect x="{x + 24:.0f}" y="180" width="{cw - 48:.0f}" height="3" rx="1.5" fill="{RED}" class="bar" style="animation-delay:{d + 0.3:.2f}s"/>'
            f"</g>"
        )
    css = (
        ".card{animation:rise .9s cubic-bezier(.2,.8,.2,1) both}@keyframes rise{from{opacity:0;transform:translateY(14px)}}"
        ".bar{transform-box:fill-box;transform-origin:left;animation:bar 1.6s ease-out both}@keyframes bar{from{transform:scaleX(0)}}"
        ".pulse{animation:pulse 3.2s ease-in-out infinite}@keyframes pulse{0%,100%{stroke-opacity:.15}50%{stroke-opacity:.7}}"
    )
    return svg(W, H, body, css, "350+ penetration tests and security assessments · 5.0 on every rated client review · 14 open-source security projects · 100% of findings manually verified")


# ───────────────────────────────── service cards ─────────────────────────────────
ICONS = {
    "chip": '<rect x="-14" y="-14" width="28" height="28" rx="5"/><path d="M-6 -20v6M6 -20v6M-6 14v6M6 14v6M-20 -6h6M-20 6h6M14 -6h6M14 6h6"/>',
    "target": '<circle r="17"/><circle r="9"/><path d="M0 -24v10M0 14v10M-24 0h10M14 0h10"/>',
    "agent": '<circle cy="-8" r="7"/><path d="M-14 16c2-9 8-13 14-13s12 4 14 13"/><path d="M14 -16l6-6M20 -22v6M20 -22h-6"/>',
    "db": '<ellipse cy="-12" rx="15" ry="6"/><path d="M-15 -12v24c0 3 7 6 15 6s15-3 15-6v-24M-15 0c0 3 7 6 15 6s15-3 15-6"/>',
    "skull": '<path d="M-14 4v-6a14 14 0 0 1 28 0v6l-4 4v8h-20v-8z"/><circle cx="-6" cy="0" r="3"/><circle cx="6" cy="0" r="3"/>',
    "globe": '<circle r="17"/><path d="M-17 0h34M0 -17c-8 8-8 26 0 34M0 -17c8 8 8 26 0 34"/>',
    "net": '<circle cy="-14" r="5"/><circle cx="-14" cy="12" r="5"/><circle cx="14" cy="12" r="5"/><path d="M0 -9v8M0 -1l-11 9M0 -1l11 9"/>',
    "cloud": '<path d="M-14 12h28a9 9 0 0 0 0-18a13 13 0 0 0-25-3a8 8 0 0 0-3 21z"/>',
    "phone": '<rect x="-11" y="-18" width="22" height="36" rx="4"/><path d="M-4 12h8"/>',
    "code": '<path d="M-8 -12l-12 12l12 12M8 -12l12 12l-12 12M4 -16l-8 32"/>',
}


def card(name, icon, title, lines, tag):
    W, H, u = 590, 178, "c" + name.replace("-", "")[:6]
    body = defs_common(u) + frame(W, H, u, radius=16)
    body += (
        f'<g class="mo"><rect x="2" y="2" width="90" height="{H - 4}" fill="url(#{u}sweep)"/></g>'
        f'<circle cx="62" cy="64" r="34" fill="{RED}" fill-opacity="0.1" stroke="{RED}" stroke-opacity="0.5"/>'
        f'<g transform="translate(62 64)" fill="none" stroke="{REDL}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{ICONS[icon]}</g>'
        f'<text x="116" y="58" class="sans" font-size="25" font-weight="700" fill="{TEXT}">{esc(title)}</text>'
    )
    for i, l in enumerate(lines):
        body += f'<text x="116" y="{90 + i * 22}" font-size="14.5" fill="{MUTED}">{esc(l)}</text>'
    tw = mono_w(tag, 12) + 22
    body += (
        f'<rect x="116" y="{H - 44}" width="{tw:.0f}" height="24" rx="12" fill="{RED}" fill-opacity="0.12" stroke="{RED}" stroke-opacity="0.5"/>'
        f'<text x="127" y="{H - 28}" font-size="12" fill="{REDL}">{esc(tag)}</text>'
        f'<text x="{W - 30}" y="{H - 26}" text-anchor="end" font-size="14" fill="{REDL}" class="arrow">VIEW SERVICE →</text>'
    )
    body = body.replace(
        "</defs>",
        f'<linearGradient id="{u}sweep" x1="0" x2="1"><stop offset="0" stop-color="{RED}" stop-opacity="0"/>'
        f'<stop offset="0.5" stop-color="{RED}" stop-opacity="0.16"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></linearGradient></defs>',
        1,
    )
    css = (
        f".mo rect{{animation:sweep 5s ease-in-out infinite}}@keyframes sweep{{from{{transform:translateX(-100px)}}to{{transform:translateX({W + 20}px)}}}}"
        ".arrow{animation:nudge 2s ease-in-out infinite}@keyframes nudge{50%{transform:translateX(4px)}}"
    )
    return svg(W, H, body, css, f"{title}: {' '.join(lines)} ({tag})")


SERVICES = [
    ("ai-llm", "chip", "LLM Penetration Testing", ["Prompt injection, jailbreaks, data", "leakage and insecure output handling."], "OWASP LLM TOP 10"),
    ("ai-red-team", "target", "AI Red Teaming", ["Adversarial campaigns against models,", "guardrails and safety controls."], "MITRE ATLAS"),
    ("agentic", "agent", "Agentic AI & MCP Security", ["Tool abuse, excessive agency, MCP", "server and plugin attack paths."], "AGENTS · MCP"),
    ("rag", "db", "RAG Security", ["Retrieval poisoning, cross-tenant", "leaks and vector store access."], "VECTORS · EMBEDDINGS"),
    ("red-team", "skull", "Red Teaming", ["Objective-based adversary simulation:", "phishing, C2, AD, detection gaps."], "MITRE ATT&CK"),
    ("web-api", "code", "Web & API Pentesting", ["Broken access control, BOLA, auth", "flaws and business-logic abuse."], "OWASP TOP 10 · API TOP 10"),
    ("network", "net", "Network & Active Directory", ["External perimeter, internal network", "and AD attack paths to Domain Admin."], "PTES · NIST 800-115"),
    ("cloud", "cloud", "Cloud Pentesting", ["AWS, Azure and GCP: IAM paths,", "exposed services and misconfigs."], "CIS BENCHMARKS"),
]


# ───────────────────────────────── methodology ─────────────────────────────────
def methodology():
    W, H, u = 1200, 250, "m"
    steps = ["SCOPE", "RECON", "THREAT MODEL", "EXPLOIT", "CHAIN", "REPORT", "RETEST"]
    subs = ["rules · NDA", "map surface", "abuse cases", "manual-first", "prove impact", "fix-ready", "verified"]
    body = defs_common(u) + frame(W, H, u)
    body += f'<text x="40" y="50" font-size="14" fill="{MUTED}" letter-spacing="2">ENGAGEMENT LIFECYCLE · HOW EVERY TEST RUNS</text>'
    x0, x1, y = 95, W - 95, 128
    step = (x1 - x0) / (len(steps) - 1)
    body += f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{LINE}" stroke-width="3"/>'
    body += f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{RED}" stroke-width="3" class="flow" stroke-dasharray="{x1 - x0}"/>'
    T = 7.0
    for i, (s, sub) in enumerate(zip(steps, subs)):
        x = x0 + i * step
        d = i * (T / len(steps)) * 0.85
        body += (
            f'<circle cx="{x:.0f}" cy="{y}" r="22" fill="{PANEL}" stroke="{RED}" stroke-opacity="0.5"/>'
            f'<circle cx="{x:.0f}" cy="{y}" r="22" fill="{RED}" class="lit" style="animation-delay:{d:.2f}s"/>'
            f'<text x="{x:.0f}" y="{y + 5}" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">{i + 1:02d}</text>'
            f'<text x="{x:.0f}" y="{y + 52}" text-anchor="middle" font-size="14" font-weight="700" fill="{TEXT}">{esc(s)}</text>'
            f'<text x="{x:.0f}" y="{y + 74}" text-anchor="middle" font-size="12.5" fill="{MUTED}">{sub}</text>'
        )
    body += (
        f'<g class="mo"><circle r="6" fill="{REDL}" filter="url(#{u}blur)"><animateMotion dur="{T}s" repeatCount="indefinite" path="M{x0} {y}H{x1}"/></circle>'
        f'<circle r="4" fill="#fff"><animateMotion dur="{T}s" repeatCount="indefinite" path="M{x0} {y}H{x1}"/></circle></g>'
    )
    css = (
        f".flow{{animation:flow {T}s linear infinite}}@keyframes flow{{from{{stroke-dashoffset:{x1 - x0}}}to{{stroke-dashoffset:0}}}}"
        f".lit{{opacity:0;animation:lit {T}s linear infinite}}@keyframes lit{{0%{{opacity:0}}3%{{opacity:.85}}25%{{opacity:.2}}100%{{opacity:0}}}}"
    )
    return svg(W, H, body, css, "Engagement lifecycle: Scope, Recon, Threat model, Exploit, Chain, Report, Retest")


# ───────────────────────────────── recognition ─────────────────────────────────
def recognition():
    W, H, u = 1200, 270, "r"
    items = [
        ("CRTOM", "Certified Red Team", "Operations Management", "Red Team Leaders · Dec 2025", "badge"),
        ("NASA VDP", "Letter of appreciation for", "responsible disclosure", "NASA · Jan 2025", "star"),
        ("PUBLISHED", "MCCIA Sampada: “GCCs are", "India’s Crown Jewels”", "Article · Jun 2026", "doc"),
        ("TRAINING", "Cybersecurity & dark web", "awareness for police", "Sessions with NuageCX", "mic"),
    ]
    glyph = {
        "badge": '<circle r="13"/><path d="M-8 10l-4 14l12-6l12 6l-4-14"/><path d="M-5 0l3 3l7-7"/>',
        "star": '<path d="M0 -16l4.7 9.6l10.6 1.5l-7.7 7.5l1.8 10.5L0 8.1l-9.4 5l1.8-10.5l-7.7-7.5l10.6-1.5z"/>',
        "doc": '<path d="M-11 -16h15l8 8v24h-23z"/><path d="M4 -16v8h8M-6 0h12M-6 7h12"/>',
        "mic": '<rect x="-6" y="-17" width="12" height="20" rx="6"/><path d="M-12 -2a12 12 0 0 0 24 0M0 10v8M-6 18h12"/>',
    }
    body = defs_common(u) + frame(W, H, u)
    body += f'<text x="40" y="50" font-size="14" fill="{MUTED}" letter-spacing="2">RECOGNITION · CERTIFICATION · COMMUNITY</text>'
    cw = (W - 80 - 3 * 20) / 4
    for i, (tag, a, b, meta, g) in enumerate(items):
        x = 40 + i * (cw + 20)
        d = i * 0.3
        body += (
            f'<g class="card" style="animation-delay:{d:.1f}s">'
            f'<rect x="{x:.0f}" y="72" width="{cw:.0f}" height="170" rx="14" fill="{PANEL}" stroke="{LINE}"/>'
            f'<rect x="{x:.0f}" y="72" width="4" height="170" rx="2" fill="{RED}"/>'
            f'<g transform="translate({x + 44:.0f} 116)" fill="none" stroke="{REDL}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">{glyph[g]}</g>'
            f'<text x="{x + 76:.0f}" y="122" font-size="15" font-weight="700" fill="{REDL}" letter-spacing="1.5">{esc(tag)}</text>'
            f'<text x="{x + 24:.0f}" y="172" font-size="15" fill="{TEXT}">{esc(a)}</text>'
            f'<text x="{x + 24:.0f}" y="194" font-size="15" fill="{TEXT}">{esc(b)}</text>'
            f'<text x="{x + 24:.0f}" y="224" font-size="12.5" fill="{MUTED}">{esc(meta)}</text>'
            f"</g>"
        )
    css = ".card{animation:rise .9s cubic-bezier(.2,.8,.2,1) both}@keyframes rise{from{opacity:0;transform:translateY(14px)}}"
    return svg(W, H, body, css, "CRTOM (Red Team Leaders, Dec 2025) · NASA VDP letter of appreciation (Jan 2025) · Published in MCCIA Sampada (Jun 2026) · Cybersecurity and dark web awareness training for police")


# ───────────────────────────────── arsenal ─────────────────────────────────
def arsenal():
    W, u = 1200, "a"
    rows = [
        ("AI / LLM", ["garak", "PyRIT", "promptfoo", "Burp Suite", "custom harnesses"]),
        ("WEB & API", ["Burp Suite", "Postman", "ffuf", "Nuclei", "SQLMap"]),
        ("NETWORK & AD", ["Nmap", "NetExec", "Impacket", "BloodHound CE", "Certipy", "Responder"]),
        ("RED TEAM", ["Sliver", "Mythic", "Havoc", "GoPhish", "Evilginx", "Atomic Red Team"]),
        ("CLOUD", ["Prowler", "ScoutSuite", "Pacu", "AWS · Azure · GCP"]),
        ("MOBILE", ["Frida", "MobSF", "Android · iOS"]),
        ("FRAMEWORKS", ["OWASP LLM Top 10", "MITRE ATLAS", "MITRE ATT&CK", "PTES", "NIST SP 800-115"]),
    ]
    H = 80 + len(rows) * 50 + 20
    body = defs_common(u) + frame(W, H, u)
    body += f'<text x="40" y="50" font-size="14" fill="{MUTED}" letter-spacing="2">TOOLKIT · OPEN SOURCE FIRST · COMMERCIAL WHEN THE CLIENT LICENSES IT</text>'
    k = 0
    for r_i, (cat, tools) in enumerate(rows):
        y = 92 + r_i * 50
        body += f'<text x="40" y="{y + 5}" font-size="14" font-weight="700" fill="{REDL}" letter-spacing="1.5">{esc(cat)}</text>'
        x = 220
        for t in tools:
            w = mono_w(t, 14) + 28
            body += (
                f'<g class="chip" style="animation-delay:{k * 0.06:.2f}s">'
                f'<rect x="{x:.0f}" y="{y - 16}" width="{w:.0f}" height="32" rx="8" fill="{PANEL}" stroke="{RED}" stroke-opacity="0.35"/>'
                f'<text x="{x + 14:.0f}" y="{y + 5}" font-size="14" fill="{TEXT}">{esc(t)}</text></g>'
            )
            x += w + 10
            k += 1
    css = ".chip{animation:pop .6s ease-out both}@keyframes pop{from{opacity:0;transform:translateY(8px)}}"
    title = "; ".join(f"{c}: {', '.join(t)}" for c, t in rows)
    return svg(W, H, body, css, "Arsenal — " + title)


# ───────────────────────────────── sample reports CTA ─────────────────────────────────
def reports():
    W, H, u = 1200, 260, "p"
    body = defs_common(u) + frame(W, H, u, glow=(980, 130, 260)) + scanline(W, H, u, 7)
    body += (
        f'<text x="44" y="70" font-size="14" fill="{REDL}" letter-spacing="3">FREE · NO SIGN-UP TO READ</text>'
        f'<text x="44" y="118" class="sans" font-size="40" font-weight="700" fill="{TEXT}">Sample VAPT reports</text>'
        f'<text x="44" y="152" font-size="16" fill="{MUTED}">See exactly what you get: one full report per service,</text>'
        f'<text x="44" y="176" font-size="16" fill="{MUTED}">CVSS v4.0 scored, with PoC, fixes and the retest letter.</text>'
        f'<rect x="44" y="198" width="270" height="40" rx="20" fill="{RED}"/>'
        f'<text x="179" y="224" text-anchor="middle" font-size="15" font-weight="700" fill="#fff">READ THE REPORTS →</text>'
    )
    docs = ["AI/LLM", "WEB", "API", "NETWORK", "CLOUD", "RED TEAM", "MOBILE"]
    sev = [(RED2, 0.9), (ORANGE, 0.7), (AMBER, 0.5), ("#3b82f6", 0.35)]
    for i, d in enumerate(docs):
        x = 640 + i * 76
        y = 70 + (i % 2) * 18
        body += (
            f'<g class="doc" style="animation-delay:{i * 0.25:.2f}s">'
            f'<rect x="{x}" y="{y}" width="66" height="96" rx="6" fill="{PANEL}" stroke="{RED}" stroke-opacity="0.45"/>'
            f'<rect x="{x}" y="{y}" width="66" height="18" rx="6" fill="{RED}" fill-opacity="0.25"/>'
            f'<text x="{x + 33}" y="{y + 13}" text-anchor="middle" font-size="8.5" font-weight="700" fill="{TEXT}">{esc(d)}</text>'
        )
        for j, (c, f) in enumerate(sev):
            body += f'<rect x="{x + 8}" y="{y + 30 + j * 14}" width="{50 * f:.0f}" height="6" rx="3" fill="{c}" opacity="0.85"/>'
        body += "</g>"
    css = (
        ".doc{animation:float 4s ease-in-out infinite}@keyframes float{50%{transform:translateY(-8px)}}"
    )
    return svg(W, H, body, css, "Free sample VAPT reports: AI/LLM, web, API, network, cloud, red team and mobile. Read the reports.")


# ───────────────────────────────── connect buttons ─────────────────────────────────
def button(label, glyph):
    W, H, u = 230, 58, "b"
    body = (
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{PANEL}" stroke="{RED}" stroke-opacity="0.55"/>'
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="none" stroke="{RED2}" class="pulse"/>'
        f'<circle cx="24" cy="29" r="5" fill="{RED2}" class="blink"/>'
        f'<text x="40" y="34" font-size="15" font-weight="700" fill="{TEXT}" letter-spacing="1.5">{esc(label)}</text>'
        f'<text x="{W - 20}" y="34" text-anchor="end" font-size="15" fill="{REDL}">{glyph}</text>'
    )
    css = (
        ".blink{animation:blink 1.4s ease-in-out infinite}@keyframes blink{50%{opacity:.2}}"
        ".pulse{animation:pulse 3s ease-in-out infinite}@keyframes pulse{0%,100%{stroke-opacity:0}50%{stroke-opacity:.8}}"
    )
    return svg(W, H, body, css, label)


# ───────────────────────────────── footer ─────────────────────────────────
def footer():
    W, H, u = 1200, 150, "f"
    body = defs_common(u) + frame(W, H, u)
    pts = []
    for i in range(0, 1121, 8):
        x = 40 + i
        y = 104
        m = i % 280
        if 120 <= m < 128:
            y = 84
        elif 128 <= m < 136:
            y = 124
        elif 136 <= m < 144:
            y = 70
        elif 144 <= m < 152:
            y = 112
        pts.append(f"{x},{y}")
    body += (
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="{RED}" stroke-width="2" stroke-dasharray="1200" class="beat"/>'
        f'<text x="{W / 2}" y="52" text-anchor="middle" class="sans" font-size="26" font-weight="700" fill="{TEXT}">Securing AI. '
        f'<tspan fill="url(#{u}txt)">Simulating adversaries.</tspan></text>'
        f'<text x="{W / 2}" y="138" text-anchor="middle" font-size="13" fill="{MUTED}">[ session open ] · authorised testing only · kunalnamdas.github.io</text>'
    )
    css = ".beat{animation:beat 4s linear infinite}@keyframes beat{from{stroke-dashoffset:1200}to{stroke-dashoffset:0}}"
    return svg(W, H, body, css, "Securing AI. Simulating adversaries. kunalnamdas.github.io")


# ───────────────────────────────── section title bar ─────────────────────────────────
def section(cmd, comment, idx, total):
    W, H, u = 1200, 78, "s"
    fs = 21
    x0 = 62
    full = cmd
    w = mono_w(full, fs) + 4
    T = 12.0
    typed = len(full) * 0.05
    body = (
        f'<defs><linearGradient id="sl" x1="0" x2="1"><stop offset="0" stop-color="{RED}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{RED2}"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></linearGradient></defs>'
        f'<rect x="1" y="6" width="{W - 2}" height="{H - 12}" rx="12" fill="{PANEL}" stroke="{RED}" stroke-opacity="0.3"/>'
        f'<rect x="1" y="6" width="5" height="{H - 12}" rx="2.5" fill="{RED}"/>'
        f'<text x="30" y="{H / 2 + 7}" font-size="{fs}" font-weight="700" fill="{RED2}">$</text>'
        f'<clipPath id="sc"><rect x="{x0}" y="10" height="{H - 20}" width="0">'
        f'<animate attributeName="width" values="0;{w:.0f};{w:.0f}" keyTimes="0;{typed / T:.4f};1" dur="{T}s" repeatCount="indefinite"/></rect></clipPath>'
        f'<text x="{x0}" y="{H / 2 + 7}" font-size="{fs}" font-weight="700" fill="{TEXT}" clip-path="url(#sc)" xml:space="preserve">{esc(full)}</text>'
        f'<rect x="{x0 + w + 4:.0f}" y="{H / 2 - 12}" width="11" height="22" fill="{RED2}" class="cur"/>'
        f'<text x="{x0 + w + 30:.0f}" y="{H / 2 + 6}" font-size="15" fill="{MUTED}">{esc(comment)}</text>'
        f'<circle cx="{W - 150}" cy="{H / 2}" r="4.5" fill="{RED2}" class="blink"/>'
        f'<text x="{W - 30}" y="{H / 2 + 5}" text-anchor="end" font-size="14" fill="{MUTED}">[ {idx:02d} / {total:02d} ]</text>'
        f'<rect x="20" y="{H - 9}" width="260" height="2" fill="url(#sl)" class="run"/>'
    )
    css = (
        ".cur{animation:cur 1s steps(1) infinite}@keyframes cur{50%{opacity:0}}"
        ".blink{animation:blink 1.4s ease-in-out infinite}@keyframes blink{50%{opacity:.2}}"
        f".run{{animation:run 4s ease-in-out infinite}}@keyframes run{{from{{transform:translateX(0)}}to{{transform:translateX({W - 300}px)}}}}"
    )
    return svg(W, H, body, css, f"$ {cmd}  {comment}")


SECTIONS = [
    ("whoami", "whoami --verbose", "# who breaks your AI before attackers do"),
    ("engage", "./engage --target ai-app", "# live engagement · fictional target"),
    ("impact", "cat impact.log", "# numbers, not adjectives"),
    ("services", "ls /services", "# click a card to open the service"),
    ("methodology", "cat methodology.md", "# how every engagement runs"),
    ("recognition", "cat recognition.log", "# certification · disclosure · community"),
    ("research", "ls ~/research --featured", "# open-source, authorised use only"),
    ("arsenal", "tree /arsenal", "# tools used where the engagement calls for them"),
    ("graph", "git log --graph", "# contribution graph, redrawn daily"),
    ("connect", "ping --connect", "# reply within 24 hours"),
]


# ───────────────────────────────── whoami dossier ─────────────────────────────────
def whoami():
    W, H, u = 1200, 450, "w"
    body = defs_common(u) + frame(W, H, u, glow=(1040, 120, 280)) + scanline(W, H, u, 7)
    para = [
        ("I'm ", TEXT), ("Kunal Namdas", REDL), (", an offensive security specialist from Maharashtra, India.", TEXT),
    ]
    lines = [
        [("I'm ", TEXT), ("Kunal Namdas", REDL), (", offensive security specialist · Maharashtra, India.", TEXT)],
        [("I break ", MUTED), ("LLM apps, AI agents, RAG pipelines and MCP integrations", TEXT), (" before", MUTED)],
        [("attackers do, and bring the same mindset to ", MUTED), ("red teaming", TEXT), (" and ", MUTED), ("web, API,", TEXT)],
        [("network and cloud penetration testing", TEXT), (".", MUTED)],
    ]
    fs = 19
    body += f'<text x="44" y="60" font-size="14" fill="{MUTED}" letter-spacing="2">OPERATOR DOSSIER · FILE KN-0x01</text>'
    body += f'<text x="{W - 44}" y="60" text-anchor="end" font-size="14" fill="{REDL}" letter-spacing="2">STATUS: AVAILABLE</text>'
    for i, segs in enumerate(lines):
        y = 112 + i * 34
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in segs)
        body += f'<text x="44" y="{y}" font-size="{fs}" class="ln" style="animation-delay:{0.2 + i * 0.25:.2f}s" xml:space="preserve">{spans}</text>'
    rows = [
        ("FOCUS", "AI / LLM pentesting · AI red teaming · Agentic AI & MCP · RAG"),
        ("ALSO", "Red teaming · Web & API · Network & AD · Cloud · Mobile"),
        ("PROMISE", "Manual-first · proof of impact · fix-ready reports · free retest"),
        ("REPORTS", "Free sample VAPT report for every service — read before you hire"),
        ("TEACHING", "Security videos on YouTube · Computer.Comrades"),
        ("CONTACT", "kunaalnamdas@gmail.com · reply within 24 hours · NDA by default"),
    ]
    y0 = 270
    body += f'<line x1="44" y1="{y0 - 26}" x2="{W - 44}" y2="{y0 - 26}" stroke="{LINE}"/>'
    for i, (k, v) in enumerate(rows):
        y = y0 + i * 30
        d = 1.2 + i * 0.18
        body += (
            f'<g class="ln" style="animation-delay:{d:.2f}s">'
            f'<rect x="44" y="{y - 15}" width="8" height="8" fill="{RED2}" transform="rotate(45 48 {y - 11})"/>'
            f'<text x="66" y="{y - 4}" font-size="15" font-weight="700" fill="{REDL}" letter-spacing="1.5">{k}</text>'
            f'<text x="190" y="{y - 4}" font-size="16" fill="{TEXT}">{esc(v)}</text></g>'
        )
    css = ".ln{animation:ln .7s ease-out both}@keyframes ln{from{opacity:0;transform:translateX(-12px)}}"
    return svg(W, H, body, css, "Kunal Namdas, offensive security specialist from Maharashtra, India. Breaks LLM apps, AI agents, RAG pipelines and MCP integrations before attackers do; also red teaming and web, API, network and cloud penetration testing. Manual-first, proof of impact, free retest. kunaalnamdas@gmail.com")


# ───────────────────────────────── repo cards ─────────────────────────────────
def repo_card(name, lines, tag, icon):
    W, H, u = 590, 192, "rp"
    body = defs_common(u) + frame(W, H, u, radius=16)
    nm = name if len(name) <= 30 else name[:29] + "…"
    body += (
        f'<g transform="translate(44 50)" fill="none" stroke="{REDL}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{ICONS[icon]}</g>'
        f'<text x="84" y="47" font-size="13" fill="{DIM}">KunalNamdas /</text>'
        f'<text x="84" y="70" font-size="19" font-weight="700" fill="{TEXT}">{esc(nm)}</text>'
    )
    for i, l in enumerate(lines):
        body += f'<text x="30" y="{106 + i * 21}" font-size="14" fill="{MUTED}">{esc(l)}</text>'
    tw = mono_w(tag, 12) + 22
    body += (
        f'<rect x="40" y="{H - 50}" width="{tw:.0f}" height="22" rx="11" fill="{RED}" fill-opacity="0.12" stroke="{RED}" stroke-opacity="0.5"/>'
        f'<text x="51" y="{H - 35}" font-size="12" fill="{REDL}">{esc(tag)}</text>'
        f'<text x="{W - 40}" y="{H - 34}" text-anchor="end" font-size="13" fill="{REDL}" class="arrow">OPEN REPO →</text>'
        f'<rect x="2" y="{H - 4}" width="120" height="2" fill="{RED2}" class="run"/>'
    )
    css = (
        ".arrow{animation:nudge 2s ease-in-out infinite}@keyframes nudge{50%{transform:translateX(4px)}}"
        f".run{{animation:run 3.5s ease-in-out infinite alternate}}@keyframes run{{to{{transform:translateX({W - 124}px)}}}}"
    )
    return svg(W, H, body, css, f"{name}: {' '.join(lines)}")


REPOS = [
    ("AI-APPLICATION-ATTACK-MAPS", ["Attack maps for LLMs, agents, chatbots, GenAI,", "vision and speech AI for manual pentesting."], "AI SECURITY", "chip"),
    ("ATTACK-MAPS-FOR-EVERY-INDUSTRY", ["Real-world application flows and attack", "surfaces mapped across industries."], "METHODOLOGY", "net"),
    ("OWASP-TOP-10-MASTER-GUIDE", ["OWASP Top 10 explained with real attack", "scenarios and pentest checklists."], "WEB SECURITY", "code"),
    ("DorkHunter", ["Automated Google dork searches with", "multi-format export.  ★ 5"], "PYTHON · OSINT", "target"),
    ("DomainInspector", ["WHOIS, DNS, TLS, headers, geolocation and", "subdomain recon in one script."], "PYTHON · RECON", "globe"),
    ("CORSExploit-POC", ["Proof of concept for exploiting CORS", "misconfigurations."], "PYTHON · WEB", "skull"),
]


def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def main():
    write("header.svg", header())
    write("ticker.svg", ticker())
    write("engage.svg", engage())
    write("impact.svg", impact())
    for name, icon, title, lines, tag in SERVICES:
        write(f"svc-{name}.svg", card(name, icon, title, lines, tag))
    write("methodology.svg", methodology())
    write("recognition.svg", recognition())
    write("arsenal.svg", arsenal())
    write("reports.svg", reports())
    for name, label, glyph in [
        ("website", "WEBSITE", "↗"),
        ("linkedin", "LINKEDIN", "in"),
        ("youtube", "YOUTUBE", "▶"),
        ("email", "EMAIL ME", "@"),
        ("x", "X / TWITTER", "𝕏"),
        ("instagram", "INSTAGRAM", "◎"),
    ]:
        write(f"btn-{name}.svg", button(label, glyph))
    write("whoami.svg", whoami())
    for i, (name, cmd, comment) in enumerate(SECTIONS, 1):
        write(f"sec-{name}.svg", section(cmd, comment, i, len(SECTIONS)))
    for name, lines, tag, icon in REPOS:
        write(f"repo-{name.lower()}.svg", repo_card(name, lines, tag, icon))
    for name, label, glyph in [
        ("reports", "SAMPLE REPORTS", "↗"),
        ("hire", "HIRE ME", "↗"),
        ("verify", "VERIFY CRTOM", "✓"),
        ("reviews", "CLIENT REVIEWS", "★"),
        ("projects", "ALL PROJECTS", "↗"),
    ]:
        write(f"btn-{name}.svg", button(label, glyph))
    write("footer.svg", footer())
    print("assets written to", OUT)


if __name__ == "__main__":
    main()
