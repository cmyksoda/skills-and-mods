# Slop patterns

Adapted from the sources in `../credits.md` and merged with a core list of copy rules. Every
entry is paraphrased; no source's example text is copied. Items tagged **[core]** come from that
list (also in `graphic-design/references/slop-tropes.md`) and are never pruned.

## How to use it

- Recall the whole list at Gate 1, and check the draft against it again at Gate 3.
- **⚙** marks what `scripts/check_slop.py` finds. Everything else needs a reader.
- Weights in the checker: **floor +3** (fix it), **reflex +2** (fix it or defend it),
  **finish +1** (polish), **info 0** (look, then decide).
- **Structure beats vocabulary.** Word habits change with every model generation (Wikipedia's
  own list shows "delve" fading by 2025 while newer words rose), but staging, puffery and
  borrowed authority have lasted. One word is weak evidence. A cluster is a pattern.
- **Instead,** use the subject's own nouns: the version, the button, the file path, the number.

## Tier 1A: tell words ⚙ (+1 each, +2 more for three or more in one paragraph)

Figurative senses only. The literal sense is always fine.

| Word | Plain fix | Fine when |
| --- | --- | --- |
| delve, deep dive, dive into | say what was looked at | never needed |
| tapestry, symphony | name the mix or the parts | a real tapestry |
| testament to, stands as a testament | say what it shows | never needed |
| underscore (verb) | "shows", or cut it | the `_` character |
| pivotal, transformative, game-changer | say what changed | never needed |
| realm, landscape | name the field | scenery, landscape mode |
| beacon, embark, journey | say what it does, what started, what happened | a real trip |
| foster, garner, bolster | help, get, support | foster care |
| intricate, meticulous | say what's complicated, or what care was taken | |
| vibrant, bustling, nestled | name the color, the activity, the place | |
| boast | "has" | a person bragging |
| showcase | "show" | a showcase event |
| seamless, effortless | say what needs no extra step, or how many steps | |
| interplay, enduring | say how they affect each other, or how long | |
| ever-evolving, at its core | say what changed and when; cut the frame | |
| cutting-edge, state-of-the-art, next-generation, world-class, best-in-class | say what's new | quoted text, or a claim with a measurement behind it |
| groundbreaking, revolutionary | say what it does differently | |
| supercharge, empower, elevate, unleash, unlock potential | say what the reader can now do | unlocking a level in a game |
| robust (docs: info) | say what it survives | a measured technical property |

## Tier 1B: clarity edits ⚙ (+1)

These aren't tells (Wikipedia notes people write "in order to" more often than models do).
They're simply better writing.

utilize → use · leverage (verb) → use · in order to → to · due to the fact that → because ·
spearhead → lead · paradigm → say what changed · holistic → whole, or name the parts ·
multifaceted → name the facets · actionable insights → say what to do · facilitate → help or let
(docs: info) · commence → start · ascertain → find out · endeavor → try · at this point in time →
now · prior to → before · in the event that → if · with regard to → about · is able to → can ·
a wide range of → name them, or give the count

