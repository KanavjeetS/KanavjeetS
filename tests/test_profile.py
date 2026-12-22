"""Checks that keep the profile honest and renderable. Run: python3 -m pytest -q"""

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import update_recent as ur  # noqa: E402

README = (ROOT / "README.md").read_text(encoding="utf-8")


def repo(name, pushed, desc="A real description of this project", **kw):
    return {"name": name, "html_url": f"https://github.com/x/{name}", "pushed_at": pushed + "T00:00:00Z",
            "description": desc, "fork": False, "private": False, "archived": False, **kw}


def test_pick_filters_and_orders():
    repos = [
        repo("old", "2026-01-01"),
        repo("new", "2026-12-20"),
        repo("forked", "2026-12-21", fork=True),
        repo("secret", "2026-12-21", private=True),
        repo("gone", "2026-12-21", archived=True),
        repo("terse", "2026-12-21", desc="todo"),
        repo("A.S.Express", "2026-12-21"),
        repo("nodesc", "2026-12-21", desc=None),
    ]
    lines = ur.pick(repos)
    assert [l.split("]")[0][3:] for l in lines] == ["new", "old"]
    assert lines[0].endswith("2026-12-20")


def test_curated_description_wins():
    lines = ur.pick([repo("Grounded-or-Not", "2026-12-22", desc=None)])
    assert "fail-closed verifier" in lines[0]


def test_pick_limits_and_shortens():
    repos = [repo(f"r{i}", f"2026-12-{10 + i:02d}", desc="word " * 40) for i in range(8)]
    lines = ur.pick(repos, limit=5)
    assert len(lines) == 5 and all("…" in l for l in lines)


def test_render_replaces_only_the_block():
    text = f"top\n{ur.START}\nold\n{ur.END}\nbottom"
    out = ur.render(text, ["- a", "- b"])
    assert out == f"top\n{ur.START}\n\n- a\n- b\n\n{ur.END}\nbottom"
    assert ur.render(text, []) == text


def test_readme_has_markers():
    assert README.count(ur.START) == 1 and README.count(ur.END) == 1


def test_every_local_asset_exists_and_parses():
    refs = set(re.findall(r'(?:src|srcset)="\./(assets/[^"]+)"', README))
    assert refs, "README should reference local assets"
    for ref in refs:
        path = ROOT / ref
        assert path.exists(), ref
        ET.parse(path)  # well-formed XML


def test_animated_cards_respect_reduced_motion():
    for f in (ROOT / "assets").glob("*.svg"):
        body = f.read_text(encoding="utf-8")
        if "animation" in body:
            assert "prefers-reduced-motion" in body, f.name


def test_assets_are_exactly_what_the_generators_make():
    import build_assets
    expected = set(build_assets.build()) | {"stats.svg"}
    assert {f.name for f in (ROOT / "assets").glob("*.svg")} == expected


def test_stats_card_renders_from_a_snapshot():
    import build_stats
    data = {"repos": 3, "commits": 1234, "prs_merged": 56, "updated": "2026-01-01",
            "languages": {"Python": 700, "TypeScript": 200, "Makefile": 999, "CSS": 50, "HTML": 30, "Shell": 10, "Go": 5, "Rust": 5}}
    mix = build_stats.shares(data["languages"])
    assert mix[0][0] == "Python" and "Makefile" not in dict(mix) and mix[-1][0] == "Other"
    assert abs(sum(s for _, s in mix) - 1) < 1e-9
    svg = build_stats.render(data)
    ET.fromstring(svg)
    assert "1,234" in svg and "prefers-reduced-motion" in svg


def test_no_unverified_claims():
    # Claims that were removed after review must not come back without a source.
    # (Procedia and MahaKumbh were confirmed by Kanav on 22 Dec 2026; the Procedia F1 figure was not.)
    for phrase in ("93.1", "84.5", "96.4", "Spec-to-PR", "DoubleDQFormer", "open to work", "200+ teachers"):
        assert phrase.lower() not in README.lower(), phrase
        for f in (ROOT / "assets").glob("*.svg"):
            words = " ".join(re.findall(r"<(?:text|title)[^>]*>([^<]*)<", f.read_text(encoding="utf-8")))
            assert phrase.lower() not in words.lower(), (phrase, f.name)


def test_images_have_alt_text():
    for tag in re.findall(r"<img [^>]*>", README):
        assert 'alt="' in tag, tag


def test_cards_load_nothing_from_outside():
    # GitHub blocks external images inside an SVG, so every picture must be embedded.
    for f in (ROOT / "assets").glob("*.svg"):
        hrefs = re.findall(r'href="([^"]+)"', f.read_text(encoding="utf-8"))
        assert all(h.startswith("data:image/") for h in hrefs), f.name
