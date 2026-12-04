---
name: graphic-design
description: Design skill for anything visual the agent makes or changes, including web pages, HTML artifacts, landing pages, app screens, native Android and iOS apps, components, posters and graphic layouts. Use when building, designing, redesigning, restyling, critiquing, auditing or polishing an interface, when asked to make something look designed or "less AI", and before writing any artifact. Holds the anti-slop trope list, the craft floor, and references for type, color, layout, imagery, motion, copy, states and review. For charts, use a dedicated data-visualization skill if one is available.
---

# Graphic Design

One skill for how you design. It merges the core no-vibeslop list with the craft rules of
two open design skills, Hallmark and Impeccable (see `credits.md`). Their pipelines, scripts,
hooks and state folders are left out on purpose. What remains is judgment plus a floor.

## Stance

- **The brief wins.** The user's words beat every rule here, and anything they ask for by name is
  allowed, tropes included. Steering a clear brief toward your own taste is a failure.
- **Refinement preserves, redesign replaces.** Polishing keeps the content, wiring and system.
  Only a redesign may change them.
- **Above the floor, the page is yours.** Commit to one direction instead of hedging between two.
- **Finish the job.** States, edge cases, small screens and browser surfaces are part of the design.

## 1. Context first

- Read what exists: the project's fonts, tokens, palette, framework, and any running product.
  An established system wins over this skill's defaults.
- Ask only what changes the work: who it's for, the one thing they come to do, the real material
  (text, photos, numbers) and the tone. "Go ahead" means use sensible defaults.
- Name the **mode** from the surface, not the product (details in `references/interface.md`):
  - **Persuade** (landing, marketing, pricing): the first screen makes the offer and shows its action.
  - **Operate** (apps, dashboards, tools): earned familiarity. The subject lends type, palette,
    density and one signature move, never the controls.
  - **Read** (docs, articles, notes): a calm column, with the subject's world in the frame.
  - **Experience** (portfolios, galleries, games): the work itself leads.
- **Native Android or iOS app?** Read `references/mobile.md` as well. The platform's rules win
  over the web floor below wherever they differ.

## 2. Plan, and recall the tropes

Write a short plan before any code, in the reply or the project's `project-notes/` (never in
code comments):

1. **Thesis** in one sentence: what this page owns, and which category-default arrangement it refuses.
2. **The subject's world.** List materials, units, terms of art, rituals, and the printed and
   on-screen traditions its audience knows by heart. Take the palette, type and **one signature
   detail** from there, with neutrals tinted toward the accent.
3. **Light or dark** from the use scene (who, where, under what light), never from the category.
4. **Color posture:** Restrained, Committed, Full palette or Drenched (`references/color.md`).
5. **The first screen**, then the sections, each with a body that has mass.

Then **read `references/slop-tropes.md` now.** This is the ritual: recall the list at the
plan step, and check the finished work against it once more before handing it over. If the plan lands in
one of the four spent looks, rework it:

- warm cream ground, high-contrast serif display, terracotta or clay accent
- near-black with one neon or acid accent and glowing edges
- broadsheet hairlines and dense columns, italic serif display, small tracked mono labels
- flat saturated ink, black boxes, hard offset shadows and heavy condensed display type

The self-check: if someone could guess the look from the category alone, or from "the category,
avoiding the obvious", the plan isn't specific yet.

## 3. Build on the floor

These hold unless the user asks otherwise.

1. Color, type and spacing come from tokens declared once at `:root`. No stray literals.
2. Text contrast 4.5:1, or 3:1 for large text, icons, focus rings and field edges. Never gray
   text on a colored surface, and never color as the only signal.
3. Every interactive element gets an instant `:focus-visible` ring, a 44px hit target, and its
   states: default, hover, focus, active, disabled, loading, error and success.
4. Motion animates `transform` and `opacity` with an exponential ease-out, never `transition:
   all`. Every animation has a gentler `prefers-reduced-motion` path. Content is visible with
   scripting off.
5. Body text is 16px or more, 45–75ch wide, line-height 1.5–1.65. `text-wrap: balance` on
   headings, `pretty` on body. Nothing functional under 11px.
