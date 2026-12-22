"""Regenerate public legal/help HTML from the canonical Markdown pages.

Uses only the Python standard library. The five canonical pages intentionally
use headings, paragraphs and inline links, so no Markdown dependency is needed.
"""
from __future__ import annotations

import argparse
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PAGES = ("privacy", "terms", "data-deletion", "support", "faq")
LINK = re.compile(r"\[([^\]]+)\]\(([^\s)]+)\)")


def inline(text: str) -> str:
    parts = []
    start = 0
    for match in LINK.finditer(text):
        parts.append(escape(text[start:match.start()]))
        label, href = match.groups()
        if href.endswith(".md") and ":" not in href:
            href = href[:-3] + ".html"
        parts.append(f'<a href="{escape(href, quote=True)}">{escape(label)}</a>')
        start = match.end()
    parts.append(escape(text[start:]))
    return "".join(parts)


def render(page: str, source: str) -> str:
    blocks = re.split(r"\n\s*\n", source.strip())
    html_blocks = []
    title = ""
    for block in blocks:
        heading = re.fullmatch(r"(#{1,3}) ([^\n]+)", block)
        if heading:
            hashes, value = heading.groups()
            level = len(hashes)
            if level == 1:
                if title:
                    raise ValueError(f"{page}: only one h1 allowed")
                title = value
            html_blocks.append(f"<h{level}>{inline(value)}</h{level}>")
        else:
            if any(line.startswith(("#", "- ", "* ", "```")) for line in block.splitlines()):
                raise ValueError(f"{page}: unsupported Markdown block {block!r}")
            html_blocks.append(f"<p>{inline(' '.join(block.splitlines()))}</p>")
    if not title:
        raise ValueError(f"{page}: missing h1")
    return (
        '<!doctype html>\n<html lang="en">\n<head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{escape(title)} | QA Masterclass</title>'
        '<link rel="stylesheet" href="style.css"></head>\n'
        '<body><header><strong>QA Masterclass</strong><nav aria-label="Primary navigation">'
        '<a href="index.html">Home</a> <a href="product.html">Product</a> '
        '<a href="about.html">About</a> <a href="faq.html">FAQ</a> '
        '<a href="support.html">Support</a></nav></header>\n'
        '<main>\n' + "\n".join(html_blocks) + '\n</main>\n'
        '<footer><strong>QA Masterclass</strong><p>Legal &amp; Privacy</p>'
        '<nav aria-label="Legal and privacy"><a href="privacy.html">Privacy</a> '
        '<a href="terms.html">Terms</a> <a href="data-deletion.html">Data deletion</a>'
        '</nav></footer></body></html>\n'
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify without rewriting")
    args = parser.parse_args()
    mismatches = []
    for page in PAGES:
        expected = render(page, (ROOT / "md" / f"{page}.md").read_text(encoding="utf-8"))
        for dest in (ROOT / f"{page}.html", ROOT / "html" / f"{page}.html"):
            if args.check:
                if not dest.exists() or dest.read_text(encoding="utf-8") != expected:
                    mismatches.append(str(dest.relative_to(ROOT)))
            else:
                dest.write_text(expected, encoding="utf-8")
    if mismatches:
        print("Out of sync: " + ", ".join(mismatches))
        return 1
    print(f"{len(PAGES)} Markdown pages and {len(PAGES) * 2} HTML copies " + ("verified" if args.check else "rendered"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
