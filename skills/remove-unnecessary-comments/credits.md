# Credits

`remove-unnecessary-comments` is adapted from `remove-dumb-comments` by Luke Berry (lukeberrypi).

- Original: https://github.com/lukeberrypi/skills/tree/main/skills/remove-dumb-comments
- Compared against commit `6c78d77`, the latest commit to touch that folder as of 2026-12-02.

The idea (flag comments that restate the code, keep every comment that explains why), the options
table, the Never Remove list and the table columns are his. Everything not listed below is
unchanged from the original.

## What changed here

- **Renamed** from `remove-dumb-comments` to `remove-unnecessary-comments`. The skill name, the
  title, the slash command and its options table use the new name, and the description says
  "unnecessary" where it said "dumb".
- **Comments you are at least 90% sure are pure restatements are removed automatically.** The
  original removes only what the user approves. Here the user decides only on the rest, and the
  question is skipped when none remain.
- **A Confidence section.** It defines 90% as expecting to be wrong at most once in ten calls. A
  comment that restates the next line word for word clears the bar. A comment that might hint at
  intent, an edge case, a unit or an ordering constraint does not, and neither does anything in
  Never Remove.
- **Projects without git are backed up first** (`cp -a proj proj-backup-YYYY-MM-DD`), and the user
  is told where the backup is.
- **Two report tables** instead of one: "Handled automatically (≥90%)" lists the removals made plus
  confident keeps, marked *Removed.* or *Kept.*, and "Needs your call (<90%)" lists the candidates
  not yet touched, marked *Remove.* or *Keep.* with what keeps each below 90%. The workflow steps
  are renumbered to fit.
