"""Generate every card on the profile README as hand-written SVG, in a dark and a light variant.

Run:  python3 scripts/build_assets.py      (standard library only; writes assets/*.svg)

Why self-hosted SVG: GitHub shows SVG through <img>, so CSS animation works but scripts and
external fonts don't. Third-party card services (typing text, stats, wave footers) rate-limit
and go down; files in this repo can't. Every card respects prefers-reduced-motion, carries an
aria-label, and has a light twin so it reads in both GitHub themes.

Facts on the cards must match README.md and the linked repos. Edit FACTS below, never the SVGs.
"""

from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Inter','Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"


@dataclass(frozen=True)
class Theme:
    name: str
    bg: str
    bg2: str
    panel: str
    border: str
    text: str
    muted: str
    cyan: str
    indigo: str
    amber: str
    green: str
    grid_opacity: str


DARK = Theme("dark", "#0a0f1e", "#111a33", "#0f172a", "#1e293b", "#e6edf3", "#94a3b8",
             "#22d3ee", "#818cf8", "#fbbf24", "#34d399", ".07")
LIGHT = Theme("light", "#f8fafc", "#eef2ff", "#ffffff", "#d0d7de", "#1f2328", "#57606a",
              "#0e7490", "#4f46e5", "#b45309", "#047857", ".09")

# Every fact here is verified in a repo (merged default branch) or confirmed by Kanav.
FACTS = {
    "name": "Kanav Jeet Singh",
    "role": "Forward-Deployed AI · Applied AI Engineering",
    "tagline": "LLM agents, real-time voice AI and evals that gate releases",
    "org": "Tatras Data · Delhi NCR, India",
    "ticker": [
        "Sole technical point of contact: discovery → PoC → production handoff",
        "1,350+ tests running in CI across 6 public repos",
        "Ships on AWS: EC2, ECS, RDS Postgres, ElastiCache Redis, Terraform",
        "First prize, Smart India Hackathon 2024",
        "Co-author, Springer Nature paper on deep reinforcement learning",
    ],
    "highlights": [
        ("1st prize", "Smart India Hackathon 2024"),
        ("Springer Nature", "co-author · deep RL paper · 2026"),
        ("2 enterprise clients", "Canada and Europe · delivered"),
        ("Certified AI trainer", "Google DeepMind × Raspberry Pi"),
    ],
}


def wrap_svg(w: int, h: int, label: str, style: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(label)}">\n<title>{escape(label)}</title>\n'
        f"<style>{style}\n@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>\n"
        f"{body}\n</svg>\n"
    )


