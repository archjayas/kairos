#!/usr/bin/env python3
"""Generate the Starlight site's pages from the MkDocs docs/ folder.

docs/ is the source for pages both sites share. This script converts them into
site-starlight/src/content/docs/: MkDocs syntax becomes Starlight syntax, links are
rewritten, and the badge list is regenerated from kairos_progress.py.

  python3 site-starlight/scripts/sync_from_docs.py          # write the pages
  python3 site-starlight/scripts/sync_from_docs.py --check  # exit 1 if out of date (CI)

Pages that exist only in the Starlight site are listed in STARLIGHT_ONLY and are left alone.
"""
import json
import posixpath
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
REPO = SITE.parent
DOCS = REPO / "docs"
DEST = SITE / "src" / "content" / "docs"
GITHUB = "https://github.com/archjayas/kairos"

# Source pages that are not converted (the MkDocs site has its own versions, or they're
# only for the MkDocs site).
SKIP_SOURCE = {"index.md", "progress.md", "how-to/publish-the-site.md", "how-to/build-the-starlight-site.md"}
# Pages that exist only in the Starlight site. The sync never touches or deletes them.
STARLIGHT_ONLY = {"index.mdx", "progress.mdx", "how-to/publish-the-site.md", "how-to/build-with-astro.md"}

TROUBLE_BADGES = """### Why does the website show all five badges in color?

The website is a published, static site. It can't read your progress file, so it shows the
five badges as a preview of what you can earn. To see your own badges, run:

```bash
python progress.py
```

### Why doesn't the website show my badges?

Your progress is saved on your computer, and the website can't read it. That's deliberate:
your progress is never uploaded anywhere. Use `python progress.py` to see your badges and
your journey.

"""

SEE_SECTION3 = """## 3. On the Kairos site

The website shows the five badges as a preview of what you can earn, with a hover tooltip
for each. It can't see your progress, because it's a published site and your progress stays
on your computer. For your own badges, use the terminal or the progress page above.

"""
SEE_ROW = "| [On the Kairos site](#3-on-the-kairos-site) | Any browser | The five badges as a preview, without your progress |"


def route(rel):
    """Starlight address of a page: how-to/use-mcp.md -> /how-to/use-mcp/ (lowercase)."""
    stem = rel[:-3].lower()
    return "/" if stem == "index" else f"/{stem}/"


def _rel(dest, page_route):
    """Relative link from a page's address to dest, so links work under any base path."""
    r = posixpath.relpath(dest.rstrip("/") or "/", page_route.rstrip("/") or "/")
    if dest.endswith("/") and not r.endswith("/"):
        r += "/"
    return r if r.startswith(".") else "./" + r


def rewrite_link(rel_page, target):
    if target.startswith(("http://", "https://", "mailto:", "#")):
        return target
    path, _, anchor = target.partition("#")
    anchor = f"#{anchor}" if anchor else ""
    page_route = route(rel_page)
    repo_rel = posixpath.normpath(posixpath.join("docs", posixpath.dirname(rel_page), path))
    if repo_rel.startswith("docs/"):
        doc_rel = repo_rel[len("docs/"):]
        if doc_rel.endswith(".md"):
            return _rel(route(doc_rel), page_route) + anchor
        if doc_rel.startswith("assets/"):
            return _rel("/" + doc_rel, page_route) + anchor
    kind = "tree" if path.endswith("/") else "blob"
    return f"{GITHUB}/{kind}/main/{repo_rel}{anchor}"


def apply_section_fixes(rel, text):
    """Starlight-specific wording for two pages whose MkDocs version describes the local site."""
    if rel == "troubleshooting.md":
        start = "### Do I need to rebuild the site to see a new badge?"
        end = "### I did the step, but the badge didn't unlock"
        i = text.index(start); j = text.index(end, i)
        text = text[:i] + TROUBLE_BADGES + text[j:]
    if rel == "how-to/see-your-progress.md":
        i = text.index("## 3. On the Kairos site"); j = text.index("## What gets recorded", i)
        text = text[:i] + SEE_SECTION3 + text[j:]
        lines = text.split("\n")
        lines = [SEE_ROW if "#3-on-the-kairos-site" in line else line for line in lines]
        text = "\n".join(lines)
    return text


