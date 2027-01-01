# Looks, colors and fonts

Set the look on the first line of the page: `<html lang="en" data-look="liftoff">`. Then put their colors and fonts in `<style id="brand">`. Everything on the page follows those settings.

| Look | Feels like | Good for | Fonts link (`https://fonts.googleapis.com/css2?` + this) |
|---|---|---|---|
| `liftoff` | Black, one bright color, cinematic | Tech, experts, night, anything with a film on black | `family=Inter+Tight:wght@400;500;600&display=swap` |
| `daylight` | White, calm, precise | Products, clinics, studios, cut-out photos | `family=Instrument+Sans:wght@400;500;600&display=swap` |
| `loud` | Giant capitals, blocks of color | Sport, streetwear, food trucks, launches | `family=Anton&family=Geist:wght@400;500;600&display=swap` |
| `hearth` | Cream paper, elegant serif | Bakeries, cafes, spas, weddings, handmade | `family=Fraunces:opsz,wght@9..144,500&family=Figtree:wght@400;500;600&display=swap` |
| `sturdy` | Thick type, small corners | Trades, garages, landscaping, movers | `family=Archivo:wght@400;600;800&display=swap` |

In the HTML, write `&amp;` instead of `&` inside the link.

## The brand block

```html
<style id="brand">
:root {
  --accent: #b7f04a;      /* buttons, steps, small marks */
  --on-accent: #0b1a05;   /* the words on a button */
}
</style>
```

You can also set:

| Setting | What it changes |
|---|---|
| `--page`, `--ink`, `--ink-2` | Background, main text, quieter text |
| `--raised` | Cards and photo backgrounds |
| `--photo-page` | The near-black behind photos and films. Tint it to match the photos |
| `--flip-page`, `--flip-ink`, `--flip-ink-2` | The same three for sections with the `flip` class |
| `--display`, `--body` | Headline font, everything else |
| `--weight`, `--track`, `--lead`, `--case`, `--size` | Headline thickness, letter spacing, line height, capitals, overall size |
| `--radius`, `--button-radius` | Corner roundness |
| `--pattern-2`, `--pattern-3` | The other colors in a pattern (see scenes.md). The accent is always the first one |

If you change `--page`, change `--ink` with it, and check the quieter text can still be read.

## Turning their colors into a page

1. **Pick one accent.** The color people already connect with them. If they have three brand colors, one is the accent, one can tint the background, and the rest stay in the logo.
2. **Put black or white on it, whichever reads better.** Bright yellow, lime and bright orange need near-black words. Deep blue, red, green and burnt orange need white. The checker measures it: 4.5 to 1 or more.
3. **Keep the big surfaces quiet.** Near-black, white or cream. Tint them a little with the brand color so they belong together: a green brand can use `#04110c` instead of pure black.
4. **Match the photos.** If the film or product photo has a plain background, use that exact color as the section background and the picture melts into the page.
5. **Logos.** Use an SVG or a see-through PNG that reads on both dark and light. If it only works on one, use their name in the headline font instead.

To read colors from a logo or photo, look at the picture, or open it with whatever image tool you have and take the most common strong color.

## Their own fonts

- If it's on Google Fonts, load it and set `--display`. Keep the look's `--body`.
- If it's a file they own, put it in a `fonts` folder and add an `@font-face` in the brand block.
- **One or two fonts, never three.**
- Tune the letter spacing to the type. Wide, simple letters like Inter want tight spacing (`--track: -.05em`). Serifs want less (`-.03em`). Tall narrow capitals want almost none (`-.01em`).
- If a headline runs past three lines on a phone, cut words before you cut the size.

Pairs that work: Bricolage Grotesque with Figtree. Syne with Geist. Playfair Display with Karla. Space Grotesk on its own. Bebas Neue with Geist.
