#!/usr/bin/env python3
"""Generates the animated SVG assets for Kunal Namdas' GitHub profile README.
Pure SVG + CSS/SMIL (no JS) so everything animates inside GitHub's <img> sandbox."""
import html
import math
import os
import random
import sys

random.seed(0x1337)
OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
os.makedirs(OUT, exist_ok=True)

G, LIME, RED, CYAN, AMBER, PURPLE = "#00ff41", "#39ff14", "#ff2a4d", "#00e5ff", "#ffb000", "#c77dff"
DIM, MUTE, WHITE = "#4f7a5a", "#8fb39a", "#e8ffec"
BG, PANEL = "#030603", "#060b07"
FONT = ("'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'SFMono-Regular',Menlo,"
        "'DejaVu Sans Mono','Liberation Mono','Courier New',monospace")
CW = 0.6  # monospace advance width in em


def esc(s):
    return html.escape(s, quote=False)


def pct(t, T):
    return max(0.0, min(100.0, t / T * 100.0))


def kf_show(name, t_on, T, t_off=None, fade=0.12):
    """Hidden -> visible at t_on -> hidden at t_off (default: end of loop)."""
    t_off = T - 0.5 if t_off is None else t_off
    a, b = pct(t_on, T), pct(t_on + fade, T)
    c, d = pct(t_off, T), pct(t_off + 0.25, T)
    return (f"@keyframes {name}{{0%,{a:.3f}%{{opacity:0}}{b:.3f}%,{c:.3f}%{{opacity:1}}"
            f"{d:.3f}%,100%{{opacity:0}}}}")


def svg_open(w, h, extra_css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{FONT}" xml:space="preserve">\n<style>\n'
            f"text{{font-family:{FONT};white-space:pre}}\n"
            "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}\n"
            ".blink{animation:blink 1s steps(1) infinite}\n"
            f"{extra_css}\n</style>\n")


