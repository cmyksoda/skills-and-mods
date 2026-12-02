# Clean copy

Adapted from Rachel's clean-copy skill and rewritten with our own examples. See `../credits.md`.

For interface strings: labels, captions, hints, helper text, empty states, toasts, confirmations
and button text, on a page or in app code. Most bad interface copy reads fine. It just shouldn't
be on the screen, and polishing its tone only makes the wrong thing read better. So the first
question is whether the string should exist. How to word it comes second, in
`graphic-design/references/copy.md`.

## The ladder

Take each string down these rungs in order. Stop at the first one that fires.

1. **Would the user ever have wondered this?** If nobody would think to ask, the line doesn't
   answer a question. It plants one. A color picker captioned "the swatch shows the exact color
   that will be saved" makes people wonder whether swatches sometimes lie. Cut it.
2. **Does the caption add anything?** A caption earns its place only when the value means nothing
   without it. A "Download folder" field doesn't need "where your downloads are saved" under it.
   A bare "5" beside "Back up every" does need "days". That one stays.
3. **Does it rule out a failure instead of describing what happens?** That's the tell for copy
   written for the author's peace of mind:
   - **Scar tissue from a fixed bug.** "Sync now. Safe during playback; it no longer skips the
     current song." The second sentence exists because of a bug the user never saw, and now
     they have a worry they didn't arrive with. The fix for a fixed bug is the fix, not a
     caption about it. Fixed bugs belong in release notes.
   - **Defending a design decision.** "Settings are stored on this device on purpose."
   - **Hedging about something that works.** "Saving may look instant, but every change really
     is written to disk."
4. **Rewrite the offending part out. If nothing is left, delete the element.** Remove the hint
   attribute, the helper paragraph, the subtitle widget. A one-word stub left in its place is
   still clutter, and a hint doesn't need keeping just because the design had a slot for one.

## What survives

A string stays when the user can't act well without it:

- **A consequence, at the moment of choosing.** Under "Reset controller mapping": "Your custom
  buttons go back to the defaults." They need it before they press, and they can't guess it.
- **A scope or compatibility fact they can't see.** "Needs adapter firmware 2.1 or later." The
  toggle alone doesn't say whether it applies to them.
- **What an empty state means, and what to do next.** "No saved games yet. Finish a level to
  make one."
- **Units, scale or format** on a bare value: MB, seconds, YYYY-MM-DD.

Keep the consequence and cut the permission slip. Had the reset hint gone on with "Only use this
if a button stops working", that half goes: it tells the user when they're allowed to press a
button they can already see. A real precondition ("Unplug the adapter first") isn't a permission
slip. It stays.

## Working style

- **Read the string where it lives:** beside its label, its value, its button and the rest of the
  screen. Redundancy is invisible when a string is read on its own.
- **Cut whole clauses, not words.** Trimming "Leave this empty to use your account's default
  setting" to "Leave empty for the default" is a small win. Noticing that one sentence of a
  two-sentence hint does no work is the big one.
- **Put rare-state strings in their state.** A line that matters only offline, or only on the
  first run, belongs on that screen, not on the page all the time.
- **Don't rewrite copy that passes.** A clean string gets no edit.

## Report format

For a batch (`/clean-copy`, or `/audit` on interface strings), one row per finding:

| Where | Now | Change | Rung |
| --- | --- | --- | --- |
| `src/settings.c:212` | "Download folder: where your downloads are saved" | "Download folder" | 2, restates the label |
| `ui/sync.qml:40` | "…it no longer skips the current song." | cut | 3, scar tissue |

Strings that pass aren't listed; give their count in one line at the end.