6. Two families at most, plus one outlier with one job, and three weights at most. A
   reach-for-first face (`references/typography.md`) needs a reason no other face could satisfy.
7. Tinted neutrals, no pure `#000` or `#fff` surfaces, and one accent used as a signal (about 5%
   of a screen unless the posture says otherwise).
8. No purple-to-blue or cyan-on-dark gradients, no gradient text, and no glow, halo, aurora or
   decorative glass.
9. One containment layer. No card in a card, no side-stripe borders, no icon tile above a
   heading, border or shadow but never both, and no hard offset shadows outside a neobrutalist brief.
10. No eyebrow or kicker above a heading. Labels are the body face, a step smaller, sentence case
    and untracked. One small genuine uppercase label is fine; a page full of them is not. No
    01 / 02 / 03 unless it is a real sequence, and no HUD decoration.
11. Only real facts. No invented metrics, testimonials, logos, prices or names. A missing fact
    is a visible, labeled slot. A form with no endpoint says nothing was sent. Never recall a
    brand's colors from memory.
12. Real pictures (the user's, a capture of the real thing, a credited photo) or none. No empty
    gradient frames, no drawn scenes, no image URLs from memory. Icons come from one set, never emoji.
13. The hero fits its content. Headline, one line and the action are visible at 1280×800 and
    375×812, sized in `dvh` or `svh`, and it never pushes the content out of the first screen.
14. No horizontal scroll from 320 to 1920px. Clickable text never wraps. Small screens stack in
    reading order.
15. Copy uses the subject's own nouns. No buzzwords, em dashes, "not X, but Y", colon-then-reveal,
    scare quotes or flavor-text subtitles, and each fact is said once (`references/copy.md`).
16. Theme the browser surfaces from the palette: `::selection`, `caret-color`, `scrollbar-color`,
    focus rings, underline offset, and tabular numerals where figures compare. Set
    `-webkit-tap-highlight-color: transparent`, so a tap never flashes the browser's square blue box.

For HTML artifacts, any page contract the host sets (title, tokens, dark mode, allowed CDNs,
phone width) still applies. This skill sets the taste. Where the two differ, the stricter rule wins.

## 4. Check

- Look at the rendered result, in one batch: 1440 and 375 wide, plus 1920 and 320 when the
  layout is unusual. Use a browser screenshot.
- Scroll one screen at a time and ask whether each screen has something big enough to be its
  reason. Then squint.
- Tab through with the keyboard. Try the empty, error and loading states, and long and short text.
- **The second trope pass**, once, before handing the work over.
- For a big page, ask for a fresh-eyes review by a Sonnet subagent with `references/review.md`.

## Steering verbs

When the user asks for a direction, read the reference named.

| Verb | Means | Reference |
| --- | --- | --- |
| bolder | amplify what the design already owns: scale and commitment, not more effects | layout, color |
| quieter | calmer without turning generic | color, typography |
| distill | one primary action, and cut what doesn't serve it | layout |
| polish | fix broken tasks, missing states and system drift before visual details | interface |
| harden | extremes: long and empty text, errors, offline, translation, RTL | interface |
| clarify | UX copy: actions, errors, empty and loading states | copy |
| adapt | rethink for another device or context instead of scaling | layout, interface |
| animate | motion with a job, or one authored moment | motion |
| typeset | the type system | typography |
| colorize | strategy first, then roles, then values | color |
| critique, audit | review the design, or the code's quality | review |
| overdrive | ambitious effects, only on request and always with fallbacks | motion |

## References

| File | Load when |
| --- | --- |
| `references/slop-tropes.md` | always: at the plan step and before saving |
| `references/typography.md` | choosing faces or setting the type scale |
| `references/color.md` | building a palette, dark mode, contrast |
| `references/layout.md` | page structure, sections, the hero, responsive rules, page anatomy by job |
| `references/imagery.md` | photos, captures, icons, video, texture |
| `references/motion.md` | any animation or interaction feedback |
| `references/copy.md` | writing any visible text |
| `references/interface.md` | app screens, components, forms, states, modes, accessibility, hardening |
| `references/mobile.md` | native Android (Material 3) and iOS apps, launcher icons, emulator checks |
| `references/review.md` | critiques, audits, fresh-eyes reviews |