def convert(text, rel_page):
    text = apply_section_fixes(rel_page, text)
    lines = text.split("\n")
    title, description = None, None
    i = 0
    while i < len(lines) and not lines[i].startswith("# "):
        i += 1
    if i < len(lines):
        title = lines[i][2:].strip()
        del lines[i]
        if i < len(lines) and lines[i] == "":
            del lines[i]
    # MkDocs admonitions (!!! note "Title") become Starlight asides (:::note[Title]).
    out, j = [], 0
    while j < len(lines):
        m = re.match(r'^!!! (\w+)(?: "([^"]*)")?\s*$', lines[j])
        if m:
            kind, label = m.group(1), m.group(2)
            out.append(f":::{kind}[{label}]" if label else f":::{kind}")
            j += 1
            while j < len(lines) and (lines[j].startswith("    ") or lines[j] == ""):
                if lines[j] == "" and not (j + 1 < len(lines) and lines[j + 1].startswith("    ")):
                    break
                out.append(lines[j][4:] if lines[j].startswith("    ") else "")
                j += 1
            out.append(":::")
            continue
        out.append(lines[j])
        j += 1
    text = "\n".join(out)
    # Links, including MkDocs attribute lists such as { .md-button }, each rewritten once.
    text = re.sub(r"\]\(([^)\s]+)\)(?:\{[^}]*\})?",
                  lambda m: "](" + rewrite_link(rel_page, m.group(1)) + ")", text)
    for line in text.split("\n"):
        s = line.strip()
        if s and not s.startswith(("<", "|", "-", "*", "#", "```", ":::", "!", ">")):
            description = re.sub(r"\*\*|`|\[([^\]]+)\]\([^)]*\)", lambda m: m.group(1) or "", s)
            description = re.sub(r"\s+", " ", description).strip()[:160]
            break
    fm = ["---", f'title: "{(title or rel_page).replace(chr(34), chr(39))}"']
    if description:
        fm.append(f'description: "{description.replace(chr(34), chr(39))}"')
    fm.append("---\n")
    return "\n".join(fm) + text


def badges_json():
    sys.path.insert(0, str(REPO))
    from kairos_progress import BADGES
    data = [{"id": b["id"], "name": b["name"], "about": b["about"], "earn": b["earn"],
             "image": f"/assets/badges/{b['id']}.svg"} for b in BADGES]
    return json.dumps(data, indent=2) + "\n"


def expected_pages():
    pages = {}
    for src in sorted(DOCS.rglob("*.md")):
        rel = src.relative_to(DOCS).as_posix()
        if rel.startswith(("stylesheets/", "assets/")) or rel in SKIP_SOURCE:
            continue
        pages[rel.lower()] = convert(src.read_text(encoding="utf-8"), rel)
    return pages


def main():
    check = "--check" in sys.argv
    pages = expected_pages()
    problems = []
    for name, content in pages.items():
        path = DEST / name
        if not path.exists() or path.read_text(encoding="utf-8") != content:
            problems.append(f"out of date: src/content/docs/{name}")
    existing = {p.relative_to(DEST).as_posix() for p in DEST.rglob("*.md*")}
    for name in sorted(existing - set(pages) - STARLIGHT_ONLY):
        problems.append(f"no longer generated from docs/: src/content/docs/{name}")
    badges_path = SITE / "src" / "data" / "badges.json"
    if not badges_path.exists() or badges_path.read_text(encoding="utf-8") != badges_json():
        problems.append("out of date: src/data/badges.json")

    if check:
        if problems:
            print("Starlight pages are out of step with docs/:")
            print("\n".join("  " + p for p in problems))
            print("Run: python3 site-starlight/scripts/sync_from_docs.py")
            return 1
        print(f"Starlight pages match docs/ ({len(pages)} pages).")
        return 0

    for name in existing - set(pages) - STARLIGHT_ONLY:
        (DEST / name).unlink()
    for name, content in pages.items():
        (DEST / name).parent.mkdir(parents=True, exist_ok=True)
        (DEST / name).write_text(content, encoding="utf-8")
    badges_path.write_text(badges_json(), encoding="utf-8")
    shutil.copytree(DOCS / "assets", SITE / "public" / "assets", dirs_exist_ok=True)
    shutil.copy(DOCS / "assets" / "logo.svg", SITE / "src" / "assets" / "logo.svg")
    print(f"Wrote {len(pages)} pages and badges.json from docs/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
