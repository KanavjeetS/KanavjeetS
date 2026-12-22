"""Refresh the "Recently shipped" list in README.md from Kanav's public repositories.

Runs daily in GitHub Actions (.github/workflows/refresh.yml). Standard library only.
A repo is listed when it is public, not a fork, not archived, not on SKIP, and has a real
description. The text between the README markers is replaced; nothing else is touched.
"""

from __future__ import annotations

import json
import os
import re
import sys
import textwrap
import urllib.request
from pathlib import Path

USER = os.environ.get("GH_USER", "KanavjeetS")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
README = Path(__file__).resolve().parent.parent / "README.md"
START, END = "<!-- recent:start -->", "<!-- recent:end -->"
LIMIT = 5
MIN_DESCRIPTION = 20
# Not shown even when public: client sites, old drafts and forks of other projects.
SKIP = {"kanavjeets", "a.s.express", "kanav-jeet-singh---portfolio", "kanav"}
# Honest one-liners kept here, so the list never repeats an old or overstated repo description.
DESCRIPTIONS = {
    "-real-time-voice-ai-dashboard-agent-platform": "English/Hindi calling agent with barge-in and calibrated escalation",
    "grounded-or-not": "fail-closed verifier for support-bot answers",
    "helio-solar-ops": "solar inverter fault triage on real plant data",
    "vns---vehicle-nervous-system": "jet-engine remaining-useful-life prediction (NASA C-MAPSS)",
    "ai-systems-architect": "Model Context Protocol servers on the official Python SDK",
    "smart-warehouse-rl": "Transformer Double DQN for pallet slotting (paper companion)",
    "drishti---disaster-responsive-intelligent-simulator-tracking-interface": "YOLO auto-labelling and review tool",
}

# Short link text for repos whose names are long or start with punctuation.
DISPLAY = {
    "-real-time-voice-ai-dashboard-agent-platform": "Voice AI Agent",
    "vns---vehicle-nervous-system": "VNS",
    "drishti---disaster-responsive-intelligent-simulator-tracking-interface": "DRISHTI",
}


def fetch_repos(user: str = USER, token: str = TOKEN) -> list[dict]:
    url = f"https://api.github.com/users/{user}/repos?sort=pushed&per_page=50&type=owner"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-readme-refresh"})
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def pick(repos: list[dict], limit: int = LIMIT) -> list[str]:
    lines: list[str] = []
    ordered = sorted(repos, key=lambda r: r.get("pushed_at") or "", reverse=True)
    for repo in ordered:
        name = repo.get("name", "")
        if repo.get("fork") or repo.get("private") or repo.get("archived") or name.lower() in SKIP:
            continue
        description = DESCRIPTIONS.get(name.lower()) or " ".join((repo.get("description") or "").split())
        if len(description) < MIN_DESCRIPTION:
            continue
        description = textwrap.shorten(description, 70, placeholder="…")
        lines.append(f"- [{DISPLAY.get(name.lower(), name)}]({repo['html_url']}) · {description} · {repo['pushed_at'][:10]}")
        if len(lines) == limit:
            break
    return lines


def render(readme: str, lines: list[str]) -> str:
    """Replace the block between the markers. With no lines, keep the current block."""
    if not lines:
        return readme
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(readme):
        raise ValueError("README markers not found")
    # Blank lines around the list are required, or GitHub shows it as raw text inside the <td>.
    return pattern.sub(lambda _: f"{START}\n\n" + "\n".join(lines) + f"\n\n{END}", readme, count=1)


def main() -> int:
    text = README.read_text(encoding="utf-8")
    new = render(text, pick(fetch_repos()))
    if new != text:
        README.write_text(new, encoding="utf-8")
        print("README updated")
    else:
        print("No change")
    return 0


if __name__ == "__main__":
    sys.exit(main())