def glow_filter(fid, std=3):
    return (f'<filter id="{fid}" x="-30%" y="-60%" width="160%" height="220%">'
            f'<feGaussianBlur stdDeviation="{std}" result="b"/>'
            '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


def corners(x, y, w, h, l=16, color=G, sw=2, op=0.9):
    p = (f"M{x},{y+l} V{y} H{x+l} M{x+w-l},{y} H{x+w} V{y+l} "
         f"M{x+w},{y+h-l} V{y+h} H{x+w-l} M{x+l},{y+h} H{x} V{y+h-l}")
    return f'<path d="{p}" fill="none" stroke="{color}" stroke-width="{sw}" opacity="{op}"/>'


def write(name, s):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    print(f"{name:16s} {len(s)/1024:6.1f} KB")


RAIN_CHARS = "0123456789ABCDEF#$%&*+<>/\\{}[]=?!"


def matrix_rain(w, h, step=18, fs=14, op=0.42, seed_cols=None):
    """Falling columns of glyphs; returns (css, svg)."""
    css = [f"@keyframes fall{{from{{transform:translateY(-{h+40}px)}}to{{transform:translateY({h+20}px)}}}}",
           ".rc{animation:fall linear infinite}"]
    out = [f'<g opacity="{op}" font-size="{fs}">']
    lh = fs + 2
    for i, x in enumerate(range(6, w, step)):
        n = random.randint(7, 17)
        dur = random.uniform(3.8, 9.5)
        delay = -random.uniform(0, dur)
        spans = []
        for k in range(n):
            ch = random.choice(RAIN_CHARS)
            if k == n - 1:
                spans.append(f'<tspan x="{x}" dy="{lh}" fill="{WHITE}">{esc(ch)}</tspan>')
            else:
                o = (k + 1) / n
                spans.append(f'<tspan x="{x}" dy="{lh}" fill="{G}" fill-opacity="{o:.2f}">{esc(ch)}</tspan>')
        out.append(f'<text class="rc" style="animation-duration:{dur:.2f}s;animation-delay:{delay:.2f}s" '
                   f'y="0">{"".join(spans)}</text>')
    out.append("</g>")
    return "\n".join(css), "\n".join(out)


# ---------------------------------------------------------------- header
def header():
    W, H = 900, 280
    rain_css, rain = matrix_rain(W, H, step=18, fs=13, op=0.33)
    sub = "OFFENSIVE SECURITY SPECIALIST  //  RED TEAM OPERATOR"
    sfs, sx = 17, 0
    sub_w = len(sub) * CW * sfs + (len(sub) - 1) * 1.5
    sx = (W - sub_w) / 2
    css = rain_css + f"""
@keyframes beam{{from{{transform:translateY(-90px)}}to{{transform:translateY({H+10}px)}}}}
.beam{{animation:beam 3.6s linear infinite}}
@keyframes gr{{0%,86%,100%{{transform:translate(0,0)}}87%{{transform:translate(-5px,1px)}}89%{{transform:translate(4px,-1px)}}
 91%{{transform:translate(-2px,0)}}93%{{transform:translate(6px,1px)}}95%{{transform:translate(0,0)}}}}
@keyframes gc{{0%,86%,100%{{transform:translate(0,0)}}87%{{transform:translate(5px,-1px)}}89%{{transform:translate(-4px,1px)}}
 91%{{transform:translate(3px,0)}}93%{{transform:translate(-6px,-1px)}}95%{{transform:translate(0,0)}}}}
.gr{{animation:gr 3.2s infinite}} .gc{{animation:gc 3.2s infinite}}
@keyframes slice{{0%,85%,100%{{transform:translateX(0);opacity:0}}86%{{transform:translateX(-14px);opacity:1}}
 88%{{transform:translateX(10px)}}90%{{transform:translateX(-6px)}}92%{{transform:translateX(18px)}}94%{{transform:translateX(0);opacity:0}}}}
.s1{{animation:slice 3.2s infinite}} .s2{{animation:slice 3.2s infinite reverse}}
@keyframes flick{{0%,100%{{opacity:1}}41%{{opacity:1}}42%{{opacity:.28}}43%{{opacity:1}}77%{{opacity:1}}78%{{opacity:.7}}79%{{opacity:1}}}}
.flick{{animation:flick 5s infinite}}
@keyframes typeSub{{0%,18%{{transform:translateX(0);animation-timing-function:steps({len(sub)},end)}}
 52%,100%{{transform:translateX({sub_w:.1f}px)}}}}
.tsub{{animation:typeSub 6s infinite}}
@keyframes pulse{{0%,100%{{opacity:.25}}50%{{opacity:1}}}}
.pulse{{animation:pulse 1.4s ease-in-out infinite}}
"""
    s = [svg_open(W, H, css)]
    s.append(f"""<defs>
<pattern id="crt" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".45"/></pattern>
<radialGradient id="vig" cx="50%" cy="50%" r="70%"><stop offset="55%" stop-color="#000" stop-opacity="0"/><stop offset="100%" stop-color="#000" stop-opacity=".9"/></radialGradient>
<radialGradient id="core" cx="50%" cy="48%" r="45%"><stop offset="0" stop-color="{G}" stop-opacity=".16"/><stop offset="1" stop-color="{G}" stop-opacity="0"/></radialGradient>
<linearGradient id="beamg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{G}" stop-opacity="0"/><stop offset=".9" stop-color="{G}" stop-opacity=".16"/><stop offset="1" stop-color="#c8ffd4" stop-opacity=".85"/></linearGradient>
{glow_filter("glow", 5)}{glow_filter("glow2", 2)}
<clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>
<clipPath id="cs1"><rect x="0" y="92" width="{W}" height="12"><animate attributeName="y" values="92;128;104;140;98;118" dur="0.9s" repeatCount="indefinite" calcMode="discrete"/></rect></clipPath>
<clipPath id="cs2"><rect x="0" y="120" width="{W}" height="8"><animate attributeName="y" values="122;100;134;112;142;96" dur="0.7s" repeatCount="indefinite" calcMode="discrete"/></rect></clipPath>
</defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="{BG}"/>
<rect width="{W}" height="{H}" fill="url(#core)"/>
{rain}
<g class="flick">
<g font-size="72" font-weight="800" letter-spacing="7" text-anchor="middle">
 <text class="gr" x="450" y="140" fill="{RED}" opacity=".75">KUNAL NAMDAS</text>
 <text class="gc" x="450" y="140" fill="{CYAN}" opacity=".75">KUNAL NAMDAS</text>
 <text x="450" y="140" fill="{G}" filter="url(#glow)">KUNAL NAMDAS</text>
 <g clip-path="url(#cs1)"><text class="s1" x="450" y="140" fill="{WHITE}">KUNAL NAMDAS</text></g>
 <g clip-path="url(#cs2)"><text class="s2" x="450" y="140" fill="{CYAN}">KUNAL NAMDAS</text></g>
</g>
</g>
<g font-size="{sfs}" letter-spacing="1.5">
 <text x="{sx:.1f}" y="186" fill="{LIME}" filter="url(#glow2)" textLength="{sub_w:.1f}" lengthAdjust="spacing">{esc(sub)}</text>
 <g class="tsub"><rect x="{sx-2:.1f}" y="168" width="{sub_w+30:.1f}" height="24" fill="{BG}"/><rect class="blink" x="{sx-1:.1f}" y="171" width="10" height="19" fill="{G}"/></g>
</g>
<g font-size="12" letter-spacing="2" text-anchor="middle" fill="{MUTE}">
 <text x="450" y="226"><tspan fill="{G}">[</tspan> WEB <tspan fill="{G}">]</tspan>  <tspan fill="{G}">[</tspan> API <tspan fill="{G}">]</tspan>  <tspan fill="{G}">[</tspan> NETWORK <tspan fill="{G}">]</tspan>  <tspan fill="{G}">[</tspan> CLOUD <tspan fill="{G}">]</tspan>  <tspan fill="{G}">[</tspan> RED TEAM <tspan fill="{G}">]</tspan>  <tspan fill="{G}">[</tspan> AI/LLM <tspan fill="{G}">]</tspan></text>
</g>
<rect class="beam" x="0" y="0" width="{W}" height="90" fill="url(#beamg)"/>
<rect width="{W}" height="{H}" fill="url(#crt)"/>
<rect width="{W}" height="{H}" fill="url(#vig)"/>
{corners(14, 14, W-28, H-28, l=22, sw=2)}
<g font-size="11" letter-spacing="1.5">
 <text x="44" y="38" fill="{DIM}">SYS://NUAGE-SEC <tspan fill="{G}">·</tspan> SESSION 0x7F3A <tspan fill="{G}">·</tspan> TTY/1</text>
 <text x="{W-44}" y="38" text-anchor="end" fill="{RED}"><tspan class="blink">●</tspan> REC · THREAT LEVEL: <tspan font-weight="700">CRITICAL</tspan></text>
 <text x="44" y="{H-28}" fill="{DIM}">18.5204°N 73.8567°E <tspan fill="{G}">·</tspan> PUNE, IN</text>
 <text x="{W-44}" y="{H-28}" text-anchor="end" fill="{DIM}">UPLINK <tspan class="pulse" fill="{G}">▮▮▮▮▮▮▮▯</tspan> ACCESS: <tspan fill="{G}">ROOT</tspan></text>
</g>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{G}" stroke-opacity=".35"/>
</svg>""")
    write("header.svg", "".join(s))


# ---------------------------------------------------------------- ticker
def ticker():
    W, H = 900, 34
    msg = ("  ▲ 10,000+ VULNERABILITIES REPORTED   ◆   $10M+ IN LOSSES PREVENTED   ◆   7+ YEARS OF OFFENSIVE OPS"
           "   ◆   17+ SECURITY ASSESSMENTS   ◆   CEH MASTER · CAPIE · RED TEAM PRO · NASA CYBER   ◆"
           "   ENTERPRISE & BANKING   ◆   WEB · API · NETWORK · CLOUD · AI/LLM   ◆ ")
    fs = 12.5
    L = round(len(msg) * CW * fs + len(msg) * 0.8, 1)
    dur = L / 55
    css = (f"@keyframes tk{{from{{transform:translateX(0)}}to{{transform:translateX(-{L}px)}}}}"
           f".tk{{animation:tk {dur:.2f}s linear infinite}}")
    s = [svg_open(W, H, css)]
    s.append(f"""<defs><clipPath id="win"><rect x="128" y="0" width="{W-136}" height="{H}"/></clipPath>
<linearGradient id="fadeL" x1="0" x2="1"><stop offset="0" stop-color="{PANEL}"/><stop offset="1" stop-color="{PANEL}" stop-opacity="0"/></linearGradient>
<linearGradient id="fadeR" x1="1" x2="0"><stop offset="0" stop-color="{PANEL}"/><stop offset="1" stop-color="{PANEL}" stop-opacity="0"/></linearGradient></defs>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="7" fill="{PANEL}" stroke="{G}" stroke-opacity=".35"/>
<rect x="4" y="4" width="118" height="{H-8}" rx="4" fill="{RED}" fill-opacity=".14" stroke="{RED}" stroke-opacity=".6"/>
<circle class="blink" cx="20" cy="17" r="4.5" fill="{RED}"/>
<text x="32" y="21.5" font-size="12" font-weight="700" letter-spacing="2" fill="{RED}">LIVE FEED</text>
<g clip-path="url(#win)" font-size="{fs}" letter-spacing=".8" fill="{G}">
 <g class="tk">
  <text x="128" y="21.5" textLength="{L}" lengthAdjust="spacing">{esc(msg)}</text>
  <text x="{128+L}" y="21.5" textLength="{L}" lengthAdjust="spacing">{esc(msg)}</text>
 </g>
</g>
<rect x="128" y="2" width="40" height="{H-4}" fill="url(#fadeL)"/>
<rect x="{W-48}" y="2" width="40" height="{H-4}" fill="url(#fadeR)"/>
</svg>""")
    write("ticker.svg", "".join(s))


# ---------------------------------------------------------------- dossier
def dossier():
    W, H, T = 900, 318, 12.0
    rows = [
        ("NAME", "KUNAL NAMDAS", WHITE),
        ("ROLE", "Offensive Security Specialist", G),
        ("UNIT", "Nuage Security", G),
        ("BASE", "Pune, Maharashtra · IN", G),
        ("FIELD TIME", "7+ years · enterprise & banking", G),
        ("VECTORS", "Web · API · Network · Cloud · Red Team · AI/LLM", CYAN),
        ("CLEARANCE", "CEH Master · CAPIE · Red Team Pro · NASA Cyber", AMBER),
        ("BROADCAST", "youtube.com/@Computer.Comrades", G),
    ]
    css = [f"""@keyframes scanbar{{0%{{transform:translateY(-78px)}}50%{{transform:translateY(78px)}}100%{{transform:translateY(-78px)}}}}
.sb{{animation:scanbar 1.6s ease-in-out infinite}}
@keyframes stamp{{0%,{pct(3.0,T):.2f}%{{opacity:0;transform:scale(2.2)}}{pct(3.25,T):.2f}%{{opacity:1;transform:scale(.94)}}
 {pct(3.4,T):.2f}%,{pct(T-0.5,T):.2f}%{{opacity:1;transform:scale(1)}}{pct(T-0.25,T):.2f}%,100%{{opacity:0;transform:scale(1)}}}}
.stamp{{animation:stamp {T}s infinite;transform-box:fill-box;transform-origin:center}}
@keyframes fp{{0%,{pct(2.9,T):.2f}%{{stroke:{DIM}}}{pct(3.1,T):.2f}%,{pct(T-0.4,T):.2f}%{{stroke:{G}}}100%{{stroke:{DIM}}}}}
.fp{{animation:fp {T}s infinite}}
"""]
    # status texts below scanner
    css.append(kf_show("st1", 0.0, T, t_off=2.9, fade=0.01))
    css.append(kf_show("st2", 2.95, T, fade=0.05))
    css.append(kf_show("sbh", 0.0, T, t_off=2.9, fade=0.01))
    css.append(".st1{animation:st1 %ss infinite}.st2{animation:st2 %ss infinite}.sbh{animation:sbh %ss infinite}" % (T, T, T))
    body = []
    fs = 13.5
    x_lab, x_val, y0, dy = 318, 440, 96, 26
    for i, (lab, val, col) in enumerate(rows):
        t = 3.4 + i * 0.42
        y = y0 + i * dy
        css.append(kf_show(f"l{i}", t - 0.12, T))
        css.append(kf_show(f"a{i}", t, T, t_off=t + 0.11, fade=0.01))
        css.append(kf_show(f"b{i}", t + 0.12, T, t_off=t + 0.23, fade=0.01))
        css.append(kf_show(f"v{i}", t + 0.24, T, fade=0.02))
        css.append(f".l{i}{{animation:l{i} {T}s infinite}}.a{i}{{animation:a{i} {T}s infinite}}"
                   f".b{i}{{animation:b{i} {T}s infinite}}.v{i}{{animation:v{i} {T}s infinite}}")
        scr1 = "".join(random.choice(RAIN_CHARS) if c != " " else " " for c in val)
        scr2 = "".join(random.choice(RAIN_CHARS) if c != " " else " " for c in val)
        body.append(f'<g font-size="{fs}">'
                    f'<text class="l{i}" style="opacity:0" x="{x_lab}" y="{y}" fill="{DIM}" letter-spacing="1">{lab}</text>'
                    f'<text class="l{i}" style="opacity:0" x="{x_val-22}" y="{y}" fill="{G}">›</text>'
                    f'<text class="a{i}" style="opacity:0" x="{x_val}" y="{y}" fill="{RED}">{esc(scr1)}</text>'
                    f'<text class="b{i}" style="opacity:0" x="{x_val}" y="{y}" fill="{AMBER}">{esc(scr2)}</text>'
                    f'<text class="v{i}" style="opacity:0" x="{x_val}" y="{y}" fill="{col}"'
                    f'{" font-weight=\"700\" letter-spacing=\"2\"" if i == 0 else ""}>{esc(val)}'
                    + (f'<tspan fill="{G}">   </tspan><tspan class="blink" fill="{G}">●</tspan><tspan fill="{G}"> ACTIVE</tspan>' if lab == "UNIT" else "")
                    + "</text></g>")
    # fingerprint
    cx, cy = 150, 166
    fp = []
    for k in range(13):
        rx = 10 + k * 5.2
        ry = 14 + k * 6.4
        da = f"{random.randint(14,48)} {random.randint(4,12)} {random.randint(6,30)} {random.randint(3,9)}"
        fp.append(f'<ellipse cx="{cx}" cy="{cy+4}" rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke-width="2.2" '
                  f'stroke-linecap="round" stroke-dasharray="{da}" stroke-dashoffset="{random.randint(0,60)}"/>')
    s = [svg_open(W, H, "\n".join(css))]
    s.append(f"""<defs>{glow_filter("glow", 3)}
<clipPath id="fpc"><rect x="{cx-88}" y="{cy-88}" width="176" height="176" rx="10"/></clipPath>
<linearGradient id="sbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{G}" stop-opacity="0"/><stop offset=".5" stop-color="{G}" stop-opacity=".9"/><stop offset="1" stop-color="{G}" stop-opacity="0"/></linearGradient>
<pattern id="grid" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M16 0H0V16" fill="none" stroke="{G}" stroke-opacity=".07"/></pattern>
</defs>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{G}" stroke-opacity=".38"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="url(#grid)"/>
<g font-size="12" letter-spacing="2">
 <rect x="20" y="18" width="6" height="18" fill="{G}"/>
 <text x="34" y="32" fill="{G}" font-weight="700">OPERATOR DOSSIER</text>
 <text x="204" y="32" fill="{DIM}">// FILE #KN-0x7</text>
 <text x="{W-24}" y="32" text-anchor="end" fill="{RED}">CLASSIFICATION: <tspan font-weight="700">TOP SECRET</tspan></text>
</g>
<line x1="20" y1="48" x2="{W-20}" y2="48" stroke="{G}" stroke-opacity=".3" stroke-dasharray="2 4"/>
{corners(cx-94, cy-94, 188, 188, l=18, sw=2)}
<g clip-path="url(#fpc)">
 <rect x="{cx-88}" y="{cy-88}" width="176" height="176" fill="#000" fill-opacity=".35"/>
 <g class="fp" stroke="{DIM}">{''.join(fp)}</g>
 <g class="sbh"><g class="sb"><rect x="{cx-88}" y="{cy-14}" width="176" height="28" fill="url(#sbg)" opacity=".35"/><rect x="{cx-88}" y="{cy-1}" width="176" height="2" fill="{WHITE}" filter="url(#glow)"/></g></g>
 <g transform="rotate(-14 {cx} {cy})"><g class="stamp" style="opacity:0">
  <rect x="{cx-74}" y="{cy-22}" width="148" height="44" rx="4" fill="{BG}" fill-opacity=".75" stroke="{G}" stroke-width="3"/>
  <text x="{cx}" y="{cy-3}" text-anchor="middle" font-size="15" font-weight="800" letter-spacing="3" fill="{G}">ACCESS</text>
  <text x="{cx}" y="{cy+15}" text-anchor="middle" font-size="15" font-weight="800" letter-spacing="3" fill="{G}">GRANTED</text>
 </g></g>
</g>
<g font-size="12" letter-spacing="2" text-anchor="middle">
 <text class="st1" x="{cx}" y="{cy+118}" fill="{AMBER}">SCANNING BIOMETRICS<tspan class="blink">_</tspan></text>
 <text class="st2" style="opacity:0" x="{cx}" y="{cy+118}" fill="{G}">MATCH 99.7% · VERIFIED</text>
</g>
<line x1="290" y1="70" x2="290" y2="{H-24}" stroke="{G}" stroke-opacity=".22"/>
{''.join(body)}
<text x="{W-24}" y="{H-14}" text-anchor="end" font-size="10.5" letter-spacing="1.5" fill="{DIM}">LAST SEEN: <tspan fill="{G}">ONLINE</tspan> · HUNTING <tspan class="blink" fill="{G}">█</tspan></text>
</svg>""")
    write("dossier.svg", "".join(s))


# ---------------------------------------------------------------- terminal helpers
def term_chrome(W, H, title):
    return f"""<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="#070a08" stroke="{G}" stroke-opacity=".38"/>
<path d="M1 13 a12 12 0 0 1 12 -12 H{W-13} a12 12 0 0 1 12 12 V38 H1 Z" fill="#0c120e"/>
<line x1="1" y1="38.5" x2="{W-1}" y2="38.5" stroke="{G}" stroke-opacity=".25"/>
<circle cx="22" cy="20" r="6" fill="#ff5f57"/><circle cx="42" cy="20" r="6" fill="#febc2e"/><circle cx="62" cy="20" r="6" fill="#28c840"/>
<text x="{W/2}" y="24.5" text-anchor="middle" font-size="12" fill="{MUTE}">{esc(title)}</text>
<text x="{W-18}" y="24.5" text-anchor="end" font-size="11" fill="{RED}"><tspan class="blink">●</tspan> LIVE</text>"""


def seg(parts):
    """parts: list of (text, color[, extra attrs]) -> tspans."""
    out = []
    for p in parts:
        txt, col = p[0], p[1]
        extra = p[2] if len(p) > 2 else ""
        out.append(f'<tspan fill="{col}"{(" " + extra) if extra else ""}>{esc(txt)}</tspan>')
    return "".join(out)


class Timeline:
    """Collects line elements that appear at given times inside a looping terminal."""

    def __init__(self, T, fs=14, x=22, y0=64, lh=21.5, bg="#070a08"):
        self.T, self.fs, self.x, self.y, self.lh, self.bg = T, fs, x, y0, lh, bg
        self.css, self.els, self.n = [], [], 0

    def _cls(self, t_on, t_off=None, fade=0.08):
        self.n += 1
        c = f"k{self.n}"
        self.css.append(kf_show(c, t_on, self.T, t_off=t_off, fade=fade))
        self.css.append(f".{c}{{animation:{c} {self.T}s infinite}}")
        return c

    def line(self, t, parts, y=None, t_off=None, fade=0.08, extra=""):
        yy = self.y if y is None else y
        c = self._cls(t, t_off, fade)
        self.els.append(f'<text class="{c}" style="opacity:0" x="{self.x}" y="{yy:.1f}" {extra}>{seg(parts)}</text>')
        if y is None:
            self.y += self.lh
        return yy

    def typed(self, t, prompt_parts, cmd, dur):
        """Prompt shown at t, then `cmd` typed char by char over `dur` seconds."""
        T, fs = self.T, self.fs
        y = self.y
        c = self._cls(t)
        plen = sum(len(p[0]) for p in prompt_parts)
        cx = self.x + plen * CW * fs
        cw = len(cmd) * CW * fs
        self.n += 1
        k = f"ty{self.n}"
        a, b = pct(t + 0.25, T), pct(t + 0.25 + dur, T)
        h = pct(t + 0.25 + dur + 0.25, T)
        self.css.append(f"@keyframes {k}{{0%,{a:.3f}%{{transform:translateX(0);opacity:1;animation-timing-function:steps({len(cmd)},end)}}"
                        f"{b:.3f}%{{transform:translateX({cw:.1f}px);opacity:1}}{h:.3f}%,100%{{transform:translateX({cw:.1f}px);opacity:0}}}}"
                        f".{k}{{animation:{k} {T}s infinite}}")
        self.els.append(
            f'<g class="{c}" style="opacity:0"><text x="{self.x}" y="{y:.1f}">{seg(prompt_parts)}</text>'
            f'<text x="{cx:.1f}" y="{y:.1f}" fill="{WHITE}" textLength="{cw:.1f}" lengthAdjust="spacing">{esc(cmd)}</text>'
            f'<g class="{k}"><rect x="{cx-1:.1f}" y="{y-fs+1:.1f}" width="{cw+fs+4:.1f}" height="{fs+6}" fill="{self.bg}"/>'
            f'<rect x="{cx:.1f}" y="{y-fs+2:.1f}" width="{fs*CW:.1f}" height="{fs+3}" fill="{G}"/></g></g>')
        self.y += self.lh
        return t + 0.25 + dur

    def frames(self, t0, frame_list, step, y=None, hold_last=True):
        """Swap through several renderings of the same line (progress bars, counters)."""
        yy = self.y if y is None else y
        for i, parts in enumerate(frame_list):
            t_on = t0 + i * step
            last = i == len(frame_list) - 1
            t_off = None if (last and hold_last) else t_on + step
            c = self._cls(t_on, t_off, fade=0.01)
            self.els.append(f'<text class="{c}" style="opacity:0" x="{self.x}" y="{yy:.1f}">{seg(parts)}</text>')
        if y is None:
            self.y += self.lh
        return t0 + len(frame_list) * step


def prompt(path):
    return [("┌──(", G), ("kunal㉿nuage", CYAN, 'font-weight="700"'), (")-[", G), (path, WHITE, 'font-weight="700"'), ("]", G)]


PROMPT2 = [("└─", G), ("$ ", CYAN, 'font-weight="700"')]


# ---------------------------------------------------------------- terminal
def terminal():
    W, T = 900, 15.5
    tl = Timeline(T, fs=13.5, lh=21)
    t = 0.3
    tl.line(t, prompt("~/ops"))
    t = tl.typed(t, PROMPT2, "./engage --scope acme-bank.corp --mode full-red-team --authorized", 1.9)
    t += 0.3
    tl.line(t, [("[*] ", CYAN), ("Loading rules of engagement ", MUTE), ("............................. ", DIM), ("OK", G, 'font-weight="700"')]); t += 0.45
    tl.line(t, [("[*] ", CYAN), ("Passive recon → subdomains · ASN · leaked creds · cloud buckets", MUTE)]); t += 0.5
    tl.line(t, [("[+] ", G), ("1,284", WHITE, 'font-weight="700"'), (" subdomains  ", MUTE), ("312", WHITE, 'font-weight="700"'), (" live hosts  ", MUTE), ("9", RED, 'font-weight="700"'), (" exposed buckets", MUTE)]); t += 0.5
    tl.line(t, [("[*] ", CYAN), ("nmap -sC -sV -p- --min-rate 5000 10.13.37.0/24", WHITE)]); t += 0.55
    tl.line(t, [("    PORT       STATE   SERVICE    VERSION", DIM)]); t += 0.2
    tl.line(t, [("    443/tcp    ", MUTE), ("open    ", G), ("https      ", MUTE), ("nginx 1.18.0", WHITE)]); t += 0.2
    tl.line(t, [("    8080/tcp   ", MUTE), ("open    ", G), ("http       ", MUTE), ("Jenkins 2.x ", WHITE), ("(unauthenticated)", AMBER)]); t += 0.2
    tl.line(t, [("    6443/tcp   ", MUTE), ("open    ", G), ("k8s-api    ", MUTE), ("Kubernetes API server", WHITE)]); t += 0.45
    # progress bar
    N = 20
    fr = []
    for i in range(0, N + 1, 2):
        bar = "█" * i + "░" * (N - i)
        fr.append([("[*] ", CYAN), ("Fuzzing REST + GraphQL  ", MUTE), ("[", DIM), (bar, G), ("] ", DIM), (f"{i*5:3d}%", WHITE)])
    fr[-1] = fr[-1] + [("  2,318 endpoints mapped", MUTE)]
    t = tl.frames(t, fr, 0.16) + 0.25
    findings = [
        ("CRITICAL", RED, "BOLA/IDOR → /api/v2/accounts/{id}  · PII of all customers"),
        ("HIGH    ", AMBER, "SSRF → cloud metadata endpoint reachable"),
        ("HIGH    ", AMBER, "LLM agent → indirect prompt injection → tool abuse"),
    ]
    for sev, col, txt in findings:
        y = tl.y
        # flash highlight bar behind the finding
        tl.n += 1
        k = f"fl{tl.n}"
        tl.css.append(f"@keyframes {k}{{0%,{pct(t,T):.3f}%{{opacity:0}}{pct(t+0.05,T):.3f}%{{opacity:.28}}"
                      f"{pct(t+0.7,T):.3f}%,100%{{opacity:0}}}}.{k}{{animation:{k} {T}s infinite}}")
        tl.els.append(f'<rect class="{k}" style="opacity:0" x="14" y="{y-15:.1f}" width="{W-28}" height="20" rx="3" fill="{col}"/>')
        tl.line(t, [("[!] ", RED, 'font-weight="700"'), (sev, col, 'font-weight="700"'), ("  " + txt, WHITE)])
        t += 0.6
    tl.line(t, [("[+] ", G), ("Chained 4 findings → ", MUTE), ("domain admin", RED, 'font-weight="700"'), (" in 3h 12m", MUTE)]); t += 0.6
    yg = tl.y
    tl.n += 1
    k = f"ag{tl.n}"
    tl.css.append(f"@keyframes {k}{{0%,{pct(t,T):.3f}%{{opacity:0}}{pct(t+0.1,T):.3f}%{{opacity:1}}"
                  f"{pct(t+0.35,T):.3f}%{{opacity:.35}}{pct(t+0.6,T):.3f}%{{opacity:1}}{pct(t+0.85,T):.3f}%{{opacity:.35}}"
                  f"{pct(t+1.1,T):.3f}%,{pct(T-0.5,T):.3f}%{{opacity:1}}{pct(T-0.25,T):.3f}%,100%{{opacity:0}}}}"
                  f".{k}{{animation:{k} {T}s infinite}}")
    tl.els.append(f'<rect class="{k}" style="opacity:0" x="14" y="{yg-15:.1f}" width="{W-28}" height="21" rx="3" fill="{G}" fill-opacity=".14" stroke="{G}" stroke-opacity=".7"/>')
    tl.line(t, [("[✓] ", G, 'font-weight="700"'), ("ACCESS GRANTED", G, 'font-weight="800" letter-spacing="2"'), ("  ·  47 findings  ·  0 false positives  ·  report → ", MUTE), ("client_report.pdf", CYAN)],
            extra='filter="url(#glow)"'); t += 0.6
    tl.line(t, [("[*] ", CYAN), ("Handing over defense intel to the blue team ", MUTE), ("✓", G)]); t += 0.5
    yl = tl.y
    tl.line(t, prompt("~/ops"))
    c = tl._cls(t)
    tl.els.append(f'<g class="{c}" style="opacity:0"><text x="{tl.x}" y="{yl+tl.lh:.1f}">{seg(PROMPT2)}</text>'
                  f'<rect class="blink" x="{tl.x + 4*CW*tl.fs:.1f}" y="{yl+tl.lh-tl.fs+2:.1f}" width="{tl.fs*CW:.1f}" height="{tl.fs+3}" fill="{G}"/></g>')
    tl.y += tl.lh
    H = int(tl.y + 6)
    s = [svg_open(W, H, "\n".join(tl.css))]
    s.append(f"<defs>{glow_filter('glow', 2.2)}"
             f'<pattern id="crt" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".28"/></pattern></defs>')
    s.append(term_chrome(W, H, "kunal@nuage: ~/ops — engagement #0x7F3A"))
    s.append(f'<g font-size="{tl.fs}">' + "\n".join(tl.els) + "</g>")
    s.append(f'<rect x="1" y="39" width="{W-2}" height="{H-40}" rx="11" fill="url(#crt)" pointer-events="none"/>')
    s.append("</svg>")
    write("terminal.svg", "".join(s))
    print("   terminal loop:", T, "s, content ends at", round(t, 2), "s")


# ---------------------------------------------------------------- radar
def radar():
    W, H = 900, 380
    cx, cy, R = 192, 192, 158
    SW = 4.0  # sweep period
    T = 3 * SW  # status loop
    css = [f"""@keyframes ping{{0%{{opacity:1}}70%{{opacity:.18}}100%{{opacity:.18}}}}
@keyframes ring{{0%{{transform:scale(.2);opacity:.9}}60%{{transform:scale(2.6);opacity:0}}100%{{transform:scale(2.6);opacity:0}}}}
.bl{{animation:ping {SW}s linear infinite;opacity:.18}}
.rg{{animation:ring {SW}s ease-out infinite;transform-box:fill-box;transform-origin:center;opacity:0}}
@keyframes eq{{0%,100%{{transform:scaleY(.25)}}50%{{transform:scaleY(1)}}}}
.eq{{animation:eq ease-in-out infinite;transform-box:fill-box;transform-origin:bottom}}
@keyframes dots{{0%{{opacity:.2}}50%{{opacity:1}}100%{{opacity:.2}}}}
"""]
    sweep = []
    n = 26
    for i in range(n):
        a0 = math.radians(-i * 2.4)
        a1 = math.radians(-(i + 1) * 2.4 - 0.3)
        x0, y0 = cx + R * math.cos(a0), cy + R * math.sin(a0)
        x1, y1 = cx + R * math.cos(a1), cy + R * math.sin(a1)
        op = 0.5 * (1 - i / n) ** 1.6
        sweep.append(f'<path d="M{cx},{cy} L{x0:.2f},{y0:.2f} A{R},{R} 0 0 0 {x1:.2f},{y1:.2f} Z" fill="{G}" fill-opacity="{op:.3f}"/>')
    sweep.append(f'<rect x="{cx}" y="{cy-1}" width="{R}" height="2" fill="{WHITE}" filter="url(#glow)"/>')
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{G}" stroke-opacity="{.18 if r < R else .5}" stroke-width="{1 if r < R else 1.5}"/>'
                    for r in (R * 0.25, R * 0.5, R * 0.75, R))
    ticks = []
    for d in range(0, 360, 5):
        a = math.radians(d)
        r1 = R - (10 if d % 30 == 0 else 5)
        ticks.append(f'<line x1="{cx + r1*math.cos(a):.1f}" y1="{cy + r1*math.sin(a):.1f}" x2="{cx + R*math.cos(a):.1f}" y2="{cy + R*math.sin(a):.1f}" '
                     f'stroke="{G}" stroke-opacity="{.7 if d % 30 == 0 else .3}"/>')
    blips_def = [("WEB", 28, 0.62, G), ("API", 104, 0.40, CYAN), ("NETWORK", 192, 0.78, G), ("CLOUD", 262, 0.55, AMBER), ("AI/LLM", 318, 0.68, PURPLE)]
    noise = [(70, 0.88), (150, 0.3), (230, 0.92), (300, 0.22), (350, 0.45), (128, 0.7)]
    blips = []
    for lab, deg, rr, col in blips_def:
        a = math.radians(deg)
        bx, by = cx + rr * R * math.cos(a), cy + rr * R * math.sin(a)
        dl = deg / 360 * SW
        lx = bx + (10 if math.cos(a) >= -0.2 else -10)
        anchor = "start" if math.cos(a) >= -0.2 else "end"
        blips.append(f'<circle class="rg" style="animation-delay:{dl:.2f}s" cx="{bx:.1f}" cy="{by:.1f}" r="7" fill="none" stroke="{col}" stroke-width="1.5"/>'
                     f'<g class="bl" style="animation-delay:{dl:.2f}s"><circle cx="{bx:.1f}" cy="{by:.1f}" r="4.5" fill="{col}" filter="url(#glow)"/>'
                     f'<text x="{lx:.1f}" y="{by-8:.1f}" text-anchor="{anchor}" font-size="10.5" font-weight="700" letter-spacing="1" fill="{col}">{esc(lab)}</text></g>')
    for deg, rr in noise:
        a = math.radians(deg)
        bx, by = cx + rr * R * math.cos(a), cy + rr * R * math.sin(a)
        blips.append(f'<circle class="bl" style="animation-delay:{deg/360*SW:.2f}s" cx="{bx:.1f}" cy="{by:.1f}" r="2" fill="{G}"/>')
    labels = "".join(
        f'<text x="{cx + (R+14)*math.cos(math.radians(d-90)):.1f}" y="{cy + (R+14)*math.sin(math.radians(d-90)) + 4:.1f}" '
        f'text-anchor="middle" font-size="9.5" fill="{DIM}">{d:03d}</text>' for d in range(0, 360, 45))
    # right panel
    px = 410
    rows = [
        ("WEB", "OWASP Top 10 · auth · business logic", G, 0),
        ("API", "REST · GraphQL · BOLA / IDOR", CYAN, 1),
        ("NETWORK", "internal · external · infra", G, 2),
        ("CLOUD", "AWS · Azure · GCP · Docker", AMBER, 3),
        ("AI / LLM", "prompt injection · jailbreaks", PURPLE, 4),
    ]
    panel = [f'<text x="{px}" y="44" font-size="16" font-weight="800" letter-spacing="3" fill="{G}" filter="url(#glow)">TARGET ACQUISITION</text>',
             f'<text x="{W-22}" y="44" text-anchor="end" font-size="11" letter-spacing="1.5" fill="{RED}"><tspan class="blink">●</tspan> SWEEP ACTIVE</text>',
             f'<text x="{px}" y="64" font-size="11" letter-spacing="1" fill="{DIM}">sweep 0x2A · 5 vectors · scope: <tspan fill="{G}">authorized</tspan></text>',
             f'<line x1="{px}" y1="78" x2="{W-22}" y2="78" stroke="{G}" stroke-opacity=".3"/>',
             f'<g font-size="10.5" letter-spacing="2" fill="{DIM}"><text x="{px}" y="96">VECTOR</text><text x="{px+92}" y="96">ATTACK SURFACE</text><text x="{W-22}" y="96" text-anchor="end">STATUS</text></g>']
    for lab, surf, col, i in rows:
        y = 126 + i * 38
        t_hit = 1.2 + i * 1.75
        a = pct(t_hit, T)
        b = pct(t_hit + 0.9, T)
        e = pct(T - 0.4, T)
        css.append(f"@keyframes sA{i}{{0%,{a:.3f}%{{opacity:1}}{a+0.01:.3f}%,{e:.3f}%{{opacity:0}}{e+0.01:.3f}%,100%{{opacity:1}}}}"
                   f"@keyframes sB{i}{{0%,{a:.3f}%{{opacity:0}}{a+0.01:.3f}%,{b:.3f}%{{opacity:1}}{b+0.01:.3f}%,100%{{opacity:0}}}}"
                   f"@keyframes sC{i}{{0%,{b:.3f}%{{opacity:0}}{b+0.01:.3f}%,{e:.3f}%{{opacity:1}}{e+0.01:.3f}%,100%{{opacity:0}}}}"
                   f"@keyframes pb{i}{{0%{{transform:scaleX(0)}}{a:.3f}%,{e:.3f}%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}"
                   f".sA{i}{{animation:sA{i} {T}s infinite}}.sB{i}{{animation:sB{i} {T}s infinite}}.sC{i}{{animation:sC{i} {T}s infinite}}"
                   f".pb{i}{{animation:pb{i} {T}s linear infinite;transform-box:fill-box;transform-origin:left}}")
        panel.append(
            f'<rect x="{px-8}" y="{y-18}" width="{W-22-px+16}" height="30" rx="4" fill="{col}" fill-opacity=".04" stroke="{col}" stroke-opacity=".18"/>'
            f'<text x="{px}" y="{y}" font-size="12.5" font-weight="700" letter-spacing="1" fill="{col}">{esc(lab)}</text>'
            f'<text x="{px+92}" y="{y}" font-size="12" fill="{MUTE}">{esc(surf)}</text>'
            f'<rect x="{px}" y="{y+5}" width="{W-22-px-110}" height="2" fill="{DIM}" fill-opacity=".4"/>'
            f'<rect class="pb{i}" x="{px}" y="{y+5}" width="{W-22-px-110}" height="2" fill="{col}"/>'
            f'<g font-size="11.5" font-weight="700" letter-spacing="1.5" text-anchor="end">'
            f'<text class="sA{i}" x="{W-30}" y="{y}" fill="{AMBER}">SCANNING<tspan style="animation:dots .9s infinite">…</tspan></text>'
            f'<text class="sB{i}" style="opacity:0" x="{W-30}" y="{y}" fill="{RED}">VULN FOUND</text>'
            f'<text class="sC{i}" style="opacity:0" x="{W-30}" y="{y}" fill="{G}">PWNED ✓</text></g>')
    # equalizer
    eq = []
    for j in range(25):
        hgt = random.randint(8, 22)
        eq.append(f'<rect class="eq" style="animation-duration:{random.uniform(.5,1.3):.2f}s;animation-delay:-{random.uniform(0,1):.2f}s" '
                  f'x="{px + 112 + j*7}" y="{352-hgt}" width="4" height="{hgt}" fill="{G}" fill-opacity="{random.uniform(.45,.95):.2f}"/>')
    panel.append(f'<text x="{px}" y="350" font-size="10.5" letter-spacing="1.5" fill="{DIM}">NET ACTIVITY</text>' + "".join(eq) +
                 f'<text x="{W-22}" y="350" text-anchor="end" font-size="10.5" letter-spacing="1" fill="{DIM}">PKTS <tspan fill="{G}">48.2k/s</tspan> · RTT <tspan fill="{G}">12ms</tspan></text>')
    s = [svg_open(W, H, "\n".join(css))]
    s.append(f"""<defs>{glow_filter("glow", 2.5)}
<radialGradient id="rbg"><stop offset="0" stop-color="{G}" stop-opacity=".12"/><stop offset="1" stop-color="{G}" stop-opacity=".02"/></radialGradient>
<clipPath id="rc"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>
<pattern id="grid" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M16 0H0V16" fill="none" stroke="{G}" stroke-opacity=".06"/></pattern>
</defs>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{G}" stroke-opacity=".38"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="url(#grid)"/>
<circle cx="{cx}" cy="{cy}" r="{R}" fill="#000"/><circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#rbg)"/>
{rings}{''.join(ticks)}
<line x1="{cx-R}" y1="{cy}" x2="{cx+R}" y2="{cy}" stroke="{G}" stroke-opacity=".18"/><line x1="{cx}" y1="{cy-R}" x2="{cx}" y2="{cy+R}" stroke="{G}" stroke-opacity=".18"/>
{labels}
<g clip-path="url(#rc)"><g>{''.join(sweep)}<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{SW}s" repeatCount="indefinite"/></g></g>
{''.join(blips)}
<circle cx="{cx}" cy="{cy}" r="3" fill="{WHITE}"/>
<line x1="385" y1="24" x2="385" y2="{H-24}" stroke="{G}" stroke-opacity=".22"/>
{''.join(panel)}
</svg>""")
    write("radar.svg", "".join(s))


