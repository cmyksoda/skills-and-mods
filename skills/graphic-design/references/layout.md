# Layout

Adapted in part from Hallmark (MIT) and Impeccable (Apache-2.0, © 2025 Paul Bakaus), modified. See `../credits.md`.

Layout turns priority into reading order, grouping, rhythm and usable space.

## Grid and spacing

- One capped container. At 1440 wide, use a 64px gutter. At 1920 the gutters grow while the measure, the grids and the column counts stay put (cap the content around 1300–1500px).
- Twelve columns with a 32px gap work well. Place parts on columns so left edges line up.
- One spacing scale as tokens, on a 4px base: 2, 4, 8, 12, 16, 24, 40, 64, 96, 144. A raw length where a token exists is drift; allow at most three optical nudges.
- Group by meaning, with proximity before containers. Tight groups, generous separation.
- More space above a heading than below it, at least double.
- Vary the gaps between sections (around 120, 144 and 176px at 1440; 64px where the ground changes). Space is earned by mass: a 144px gap frames a 700px section and leaves a hole under a 200px one.
- `gap` for siblings, `minmax(0, 1fr)` for image-bearing grid tracks, `min-width: 0` on flex and grid children.

## Surfaces

Climb a ladder, and use different rungs in different places: whitespace, then a hairline, then a tinted well, then a card. A card takes a border or a shadow, never both. One radius per nesting level, concentric. One soft shadow at most, with offset and blur.

## Sections

- A section is one piece of the content shown at its best. It has a head and a body with **mass**: a visual about 360px or taller, a set of three or four across, a table or list of three or more rows, or a statement set at section size.
- A heading with a paragraph is a head block, not a section.
- The head is the heading alone by default. Add a line under it only when it tells the reader something the heading doesn't (the core flavor-text rule).
- Never more than two neighboring sections with the same skeleton. Never a zigzag of alternating image and text.
- A page usually wants six to nine sections.
- Some ways to compose a section body: a split (text beside a visual), a showcase (one big visual), an even grid, a bento of unequal tiles, rows, a table, figures (only when the numbers matter), steps (a real ordered list), a statement (one sentence at scale), a band (one line and an action), a form, a horizontal rail, a pinned visual while text scrolls, a switcher (tabs that swap content), an index (a dense list of names), a schedule (dated rows), an offer (the thing, its price and options).

## The hero

- **Size it to its content.** The headline, one line and the action must be visible at 1280×800 and 375×812. Use `dvh` or `svh`, never `vh`. If the hero is tall, let the next section peek in. A hero that pushes the content out of the first screen is one of the core tropes.
- Hero text: a headline of about seven words or fewer, one sentence of about twelve words or fewer at lead size, and one or two actions.
- The first screen is a thesis, not a header. Test it by asking: if someone left after one screen, what would they describe an hour later?
- Text beside a picture is the most common generated hero. Use it on purpose or try another: a full-bleed picture with text on its calmest part, a band about half the screen tall, type at poster scale (when asked), the action itself as the hero (a booking picker, a search box, a download row), or an index as the hero.
- At most two elements share one centered axis. Centered everything is a trope.

## Words

Soft budgets, not hard counts: about 80 words on any one screen, and the hero holds only its headline, its line and its actions. Pages about reading are the exception.

## Rhythm and the end

- Pace the scroll like a studio: vary density, scale, imagery and quiet inside one grammar. A dense passage earns a quiet one.
- Variation is not a goal in itself. One spacing rhythm and one set of components throughout.
- End on what the visitor came to do, not on a form.

## What a page is built around, by the visitor's job

Real sites in each category put the action in the nav using the job's own word (Book, Tickets, Shop, Listen, Start free). The hero shows the thing itself, and proof comes in the category's own form, never a generic band of numbers. Text beside a picture, a figure row, three steps and an email band is how software pages look, and almost nothing else.

| Job | Where the action lives | The category's own sections | How it ends |
| --- | --- | --- | --- |
| subscribe (newsletter, podcast) | in the hero, often as the hero; a podcast shows its latest episode and a play button | a sample issue as it arrives, who writes it, the archive as an index | a second field under the archive; the one job whose close may be an email field |
| book (restaurant, class, clinic) | a booking picker or the next free times, repeated beside the menu or classes | the room or food as a photo, the menu with prices, a timetable, how to find it, hours and address | hours, address, booking again |
| visit (shop, gallery, venue) | today's hours and the address in the nav or hero | what's on now as the lead picture, what's coming as dated rows, the shelves, getting there | visit details and address |
| attend (event, festival) | tickets in the nav from the first screen; the date and place are the headline | the lineup with names large, the days as a schedule, ticket tiers, venue and travel, questions | tickets again, or questions |
| buy (a product, a small shop) | the product with price and options, often the hero, with a sticky price bar | the range with prices, the product in use up close, how it's made, delivery and guarantee as plain facts | the offer again or new arrivals |
| try (app, game, desktop tool) | download buttons under the head, one per named platform | key art or the main screen captured from the real product, features as named moments in screens, platforms | download again beside one last screen; games stay short |
| sign up (software, API) | start free in the nav and hero, terms in one line; an install command may be the action | the product at work, what it does as named moments, a code sample, pricing, questions | the hero's action again, or the code sample; never a newsletter |
| hire (studio, freelancer) | plain contact in the nav and after the work | the work is the page: an index of projects with pictures, one opened as a case, what the studio does | contact details |
| join (club, community) | join, or "your first visit", in the hero | what a session is like, when and where, membership options, first-visit guidance | the first visit or membership options |
| listen (band, film, publication) | the new release or issue with listen or order buttons | the record, film or issue, dates with ticket links, earlier work as covers | the dates, or more of the catalog |

When the brief gives no content for a section, build it as a clearly replaceable sample that never states something a visitor could take as true (a price, a date, a name, a count, a review).

## Responsive

- Two breakpoints in rem (around 60rem for layout and 40rem for type), `clamp()` for continuous sizing, and media queries for discrete changes.
- Capability queries (`hover: hover`, `pointer: coarse`) for input, never width.
- Every composition stacks in reading order on small screens, and the DOM order matches the visual order.
- Clickable text never wraps: shorten the label, then `nowrap`, then collapse the row.
- `overflow-x: clip` on `html` and `body`, never `hidden` and never `100vw`.
- Logical properties throughout, with room for strings 30–40% longer in translation.
- **Adapt**, don't scale: a phone, a tablet, a TV, print and email each get their own answer. Content a phone never sees is a bug.

## Checks

- Scroll one screen at a time at 1440×900: does each screen have something big enough to be its reason?
- Squint: the hierarchy should still read.
- 320 to 1920 with no horizontal scroll, and nothing painted over text.
