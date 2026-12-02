---
name: remove-unnecessary-comments
description: Flag comments that merely restate the code instead of explaining why, remove the ones you are at least 90% sure of, and ask the user about the rest. Use when asked to remove unnecessary, redundant, or obvious comments, clean up comments, or invoke `/remove-unnecessary-comments [<number>|all]`.
---

# Remove Unnecessary Comments

Flag comments that say *what* the code already says; keep every comment that explains *why*. Remove the restatements you are at least 90% sure of; the user chooses on the rest.

## Invocation

| Command | Behavior |
|---|---|
| `/remove-unnecessary-comments` | Find the 10 lowest-value comments. |
| `/remove-unnecessary-comments <number>` | Find that many lowest-value comments. |
| `/remove-unnecessary-comments all` | Find every low-value comment. |

## Never Remove

Keep any comment that carries a *why* the code cannot convey:

- backports, compatibility, or version-specific behavior;
- infrastructure, deployment, or architecture;
- workarounds, gotchas, or non-obvious reasons;
- documentation, specifications, RFCs, or ADRs;
- bugs, issues, tickets, or contextual TODOs/FIXMEs;
- intent, trade-offs, or constraints.

When unsure, keep it. Flag only pure restatements.

## Workflow

1. Resolve the limit from the invocation (default 10).
2. Search source files; skip generated output, vendored dependencies, lockfiles, and documentation.
3. Rank candidates from most redundant to least.
4. Get each candidate's age with `git blame` (see Comment Age).
5. Rate your confidence in each verdict (see Confidence).
6. If the project is not under git, back it up first (`cp -a proj proj-backup-YYYY-MM-DD`) and tell the user where.
7. Remove every comment you are at least 90% sure is a pure restatement.
8. Present both tables below, then ask about the remaining candidates (see Feedback). Skip the question if none remain.
9. If yes, treat every remaining `Remove` item as approved. If no, ask `Remove` or `Keep` for each, naming it by its exact text, not its location.
10. Remove only the approved comments.
11. Run the project's lint and typecheck; fix anything the changes broke.

Delegate the read-only search to a fast, low-reasoning subagent when one is available: request at most the limit, each with exact path, line, comment text, and one to three adjacent code lines. Otherwise search directly.

## Confidence

90% means you would expect to be wrong at most once in ten such calls. A comment that restates the next line word for word clears the bar. Anything that might hint at intent, an edge case, a unit, or an ordering constraint does not, and neither does anything in Never Remove.

## Comment Age

For each candidate, run:

```bash
git blame -L <line>,<line> --date=relative -- <file>
```

Use the relative date; mark uncommitted lines `uncommitted`.

## Required Output

Present two tables with exactly these columns.

**Handled automatically (≥90%)**: removals already made, plus confident keeps.

```markdown
| Comment | Age | Why |
|---------|-----|-----|
| `// increment the counter` | 8 months ago | *Removed.* Restates `count++` verbatim. |
| `/** Returns the user id. */` | 3 weeks ago | *Removed.* Describes the function word by word. |
| `// debounce avoids hammering the API on each keypress` | 1 year ago | *Kept.* Explains intent, not mechanics. |
```

**Needs your call (<90%)**: nothing has been removed yet.

```markdown
| Comment | Age | Why |
|---------|-----|-----|
| `// sort before dedupe` | 2 months ago | *Remove.* Mostly restates the calls, but may mark a required order. |
```

- **Comment**: Include the exact comment text in backticks.
- **Age**: Use the relative `git blame` age.
- **Why**: In the first table, start with `*Removed.*` or `*Kept.*`; in the second, with `*Remove.*` or `*Keep.*`. Then give one short reason; in the second table, say what keeps you below 90%.

## Feedback

After presenting the tables, ask about the second one:

> **Remove all recommended?**
> - Yes, remove all recommended
> - No, I want to review each comment
