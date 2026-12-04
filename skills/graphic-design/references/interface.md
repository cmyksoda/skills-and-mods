# Interface

Adapted in part from Hallmark (MIT) and Impeccable (Apache-2.0, © 2025 Paul Bakaus), modified. See `../credits.md`.

## Modes

Choose the mode from the surface being made, not from the product.

- **Persuade** (landing, marketing, pricing). The opening makes the offer intelligible and desirable, shows a clear action in its working form (an airline's route-and-dates search, not a decorative link), and demonstrates something only this subject can prove. The subject's world carries the page. A world reduced to an accent on a neutral template is the category default with a sticker on it.
- **Operate** (apps, dashboards, tools). The bar is earned familiarity; the failure is strangeness without purpose. The subject's world lends exactly four things (type, palette, density and one signature move) and never the layout, the navigation model or the controls. A gray screen with one accent is the category default without the category's polish.
- **Read** (docs, articles, notes). The world owns the frame (masthead, rail, ground, openers, code and table styling). The reading column stays calm at 60–75 characters and about 16px. Mono is for code and parameters, never the running text or the headings.
- **Experience** (portfolios, galleries, games). The work leads, and the interface steps back.

Native Android and iOS apps follow their platform first: see `mobile.md`.

## App screens

- One family is often right, on a fixed rem scale (ratio 1.125–1.2).
- Restrained color is the floor. The accent marks the primary action, the selection and state, nothing else. A second neutral sets sidebars and toolbars apart.
- Standard controls always. A screen an engineer couldn't build from the platform's standard components is a picture of the tool, not the tool.
- Controls are 32–40px tall in apps (with the hit area expanded to 44px) and 44–52px on marketing pages.
- Motion stays at 150–250ms, with no page-load sequences.
- Skeletons where the shape is known. Empty states that teach the interface.
- Overlays escape clipping containers: use `<dialog>` and the Popover API, and keep `overflow: hidden` away from anything with a menu inside.
- Avoid decorative motion, inconsistent components, display faces in labels, reinvented affordances for standard tasks, heavy color on inactive things, and a modal as the first thought.

## States

Every interactive element has all of these, designed on purpose:

| State | Notes |
| --- | --- |
| default | real content, not lorem ipsum |
| hover | one signal, only on interactive things |
| focus | `:focus-visible`, instant, 3:1 against what it sits on, drawn with `outline` (inset on inputs) |
| active | a visible press, which stands in for the browser's tap highlight (set it `transparent`) |
| disabled | three channels: reduced opacity, `cursor: not-allowed`, and the native attribute |
| loading | the label stays, a spinner after 150–300ms |
| error | what failed and how to recover, tied to the field |
| success | silent when the result is visible |

Data regions also need their loading, empty, error and full states.

## Forms

- Persistent labels; placeholders are examples only.
- The border width stays constant across states, and focus uses `outline`, never `border`.
- An input matches the height of the button beside it.
- A helper-text slot reserves `min-height: 1lh`, so errors don't make the layout jump.
- Validation ties messages with `aria-invalid` and `aria-describedby`. Required fields say so in words and with `aria-required`, never by color alone.
- Undo beats a confirmation dialog.

## Accessibility

- `lang`, a `<title>` and a meta description on every document.
- Heading levels step down one at a time.
- Meaningful images get `alt`; decorative ones get `alt=""` or `aria-hidden`.
- Hit targets 44×44px (WCAG 2.5.8's minimum is 24px).
- Native `<dialog>` and `inert` for modals; focus returns to where it came from.
- DOM order and focus order match the visual order.
- Contrast and reduced motion as in the floor. Test with the keyboard alone.

## Hardening

Try the extremes before calling it done:

- very long, very short, empty and huge inputs; names with diacritics; numbers with many digits
- offline, slow, 4xx and 5xx responses
- text 30–40% longer from translation, right-to-left layouts with logical properties, zero-width joiners and non-Latin digits
- flex and grid children with `min-width: 0`, long words with `overflow-wrap: break-word`

## Speed

Don't optimize what isn't slow. When something is: size and compress images and use modern formats, lazy-load below the fold but never the largest image above it, load only the font weights used, and avoid reading layout in the same frame as writing it.

## Redesign depths

- **Polish:** the same design, refined. Nothing structural moves.
- **Restyle:** a new look on the same content and structure.
- **Full:** a new design. Even then, keep every link, form field, handler and heading the old page had, unless the user says to drop one.