# ---------------------------------------------------------------- impact counters
def impact():
    W, H, T = 900, 172, 9.0
    cards = [
        ("VULNERABILITIES FOUND", ["0", "1,900", "3,600", "5,100", "6,400", "7,500", "8,400", "9,100", "9,600", "9,900", "10,000+"], "found · triaged · reported", G),
        ("LOSSES PREVENTED", ["$0", "$1.9M", "$3.6M", "$5.1M", "$6.4M", "$7.5M", "$8.4M", "$9.1M", "$9.6M", "$9.9M", "$10M+"], "for enterprise & banking", CYAN),
        ("SECURITY ASSESSMENTS", ["0", "3", "6", "8", "10", "12", "14", "15", "16", "17", "17+"], "web · api · network · cloud", AMBER),
        ("YEARS IN THE FIELD", ["0", "1", "2", "3", "4", "5", "5", "6", "6", "7", "7+"], "and still hunting", RED),
    ]
    cw, gap = 213, 16
    lh = 50
    css = []
    body = []
    for i, (lab, frames, cap, col) in enumerate(cards):
        x = i * (cw + gap) + 0.5
        cxm = x + cw / 2
        n = len(frames)
        t0 = 0.5 + i * 0.3
        a, b = pct(t0, T), pct(t0 + 1.7, T)
        css.append(f"@keyframes od{i}{{0%,{a:.3f}%{{transform:translateY(0);animation-timing-function:steps({n-1},end)}}"
                   f"{b:.3f}%,100%{{transform:translateY(-{(n-1)*lh}px)}}}}.od{i}{{animation:od{i} {T}s infinite}}"
                   f"@keyframes bar{i}{{0%,{a:.3f}%{{transform:scaleX(0)}}{b:.3f}%,100%{{transform:scaleX(1)}}}}"
                   f".bar{i}{{animation:bar{i} {T}s infinite;transform-box:fill-box;transform-origin:left}}"
                   f"@keyframes gl{i}{{0%,{b:.3f}%{{opacity:0}}{pct(t0+1.9,T):.3f}%{{opacity:.9}}{pct(t0+2.6,T):.3f}%,100%{{opacity:.15}}}}"
                   f".gl{i}{{animation:gl{i} {T}s infinite}}")
        strip = "".join(f'<text x="{cxm:.1f}" y="{100 + k*lh}" text-anchor="middle">{esc(v)}</text>' for k, v in enumerate(frames))
        body.append(f"""<g>
<rect x="{x}" y="0.5" width="{cw}" height="{H-1}" rx="10" fill="{PANEL}" stroke="{col}" stroke-opacity=".35"/>
<rect class="gl{i}" style="opacity:0" x="{x}" y="0.5" width="{cw}" height="{H-1}" rx="10" fill="none" stroke="{col}" stroke-width="2" filter="url(#glow)"/>
{corners(x+8, 8.5, cw-16, H-17, l=12, color=col, sw=1.5, op=.8)}
<text x="{cxm:.1f}" y="38" text-anchor="middle" font-size="10.5" font-weight="700" letter-spacing="2" fill="{col}">{esc(lab)}</text>
<g clip-path="url(#oc{i})"><g class="od{i}" font-size="38" font-weight="800" fill="{WHITE}" filter="url(#glow2)">{strip}</g></g>
<rect x="{x+22}" y="122" width="{cw-44}" height="4" rx="2" fill="{col}" fill-opacity=".15"/>
<rect class="bar{i}" x="{x+22}" y="122" width="{cw-44}" height="4" rx="2" fill="{col}"/>
<text x="{cxm:.1f}" y="148" text-anchor="middle" font-size="10.5" letter-spacing=".5" fill="{MUTE}">{esc(cap)}</text>
</g>""")
    clips = "".join(f'<clipPath id="oc{i}"><rect x="{i*(cw+gap)}" y="60" width="{cw}" height="52"/></clipPath>' for i in range(4))
    s = [svg_open(W, H, "\n".join(css))]
    s.append(f"<defs>{glow_filter('glow', 4)}{glow_filter('glow2', 2)}{clips}</defs>")
    s.append("".join(body))
    s.append("</svg>")
    write("impact.svg", "".join(s))


