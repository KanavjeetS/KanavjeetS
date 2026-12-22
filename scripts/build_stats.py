"""Draw assets/stats.svg: language mix and activity across public repositories.

Run in CI every day (GITHUB_TOKEN is read from the environment), or offline from a saved snapshot:
    python3 scripts/build_stats.py                       # live, writes assets/stats.svg and scripts/stats_snapshot.json
    python3 scripts/build_stats.py --offline             # re-draw from scripts/stats_snapshot.json

Only public, non-fork repositories count, so the card shows nothing that isn't already public.
Standard library only.
"""

from __future__ import annotations

import json
import math
import os
import sys
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_assets import CYAN, GOLD, INK, LIME, MAGENTA, MONO, MUTED, ORANGE, SANS, TEXT, VIOLET, edge, svg, text  # noqa: E402

USER = "KanavjeetS"
ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT = Path(__file__).resolve().parent / "stats_snapshot.json"
SKIP = {"kanavjeets", "fde-project", "kanav-jeet-singh---portfolio"}  # profile repo; employer-related repo; site
NOT_CODE = {"Makefile", "Dockerfile", "Mako", "Go Template", "PowerShell", "Batchfile", "Procfile", "Jupyter Notebook"}
COLOURS = [CYAN, MAGENTA, GOLD, LIME, ORANGE, VIOLET]


def _get(path: str, params: dict | None = None) -> dict | list:
    url = f"https://api.github.com/{path}" + (f"?{urllib.parse.urlencode(params)}" if params else "")
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-stats"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def fetch() -> dict:
    repos = [r for r in _get(f"users/{USER}/repos", {"type": "owner", "per_page": 100})
             if not r["fork"] and not r["private"] and r["name"].lower() not in SKIP]
    langs: dict[str, int] = {}
    for r in repos:
        for k, v in _get(f"repos/{USER}/{r['name']}/languages").items():
            langs[k] = langs.get(k, 0) + v
    commits = _get("search/commits", {"q": f"author:{USER}"})["total_count"]
    merged = _get("search/issues", {"q": f"author:{USER} type:pr is:merged"})["total_count"]
    return {"repos": len(repos), "languages": langs, "commits": commits, "prs_merged": merged,
            "updated": date.today().isoformat()}


def shares(langs: dict[str, int], top: int = 6) -> list[tuple[str, float]]:
    code = {k: v for k, v in langs.items() if k not in NOT_CODE}
    total = sum(code.values()) or 1
    ranked = sorted(code.items(), key=lambda kv: -kv[1])
    out = [(k, v / total) for k, v in ranked[:top - 1]]
    rest = sum(v for _, v in ranked[top - 1:]) / total
    if rest > 0:
        out.append(("Other", rest))
    return out


def render(data: dict) -> str:
    w, h = 1200, 330
    mix = shares(data["languages"])
    style = (".arc{animation:draw 2.2s ease-out both}@keyframes draw{from{stroke-dashoffset:var(--len)}to{stroke-dashoffset:0}}"
             ".bar{transform-box:fill-box;transform-origin:left;animation:grow 1.6s ease-out both}@keyframes grow{from{transform:scaleX(0)}}"
             ".tile{animation:up .8s ease-out both}@keyframes up{from{opacity:0;transform:translateY(8px)}}"
             ".pulse{animation:pu 2.4s ease-in-out infinite}@keyframes pu{50%{opacity:.45}}")
    out = [f"<defs>{edge('e', CYAN, MAGENTA, ORANGE)}</defs>",
           f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="22" fill="{INK}" stroke="url(#e)" stroke-width="2"/>',
           text(32, 46, "LANGUAGES AND ACTIVITY", 20, TEXT, 900, MONO, extra='letter-spacing="3"'),
           text(w - 32, 46, f"public repos · updated {data['updated']}", 13, MUTED, 500, MONO, anchor="end")]
    # donut
    cx, cy, r, sw = 160, 190, 92, 26
    circ = 2 * math.pi * r
    start = 0.0
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#ffffff" stroke-opacity=".06" stroke-width="{sw}"/>')
    for i, (name, share) in enumerate(mix):
        seg = max(share * circ - 3, 0.5)
        out.append(f'<circle class="arc" style="--len:{seg:.1f};animation-delay:{i * .15:.2f}s" cx="{cx}" cy="{cy}" r="{r}" fill="none" '
                   f'stroke="{COLOURS[i % 6]}" stroke-width="{sw}" stroke-dasharray="{seg:.1f} {circ:.1f}" '
                   f'transform="rotate({start * 360 - 90:.2f} {cx} {cy})"/>')
        start += share
    lead, lead_share = mix[0]
    out.append(text(cx, cy - 4, f"{lead_share * 100:.0f}%", 30, TEXT, 900, MONO, anchor="middle"))
    out.append(text(cx, cy + 22, lead, 14, MUTED, 600, SANS, anchor="middle"))
    # bars
    bx, bw = 310, 380
    for i, (name, share) in enumerate(mix):
        y = 92 + i * 36
        col = COLOURS[i % 6]
        out.append(f'<circle cx="{bx + 6}" cy="{y + 9}" r="6" fill="{col}"/>')
        out.append(text(bx + 22, y + 14, name, 15, TEXT, 700))
        out.append(text(bx + bw + 120, y + 14, f"{share * 100:.1f}%", 14, col, 800, MONO, anchor="end"))
        out.append(f'<rect x="{bx + 130}" y="{y + 3}" width="{bw - 80}" height="12" rx="6" fill="#ffffff" fill-opacity=".06"/>')
        out.append(f'<rect class="bar" style="animation-delay:{i * .12:.2f}s" x="{bx + 130}" y="{y + 3}" '
                   f'width="{max((bw - 80) * share, 4):.1f}" height="12" rx="6" fill="{col}"/>')
    # tiles
    tiles = [(f"{data['commits']:,}", "commits", CYAN), (f"{data['prs_merged']:,}", "PRs merged", MAGENTA),
             (f"{data['repos']}", "public repos", GOLD), ("1,350+", "tests in CI", LIME)]
    tx, tw_, th = 850, 150, 104
    for i, (num, label, col) in enumerate(tiles):
        x, y = tx + (i % 2) * (tw_ + 16), 80 + (i // 2) * (th + 16)
        out.append(f'<g class="tile" style="animation-delay:{.3 + i * .15:.2f}s">'
                   f'<rect x="{x}" y="{y}" width="{tw_}" height="{th}" rx="16" fill="{col}" fill-opacity=".10" stroke="{col}" stroke-opacity=".7"/>'
                   f'<circle class="pulse" cx="{x + tw_ - 18}" cy="{y + 18}" r="4" fill="{col}"/>'
                   + text(x + 18, y + 54, num, 30, TEXT, 900, MONO) + text(x + 18, y + 82, label, 13, col, 700, MONO) + "</g>")
    label = ("Languages across public repos: " + ", ".join(f"{n} {s * 100:.1f}%" for n, s in mix)
             + f". {data['commits']:,} commits, {data['prs_merged']:,} pull requests merged, {data['repos']} public repos, 1,350+ tests in CI.")
    return svg(w, h, label, style, "\n".join(out))


def main(argv: list[str]) -> None:
    if "--offline" in argv:
        data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    else:
        data = fetch()
        SNAPSHOT.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (ROOT / "assets").mkdir(exist_ok=True)
    (ROOT / "assets" / "stats.svg").write_text(render(data), encoding="utf-8")
    print("wrote assets/stats.svg")


if __name__ == "__main__":
    main(sys.argv[1:])
