# Brand

**xnett.dev** is the visual brand, **Xnett-Dev** the GitHub organisation, and the official website is the one linked on
the organisation's page. Products (goolux, LayerSmith) keep identities of their own. In text the organisation is written Xnett; the wordmark
is lower case, `xnett.dev`, with `.dev` in blue. The slogan is **Engineering without boundaries.**

## The mark

The blue X: four rounded chevrons, two to each arm, with a hair of background between them, in one gradient from light
sky blue at the top right to deep blue at the bottom left. Paths that meet from every direction: models, tools, machines and
people brought together. At 16 pixels the gaps close and it still reads as an X.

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
| `icons/` | Product and library icons displayed at 24 pixels. The goolux icon uses the original 32-pixel micro artwork. |
| `goolux-mascot-transparent.svg`, `goolux-mark-512.png`, `goolux-logo-on-dark.svg`, `goolux-logo-on-light.svg` | Original [goolux artwork](https://github.com/Xnett-Dev/goolux/tree/main/brand) |

Copy these four files unchanged from the goolux repository. Copy `goolux-micro.svg` to `icons/goolux.svg`.
Keep the original colours and proportions. The LayerSmith icon uses its own mark (MIT) on the shared tile.

## Colours

The same colours as the interfaces of the Xnett products: neutral black surfaces, warm light text, one sky blue and a green for "ok".

| Name | Value | Use |
|---|---|---|
| Background | `#0A0A0A` | pages, the banner |
| Surface | `#121212` | raised areas; the tile runs `#1C1C1C` → `#101010` in the avatar and the banner alike |
| Border | `#383838` | lines, the tile's edge |
| Text | `#E9E9E7` | the wordmark and text on dark |
| Muted | `#A19F9B` | the tagline, secondary text |
| Blue | `#0DA2E7` | the middle of the mark's gradient, `.dev` in the wordmark, links |
| Light blue | `#3CC3F5` / `#35B7F3` | the light end of the mark, the banner's dots and light |
| Deep blue | `#1E63F0` | the deep end of the mark |
| Green | `#29BC5F` | "ok", and little else |
| Ink on light | `#0B0D12`, muted `#55524D` | the wordmark and text on light |

Accents are used sparingly. No purple, no gradient or glow on the wordmark.

## Type

| Where | Font |
|---|---|
| The wordmark | Inter, weight 700, letter spacing -0.035em, lower case |
| The slogan | Inter, weight 700 |
| Other text | Inter, weight 400 |

Both are under the SIL Open Font License 1.1. In the logo and banner files the text is drawn as outlines, so they look the
same where the fonts are not installed.

## Use

- Give the mark room of at least a quarter of its width on every side. Do not recolour, outline, rotate or stretch it.
- The mark keeps its gradient on dark and light backgrounds; on light ones use `xnett-logo-on-light.svg`.
- Smallest sizes: the mark 16 pixels, the logo 20 pixels high.

## Making the files

Use `make.py` for the Xnett, LayerSmith and library SVGs. Use `render.mjs` for Xnett PNGs with Playwright's Chromium.

```
python brand/make.py --fonts DIR     # DIR holds inter-latin-wght-normal.woff2 (and jetbrains-mono-latin-wght-normal.woff2)
node brand/render.mjs                # PLAYWRIGHT_FROM=<a package.json> if Playwright is installed elsewhere
python brand/make.py --fonts DIR --check
```

`make.py` needs fonttools, brotli, uharfbuzz and, for `--optimize`, Pillow. The fonts are the variable latin files that
fontsource ships (`@fontsource-variable/jetbrains-mono`, `@fontsource-variable/inter`).