# ---------------------------------------------------------------- kill chain
def killchain():
    W, H, T = 900, 214, 9.0
    nodes = [("RECON", "T1595", G), ("ENUMERATE", "T1046", G), ("EXPLOIT", "T1190", RED), ("PRIV-ESC", "T1068", RED),
             ("LATERAL", "T1021", AMBER), ("OBJECTIVE", "TA0010", AMBER), ("REPORT", "DEFENSE INTEL", CYAN)]
    x0, x1, y = 78, 822, 102
    n = len(nodes)
    xs = [x0 + i * (x1 - x0) / (n - 1) for i in range(n)]
    L = x1 - x0
    ta, tb = 0.5, 6.5
    css = [f"""@keyframes prog{{0%,{pct(ta,T):.3f}%{{stroke-dashoffset:{L}}}{pct(tb,T):.3f}%,{pct(T-0.5,T):.3f}%{{stroke-dashoffset:0;opacity:1}}{pct(T-0.2,T):.3f}%,100%{{stroke-dashoffset:0;opacity:0}}}}
.prog{{stroke-dasharray:{L};animation:prog {T}s linear infinite}}
@keyframes pkt{{0%,{pct(ta,T):.3f}%{{transform:translateX(0);opacity:1}}{pct(tb,T):.3f}%{{transform:translateX({L}px);opacity:1}}{pct(tb+0.2,T):.3f}%,100%{{transform:translateX({L}px);opacity:0}}}}
.pkt{{animation:pkt {T}s linear infinite}}
@keyframes flow{{to{{stroke-dashoffset:-24}}}}
.flow{{stroke-dasharray:4 8;animation:flow 1s linear infinite}}
"""]
    hexes = []
    for i, ((lab, tid, col), x) in enumerate(zip(nodes, xs)):
        t_hit = ta + (tb - ta) * i / (n - 1)
        a, e = pct(t_hit, T), pct(T - 0.5, T)
        css.append(f"@keyframes on{i}{{0%,{a:.3f}%{{opacity:0}}{a+0.6:.3f}%,{e:.3f}%{{opacity:1}}{pct(T-0.2,T):.3f}%,100%{{opacity:0}}}}"
                   f".on{i}{{animation:on{i} {T}s infinite}}"
                   f"@keyframes bu{i}{{0%,{a:.3f}%{{transform:scale(1);opacity:0}}{a+0.3:.3f}%{{transform:scale(1);opacity:1}}{a+9:.3f}%,100%{{transform:scale(2);opacity:0}}}}"
                   f".bu{i}{{animation:bu{i} {T}s infinite;transform-box:fill-box;transform-origin:center}}")
        r = 30
        pts = " ".join(f"{x + r*math.cos(math.radians(60*k+30)):.1f},{y + r*math.sin(math.radians(60*k+30)):.1f}" for k in range(6))
        hexes.append(f"""<g>
<polygon class="bu{i}" style="opacity:0" points="{pts}" fill="none" stroke="{col}" stroke-width="1.5"/>
<polygon points="{pts}" fill="#000" stroke="{DIM}" stroke-width="1.5"/>
<g class="on{i}" style="opacity:0"><polygon points="{pts}" fill="{col}" fill-opacity=".16" stroke="{col}" stroke-width="2" filter="url(#glow)"/></g>
<text x="{x:.1f}" y="{y+5}" text-anchor="middle" font-size="14" font-weight="800" fill="{WHITE}">{i+1:02d}</text>
<text x="{x:.1f}" y="{y+56}" text-anchor="middle" font-size="11.5" font-weight="700" letter-spacing="1.5" fill="{col}">{esc(lab)}</text>
<text x="{x:.1f}" y="{y+74}" text-anchor="middle" font-size="10" letter-spacing="1" fill="{DIM}">{esc(tid)}</text>
</g>""")
    s = [svg_open(W, H, "\n".join(css))]
    s.append(f"""<defs>{glow_filter("glow", 3)}<filter id="glowL" filterUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="pg" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0"><stop offset="0" stop-color="{G}"/><stop offset=".45" stop-color="{RED}"/><stop offset=".75" stop-color="{AMBER}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<pattern id="grid" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M16 0H0V16" fill="none" stroke="{G}" stroke-opacity=".06"/></pattern></defs>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{G}" stroke-opacity=".38"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="url(#grid)"/>
<text x="22" y="34" font-size="13" font-weight="800" letter-spacing="3" fill="{G}">ATTACK LIFECYCLE</text>
<text x="222" y="34" font-size="11" letter-spacing="1" fill="{DIM}">// how an engagement unfolds</text>
<text x="{W-22}" y="34" text-anchor="end" font-size="11" letter-spacing="1.5" fill="{MUTE}">MITRE ATT&amp;CK ALIGNED</text>
<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{DIM}" stroke-width="2" class="flow"/>
<line class="prog" x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="url(#pg)" stroke-width="3" filter="url(#glowL)"/>
{''.join(hexes)}
<g class="pkt"><circle cx="{x0}" cy="{y}" r="6" fill="{WHITE}" filter="url(#glow)"/><circle cx="{x0}" cy="{y}" r="12" fill="none" stroke="{WHITE}" stroke-opacity=".5"/></g>
</svg>""")
    write("killchain.svg", "".join(s))


