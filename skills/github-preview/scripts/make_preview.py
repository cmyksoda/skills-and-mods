#!/usr/bin/env python3
"""make_preview.py: drafts as GitHub shows them, editable, on one page: any mix of a README, release notes and pull
requests, in the order given.

    make_preview.py --out PAGE.html [--title TEXT] [--agent NAME] [--synced [URL]] [--key NAME] [--no-notes]
                    [--readme README.md] [--release NOTES.md [--tag v1.0] [--asset FILE ...]]
                    [--repo REPO --pr TEXT.md,BRANCH,BASE[,INTO[,FROM]] ...]

A PR's text starts with "# Title"; its commits and files are BASE..BRANCH in --repo, and INTO and FROM are the labels
shown ("owner:main", "you:branch"). The README's local pictures are copied into a folder beside the page, named after
it, and links to the repository's own files become inert. Edits save in the browser's localStorage under --key;
--synced [URL] says the page is served by a server that keeps that storage, so the agent can read the edits there;
the page then reads URL (default /shelf-sync, JSON {"data": {key: value}}) to say whether each save arrived."""
import argparse, hashlib, html, json, os, re, shutil, subprocess, sys
from pathlib import Path
import markdown

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True, type=Path)
ap.add_argument("--title", default="GitHub preview")
ap.add_argument("--readme", type=Path)
ap.add_argument("--release", type=Path)
ap.add_argument("--tag", default="Release")
ap.add_argument("--asset", type=Path, action="append", default=[])
ap.add_argument("--repo")
ap.add_argument("--pr", action="append", default=[])
ap.add_argument("--agent", default="the agent")
ap.add_argument("--synced", nargs="?", const="/shelf-sync", default=None, metavar="URL")
ap.add_argument("--key")
ap.add_argument("--no-notes", action="store_true")
args = ap.parse_args()
if not (args.readme or args.release or args.pr):
    ap.error("give at least one of --readme, --release, --pr")
if args.pr and not args.repo:
    ap.error("--pr needs --repo")
NAME = args.out.stem
KEY = (args.key or NAME) + ":"
e = html.escape
agent = e(args.agent)
version = lambda text: hashlib.sha1(text.encode()).hexdigest()[:8]  # (edits are keyed by the text they started from)

VENDOR = HERE.parent / "vendor"
css = (VENDOR / "github-markdown.css").read_text()
css = css.replace('@media (prefers-color-scheme: dark) {\n  .markdown-body,\n  [data-theme="dark"] {', '[data-gh="dark"] {\n  .markdown-body {')
css = css.replace('@media (prefers-color-scheme: light) {\n  .markdown-body,\n  [data-theme="light"] {', '[data-gh="light"] {\n  .markdown-body {')
assert css.count("[data-gh=") == 2, "stylesheet layout changed"

readme_md = args.readme.read_text() if args.readme else None
pics = sorted({p for p in re.findall(r'(?:!\[[^\]]*\]\(|<img[^>]*\ssrc=")([^)"\s]+)', readme_md or "") if not re.match(r"[a-z]+:|/|#", p)})
assets = args.out.parent / NAME
if pics:
    assets.mkdir(exist_ok=True)
    for p in pics:
        shutil.copyfile(args.readme.parent / p, assets / Path(p).name)
    keep = {Path(p).name for p in pics}
    for stale in assets.iterdir():
        if stale.name not in keep:
            stale.unlink()

def md(text):
    out = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    for p in pics:
        out = out.replace(f'src="{p}"', f'src="{NAME}/{Path(p).name}"')
    return out

def git(*a): return subprocess.run(["git", "-C", args.repo, *a], capture_output=True, text=True, check=True).stdout

