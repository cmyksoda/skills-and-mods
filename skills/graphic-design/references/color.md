# Color

Adapted in part from Hallmark (MIT) and Impeccable (Apache-2.0, © 2025 Paul Bakaus), modified. See `../credits.md`.

## Strategy before swatches

- Decide the **posture** first, and write it in the plan:
  - **Restrained:** tinted neutrals with one accent used as a signal, under about 5% of any screen.
  - **Committed:** one color carries 30–60% of the surface through fields that own whole regions.
  - **Full palette:** three or four named colors, each with a job.
  - **Drenched:** the surface is the color.
- Color commits at page scale, in fields that own regions, not accents scattered over a neutral ground.
- Take the hue from the subject's own world and meaning, never from a category association ("finance is blue").
- **Light or dark** comes from one sentence of physical scene (who uses this, where, under what light). It is never a default.

## Building the palette

Work in OKLCH. Build roles, not a bag of swatches.

- **Paper:** light grounds at L 92–98 with chroma 0.005–0.015 toward the anchor hue; dark grounds at L 12–18.
- **Ink:** L 16–24 on light paper, L 88–96 on dark.
- **Neutrals:** five to nine steps, tinted (chroma 0.005–0.018). Pure gray only when the subject gives a reason.
- **Accent:** chroma 0.12–0.22, with a paired `--color-accent-ink` for text on it, and a focus color on the accent hue.
- **States:** success, warning, error and info, each paired with a second channel (icon or word), since color alone fails some readers.
- Never `#000` or `#fff` as a surface outside the token block.
- Near white and near black, vary lightness and lower chroma along a ramp.
- Prefer explicit colors to chains of translucency, and never define a color by its alpha.
- Never a framework's stock swatch, and never a brand's colors from memory. Fetch the brand's real CSS instead.

## Contrast

- Body text 4.5:1 (aim for 7:1), or APCA Lc 60.
- Large text, icons, focus rings and field edges 3:1, or Lc 45.
- On a colored surface, tint secondary text from that surface's hue or use the ink. Never gray.
- Check the common color-vision deficiencies for anything that encodes meaning.

## Never

- gradients past three stops; purple-to-blue, purple-to-pink, or cyan on dark
- gradient text in any hue
- glow shadows on dark, chromatic halos, spotlights, aurora or mesh blobs behind text
- red and green as the only signal
- the cream, serif and terracotta combination unless the user asks for it by name (`slop-tropes.md`)

## Dark mode

Opt-in, and derived rather than inverted:

- paper L 12–18 and tinted, ink L 92–96
- each elevation step about 3% lighter; cards lighter than the canvas, shadows mostly off
- accent chroma down 0.02–0.04 and lightness up 5–10%; the hue never moves
- light text on dark gets slightly more line-height and a touch more tracking; judge the weight by eye, since thin strokes fade on dark while heavy ones bloom
- no CSS `invert` on images
- `color-scheme: light dark`, a `[data-theme]` attribute plus `prefers-color-scheme`

## Data

Charts and their color scales belong to a dedicated data-visualization skill, if one is available.
