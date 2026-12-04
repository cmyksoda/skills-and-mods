#!/usr/bin/env python3
"""make_readme_preview.py: a README (and, if given, release notes) as GitHub shows them, editable, as one page.

    make_readme_preview.py --readme README.md --out PAGE.html [--title TEXT] [--release NOTES.md] [--tag v1.0]
                           [--asset FILE ...] [--agent NAME] [--synced] [--key NAME]

The README's local pictures are copied into a folder beside the page, named after it. Relative links become inert
(they open once the repository is on GitHub). Edits save in the browser's localStorage under --key; --synced says the
page is served by a server that keeps that storage, so the agent can read the edits there."""
import argparse, hashlib, html, json, re, shutil
from pathlib import Path
import markdown

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--readme", required=True, type=Path)
ap.add_argument("--out", required=True, type=Path)
ap.add_argument("--title", default="README preview")
ap.add_argument("--release", type=Path)
ap.add_argument("--tag", default="Release")
ap.add_argument("--asset", type=Path, action="append", default=[])
ap.add_argument("--agent", default="the agent")
ap.add_argument("--synced", action="store_true")
ap.add_argument("--key")
args = ap.parse_args()
NAME = args.out.stem
KEY = (args.key or NAME) + ":"
assets = args.out.parent / NAME

readme_md = args.readme.read_text()
pics = sorted({p for p in re.findall(r'(?:!\[[^\]]*\]\(|<img[^>]*\ssrc=")([^)"\s]+)', readme_md) if not re.match(r"[a-z]+:|/|#", p)})
if pics:
    assets.mkdir(exist_ok=True)
    for p in pics:
        shutil.copyfile(args.readme.parent / p, assets / Path(p).name)
    keep = {Path(p).name for p in pics}
    for stale in assets.iterdir():
        if stale.name not in keep:
            stale.unlink()

VENDOR = HERE.parent / "vendor"
css = (VENDOR / "github-markdown.css").read_text()
css = css.replace('@media (prefers-color-scheme: dark) {\n  .markdown-body,\n  [data-theme="dark"] {', '[data-gh="dark"] {\n  .markdown-body {')
css = css.replace('@media (prefers-color-scheme: light) {\n  .markdown-body,\n  [data-theme="light"] {', '[data-gh="light"] {\n  .markdown-body {')
assert css.count("[data-gh=") == 2, "stylesheet layout changed"

def md(text):
    out = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    for p in pics:
        out = out.replace(f'src="{p}"', f'src="{NAME}/{Path(p).name}"')
    return out

# (saved edits are keyed by the text they started from, so a rebuilt draft isn't hidden by old ones)
version = lambda text: hashlib.sha1(text.encode()).hexdigest()[:8]
release_md = args.release.read_text() if args.release else ""
files = "".join(f"<li><code>{html.escape(a.name)}</code><span>{a.stat().st_size / 1024:.0f} KB</span></li>" for a in args.asset)
agent = html.escape(args.agent)
saved = (f"Edits save on the shelf, so {agent} can read them." if args.synced
         else f"Edits stay in this browser, on this device only: when you're done, copy them to {agent} in chat.")
data = json.dumps({"readme": readme_md, "release": release_md, "assets": NAME, "pics": {p: Path(p).name for p in pics},
                   "readmeKey": "readme:" + version(readme_md), "releaseKey": "release:" + version(release_md),
                   "ns": KEY, "agent": args.agent}).replace("</", "<\\/")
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
main { max-width: 1012px; margin: 0 auto; display: grid; grid-template-columns: minmax(0, 1fr); gap: 40px; }
.markdown-body code { overflow-wrap: anywhere; }
.intro { margin: 0; color: var(--muted); font-size: var(--body); max-width: 72ch; text-wrap: pretty; }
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
@media (max-width: 600px) {
  .box .markdown-body { padding: 16px; }
  .files { padding: 0 16px 16px; }
  header { position: static; }
}
@media (prefers-reduced-motion: reduce) { .btn:active { transform: none; } }
</style>
</head>
<body>
<header>
  <div class="bar">
    <h1>__TITLE__</h1>
    <nav aria-label="Sections">
      <a href="#readme">README</a>
      __RELNAV__
      <a href="#notes" data-js-only hidden>Notes</a>
    </nav>
    <div class="toggle" role="group" aria-label="GitHub theme" data-js-only hidden>
      <button type="button" data-set="light" aria-pressed="true">Light</button>
      <button type="button" data-set="dark" aria-pressed="false">Dark</button>
    </div>
  </div>
</header>
<main>
  <p class="intro" data-js-only hidden>__INTRO__</p>
  <section id="readme" aria-labelledby="readme-label">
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
__RELSECTION__  <section id="notes" aria-labelledby="notes-label" data-js-only hidden>
    <h2 id="notes-label">Notes for __AGENT__</h2>
    <div class="box notes">
      <label for="notes-text">Anything else to change? This saves on the shelf too.</label>
      <textarea id="notes-text" rows="5" spellcheck="true"></textarea>
      <span class="status" id="notes-status" role="status" aria-live="polite"></span>
    </div>
  </section>
</main>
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
    var timer;
    function changed() {
      render(); edited();
      clearTimeout(timer);
      timer = setTimeout(function () {
        var ok = put(store, text.value) && (!opts.saveTitle || opts.saveTitle());
        st.textContent = ok ? "Saved" : "This browser didn't save that. Copy your text to " + data.agent + " in chat instead.";
      }, 400);
    }
    text.addEventListener("input", changed);
    if (opts.title) opts.title.addEventListener("input", changed);
    reset.addEventListener("click", function () {
      drop(store); if (opts.resetTitle) opts.resetTitle();
      text.value = opts.original; render(); edited(); st.textContent = "Back to __AGENT__'s text";
    });
  }

  wire("readme", {
    original: data.readme,
    store: data.readmeKey,
    render: function (md) { var b = $("readme-body"); b.innerHTML = marked.parse(md, { gfm: true }); inertLinks(b); },
  });

  if (data.release) wire("release", {
    original: data.release,
    store: data.releaseKey,
    render: function (md) { var b = $("release-body"); b.innerHTML = marked.parse(md, { gfm: true }); inertLinks(b); },
  });

  var notes = $("notes-text"), nst = $("notes-status"), ntimer;
  notes.value = get("notes") || "";
  notes.addEventListener("input", function () {
    clearTimeout(ntimer);
    ntimer = setTimeout(function () { nst.textContent = put("notes", notes.value) ? "Saved" : "This browser didn't save that."; }, 400);
  });
})();
</script>
</body>
</html>
"""

intro = f"The drafts are editable: press Edit, change the text, and the preview updates as you type. {saved}"
page = (PAGE.replace("__CSS__", css)
        .replace("__TITLE__", html.escape(args.title)).replace("__INTRO__", intro).replace("__AGENT__", agent)
        .replace("__RELNAV__", '<a href="#release">Release notes</a>' if args.release else "")
        .replace("__RELSECTION__", RELEASE_SECTION.replace("__TAG__", html.escape(args.tag)).replace("__AGENT__", agent) if args.release else "")
        .replace("__FALLBACK__", md(readme_md))
        .replace("__RELEASE__", md(release_md))
        .replace("__FILES__", files)
        .replace("__DATA__", data)
        .replace("__MARKED__", (VENDOR / "marked.min.js").read_text()))
if not files:
    page = page.replace('<div class="files">\n        <h3>Assets</h3>\n        <ul></ul>\n      </div>', "")
args.out.write_text(page, encoding="utf-8")
print(f"wrote {args.out} with {len(pics)} pictures")
