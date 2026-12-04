---
name: github-preview
description: Preview drafts the way GitHub shows them, as one self-contained HTML page with an editor. Use when text bound for GitHub is being drafted for someone to read or edit before it's posted: a README, release notes, one or more pull requests, in any mix on one page. Renders GitHub's own Markdown stylesheet and GFM (marked); PRs list the commits and files changed from a local git range; every text has an Edit button that renders as you type and saves in the browser.
---

# GitHub preview

One page that shows drafts the way GitHub will, with any mix of parts, in the order they're given:

- **A README**, as a repository's page shows it, its local pictures included.
- **Release notes**, with their tag and the files offered.
- **Pull requests**, one or several: the title, "wants to merge N commits into X from Y", the description, and the
  commits and files changed.

Every text has an **Edit** button: changes render as they're typed (a PR's title too), save in the browser's
localStorage, and "Back to the agent's text" undoes them. A single draft is shown alone, as GitHub shows it, in the
device's light or dark mode; with several, a bar at the top moves between them and switches light and dark. A notes
box for the reader comes with it (`--no-notes` leaves it out). Nothing is posted anywhere. The page is one HTML file
(plus a folder for the README's pictures) that opens from disk or from any server.

## Make one

Python 3 with the `markdown` module (`pip install markdown`):

```sh
python3 skills/github-preview/scripts/make_preview.py --out preview.html --title "What's being drafted" \
  [--readme path/to/README.md] \
  [--release release-notes.md --tag v1.0 --asset dist/file.zip ...] \
  [--repo path/to/repo --pr "pr-text.md,BRANCH,BASE,owner:main,you:branch-name" ...]
```

- Give any of `--readme`, `--release`, `--pr` (at least one); sections appear in the order their options come.
- Each `--pr` is `TEXT.md,BRANCH,BASE[,INTO[,FROM]]` (commas, as the labels have colons). The text's first line is
  `# Title`, the rest the description in GitHub Markdown. Commits and files are `BASE..BRANCH` in `--repo`; `INTO`
  and `FROM` are only the labels shown. Binary files count as 0 lines.
- The README's local pictures are copied into a folder beside the page, named after it. Links to the repository's own
  files become inert until it's on GitHub, with a tooltip saying where they'll go.

## Edits

Edits live in the browser that made them. Tell the reader to paste their text back to you when they're done, or
copy it from the page's editor yourself if you can drive that browser.

- `--agent NAME` puts your name in the page ("Back to NAME's text", "Notes for NAME"); the default is "the agent".
- `--synced [URL]` is for pages served by something that mirrors localStorage to the server, so you can read the
  edits there. Each save then asks URL (default `/shelf-sync`; a GET answering `{"data": {key: value}}`) whether it
  arrived, and the status line and the Edited badge say "on the shelf" or "only on this device", with the reason. They're under `<key>:` (`--key`, default the page's name) plus
  `readme:<hash>`, `release:<hash>`, `pr-<name>:<hash>`, `pr-<name>-title:<hash>` and `notes`, where `<name>` is the
  PR's text file name and `<hash>` that of the text the page was built from (so a rebuilt draft isn't hidden by old
  edits).

## Notes

- Vendored, so nothing is downloaded: `vendor/github-markdown.css` (github-markdown-css 5.5.1) and
  `vendor/marked.min.js` (marked 12.0.2). Text renders with marked at load, as GitHub would; Python-Markdown is only
  the fallback with scripting off. See `credits.md`.
