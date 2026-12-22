"""Generate every visual on the profile README as hand-written, animated SVG.

Run:  python3 scripts/build_assets.py      (standard library only; writes assets/*.svg)

Design: a cinematic neon-night theme (deep violet sky, synthwave sun, New Delhi skyline, a glowing
pixel name). Every card carries its own dark background, so it looks the same on GitHub's light
and dark themes. GitHub shows SVG through <img>: CSS animation works, scripts and web fonts don't,
so everything is drawn from shapes, and every card stops moving under prefers-reduced-motion.

Brand logos come from scripts/icons.json, extracted from the simple-icons package (CC0).
Facts must match README.md and the linked repos. Edit the tables below, never the SVGs.
"""

from __future__ import annotations

import base64
import json
import math
import random
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
ICONS = json.loads((Path(__file__).resolve().parent / "icons.json").read_text(encoding="utf-8"))
MEDIA = Path(__file__).resolve().parent / "media"  # fig.webp: cut-out photo; dither.png: neon pixel portrait


def data_uri(name: str) -> str:
    """Embed an image from scripts/media, because GitHub blocks external images inside an SVG."""
    mime = {"webp": "image/webp", "png": "image/png", "jpg": "image/jpeg"}[name.rsplit(".", 1)[1]]
    return f"data:{mime};base64," + base64.b64encode((MEDIA / name).read_bytes()).decode("ascii")

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Inter','Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

# Neon-night palette
INK = "#07051a"
NIGHT = "#120a33"
PLUM = "#2a0c4e"
TEXT = "#f4f1ff"
MUTED = "#b8b0d9"
CYAN = "#00e5ff"
MAGENTA = "#ff2bd6"
VIOLET = "#8b5cf6"
ORANGE = "#ff8a00"
LIME = "#a3ff12"
GOLD = "#ffd23f"
CORAL = "#ff5e7e"

REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"

FACTS = {
    "name": "KANAV JEET SINGH",
    "role": "Forward-Deployed AI · Applied AI · LLM agents & evals",
    "also": "AI researcher · creative system-design builder",
    "where": "Tatras Data · Delhi NCR, India",
    "ticker": [
        "2× national hackathon winner · SIH 2024 · MahaKumbh AI 2025",
        "2 international publications · Springer Nature · Elsevier",
        "5 client AI projects built: discovery → PoC → production",
        "International AI research · Eastern International University, Vietnam",
        "Ships on AWS: EC2 · ECS · RDS · ElastiCache · Terraform",
        "1,350+ tests running in CI across 6 public repos",
    ],
}


# ---------------------------------------------------------------- helpers
def svg(w: int, h: int, label: str, style: str, body: str, hidden: bool = False) -> str:
    head = 'aria-hidden="true"' if hidden else f'role="img" aria-label="{escape(label)}"'
    title = "" if hidden else f"<title>{escape(label)}</title>\n"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" {head}>\n'
            f"{title}<style>{style}{REDUCED}</style>\n{body}\n</svg>\n")


def text(x, y, s, size, fill, weight=400, family=SANS, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def text_width(s: str, size: float) -> float:
    narrow, wide = set("ilIjtf.,:;·|!()[]' "), set("mwMW@")
    return sum(0.30 if c in narrow else 0.86 if c in wide else 0.66 if c.isupper() else 0.55 for c in s) * size


def logo(slug: str, x: float, y: float, size: float, fill: str) -> str:
    """Place a 24x24 simple-icons path at (x, y), scaled to size."""
    return f'<path transform="translate({x:.1f},{y:.1f}) scale({size / 24:.4f})" d="{ICONS[slug]["path"]}" fill="{fill}"/>'


def stars(rng: random.Random, n: int, w: int, max_y: int) -> str:
    out = []
    for _ in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, max_y)
        r = rng.choice((0.6, 0.8, 1.0, 1.3, 1.7))
        out.append(f'<circle class="tw" style="animation-delay:-{rng.uniform(0, 4):.2f}s" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff"/>')
    return "".join(out)


TWINKLE = ".tw{animation:tw 3.2s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}"


def edge(gid: str, *cols: str) -> str:
    stops = "".join(f'<stop offset="{i / (len(cols) - 1):.2f}" stop-color="{c}"/>' for i, c in enumerate(cols))
    return f'<linearGradient id="{gid}" x1="0" x2="1">{stops}</linearGradient>'


# ---------------------------------------------------------------- pixel font (5x7)
GLYPHS = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    " ": ["00000"] * 7,
}


def pixel_text(s: str, x0: float, y0: float, px: float, fill: str, gap: float = 1.0) -> tuple[str, float]:
    """Draw s in the 5x7 pixel font; returns (svg, width). Pixels boot in one after another."""
    cells, cx, k = [], x0, 0
    for ch in s:
        for r, row in enumerate(GLYPHS[ch]):
            for c, bit in enumerate(row):
                if bit == "1":
                    cells.append(f'<rect class="px" style="animation-delay:{(k % 41) * 0.03:.2f}s" x="{cx + c * px:.1f}" '
                                 f'y="{y0 + r * px:.1f}" width="{px - gap:.1f}" height="{px - gap:.1f}" fill="{fill}"/>')
                    k += 1
        cx += 6 * px
    return "".join(cells), cx - x0 - px