README_SECTION = """  <section id="readme" aria-labelledby="readme-label">
    <h2 id="readme-label">README.md, as GitHub shows it</h2>
    <div class="box">
      <div class="box-head">README
        <span class="edited" id="readme-edited" hidden>Edited</span>
        <span class="tools" data-js-only hidden>
          <button type="button" class="btn" id="readme-reset" hidden>Back to __AGENT__'s text</button>
          <button type="button" class="btn" id="readme-edit" aria-expanded="false" aria-controls="readme-editor">Edit</button>
        </span>
      </div>
      <div class="editor" id="readme-editor" hidden>
        <label for="readme-text">README.md in Markdown</label>
        <textarea id="readme-text" spellcheck="true"></textarea>
        <span class="status" id="readme-status" role="status" aria-live="polite"></span>
      </div>
      <article class="markdown-body" id="readme-body" aria-label="README">__FALLBACK__</article>
    </div>
  </section>
"""

RELEASE_SECTION = """  <section id="release" aria-labelledby="release-label">
    <h2 id="release-label">Release notes, as GitHub shows them</h2>
    <div class="box">
      <div class="box-head">__TAG__
        <span class="edited" id="release-edited" hidden>Edited</span>
        <span class="tools" data-js-only hidden>
          <button type="button" class="btn" id="release-reset" hidden>Back to __AGENT__'s text</button>
          <button type="button" class="btn" id="release-edit" aria-expanded="false" aria-controls="release-editor">Edit</button>
        </span>
      </div>
      <div class="editor" id="release-editor" hidden>
        <label for="release-text">Release notes in Markdown</label>
        <textarea id="release-text" spellcheck="true"></textarea>
        <span class="status" id="release-status" role="status" aria-live="polite"></span>
      </div>
      <article class="markdown-body" id="release-body" aria-label="Release notes">__RELEASE__</article>
      <div class="files">
        <h3>Assets</h3>
        <ul>__FILES__</ul>
      </div>
    </div>
  </section>
"""

PR_SECTION = """  <section id="pr-__SLUG__" aria-labelledby="pr-__SLUG__-label">
    <h2 id="pr-__SLUG__-label">Pull request, as GitHub shows it</h2>
    <div class="box">
      <div class="pr-top">
        <h3 class="pr-title" id="pr-__SLUG__-title">__PRTITLE__</h3>
        <p class="pr-meta"><span class="state">Preview</span> <strong>__WHO__</strong> wants to merge __N__ __COMMITS__ into <code>__INTO__</code> from <code>__FROM__</code></p>
      </div>
      <div class="box-head">Description
        <span class="edited" id="pr-__SLUG__-edited" hidden>Edited</span>
        <span class="tools" data-js-only hidden>
          <button type="button" class="btn" id="pr-__SLUG__-reset" hidden>Back to __AGENT__'s text</button>
          <button type="button" class="btn" id="pr-__SLUG__-edit" aria-expanded="false" aria-controls="pr-__SLUG__-editor">Edit</button>
        </span>
      </div>
      <div class="editor" id="pr-__SLUG__-editor" hidden>
        <label for="pr-__SLUG__-titletext">Title</label>
        <input id="pr-__SLUG__-titletext" type="text" autocomplete="off" spellcheck="true">
        <label for="pr-__SLUG__-text">Description in Markdown</label>
        <textarea id="pr-__SLUG__-text" spellcheck="true"></textarea>
        <span class="status" id="pr-__SLUG__-status" role="status" aria-live="polite"></span>
      </div>
      <article class="markdown-body" id="pr-__SLUG__-body" aria-label="Description">__PRBODY__</article>
      <details class="pr-list"><summary>Commits <span class="count">__N__</span></summary><ol>__CLIST__</ol></details>
      <details class="pr-list"><summary>Files changed <span class="count">__NF__</span> <span class="num"><span class="add">+__ADDS__</span> <span class="del">\u2212__DELS__</span></span></summary><ul>__FLIST__</ul></details>
    </div>
  </section>
"""

NOTES_SECTION = """  <section id="notes" aria-labelledby="notes-label" data-js-only hidden>
    <h2 id="notes-label">Notes for __AGENT__</h2>
    <div class="box notes">
      <label for="notes-text">Anything else to change? __NOTESAVE__</label>
      <textarea id="notes-text" rows="5" spellcheck="true"></textarea>
      <span class="status" id="notes-status" role="status" aria-live="polite"></span>
    </div>
  </section>
"""

