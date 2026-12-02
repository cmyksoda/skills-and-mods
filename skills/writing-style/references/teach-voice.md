# /teach-voice

How to learn, confirm or refresh a voice in `voice-profile.md`. The shape comes from
Impeccable's `init` interview and Hallmark's "ask once", with the extraction list from
shir-danishyar/humanize and the patterns-versus-problems rule from haowjy's style analysis (see
`../credits.md`). Measure first, then ask, then write only what the user confirms.

## 1. Read what exists

- Open `voice-profile.md`. If the profile is **confirmed**, ask only what's stale or missing,
  and don't reopen settled markers without a reason.
- Name the register being taught: the user's own voice, a new one (say, release threads on a
  forum), or docs.

## 2. Gather samples

- Use only writing that is **the user's**: their blog or posts, messages they paste, anything
  they point at. Never your own drafts, and never READMEs or notes that an agent wrote or heavily
  edited, since those carry the agent's habits.
- About 150 words is the bare minimum, and 1,000 or more per register is better. Separate
  registers get separate samples.
- Before-and-after pairs (your draft next to the user's edit of it) are the best calibration
  data there is. Ask whether the user has any.
- Private material stays private: measure it, quote nothing personal into the profile, and keep
  relationships and health out of it.

## 3. Measure

```sh
python3 <skill-dir>/scripts/check_slop.py --stats SAMPLE.md
```

It reports sentence length and spread, the short and long shares, contractions, first and second
person, parentheses, exclamation marks, questions, semicolons, dashes, emoticons, emphasis and
favorite openers. Numbers beat impressions; put them in the profile's table.

## 4. Read for the markers

For each, note what the writer does and one short example in their own words:

1. **Sentence mix:** fragments, long winding sentences, one-line paragraphs.
2. **Punctuation:** dashes, semicolons, parentheses, ellipses, exclamation marks, and how often.
   Someone who never uses semicolons should never get them.
3. **Transitions:** how they join ideas ("But", "So", "Anyway", "Now", or nothing at all).
4. **Formality:** contractions, slang, profanity, how they open and sign off.
5. **Humor:** what kind (self-deprecating, hyperbole, deadpan), where it lands, what's never a joke.
6. **Warmth and directness:** how they deliver a verdict, a warning or a complaint.
7. **Formatting habits:** headings, rules, lists, bold, italics, captions, emoticons.
8. **Pet words and things they never say.**

**Patterns versus problems.** A habit the writer would want copied goes in the profile. A tic,
typo or inconsistency (the same phrase in every post, a word they always misspell) goes in a
short "don't imitate" note instead. Ask whether the writer would want it reproduced.

## 5. Ask, at most three questions a round

Send one message with up to three numbered questions and a "go ahead" exit, for example:

1. Which of these markers should I use when writing *as* you, and which should I only keep when
   editing your text?
2. Anything you'd never say, or a word that makes you wince?
3. Where will I write in this voice: blog drafts, forum threads, release posts?

> Or say **go ahead**, and I'll use what I measured and mark it all as inferred.

If the user says "go ahead", or nobody can answer, label every unconfirmed marker "inferred" and
say so in the first line of the reply.

## 6. Write the profile

- Show the proposed section, or a diff of it, before saving. **Never overwrite a profile
  silently.**
- Mark the status (`inferred` or `confirmed <date>`), the sample sources and their size.
- Keep the profile short enough to take in at one read. A writer who needs to keep it open while
  drafting is being over-prescribed.
- Add a line to the corrections log.

## 7. Try it

Write one short paragraph in the voice, on a subject the user picks, and ask whether it sounds
like them. Every "I'd never say that" is a correction: fix the marker in place and log it.

## Done when

- `voice-profile.md` holds the updated section, with its status and date.
- The corrections log has today's line.
- The reply lists what was captured, what stays inferred, and the next sensible step.