# ---------------------------------------------------------------- New Delhi skyline
def skyline(base: int, w: int, rng: random.Random) -> str:
    sil = "#0b0620"
    parts, x = [], 0
    while x < w:  # towers with lit windows
        bw, bh = rng.randint(34, 70), rng.randint(36, 110)
        parts.append(f'<rect x="{x}" y="{base - bh}" width="{bw}" height="{bh}" fill="{sil}"/>')
        for wy in range(base - bh + 10, base - 8, 14):
            for wx in range(x + 6, x + bw - 8, 11):
                if rng.random() < 0.33:
                    col = rng.choice((GOLD, CYAN, MAGENTA, ORANGE))
                    parts.append(f'<rect class="win" style="animation-delay:-{rng.uniform(0, 6):.1f}s" x="{wx}" y="{wy}" '
                                 f'width="5" height="6" fill="{col}" opacity=".85"/>')
        x += bw + rng.randint(2, 10)
    g = 640  # India Gate
    parts.append(f'<path d="M{g - 50},{base} V{base - 150} H{g + 50} V{base} H{g + 22} V{base - 92} '
                 f'a22,26 0 0 0 -44,0 V{base} Z" fill="{sil}"/>')
    parts.append(f'<rect x="{g - 58}" y="{base - 168}" width="116" height="20" fill="{sil}"/>')
    parts.append(f'<rect x="{g - 32}" y="{base - 186}" width="64" height="20" fill="{sil}"/>')
    parts.append(f'<path d="M{g - 20},{base - 186} q20,-24 40,0 Z" fill="{sil}"/>')
    q = 470  # Qutub Minar: tapered tower with balconies
    parts.append(f'<path d="M{q - 18},{base} L{q - 7},{base - 190} L{q + 7},{base - 190} L{q + 18},{base} Z" fill="{sil}"/>')
    for yy in (base - 50, base - 95, base - 135, base - 168):
        half = 20 - (base - yy) * 0.048 + 6
        parts.append(f'<rect x="{q - half:.1f}" y="{yy}" width="{2 * half:.1f}" height="6" fill="{sil}"/>')
    parts.append(f'<rect x="{q - 4}" y="{base - 202}" width="8" height="14" fill="{sil}"/>')
    lt = 250  # Lotus Temple: layered petals
    for wd, ht in ((120, 58), (90, 78), (56, 94)):
        parts.append(f'<path d="M{lt - wd / 2},{base} Q{lt - wd / 4},{base - ht} {lt},{base - ht - 6} '
                     f'Q{lt + wd / 4},{base - ht} {lt + wd / 2},{base} Z" fill="{sil}"/>')
    parts.append(f'<rect y="{base}" width="{w}" height="3" fill="url(#rim)"/>')
    return "".join(parts)


# ---------------------------------------------------------------- banner
FIG_W, FIG_H = 276, 478  # the cut-out photo is 323x560
FIG_X = 898


def banner() -> str:
    w, h, base = 1200, 440, 400
    rng = random.Random(7)
    name, nw = pixel_text(FACTS["name"], 64, 70, 7.6, "url(#pxg)")
    style = (
        TWINKLE
        + ".px{animation:pxin .9s ease-out both}@keyframes pxin{0%{opacity:0}100%{opacity:1}}"
        ".win{animation:win 6s steps(1) infinite}@keyframes win{0%,100%{opacity:.85}40%{opacity:.25}70%{opacity:.95}}"
        ".n1{animation:drift 18s ease-in-out infinite alternate}.n2{animation:drift 24s ease-in-out infinite alternate-reverse}"
        "@keyframes drift{0%{transform:translate(0,0)}100%{transform:translate(60px,-20px)}}"
        ".shoot{animation:sh 7s linear infinite}@keyframes sh{0%{transform:translate(0,0);opacity:0}4%{opacity:1}"
        "14%{transform:translate(-420px,180px);opacity:0}100%{opacity:0}}"
        ".scan{animation:scan 6s linear infinite}@keyframes scan{0%{transform:translateY(-40px)}100%{transform:translateY(480px)}}"
        ".blink{animation:bl 1.4s ease-in-out infinite}@keyframes bl{50%{opacity:.2}}"
        ".sun{animation:sun 6s ease-in-out infinite}@keyframes sun{50%{transform:translateY(5px)}}"
        ".name{animation:glow 4s ease-in-out infinite}@keyframes glow{50%{opacity:.82}}"
        ".rim{animation:rim 3.6s ease-in-out infinite}@keyframes rim{50%{opacity:.45}}"
    )
    sx, sy, sr = 1036, 282, 186
    stripes = "".join(f'<rect x="{sx - sr}" y="{sy - 70 + i * 12}" width="{2 * sr}" height="{2 + i * 0.8:.1f}" fill="{NIGHT}"/>'
                      for i in range(1, 8))
    body = f"""<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset=".55" stop-color="{NIGHT}"/><stop offset="1" stop-color="{PLUM}"/></linearGradient>
<radialGradient id="g1"><stop offset="0" stop-color="{MAGENTA}" stop-opacity=".55"/><stop offset="1" stop-color="{MAGENTA}" stop-opacity="0"/></radialGradient>
<radialGradient id="g2"><stop offset="0" stop-color="{CYAN}" stop-opacity=".42"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<radialGradient id="g3"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".6"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
<linearGradient id="sunG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD}"/><stop offset=".5" stop-color="{ORANGE}"/><stop offset="1" stop-color="{MAGENTA}"/></linearGradient>
<linearGradient id="pxg" gradientUnits="userSpaceOnUse" x1="64" y1="0" x2="{64 + nw:.0f}" y2="0"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="#ffffff"/><stop offset="1" stop-color="{MAGENTA}"/></linearGradient>
{edge("rim", CYAN, MAGENTA, ORANGE)}
<linearGradient id="scanG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".09"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>
<filter id="glow" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="clip"><rect width="{w}" height="{h}" rx="22"/></clipPath>
<filter id="rimf" x="-20%" y="-10%" width="140%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="3" result="d"/>
<feGaussianBlur in="d" stdDeviation="7" result="b"/><feFlood flood-color="{MAGENTA}"/><feComposite in2="b" operator="in"/></filter>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}" stop-opacity="0"/><stop offset="1" stop-color="{INK}"/></linearGradient>
</defs>
<g clip-path="url(#clip)">
<rect width="{w}" height="{h}" fill="url(#sky)"/>
<ellipse class="n1" cx="220" cy="120" rx="320" ry="150" fill="url(#g1)"/>
<ellipse class="n2" cx="980" cy="90" rx="340" ry="160" fill="url(#g2)"/>
<ellipse class="n1" cx="700" cy="250" rx="320" ry="120" fill="url(#g3)"/>
{stars(rng, 140, w, 300)}
<g class="shoot"><line x1="1120" y1="40" x2="1200" y2="6" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".9"/></g>
<g class="sun"><circle cx="{sx}" cy="{sy}" r="{sr}" fill="url(#sunG)" opacity=".95"/>{stripes}</g>
{skyline(base, w, rng)}
<rect y="{base + 3}" width="{w}" height="{h - base}" fill="{INK}"/>
<image class="rim" href="{data_uri('fig.webp')}" x="{FIG_X}" y="18" width="{FIG_W}" height="{FIG_H}" filter="url(#rimf)"/>
<image href="{data_uri('fig.webp')}" x="{FIG_X}" y="18" width="{FIG_W}" height="{FIG_H}"/>
<rect x="{FIG_X - 20}" y="360" width="{FIG_W + 40}" height="80" fill="url(#fade)"/>
<rect class="scan" width="{w}" height="40" fill="url(#scanG)"/>
<g class="name" filter="url(#glow)">{name}</g>
<rect x="64" y="22" width="300" height="28" rx="14" fill="{INK}" fill-opacity=".6" stroke="{LIME}" stroke-opacity=".7"/>
<circle class="blink" cx="82" cy="36" r="5" fill="{LIME}"/>
{text(96, 41, "ONLINE · SHIPPING AI FOR CLIENTS", 12, LIME, 700, MONO, extra='letter-spacing="1"')}
{text(66, 156, FACTS["role"], 21, CYAN, 700, MONO)}
{text(66, 184, FACTS["also"], 17, MAGENTA, 700, MONO)}
{text(66, 210, FACTS["where"], 16, TEXT, 500, MONO)}
{text(28, 427, "New Delhi · Lotus Temple · Qutub Minar · India Gate", 11, MUTED, 400, MONO)}
</g>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="22" fill="none" stroke="url(#rim)" stroke-width="2"/>"""
    label = f"Kanav Jeet Singh. {FACTS['role']}. {FACTS['where']}. A neon night skyline of New Delhi."
    return svg(w, h, label, style, body)


