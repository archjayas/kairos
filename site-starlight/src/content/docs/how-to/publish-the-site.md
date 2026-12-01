---
title: Publish the site
description: How this Starlight site is published next to the MkDocs site, and how to build it locally.
---

This Starlight site is published at `/kairos/starlight/`, next to the MkDocs site at
`/kairos/`. Both are built and published together by a GitHub Actions workflow whenever
`main` changes.

## How publishing works

The workflow `.github/workflows/deploy-sites.yml` runs these steps:

1. Checks that the pages in this site still match the MkDocs `docs/` folder.
2. Builds the MkDocs site with `mkdocs build --strict`.
3. Builds this site with `npm run build`, using the base address `/kairos/starlight`.
4. Combines both into one folder, and publishes it to the `gh-pages` branch.

You don't need to publish manually. Merging into `main` is enough.

## Build it locally

From the `site-starlight` folder:

```bash
npm install          # once
npm run build        # writes dist/
npm run check-links  # checks every internal link and #section
```

To build both sites exactly as the workflow does, run `bash scripts/publish_sites.sh` from
the repository root. It writes the result to `_site-preview/` without publishing anything.

## Keep the pages in step

Most pages here are generated from the MkDocs `docs/` folder, so edit them there. After a
change, run the sync script from the repository root:

```bash
python3 site-starlight/scripts/sync_from_docs.py
```

The workflow runs the same script in check mode and fails if the pages are out of step.

Three pages exist only in this site: the home page, the progress page, and the guide to
Astro. The sync script leaves them alone.

## Host it somewhere else

This site is built for `/kairos/starlight/`. To host it at another address, change `site`
and `base` in `astro.config.mjs`, then build again.

## Related

- [Build with Astro and Starlight](../build-with-astro/)
- [The MkDocs version of this page](https://archjayas.github.io/kairos/how-to/publish-the-site/)
