# Typography

Adapted in part from Hallmark (MIT) and Impeccable (Apache-2.0, © 2025 Paul Bakaus), modified. See `../credits.md`.

## Choosing faces

- Choose faces the way you'd choose objects from the subject's world: by their shape and color on the page. A face's name, its reputation or a subject association ("books want a serif", "tech wants a mono") is not a reason.
- Set the real headline in two or three candidates side by side and look before deciding.
- **Two families at most** (display and body; one family may do both). A third is an outlier with exactly one role: a wordmark, a headline figure, or code.
- **Three weights at most** across the page, picked as extremes (300 beside 800, or 400 beside 700).
- A wordmark may take its own face. A product page whose wordmark is the body face at 600 is the undesigned default.
- **Operate and Read surfaces** are different: one family is often right, and a well-tuned system stack is fine for apps and native UI.
- Fonts come from Google Fonts or Fontshare (free for commercial use). Use a foundry face only after the user confirms its license.

### The reach-for-first list

Every model reaches for these first, so they read as unchosen. Naming one anyway needs a reason no other face could satisfy, and a subject association never counts.

- **Sans:** Inter (above all as display), Roboto, Open Sans, Lato, Montserrat, Poppins, Source Sans, Nunito, Raleway, Work Sans, DM Sans, Plus Jakarta Sans, Space Grotesk, Instrument Sans, Geist, Mona Sans, Hubot Sans, Outfit, Syne, IBM Plex
- **Serif:** Playfair Display, Cormorant, Fraunces, Instrument Serif, Recoleta, DM Serif, Lora, Crimson, Newsreader, and Merriweather or Georgia as a body serif
- **Display and mono:** Bebas Neue, Unbounded, Space Mono, Courier New
- **System faces** (Arial, Helvetica, system-ui) as the display voice of a page that has a world of its own

Neither source's "use these instead" list is safe on its own, because each recommends faces the other calls reflexes. Treat alternatives as a starting point and look. Some less-reached-for directions: roman serifs (EB Garamond, Cardo, Alegreya, Piazzolla), high-contrast serifs (Gloock, Libre Bodoni, Besley), slabs (Arvo, Hepta Slab, Solway), groteskes (Rethink Sans, Albert Sans, Hanken Grotesk, Figtree, Onest), geometric (Lexend, League Spartan), rounded (Inclusive Sans, Varela Round), condensed (Antonio, Teko), mono (Fragment Mono, Red Hat Mono, JetBrains Mono, Azeret Mono), pixel (VT323, Pixelify Sans, DotGothic16), handwritten (Shantell Sans, Caveat).

## Scale and display

- A 1.25 ratio from a 16px body works for pages. Apps use a fixed rem scale at 1.125–1.2.
- Rough roles at 1440 wide: hero up to 6rem, a long hero or statement around 60px, section heads around 52px (a section head under 40px is the most common reason a page looks unfinished), item titles 25px, lead 21px, body 16px, labels and captions 14px.
- Poster-scale type only when the brief asks for it.
- Display tracking: -0.02 to -0.04em on regular widths, 0 to -0.015em on condensed or heavy faces. Never tighter than -0.04em.
- Display line-height 1.0–1.15 (1.2 reads as inherited). An uppercase head that can wrap never goes under 1.0.
- Headline length: up to about 50 characters at display size; 51–90 drops a size or splits at the sense break; past 90, rewrite it.
- Heading measure in `ch` on the element: h1 around 20ch, h2 around 30ch, h3 around 40ch.
- Display heads get `overflow-wrap: break-word; min-width: 0` so long words can't break the layout.

## Body and labels

- Body 16px minimum, line-height 1.5–1.65, measure 45–75ch. Long-form prose sits at 1.65–1.75 and 60–75ch. Tune leading against measure: wider lines need more.
- Never set body text in all caps, never justify without `hyphens: auto`, and never track body past 0.05em.
- Paragraph spacing or a first-line indent, not both.
- Labels, captions, table heads, tags and nav links use the body face (or the system's label face), a step smaller, in sentence case and untracked. One small uppercase label where one is genuinely needed is fine. Track it at 0.05em or less, and never put it above a heading.
- Mono only for code, figures and measurements, or when mono is truly the subject's material.
- Light text on dark gets slightly more line-height and a touch more tracking. Judge the weight by eye: thin strokes fade on dark, while heavy ones bloom.
- Floors: no running text under 12px and no functional text (links, buttons, labels, table cells) under 11px.

## Details that ship

- `text-wrap: balance` on headings and short centered blocks, `pretty` on body. Hard `<br>` only between phrases, checked at every width.
- Avoid a lone word on a paragraph's last line, and heads that end on a stub.
- `font-variant-numeric: tabular-nums` on figures that compare.
- Curly quotes, a true ellipsis (…), true apostrophes, and a non-breaking space inside unit pairs (`12 kg`).
- Loading: only the weights used, `font-display: swap`, a metric-matched fallback (`size-adjust`, `ascent-override`, `descent-override`, `line-gap-override`), `font-synthesis: none`, variable fonts and self-hosting where possible.