# ---------------------------------------------------------------- arsenal
def arsenal():
    W, T = 900, 14.0
    tl = Timeline(T, fs=13.5, lh=22)
    t = 0.3
    tl.line(t, prompt("/arsenal"))
    t = tl.typed(t, PROMPT2, "tree -L 1 --tools /arsenal", 1.0) + 0.3
    tl.line(t, [("/arsenal", CYAN, 'font-weight="700"')]); t += 0.2
    groups = [
        ("recon/", ["nmap", "nessus", "wireshark"], CYAN),
        ("web-api/", ["burp-suite", "owasp-zap", "sqlmap"], AMBER),
        ("exploit/", ["metasploit"], RED),
        ("cloud/", ["aws", "azure", "gcp", "docker"], CYAN),
        ("ai-redteam/", ["prompt-injection", "jailbreaks", "data-leakage"], PURPLE),
        ("lang/", ["python", "bash", "javascript", "java"], AMBER),
        ("os/", ["kali-linux", "parrot-os"], G),
        ("frameworks/", ["OWASP-Top-10", "MITRE-ATT&CK", "NIST", "ISO-27001", "PTES", "CVE-research"], WHITE),
    ]
    total = 0
    for gi, (d, tools, col) in enumerate(groups):
        branch = "└── " if gi == len(groups) - 1 else "├── "
        parts = [(branch, DIM), (f"{d:<14}", G, 'font-weight="700"')]
        for k, tool in enumerate(tools):
            parts.append((tool, col))
            if k < len(tools) - 1:
                parts.append(("  ·  ", DIM))
        total += len(tools)
        tl.line(t, parts)
        t += 0.28
    t += 0.15
    tl.line(t, [("", G)])
    tl.y -= tl.lh
    tl.line(t, [(f"{len(groups)} directories, {total} weapons loaded  ", MUTE), ("[ ARMED ]", RED, 'font-weight="800" letter-spacing="2"')])
    t += 0.5
    yl = tl.y
    tl.line(t, prompt("/arsenal"))
    c = tl._cls(t)
    tl.els.append(f'<g class="{c}" style="opacity:0"><text x="{tl.x}" y="{yl+tl.lh:.1f}">{seg(PROMPT2)}</text>'
                  f'<rect class="blink" x="{tl.x + 4*CW*tl.fs:.1f}" y="{yl+tl.lh-tl.fs+2:.1f}" width="{tl.fs*CW:.1f}" height="{tl.fs+3}" fill="{G}"/></g>')
    tl.y += tl.lh
    H = int(tl.y + 4)
    # selection bar sweeping over the tree rows once listing is done
    rows_top = 64 + 3 * tl.lh - 16
    nrows = len(groups)
    t_sel = t + 0.2
    kf = [f"0%,{pct(t_sel,T):.3f}%{{opacity:0;transform:translateY(0)}}"]
    step = (T - 0.8 - t_sel) / nrows
    for r in range(nrows):
        kf.append(f"{pct(t_sel + r*step,T):.3f}%{{opacity:1;transform:translateY({r*tl.lh}px)}}")
    kf.append(f"{pct(T-0.6,T):.3f}%{{opacity:1;transform:translateY({(nrows-1)*tl.lh}px)}}{pct(T-0.4,T):.3f}%,100%{{opacity:0;transform:translateY({(nrows-1)*tl.lh}px)}}")
    tl.css.append("@keyframes sel{" + "".join(kf) + "}.sel{animation:sel %ss steps(1) infinite}" % T)
    s = [svg_open(W, H, "\n".join(tl.css))]
    s.append(f'<defs><pattern id="crt" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".28"/></pattern></defs>')
    s.append(term_chrome(W, H, "kunal@nuage: /arsenal"))
    s.append(f'<rect class="sel" style="opacity:0" x="14" y="{rows_top}" width="{W-28}" height="{tl.lh}" rx="3" fill="{G}" fill-opacity=".09" stroke="{G}" stroke-opacity=".35"/>')
    s.append(f'<g font-size="{tl.fs}">' + "\n".join(tl.els) + "</g>")
    s.append(f'<rect x="1" y="39" width="{W-2}" height="{H-40}" rx="11" fill="url(#crt)"/>')
    s.append("</svg>")
    write("arsenal.svg", "".join(s))


