#!/usr/bin/env bash
# Build the MkDocs site and the Starlight site, combine them, and publish to gh-pages.
#
#   bash scripts/publish_sites.sh             build only; output in ./_site-preview
#   bash scripts/publish_sites.sh --publish   build, then push to the gh-pages branch
#
# Layout on GitHub Pages:
#   /kairos/            MkDocs site (docs/)
#   /kairos/starlight/  Starlight site (site-starlight/)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$(mktemp -d)/site"
PUBLISH=false
[[ "${1:-}" == "--publish" ]] && PUBLISH=true

echo "==> Checking the Starlight pages match docs/"
python3 "$ROOT/site-starlight/scripts/sync_from_docs.py" --check

echo "==> Building the MkDocs site"
(cd "$ROOT" && mkdocs build --strict --site-dir "$OUT")

echo "==> Building the Starlight site"
(cd "$ROOT/site-starlight" && npm ci && npm run build && python3 scripts/check_links.py)
mkdir -p "$OUT/starlight"
cp -R "$ROOT/site-starlight/dist/." "$OUT/starlight/"

# GitHub Pages runs Jekyll unless told not to, and Jekyll skips folders that start with
# an underscore, which would hide Astro's _astro/ folder.
touch "$OUT/.nojekyll"

if ! $PUBLISH; then
  rm -rf "$ROOT/_site-preview" && cp -R "$OUT" "$ROOT/_site-preview"
  echo "Built into _site-preview/. To look at it:"
  echo "  cd _site-preview && python3 -m http.server 8000"
  echo "  then open http://localhost:8000/ (MkDocs) and http://localhost:8000/starlight/ (Starlight)"
  exit 0
fi

echo "==> Publishing to gh-pages"
git -C "$ROOT" fetch --quiet origin gh-pages
WORK="$(mktemp -d)/gh-pages"
git -C "$ROOT" worktree add --quiet -B gh-pages-publish "$WORK" origin/gh-pages
# Replace the published files with the freshly built site. Both sites are in $OUT,
# so nothing is lost.
find "$WORK" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
cp -R "$OUT"/. "$WORK"/
git -C "$WORK" add -A
if git -C "$WORK" diff --cached --quiet; then
  echo "Nothing changed; gh-pages is already up to date."
else
  # The publish commit is made by the bot identity, so it works on CI runners with no
  # git identity configured.
  git -C "$WORK" -c user.name="github-actions[bot]" \
    -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
    commit --quiet -m "Publish sites from $(git -C "$ROOT" rev-parse --short HEAD)"
  git -C "$WORK" push --quiet origin gh-pages-publish:gh-pages
  echo "Published."
fi
git -C "$ROOT" worktree remove --force "$WORK"
git -C "$ROOT" branch -D gh-pages-publish >/dev/null
