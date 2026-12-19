"""Builds kotodama.study into docs/ (GitHub Pages serves that folder).

    python3 build.py

Reads the landing page from src/home.html and the legal pages from ../../09_Legal/*.md, so edit those, not docs/.
"""
import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEGAL = HERE.parent.parent / "09_Legal"
OUT = HERE / "docs"
EMAIL = "flynn.werner.dev@gmail.com"

# Terms of use describe Block, Report and moderation, which arrive with the Phase 3 app build (launch plan).
# Until then the terms page is not published, and text that depends on it is left out of the other pages.
PUBLISH_TERMS = False
NEEDS_PHASE_3 = ["(terms.md)", "Someone is bothering me"]

PAGES = {  # Markdown file -> address
    "privacy-policy.md": "privacy",
    "support.md": "support",
    "delete-account.md": "delete-account",
    "terms.md": "terms",
}
LINKS = {
    "privacy-policy.md": "/privacy/",
    "support.md": "/support/",
    "delete-account.md": "/delete-account/",
    "terms.md": "/terms/",
    "https://tech-expat32.github.io/kotodama-legal/privacy/": "/privacy/",
    "https://kotodama.study/privacy/": "/privacy/",
}
DESCRIPTIONS = {
    "privacy": "What personal data the Kotodama app uses, why, where it is kept and what rights you have.",
    "support": "Help with Kotodama: contact, common questions, backups, sign-in and account deletion.",
    "delete-account": "How to delete your Kotodama account and data, in the app or by email.",
    "terms": "The terms of use for the Kotodama app.",
}


def nav(current: str) -> str:
    items = [("privacy", "Privacy"), ("support", "Support")]
    here = ' aria-current="page"'
    return "".join(f'<a href="/{slug}/"{here if slug == current else ""}>{label}</a>' for slug, label in items)


def footer() -> str:
    links = [("/privacy/", "Privacy policy")]
    if PUBLISH_TERMS:
        links.append(("/terms/", "Terms of use"))
    links += [("/support/", "Support"), ("/delete-account/", "Delete your account"), (f"mailto:{EMAIL}", "Contact")]
    nav_html = "".join(f'<a href="{href}">{label}</a>' for href, label in links)
    return (
        '<footer class="site-footer"><div class="wrap">'
        "<p>Kotodama is made by one person in Switzerland. It is not affiliated with the JLPT or with the makers of "
        "the films and series in the app. © 2026 Flynn Werner</p>"
        f'<nav aria-label="Footer">{nav_html}</nav>'
        "</div></footer>"
    )


def page(title: str, description: str, body: str, current: str = "", path: str = "/") -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="https://kotodama.study{path}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:image" content="https://kotodama.study/img/icon-192.png">
<meta name="theme-color" content="#0f172a" media="(prefers-color-scheme: dark)">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap">
<a class="brand" href="/"><img src="/img/icon-192.png" alt="" width="32" height="32">Kotodama</a>
<nav class="site-nav" aria-label="Main">{nav(current)}</nav>
</div></header>
<main id="main">
{body}
</main>
{footer()}
</body>
</html>
"""


def inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)

    def link(m: re.Match) -> str:
        href = LINKS.get(m.group(2), m.group(2))
        return f'<a href="{href}">{m.group(1)}</a>'

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, text)
    return text.replace(EMAIL, f'<a href="mailto:{EMAIL}">{EMAIL}</a>')


def held(text: str) -> bool:
    return not PUBLISH_TERMS and any(marker in text for marker in NEEDS_PHASE_3)


def markdown(src: str) -> tuple[str, str]:
    """Headings, paragraphs, bullet and numbered lists, tables, bold, code, links. Blockquotes are notes to self
    in the drafts and are dropped."""
    lines = src.splitlines()
    out, para, title, i = [], [], "Kotodama", 0

    def flush():
        if para:
            text = " ".join(para)
            if not held(text):
                out.append(f"<p>{inline(text)}</p>")
            para.clear()

    def block(prefix: re.Pattern, tag: str):
        nonlocal i
        items = []
        while i < len(lines) and prefix.match(lines[i]):
            item = prefix.sub("", lines[i], count=1)
            i += 1
            while i < len(lines) and lines[i].startswith("  ") and lines[i].strip():  # wrapped item
                item += " " + lines[i].strip()
                i += 1
            if not held(item):
                items.append(f"<li>{inline(item)}</li>")
        if items:
            out.append(f"<{tag}>" + "".join(items) + f"</{tag}>")

    while i < len(lines):
        line = lines[i].rstrip()
        if not line:
            flush()
        elif line.startswith(">"):
            flush()
        elif line.startswith("# "):
            flush()
            title = line[2:]
            out.append(f"<h1>{inline(title)}</h1>")
        elif line.startswith("## "):
            flush()
            out.append(f"<h2>{inline(line[3:])}</h2>")
        elif re.match(r"- ", line):
            flush()
            block(re.compile(r"^- "), "ul")
            continue
        elif re.match(r"\d+\. ", line):
            flush()
            block(re.compile(r"^\d+\. "), "ol")
            continue
        elif line.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(set(c) <= set("-: ") for c in cells):
                    rows.append(cells)
                i += 1
            head, body = rows[0], rows[1:]
            t = "<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
            t += "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
            out.append(t + "</tbody></table>")
            continue
        else:
            para.append(line.strip())
        i += 1
    flush()
    return title, "\n".join(out)


def write(rel: str, content: str):
    path = OUT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print("wrote", path.relative_to(HERE))


def main():
    home = (HERE / "src" / "home.html").read_text(encoding="utf-8")
    write("index.html", page(
        "Kotodama: Learn Japanese Words",
        "Learn Japanese words in a few calm minutes a day: spaced repetition from kana to JLPT N1, a voice for every "
        "word, handwriting practice and decks from Japanese films and anime. Free, no ads.",
        home,
    ))
    for md, slug in PAGES.items():
        if slug == "terms" and not PUBLISH_TERMS:
            stale = OUT / slug / "index.html"
            if stale.exists():
                stale.unlink()
            continue
        title, body = markdown((LEGAL / md).read_text(encoding="utf-8"))
        write(f"{slug}/index.html", page(title, DESCRIPTIONS[slug], f'<article class="doc">\n{body}\n</article>',
                                         slug, f"/{slug}/"))
    write("404.html", page(
        "Page not found · Kotodama", "This page does not exist.",
        '<div class="notfound"><p class="kanji" lang="ja">迷子</p><h1>Page not found</h1>'
        '<p>That address doesn\'t exist. <a href="/">Go to the home page</a>.</p></div>',
    ))
    for name in ["robots.txt"]:
        write(name, "User-agent: *\nAllow: /\nSitemap: https://kotodama.study/sitemap.xml\n")
    urls = ["/"] + [f"/{s}/" for s in PAGES.values() if s != "terms" or PUBLISH_TERMS]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"<url><loc>https://kotodama.study{u}</loc></url>\n" for u in urls) + "</urlset>\n")


if __name__ == "__main__":
    main()