def t(x, y, s, size, fill, weight=400, family=FONT, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


# ---------------------------------------------------------------- hero
def hero(th: Theme) -> str:
    w, h = 1200, 330
    stages = ["Discover", "Scope", "Build", "Eval gate", "Human review", "Deploy", "Handoff"]
    x0, x1, y = 80, 1120, 268
    step = (x1 - x0) / (len(stages) - 1)
    nodes, labels = [], []
    for i, s in enumerate(stages):
        cx = x0 + i * step
        gate = s == "Eval gate"
        col = th.amber if gate else (th.cyan if i < 3 else th.indigo)
        cls = ' class="pulse"' if gate else ""
        nodes.append(f'<circle cx="{cx:.1f}" cy="{y}" r="{11 if gate else 8}" fill="{th.bg}" stroke="{col}" stroke-width="2.5"{cls}/>')
        nodes.append(f'<circle cx="{cx:.1f}" cy="{y}" r="{4 if gate else 3}" fill="{col}"/>')
        labels.append(t(f"{cx:.1f}", y + 34, s, 13, th.muted if not gate else th.amber, 600, anchor="middle"))
    packets = "".join(
        f'<circle r="4" fill="{c}" class="pk" style="animation-delay:{d}s"><animateMotion dur="6s" repeatCount="indefinite" begin="{d}s" path="M{x0},{y} H{x1}"/></circle>'
        for c, d in ((th.cyan, 0), (th.indigo, 2), (th.amber, 4))
    )
    pts = [(860, 92), (960, 64), (1060, 104), (1130, 70), (930, 150), (1040, 176), (1130, 150), (860, 190)]
    edges = [(0, 1), (1, 2), (2, 3), (0, 4), (4, 2), (4, 5), (5, 6), (2, 6), (7, 4), (7, 5), (1, 4), (3, 6)]
    graph = "".join(
        f'<line x1="{pts[a][0]}" y1="{pts[a][1]}" x2="{pts[b][0]}" y2="{pts[b][1]}" stroke="{th.indigo}" stroke-opacity=".45" stroke-width="1.5" class="edge" style="animation-delay:{i * .25:.2f}s"/>'
        for i, (a, b) in enumerate(edges)
    ) + "".join(
        f'<circle cx="{x}" cy="{y}" r="{6 if i in (2, 4) else 4.5}" fill="{th.cyan if i % 3 else th.amber}" class="node" style="animation-delay:{i * .3:.1f}s"/>'
        for i, (x, y) in enumerate(pts)
    )
    style = (
        ".edge{animation:ed 3s ease-in-out infinite}@keyframes ed{0%,100%{stroke-opacity:.15}50%{stroke-opacity:.7}}"
        ".node{transform-box:fill-box;transform-origin:center;animation:nd 3s ease-in-out infinite}@keyframes nd{0%,100%{transform:scale(.8);opacity:.6}50%{transform:scale(1.25);opacity:1}}"
        ".pulse{transform-box:fill-box;transform-origin:center;animation:p 2.2s ease-in-out infinite}"
        "@keyframes p{0%,100%{transform:scale(1)}50%{transform:scale(1.25)}}"
        ".fade{animation:f 1s ease-out both}@keyframes f{0%{opacity:0;transform:translateY(6px)}100%{opacity:1;transform:none}}"
        ".scan{animation:s 7s linear infinite}@keyframes s{0%{transform:translateX(-260px)}100%{transform:translateX(1200px)}}"
        ".blink{animation:b 1.6s ease-in-out infinite}@keyframes b{0%,100%{opacity:1}50%{opacity:.3}}"
    )
    body = f"""<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{th.bg}"/><stop offset=".65" stop-color="{th.bg2}"/><stop offset="1" stop-color="{th.bg}"/></linearGradient>
<linearGradient id="line" gradientUnits="userSpaceOnUse" x1="{x0}" x2="{x1}"><stop offset="0" stop-color="{th.cyan}"/><stop offset=".5" stop-color="{th.amber}"/><stop offset="1" stop-color="{th.indigo}"/></linearGradient>
<linearGradient id="beam" x1="0" x2="1"><stop offset="0" stop-color="{th.cyan}" stop-opacity="0"/><stop offset=".5" stop-color="{th.cyan}" stop-opacity=".10"/><stop offset="1" stop-color="{th.cyan}" stop-opacity="0"/></linearGradient>
<pattern id="grid" width="30" height="30" patternUnits="userSpaceOnUse"><path d="M30 0H0V30" fill="none" stroke="{th.cyan}" stroke-opacity="{th.grid_opacity}"/></pattern>
<clipPath id="c"><rect width="{w}" height="{h}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#c)">
<rect width="{w}" height="{h}" fill="url(#bg)"/><rect width="{w}" height="{h}" fill="url(#grid)"/>
<rect class="scan" width="260" height="{h}" fill="url(#beam)"/>
<g class="fade">
<rect x="60" y="38" width="352" height="30" rx="15" fill="none" stroke="{th.cyan}" stroke-opacity=".55"/>
<circle class="blink" cx="80" cy="53" r="5" fill="{th.green}"/>
{t(94, 58, "FORWARD-DEPLOYED AI · TATRAS DATA", 12.5, th.cyan, 700, MONO, extra='letter-spacing="1.2"')}
{t(60, 130, FACTS["name"], 60, th.text, 800, extra='letter-spacing="-1"')}
{t(62, 168, FACTS["role"], 23, th.text, 600)}
{t(62, 198, FACTS["tagline"], 17, th.muted, 400)}
{graph}
</g>
<path d="M{x0},{y} H{x1}" stroke="url(#line)" stroke-width="2.5" stroke-dasharray="6 6" opacity=".75"/>
{packets}
{''.join(nodes)}
{''.join(labels)}
</g>
<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="none" stroke="{th.border}" stroke-width="1.5"/>"""
    label = f"{FACTS['name']}. {FACTS['role']}. {FACTS['tagline']}. Delivery loop: " + ", ".join(stages) + "."
    return wrap_svg(w, h, label, style, body)


# ---------------------------------------------------------------- ticker (self-hosted "typing" line)
def ticker(th: Theme) -> str:
    w, h, lines = 1000, 46, FACTS["ticker"]
    n, per = len(lines), 3.2
    total = n * per
    style = [".l{opacity:0;animation:cyc %.1fs infinite}" % total]
    # each line visible for one slot: fade in, hold, fade out
    a, b, c = 100 / n * 0.08, 100 / n * 0.85, 100 / n
    style.append("@keyframes cyc{0%%{opacity:0;transform:translateY(8px)}%.2f%%{opacity:1;transform:none}"
                 "%.2f%%{opacity:1;transform:none}%.2f%%{opacity:0;transform:translateY(-6px)}100%%{opacity:0}}" % (a, b, c))
    style.append(".caret{animation:k 1s steps(1) infinite}@keyframes k{50%{opacity:0}}")
    style.append("@media (prefers-reduced-motion:reduce){.l{opacity:0}.l0{opacity:1}}")
    body = [f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="10" fill="{th.panel}" stroke="{th.border}"/>',
            t(22, 29, "›", 18, th.cyan, 700, MONO)]
    for i, s in enumerate(lines):
        body.append(f'<g class="l l{i}" style="animation-delay:{i * per:.1f}s">{t(44, 29, s, 16, th.text, 600, MONO)}</g>')
    body.append(f'<rect class="caret" x="{w - 30}" y="14" width="9" height="18" fill="{th.cyan}"/>')
    return wrap_svg(w, h, " · ".join(lines), "".join(style), "\n".join(body))


# ---------------------------------------------------------------- highlight tiles
def highlights(th: Theme) -> str:
    w, h = 1200, 116
    items = FACTS["highlights"]
    gap, tw = 16, (1200 - 3 * 16) / 4
    cols = (th.amber, th.indigo, th.cyan, th.green)
    style = (".sh{animation:sh 6s ease-in-out infinite}@keyframes sh{0%,100%{opacity:.25}50%{opacity:.9}}")
    body = [f'<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{th.cyan}"/><stop offset=".5" stop-color="{th.indigo}"/><stop offset="1" stop-color="{th.amber}"/></linearGradient></defs>']
    for i, (big, small) in enumerate(items):
        x = i * (tw + gap)
        col = cols[i]
        body.append(f'<rect x="{x + .75:.1f}" y=".75" width="{tw - 1.5:.1f}" height="{h - 1.5}" rx="14" fill="{th.panel}" stroke="{th.border}" stroke-width="1.5"/>')
        body.append(f'<rect class="sh" style="animation-delay:{i * 1.2:.1f}s" x="{x + 18:.1f}" y="18" width="40" height="4" rx="2" fill="{col}"/>')
        body.append(t(f"{x + 18:.1f}", 64, big, 25, th.text, 800))
        body.append(t(f"{x + 18:.1f}", 94, small, 14, th.muted, 500))
    label = "Highlights: " + "; ".join(f"{a}, {b}" for a, b in items)
    return wrap_svg(w, h, label, style, "\n".join(body))


# ---------------------------------------------------------------- delivery architecture
def delivery(th: Theme) -> str:
    w, h = 1200, 400
    cols = [
        ("01  DISCOVER", th.cyan, ["Work with the client", "Map data and systems", "Define success", "Scope the PoC"]),
        ("02  BUILD", th.cyan, ["FastAPI services", "LangGraph agents", "RAG with citations", "MCP tools, voice"]),
        ("03  EVAL GATE", th.amber, ["Held-out test sets", "Calibration: ECE, Brier", "Baselines + CIs", "Refuse when unsure"]),
        ("04  HUMAN REVIEW", th.indigo, ["Advisory where risky", "Approve / reject queue", "Hash-chained audit log", "Escalation path"]),
        ("05  SHIP & HAND OFF", th.green, ["AWS EC2 + ECS", "RDS, ElastiCache", "Terraform-provisioned", "Runbook + tests"]),
    ]
    margin, gap, top = 24, 18, 84
    cw = (1200 - 2 * margin - 4 * gap) / 5
    body = [f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="{th.panel}" stroke="{th.border}" stroke-width="1.5"/>',
            t(margin + 12, 48, "How I take an AI system from a client's problem to production", 22, th.text, 800),
            t(1200 - margin - 12, 48, "repeatable on every engagement", 13, th.muted, 400, MONO, anchor="end")]
    style = (".flow{stroke-dasharray:6 8;animation:fl 1.4s linear infinite}@keyframes fl{to{stroke-dashoffset:-28}}"
             ".gate{animation:g 2.4s ease-in-out infinite}@keyframes g{0%,100%{opacity:.35}50%{opacity:1}}")
    for i, (title, col, items) in enumerate(cols):
        x = margin + i * (cw + gap)
        cwi = cw
        body.append(f'<rect x="{x:.1f}" y="{top}" width="{cwi:.1f}" height="262" rx="14" fill="{th.bg}" fill-opacity="{".55" if th.name == "dark" else "1"}" stroke="{col}" stroke-opacity=".7" stroke-width="1.5"/>')
        if col == th.amber:
            body.append(f'<rect class="gate" x="{x:.1f}" y="{top}" width="{cwi:.1f}" height="262" rx="14" fill="none" stroke="{col}" stroke-width="3"/>')
        body.append(f'<rect x="{x:.1f}" y="{top}" width="{cwi:.1f}" height="44" rx="14" fill="{col}" fill-opacity=".14"/>')
        body.append(t(f"{x + 16:.1f}", top + 28, title, 14.5, col, 800, MONO, extra='letter-spacing=".4"'))
        for j, it in enumerate(items):
            yy = top + 86 + j * 52
            body.append(f'<circle cx="{x + 20:.1f}" cy="{yy - 5}" r="3.5" fill="{col}"/>')
            body.append(t(f"{x + 32:.1f}", yy, it, 15.5, th.text, 500))
        if i < len(cols) - 1:
            ax = x + cwi + 1
            body.append(f'<path class="flow" d="M{ax:.1f},{top + 131} h{gap - 2}" stroke="{th.muted}" stroke-width="2" fill="none"/>')
    body.append(t(margin + 12, 378, "Failing the eval gate sends work back to Build; nothing reaches the client unmeasured.", 14, th.muted, 400))
    label = ("Delivery loop. " + " ".join(f"{c[0]}: {', '.join(c[2])}." for c in cols))
    return wrap_svg(w, h, label, style, "\n".join(body))


def text_width(s: str, size: float) -> float:
    """Rough width of a sans-serif string, good enough to size pills without a font engine."""
    narrow, wide = set("ilIjtf.,:;·|!()[] '"), set("mwMW@")
    units = sum(0.30 if c in narrow else 0.86 if c in wide else 0.66 if c.isupper() else 0.55 for c in s)
    return units * size


# ---------------------------------------------------------------- skills card
def skills(th: Theme) -> str:
    groups = [
        ("LLMs & agents", th.cyan, ["LangGraph", "MCP (official SDK)", "RAG + citations", "Tool calling", "Evals", "Calibration", "Guardrails", "Human-in-the-loop"]),
        ("Voice & real-time", th.indigo, ["Twilio Media Streams", "WebSockets", "Streaming STT / TTS", "Barge-in", "Groq", "Edge-TTS"]),
        ("ML", th.amber, ["PyTorch", "scikit-learn", "Gradient boosting", "LightGBM", "JAX", "Gymnasium", "YOLO", "ONNX"]),
        ("Backend & data", th.green, ["Python", "TypeScript", "FastAPI", "Node.js", "React", "Next.js", "PostgreSQL", "Redis", "MongoDB", "SQLite"]),
        ("Cloud & delivery", th.cyan, ["AWS EC2 · ECS", "RDS · ElastiCache", "Terraform", "Docker", "Helm", "GitHub Actions", "OpenTelemetry", "Prometheus"]),
    ]
    w = 1200
    rows, y = [], 70
    out = [t(36, 44, "Toolbelt", 22, th.text, 800), t(1164, 44, "each one is used in a repo or in client work", 13, th.muted, 400, MONO, anchor="end")]
    for name, col, chips in groups:
        out.append(t(36, y + 22, name, 15, col, 700))
        x = 230
        for ch in chips:
            cw = 22 + text_width(ch, 13.5)
            if x + cw > 1164:
                x, y = 230, y + 40
            out.append(f'<rect x="{x:.1f}" y="{y + 2}" width="{cw:.1f}" height="30" rx="15" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".45"/>')
            out.append(t(f"{x + cw / 2:.1f}", y + 22, ch, 13.5, th.text, 600, anchor="middle"))
            x += cw + 10
        y += 48
    h = y + 18
    out.insert(0, f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="{th.panel}" stroke="{th.border}" stroke-width="1.5"/>')
    label = "Toolbelt. " + " ".join(f"{g[0]}: {', '.join(g[2])}." for g in groups)
    return wrap_svg(w, h, label, "", "\n".join(out))


# ---------------------------------------------------------------- terminal card
def terminal(th: Theme) -> str:
    w = 600
    rows = [
        ("role", "Trainee Data Scientist, FDE & client delivery"),
        ("org", "Tatras Data · Delhi NCR (IST)"),
        ("clients", "2 enterprise · Canada, Europe"),
        ("cloud", "AWS ECS · RDS · ElastiCache · Terraform"),
        ("agents", "LangGraph · MCP · RAG · evals"),
        ("voice", "Twilio Media Streams · barge-in"),
        ("tests", "1,350+ in CI across 6 public repos"),
        ("paper", "Springer Nature · Evolutionary Intelligence"),
        ("award", "Smart India Hackathon 2024 · 1st prize"),
        ("edu", "B.Tech AI & ML · Amity University"),
    ]
    h = 70 + len(rows) * 27 + 46
    out = [f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="14" fill="{th.panel}" stroke="{th.border}" stroke-width="1.5"/>',
           f'<path d="M1 38 H{w - 1}" stroke="{th.border}"/>',
           *[f'<circle cx="{22 + i * 18}" cy="19" r="5.5" fill="{c}"/>' for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840"))],
           t(w / 2, 24, "kanav@fde-lab: ~ $ whoami --verbose", 12.5, th.muted, 400, MONO, anchor="middle")]
    for i, (k, v) in enumerate(rows):
        y = 72 + i * 27
        out.append(t(26, y, f"{k:<8}", 14, th.cyan, 700, MONO, extra='xml:space="preserve"'))
        out.append(t(118, y, v, 14, th.text, 400, MONO))
    y = 72 + len(rows) * 27 + 8
    out.append(t(26, y, "$", 14, th.green, 700, MONO))
    out.append(f'<rect class="caret" x="42" y="{y - 13}" width="9" height="17" fill="{th.green}"/>')
    style = ".caret{animation:k 1s steps(1) infinite}@keyframes k{50%{opacity:0}}"
    label = "kanav at fde-lab: " + "; ".join(f"{k}: {v}" for k, v in rows)
    return wrap_svg(w, h, label, style, "\n".join(out))


# ---------------------------------------------------------------- divider and footer
def divider(th: Theme) -> str:
    w, h = 1200, 22
    style = ".m{animation:m 5s linear infinite}@keyframes m{0%{transform:translateX(-300px)}100%{transform:translateX(1200px)}}"
    body = (f'<defs><linearGradient id="d" x1="0" x2="1"><stop offset="0" stop-color="{th.border}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{th.border}"/><stop offset="1" stop-color="{th.border}" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="h" x1="0" x2="1"><stop offset="0" stop-color="{th.cyan}" stop-opacity="0"/><stop offset=".5" stop-color="{th.cyan}"/>'
            f'<stop offset="1" stop-color="{th.indigo}" stop-opacity="0"/></linearGradient></defs>'
            f'<rect y="10" width="{w}" height="2" fill="url(#d)"/><rect class="m" y="9.5" width="300" height="3" rx="1.5" fill="url(#h)"/>')
    return wrap_svg(w, h, "", style, body).replace('role="img" aria-label=""', 'aria-hidden="true"').replace("<title></title>\n", "")


def footer(th: Theme) -> str:
    w, h = 1200, 120
    style = (".w1{animation:w 9s ease-in-out infinite alternate}.w2{animation:w 12s ease-in-out infinite alternate-reverse}"
             "@keyframes w{0%{transform:translateX(0)}100%{transform:translateX(-120px)}}")
    def wave(y, amp):
        d = f"M0,{y} "
        for i in range(0, 1500, 150):
            d += f"q75,{-amp} 150,0 "
        return d + f"V{h} H0 Z"
    body = (f'<path class="w1" d="{wave(56, 26)}" fill="{th.indigo}" fill-opacity=".22"/>'
            f'<path class="w2" d="{wave(72, 20)}" fill="{th.cyan}" fill-opacity=".22"/>'
            f'<path d="{wave(90, 14)}" fill="{th.bg2}" fill-opacity=".9"/>')
    return wrap_svg(w, h, "", style, body).replace('role="img" aria-label=""', 'aria-hidden="true"').replace("<title></title>\n", "")


# ---------------------------------------------------------------- small icons for the "what I do" table
def icon(kind: str, th: Theme) -> str:
    s = 64
    if kind == "client":
        body = (f'<circle cx="22" cy="22" r="9" fill="none" stroke="{th.cyan}" stroke-width="3"/>'
                f'<circle cx="44" cy="22" r="9" fill="none" stroke="{th.indigo}" stroke-width="3"/>'
                f'<path d="M6 54c2-11 10-17 16-17s14 6 16 17M28 54c2-11 10-17 16-17s14 6 16 17" fill="none" stroke="{th.text}" stroke-width="3" stroke-linecap="round"/>')
        label = "Client delivery"
    elif kind == "eval":
        body = (f'<path d="M8 46a24 24 0 0 1 48 0" fill="none" stroke="{th.border}" stroke-width="6" stroke-linecap="round"/>'
                f'<path d="M8 46a24 24 0 0 1 40-17.9" fill="none" stroke="{th.amber}" stroke-width="6" stroke-linecap="round"/>'
                f'<path class="nd" d="M32 46 L46 30" stroke="{th.text}" stroke-width="3.5" stroke-linecap="round"/><circle cx="32" cy="46" r="4.5" fill="{th.text}"/>')
        label = "Evaluation"
    else:
        bars = "".join(f'<rect class="b" style="animation-delay:{-i * .13:.2f}s" x="{6 + i * 7}" y="{32 - hgt / 2}" width="4" height="{hgt}" rx="2" fill="{th.cyan if i % 2 else th.indigo}"/>'
                       for i, hgt in enumerate((10, 22, 34, 46, 30, 40, 18, 8)))
        body = bars
        label = "Real-time voice and agents"
    style = (".b{transform-box:fill-box;transform-origin:center;animation:e 1.2s ease-in-out infinite}"
             "@keyframes e{0%,100%{transform:scaleY(.45)}50%{transform:scaleY(1)}}"
             ".nd{transform-origin:32px 46px;animation:n 3s ease-in-out infinite}@keyframes n{0%,100%{transform:rotate(-8deg)}50%{transform:rotate(6deg)}}")
    return wrap_svg(s, s, label, style, body)


# ---------------------------------------------------------------- link buttons
BUTTONS = {
    "portfolio": "Portfolio",
    "linkedin": "LinkedIn",
    "email": "Email me",
    "paper": "Springer paper",
    "resume": "Top projects",
}


def button(label: str, th: Theme, primary: bool = False) -> str:
    h = 36
    w = int(text_width(label, 14) + 46)
    fill = th.cyan if primary else th.panel
    txt = th.bg if primary else th.text
    body = (f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="{fill}" stroke="{th.cyan}" stroke-opacity="{1 if primary else .55}" stroke-width="1.5"/>'
            f'<circle cx="18" cy="18" r="4" fill="{txt if primary else th.cyan}"/>'
            + t(30, 23, label, 14, txt, 700))
    return wrap_svg(w, h, label, "", body)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    makers = {"hero": hero, "ticker": ticker, "highlights": highlights, "delivery": delivery,
              "skills": skills, "terminal": terminal, "divider": divider, "footer": footer}
    for th in (DARK, LIGHT):
        for name, fn in makers.items():
            (OUT / f"{name}-{th.name}.svg").write_text(fn(th), encoding="utf-8")
        for key, label in BUTTONS.items():
            (OUT / f"btn-{key}-{th.name}.svg").write_text(button(label, th, primary=key == "email"), encoding="utf-8")
        for kind in ("client", "eval", "voice"):
            (OUT / f"icon-{kind}-{th.name}.svg").write_text(icon(kind, th), encoding="utf-8")
    print(f"wrote {len(list(OUT.glob('*.svg')))} files to {OUT}")


if __name__ == "__main__":
    main()