**"Follow" [core]** ⚙, in every form and every sense ("the camera follows", "the cache follows the
config", "followed by", "as follows"). Readers find it ambiguous: it can mean comes after, moves
with, obeys or imitates. Say what actually happens: "moves with", "comes after", "then", "uses",
"matches", "here are".

## Tier 1C: cluster words ⚙ (+1 each, only when two or more share a paragraph)

Ordinary alone, a tell in company: harness, navigate, streamline, resonate, nuanced, crucial,
myriad, plethora, encompass, reimagine, cultivate, illuminate, cornerstone, paramount, poised,
burgeoning, nascent, quintessential, overarching, quietly, enhance, valuable, notably,
additionally, comprehensive, highlight (verb), key (adjective), dynamic, innovative, compelling,
remarkable, significant, profound, renowned, unparalleled, unprecedented, invaluable, align
with, ecosystem, curated.

## Tier 2: structure and staging

### Floor (+3)

- **"Not X, but Y" [core]** ⚙, with its cousins "it's not just X, it's Y", "X isn't Y, it's Z",
  "not only X but also Y", "less about X, more about Y", "no X, no Y, just Z", and the same move
  split across two sentences. Keep a contrast only when the reader really holds the negative half
  ("Use FAT32, not exFAT" is an instruction) or both halves carry information.
- **Colon-then-reveal [core]** ⚙: a short setup, a colon, a punchline ("The fix: patience.").
  Labels ("Note:", "Requires:") and real lists are fine.
- **Stock phrases [core]** ⚙: worth noting, honest caveat, let's dive in, in today's …, whether
  you're X or Y, gone are the days, say goodbye to, in summary, moreover.
- **Scare quotes [core]** (⚙ lists short quoted phrases as info): quotation marks only for real
  quotations and on-screen labels.
- **Clever over plain [core].** A pun is a second-draft move, at most once a piece.

### Reflex (+2)

- **Significance staging** ⚙: plays a vital role, leaves a lasting mark, setting the stage for,
  marks a new chapter, the future looks bright, only time will tell, despite these challenges.
  State what happened and let the reader judge. A project's plain "Known issues" and "Planned
  features" sections are fine; the formula is the problem, not the mention of problems.
- **Trailing -ing riders** ⚙: a sentence that ends ", highlighting …", ", ensuring …",
  ", reflecting …", ", showcasing …". Cut the tail, or make it its own claim with a source.
- **Borrowed authority** ⚙: experts say, studies show, it is widely regarded, some critics. Name
  the source, or cut the claim. A missing citation alone isn't a tell.
- **Throat-clearing and performed candor** ⚙: here's the thing, let's be honest, to be frank,
  picture this, without further ado, have you ever wondered. Start with the first fact.
- **Performed insight** ⚙: let that sink in, read that again, that's not nothing, here's where
  it gets interesting.
- **Infomercial hooks** ⚙: "The catch?", "The result?", "The best part?" as a setup line.
- **False ranges** ⚙: "from X to Y, and everything in between". Name what's covered.
- **Self-labeling.** "This is the clever part." Let the content earn the label.
- **Arguing with no one.** "To be clear," or "I'm not saying" when nobody said it. (A writer who
  says "Don't get me wrong" in their own voice can keep it.)
- **Planted worry** ⚙: reassurance about a problem the reader never had: don't worry, rest
  assured, nothing to worry about, or a line insisting that something works. It makes them wonder
  whether it doesn't. Keep one only where readers really do stop and wonder (a black screen while
  firmware flashes), and then state the fact plainly. "This is normal" is ⚙ too, at +1 and info
  in docs.
- **Scar tissue.** A line about a bug that's already fixed ("it no longer deletes the folder") or
  a design choice nobody questioned ("kept on this device on purpose"). Readers don't share the
  author's memory of the bug. Fixed bugs belong in release notes and changelogs, where they're fine.
- **Permission slips.** Telling readers when they're allowed to use something they can already
  see: "only use this if…". Keep the consequence, cut the permission. A real precondition
  ("unplug the adapter first") stays. For interface strings, `clean-copy.md` has the full ladder.
- **Fabricated precision.** An exact figure with no source. Gate 3 checks every number against
  the fact sheet.
- **Vague association.** "is associated with", "is connected to", "is linked to" standing in for
  the real relationship. Say "wrote", "maintains", "depends on", if the source says which.

### Finish (+1)

- **Copula avoidance** ⚙: serves as, stands as, functions as, acts as. Use "is" and "has".
- **Hedge stacks** ⚙: could potentially, might possibly. Keep one hedge, or none if nothing is
  uncertain.
- **Trailing affirmations** ⚙: "and that's a good thing", "which is exactly what you want".
- **Writing about the document** instead of the subject: "this article will cover", "the table
  below compares". Fine in changelogs and release notes.
- **A heading restated** as the first sentence below it.

## Tier 3: rhythm and punctuation

### Punctuation limits