HEADER = """<header>
  <div class="bar">
    <h1>__TITLE__</h1>
    <nav aria-label="Sections">
      __NAV__
      <a href="#notes" data-js-only hidden>Notes</a>
    </nav>
    <div class="toggle" role="group" aria-label="GitHub theme" data-js-only hidden>
      <button type="button" data-set="light" aria-pressed="true">Light</button>
      <button type="button" data-set="dark" aria-pressed="false">Dark</button>
    </div>
  </div>
</header>
"""

PAGE = """<!doctype html>
<html lang="en" data-gh="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
__CSS__
:root {
  --page: #ffffff;
  --frame: #f6f8fa;
  --line: #d1d9e0;
  --ink: #1f2328;
  --muted: #59636e;
  --accent: #0969da;
  --mark: #bf3989;
  --radius: 6px;
  --gutter: 16px;
  --body: 16px;
  --small: 14px;
}
[data-gh="dark"] {
  --page: #0d1117;
  --frame: #151b23;
  --line: #3d444d;
  --ink: #f0f6fc;
  --muted: #9198a1;
  --accent: #4493f8;
  --mark: #f778ba;
  color-scheme: dark;
}
* { box-sizing: border-box; }
[hidden] { display: none !important; }
html, body { margin: 0; background: var(--page); color: var(--ink); }
body {
  font: var(--small)/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif;
  padding: 0 var(--gutter) 64px;
  scrollbar-color: var(--line) transparent;
}
::selection { background: color-mix(in srgb, var(--accent) 25%, transparent); }
textarea, input { caret-color: var(--accent); }
header {
  position: sticky; top: 0; z-index: 2; background: var(--page);
  border-bottom: 1px solid var(--line); margin: 0 calc(-1 * var(--gutter)) 24px; padding: 10px var(--gutter);
}
.bar { max-width: 1012px; margin: 0 auto; display: flex; flex-wrap: wrap; gap: 8px 16px; align-items: center; }
.bar h1 { font-size: var(--body); font-weight: 600; margin: 0 auto 0 0; }
nav { display: flex; flex-wrap: wrap; gap: 4px; }
nav a, .toggle button, .btn {
  font: inherit; color: var(--ink); text-decoration: none; background: none; cursor: pointer;
  border: 1px solid transparent; border-radius: var(--radius); padding: 0 12px; min-height: 44px;
  display: inline-flex; align-items: center;
}
nav a:hover, .toggle button:hover { background: var(--frame); }
.toggle { display: inline-flex; border: 1px solid var(--line); border-radius: var(--radius); padding: 2px; gap: 2px; }
.toggle button[aria-pressed="true"] { background: var(--frame); border-color: var(--line); font-weight: 600; }
a:focus-visible, button:focus-visible, textarea:focus-visible, input:focus-visible {
  outline: 2px solid var(--accent); outline-offset: 2px;
}
body > main:first-child { padding-top: 24px; }
main { max-width: 1012px; margin: 0 auto; display: grid; grid-template-columns: minmax(0, 1fr); gap: 40px; }
.markdown-body code { overflow-wrap: anywhere; }
section > h2 { font-size: var(--small); font-weight: 600; color: var(--muted); margin: 0 0 8px; }
.box { border: 1px solid var(--line); border-radius: var(--radius); overflow: hidden; background: var(--page); }
.box-head {
  display: flex; flex-wrap: wrap; gap: 8px; align-items: center; padding: 6px 8px 6px 16px;
  background: var(--frame); border-bottom: 1px solid var(--line); font-weight: 600;
}
.box-head .tools { margin-left: auto; display: flex; flex-wrap: wrap; gap: 8px; }
.btn { border-color: var(--line); background: var(--page); font-weight: 600; }
.btn:hover { background: var(--frame); }
.btn:active { transform: scale(0.98); }
.btn[disabled] { opacity: 0.5; cursor: default; }
.edited { font-size: 12px; font-weight: 600; color: var(--mark); border: 1px solid currentColor; border-radius: 999px; padding: 0 8px; }
.editor { display: grid; gap: 8px; padding: 16px; border-bottom: 1px solid var(--line); }
.editor label { font-weight: 600; }
.editor textarea, .editor input, .notes textarea {
  width: 100%; font: 14px/1.5 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; color: var(--ink);
  background: var(--page); border: 1px solid var(--line); border-radius: var(--radius); padding: 8px 12px;
}
.editor input { font-family: inherit; font-size: var(--body); }
.editor textarea { min-height: 360px; resize: vertical; }
.status { color: var(--muted); }
.box .markdown-body { padding: 32px; }
.markdown-body .repo-link { color: var(--accent); text-decoration: underline dotted; text-underline-offset: 3px; cursor: help; }
.files { padding: 0 32px 24px; }
.files h3 { font-size: var(--body); margin: 0 0 8px; }
.files ul { margin: 0; padding: 0; list-style: none; border: 1px solid var(--line); border-radius: var(--radius); }
.files li { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 4px 16px; padding: 8px 16px; border-top: 1px solid var(--line); overflow-wrap: anywhere; }
.files li:first-child { border-top: 0; }
.files span { color: var(--muted); white-space: nowrap; }
.notes { padding: 16px; display: grid; gap: 8px; }
.pr-top { padding: 16px 16px 12px; border-bottom: 1px solid var(--line); }
.pr-title { font-size: 24px; font-weight: 400; line-height: 1.25; margin: 0 0 8px; text-wrap: balance; overflow-wrap: anywhere; }
.pr-meta { margin: 0; color: var(--muted); overflow-wrap: anywhere; }
.pr-meta strong { color: var(--ink); }
.state { display: inline-block; padding: 2px 10px; margin-right: 6px; border-radius: 999px; background: var(--muted); color: var(--page); font-weight: 600; }
.pr-meta code, .pr-list code { font: 12px/1.5 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; background: var(--frame); border-radius: var(--radius); padding: 1px 6px; }
.pr-list { border-top: 1px solid var(--line); }
.pr-list summary { cursor: pointer; padding: 12px 16px; min-height: 44px; font-weight: 600; }
.pr-list ol, .pr-list ul { margin: 0; padding: 0 16px 12px 40px; }
.pr-list li { overflow-wrap: anywhere; padding: 2px 0; }
.count { display: inline-block; min-width: 20px; padding: 0 6px; margin-left: 4px; border-radius: 999px; background: var(--frame); border: 1px solid var(--line); font-size: 12px; text-align: center; }
.num { font-variant-numeric: tabular-nums; font-weight: 600; white-space: nowrap; }
.add { color: #1a7f37; } .del { color: #d1242f; }
[data-gh="dark"] .add { color: #3fb950; } [data-gh="dark"] .del { color: #f85149; }
summary:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
@media (max-width: 600px) {
  .box .markdown-body { padding: 16px; }
  .files { padding: 0 16px 16px; }
  header { position: static; }
}
@media (prefers-reduced-motion: reduce) { .btn:active { transform: none; } }
</style>
</head>
<body>
__HEADER__<main>
__SECTIONS____NOTES__</main>
<script type="application/json" id="data">__DATA__</script>
<script>__MARKED__</script>
<script>
(function () {
  var data = JSON.parse(document.getElementById("data").textContent);
  var NS = data.ns;
  function get(k) { try { return localStorage.getItem(NS + k); } catch (e) { return null; } }
  function put(k, v) { try { localStorage.setItem(NS + k, v); return true; } catch (e) { return false; } }
  function drop(k) { try { localStorage.removeItem(NS + k); } catch (e) {} }
  function $(id) { return document.getElementById(id); }
  document.querySelectorAll("[data-js-only]").forEach(function (el) { el.hidden = false; });

  var root = document.documentElement;
  function setTheme(t) {
    root.dataset.gh = t;
    document.querySelectorAll(".toggle button").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.dataset.set === t));
    });
  }
  setTheme(get("theme") || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"));
  document.querySelectorAll(".toggle button").forEach(function (b) {
    b.addEventListener("click", function () { setTheme(b.dataset.set); put("theme", b.dataset.set); });
  });

  function inertLinks(container) {
    container.querySelectorAll("a[href]").forEach(function (a) {
      var href = a.getAttribute("href");
      if (/^(https?:|#|mailto:)/.test(href)) return;
      var span = document.createElement("span");
      span.className = "repo-link";
      span.title = "Opens " + href + " once the repository is on GitHub";
      span.innerHTML = a.innerHTML;
      a.replaceWith(span);
    });
    container.querySelectorAll("img").forEach(function (img) {
      var src = img.getAttribute("src") || "";
      if (data.pics[src]) img.src = data.assets + "/" + data.pics[src];
    });
  }

  // (asks the shelf itself, so "on the shelf" is said only once the edits are really there)
  function shelfCheck(pairs, say, current, tries) {
    if (!data.sync) return say("Saved in this browser", null);
    if (!window.shelfSync) return say("Saved on this device only: the shelf's sync didn't load here. Reload the page, or copy your text to " + data.agent + " in chat.", false);
    if (!tries) say("Saving to the shelf\u2026", null);
    else if (tries === 2) say("Still waiting for the shelf\u2026", null);
    function again(fail) {
      if (!current()) return;
      if (tries < 6) shelfCheck(pairs, say, current, tries + 1);
      else say(fail, false);
    }
    setTimeout(function () {
      if (!current()) return;
      fetch(data.sync, { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (j) {
        var d = (j && j.data) || {};
        var there = Object.keys(pairs).every(function (k) { return pairs[k] === null ? !(k in d) : d[k] === pairs[k]; });
        if (!current()) return;
        if (there) say("Saved on the shelf", true);
        else again("Saved on this device, but not on the shelf yet. Leave this page open, or copy your text to " + data.agent + " in chat.");
      }, function () {
        again("Saved on this device, but the shelf can't be reached. Copy your text to " + data.agent + " in chat.");
      });
    }, 600 + tries * 800);
  }

  function wire(key, opts) {
    var body = $(key + "-body"), text = $(key + "-text"), ed = $(key + "-editor");
    var btn = $(key + "-edit"), reset = $(key + "-reset"), mark = $(key + "-edited"), st = $(key + "-status");
    var store = opts.store || key;
    var saved = get(store);
    text.value = saved !== null ? saved : opts.original;
    function render() { opts.render(text.value); }
    function edited() {
      var changed = text.value !== opts.original || (opts.titleChanged && opts.titleChanged());
      mark.hidden = !changed; reset.hidden = !changed;
    }
    render(); edited();
    btn.addEventListener("click", function () {
      var open = ed.hidden;
      ed.hidden = !open; btn.setAttribute("aria-expanded", String(open)); btn.textContent = open ? "Done" : "Edit";
      if (open) text.focus();
    });
    var timer, gen = 0;
    function say(msg, there) {
      st.textContent = msg;
      if (data.sync && there !== null) mark.textContent = there ? "Edited, on the shelf" : "Edited, only on this device";
    }
    function confirmShelf() {
      var pairs = {}, g = ++gen;
      pairs[NS + store] = get(store);
      if (opts.titlePair) { var t = opts.titlePair(); pairs[NS + t[0]] = t[1]; }
      shelfCheck(pairs, say, function () { return g === gen; }, 0);
    }
    function changed() {
      render(); edited();
      clearTimeout(timer);
      timer = setTimeout(function () {
        var ok = put(store, text.value) && (!opts.saveTitle || opts.saveTitle());
        if (ok) confirmShelf();
        else say("This browser didn't save that. Copy your text to " + data.agent + " in chat instead.", false);
      }, 400);
    }
    if (data.sync && (saved !== null || (opts.titlePair && opts.titlePair()[1] !== null))) confirmShelf();
    text.addEventListener("input", changed);
    if (opts.title) opts.title.addEventListener("input", changed);
    reset.addEventListener("click", function () {
      drop(store); if (opts.resetTitle) opts.resetTitle();
      text.value = opts.original; render(); edited(); say("Back to __AGENT__'s text", null); if (data.sync) confirmShelf();
    });
  }

  if (data.readme !== null) wire("readme", {
    original: data.readme,
    store: data.readmeKey,
    render: function (md) { var b = $("readme-body"); b.innerHTML = marked.parse(md, { gfm: true }); inertLinks(b); },
  });

  if (data.release !== null) wire("release", {
    original: data.release,
    store: data.releaseKey,
    render: function (md) { var b = $("release-body"); b.innerHTML = marked.parse(md, { gfm: true }); inertLinks(b); },
  });

  data.prs.forEach(function (pr) {
    var k = "pr-" + pr.slug, heading = $(k + "-title"), input = $(k + "-titletext");
    var savedTitle = get(pr.titleKey);
    input.value = savedTitle !== null ? savedTitle : pr.title;
    heading.textContent = input.value;
    wire(k, {
      original: pr.body,
      store: pr.bodyKey,
      title: input,
      titleChanged: function () { return input.value !== pr.title; },
      saveTitle: function () { heading.textContent = input.value; return put(pr.titleKey, input.value); },
      resetTitle: function () { drop(pr.titleKey); input.value = pr.title; heading.textContent = pr.title; },
      titlePair: function () { return [pr.titleKey, get(pr.titleKey)]; },
      render: function (md) { heading.textContent = input.value; var b = $(k + "-body"); b.innerHTML = marked.parse(md, { gfm: true }); inertLinks(b); },
    });
  });

  if (!$("notes-text")) return;
  var notes = $("notes-text"), nst = $("notes-status"), ntimer, ngen = 0;
  notes.value = get("notes") || "";
  notes.addEventListener("input", function () {
    clearTimeout(ntimer);
    ntimer = setTimeout(function () {
      if (!put("notes", notes.value)) { nst.textContent = "This browser didn't save that."; return; }
      var pairs = {}, g = ++ngen;
      pairs[NS + "notes"] = get("notes");
      shelfCheck(pairs, function (msg) { nst.textContent = msg; }, function () { return g === ngen; }, 0);
    }, 400);
  });
})();
</script>
</body>
</html>
"""

