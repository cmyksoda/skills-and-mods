---
name: format-code
description: Reformat a repository's code to be human-legible (breaking up dense one-liners, overlong lines, walls of code, and crammed tables) without changing a single token of behavior, then prove it with a token/AST equivalence checker. Use when asked to format, reformat, tidy, prettify, or "make legible" code, to clean up dense or LLM-generated code, or when invoked as `/format-code [path...]`.
---

# Format Code

Make code easy for a human to read by changing **layout only**: line breaks,
indentation, spacing, and blank lines. The program must stay exactly the
same, and `scripts/fmtcheck.py` must prove it before the work counts as done.
The scripts need Pygments, so the commands here run them with
`uv run --with pygments`; `<skill-dir>` is this skill's folder.

The usual target is machine-written code that works but reads like a
wall: several statements per line, 200-column expressions, no paragraph
breaks, and tables packed into a single line.

## Invocation

| Command | Scope |
|---|---|
| `/format-code` | Every first-party source file in the current repository. |
| `/format-code <path>...` | Only these files or directories. |

Do not commit unless the user asks. If they do, use their message or
`code cleanup` as the default.

## The contract

1. **Tokens stay identical.** No renames, no reordering (imports, includes,
   declarations, cases), no added or removed braces or parentheses, no
   ternary-to-if rewrites, and no quote-style changes. The only extra tokens
   allowed are ones the checker proves inert: trailing commas before a
   closing `}` in C, and trailing commas or wrapping parentheses in JS/TS/JSX
   (verified by esbuild).
2. **Comments survive word for word.** You may move a trailing comment onto
   its own line above the code, re-indent it, or re-wrap a long one at the
   same words. Never add, remove, or reword a comment. Pruning comments is
   `/remove-unnecessary-comments`'s job.
3. **Only touch what needs it.** A file that already reads well gets no
   diff. Do not restyle legible code to taste (brace style, quotes, `if(`
   vs `if (`) just for uniformity.
4. **Every changed file passes `fmtcheck.py`.** If you cannot make a file
   pass, revert it and report that.

## Workflow

### 1. Preflight

- Inside git: run `git status --short`. If the files in scope have
  uncommitted changes, stop and ask, because formatting under someone's
  work in progress makes their merge painful. The checker compares against
  `HEAD`, so a clean starting point keeps the proof meaningful.
- Outside git: copy the tree first (for example
  `cp -a proj proj-backup-YYYY-MM-DD`), then verify with
  `fmtcheck.py --against <backup>`. Tell the user where the backup is.
- Note how the project builds or tests (README, Makefile, package.json,
  CI config). If a build is cheap, run it now so you know the baseline.
- Look for anything that reads source text itself, such as tests or
  scripts that grep, slice, or hash source files (`grep -rn "open(.*\.c"`,
  `source/` paths in test scripts). Keep the text they anchor on
  byte-identical.

### 2. Triage

```bash
uv run --with pygments <skill-dir>/scripts/density.py --owner '<owner name or email regex>'
```

This ranks files by density (long lines, multi-statement lines, walls of
nonblank lines) and flags files that are likely out of scope: `VENDOR?`,
`GENERATED?`, `DATA`, `MINIFIED?`, `JSON`, `UNVERIFIABLE`, and with
`--owner`, `UPSTREAM` (the owner never committed to it). The `owner`
column is the owner's share of commits touching the file.

Read the README and look at license headers to learn what is vendored or
inherited. **Leave these alone:**

- Vendored libraries and upstream-derived code (forked emulator cores, a
  copied SDK), even if lightly modified. Reformatting them buries the
  project's real changes in noise and makes upstream merges painful. A
  file the owner barely touched (e.g. `11/300` commits) is upstream-derived.
  A file they wrote, or rewrote wholesale, is theirs.
- Generated files, data tables and embedded assets (`xxd -i` arrays, font
  or image headers), minified bundles, lockfiles, and JSON data.
- Types the checker cannot verify (Markdown, YAML, Makefiles, CMake, and
  so on). They are rarely the problem anyway.

Then pick the in-scope files: first-party code whose score or a quick read
shows real legibility problems. Under a score of about 5, a file usually
needs nothing, or one or two fixes at most.

### 3. Learn the house style

If the project configures a formatter (`.clang-format`, `.prettierrc`,
`pyproject.toml` `[tool.black]`/`[tool.ruff]`, `.editorconfig`), that
configuration wins. Otherwise infer the style from the project's cleanest
files: indent width, tabs or spaces, brace placement, `if (` or `if(`,
pointer alignment, quote style, and line width. Use 100 columns unless the
code clearly keeps to another limit (for example 80).

### 4. Mechanical pass (only for files that are dense throughout)

When most of a file is crammed, a real formatter is safer and faster than
hand edits. Configure it to match the house style, never its own defaults:

