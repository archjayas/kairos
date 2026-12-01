# Contributing to Kairos

Thanks for helping make Kairos clearer. This guide walks you through a documentation change
from start to finish. You don't need to know how the websites are built to follow it.

## Start here: three facts

1. **Kairos has two websites.** They have the same content, built with two different tools:
   - **The MkDocs site:** https://archjayas.github.io/kairos/
   - **The Starlight site:** https://archjayas.github.io/kairos/starlight/ (it has a guide to
     how it's built, at `/how-to/build-with-astro/`)
2. **You make documentation changes in one place:** the `docs/` folder. A script then updates
   the Starlight copy for you.
3. **Publishing is automatic.** When a change is merged into `main`, both sites update. You
   don't upload anything yourself.

## Words used in this guide

- **Repository:** the Kairos project folder, stored on GitHub.
- **Branch:** a separate copy of the project where you make your change. `main` is the one that
  is published.
- **Commit:** a saved set of changes, with a short message describing it.
- **Pull request:** a request to add your branch's changes to `main`. Others can look at it
  before it's added.
- **Merge:** adding a pull request's changes to `main`. Merging publishes the change.
- **Sync script:** a program that copies pages from `docs/` into the Starlight site.

## Make a documentation change, step by step

Run these commands in a terminal, from the `kairos` folder.

**1. Get the latest version and make a branch for your change**

```bash
git switch main
git pull
git switch -c my-change
```

Use any short name for `my-change`, such as `fix-quickstart-typo`.

**2. Edit a page in `docs/`**

Open the file in your editor. For example, `docs/quickstart.md`. Edit only the `docs/` copy.

**3. Update the Starlight copy**

```bash
python3 site-starlight/scripts/sync_from_docs.py
```

It prints `Wrote 20 pages`, which means it worked.

**4. Look at your change**

- For the MkDocs site, run `mkdocs serve` and open http://127.0.0.1:8000.
- For the Starlight site, run `cd site-starlight` then `npm run dev`, and open
  http://localhost:4321/kairos/starlight/. Go back to the `kairos` folder when you're done.

Stop either preview with **Ctrl+C**.

**5. Run the checks** (see [Checks before you open a pull request](#checks-before-you-open-a-pull-request))

**6. Save your change**

```bash
git add -A
git commit -m "Fix the typo in the quickstart"
```

**7. Share it**

```bash
git push -u origin my-change
```

Then open a pull request on GitHub. The push command prints a link you can click.

**8. Wait for it to be merged**

A maintainer reviews the pull request and merges it. After the merge, both sites update
automatically. It can take a few minutes before the change appears.

**Not comfortable with the command line?** You can still help. Open an issue on GitHub
describing what's wrong or missing, and what the page should say.

## Which files to edit

| File or folder | What it is | Edit it? |
|---|---|---|
| `docs/` | The documentation, written once for both sites | **Yes. This is where documentation changes go** |
| `site-starlight/src/content/docs/` | The Starlight copy of the pages, made by the sync script | Only the four Starlight-only pages: `index.mdx`, `progress.mdx`, `how-to/publish-the-site.md`, `how-to/build-with-astro.md`. Leave the rest alone |
| `site-starlight/src/data/badges.json` | The badge list, made by the sync script | No. The sync script updates it |
| `mkdocs.yml` | The menu and settings for the MkDocs site | Yes, if you're adding or moving a page |
| `site-starlight/astro.config.mjs` | The menu and settings for the Starlight site | Yes, if you're adding or moving a page |

**Adding a new page?** Create it in `docs/`, add it to the menu in `mkdocs.yml`, and add it to
the menu in `site-starlight/astro.config.mjs` as well. Then run the sync script.

## Publishing

- **You don't publish by hand.** Merging into `main` runs the publishing step automatically.
- **Never run `mkdocs gh-deploy`.** This command publishes only the MkDocs site, and it removes
  the Starlight site until the next publish. If you've run it by mistake, see
  [I ran `mkdocs gh-deploy` by mistake](#i-ran-mkdocs-gh-deploy-by-mistake).
- **Want to see exactly what the publishing step builds?** Run `bash scripts/publish_sites.sh`
  from the `kairos` folder. It builds both sites into a folder called `_site-preview/` and
  publishes nothing.

## Checks before you open a pull request

Run these from the `kairos` folder. Each one should finish without an error.

```bash
python3 site-starlight/scripts/sync_from_docs.py --check   # both copies of the pages match
NO_MKDOCS_2_WARNING=1 mkdocs build --strict                # the MkDocs site builds, no broken links
cd site-starlight && npm run build && npm run check-links  # the Starlight site builds, no broken links
```

If one fails, the Troubleshooting section below explains the usual causes.

## Never commit secrets or personal data

Don't commit `credentials.json`, `token.json`, `.env`, or any API key. Your progress file
(`.kairos/`), local results (`evals/results/`), and built sites are git-ignored, so Git won't
pick them up by default. Keep it that way.

## Troubleshooting

### `mkdocs: command not found`

The MkDocs tools aren't on your path. Activate your virtual environment, then install the site tools:

```bash
source .venv/bin/activate        # or the environment you use for this project
pip install -r requirements-docs.txt
```

### "Starlight pages are out of step with docs/"

You changed a page in `docs/` but didn't run the sync script. Run it, then add its changes to
your commit:

```bash
python3 site-starlight/scripts/sync_from_docs.py
git add -A
git commit --amend --no-edit
```

### `npm: command not found`, or `npm ci` / `npm run build` fails

Install a current LTS version of Node.js from nodejs.org. Then, from the `site-starlight` folder:

```bash
rm -rf node_modules
npm ci
```

`npm ci` installs exactly the versions the published site uses. Use it instead of `npm install`.

### `check-links` reports a broken link or `#section`

- **The page exists but the address is wrong.** Starlight addresses are lowercase and end with a
  slash. Write `../overview/`, not `../Overview.md`.
- **A link is missing the site's base address.** Links on the Starlight site start with
  `/kairos/starlight/`. Relative links such as `./quickstart/` avoid the problem.
- **The `#section` doesn't exist.** Starlight makes an anchor from the heading text, so `## Start here`
  becomes `#start-here`. Check the spelling in the target page.

### `mkdocs build --strict` fails on a link

The output names the file and the line. Links between `docs/` pages use the file name ending in
`.md`, such as `../how-to/use-mcp.md`.

### The publish fails with "Author identity unknown"

This has been fixed: the publishing step commits as GitHub's bot account. If it comes back, the
`git commit` line in `scripts/publish_sites.sh` needs its `-c user.name` and `-c user.email`
options restored.

### The publish fails with a permissions error

The workflow must be allowed to write to the repository. The line `permissions: contents: write`
at the top of `.github/workflows/deploy-sites.yml` grants that. Don't remove it.

### The `starlight/` address shows "404 Not Found" right after a publish

GitHub takes a few minutes to rebuild the site after a publish. Wait, then reload. If it still
fails, check the Actions tab on GitHub to confirm the publish succeeded.

### I ran `mkdocs gh-deploy` by mistake

It replaced the published site with the MkDocs version alone, so the Starlight site is gone until the
next publish. To restore both: on GitHub, open the **Actions** tab, choose **Deploy sites**, then
**Run workflow**, on `main`.

### My change doesn't show on the Starlight site when I preview it

Run the sync script, then restart `npm run dev` if it was already running.

### The badges on the Starlight site are out of date

The badge list comes from `kairos_progress.py`. Run the sync script after changing a badge.
