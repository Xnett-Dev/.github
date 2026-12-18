# Brand

**Xnett** is the main brand; its products (xnloom, LayerSmith) keep identities of their own. The organisation is written
Xnett in text; the wordmark is lower case, `xnett`.

## The mark

A terminal prompt, `>_`, drawn as three linked nodes and a cursor: the command line and the machines it reaches. At 16
pixels the nodes merge into the strokes and the mark still reads as a prompt. It is built from nodes where xnloom's mark is
woven from strands, so the two sit together without repeating each other.

## Files

| File | Use |
|---|---|
| `xnett-mark.svg` | the mark on its rounded tile: documents, slides, anywhere the tile should show |
| `xnett-avatar.svg`, `xnett-mark-512.png`, `xnett-mark-1024.png` | the organisation's avatar: full bleed, GitHub rounds the corners; the glyph stays well inside the inscribed circle |
| `favicon.svg`, `favicon-32.png` | favicons; the glyph is drawn a little larger for 16 and 32 pixels |
| `apple-touch-icon.svg`, `apple-touch-icon.png` | 180 × 180, full bleed |
| `xnett-logo-on-dark.svg`, `xnett-logo-on-light.svg` | mark and wordmark side by side |
| `xnett-banner.svg`, `xnett-banner.png` | the head of the organisation's profile, 1280 × 400 (PNG at 2×) |
| `xnett-banner-light.svg`, `xnett-banner-light.png` | the same for GitHub's light theme |
| `icons/` | 48 × 48 product icons, shown at 24: one tile, each product's own symbol |
| `xnloom-mark.svg`, `xnloom-mark-512.png`, `xnloom-logo-on-dark.svg`, `xnloom-logo-on-light.svg` | xnloom's logo, copied from the xnloom repository, where it is made |

The LayerSmith icon is LayerSmith's own mark (MIT, from its repository) on the shared tile.

## Colours

| Name | Value | Use |
|---|---|---|
| Background | `#090D12` | pages, the banner |
| Surface | `#111827` | raised areas; the tile runs `#151E2E` → `#0D131D` |
| Border | `#263244` | lines, the tile's edge |
| Text | `#F1F5F9` | the wordmark and text on dark |
| Muted | `#94A3B8` | the tagline, secondary text |
| Blue | `#3B82F6` | the mark's links |
| Light blue | `#60A5FA` | the mark's nodes, the banner's dots and light |
| Green | `#34D399` | the cursor, and little else |
| Ink on light | `#0B1220`, muted `#475569` | the wordmark and text on light |

Accents are used sparingly. No purple, no gradient or glow on the wordmark.

## Type

| Where | Font |
|---|---|
| The wordmark | JetBrains Mono, weight 700, letter spacing -0.02em, lower case |
| Taglines and text | Inter, weight 400 |

Both are under the SIL Open Font License 1.1. In the logo and banner files the text is drawn as outlines, so they look the
same where the fonts are not installed.

## Use

- Give the mark room of at least a quarter of its width on every side. Do not recolour, outline, rotate or stretch it.
- On light backgrounds use the mark on its dark tile, and `xnett-logo-on-light.svg`.
- Smallest sizes: the mark 16 pixels, the logo 20 pixels high.

## Making the files

`make.py` draws every SVG; `render.mjs` draws the PNG files from them with Playwright's Chromium:

```
python brand/make.py --fonts DIR     # DIR holds jetbrains-mono-latin-wght-normal.woff2 and inter-latin-wght-normal.woff2
node brand/render.mjs                # PLAYWRIGHT_FROM=<a package.json> if Playwright is installed elsewhere
python brand/make.py --optimize      # the banner PNGs to 256 colours
python brand/make.py --fonts DIR --check
```

`make.py` needs fonttools, brotli, uharfbuzz and, for `--optimize`, Pillow. The fonts are the variable latin files that
fontsource ships (`@fontsource-variable/jetbrains-mono`, `@fontsource-variable/inter`).
