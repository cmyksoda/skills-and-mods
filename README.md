# skills-and-mods

Agent skills for writing, design and clean code, plus two Claude Code mods for long sessions.  

The skills are `SKILL.md` folders, built and tested in Claude Code. skills.sh can install them
for other agents that read skills. writing-style, format-code, desktop-control and github-preview
run Python scripts. format-code also needs [uv](https://docs.astral.sh/uv/), and github-preview the `markdown`
module (`pip install markdown`). The mods need Claude Code.

## Skills

| Skill | What it does |
| --- | --- |
| [writing-style](skills/writing-style) | Writes and edits READMEs, docs, release notes, web copy and interface strings without the usual AI tells. Each draft goes through four gates: drafting, a deterministic checker, a fresh-eyes review and a change summary. It also has a pattern list, voice profiles, and a ladder that asks whether each interface string should exist at all. To finish setting it up, see [Making writing-style yours](#making-writing-style-yours). |
| [graphic-design](skills/graphic-design) | Designs pages, app screens and layouts. It checks the work twice against a list of design tropes, holds every piece to a set of baseline craft rules, and has references for type, color, layout, imagery, motion, copy, mobile and review. |
| [github-preview](skills/github-preview) | Previews drafts the way GitHub shows them, on one page you can open anywhere: a README, release notes and pull requests, in any mix. GitHub's Markdown stylesheet, a PR's commits and files changed, light and dark, and an Edit button on every text that renders as you type. |
| [desktop-control](skills/desktop-control) | Computer use on a KDE Plasma 6 Wayland desktop. It screenshots one monitor at a time, then clicks, drags, scrolls and types with the real pointer, so you can watch. Its `SKILL.md` lists what it needs. |
| [format-code](skills/format-code) | Reformats code for human readers, changing layout only, then proves with a token and AST equivalence checker that nothing else changed. |
| [prune-dead-code](skills/prune-dead-code) | Finds dead code, duplicated constants and arbitrary limits, applies the removals it's at least 90% sure of, and asks about the rest. |
| [remove-unnecessary-comments](skills/remove-unnecessary-comments) | Removes comments that restate the code, keeps the ones that explain why, and asks about the uncertain ones. |

format-code, prune-dead-code and remove-unnecessary-comments are meant to be used together before
a release. Nothing runs them for you: ask your agent for each one, in that order. Formatting goes
first, so its equivalence check runs before anything changes a token, and the comment review goes
last, so it only reads code that survived the prune.

## Mods

Mods are Claude Code plugins that hook into the session itself, through a `hooks/register.ts`
module. They need a Claude Code version with mod support.

- **[weekly-pace](mods/weekly-pace)** tells each session where the weekly usage limit stands,
  every 5 percentage points and every point from 90%, with what one point has cost this week.
  Agents keep full speed below 90% and start to pace from there. From 75%, one agent per step
  tells you the percentage. It needs Claude Code to report a weekly limit, and keeps its numbers
  in `~/.claude/plugins/data/weekly-pace`.
- **[coach](mods/coach)** is a side agent for long unattended sessions. `/coach on` to start, `/coach off` to end.
  Every 8 model steps, and less often while it has nothing to say, it reads the session and tells
  the main agent about wasted effort, a simpler route or a risk. The agent can answer back. Each
  look is one model request, read from the prompt cache.

## Install

Skills, with [skills.sh](https://skills.sh):

```sh
npx skills add cmyksoda/skills-and-mods --skill writing-style
```

Skills and mods, in Claude Code (each one installs on its own):

```sh
claude plugin marketplace add cmyksoda/skills-and-mods
claude plugin install writing-style@skills-and-mods
claude plugin install weekly-pace@skills-and-mods
```

## Making writing-style yours

writing-style comes with a docs voice and an empty author profile in
`references/voice-profile.md`. Ask your agent to teach it your voice (the skill's `teach-voice`
mode) and give it a few things you've written. It measures your habits, asks about the ones it
can't tell from the text, and fills in the author profile once you approve it.

To check your own writing, run `check_slop.py --profile author`. It reports habits writers often
use on purpose, such as dashes, fragments and groups of three, as information instead of scoring
them.

## Related projects

- [claude-code-usage-limits](https://github.com/ridelink0/claude-code-usage-limits) by ridelink0
  also tells Claude its 5-hour and weekly headroom, before every prompt, so it can plan work to
  fit. weekly-pace speaks only at set percentages, measures what a point costs, and keeps agents
  at full speed until 90%.
- [claude-coach](https://github.com/kam-l/claude-coach) by kam-l is a larger kit: tips in the
  status line, a review after each session, frustration detection, and an optional Sonnet advisor
  that reads the transcript every few minutes, shows you tips, and passes strong advice to Claude
  with your next message. coach does one thing, for long runs nobody is watching. It talks to the
  agent rather than to you, wakes the agent if it's idle instead of waiting for your next message,
  and lets the agent answer back. It builds on the idea of Claude Code's built-in "You should
  know" plugin.

## Credits

- **[avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing)** by Conor Bronsdon, ideas adapted in writing-style
- **[humanizer](https://github.com/blader/humanizer)** by Siqi Chen, ideas adapted in writing-style
- **[the-antislop](https://github.com/aplaceforallmystuff/the-antislop)** by Jim Christian, ideas adapted in writing-style
- **[anti-ai-slop](https://github.com/misbahsy/anti-ai-slop)** by the anti-ai-slop contributors, ideas adapted in writing-style
- **[no-ai-slop](https://github.com/petergyang/no-ai-slop)** by Peter Yang, ideas adapted in writing-style
- **[humanize](https://github.com/shir-danishyar/humanize)** by Shirhussain Danishyar, ideas adapted in writing-style
- **[tone-of-voice](https://github.com/kkarpushin/tone-of-voice)** by Konstantin Karpushin, ideas adapted in writing-style
- **[creative-writing-skills](https://github.com/haowjy/creative-writing-skills)** by Jimmy Yao, ideas adapted in writing-style
- **[clean-copy](https://paste.rachel.systems/ukogokijaz.md)** by Rachel ([@chaotictransfem](https://x.com/chaotictransfem)), the interface-copy ladder in writing-style
- **[Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)** by the WikiProject AI Cleanup contributors, ideas drawn on in writing-style
- **[Hallmark](https://github.com/Nutlope/hallmark)** by the Hallmark contributors, adapted in graphic-design and writing-style
- **[Impeccable](https://github.com/pbakaus/impeccable)** by Paul Bakaus, adapted in graphic-design and writing-style
- **[platform-design-skills](https://github.com/ehmo/platform-design-skills)** by ehmo, the source of graphic-design's mobile reference, by way of Impeccable
- **[prune-dead-code and remove-dumb-comments](https://github.com/lukeberrypi/skills)** by Luke Berry, the originals of prune-dead-code and remove-unnecessary-comments
- **[claude_code_computer_use_mcp](https://github.com/SebastianBaltes/claude_code_computer_use_mcp)** by Sebastian Baltes, the approach desktop-control is modeled on
- **[github-markdown-css](https://github.com/sindresorhus/github-markdown-css)** by Sindre Sorhus, the stylesheet github-preview bundles
- **[marked](https://github.com/markedjs/marked)** by Christopher Jeffrey and the MarkedJS contributors, the Markdown renderer github-preview bundles

Every skill built on someone else's work has a `credits.md` that says exactly what came from where.

## License

skills-and-mods is dedicated to the public domain under [CC0 1.0 Universal](LICENSE). Parts of
writing-style and graphic-design are adapted from projects under the MIT and Apache 2.0 licenses
and keep those licenses, and github-preview bundles two MIT projects unchanged. Each of the three
skills' `credits.md` says which parts, and the license texts are in its `licenses/` folder.

skills-and-mods isn't affiliated with Anthropic or with any of the projects above.

---

*This project was made with AI assistance. For more information, see [my AI usage statement](https://github.com/cmyksoda/cmyksoda/blob/main/AI_USAGE.md).*
