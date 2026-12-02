# Slop tropes

Adapted in part from Hallmark (MIT) and Impeccable (Apache-2.0, © 2025 Paul Bakaus), modified and merged with the core list. See `../credits.md`.

The core list of AI-generated ("vibeslop") design and copy clichés is the spine of this file. Items tagged **[core]** come from it and are never pruned. The untagged items come from the two design skills' anti-pattern lists.

## How to use it

- Recall the whole list at the design-plan step, then check the finished work against it once more before handing it over (a file, a PR, anywhere). **[core]**
- Every item is allowed when the user asks for it by name. **[core]** A brief's own words can earn the others too, except the few marked **ban**.
- **Instead:** take palette, type and one signature detail from the subject's own world (its materials, units, terms of art), with neutrals tinted toward the accent. **[core]**
- One more self-check: if someone could guess the look from the category alone, or from "the category, avoiding the obvious", rework it until neither guess works.

## Spent looks

- warm cream (#F4F1EA-ish) ground with a serif display and terracotta accent **[core]**. Cream on its own needs a reason from the subject's real materials. To fix, move one axis: the accent first, then the paper, then the display.
- near-black with a single acid-green or vermilion pop **[core]**, usually with glowing edges
- broadsheet hairline rules with dense newspaper columns **[core]**, often with an italic serif display and small tracked mono labels
- purple-to-blue gradient hero on white **[core]**. Purple-to-pink and cyan-on-dark gradients belong with it (**ban**).
- flat saturated ink with black boxes, hard offset shadows and heavy condensed display, outside a brief that is truly neobrutalist
- a framework's stock swatch as the palette (Tailwind indigo-500, violet-600, slate-900)
- light or dark chosen by category instead of by the use scene
- cream plus serif for a book, a café or a children's subject; a warm subject doesn't excuse it, it's the default wearing the subject's clothes

## Layout and structure

- everything centered **[core]**: title, lede, action and mark all on one axis, or more centered heading groups than left-aligned ones
- the same big radius and shadow on every block (rounded-lg everywhere) **[core]**. Related: a hairline border under a wide soft shadow (the ghost card), and pill radii on things that aren't small controls.
- an accent bar or side rail on rounded cards **[core]**: a colored `border-left` or `border-right` over 1px on cards, list items, callouts or alerts
- 01 / 02 / 03 numbered markers on things that aren't a real sequence **[core]**, and `01 / 4` counts on tiles
- big-number stat tiles when the numbers aren't the point **[core]**: the hero-metric template of big number, small label, supporting stats and accent
- a 100vh hero that pushes the content out of the first screen **[core]**
- the template page: hero, three features, call to action, footer
- same-size cards of icon, heading and text as the page structure, especially three equal columns
- an icon in a rounded tile above a heading
- a card inside a card (**ban**)
- every section separated the same way with the same gap, or one spacing value everywhere
- a heading and a paragraph posing as a section, with no body that has mass
- the stock close: an email sign-up band ending a page whose job isn't subscribing or joining
- a modal for a task that needs no interruption
- a first screen that commits and a third section that quietly turns into a card grid on white

## Type

- Inter or Space Grotesk as the "safe" face **[core]**, and the rest of the reach-for-first list in `typography.md`
- one italic word inside a roman heading, or one word picked out by color, weight, highlight or underline
- an oversized italic serif as the hero headline
- monospace as a costume for "technical", rather than for code, data or measurements
- letter-spacing tighter than -0.04em, or wide tracking on body text
- a flat hierarchy, with heading and body less than 1.25× apart
- a system face (Arial Black, Impact, the platform sans) as the display voice of a page with a world of its own

## Color and surface

- gradient text in any hue; emphasis comes from weight or size
- glow shadows, zero-offset colored halos, radial spotlights, aurora or mesh blobs behind text
- glass and blur as decoration rather than as a specific effect
- repeating stripes or grid-line backgrounds with no real canvas, map or blueprint under them
- pure `#000` or `#fff` surfaces, and untinted gray neutrals on a page with an anchor hue
- an accent spread far past "signal" without a declared posture

## HUD and decoration

- excessive small caps: letter-spaced uppercase (often mono) labels sprinkled everywhere as HUD decoration ("MOTION REEL — 2026", "01 — IDENTITY", "128 BPM", "BAR 1/8"), plus fake viewfinder corner brackets and invented timecode or metadata readouts. One small label where a label is genuinely needed is fine; a page full of them is not. **[core]**
- unnecessary flavor text: a cute subtitle under every title and heading that adds nothing ("A little home for your apps", "Your favorites, right where you left them", "Swipe to wander"). If the heading already says it, drop the subtitle; write a line only when it tells the reader something. **[core]**
- emoji as section markers **[core]**, and emoji or Unicode glyphs standing in for icons
- an eyebrow or kicker above a heading (**ban**, no brief earns it back). The test: delete the line and read the page. If nothing was lost but a name for what comes next, it was an eyebrow.
- middle-dot meta strings (A · B · C), arrows glued to link text ("Learn more →"), decorative status dots
- pulsing status dots and blinking fake cursors with no live data behind them
- auto-scrolling marquees
- rotated vertical text with nothing to say, scroll cues, version badges or BETA pills in the hero, weather or locale strips
- hand-drawn browser or OS window chrome, and device frames around nothing real
- bounce or elastic easing, and the same hover lift on every card

## Imagery

- drawn or shape-assembled SVG scenes past icon size, illustration packs (unDraw, Humaaans, Storyset), mascots, 3D blobs, isometric scenes
- empty gradient boxes standing in for pictures
- a built mock of a product that could have been captured
- a counting device: two dozen identical marks standing for a number
- a photo wall, stock faces as proof, a logo wall without the client's real logos
- a many-vertex `clip-path` faking an organic edge, `feTurbulence` grain as texture

## Copy

- em-dash asides **[core]** (en dashes too, and `--`)
- "not X, but Y" framing **[core]**, with its cousins "It's not just X, it's Y", "Less about X, more about Y", and "Not a feature. A platform." on repeat
- colon-then-reveal sentences **[core]** ("The secret: patience.")
- scare quotes around invented labels **[core]**
- stock phrases ("worth noting", "honest caveat", "let's dive in") **[core]**, plus "in today's …", "whether you're X or Y", "gone are the days", "say goodbye to", "in summary", "moreover"
- clever over plain **[core]**. A pun is a second-draft move, once a page at most.
- buzzwords: seamless, robust, empower, supercharge, elevate, effortless, unlock, unleash, next-generation, world-class, best-in-class, cutting-edge, game-changer, journey, delve, tapestry
- triads of adjectives ("fast, simple, powerful")
- section heads that are category labels (Features, Our story, Why us)
- a stock second action beside the primary (Learn more, Get started, Book a demo)
- placeholder names and startup clichés (Jane Doe, Acme, Nexus)
- dismissing something as "theater"

## Native apps

- an iOS app wearing Android's skin: bottom-only navigation copied from iPhone, a back arrow that ignores system Back, Cupertino-shaped switches and dialogs
- a website wearing an app's skin: reinvented navigation bars, custom back gestures, web-shaped buttons, hover-dependent affordances
- a phone's bottom bar stretched untouched across a tablet
- stacked FABs, or a FAB spent on a secondary task
- hand-rolled glass where the platform has system materials
- type in fixed px or pt that ignores the user's text size
- a launcher icon that's a glyph in a gradient square

## Honesty

- invented metrics, testimonials, logo walls, case-study counts, prices or customer names (**ban**)
- the fake send: a form that prints "Sent!" or "You're on the list" with nothing behind it
- a brand's colors recalled from memory instead of taken from its real site
- fake liveness: pulse dots, typing cursors and tickers with no live data