| Language | Tool | Notes |
|---|---|---|
| C, C++, ObjC | `uvx --from clang-format clang-format --style=file:<cfg> -i <files>` | Copy `scripts/clang-format.yaml`, then adjust its "match the file" keys. Its safety keys (no include sorting, no comment reflow, no brace insertion) must stay. |
| JS, TS, JSX, CSS | `npx --yes prettier --write <files>` | Pass options that match the house style (`--single-quote`, `--no-semi`, `--tab-width 4`, `--print-width 100`, `--trailing-comma none`, `--arrow-parens avoid`). |
| Python | `uvx ruff format --line-length 100 --config "format.quote-style='preserve'" <files>` | Only for genuinely dense Python. Python is usually better fixed by hand. |
| Go, Rust | `gofmt -w`, `rustfmt` | These are the community standard, so always use them. |

For a file that is mostly fine with a few bad spots, skip the tool and fix
those spots by hand. Check what the tool did afterwards: formatters
sometimes mangle hand-aligned tables, ASCII diagrams, or carefully grouped
code. Restore those parts by hand (or fence them with
`// clang-format off/on`, but only if the project already uses fences).

### 5. Judgment pass (always)

Read every in-scope file top to bottom and fix what tools cannot. See
`references/legibility.md` for the rules with before/after examples. In
short:

- **One statement per line.** Split `a(); b(); c();` and
  `if (x) { a; b; }` onto separate lines. A lone guard such as
  `if (!p) return;` may stay on one line.
- **Paragraphs.** Inside long functions, add a blank line between the
  logical steps: setup, the loop, the error path, and the result. Add one
  blank line between top-level definitions. Do not double-space everything,
  and never leave runs of two or more blank lines in a block.
- **Line width.** Break lines over the width at natural seams: after a
  comma in argument lists, before `&&`/`||`/`?`/`:` in long conditions,
  and at each `.call()` in long chains. Indent continuations consistently.
- **Tables.** Data tables (struct initializers, lookup arrays, dicts) get
  one entry per line, or a few per line in aligned columns when entries are
  tiny.
- **Trailing comments that push a line too long** move onto their own line
  above the code they describe.
- **Whitespace hygiene:** strip trailing whitespace, end the file with a
  newline, keep the file's line endings, and make indentation consistent.

Language-specific limits that the checker enforces:

- **Python:** anything that keeps the AST identical is allowed. Don't
  touch docstring text, except to re-indent it.
- **Shell:** only indentation and blank lines may change. Never touch
  heredoc bodies.
- **QML:** newlines are statement separators, so you may break lines only
  inside `(...)` or `[...]`. Blank lines and indentation are free.
- **HTML:** format inline `<script>` and `<style>` freely. In markup, you
  may change existing whitespace (spaces into newlines plus indentation)
  but never add or remove whitespace between tags or text, because that
  changes what renders. `<pre>` and `<textarea>` stay byte-identical.
- **JSX text:** a line break between words or elements removes the space
  that was there. esbuild catches it; keep inline text runs on one line.

### 6. Verify

```bash
uv run --with pygments <skill-dir>/scripts/fmtcheck.py          # vs HEAD
uv run --with pygments <skill-dir>/scripts/fmtcheck.py --against ../proj-backup-YYYY-MM-DD   # no git
```

What it proves, per language:

| Files | Check |
|---|---|
| C family, Java, C# | Identical token stream. Preprocessor lines must keep their line structure, and function-like `#define F(x)` must stay function-like. |
| Python | Identical AST (docstrings compared after `cleandoc`). |
| JS / TS / JSX / CSS | Identical esbuild-minified output (semantic, including ASI and JSX whitespace). TypeScript also needs identical tokens. |
| QML | Identical tokens, and newlines may change only inside brackets. |
| HTML | Markup whitespace presence preserved, inline JS/CSS checked as above, `<pre>` exact. |
| Shell | Same lines after indentation; heredocs exact. |
| JSON | Same parsed value. |
| All | Comment text unchanged (whitespace and markers ignored), and line endings and BOM preserved. |

Any `FAIL` means you changed something real. Read the reported location,
fix it, and rerun until it reports 0 failed. Then build or run the tests
if the project has them. For compiled projects with deterministic builds,
building before and after and comparing the binaries is a strong extra
check (`__LINE__`/`assert` can make them differ legitimately).

### 7. Review and report

Skim `git diff --stat` and the diff itself as a reader would: is each file
clearly easier to read? Undo anything that isn't. Then report:

- the files reformatted, with a one-line note on what was wrong;
- the files deliberately left alone and why (vendored, upstream, generated,
  already fine);
- verification: the fmtcheck summary, plus build or test results;
- any file you had to revert.

## Large repositories

For more than a few thousand in-scope lines, split the files into batches
by directory and hand each batch to a subagent. Give each one this skill's
path, its file list, the house-style notes from step 3, and the
instruction to run `fmtcheck.py <its files>` until it passes. Afterwards,
rerun `fmtcheck.py` across the whole repo yourself; never trust a batch's
own report.
