---
name: github-preview
description: Preview pull requests and READMEs the way GitHub shows them, as one self-contained HTML page with an editor. Use when a PR description (or several) or a README, with or without release notes, is being drafted for someone to read or edit before it's posted. Renders GitHub's own Markdown stylesheet and GFM (marked); PR pages list the commits and files changed from a local git range; every text has an Edit button that renders as you type and saves in the browser.
---

# GitHub preview

Pages that show text the way GitHub will, each with an **Edit** button: changes render as they're typed and save in
the browser's localStorage, and "Back to the agent's text" undoes them. Nothing is posted anywhere. Two kinds:

- **A pull request** (`scripts/make_pr_preview.py`): the title, "wants to merge N commits into X from Y", the
  description, and the commits and files changed. Several PRs can share one page.
- **A README** (`scripts/make_readme_preview.py`): the README as a repository's page shows it, its local pictures
  included, with an optional release-notes section (a tag and the files offered), a light/dark toggle and a notes box
  for the reader.

Both need Python 3 with the `markdown` module (`pip install markdown`). The pages are single HTML files you can open
from disk or serve anywhere.

## A pull request

```sh
python3 skills/github-preview/scripts/make_pr_preview.py \
  --repo path/to/repo --out pr-preview.html \
  --heading "The pull request for owner/repo" --key myproject-pr \
  "pr-text.md,BRANCH,BASE,owner:main,you:branch-name"
```

Each PR is `TEXT.md,BRANCH,BASE[,INTO[,FROM]]` (commas, as the labels have colons): the text's first line is
`# Title`, the rest the description in GitHub Markdown. The commits and files listed are `BASE..BRANCH` in `--repo`;
`INTO` and `FROM` are only the labels shown. Binary files count as 0 lines. Keep `--key` the same when rebuilding a
page, so edits made in the browser stay with it.

## A README

```sh
python3 skills/github-preview/scripts/make_readme_preview.py \
  --readme path/to/README.md --out readme-preview.html --title "My project's README" \
  [--release release-notes.md --tag v1.0 --asset dist/file.zip ...]
```

The README's local pictures are copied into a folder beside the page, named after it. Links to the repository's own
files become inert until it's on GitHub, with a tooltip saying where they'll go.

## Edits

Edits live in the browser that made them. Tell the reader to paste their text back to you when they're done, or
copy it from the page's editor yourself if you can drive that browser.

- `--agent NAME` puts your name in the page ("Back to NAME's text", "Notes for NAME"); the default is "the agent".
- `--synced` is for pages served by something that mirrors localStorage to the server, so you can read the edits
  there; the page then says they're saved for you. Keys: `<key>-<pr>-title` and `<key>-<pr>-body` on PR pages (`<pr>`
  is the text file's name without `.md`), and `<key>:readme:<hash>`, `<key>:release:<hash>` and `<key>:notes` on
  README pages (the hash is of the text the page was built from, so a rebuilt draft isn't hidden by old edits).

## Notes

- Vendored, so nothing is downloaded: `vendor/github-markdown.css` (github-markdown-css 5.5.1) and
  `vendor/marked.min.js` (marked 12.0.2). Text renders with marked at load, as GitHub would; Python-Markdown is only
  the fallback with scripting off. See `credits.md`.