data = {"readme": readme_md, "release": None, "assets": NAME, "pics": {p: Path(p).name for p in pics},
        "readmeKey": "readme:" + version(readme_md or ""), "releaseKey": "", "prs": [], "ns": KEY, "agent": args.agent, "sync": args.synced}
sections, nav = {}, {}
if args.readme:
    sections["readme"] = README_SECTION.replace("__FALLBACK__", md(readme_md)).replace("__AGENT__", agent)
    nav["readme"] = '<a href="#readme">README</a>'
if args.release:
    release_md = args.release.read_text()
    data["release"], data["releaseKey"] = release_md, "release:" + version(release_md)
    files = "".join(f"<li><code>{e(a.name)}</code><span>{a.stat().st_size / 1024:.0f} KB</span></li>" for a in args.asset)
    sec = RELEASE_SECTION.replace("__TAG__", e(args.tag)).replace("__AGENT__", agent).replace("__RELEASE__", md(release_md))
    if files:
        sec = sec.replace("__FILES__", files)
    else:
        sec = re.sub(r'\s*<div class="files">.*?</div>', "", sec, flags=re.S)
    sections["release"] = sec
    nav["release"] = '<a href="#release">Release notes</a>'
prs = []
for spec in args.pr:
    p = spec.split(",")
    text, branch, base = Path(p[0]), p[1], p[2]
    into, frm = (p[3] if len(p) > 3 else base), (p[4] if len(p) > 4 else branch)
    slug = re.sub(r"[^a-z0-9-]+", "-", text.stem.lower()).strip("-") or "pr"
    lines = text.read_text().strip().split("\n")
    title, body_md = lines[0].lstrip("#").strip(), "\n".join(lines[1:]).strip()
    commits = [l.split("\t", 1) for l in git("log", "--reverse", "--format=%h\t%s", f"{base}..{branch}").splitlines()]
    files = []
    for l in git("diff", "--numstat", f"{base}...{branch}").splitlines():
        a, d, f = l.split("\t")
        files.append((int(a) if a != "-" else 0, int(d) if d != "-" else 0, f))
    sec = (PR_SECTION.replace("__SLUG__", slug).replace("__PRTITLE__", e(title)).replace("__AGENT__", agent)
           .replace("__WHO__", e(frm.split(":")[0] if ":" in frm else "you")).replace("__INTO__", e(into)).replace("__FROM__", e(frm))
           .replace("__N__", str(len(commits))).replace("__COMMITS__", "commit" if len(commits) == 1 else "commits")
           .replace("__NF__", str(len(files))).replace("__ADDS__", str(sum(f[0] for f in files))).replace("__DELS__", str(sum(f[1] for f in files)))
           .replace("__CLIST__", "".join(f"<li><code>{e(h)}</code> {e(s)}</li>" for h, s in commits))
           .replace("__FLIST__", "".join(f'<li><span class="num"><span class="add">+{a}</span> <span class="del">−{d}</span></span> <code>{e(f)}</code></li>' for a, d, f in files))
           .replace("__PRBODY__", md(body_md)))
    prs.append((slug, sec, title))
    data["prs"].append({"slug": slug, "title": title, "body": body_md, "titleKey": f"pr-{slug}-title:{version(title)}", "bodyKey": f"pr-{slug}:{version(body_md)}"})