# ---------------------------------------------------------------- footer
def footer():
    W, H = 900, 150
    rain_css, rain = matrix_rain(W, H, step=22, fs=12, op=0.2)
    css = rain_css + """
@keyframes gl{0%,90%,100%{transform:translate(0,0)}91%{transform:translate(-4px,0)}93%{transform:translate(4px,1px)}95%{transform:translate(-2px,0)}97%{transform:translate(0,0)}}
.g1{animation:gl 2.8s infinite}.g2{animation:gl 2.8s infinite reverse}"""
    s = [svg_open(W, H, css)]
    s.append(f"""<defs>{glow_filter("glow", 4)}<clipPath id="fr"><rect width="{W}" height="{H}" rx="12"/></clipPath>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient></defs>
<g clip-path="url(#fr)"><rect width="{W}" height="{H}" fill="{BG}"/>{rain}<rect width="{W}" height="{H}" fill="url(#fade)" opacity=".6"/>
<g font-size="26" font-weight="800" letter-spacing="6" text-anchor="middle">
<text class="g1" x="450" y="66" fill="{RED}" opacity=".6">[ SESSION TERMINATED ]</text>
<text class="g2" x="450" y="66" fill="{CYAN}" opacity=".6">[ SESSION TERMINATED ]</text>
<text x="450" y="66" fill="{G}" filter="url(#glow)">[ SESSION TERMINATED ]</text></g>
<text x="450" y="98" text-anchor="middle" font-size="13" letter-spacing="3" fill="{MUTE}">stay patched · stay paranoid · break it before they do<tspan class="blink" fill="{G}"> █</tspan></text>
<text x="450" y="128" text-anchor="middle" font-size="10.5" letter-spacing="1.5" fill="{DIM}">Connection to 10.13.37.1 closed by remote host.</text>
</g><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="none" stroke="{G}" stroke-opacity=".35"/>
</svg>""")
    write("footer.svg", "".join(s))


