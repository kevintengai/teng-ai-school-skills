# The cover, the looks and the settings

Everything about how the book looks is in one file, `book.txt`, in the book's folder. Change a line and run the maker again.

```
TITLE: Why Is My Pond Green?
SUBTITLE: It's not the algae. It's what's feeding it.
AUTHOR: Pete, the Pond Guy
LOOK: field guide
INK: black and white
PAPER: white
SIZE: 6 x 9
YEAR: 2027

COVER TITLE: WHY IS MY POND / *GREEN?*
COVER COLOR: #14493a
SECOND COLOR: #b9e04a
COVER PICTURE: photos/fridge-cover.jpg
COVER PICTURE SPOT: 50% 100%

CHAPTERS
00-start-here.md
01-find-it.md
02-clean-out-the-fridge.md
```

| Line | What to put |
|---|---|
| `LOOK` | `poster`, `field guide` or `kitchen table` |
| `INK` | `black and white`, `premium color`, or `standard color` if the book has 72 pages or more. When somebody says "in color" and the book's shorter than that, it has to be premium |
| `PAPER` | `white`, or `cream` for a softer page in black and white. Photos look better on white |
| `SIZE` | `6 x 9` is right for almost everything. `8 x 10` suits big photos, and costs more to print |
| `COVER TITLE` | The title in capitals, with `/` where a new line starts and `*stars*` around the word that gets the second color. Every line is stretched to the same width, so a line with fewer letters comes out bigger. Give the big line to the word that matters, and keep little words like ARE, THE and EVEN on a line with others. Two to four lines |
| `COVER LINE` | Only if the line on the cover should be shorter than the subtitle |
| `COVER COLOR`, `SECOND COLOR` | The background, and the color of the big word. Six-letter color codes. When a photo fills the cover, the background only shows at the top, so tell them that if they ask for a new color |
| `BAR COLOR` | The strip at the bottom. Leave it out, and the maker picks one that matches |
| `COVER PICTURE` | A photo, a drawing, or a pattern: `waves`, `contours`, `dots`, `stripes` or `rays`. Leave it out, and the look picks a pattern |
| `PATTERN` | Field Guide only. The pattern on chapter pages that have no picture: `contours` (like a map), `waves`, `dots`, `stripes` or `rays` |
| `KINDLE ONLY` | `yes` if they don't want a paperback. Then the 24-page minimum doesn't count |
| `COVER PICTURE SPOT` | Which part of the photo to keep when it gets cropped. The first number is left to right, the second is top to bottom. Or write `whole`, and a wide photo fits across the cover with nothing cut off the sides. Try `whole` first with any photo that's wider than it is tall. Or put `fill` in front, like `fill 50% 20%`, and a tall picture goes behind the title and fills the cover, in Poster and Kitchen Table. Field Guide always does that |

## Picking colors

1. **Take the cover color from the photo,** or from the thing the book's about. Pond green, brick red, butter yellow.
2. **Make the second color fight it a little.** Light on dark, or dark on light. If you squint and the big word disappears, change it.
3. **Stay away from neon.** Amazon prints with ink, so electric greens, blues and pinks come out duller than they look on a screen. The printed proof shows the real color.
4. Two colors and white is enough.

Pairs that print well: `#14493a` with `#b9e04a`. `#f6b31c` with `#0f2747`. `#15254f` with `#ffd23f`. `#b3261e` with `#ffe9c7`. `#f3e7d3` with `#a63d1f`. `#1d3b53` with `#f2a65a`.

## They say, you change

| They say | You change |
|---|---|
| "Louder" | Poster, a hot color like red or yellow, and more lines with fewer letters on each, so every word gets bigger |
| "Calmer" or "classier" | Field Guide, a dark cover color, and two lines instead of four |
| "Friendlier" or "cuter" | Kitchen Table, rounder words, and one big simple drawing |
| "It's boring" | It needs a picture. Ask for a photo of the one thing the book's about |
| "I can't read it" | Fewer words, or a second color that fights the cover color harder |

Change one thing at a time, and show them.

## Covers that work

People first see it the size of a stamp, next to thirty others. `checks/my-book.png` shows it that size in the corner.

- The big word has to be readable at that size. If it isn't, use fewer words on the cover.
- One thing in the picture. A mug, a fridge, a dog. Not a scene.
- **Poster** wants a person or a product with a plain background, or a cutout saved as a PNG. **Field Guide** wants a tall photo that can fill the page, with quiet space near the top. It fades to dark at the bottom, so for a drawing or a bright cover like yellow, use one of the other two. **Kitchen Table** frames a photo in a window, or lets a drawing fill the cover.
- For a front cover picture, the photo should be at least 1,850 pixels wide after it's cropped to a tall shape. The maker tells you if it's too small.

**No photo?** If they have Higgsfield connected, use it. A picture made for this book beats a drawing. See below. Without it, the cover can still look great:

- Leave out `COVER PICTURE`, and the type and the pattern carry it.
- For Kitchen Table, draw one big simple thing as `drawings/cover.svg` and use that. It fills the whole cover, so make the viewBox `0 0 1200 1560`, keep the top half one plain color for the title, and leave the bottom 15 percent empty. Big flat shapes, four or five colors, no small details and no words. Faces work if they're very simple, like two big eyes and some hair.

## Making a cover picture with Higgsfield

Use it whenever they have it connected and don't have a great photo of their own. The first cover doesn't wait for it. Show them that one right away, settle the title, and then offer it, like *"You've got Higgsfield connected, so I can put a real picture on it. Two tries cost about 4 credits. Want me to?"* Look up the price first, with the exact settings and photos you're going to use, because those can change it. Say the real one, and wait for a yes. If it isn't connected, don't bring it up.

- Ask for a tall picture, 2:3, at 4K. That's big enough to print sharp, with room to crop.
- If they have a photo of the real thing, even a small one, use it as the reference so the picture shows their mug and not just any mug.
- Say where things go. One thing, big, in the lower part, with room on both sides, because the edges get trimmed. Plain, calm space above it for the title, a third of the picture for two lines and half of it for three or four. Ask for that space in the cover color, and something simple in the bottom fifth.
- End with "No words, no letters, no logos, no people." If the book's about people, picture something that stands in for them. A rag doll with terrible bangs is funnier than a kid, and nobody's child is on your cover.
- **They want to be on it?** Good, it's their book. Ask for one clear photo of them, use it as the reference, and say to keep their face and hair exactly the same. Say what they're holding, and end with "no other people." Then ask them if it looks like them. Only the author goes on it, never somebody else and never a kid.
- Make two and pick one. Set `COVER PICTURE SPOT` to `50% 100%` in Field Guide, or `fill 50% 20%` in the other two. Then look, and move the second number until the title sits on the calm part and nothing at the bottom gets cut off.
- One big picture can do more than one job. A sharp close-up cut from it makes a good chapter opener.
- It's AI, so it goes in `ai-record.txt`, even if that's the first thing in there, and it can't pretend to be their real work.

## Before you show them

Look at `checks/my-book.png` and `checks/cover.png` yourself. Is the title over a busy part of the photo? Is somebody's head cut off? Move `COVER PICTURE SPOT`, or pick another photo. Is a drawing poking into the title? Move the drawing down. `cover` also tells you if the photo's too small to print sharp.

## The spine

The maker works it out from the page count, so make the cover again whenever the number of pages changes. Running `all` does that. Before there are any pages, `cover` guesses 60. Most short books have a spine that's too thin for words. Amazon only prints them on books with 80 pages or more, and they need to be about 90 before the letters are big enough to read. A blank spine is normal.