# (sections in the order their options were given)
first = lambda flag: min([i for i, a in enumerate(sys.argv) if a == flag or a.startswith(flag + "=")] or [len(sys.argv)])
order = sorted(["readme", "release", "pr"], key=lambda k: first("--" + k))
html_sections, html_nav = [], []
for k in order:
    if k == "pr":
        for slug, sec, title in prs:
            html_sections.append(sec)
            html_nav.append(f'<a href="#pr-{slug}">{"Pull request" if len(prs) == 1 else e(title[:28])}</a>')
    elif k in sections:
        html_sections.append(sections[k]); html_nav.append(nav[k])
notes = "" if args.no_notes else NOTES_SECTION.replace("__AGENT__", agent).replace(
    "__NOTESAVE__", "This saves on the shelf too." if args.synced else "This stays in this browser.")
# (one draft: just it, as GitHub shows it; several: a bar to move between them and switch light and dark)
single = len(html_sections) == 1
if single:
    sec = html_sections[0]
    label = re.search(r'\s*<h2 id="([^"]*-label)">([^<]*)</h2>', sec)
    html_sections = [sec.replace(label.group(0), "", 1).replace(f'aria-labelledby="{label.group(1)}"', f'aria-label="{label.group(2)}"', 1)]
header = "" if single else HEADER.replace("__NAV__", "\n      ".join(html_nav))
page = (PAGE.replace("__CSS__", css).replace("__HEADER__", header).replace("__TITLE__", e(args.title))
        .replace("__SECTIONS__", "".join(html_sections)).replace("__NOTES__", notes)
        .replace("__AGENT__", agent)
        .replace("__DATA__", json.dumps(data).replace("</", "<\\/"))
        .replace("__MARKED__", (VENDOR / "marked.min.js").read_text()))
if args.no_notes and not single:
    page = page.replace('      <a href="#notes" data-js-only hidden>Notes</a>\n', "")
args.out.write_text(page, encoding="utf-8")
shown = [k for k in order if k in sections or (k == "pr" and prs)]
print(f"wrote {args.out}: {', '.join(shown)}; {len(pics)} pictures, {len(prs)} pull requests")
