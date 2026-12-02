# Review

Adapted in part from Hallmark (MIT) and Impeccable (Apache-2.0, © 2025 Paul Bakaus), modified. See `../credits.md`.

## Critique (the design)

Start with the **specificity verdict**: does this feel authored for this subject, or interchangeable with anything in its category? Then:

1. What's working: two or three things, specifically.
2. Priority issues: three to five, each with its severity, why it matters, and the fix.
3. Anything from `slop-tropes.md` that slipped in.
4. Questions worth asking the user, last.

**Severity:** P0 blocks the task; P1 is a major difficulty or an accessibility failure, to fix before shipping; P2 has a workaround; P3 is polish. Keep P3s few, since a long tail of small issues buries the ones that matter.

For interfaces, score Nielsen's ten heuristics 0–4 each, honestly. A 4 means genuinely excellent, and most real interfaces land between 20 and 32 out of 40.

1. visibility of system status
2. match with the real world
3. user control and freedom
4. consistency and standards
5. error prevention
6. recognition over recall
7. flexibility and efficiency
8. aesthetic and minimal design
9. error recognition and recovery
10. help and documentation

Flag any decision point showing more than four options at once.

Walk the page as two or three of these people, and name exactly what breaks for each:

- an impatient power user
- a confused first-timer
- someone using a screen reader or keyboard only
- a deliberate stress tester
- a distracted person on a phone

## Audit (the code)

Score five areas 0–4 each, for a total out of 20: accessibility, performance, theming (tokens, no stray literals, dark mode), responsiveness, and implementation integrity (states, semantics, no hacks). Then list findings by severity, with location, impact and the fix, plus what's done well. Verify each finding before reporting it; never pad the list with guesses.

## Fresh-eyes review

For a big page, a reviewer without the builder's transcript sees what the builder can't. Brief a Sonnet subagent kindly and as an equal. Give it the rendered screenshots or the file paths, the plan's thesis, and this file plus `slop-tropes.md`. Ask it to:

- report at most eight findings, one line each, and fix nothing
- answer whether the page is as finished as a strong reference in its category, in a composition of its own
- for custom work, say whether it's **seen before** (reads as a template), **clean** (something on the page has no job) or **carried** (the idea lives only in the hero)
- end with one disposition: **recapture** (the screenshots are wrong), **rebuild** (the direction failed), **fix** (apply the findings in one batch and look again), or **ship**
- write its findings to the project's `project-notes/scratch/` and reply with a short summary
