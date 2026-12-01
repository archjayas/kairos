# Build the Starlight site

Kairos has a second documentation site, built with [Astro](https://astro.build) and
[Starlight](https://starlight.astro.build). It has the same content as this site, plus a
guide to how the Starlight site is built. Both are published on every change.

- **Live:** https://archjayas.github.io/kairos/starlight/
- **Guide to Astro and Starlight:** https://archjayas.github.io/kairos/starlight/how-to/build-with-astro/

## What you need

- **Node.js**, a current LTS version, from [nodejs.org](https://nodejs.org)
- **git**, to download the code

Python isn't needed for the Starlight site itself, only for the sync script below.

## Preview it on your computer

```bash
cd site-starlight
npm install         # once: downloads the pinned packages
npm run dev         # then open http://localhost:4321/kairos/starlight/
```

Keep the terminal open while you browse. The page reloads as you edit.

## Build it

```bash
cd site-starlight
npm run build           # writes the finished site to dist/
npm run check-links     # fails if any internal link or #section is broken
```

To build both sites exactly as the publishing workflow does, run
`bash scripts/publish_sites.sh` from the repository root. It writes the result to
`_site-preview/` and doesn't publish anything.

## Publish it

You don't need to. Merging into `main` runs the workflow, which builds and publishes this
site and the Starlight site together. See [Publish the site](publish-the-site.md).

## Keep it in step with the MkDocs docs

The Starlight pages are generated from `docs/`, so write new content there. After any change
to `docs/`, run:

```bash
python3 site-starlight/scripts/sync_from_docs.py
```

Then commit the updated files in `site-starlight/src/content/docs/`. The publishing workflow
runs the same script in check mode, and fails if the two are out of step, so the sites can't
quietly drift apart.

Three pages exist only in the Starlight site (the home page, the progress page, and the guide
to Astro). The sync script leaves them alone.
