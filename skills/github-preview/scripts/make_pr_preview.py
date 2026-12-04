#!/usr/bin/env python3
"""make_pr_preview.py: a GitHub-style preview of one or more pull requests, with an editor, as one HTML page.

    make_pr_preview.py --repo REPO --out PAGE.html [--heading TEXT] [--key NAME] [--agent NAME] [--synced]
                       TEXT.md,BRANCH,BASE[,INTO[,FROM]] ...

Each TEXT.md is a PR: its first line "# Title", the rest the description in GitHub Markdown. BRANCH and BASE are git
refs in REPO (the commits and files listed are BASE..BRANCH); INTO and FROM are the labels shown, as GitHub shows them
("owner:dev", "you:branch"; default BASE and BRANCH). --key names the browser storage the editor saves in; --synced says
the page is served where that storage is kept on the server, so the agent can read the edits there."""
import argparse, html, json, os, subprocess, markdown
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--heading", default="Pull request preview")
ap.add_argument("--key", default="pr-preview")
ap.add_argument("--agent", default="the agent")
ap.add_argument("--synced", action="store_true")
ap.add_argument("prs", nargs="+")
args = ap.parse_args()
CSS, MARKED, REPO = f"{HERE}/../vendor/github-markdown.css", f"{HERE}/../vendor/marked.min.js", args.repo
prs = []
for spec in args.prs:
    p = spec.split(",")
    text, branch, base = p[0], p[1], p[2]
    into = p[3] if len(p) > 3 else base
    frm = p[4] if len(p) > 4 else branch
    prs.append((text, branch, base, into, frm, os.path.splitext(os.path.basename(text))[0]))
orig = {}
saved = (f"They save on the shelf, so {html.escape(args.agent)} can read them." if args.synced
         else f"They stay in this browser, on this device only: when you're done, copy your text to {html.escape(args.agent)} in chat.")
