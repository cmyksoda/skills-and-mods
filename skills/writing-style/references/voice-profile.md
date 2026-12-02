# Voice profiles

<!-- writing-style:voice-schema 1 -->

Two voices live here: **author**, for anything the user will post under their own name, and
**docs**, for reference text. Pick one at Gate 1. The docs voice is ready to use. The author
profile starts empty: `/teach-voice` fills it from the user's own writing, and every change is
logged at the bottom. The docs voice scans under `--profile docs`, and the author voice under
`--profile author`.

---

## Author

**Use for:** anything the user will post under their own name, in the first person: blog drafts,
forum threads, release announcements, an About page or bio, replies they will send.
**Not for:** wiki articles, READMEs or release notes, unless the user asks.

**Status: empty.** Run `/teach-voice` with a sample of the user's own writing. Record the sample
sources and their size here, and mark every marker `inferred` or `confirmed <date>`.

### Measured

Fill from `check_slop.py --stats SAMPLE`.

| Measure | Value |
| --- | --- |
| Sentence length | mean, spread, coefficient of variation |
| Short (under 10 words) and long (over 25) sentences | shares |
| Sentences per paragraph | average |
| Contractions | per 100 words |
| First person ("I", "my", "me") and "you" | per 100 words |
| Parentheses | per 100 words |
| Exclamation marks, questions | per 100 words |
| Em dashes | count and rate |
| Emoticons and emoji | which, how many |
| Emphasis | italic and bold spans, and what they mark |
| Favorite openers | the top few |

### Markers

One line each, with a short example in the writer's own words (see `teach-voice.md`, step 4).

- **Openings:**
- **Person and honesty about their own life:**
- **Humor:**
- **Warmth and directness:**
- **Softeners, pet words, things never said:**
- **Emphasis:**
- **Asides and parentheses:**
- **Deliberate repetition or lists:**
- **Casual edges (profanity, comma splices):**
- **Formatting (headings, rules, lists, captions):**
- **Endings:**
- **Don't imitate** (tics, typos, inconsistencies):

### When you write as the author

- Use the markers lightly. One aside, and one emoticon at most, unless the user asks for more.
  Contractions, if the author uses them.
- Don't copy accidents: typos, a dropped word, a run-on the author would fix.
- The house bans (no em dashes, no "not X but Y") still apply to text you write, even if the
  author's own writing uses them, unless the user's brief says otherwise.
- Never invent the author's experiences, feelings, opinions, or the people in their life. Leave
  a slot instead: `[your reaction here]`.
- Keep their private life out unless it's in the brief.

### When you edit the author's writing

Run Gate 2 with `--profile author`. Their dashes, triads, fragments and asides stay. Fix only
what the user asked for, plus clear errors (a typo, a broken link, a wrong fact), and list each one.

---

## Docs

**Use for:** wiki articles, READMEs, release notes, store and app descriptions, install guides.
**Status: default.** To confirm it against the user's own finished docs, run
`scripts/calibrate.py` on them: every file should score clean under `--profile docs`.

- **Plain, neutral, present tense.** Readers come to install, use or fix something.
- **Person:** wiki articles in the third person ("Atlas is a Linux port of the Orbit engine"); README
  how-tos in the second person and the imperative ("Copy the `apps/atlas/` folder to …").
- **The lead sentence** says what it is, what it runs on, and whose work it builds on, with links.
- **Exact names:** buttons by their real names, paths in code, versions as tagged, menu labels as
  they appear on screen.
- **Tables for controls** (one column per controller), lists for settings and features. A
  bold-label list is right here.
- **Say each fact once.** Nouns and numbers instead of adjectives. No marketing words.
- **Problems stated plainly:** what fails, on what, and the workaround if there is one.
- **Credits** by public name and role, never an invented author.
- **Mechanics:** zero em dashes, the serial comma, American spelling, contractions are fine
  ("doesn't include any games"), full stops on sentences in lists, none on fragments.
- **Fixed wording:** if the project has set wording for credits, license or AI-assistance notes
  at the end of a README, never polish it.

### The wiki article shape

Match the wiki's own conventions first. When it has none, use this order:

1. An infobox template, if the wiki has one: title, image, type, author, version, license,
   download and source links.
2. A lead paragraph: the bold title, what it is, and what it ports or builds on.
3. Sections as the subject needs them, usually in this order: features, installation, controls
   (a table per screen), settings, known issues, planned features, changelog, credits, licensing.
4. Categories at the end, such as the one for the library it uses.

---

## Owned elsewhere

| Register | Lives in |
| --- | --- |
| Chat replies | the user's own instructions |
| Interface copy | `clean-copy.md` and `graphic-design`'s `references/copy.md` |
| Code comments, commit messages | the user's instructions and the project's conventions |

## Corrections log

Newest first. When the user corrects a voice ("I'd never say that"), fix the marker in place
above and add a line here: the date, what they said, and what changed.

- (none yet)
