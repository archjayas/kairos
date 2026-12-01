"""Check internal links and #anchors in the built site (dist/).

Run after `npm run build`:  python3 scripts/check_links.py
Exit status 1 if any internal link or anchor is broken. External links aren't checked.
"""
import re, sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse

DIST = Path(__file__).resolve().parent.parent / "dist"
BASE = "/kairos/"

class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.links, self.ids = [], set()
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a: self.ids.add(a["id"])
        if tag == "a" and a.get("href"): self.links.append(a["href"])
        if tag == "img" and a.get("src"): self.links.append(a["src"])

def target_file(path):
    p = DIST / path.lstrip("/").removeprefix(BASE.strip("/") + "/").lstrip("/")
    if p.is_dir() or path.endswith("/"):
        p = p / "index.html"
    return p if p.exists() else None

pages = {}
for html in DIST.rglob("*.html"):
    parser = Page(); parser.feed(html.read_text(encoding="utf-8"))
    rel = "/" + html.relative_to(DIST).as_posix().removesuffix("index.html")
    pages[rel] = parser

problems = []
for page_url, parser in pages.items():
    for href in parser.links:
        if re.match(r"^(https?:|mailto:|tel:|data:)", href): continue
        url = urljoin(page_url, href)
        path, anchor = urldefrag(url)
        if href.startswith("/") and not href.startswith(BASE):
            problems.append(f"{page_url} -> {href}  (absolute link outside {BASE})"); continue
        if not path.startswith(BASE): continue
        f = target_file(path)
        if f is None:
            problems.append(f"{page_url} -> {href}  (no page at {path})"); continue
        if anchor:
            target = pages.get(path if path.endswith("/") else path + "/") or pages.get(path)
            if target is None or anchor not in target.ids:
                problems.append(f"{page_url} -> {href}  (no #{anchor} on that page)")

print(f"checked {len(pages)} pages")
print("\n".join(problems) if problems else "all internal links and anchors resolve")
sys.exit(1 if problems else 0)
