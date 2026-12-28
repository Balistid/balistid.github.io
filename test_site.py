"""python3 -m unittest test_site.py"""
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import build

HERE = Path(__file__).resolve().parent
PAGES = [*sorted(HERE.rglob("index.html")), HERE / "404.html"]


class Site(unittest.TestCase):
    def test_committed_pages_are_what_build_makes(self):
        files = [*PAGES, HERE / "feed.xml", HERE / "sitemap.xml"]
        before = {p: p.read_bytes() for p in files}
        subprocess.run([sys.executable, HERE / "build.py"], check=True)
        self.assertEqual([p.name for p in files if p.read_bytes() != before[p]], [])

    def test_every_local_link_leads_somewhere(self):
        for page in PAGES:
            for link in re.findall(r'(?:href|src)="(/[^"#]*)"', page.read_text()):
                target = HERE / link.lstrip("/")
                if link == "/envcheck/":   # GitHub serves it from the envcheck repository
                    continue
                self.assertTrue((target / "index.html").is_file() if link.endswith("/") else target.is_file(), f"{page.parent.name}: {link}")

    def test_every_page_has_its_picture_for_shared_links(self):
        for page in PAGES:
            name = re.search(r'og:image" content="https://balistid.github.io/(static/[^"]+)"', page.read_text())[1]
            self.assertTrue((HERE / name).is_file(), f"{name}: run card.py")

    def test_nothing_is_loaded_from_elsewhere_and_only_the_copy_button_runs(self):
        for page in PAGES:
            text = page.read_text()
            self.assertEqual(build.COPY in text, '<div class="copy' in text, page)
            text = text.replace(build.COPY, "")
            self.assertNotRegex(text, r"<script|<iframe|\son\w+=|src=\"(?!/)|rel=\"stylesheet\" href=\"(?!/)")
        self.assertNotRegex((HERE / "static/style.css").read_text(), r"@import|url\((?!\w[\w-]*\.(woff2|svg)\))")

        self.assertNotRegex((HERE / "static/copy.js").read_text(), r"fetch|XMLHttp|sendBeacon|https?:|import|cookie|Storage")

    def test_a_title_fits_on_the_card_in_two_lines(self):
        for path in (HERE / "articles").glob("*.md"):
            title = path.read_text().splitlines()[0].removeprefix("title: ").replace("`", "")
            self.assertLessEqual(len(title), 52, f"{path.name}: a longer title pushes the last line off the card")

    def test_a_command_that_shows_a_key_has_no_copy_button(self):
        for page in PAGES:
            for block in re.findall(r'<div class="copy(?: file)?">(.*?)</div>', page.read_text(), re.S):
                self.assertNotRegex(block, r"cut -d|\bsed ", page)

    def test_unfinished_article_stops_the_build(self):
        head = "title: a\ndate: 2026-12-24\nsummary: b\nsays: c: d\ndoes: e: f\n\n"
        for text, fine in (("see [link here]", False), ("<!-- not yet -->", False), ("[a](https://example.org) and `[install]`", True), ("```\n[x]\n```", True)):
            with tempfile.TemporaryDirectory() as d:
                p = Path(d) / "a.md"
                p.write_text(head + text)
                if fine:
                    build.read(p)
                else:
                    self.assertRaises(SystemExit, build.read, p)

    def test_feed_is_valid_xml_with_every_article(self):
        entries = ET.parse(HERE / "feed.xml").getroot().findall("{http://www.w3.org/2005/Atom}entry")
        self.assertEqual(len(entries), len(list((HERE / "articles").glob("*.md"))))

    def test_sitemap_has_every_page(self):
        urls = {e.text for e in ET.parse(HERE / "sitemap.xml").getroot().iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")}
        pages = {f"{build.SITE}/{p.parent.relative_to(HERE).as_posix()}/".replace("/./", "/") for p in HERE.rglob("index.html")}
        self.assertEqual(urls, pages | {f"{build.SITE}/envcheck/"})   # that page comes from the repository envcheck


if __name__ == "__main__":
    unittest.main()
