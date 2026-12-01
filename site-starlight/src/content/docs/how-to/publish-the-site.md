---
title: Publish the site
description: Preview, build, and publish the Kairos documentation site.
---

The Kairos website is built with [Astro](https://astro.build) and
[Starlight](https://starlight.astro.build). Its source is the `site-starlight/` folder,
and the pages are in `site-starlight/src/content/docs/`.

## 1. Install

You need Node.js (a current LTS version). From the `site-starlight` folder:

```bash
npm install
```

The exact versions are pinned in `package.json`, so everyone builds the same site.

## 2. Preview

```bash
npm run dev
```

Open [http://localhost:4321/kairos/](http://localhost:4321/kairos/). The page reloads as you
edit.

## 3. Build and check

```bash
npm run build
npm run check-links
```

The build writes the finished site to `dist/`. The link check fails if any internal link or
`#section` anchor points nowhere, so a broken link never goes unnoticed.

## 4. Publish

Upload the `dist/` folder to any static host, such as Netlify, Vercel, or Cloudflare Pages.
The site is served from `/kairos/`, which matches the address in `astro.config.mjs`. If you
host it at a different address, change `site` and `base` there.

Publishing to GitHub Pages automatically (with a GitHub Actions workflow) isn't set up yet.
It needs a workflow file and a decision about which branch Pages serves from.

## Add a page

1. Create a Markdown file in `src/content/docs/`, starting with a `title` and a `description`
   in its frontmatter.
2. Add it to the `sidebar` list in `astro.config.mjs`, so it appears in the menu.
3. To show it on the home page, add a link to the matching card in `src/content/docs/index.mdx`.

## Keeping the docs in step

The pages in `src/content/docs/` are a copy of the Markdown in the repository's `docs/`
folder, converted for Starlight. Until the older MkDocs site is retired, a change to a page
needs making in both places.
