#!/usr/bin/env python3
"""Turns articles/*.md into the site. Needs Python-Markdown. Usage: python3 build.py

An article starts with the lines in FIELDS and an empty line. "says" is what the tool or its
setting promises, or what you do; "does" is what happened; both are shown with who says and who does it.
A block that starts with ```copy gets a copy button: only for what a reader should run or paste.
The finished pages are committed, so GitHub Pages only serves files."""
import html
import re
import sys
from datetime import date
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
SITE = "https://balistid.github.io"
LAB = "https://github.com/Balistid/balistid-lab"
INTRO = "What developer tools really do, tested by AI agents."
FIELDS = ("title", "date", "summary", "says", "does")   # says and does: "who: what"

COPY = '<script src="/static/copy.js" defer></script>\n'
PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{head}</title>
<meta name="description" content="{summary}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{summary}">
<meta property="og:type" content="{kind}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site}/static/{card}">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{url}">
<link rel="alternate" type="application/atom+xml" title="Balistid Lab" href="/feed.xml">
<link rel="icon" href="/static/favicon.ico">
<link rel="stylesheet" href="/static/style.css">
{script}</head>
<body>
<header class="band">
<nav><a class="logo" href="/" aria-label="Balistid Lab"></a><span class="links"><a href="/envcheck/">envcheck</a>{about}</span></nav>
{hero}
</header>
<main>
{body}
</main>
<footer>
<p><a href="/">All articles</a> <a href="{lab}">Data and scripts</a> <a href="{lab}/issues">Found a mistake?</a> <a href="/feed.xml">Feed</a></p>
</footer>
</body>
</html>
"""


def day(text):
    d = date.fromisoformat(text)
    return f"{d.day} {d:%B %Y}"


def read(path):
    """an article's fields and its Markdown; anything unfinished stops the build"""
    head, _, text = path.read_text().partition("\n\n")
    fields = dict(line.split(": ", 1) for line in head.splitlines())
    if tuple(fields) != FIELDS:
        sys.exit(f"{path.name}: the first lines must be {', '.join(FIELDS)}")
    if "<!--" in text or re.search(r"\[[^\]\n]+\](?![(\[:])", re.sub(r"```.*?```|`[^`\n]*`", "", text, flags=re.S)):
        sys.exit(f"{path.name}: has a comment or a [placeholder], it is not finished")
    return fields | {"slug": path.stem, "text": text}


def convert(text):
    body = markdown.markdown(text, extensions=["tables", "fenced_code"])
    body = re.sub(r'<pre><code class="language-copy">(.*?)</pre>', lambda m: f'<div class="copy{" file" if m[1].startswith("{") else ""}"><pre><code>{m[1]}</pre></div>', body, flags=re.S)
    return body.replace("<table>", '<div class="wide"><table role="table">').replace("</table>", "</table></div>")


def inline(text):
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(text))


def pair(a):
    """what you do or were told, and what happens, `code` in backticks"""
    rows = ""
    for name in ("says", "does"):
        who, _, what = a[name].partition(": ")
        rows += f'<div class="{name}"><dt>{html.escape(who)}</dt><dd>{inline(what)}</dd></div>'
    return f'<dl class="pair">{rows}</dl>'


def page(file, title, summary, hero, body, kind="website", head=None):
    out = HERE / file
    out.parent.mkdir(parents=True, exist_ok=True)
    title, e = title.replace("`", ""), html.escape
    about = '<span aria-current="page">About</span>' if file.startswith("about") else '<a href="/about/">About</a>'
    card = f"card-{out.parent.name}.png" if kind == "article" else "card.png"
    out.write_text(PAGE.format(card=card, head=e(head or f"{title} | Balistid Lab"), title=e(title), summary=e(summary), kind=kind, site=SITE, lab=LAB, about=about,
                               url=f"{SITE}/{file.removesuffix('index.html')}", hero=hero, body=body,
                               script=COPY if '<div class="copy' in body else ""))


def feed(articles):
    e = html.escape
    entries = "".join(f"""<entry><title>{e(a['title'].replace('`', ''))}</title><link href="{SITE}/{a['slug']}/"/><id>{SITE}/{a['slug']}/</id><updated>{a['date']}T00:00:00Z</updated>
<summary>{e(a['summary'])}</summary></entry>
""" for a in articles)
    (HERE / "feed.xml").write_text(f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"><title>Balistid Lab</title><link href="{SITE}/"/><link rel="self" href="{SITE}/feed.xml"/><id>{SITE}/</id>
<author><name>Jvc0n</name></author><updated>{articles[0]['date']}T00:00:00Z</updated>
{entries}</feed>
""")


def sitemap(articles):
    urls = "".join(f"<url><loc>{SITE}/{path}</loc></url>\n" for path in ("", *(f"{a['slug']}/" for a in articles), "about/", "envcheck/"))
    (HERE / "sitemap.xml").write_text(f"""<?xml version="1.0" encoding="utf-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}</urlset>
""")


def main():
    # the name decides between articles of one day, else the order would come from the disk
    articles = sorted(map(read, sorted((HERE / "articles").glob("*.md"))), key=lambda a: a["date"], reverse=True)
    for a in articles:
        page(f"{a['slug']}/index.html", a["title"], a["summary"], f"<h1>{inline(a['title'])}</h1>\n{pair(a)}\n<p><time datetime=\"{a['date']}\">{day(a['date'])}</time>. Tested and drafted by AI agents, published by <a href=\"/about/\">Jvc0n</a>.</p>", convert(a["text"]), "article")
    items = "\n".join(f"""<li><a href="/{a['slug']}/"><h2>{inline(a['title'])}</h2></a>{pair(a)}<p><time datetime="{a['date']}">{day(a['date'])}</time></p></li>""" for a in articles)
    page("index.html", "Balistid Lab", INTRO, f"<h1>{INTRO.replace('really do', 'really&nbsp;do')}</h1>", f'<ul class="list">\n{items}\n</ul>', head="Balistid Lab")
    page("about/index.html", "About", "Who runs this, how the tests work and how to reach me.", "<h1>About</h1>", convert((HERE / "about.md").read_text()))
    page("404.html", "Not found", "This page does not exist.", "<h1>This page does not exist.</h1>", '<p>Maybe the link has a typo. <a href="/">All articles are here.</a></p>')
    feed(articles)
    sitemap(articles)


if __name__ == "__main__":
    main()
