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
