# Fresh-eyes review (Gate 3)

The structure comes from misbahsy/anti-ai-slop's reviewer brief, retuned for technical accuracy
(see `../credits.md`). A reviewer without the writer's transcript sees what the writer can't.

## Briefing the reviewer

Spawn a fresh subagent (a smaller, faster model is fine), and brief the reviewer kindly, as an equal. Give the reviewer:

- the source material or fact sheet, and for a polish, the original text
- the draft, with its path
- the Gate 2 checker output
- this file and `slop-patterns.md`
- who the piece is for and where it will appear, in one line

Don't give the reviewer your reasoning, your plan, or a list of what you fixed. Knowing the
writer's intentions makes a reviewer agreeable, and an agreeable review is worth nothing here.
Ask the reviewer to write the review to a scratch file outside version control and reply with the
verdict block.

## What the reviewer checks

Start from **fail**. The writer already thinks the draft is good, or it wouldn't have been sent.

**Damage first,** because it costs more to miss:

1. **Invention.** Every specific in the draft (number, version, date, name, button, path, claim
   of testing or compatibility) traces to the source. One that doesn't is blocking, with no
   exceptions. A bracketed `[needs: …]` is correct, never a defect.
2. **Technical accuracy.** A changed command, flag, path, version, button mapping or warning is
   blocking. So is a dropped warning or a softened safety step.
3. **Meaning drift.** Claims dropped, reversed or made stronger; hedges that carried real
   uncertainty deleted as filler.
4. **Hollowing** (in a polish): if the text shrank by more than about 40%, check what went
   with the slop.
5. **Voice damage:** a line that now sounds like a competent stranger instead of the writer, or
   a register mismatch (wiki text in a chatty voice, a personal post in a corporate one).
6. **Protected text changed:** quotes, credits and license wording, on-screen labels.

**Then slop:**

7. The checker's findings, taken as given. Don't re-litigate the score.
8. Patterns the checker can't see: self-labeling, arguing with no one, vague association, writing
   about the document. One instance is voice; three of the same device is a template.
9. **The Horoscope Test** on each paragraph: could anyone have written it, for anyone?
10. **The ear check:** read it as if aloud. Note any stretch that's metronomic or chopped.
11. **For a reader who needs to do something:** can a newcomer install and use it from this text
    alone? What would they still have to ask?

Point at text every time: quote the line and give its line number. A finding you can't quote is
a feeling, so drop it. Inventing findings to look thorough wastes a pass.

## The verdict block

```
VERDICT: PASS | FAIL
CHECKER: <score> (<per 1,000 words>, <band>)
WORDS: <source or original> -> <draft>
BLOCKING:
- [line N] <what's wrong> | "<quoted text>" | <the fix>
FIX:
- [line N] … | "…" | …
NOTE:
- [line N] … | "…" | …
UNVERIFIABLE:
- <claims the reviewer couldn't check against the source>
```

PASS means no blocking findings and nothing in FIX that a reader would notice. Report at most
eight findings in FIX and NOTE together, most important first.

## After the review

The writer applies the fixes in one batch, re-runs Gate 2, and stops after the second
verification pass. Anything unresolved goes into the Gate 4 summary, along with the verdict.
