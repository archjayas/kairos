---
title: Build the site with Astro and Starlight
description: How this documentation site is built, file by file, and how to change it.
---

This site is built with [Astro](https://astro.build), a web framework that turns files
into a website, and [Starlight](https://starlight.astro.build), Astro's documentation
theme. This guide explains how the project fits together, so you can change a page,
add one, or restyle the site with confidence.

If you've used a static site generator before, such as MkDocs, most ideas carry over. The
[comparison](#how-this-differs-from-mkdocs) at the end lists the differences.

## Run it

```bash
cd site-starlight
npm install      # once: downloads the pinned packages
npm run dev      # preview at http://localhost:4321/kairos/starlight/
npm run build    # writes the finished site to dist/
npm run check-links   # run after build: fails on any broken link or anchor
```

## The project at a glance

```text
site-starlight/
  astro.config.mjs          site settings, the sidebar, and component overrides
  package.json              the exact versions of Astro and Starlight
  src/
    content.config.ts       tells Astro where the pages are
    content/docs/           every page, as Markdown (.md) or MDX (.mdx)
    components/             our own Astro components (Badges, QuickAccess)
    data/badges.json        the badge list the Badges component reads
    styles/kairos.css       the site's colors and small custom styles
    assets/logo.svg         the logo shown in the header
  public/assets/            files served as they are: badge images, the dashboard
  scripts/check_links.py    the link and anchor checker
```

Each folder has one job. Content is in `src/content/docs/`, configuration is in
`astro.config.mjs`, and anything that isn't a page is in `src/components/` or `src/data/`.

## How a file becomes a page

Astro turns each file in `src/content/docs/` into a page at a matching address:

| File | Address |
|---|---|
| `src/content/docs/quickstart.md` | `/kairos/starlight/quickstart/` |
| `src/content/docs/how-to/use-mcp.md` | `/kairos/starlight/how-to/use-mcp/` |
| `src/content/docs/index.mdx` | `/kairos/starlight/` (the home page) |

Addresses are lowercase. Astro lowercases file names when it makes addresses, so a file
called `PORTING.md` becomes `/porting/`. Links and sidebar entries must use the lowercase
form too. We hit this when the names were first converted, and the build failed until the
references matched.

Every page starts with frontmatter, a block between two `---` lines:

```markdown
---
title: Use Kairos over MCP
description: Use the Kairos tool from Claude Code or Claude Desktop.
---

The page body starts here.
```

`title` is required. Starlight shows it as the page heading and in the browser tab.
`description` appears in search results and link previews.

## Markdown and MDX

Starlight supports two kinds of page:

- **`.md` files** hold plain Markdown: headings, lists, tables, links, and code blocks.
- **`.mdx` files** are Markdown that can also use components. `index.mdx` and `progress.mdx`
  need this, because they use cards and our badge row.

Starlight has its own syntax for notes, such as `:::note` and `:::tip`. It doesn't read the
MkDocs `!!! note` form, so pages converted from MkDocs were rewritten to the Starlight form.

## The sidebar and the menu

`astro.config.mjs` defines the sidebar, the menu on the left of each page. Each group lists
pages by their lowercase slug:

```js
{ label: 'Evals', items: ['how-to/add-eval-cases', 'how-to/switch-models'] },
```

Starlight checks these slugs when it builds. A misspelled or mis-cased slug stops the
build with an error that names the slug, which makes it easy to fix. Adding a page to the
sidebar is a separate step from creating the page: a page that isn't in the sidebar still
builds, but readers can only reach it by link.

## The home page

The home page is `src/content/docs/index.mdx`. It uses Starlight's `splash` template,
which has no sidebar and leaves room for a large hero section at the top. The hero is set
in the frontmatter, and the rest is ordinary MDX:

```mdx
import { Card, CardGrid } from '@astrojs/starlight/components';

<CardGrid>
  <Card title="Kairos basics" icon="open-book">
    What Kairos is and how an agent works.

    - [Overview](./overview/)
  </Card>
</CardGrid>
```

`Card` and `CardGrid` come from Starlight. Each card can hold any Markdown, including
lists of links. The icon names come from a fixed set that Starlight provides.

## Our own components

Components are small reusable pieces written in Astro's `.astro` format. Kairos has two:

- **`QuickAccess.astro`** replaces Starlight's top banner, so the quick-access bar appears
  on every page. Replacing a built-in piece like this is called a *component override*. It's
  registered in `astro.config.mjs`:

  ```js
  components: { Banner: './src/components/QuickAccess.astro' },
  ```

- **`Badges.astro`** shows the five badges with a hover tooltip for each. It reads
  `src/data/badges.json`, so it never hard-codes the list.

An `.astro` file has two parts: a script between `---` lines that runs at build time, and
HTML with curly braces for values. Here is the part of `QuickAccess.astro` that builds the
links:

```astro
const links = [['Overview', 'overview/'], ['Quickstart', 'quickstart/']];
...
{links.map(([label, path]) => <a href={base + path}>{label}</a>)}
```

Because the script runs at build time, the page sent to the browser is plain HTML.
Starlight's own components work the same way.

## Why the base path matters

The site is served from `/kairos/starlight/`, not from the root of its domain. That path is set once,
in `astro.config.mjs`:

```js
base: '/kairos/starlight',
```

Any link or image that starts with `/` must include it, and the easy way is to read
`import.meta.env.BASE_URL`. Be careful with one detail: `BASE_URL` has **no trailing slash**,
so `BASE_URL + 'overview/'` produces `/kairosoverview/`. The fix, used in both components, is
to add the slash first:

```js
const base = import.meta.env.BASE_URL.replace(/\/$/, '') + '/';
```

This bug got past a first check, because the checker only looked at links that already had
the correct prefix. The checker now flags any absolute link outside the base path.

## Styles

`src/styles/kairos.css` is loaded on every page, through the `customCss` setting. Starlight
exposes its colors as CSS variables, so the brand color is one line:

```css
:root { --sl-color-accent: #4f46e5; }
```

Our own classes, such as `.kairos-badge`, sit beside those variables. Starlight's variables
also handle dark mode, so most styles don't need a separate dark version.

## Data from outside the site

`src/data/badges.json` is a copy of the badge definitions from the Python project
(`kairos_progress.py`). Astro can import JSON directly, which is how the badge component reads
it. The copy isn't generated automatically: if a badge's name, description or milestone
changes in the Python code, update `badges.json` to match.

## Checking your work

Run the link checker after every build:

```bash
npm run build && npm run check-links
```

It reads the built HTML in `dist/` and reports:
- any internal link to a page that doesn't exist
- any `#section` anchor that isn't on its target page
- any absolute link outside `/kairos/starlight/`

External links, to other websites, aren't checked. The build also fails on some mistakes
on its own, such as a sidebar slug that doesn't match a page.

## Versions are pinned

`package.json` names exact versions, such as `"astro": "7.4.12"`, with no `^` or `~`. Those
exact versions are also recorded in `package-lock.json`, so everyone who runs `npm install`
gets the same tools. To upgrade, change the version number, run `npm install`, then build and
check links before committing. Upgrading without checking can break the build or the layout
without any warning.

## How this differs from MkDocs

The MkDocs site on `main` does the same job with different tools:

| | MkDocs (Material) | Astro + Starlight |
|---|---|---|
| Configuration | `mkdocs.yml` | `astro.config.mjs` |
| Page syntax | Markdown, with extensions | Markdown and MDX (components) |
| Cards and layout | Attribute syntax in Markdown | Components (`Card`, `CardGrid`) |
| Custom components | Limited to templates and hooks | Any `.astro` component |
| Code and data | Python hooks | JavaScript and TypeScript, plus JSON data |
| Search | Built in | Built in (Pagefind) |
| Preview | `mkdocs serve` | `npm run dev` |
| Output | A folder of HTML (`site/`) | A folder of HTML (`dist/`) |
| Requires | Python | Node.js |

Both produce static sites, so the published result is just files. The difference is in
how you extend them: Starlight pages can contain components, and the components are written
in the same language as the rest of the web stack.
