#!/usr/bin/env python3
"""Draws the pictures for shared links, 1200 x 630, with Chromium. Usage: python3 card.py"""
import subprocess
import tempfile
from pathlib import Path

import build

HERE = Path(__file__).resolve().parent
CARD = """<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="file://{here}/static/style.css">
<style>
:root {{ color-scheme: light; font-size: 30px; }}
*, *::before, *::after {{ animation: none !important; }}
body {{ display: block; }}
.band {{ height: 630px; padding: 60px 70px; background: #f5a524; color: #0b2545; }}
.band::after {{ content: none; }}
.band::before {{ left: auto; clip-path: none; right: -190px; bottom: -90px; width: 640px; background: #e48f09; }}
.band > * {{ width: auto; margin: 0; }}
.logo {{ display: block; width: 300px; margin-bottom: 60px; }}
h1 {{ font-size: 78px; max-width: {wide}px; }}
.pair {{ font-size: 34px; margin-top: 50px; }}
.pair div {{ grid-template-columns: 7em 1fr; }}
.pair .does {{ width: 900px; }}
</style><div class="band"><a class="logo"></a><h1>{title}</h1>{pair}</div>"""


def draw(name, title, pair=""):
    with tempfile.TemporaryDirectory() as d:
        source = Path(d) / "card.html"
        source.write_text(CARD.format(here=HERE, title=title, pair=pair, wide=1060 if pair and len(title) > 45 else 930))   # a third line would push the pair out
        subprocess.run(["chromium", "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", f"--user-data-dir={d}/profile", "--window-size=1200,630",
                        "--blink-settings=preferredColorScheme=1", f"--screenshot={HERE / 'static' / name}", source.as_uri()], check=True, capture_output=True, timeout=60)


if __name__ == "__main__":
    draw("card.png", build.INTRO)
    for path in sorted((HERE / "articles").glob("*.md")):
        a = build.read(path)
        draw(f"card-{a['slug']}.png", build.inline(a["title"]), build.pair(a))