# ---------------------------------------------------------------- social buttons
def socials():
    items = [("linkedin", "LINKEDIN", "in/kunalnamdas", CYAN), ("github", "GITHUB", "@KunalNamdas", G),
             ("youtube", "YOUTUBE", "@Computer.Comrades", RED), ("x", "X / TWITTER", "@kunaalnamdas", WHITE),
             ("instagram", "INSTAGRAM", "@computer.comrades", PURPLE), ("portfolio", "PORTFOLIO", "kunalnamdas.github.io", AMBER),
             ("email", "EMAIL", "namdaskunaal@gmail.com", G)]
    W, H = 200, 50
    for i, (slug, lab, sub, col) in enumerate(items):
        d = -i * 0.37
        css = ("@keyframes pg{0%{transform:scale(.6);opacity:.9}70%,100%{transform:scale(2.4);opacity:0}}"
               f".pg{{animation:pg 1.8s ease-out infinite;animation-delay:{d:.2f}s;transform-box:fill-box;transform-origin:center}}")
        svg = svg_open(W, H, css) + f"""<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="8" fill="{PANEL}" stroke="{col}" stroke-opacity=".55"/>
<rect x="1" y="1" width="4" height="{H-2}" rx="2" fill="{col}"/>
<circle class="pg" cx="{W-18}" cy="18" r="4" fill="none" stroke="{col}" stroke-width="1.5"/>
<circle cx="{W-18}" cy="18" r="3.5" fill="{col}"/>
<text x="16" y="22" font-size="12.5" font-weight="800" letter-spacing="2" fill="{col}">{esc(lab)}</text>
<text x="16" y="39" font-size="10.5" fill="{MUTE}">{esc(sub)}</text>
</svg>"""
        write(f"ping-{slug}.svg", svg)


