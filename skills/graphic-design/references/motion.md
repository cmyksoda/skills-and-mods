# Motion

Adapted in part from Hallmark (MIT) and Impeccable (Apache-2.0, © 2025 Paul Bakaus), modified. See `../credits.md`.

Motion has a job (explaining state, a relationship or a hierarchy) or it is cut. Most pages have too much motion, not too little; the static answer is usually right. A page may earn **one authored moment**, but a fade-and-rise on every section, a hover lift on every card, parallax or a scroll reveal is not a thesis.

## Tokens

- Durations: about 120ms for micro feedback, 220ms for routine changes, 420ms for layout and overlays, up to 500–800ms for one authored entrance. Exits run at 60–75% of the entrance.
- Easing: an exponential ease-out such as `cubic-bezier(0.16, 1, 0.3, 1)` for arrivals. Never the browser's plain `ease`. Linear only for scrubbing. No bounce or overshoot on UI state.
- Stagger: 30–50ms between rows and 60–100ms between blocks, about 500ms in total, once.
- Animate `transform` and `opacity`. Blur, `clip-path`, mask and shadow may join when they stay smooth. Never `transition: all`, and never animate `width`, `height`, `top`, `left`, `margin` or `padding`.
- At most three motion primitives per page.

## Reveals and visibility

- One reveal per page, 0.4–0.8s in total.
- Content is visible by default. Hide it only under a `.js` class, or animate from visible with `@starting-style`, so a failed script never ships a blank page.

## Reduced motion

Reduce, don't kill. Under `prefers-reduced-motion: reduce`, spatial motion becomes a short crossfade (about 150ms) and state feedback stays. No global `0.01ms` kill switch.

## Interaction feedback

- One hover signal per element, on the container rather than on its image, and none on things that aren't interactive.
- Focus rings appear instantly. They never fade in.
- Tooltips: 800–1000ms on hover, immediately on focus, and they follow WCAG 1.4.13 (dismissable, hoverable, persistent).
- Silent success: no celebratory toast when the user can already see the result.
- Native `<dialog>` with `showModal()` for modals, the Popover API for menus.
- Loading: a spinner after 150–300ms, shown for at least 300ms; skeletons where the shape is known.

## Never

Parallax, custom cursors, cursor followers, a marquee that won't pause on hover and focus, `will-change` on a whole class, a pulsing dot with no live data, a caret blinking past five beats, an infinite loop other than a loader, or auto-rotating content without a pause.

## Scroll choreography

One earned pattern per page at most (a pinned chapter, a scrubbed headline, a progress spine, a sticky pair), inside `@supports (animation-timeline: view())` and a `prefers-reduced-motion: no-preference` query, with an IntersectionObserver fallback.

## Overdrive (only when asked)

For ambitious effects, propose two or three directions before building, since this is where work misfires most. The tools include View Transitions, `@starting-style`, scroll-driven animations, `@property`, and WebGL or WebGPU with fallbacks. Every one needs a static fallback and a reduced-motion path. Never layer several competing extraordinary moments.
