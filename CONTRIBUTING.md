# Contributing to Kairos

Thanks for helping. This page covers the rules that keep the two documentation sites and
their publishing in step.

## Where things live

| Location | What it is | Edit it? |
|---|---|---|
| `docs/` | The source for the documentation, shared by both websites | **Yes. This is where documentation changes go** |
| `site-starlight/src/content/docs/` | The Starlight site's pages, generated from `docs/` | Only the four Starlight-only pages: `index.mdx`, `progress.mdx`, `how-to/publish-the-site.md`, `how-to/build-with-astro.md` |
| `site-starlight/src/data/badges.json` | The badge list, generated from `kairos_progress.py` | No. The sync script regenerates it |
| `mkdocs.yml` | The MkDocs site's menu and settings | Yes |
| `site-starlight/astro.config.mjs` | The Starlight site's sidebar and settings | Yes |

## Editing the documentation

1. Edit the page in `docs/`.
2. Regenerate the Starlight pages:
   ```bash
   python3 site-starlight/scripts/sync_from_docs.py
   ```
3. Preview the change. For the MkDocs site, run `mkdocs serve`, then open http://127.0.0.1:8000.
   For the Starlight site, run `cd site-starlight && npm run dev`, then open
   http://localhost:4321/kairos/starlight/.
4. Commit the `docs/` change and the regenerated `site-starlight/` files together.

## Publishing

- **Publishing is automatic.** Merging into `main` runs `.github/workflows/deploy-sites.yml`,
  which builds both sites and publishes them to GitHub Pages.
- **Don't run `mkdocs gh-deploy`.** It replaces the `gh-pages` branch with the MkDocs site alone,
  which deletes the Starlight site until the next publish.
- **The publish checks for drift.** If you edited `docs/` without running the sync script, the
  publish fails with `Starlight pages are out of step with docs/`. Run the sync script, commit the
  result, and push again.
- **To see exactly what the workflow builds,** run `bash scripts/publish_sites.sh` from the
  repository root. It writes the result to `_site-preview/` and publishes nothing.

## Checks before opening a pull request

```bash
python3 site-starlight/scripts/sync_from_docs.py --check   # Starlight pages match docs/
NO_MKDOCS_2_WARNING=1 mkdocs build --strict                # MkDocs site builds with no broken links
cd site-starlight && npm run build && npm run check-links  # Starlight site builds, links resolve
```

## Never commit secrets or personal data

Don't commit `credentials.json`, `token.json`, `.env`, or any API key. Your progress file
(`.kairos/`), local results (`evals/results/`), and built sites are git-ignored; keep them that way.

## Troubleshooting

### `mkdocs: command not found`

The MkDocs tools aren't on your path. Activate your virtual environment, then install the
site tools:

```bash
source .venv/bin/activate        # or the environment you use for this project
pip install -r requirements-docs.txt
```

### `Starlight pages are out of step with docs/`

You changed a page in `docs/` but didn't regenerate the Starlight copy. Run:

```bash
python3 site-starlight/scripts/sync_from_docs.py
```

Then commit the updated files in `site-starlight/src/content/docs/`. Don't edit those files
directly, except the four Starlight-only pages listed above.

### `npm: command not found`, or `npm ci` / `npm run build` fails

Install a current LTS version of Node.js from nodejs.org, then:

```bash
cd site-starlight
rm -rf node_modules
npm ci
```

`npm ci` installs exactly the versions in `package-lock.json`. Use it instead of `npm install`
when you want an exact match with the published site.

### `check-links` reports a broken link or `#section`

- **The page exists but the address is wrong.** Starlight addresses are lowercase, and they end
  with a slash. Use `../overview/`, not `../Overview.md`. Pages named in uppercase, such as
  `PORTING`, have lowercase addresses (`/porting/`).
- **An absolute address is missing the base path.** Links on the Starlight site must start
  with `/kairos/starlight/`. Use relative links such as `./quickstart/`, or build the address
  from `import.meta.env.BASE_URL`, as the components do.
- **The `#section` is missing.** Check the heading in the target page. Starlight makes an
  anchor from the heading text: `## Start here` becomes `#start-here`.

### `mkdocs build --strict` fails on a link

MkDocs treats a broken link as an error. Check the file and line named in the output. Links
between `docs/` pages use the file name with `.md`, such as `../how-to/use-mcp.md`.

### The publish fails with `Author identity unknown`

This was fixed by making the publish commit use GitHub's bot identity. If you see it again, the
publish script has been changed back; restore the `-c user.name` and `-c user.email` options on
the `git commit` line in `scripts/publish_sites.sh`.

### The publish fails with a permissions error

The workflow needs permission to write to the repository. It asks for this at the top of
`.github/workflows/deploy-sites.yml` (`permissions: contents: write`). Don't remove that line.

### The `starlight/` address shows 404 right after a publish

GitHub Pages rebuilds a few minutes after the `gh-pages` branch changes. Wait, then reload. If it
still fails, check that the publish run succeeded (Actions tab), and that `gh-pages` has a
`starlight/` folder and a `.nojekyll` file.

### I ran `mkdocs gh-deploy` by mistake

That replaced `gh-pages` with the MkDocs site alone, so the Starlight site is gone until the next
publish. Recover it by running the **Deploy sites** workflow from the Actions tab (**Run workflow**,
on `main`). That rebuilds and publishes both sites.

### My change doesn't appear on the Starlight site locally

Run the sync script (see above), then restart `npm run dev` if it was already running.

### The badges on the Starlight site are out of date

The badge list comes from `kairos_progress.py`. The sync script regenerates it, so run the sync
script after changing a badge. The workflow's drift check catches it if you don't.