- **Em dashes: zero [core]** ⚙, along with en dashes used as dashes and `--`. Use a comma, a
  period or parentheses. En dashes in ranges (2013–2017) are fine. The checker reports a rate
  per 100 words. Exceptions: notes under a style guide that asks for em dashes, and the
  author's own writing under the `author` profile. Wikipedia now files dash overuse as a historical sign, because the newest
  models avoid dashes, so this is house style rather than detection.
- **Spaced hyphen as a dash** ⚙ (+1): fine as a title separator ("Atlas - Deluxe Edition"),
  otherwise a comma.
- **Exclamation marks:** none in docs except a real warning. An author's own voice may use a few.
- **Quotes:** curly quotes and a true ellipsis in page copy (`graphic-design` copy rules). In
  wikitext and Markdown source, straight quotes are normal. Neither is a tell.

### Rhythm ⚙

- **Metronomic sentences** (+2): five or more sentences, a mean over 10 words, and a coefficient
  of variation under 0.25. Real prose usually lands between 0.4 and 0.8.
- **Staccato runs** (+2 in prose, info in docs): three or more sentences of five words or fewer
  in a row ("Fast. Simple. Free."). Steps in a procedure are exempt.
- **Same opener three times running** (+1, info in docs), unless the repetition is deliberate.
- **Rule of three, repeated** (+1 in prose): two or more triads in one paragraph. Keep three items
  when there are three.
- **Uniform paragraphs** (+1): every paragraph the same number of sentences.
- **Varying rhythm the right way:** write sentences of different lengths. Chopping ordinary
  sentences into fragments is a fingerprint of its own.

## Tier 4: formatting ⚙ partly

- **Bold overuse** (+1): more than three bold spans in one paragraph. Bold one thing per
  section at most. A wiki's bold title in the lead sentence is the convention.
- **Inline-header lists** (+2 in prose, info in docs): every bullet opening with a bold label and
  a colon. Right for settings and credits lists; in an argument, write sentences.
- **Emoji in headings or as bullets [core]** (+2, +1).
- **Heading density** (+1 in prose): more than three headings in under 300 words.
- **Heading case and labels:** match the place. Wikis and READMEs use plain labels readers
  scan for ("Controls", "Installation"); elsewhere, a heading says what the reader gets.

## Leftovers ⚙ (+3)

Chatbot residue (I hope this helps, great question, let me know if, as an AI), knowledge-limit
disclaimers, unfilled placeholders (`[Your name]`, `2026-XX-XX`, TODO, TBD), chatbot citation
markup and AI-tool URL parameters. A deliberate `[needs: …]` in a draft for the user is flagged too,
so it can't ship by accident; list it in Gate 4.

## Honesty (Gate 3, never ⚙)

- Every number, version, date, button and path traces to the fact sheet or the source.
- No invented users, testers, downloads, stars, reviews or quotes.
- Nothing claims hardware testing, compatibility or a fix the source doesn't state.
- Credits name real people only, by the public names they use.
- A known problem is stated plainly, without spin and without apology.

## When not to act

- Text written before 2022-11-30. Tells there are coincidence.
- Quotations, titles, proper names, and passages that discuss a phrase.
- A literal technical sense: "test harness", "navigate the menu", "landscape mode", "the
  npm ecosystem", "the key to press", "robust" when it's measured.
- Safety absolutes: "Always back up your data first" stays.
- The author's own writing (`--profile author`), unless they ask for a scrub.

## What each profile relaxes

| Rule | prose | docs | notes | author |
| --- | --- | --- | --- | --- |
| dashes | +3 | +3 | info | info |
| robust, facilitate | +1 | info | info | +1 |
| staccato, same opener, triads | scored | info | info | info |
| inline-header lists | +2 | info | info | info |
| "not X but Y", colon reveal | +3 | +3 | +3 | info |
| trailing -ing rider | +2 | +1 | +1 | +2 |
| "when it comes to", "at the end of the day" | +2 | info | info | +2 |
