# Credits

`prune-dead-code` is adapted from the skill of the same name by Luke Berry (lukeberrypi).

- Original: https://github.com/lukeberrypi/skills/tree/main/skills/prune-dead-code
- Compared against commit `6c78d77`, the latest commit to touch that folder as of 2026-12-02.

The four candidate categories, the whole-repository verification, the rules and the report columns
are his. Everything not listed below is unchanged from the original.

## What changed here

- **Findings you are at least 90% sure of are applied automatically.** The original reports every
  finding and waits for approval before editing. Here only the rest are asked about. The
  description, the opening paragraph and the workflow steps were reworded to match.
- **A Confidence section.** It defines 90% as expecting to be wrong at most once in ten calls. It
  sends a finding to the user when a reference could not be resolved, a repo-wide search could not
  run, dynamic access or reflection or a public API or a framework entry point might reach it, a
  deduplicated copy may be meant to diverge, or an arbitrary limit's real ceiling was only
  estimated. Anything the Rules section says to keep is never applied automatically.
- **Projects without git are backed up first** (`cp -a proj proj-backup-YYYY-MM-DD`), and the user
  is told where the backup is.
- **Checks run before the report.** After the automatic changes, typecheck, lint and tests run. Any
  automatic change that broke something is reverted and moved to the approval table with the
  failure noted. Checks run again after the approved changes.
- **Two report tables** instead of one: "Applied automatically (≥90%)" lists the changes made plus
  confident keeps, and "Needs your call (<90%)" lists what has not been touched. The Notes column
  of the second table says what keeps the finding below 90%.