# ---------------------------------------------------------------- ticker
def ticker() -> str:
    w, h, lines = 1000, 50, FACTS["ticker"]
    n, per = len(lines), 3.2
    a, b, c = 100 / n * 0.08, 100 / n * 0.85, 100 / n
    style = (".l{opacity:0;animation:cyc %.1fs infinite}" % (n * per)
             + "@keyframes cyc{0%%{opacity:0;transform:translateY(8px)}%.2f%%{opacity:1;transform:none}%.2f%%{opacity:1;transform:none}"
               "%.2f%%{opacity:0;transform:translateY(-6px)}100%%{opacity:0}}" % (a, b, c)
             + ".caret{animation:k 1s steps(1) infinite}@keyframes k{50%{opacity:0}}"
             + "@media (prefers-reduced-motion:reduce){.l0{opacity:1}}")
    cols = [GOLD, ORANGE, CYAN, MAGENTA, LIME, VIOLET]
    body = [f"<defs>{edge('e', CYAN, MAGENTA, ORANGE)}</defs>",
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{INK}" stroke="url(#e)" stroke-width="2"/>',
            text(22, 32, "›_", 18, LIME, 800, MONO)]
    for i, s in enumerate(lines):
        body.append(f'<g class="l l{i}" style="animation-delay:{i * per:.1f}s">{text(56, 32, s, 17, cols[i % len(cols)], 700, MONO)}</g>')
    body.append(f'<rect class="caret" x="{w - 32}" y="16" width="10" height="19" fill="{LIME}"/>')
    return svg(w, h, " · ".join(lines), style, "\n".join(body))


# ---------------------------------------------------------------- badges (for-the-badge style, drawn locally)
def badge(label: str, color: str, slug: str | None = None, glyph: str | None = None) -> str:
    h = 30
    lw = 30 if (slug or glyph) else 0
    w = int(lw + text_width(label.upper(), 11.5) * 1.25 + 28)
    body = [f'<rect width="{w}" height="{h}" rx="5" fill="{color}"/>',
            f'<rect width="{w}" height="{h / 2}" rx="5" fill="#fff" fill-opacity=".10"/>']
    if slug:
        body.append(logo(slug, 11, 7, 16, "#fff"))
    elif glyph:
        body.append(text(19, 20.5, glyph, 14, "#fff", 900, SANS, anchor="middle"))
    body.append(text(lw + 13, 19.5, label.upper(), 11.5, "#fff", 800, SANS, extra='letter-spacing="1.2"'))
    return svg(w, h, label, "", "\n".join(body))


CONNECT = {  # key: (label, colour, simple-icons slug, glyph when no logo exists)
    "linkedin": ("LinkedIn", "#0A66C2", None, "in"),
    "gmail": ("Email", "#EA4335", "gmail", None),
    "portfolio": ("Portfolio", "#7c3aed", "vercel", None),
    "paper": ("Springer paper", "#e8590c", None, "§"),
}

SHOWOFF = {  # static achievement badges; each one is backed in README.md
    "hackathons": ("2× national hackathon winner", "#e11d48", None, "★"),
    "papers": ("2 international papers", "#ea580c", None, "§"),
    "clients": ("5 client AI projects", "#0e7490", None, "◆"),
    "research": ("AI researcher · Vietnam", "#9333ea", None, "✦"),
    "trainer": ("Certified AI trainer", "#16a34a", "raspberrypi", None),
    "aws": ("AWS + Terraform", "#d97706", "terraform", None),
    "tests": ("1,350+ tests in CI", "#0891b2", "githubactions", None),
}


# ---------------------------------------------------------------- portrait slot
def portrait() -> str:
    w = h = 420
    rng = random.Random(3)
    style = (TWINKLE + ".ring{transform-origin:210px 186px;animation:rot 14s linear infinite}"
             ".ring2{transform-origin:210px 186px;animation:rot 22s linear infinite reverse}"
             "@keyframes rot{to{transform:rotate(360deg)}}.pulse{animation:pu 3s ease-in-out infinite}@keyframes pu{50%{opacity:.55}}"
             ".gl1{animation:gl 4s steps(1) infinite}@keyframes gl{0%,100%{transform:translate(0,0)}92%{transform:translate(-4px,1px)}95%{transform:translate(3px,-1px)}}"
             ".scan{animation:sc 4s linear infinite}@keyframes sc{0%{transform:translateY(40px)}100%{transform:translateY(330px)}}")
    body = f"""<defs>
<radialGradient id="bg"><stop offset="0" stop-color="{PLUM}"/><stop offset="1" stop-color="{INK}"/></radialGradient>
<linearGradient id="rg" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{MAGENTA}"/><stop offset="1" stop-color="{ORANGE}"/></linearGradient>
<linearGradient id="face" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{VIOLET}"/><stop offset="1" stop-color="{MAGENTA}"/></linearGradient>
<clipPath id="c"><rect width="{w}" height="{h}" rx="24"/></clipPath>
<clipPath id="disc"><circle cx="210" cy="186" r="134"/></clipPath>
</defs>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#bg)"/>{stars(rng, 60, w, h)}
<circle class="ring" cx="210" cy="186" r="154" fill="none" stroke="url(#rg)" stroke-width="4" stroke-dasharray="60 18 8 18"/>
<circle class="ring2" cx="210" cy="186" r="170" fill="none" stroke="{CYAN}" stroke-opacity=".5" stroke-width="2" stroke-dasharray="2 10"/>
<circle class="pulse" cx="210" cy="186" r="134" fill="url(#face)" fill-opacity=".18" stroke="{MAGENTA}" stroke-opacity=".6"/>
<g clip-path="url(#disc)"><image class="gl1" href="{data_uri('dither.png')}" x="46" y="66" width="330" height="330" style="image-rendering:pixelated" opacity=".55"/>
<image href="{data_uri('dither.png')}" x="46" y="66" width="330" height="330" style="image-rendering:pixelated"/>
<rect class="scan" x="46" width="330" height="26" fill="{CYAN}" fill-opacity=".10"/></g>
{text(210, 388, "KANAV JEET SINGH", 17, TEXT, 900, MONO, anchor="middle", extra='letter-spacing="3"')}
{text(210, 408, "Applied AI · FDE · Delhi NCR", 12, CYAN, 600, MONO, anchor="middle")}
</g>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="24" fill="none" stroke="url(#rg)" stroke-width="2"/>"""
    return svg(w, h, "Neon pixel-art portrait of Kanav Jeet Singh", style, body)


# ---------------------------------------------------------------- tech stack grid
STACK = [
    "python", "typescript", "javascript", "fastapi", "nodedotjs", "react", "nextdotjs", "langgraph", "pytorch",
    "scikitlearn", "numpy", "pandas", "onnx", "yolo", "huggingface", "postgresql", "redis", "mongodb",
    "supabase", "docker", "kubernetes", "helm", "terraform", "githubactions", "prometheus", "opentelemetry",
    "pytest", "git", "linux", "vercel",
    ("AWS", ORANGE), ("MCP", MAGENTA), ("Twilio", CORAL), ("JAX", CYAN), ("Groq", LIME), ("RAG", GOLD),
]


def _brand(slug: str) -> str:
    hexv = ICONS[slug]["hex"]
    r, g, b = (int(hexv[i:i + 2], 16) for i in (0, 2, 4))
    if 0.2126 * r + 0.7152 * g + 0.0722 * b < 90:  # lift near-black brand colours so they show at night
        return "#e8e4ff"
    return "#" + hexv


def stack_grid() -> str:
    cols, tile, gap = 12, 78, 16
    rows = math.ceil(len(STACK) / cols)
    w = cols * tile + (cols - 1) * gap + 64
    h = 72 + rows * (tile + 34) + 16
    style = (".t{animation:fl 5s ease-in-out infinite}@keyframes fl{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}"
             ".gl{animation:gl 5s ease-in-out infinite}@keyframes gl{0%,100%{stroke-opacity:.35}50%{stroke-opacity:1}}")
    out = [f"<defs>{edge('e', CYAN, MAGENTA, ORANGE)}</defs>",
           f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="22" fill="{INK}" stroke="url(#e)" stroke-width="2"/>',
           text(32, 46, "TECH STACK", 20, TEXT, 900, MONO, extra='letter-spacing="3"'),
           text(w - 32, 46, "what I ship with, in these repos and in client work", 13, MUTED, 500, MONO, anchor="end")]
    names = []
    for i, item in enumerate(STACK):
        r, c = divmod(i, cols)
        x, y = 32 + c * (tile + gap), 70 + r * (tile + 34)
        d = (i % 12) * 0.25
        if isinstance(item, str):
            col, title = _brand(item), ICONS[item]["title"]
        else:
            title, col = item
        names.append(title)
        out.append(f'<g class="t" style="animation-delay:-{d:.2f}s">')
        out.append(f'<rect x="{x}" y="{y}" width="{tile}" height="{tile}" rx="18" fill="{col}" fill-opacity=".13"/>')
        out.append(f'<rect class="gl" style="animation-delay:-{d:.2f}s" x="{x}" y="{y}" width="{tile}" height="{tile}" rx="18" '
                   f'fill="none" stroke="{col}" stroke-width="1.6"/>')
        if isinstance(item, str):
            out.append(logo(item, x + 19, y + 19, 40, col))
        else:
            out.append(text(x + tile / 2, y + tile / 2 + 7, title.upper(), 19 if len(title) <= 4 else 15, col, 900, MONO, anchor="middle"))
        label = title if len(title) <= 13 else title[:12] + "…"
        out.append(text(x + tile / 2, y + tile + 18, label, 11.5, MUTED, 600, SANS, anchor="middle"))
        out.append("</g>")
    return svg(w, h, "Tech stack: " + ", ".join(names), style, "\n".join(out))


# ---------------------------------------------------------------- achievements shelf
TROPHIES = [
    ("1ST PRIZE", "Smart India Hackathon", "national · 2024 · hardware", GOLD),
    ("WINNER", "MahaKumbh AI Challenge", "national · 2025", CORAL),
    ("PUBLISHED", "Springer Nature", "Evolutionary Intelligence · 2026", ORANGE),
    ("PUBLISHED", "Elsevier", "Procedia Computer Science · 2026", CYAN),
    ("RESEARCHER", "AI Research, Vietnam", "Eastern Intl. University · 2025", VIOLET),
    ("CERTIFIED", "AI Trainer", "Google DeepMind × Raspberry Pi", LIME),
    ("BUILT", "5 Client AI Projects", "discovery → production", MAGENTA),
    ("ABROAD", "Birkbeck, London", "study abroad · 2024", GOLD),
]


def trophy_icon(cx: float, cy: float, col: str) -> str:
    return (f'<path d="M{cx - 22:.1f},{cy - 30} h44 v14 a22,24 0 0 1 -44,0 Z" fill="{col}"/>'
            f'<path d="M{cx - 22:.1f},{cy - 26} h-10 a10,12 0 0 0 12,16 M{cx + 22:.1f},{cy - 26} h10 a10,12 0 0 1 -12,16" '
            f'fill="none" stroke="{col}" stroke-width="4"/>'
            f'<rect x="{cx - 5:.1f}" y="{cy + 8}" width="10" height="12" fill="{col}"/>'
            f'<rect x="{cx - 18:.1f}" y="{cy + 20}" width="36" height="8" rx="2" fill="{col}"/>'
            f'<path d="M{cx:.1f},{cy - 26} l4,8 9,1 -7,6 2,9 -8,-5 -8,5 2,-9 -7,-6 9,-1 Z" fill="{INK}" fill-opacity=".55"/>')


def trophies() -> str:
    cols, gap, ch = 4, 14, 176
    rows = math.ceil(len(TROPHIES) / cols)
    w, h = 1200, 64 + rows * (ch + gap) + 12
    cw = (w - 64 - (cols - 1) * gap) / cols
    style = (".sh{animation:sh 4s ease-in-out infinite}@keyframes sh{0%{transform:translateX(-140px)}60%,100%{transform:translateX(260px)}}"
             ".bob{animation:bob 3.5s ease-in-out infinite}@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}")
    out = [f'<defs>{edge("e", GOLD, MAGENTA, CYAN)}<linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
           f'<stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>',
           f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="22" fill="{INK}" stroke="url(#e)" stroke-width="2"/>',
           text(32, 44, "ACHIEVEMENTS", 20, TEXT, 900, MONO, extra='letter-spacing="3"'),
           text(w - 32, 44, "each one is on record", 13, MUTED, 500, MONO, anchor="end")]
    for i, (rank, title, sub, col) in enumerate(TROPHIES):
        r, c = divmod(i, cols)
        x, y = 32 + c * (cw + gap), 64 + r * (ch + gap)
        mid = x + cw / 2
        out.append(f'<clipPath id="cl{i}"><rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" rx="16"/></clipPath>')
        out.append(f'<g clip-path="url(#cl{i})"><rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" fill="{col}" fill-opacity=".10"/>'
                   f'<rect class="sh" style="animation-delay:{i * .5:.1f}s" x="{x:.1f}" y="{y}" width="90" height="{ch}" fill="url(#shine)"/></g>')
        out.append(f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" rx="16" fill="none" stroke="{col}" stroke-opacity=".7" stroke-width="1.5"/>')
        out.append(f'<g class="bob" style="animation-delay:-{i * .4:.1f}s">{trophy_icon(mid, y + 56, col)}</g>')
        out.append(text(f"{mid:.1f}", y + 114, rank, 13, col, 900, MONO, anchor="middle", extra='letter-spacing="1"'))
        out.append(text(f"{mid:.1f}", y + 140, title, 17, TEXT, 800, SANS, anchor="middle"))
        out.append(text(f"{mid:.1f}", y + 162, sub, 12.5, MUTED, 500, SANS, anchor="middle"))
    label = "Achievements: " + "; ".join(f"{r.title()}, {t}, {s}" for r, t, s, _ in TROPHIES)
    return svg(w, h, label, style, "\n".join(out))


# ---------------------------------------------------------------- certificates
CERTS = [
    ("CERTIFICATE OF ACHIEVEMENT", "Smart India Hackathon", ["First prize, 2024", "National level · hardware track"], "Smart India Hackathon 2024", GOLD),
    ("NATIONAL HACKATHON WINNER", "MahaKumbh AI Challenge", ["Winner, 2025", "National-level AI hackathon"], "MahaKumbh AI Challenge 2025", CORAL),
    ("PEER-REVIEWED PAPER", "Evolutionary Intelligence", ["Springer Nature · 2026", "Co-author, deep RL"], "doi:10.1007/s12065-026-01215-1", ORANGE),
    ("PEER-REVIEWED PAPER", "Procedia Computer Science", ["Elsevier · 2026", "Stress detection with deep learning"], "Elsevier", CYAN),
    ("INTERNATIONAL AI RESEARCH", "Eastern Intl. University", ["AI research · multi-agent RL", "Vietnam · 2025"], "Thu Dau Mot, Vietnam", VIOLET),
    ("CERTIFIED TRAINER", "Experience AI", ["Google DeepMind ×", "Raspberry Pi Foundation · 2026"], "Raspberry Pi Foundation", LIME),
]


def certificate(i: int) -> str:
    kind, title, sub, issuer, col = CERTS[i]
    w, h = 390, 260
    style = (".seal{transform-origin:330px 190px;animation:rot 18s linear infinite}@keyframes rot{to{transform:rotate(360deg)}}"
             ".sh{animation:sh 5s ease-in-out infinite}@keyframes sh{0%{transform:translateX(-200px) skewX(-20deg)}60%,100%{transform:translateX(520px) skewX(-20deg)}}")
    rays = "".join(f'<path d="M330,190 L{330 + 31 * math.cos(a):.1f},{190 + 31 * math.sin(a):.1f}" stroke="{col}" stroke-width="2.4"/>'
                   for a in [k * math.pi / 9 for k in range(18)])
    body = f"""<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PLUM}"/><stop offset="1" stop-color="{INK}"/></linearGradient>
<linearGradient id="s" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".15"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="c"><rect width="{w}" height="{h}" rx="18"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#bg)"/>
<rect x="12" y="12" width="{w - 24}" height="{h - 24}" rx="12" fill="none" stroke="{col}" stroke-opacity=".6" stroke-dasharray="2 5"/>
<rect class="sh" width="110" height="{h}" fill="url(#s)"/>
{text(28, 46, kind, 11.5, col, 900, MONO, extra='letter-spacing="1.5"')}
{text(28, 88, title, 24 if len(title) < 22 else 21, TEXT, 800)}
{text(28, 116, sub[0], 13.5, MUTED, 500)}
{text(28, 136, sub[1], 13.5, MUTED, 500)}
{text(28, 206, "Kanav Jeet Singh", 16, TEXT, 700, MONO)}
<path d="M28,216 h170" stroke="{col}" stroke-width="2"/>
{text(28, 236, issuer, 11, MUTED, 500, MONO)}
<g class="seal">{rays}</g><circle cx="330" cy="190" r="25" fill="{col}"/><circle cx="330" cy="190" r="18" fill="none" stroke="{INK}" stroke-width="2"/>
<path d="M330,178 l3.5,7 7.5,1 -5.5,5 1.5,7.5 -7,-4 -7,4 1.5,-7.5 -5.5,-5 7.5,-1 Z" fill="{INK}"/>
</g><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="none" stroke="{col}" stroke-width="2"/>"""
    return svg(w, h, f"{kind.capitalize()}: {title}, {', '.join(sub)}. Kanav Jeet Singh. {issuer}.", style, body)


# ---------------------------------------------------------------- project cards
PROJECTS = [
    ("voice", "Real-Time Voice AI Agent", "English/Hindi calling agent · barge-in · state machine",
     ["ECE 0.407 → 0.126", "217 tests", "87% coverage"], CYAN, MAGENTA),
    ("grounded", "Grounded-or-Not", "Fail-closed verifier for support-bot answers",
     ["0/37 contradictions passed", "719 tests", "Postgres RLS · OIDC"], LIME, CYAN),
    ("helio", "Helio Solar Ops", "Inverter fault triage on 142,917 real readings",
     ["143/153 losses flagged", "200 tests", "audit ledger"], GOLD, ORANGE),
    ("vns", "VNS · Engine Life", "Remaining useful life on NASA C-MAPSS",
     ["RMSE 13.51 on FD001", "FastAPI + Docker", "96% coverage"], ORANGE, CORAL),
    ("mcp", "AI Systems Architect", "Two MCP servers on the official Python SDK",
     ["127 tests", "97% coverage", "Python 3.11–3.13"], VIOLET, MAGENTA),
    ("warehouse", "Smart Warehouse RL", "Transformer Double DQN · code for my Springer paper",
     ["5-seed benchmark", "36 tests", "98% coverage"], MAGENTA, VIOLET),
]


def cover_art(kind: str, a: str, b: str, rng: random.Random) -> str:
    """Generative art for the 600x170 header band of a project card."""
    out = []
    if kind == "voice":  # live audio waveform
        for i in range(58):
            hh = 14 + 70 * abs(math.sin(i * 0.37)) * (0.4 + 0.6 * abs(math.sin(i * 0.11)))
            out.append(f'<rect class="eq" style="animation-delay:-{i * .07:.2f}s" x="{30 + i * 9.6:.1f}" y="{85 - hh / 2:.1f}" '
                       f'width="5" height="{hh:.1f}" rx="2.5" fill="url(#ab)"/>')
    elif kind == "grounded":  # shield with a tick, claims streaming past
        for i in range(12):
            x = 30 + i * 36 if i < 5 else 380 + (i - 5) * 30
            out.append(f'<rect class="fl" style="animation-delay:-{i * .4:.1f}s" x="{x}" y="{rng.randint(28, 136)}" '
                       f'width="{rng.randint(30, 70)}" height="6" rx="3" fill="{b}" opacity=".45"/>')
        out.append(f'<path class="pl" d="M300,22 l70,26 v40 c0,40 -30,60 -70,74 c-40,-14 -70,-34 -70,-74 v-40 Z" fill="{INK}" '
                   f'fill-opacity=".6" stroke="url(#ab)" stroke-width="4"/>')
        out.append(f'<path d="M272,90 l20,20 38,-42" fill="none" stroke="{a}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
    elif kind == "helio":  # sun over solar panels, power trace
        out.append(f'<circle class="pl" cx="480" cy="56" r="32" fill="url(#ab)"/>')
        for r in range(3):
            for c in range(7):
                x, y = 40 + c * 52 + r * 12, 78 + r * 26
                out.append(f'<path d="M{x},{y} h44 l-8,22 h-44 Z" fill="{a}" fill-opacity="{.22 + .18 * r:.2f}" stroke="{b}" stroke-opacity=".7"/>')
        out.append(f'<path class="dash" d="M20,152 L120,134 L180,142 L260,84 L320,120 L400,104 L580,112" fill="none" stroke="{a}" stroke-width="3"/>')
    elif kind == "vns":  # turbine fan, degradation curve
        blades = "".join(
            f'<path d="M300,85 L{300 + 62 * math.cos(k * math.pi / 6):.1f},{85 + 62 * math.sin(k * math.pi / 6):.1f} '
            f'A62,62 0 0 1 {300 + 62 * math.cos((k + .6) * math.pi / 6):.1f},{85 + 62 * math.sin((k + .6) * math.pi / 6):.1f} Z" '
            f'fill="url(#ab)" opacity=".75"/>' for k in range(12))
        out.append(f'<path class="dash" d="M20,140 C120,138 180,126 228,116 M372,112 C440,100 500,72 580,40" fill="none" stroke="{b}" stroke-width="3"/>')
        out.append(f'<g class="spin">{blades}</g><circle cx="300" cy="85" r="18" fill="{INK}" stroke="{a}" stroke-width="3"/>')
    elif kind == "mcp":  # tool graph
        pts = [(80, 60), (190, 40), (300, 85), (410, 40), (520, 70), (140, 130), (260, 140), (380, 135), (490, 130)]
        edges = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 2), (2, 7), (7, 8), (8, 4), (6, 7), (1, 6), (3, 7)]
        for i, (p, q) in enumerate(edges):
            out.append(f'<line class="ed" style="animation-delay:-{i * .3:.1f}s" x1="{pts[p][0]}" y1="{pts[p][1]}" '
                       f'x2="{pts[q][0]}" y2="{pts[q][1]}" stroke="{b}" stroke-width="2"/>')
        for i, (x, y) in enumerate(pts):
            out.append(f'<circle class="pl" style="animation-delay:-{i * .25:.2f}s" cx="{x}" cy="{y}" r="{12 if i == 2 else 7}" fill="{a if i % 2 else b}"/>')
    else:  # warehouse slots filling
        for r in range(4):
            for c in range(14):
                on = rng.random() < 0.45
                out.append(f'<rect class="{"bx" if on else ""}" style="animation-delay:-{rng.uniform(0, 4):.1f}s" x="{40 + c * 38}" '
                           f'y="{24 + r * 32}" width="30" height="24" rx="4" fill="{a if on else b}" fill-opacity="{.85 if on else .18}"/>')
    return "".join(out)


def project_card(i: int) -> str:
    kind, title, sub, chips, a, b = PROJECTS[i]
    w, h = 600, 330
    rng = random.Random(100 + i)
    style = (TWINKLE
             + ".eq{transform-box:fill-box;transform-origin:center;animation:eq 1.2s ease-in-out infinite}"
               "@keyframes eq{0%,100%{transform:scaleY(.4)}50%{transform:scaleY(1)}}"
               ".pl{animation:pl 2.6s ease-in-out infinite}@keyframes pl{50%{opacity:.5}}"
               ".fl{animation:fl 4s ease-in-out infinite}@keyframes fl{50%{transform:translateX(16px)}}"
               ".dash{stroke-dasharray:8 8;animation:da 1.5s linear infinite}@keyframes da{to{stroke-dashoffset:-32}}"
               ".spin{transform-origin:300px 85px;animation:sp 9s linear infinite}@keyframes sp{to{transform:rotate(360deg)}}"
               ".ed{animation:ed 3s ease-in-out infinite}@keyframes ed{0%,100%{stroke-opacity:.25}50%{stroke-opacity:1}}"
               ".bx{animation:bx 4s ease-in-out infinite}@keyframes bx{50%{fill-opacity:.35}}")
    chip_svg, x = [], 28
    for c in chips:
        cw = text_width(c, 12.5) + 26
        chip_svg.append(f'<rect x="{x:.1f}" y="268" width="{cw:.1f}" height="32" rx="16" fill="{a}" fill-opacity=".14" stroke="{a}" stroke-opacity=".75"/>'
                        + text(f"{x + cw / 2:.1f}", 289, c, 12.5, TEXT, 700, anchor="middle"))
        x += cw + 10
    body = f"""<defs>{edge("ab", a, b)}
<linearGradient id="hd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PLUM}"/><stop offset="1" stop-color="{INK}"/></linearGradient>
<radialGradient id="gl"><stop offset="0" stop-color="{a}" stop-opacity=".32"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>
<clipPath id="c"><rect width="{w}" height="{h}" rx="20"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{INK}"/><rect width="{w}" height="170" fill="url(#hd)"/>
<ellipse cx="300" cy="90" rx="300" ry="110" fill="url(#gl)"/>{stars(rng, 30, w, 160)}
{cover_art(kind, a, b, rng)}
<rect y="168" width="{w}" height="2" fill="url(#ab)"/>
{text(28, 212, title, 26, TEXT, 800)}
{text(28, 242, sub, 15, MUTED, 500)}
{"".join(chip_svg)}
</g><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="20" fill="none" stroke="url(#ab)" stroke-width="2"/>"""
    return svg(w, h, f"{title}: {sub}. " + "; ".join(chips), style, body)


# ---------------------------------------------------------------- delivery loop
def delivery() -> str:
    w, h, m, gap = 1200, 320, 32, 20
    cols = [("DISCOVER", CYAN, ["Work with the client", "Map data + systems", "Scope the PoC"]),
            ("BUILD", MAGENTA, ["FastAPI · LangGraph", "RAG with citations", "MCP tools · voice"]),
            ("EVAL GATE", GOLD, ["Held-out test sets", "Calibration + CIs", "Refuse when unsure"]),
            ("HUMAN REVIEW", LIME, ["Advisory where risky", "Approve or reject", "Hash-chained audit"]),
            ("SHIP", ORANGE, ["AWS EC2 · ECS", "RDS · ElastiCache", "Terraform · runbook"])]
    cw = (w - 2 * m - 4 * gap) / 5
    style = (".fl{stroke-dasharray:6 8;animation:f 1.2s linear infinite}@keyframes f{to{stroke-dashoffset:-28}}"
             ".gate{animation:g 2.2s ease-in-out infinite}@keyframes g{50%{opacity:.3}}")
    out = [f"<defs>{edge('e', CYAN, GOLD, ORANGE)}</defs>",
           f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="22" fill="{INK}" stroke="url(#e)" stroke-width="2"/>',
           text(m, 46, "HOW I SHIP AI TO A CLIENT", 20, TEXT, 900, MONO, extra='letter-spacing="3"'),
           text(w - m, 46, "fail the gate → back to build", 13, MUTED, 500, MONO, anchor="end")]
    for i, (title, col, items) in enumerate(cols):
        x = m + i * (cw + gap)
        out.append(f'<rect x="{x:.1f}" y="70" width="{cw:.1f}" height="220" rx="16" fill="{col}" fill-opacity=".10" stroke="{col}" stroke-width="1.6"/>')
        if title == "EVAL GATE":
            out.append(f'<rect class="gate" x="{x:.1f}" y="70" width="{cw:.1f}" height="220" rx="16" fill="none" stroke="{col}" stroke-width="4"/>')
        out.append(text(f"{x + 18:.1f}", 106, f"0{i + 1}", 26, col, 900, MONO))
        out.append(text(f"{x + 62:.1f}", 104, title, 15, col, 900, MONO, extra='letter-spacing="1"'))
        for j, it in enumerate(items):
            out.append(f'<circle cx="{x + 24:.1f}" cy="{152 + j * 42}" r="4" fill="{col}"/>')
            out.append(text(f"{x + 38:.1f}", 157 + j * 42, it, 15, TEXT, 600))
        if i < 4:
            out.append(f'<path class="fl" d="M{x + cw + 2:.1f},180 h{gap - 4}" stroke="{TEXT}" stroke-width="2.5"/>')
    label = "How I ship AI to a client: " + "; ".join(f"{c[0].title()}: {', '.join(c[2])}" for c in cols)
    return svg(w, h, label, style, "\n".join(out))


# ---------------------------------------------------------------- divider and footer
def divider() -> str:
    w, h = 1200, 26
    style = ".m{animation:m 4s linear infinite}@keyframes m{0%{transform:translateX(-400px)}100%{transform:translateX(1200px)}}"
    body = (f'<defs><linearGradient id="d" x1="0" x2="1"><stop offset="0" stop-color="{VIOLET}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="h" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".35" stop-color="{CYAN}"/>'
            f'<stop offset=".65" stop-color="{MAGENTA}"/><stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></linearGradient></defs>'
            f'<rect y="12" width="{w}" height="2" fill="url(#d)"/><rect class="m" y="10.5" width="400" height="5" rx="2.5" fill="url(#h)"/>')
    return svg(w, h, "", style, body, hidden=True)


def footer() -> str:
    w, h, hz = 1200, 420, 260
    rng = random.Random(11)
    style = (TWINKLE + ".grid{animation:gr 1.6s linear infinite}@keyframes gr{0%{transform:translateY(0)}100%{transform:translateY(34px)}}"
             ".sun{animation:sun 6s ease-in-out infinite}@keyframes sun{50%{transform:translateY(6px)}}"
             ".px{animation:pxg 3s ease-in-out infinite}@keyframes pxg{50%{opacity:.78}}"
             ".shoot{animation:sh 6s linear infinite}@keyframes sh{0%{transform:translate(0,0);opacity:0}5%{opacity:1}"
             "16%{transform:translate(-500px,200px);opacity:0}100%{opacity:0}}")
    hlines = "".join(f'<line x1="0" y1="{hz + 6 + k * 34}" x2="{w}" y2="{hz + 6 + k * 34}" stroke="{MAGENTA}" '
                     f'stroke-opacity="{.25 + k * .1:.2f}" stroke-width="2"/>' for k in range(6))
    vlines = "".join(f'<line x1="{600 + (x - 600) * .18:.1f}" y1="{hz}" x2="{x}" y2="{h}" stroke="{CYAN}" stroke-opacity=".5" stroke-width="1.5"/>'
                     for x in range(-1200, 2401, 120))
    stripes = "".join(f'<rect x="470" y="{hz - 60 + i * 11}" width="260" height="{2 + i:.1f}" fill="{NIGHT}"/>' for i in range(1, 6))
    _, mw = pixel_text("LET'S BUILD", 0, 0, 8, "#fff")
    mx = (w - mw) / 2
    msg, _ = pixel_text("LET'S BUILD", mx, 46, 8, "url(#pg)")
    peaks = [(0, 0), (120, 60), (210, 20), (330, 90), (420, 40), (520, 70), (600, 10), (700, 64), (820, 24), (900, 96),
             (1010, 30), (1100, 58), (1200, 16)]
    mtn = "M" + " L".join(f"{x},{hz - y}" for x, y in peaks) + f" V{hz} H0 Z"
    body = f"""<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset=".7" stop-color="{PLUM}"/><stop offset="1" stop-color="#5b0f5e"/></linearGradient>
<linearGradient id="sunG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD}"/><stop offset=".55" stop-color="{ORANGE}"/><stop offset="1" stop-color="{MAGENTA}"/></linearGradient>
<linearGradient id="pg" gradientUnits="userSpaceOnUse" x1="{mx:.0f}" x2="{mx + mw:.0f}" y1="0" y2="0"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="{MAGENTA}"/></linearGradient>
<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b0738"/><stop offset="1" stop-color="{INK}"/></linearGradient>
{edge("rim", CYAN, MAGENTA, ORANGE)}
<filter id="glow" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="c"><rect width="{w}" height="{h}" rx="22"/></clipPath><clipPath id="fl"><rect y="{hz}" width="{w}" height="{h - hz}"/></clipPath>
</defs>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#sky)"/>{stars(rng, 120, w, hz - 40)}
<g class="shoot"><line x1="1100" y1="30" x2="1180" y2="0" stroke="#fff" stroke-width="2" stroke-linecap="round"/></g>
<g class="sun"><circle cx="600" cy="{hz}" r="118" fill="url(#sunG)"/>{stripes}</g>
<path d="{mtn}" fill="#14062b"/><path d="{mtn}" fill="none" stroke="{MAGENTA}" stroke-opacity=".6" stroke-width="2"/>
<rect y="{hz}" width="{w}" height="{h - hz}" fill="url(#floor)"/>
<g clip-path="url(#fl)">{vlines}<g class="grid">{hlines}</g></g>
<rect y="{hz - 1}" width="{w}" height="3" fill="url(#rim)"/>
<g class="px" filter="url(#glow)">{msg}</g>
{text(600, 132, "Got an AI problem that has to work for real users? I'd like to hear about it.", 17, TEXT, 600, MONO, anchor="middle")}
</g><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="22" fill="none" stroke="url(#rim)" stroke-width="2"/>"""
    return svg(w, h, "Let's build. Got an AI problem that has to work for real users? I'd like to hear about it.", style, body)


# ---------------------------------------------------------------- main
def build() -> dict[str, str]:
    files = {"banner.svg": banner(), "ticker.svg": ticker(), "portrait.svg": portrait(), "stack.svg": stack_grid(),
             "trophies.svg": trophies(), "delivery.svg": delivery(), "divider.svg": divider(), "footer.svg": footer()}
    for i, (kind, *_rest) in enumerate(PROJECTS):
        files[f"project-{kind}.svg"] = project_card(i)
    for i in range(len(CERTS)):
        files[f"cert-{i + 1}.svg"] = certificate(i)
    for key, (label, color, slug, glyph) in CONNECT.items():
        files[f"connect-{key}.svg"] = badge(label, color, slug, glyph)
    for key, (label, color, slug, glyph) in SHOWOFF.items():
        files[f"badge-{key}.svg"] = badge(label, color, slug, glyph)
    return files


def main() -> None:
    OUT.mkdir(exist_ok=True)
    files = build()
    for old in OUT.glob("*.svg"):
        if old.name not in files and old.name != "stats.svg":  # stats.svg is written by build_stats.py
            old.unlink()
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
    print(f"wrote {len(files)} files to {OUT}")


if __name__ == "__main__":
    main()
