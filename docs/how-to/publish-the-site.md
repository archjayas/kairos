# Publish the site

Kairos has two documentation sites, and both are published together:

| Site | Address | Built from |
|---|---|---|
| MkDocs (this site) | https://archjayas.github.io/kairos/ | `docs/` and `mkdocs.yml` |
| Starlight | https://archjayas.github.io/kairos/starlight/ | `site-starlight/` |

The [Starlight site](build-the-starlight-site.md) is the same content built with Astro and
Starlight, plus a guide to how it's made.

## How publishing works

Publishing is automatic. When a change is merged into `main`, the workflow
`.github/workflows/deploy-sites.yml`:

1. checks that the Starlight pages match `docs/` (see [Build the Starlight site](build-the-starlight-site.md)),
2. builds this MkDocs site with `mkdocs build --strict`,
3. builds the Starlight site at its `/kairos/starlight/` address,
4. combines both into one folder and publishes it to the `gh-pages` branch.

You don't need to run anything yourself. To build the same output locally, without
publishing, run `bash scripts/publish_sites.sh`.

**Don't run `mkdocs gh-deploy`.** It replaces the whole `gh-pages` branch with the MkDocs
site alone, which would remove the Starlight site until the next workflow run.

## Preview this site locally

```bash
pip install -r requirements-docs.txt
mkdocs serve
```

Then open http://127.0.0.1:8000.

## How the site is organized

| Part | Where it comes from |
|---|---|
| **The menu across the top** | The top-level entries under `nav:` in `mkdocs.yml`. Each one is a tab. Keep the labels short so the row fits |
| **The sidebar** | The pages inside the current tab |
| **Breadcrumbs** above each title | Built automatically from `nav:` (for example *Home › Extend*) |
| **The quick-access bar** on every page | The links in `overrides/main.html`. Edit that list to change them |
| **The home page** | `docs/index.md`: the banner and the grouped cards |
| **Badges on the home page** | `mkdocs_hooks.py` fills in the `<!-- KAIROS_BADGES -->` marker. With `mkdocs serve`, it shows your own badges; in the published site, all five as a preview, so personal progress is never published |

## Add a page

1. Create the Markdown file in `docs/` (or `docs/how-to/`).
2. Add it under the right tab in `nav:` in `mkdocs.yml`, so it appears in the menu.
3. To show it on the home page, add a link to the right card in `docs/index.md`.
4. If it should appear in the Starlight site too, it's picked up automatically by the
   sync script. Run `python3 site-starlight/scripts/sync_from_docs.py` and commit the result.
5. Add a line to the [release notes](../release-notes.md).

## A note on the site tool's future

Material for MkDocs reaches end of life on May 5, 2027, and prints a notice saying so
when you build. Its maintained successor, [Zensical](https://zensical.org), reads the same
`mkdocs.yml`, so the MkDocs site can move over without rewriting any pages. To hide the
notice, set `NO_MKDOCS_2_WARNING=1`.

## Related

- [Build the Starlight site](build-the-starlight-site.md)
- [Release notes](../release-notes.md)