def git(*a): return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True, check=True).stdout
e = html.escape
sections, toc = [], []
for text, branch, base, into, frm, slug in prs:
    lines = open(text).read().strip().split("\n")
    title, body = lines[0][2:].strip(), "\n".join(lines[1:]).strip()
    commits = [l.split("\t", 1) for l in git("log", "--reverse", "--format=%h\t%s", f"{base}..{branch}").splitlines()]
    files = []
    for l in git("diff", "--numstat", f"{base}...{branch}").splitlines():
        a, d, f = l.split("\t"); files.append((int(a) if a != "-" else 0, int(d) if d != "-" else 0, f))
    adds, dels = sum(f[0] for f in files), sum(f[1] for f in files)
    n = len(commits)
    body_html = markdown.markdown(body, extensions=["extra", "sane_lists"])
    orig[slug] = {'title': title, 'body': body}
    toc.append(f'<li><a href="#{slug}">{e(title)}</a></li>')
    clist = "".join(f'<li><code>{e(h)}</code> {e(s)}</li>' for h, s in commits)
    flist = "".join(f'<li><span class="num"><span class="add">+{a}</span> <span class="del">−{d}</span></span> <code>{e(f)}</code></li>' for a, d, f in files)
    sections.append(f'''
<section class="pr" id="{slug}">
<h2 class="pr-title" id="title-{slug}">{e(title)}</h2>
<p class="pr-meta"><span class="state">Preview</span> <strong>cmyksoda</strong> wants to merge {n} commit{"s" if n != 1 else ""} into <code>{e(into)}</code> from <code>{e(frm)}</code></p>
<div class="comment">
<div class="comment-head"><span><strong>cmyksoda</strong> commented</span><button type="button" class="btn edit-btn" data-pr="{slug}" aria-expanded="false" aria-controls="ed-{slug}" hidden>Edit</button></div>
<div class="editor" id="ed-{slug}" hidden>
<label for="t-{slug}">Title</label>
<input id="t-{slug}" type="text" autocomplete="off" spellcheck="true">
<label for="b-{slug}">Description, in Markdown</label>
<textarea id="b-{slug}" rows="16" spellcheck="true"></textarea>
<div class="ed-actions"><button type="button" class="btn reset" data-pr="{slug}">Back to {e(args.agent)}'s text</button><span class="status" id="s-{slug}" role="status" aria-live="polite"></span></div>
</div>
<div class="comment-body" id="body-{slug}">{body_html}</div>
</div>
<details><summary>Commits <span class="count">{n}</span></summary><ol class="list">{clist}</ol></details>
<details><summary>Files changed <span class="count">{len(files)}</span> <span class="num"><span class="add">+{adds}</span> <span class="del">−{dels}</span></span></summary><ul class="list">{flist}</ul></details>
</section>''')
page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(args.heading)}</title>
<style>
{open(CSS).read()}
</style>
<style>
body.markdown-body {{
	--pr-gutter: 16px;
	--pr-radius: 6px;
	--pr-border: var(--color-border-default);
	--pr-muted: var(--color-fg-muted);
	--pr-subtle: var(--color-canvas-subtle);
	--pr-add: var(--color-success-fg);
	--pr-del: var(--color-danger-fg);
	font-size: 16px;
	padding: 24px var(--pr-gutter) 64px;
	min-height: 100vh;
}}
.page {{ max-width: 880px; margin: 0 auto; }}
.note {{ color: var(--pr-muted); margin: 0 0 8px; }}
.toc {{ margin: 0 0 8px; padding-left: 0; list-style: none; }}
.toc a {{ display: block; padding: 8px 0; }}
.pr {{ margin-top: 40px; scroll-margin-top: 16px; }}
.markdown-body h2.pr-title {{ font-size: 26px; font-weight: 400; line-height: 1.25; border: 0; padding: 0; margin: 0 0 8px; text-wrap: balance; }}
.pr-meta {{ color: var(--pr-muted); padding-bottom: 16px; border-bottom: 1px solid var(--pr-border); overflow-wrap: anywhere; }}
.pr-meta strong {{ color: var(--color-fg-default); }}
.state {{ display: inline-block; padding: 4px 12px; margin-right: 6px; border-radius: 2em; background: var(--pr-muted); color: var(--color-canvas-default); font-weight: 500; font-size: 14px; }}
.comment {{ border: 1px solid var(--pr-border); border-radius: var(--pr-radius); margin: 16px 0; }}
.comment-head {{ background: var(--pr-subtle); border-bottom: 1px solid var(--pr-border); padding: 8px 16px; color: var(--pr-muted); border-radius: var(--pr-radius) var(--pr-radius) 0 0; }}
.comment-head strong {{ color: var(--color-fg-default); }}
.comment-body {{ padding: 16px; overflow-wrap: anywhere; }}
.comment-head {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; }}
.btn {{ font: inherit; font-size: 14px; font-weight: 500; min-height: 44px; padding: 0 16px; border-radius: var(--pr-radius); border: 1px solid var(--pr-border); background: var(--color-canvas-default); color: var(--color-fg-default); cursor: pointer; }}
.btn:hover {{ background: var(--pr-subtle); }}
.btn:active {{ transform: scale(0.98); }}
.btn:focus-visible, .editor input:focus-visible, .editor textarea:focus-visible {{ outline: 2px solid var(--color-accent-fg); outline-offset: 2px; }}
.editor {{ padding: 16px; border-bottom: 1px solid var(--pr-border); }}
.editor label {{ display: block; font-weight: 600; margin: 0 0 6px; }}
.editor input, .editor textarea {{ display: block; width: 100%; box-sizing: border-box; font: inherit; font-size: 16px; line-height: 1.5; color: var(--color-fg-default); background: var(--color-canvas-default); border: 1px solid var(--pr-border); border-radius: var(--pr-radius); padding: 8px 12px; margin: 0 0 16px; }}
.editor textarea {{ min-height: 320px; resize: vertical; }}
.ed-actions {{ display: flex; flex-wrap: wrap; align-items: center; gap: 12px; }}
.status {{ color: var(--pr-muted); }}
@media (prefers-reduced-motion: reduce) {{ .btn:active {{ transform: none; }} }}
.comment-body > :last-child {{ margin-bottom: 0; }}
details {{ border: 1px solid var(--pr-border); border-radius: var(--pr-radius); margin: 12px 0; }}
summary {{ cursor: pointer; padding: 12px 16px; min-height: 44px; font-weight: 600; }}
summary:focus-visible, .toc a:focus-visible {{ outline: 2px solid var(--color-accent-fg); outline-offset: 2px; }}
.count {{ display: inline-block; min-width: 20px; padding: 0 6px; margin-left: 4px; border-radius: 2em; background: var(--color-neutral-muted); font-size: 12px; font-weight: 500; text-align: center; }}
.markdown-body .list {{ margin: 0; padding: 0 16px 12px 36px; }}
.list li {{ overflow-wrap: anywhere; }}
.num {{ font-variant-numeric: tabular-nums; font-weight: 600; white-space: nowrap; }}
.add {{ color: var(--pr-add); }}
.del {{ color: var(--pr-del); }}
</style>
</head>
<body class="markdown-body">
<main class="page">
<h1>{e(args.heading)}</h1>
<p class="note">A preview built from the branches on this computer. Nothing is posted yet. Each description has an Edit button: your changes show at once. {saved} The descriptions use GitHub's own Markdown stylesheet, so they read as they will on GitHub; avatars, checks and PR numbers come once they're opened.</p>
<ul class="toc">{"".join(toc)}</ul>
{"".join(sections)}
</main>
<script type="application/json" id="orig">{json.dumps(orig).replace("</", "<\\/")}</script>
<script>{open(MARKED).read()}</script>
<script>
(function () {{
	var KEY = {json.dumps(args.key + "-")};
	var orig = JSON.parse(document.getElementById("orig").textContent);
	function get(k) {{ try {{ return localStorage.getItem(KEY + k); }} catch (e) {{ return null; }} }}
	function put(k, v, st) {{
		try {{ localStorage.setItem(KEY + k, v); st.textContent = "Saved"; }}
		catch (e) {{ st.textContent = "This browser didn't save that. Copy your text to " + {json.dumps(args.agent)} + " in chat instead."; }}
	}}
	function drop(k) {{ try {{ localStorage.removeItem(KEY + k); }} catch (e) {{}} }}
	Object.keys(orig).forEach(function (pr) {{
		var h = document.getElementById("title-" + pr), body = document.getElementById("body-" + pr);
		var ti = document.getElementById("t-" + pr), bi = document.getElementById("b-" + pr);
		var ed = document.getElementById("ed-" + pr), st = document.getElementById("s-" + pr);
		var btn = document.querySelector('.edit-btn[data-pr="' + pr + '"]');
		var reset = document.querySelector('.reset[data-pr="' + pr + '"]');
		function show(title, md) {{ h.textContent = title; body.innerHTML = marked.parse(md, {{ gfm: true }}); }}
		var t0 = get(pr + "-title"), b0 = get(pr + "-body");
		ti.value = t0 !== null ? t0 : orig[pr].title;
		bi.value = b0 !== null ? b0 : orig[pr].body;
		show(ti.value, bi.value); /* (marked, as GitHub renders it: Python-Markdown is only the no-script fallback) */
		btn.hidden = false;
		btn.addEventListener("click", function () {{
			var open = ed.hidden;
			ed.hidden = !open;
			btn.setAttribute("aria-expanded", String(open));
			btn.textContent = open ? "Done" : "Edit";
			if (open) bi.focus();
		}});
		var timer;
		function changed() {{
			show(ti.value, bi.value);
			clearTimeout(timer);
			timer = setTimeout(function () {{ put(pr + "-title", ti.value, st); put(pr + "-body", bi.value, st); }}, 400);
		}}
		ti.addEventListener("input", changed);
		bi.addEventListener("input", changed);
		reset.addEventListener("click", function () {{
			drop(pr + "-title"); drop(pr + "-body");
			ti.value = orig[pr].title; bi.value = orig[pr].body;
			show(ti.value, bi.value);
			st.textContent = "Back to " + {json.dumps(args.agent)} + "'s text";
		}});
	}});
}})();
</script>
</body>
</html>
'''
open(args.out, "w").write(page)
print("ok", len(page))
