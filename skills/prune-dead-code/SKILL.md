---
name: prune-dead-code
description: Audit a codebase for dead and otherwise safe-to-remove code, apply the findings you are at least 90% sure of, and report the rest for approval. Use when asked to find dead or unused code, deduplicate repeated constants, replace magic literals that duplicate a named constant, or remove arbitrary caps, thresholds, or timeouts.
---

# Prune Dead Code

Treat every declaration as **live** until you have proven it safe to remove. Find candidates in four categories, verify each one across the whole repository, apply the ones you are at least 90% sure of, and report everything, asking approval only for the rest.

## Categories

1. **Confirmed dead**: symbols, constants, tokens, or barrel re-exports with zero references.
2. **Dedupe**: the same constant, string, or type literal declared verbatim in two or more places.
3. **Drift**: a magic literal that duplicates an existing named constant.
4. **Arbitrary limits**: caps, thresholds, or timeouts guarding against situations users cannot reach. Quantify the real limit before recommending removal.

## Workflow

1. Search each category across the whole repository, code and tests alike.
2. Verify every candidate's usage before judging it; one missed reference makes the verdict wrong.
3. Classify each candidate as safe to remove or arbitrary but intentional, and rate your confidence in that verdict (see Confidence).
4. If the project is not under git, back it up first (`cp -a proj proj-backup-YYYY-MM-DD`) and tell the user where.
5. Apply every change you are at least 90% sure of, updating affected tests.
6. Run typecheck, lint, and tests. Revert any automatic change that broke something and move it to the approval table with the failure noted.
7. Report both tables below.
8. Ask which of the remaining findings to apply. Skip this if none remain.
9. Apply approved changes, update affected tests, and rerun typecheck, lint, and tests; fix anything the changes broke.

## Confidence

90% means you would expect to be wrong at most once in ten such calls. Anything below that goes to the user, including:

- any reference you could not resolve, or a search you could not run repo-wide;
- dynamic access, reflection, constructed imports, public APIs, or framework entry points that might reach it;
- a dedupe whose copies may be meant to diverge later;
- an arbitrary limit whose real-world ceiling you could only estimate.

Never auto-apply anything the Rules section says to keep.

## Required Output

Report two tables with exactly these columns.

**Applied automatically (≥90%)**: changes already made, plus confident keeps.

```markdown
| Item | Location | Notes |
|------|----------|-------|
| `<symbol>` | `path:line` | Zero references repo-wide (verified). Removed. |
| literal `<value>` | `path:line` | Duplicates `<NAMED_CONSTANT>`; now references it. |
| `<TIMING>` | `path:line` | Debounce interval; arbitrary but intentional. Kept. |
```

**Needs your call (<90%)**: nothing has been changed yet.

```markdown
| Item | Location | Notes |
|------|----------|-------|
| `<constant>` | `pathA:line`, `pathB:line` | Identical declaration in 2 files; may be meant to diverge. Dedupe? |
| `<CAP>` | `path:line` | Threshold looks unreachable (estimated real limit). Remove? |
```

- **Item**: Exact declaration in backticks, or a short phrase for inline literals.
- **Location**: `path:line`; include every dedupe and drift location.
- **Notes**: In one sentence, identify the item, confirm usage, and give the verdict. In the second table, say what keeps you below 90%.

## Rules

When in doubt, it stays **live** — remove only what you have proven dead.

- A symbol used only in its own file may be unexported, not deleted; cross-file consumers require it to stay exported.
- Check tests before removing exports. Keep exports that cover non-trivial logic, or flag the trade-off.
- Keep intentional tuning values — animation timings, debounce intervals, sizes, minimums — and report them as arbitrary but intentional.
- Keep validation and guards that prevent crashes on corrupt or missing data.
- Treat uncertain dynamic access, reflection, constructed imports, public APIs, and framework entry points as live.
