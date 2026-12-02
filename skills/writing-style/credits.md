# Credits

`writing-style` merges a core list of copy rules with ideas from the open projects below. Everything
here is rewritten in our own words. No source's example passages are copied, partly because
several of them reproduce Wikipedia text under a license that isn't theirs to change.
`scripts/check_slop.py` is new code; its word lists are our own selection, informed by the sources.

## The core list

The core list is by cmyksoda (the repo author), first written 2026-10-08, and kept in
`graphic-design/references/slop-tropes.md`. Its copy items are tagged **[core]** in
`references/slop-patterns.md` and are never pruned.

## Projects adapted

| Project | Read at | License | What we took |
| --- | --- | --- | --- |
| [conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) | `9cd0721` | MIT, © 2026 Conor Bronsdon | the editing contract (source as data; candidate, finding, edit; protected content; the no-op rule), the never-inject list, tiered word lists, the technical-context exceptions and the profile tolerance table, rhythm thresholds |
| [blader/humanizer](https://github.com/blader/humanizer) | `0ef9fe5` | MIT, © 2025 Siqi Chen | staging tells first and words last, "weak alone" weighting, a writer's sample overriding the rules, the provenance rule for text before 2022-11-30 |
| [aplaceforallmystuff/the-antislop](https://github.com/aplaceforallmystuff/the-antislop) | `f123fdc` | MIT, © 2026 Jim Christian | the Horoscope Test, the idea of a points-based score, staccato and fabricated-precision tells |
| [misbahsy/anti-ai-slop](https://github.com/misbahsy/anti-ai-slop) | `1b7d68f` | MIT, © 2026 anti-ai-slop contributors | the gate loop with an independent reviewer who starts from fail, the two-pass stop, the "What changed" summary, `slop-ignore` suppression comments, calibrating against known-good text |
| [petergyang/no-ai-slop](https://github.com/petergyang/no-ai-slop) | `000650b` | MIT, © 2026 Peter Yang | the minimum effective edit, the detect boundary (name patterns, never guess authorship) |
| [shir-danishyar/humanize](https://github.com/shir-danishyar/humanize) | `024aa19` | MIT, © 2026 Shirhussain Danishyar | the voice extraction list (sentence mix, punctuation, transitions, formality, quirks) and editing the profile in place after a correction |
| [kkarpushin/tone-of-voice](https://github.com/kkarpushin/tone-of-voice) | `9bc0bf8` | MIT, © 2026 Konstantin Karpushin | measuring a voice with a script instead of by eye, and the corrections log |
| [haowjy/creative-writing-skills](https://github.com/haowjy/creative-writing-skills) | `1cb520f` | Apache-2.0, Jimmy Yao (haowjy) | patterns versus problems, the brevity test, and treating word lists as taste rather than detection |
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | `4f6a46c` | MIT, © 2026 Hallmark contributors | "ask once", with a "go ahead" opt-out |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | `02523ae` | Apache-2.0, © 2025 Paul Bakaus | the interview mechanics in `teach-voice.md`: scan first, three questions a round, confirm inferences, never overwrite silently, a completion check, a schema comment |
| [clean-copy](https://paste.rachel.systems/ukogokijaz.md) by Rachel ([@chaotictransfem](https://x.com/chaotictransfem)) | 2026-12-02 | none stated | the "should this exist?" ladder for interface strings (planted worries, captions that restate a label, scar tissue from fixed bugs, deleting the element when nothing is left), what survives, permission slips, reading a string in place, and the `file:line` report; all in `references/clean-copy.md`, rewritten with our own examples, plus three entries in `references/slop-patterns.md` |

The full license texts are in `licenses/`. Ideas adapted from the two Apache-2.0 projects were
modified: rewritten, condensed and merged with the rest. This skill isn't affiliated with or
endorsed by any of these projects or their authors.

## Wikipedia

[Wikipedia:Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), by
WikiProject AI Cleanup contributors, read at revision 1382688615 (2026-10-29). Its text is
CC BY-SA 4.0, so nothing is copied. We drew on its ideas: patterns are signs, not proof; human
writing uses more "is", "has" and "in order to"; vocabulary dates while structure lasts; em-dash
overuse is now a historical sign.

## Left out on purpose

The sources ship far more: Node and Python detectors, CI actions, corpora, cross-model graders,
third-party AI detectors that send text off the machine, and a "refresh" step that edits a skill
from a fetched web page. None of it is included. The skill makes no claim about detecting or
evading AI detection; it's about writing well.

## Brief versus reality

Some secondhand descriptions of these sources are wrong:

- humanizer has no "burstiness" rule and no "one em dash per 300 words" limit. It bans dashes
  outright unless a writing sample uses them. (This skill's own rule, zero in text it writes,
  applies anyway.)
- avoid-ai-writing's Tier 2 is a word list, not structural tropes, and it has three modes, not two.
- the-antislop's score bands are 0 to 5 "low risk", 6 to 12 medium and 13 or more high. The
  "0 to 2 is clean" band here is our own, calibrated on the author's finished pages.
- petergyang/no-ai-slop is two Markdown files with no pipeline; the multi-gate pipeline is
  misbahsy/anti-ai-slop's.
- lout33/writing-style-skill has no onboarding flow and no license file, so nothing of it is used.
- Impeccable's `teach` is now an alias for `init`, which records product facts rather than voice.