# ---------------------------------------------------------------- placeholders for workflow-generated cards
def placeholders(pdir):
    os.makedirs(pdir, exist_ok=True)
    for name, W, H, title in [("stats.svg", 495, 195, "OPERATOR TELEMETRY"), ("streak.svg", 495, 195, "STREAK MONITOR"),
                              ("snake.svg", 880, 120, "CONTRIBUTION SNAKE")]:
        svg = svg_open(W, H, "@keyframes sp{to{transform:rotate(360deg)}}.sp{animation:sp 1.2s linear infinite;transform-box:fill-box;transform-origin:center}") + f"""
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="10" fill="{PANEL}" stroke="{G}" stroke-opacity=".35" stroke-dasharray="6 6"/>
<text x="{W/2}" y="{H/2-16}" text-anchor="middle" font-size="13" font-weight="800" letter-spacing="3" fill="{G}">{title}</text>
<g transform="translate({W/2-92},{H/2+4})"><circle class="sp" cx="0" cy="0" r="7" fill="none" stroke="{AMBER}" stroke-width="2" stroke-dasharray="30 14"/></g>
<text x="{W/2-78}" y="{H/2+8}" font-size="11.5" letter-spacing="1.5" fill="{AMBER}">AWAITING FIRST SYNC<tspan class="blink">_</tspan></text>
<text x="{W/2}" y="{H/2+32}" text-anchor="middle" font-size="10" fill="{DIM}">Actions → Refresh profile cards → Run workflow</text>
</svg>"""
        dest = os.path.join(pdir, name)
        if os.path.exists(dest):  # never overwrite cards the workflow already generated
            continue
        with open(dest, "w", encoding="utf-8") as f:
            f.write(svg)
        print("placeholder", name)


if __name__ == "__main__":
    header(); ticker(); dossier(); terminal(); radar(); impact(); killchain(); arsenal(); footer(); socials()
    placeholders(os.path.join(os.path.dirname(os.path.abspath(OUT)), "profile"))
