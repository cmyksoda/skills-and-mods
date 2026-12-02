# Imagery

Adapted in part from Hallmark (MIT) and Impeccable (Apache-2.0, © 2025 Paul Bakaus), modified. See `../credits.md`.

A page looks made when it shows the real thing (the place, the food, the object, the hands at work, the product running). It looks generated when it shows a gradient box, a drawing of a loaf, or a heading with nothing under it.

## What fills a page, in order

1. The user's own images and files
2. Captures of the real product, running in a telling state (a browser screenshot or screen capture works)
3. The product built for real, only when it can't run yet or capturing it would show private data
4. Licensed or freely licensed photographs, credited
5. Generated images, only when the user asks
6. Type at scale

## Photographs

- Big or not at all: around half the grid and 440px tall or more, or full bleed. One subject, cropped tight.
- Pictures take at most about a third of the page below the hero, and never two photo-led sections in a row.
- Text over a photo sits on its calmest part, over a scrim, at 4.5:1.
- Give every photo the same treatment.
- Credit every photo that needs it, and check its license. Never write an image URL from memory or hotlink from stock sites. Wikimedia Commons with a credit is a good source; Hallmark notes that Unsplash, Pexels and Pixabay terms bar AI tools from choosing images.
- A stand-in must be obviously replaceable and listed in the handoff.

## Illustration and drawn things

- No drawn SVG or CSS scenes past icon size, and no shape-assembled clip art, illustration packs, mascots, 3D blobs or isometric scenes.
- Real artwork, a photograph, or a deliberately drawn graphic is fine. So are charts, maps and diagrams of real data or a real system, named as such.
- `clip-path` is for geometry (cut corners, diagonals). Organic edges come from the real image.
- No hand-drawn browser or OS chrome. At most one device frame, and only with real content inside.

## Icons, logos, video

- One icon library, one stroke weight, sized on its grid (16, 20, 24 or 32px). Never inside a colored tile, never emoji.
- Decorative SVG gets `aria-hidden="true"`; meaningful SVG gets a label.
- Logos only when they're real.
- Video: `autoplay muted loop playsinline` plus a `poster`, under about 2 MB for ten seconds, and a pause control on anything moving past five seconds. No `loading="lazy"` on the largest image above the fold; give it `fetchpriority="high"`.

## Texture

One family per page at most (grain, halftone, misregistration, scanline or deckle), only when it comes from the subject's world. Keep it at 0.08 opacity or less page-wide, never animated, with `pointer-events: none`. Stripes and grid lines need a real canvas, map or blueprint under them.
