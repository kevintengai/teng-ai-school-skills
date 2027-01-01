# Turning talk into pages

Write one chapter at a time from what they said, in a plain text file in `chapters`. The maker does all the design.

## What a chapter looks like

````
# Clean out the fridge
> Half the bottom, cleaned. And a pile to prove it.

This is the big one. Give it a whole Saturday. And you're not doing the whole pond. Half. HALF.

::: need
- A pond net with a long handle
- Two buckets
- A sandwich
:::

## The Saturday job

1. **Unplug the pump.** Unplug it. Don't just turn it off.
2. **Scoop what's floating.** Start on the far side and pull it toward you, so you're not chasing it.
3. **Stand in one spot and do the bottom by your feet.** Slide the net along and lift it straight up.

![Before. You can't see the bottom](photos/before.jpg) ![After one Saturday](photos/after.jpg)

::: watch
Doing it all in one day. First pond I ever did, I did the whole thing. Next morning every fish was at the top, gasping.
:::

::: check
Wait two days, then look down where you started. You can see stones.
:::
````

The number in the file name is the chapter's number, like `04-the-filter.md`, so you can write them in any order. A file that starts with `00` is an opening with no chapter number, and `99` is a closing part with no number. List them all in `book.txt`.

| You write | It turns into |
|---|---|
| `# Title`, then `> one line` | The chapter's own opening page |
| `1. **Do this.** Then why, or how.` | A big numbered step |
| `::: need` | What to have ready. Put a list in it |
| `::: watch` | What goes wrong |
| `::: check` | How they know it worked |
| `::: try` | Something to do right now, in a minute or two. It can print as a black box, so lines to write on go in `::: note` |
| `::: story` | One short true story, two or three lines. It prints "True story" on top, so give it its own name if you like, like `::: story The husband`. In a book by a made-up person, always do |
| `::: tip` | A small extra, the kind you'd say out loud. Name it if you want, like `::: tip Pete says`. Safety goes in `::: watch`, not here |
| `::: note` | Anything else that needs its own box, like a form to fill in with `____` lines |
| `::: note! If somebody gets hurt` | A `!` after any kind of box keeps it on one page. Use it for first aid, forms, and anything they'll hang on the fridge. If a page gets torn out, whatever's on the back goes with it |
| `![Caption](photos/x.jpg)` | A photo, on a line of its own. Add `"small"` after the name, like `(photos/x.jpg "small")`, to make it smaller, or `"opener"` to put it on the chapter's opening page. Drawings work there too |
| Two photos on one line | Side by side, for before and after |
| A table with `\|` lines | A table. Keep it to two or three columns |
| `+++` on a line of its own | Start a new page here |

Every box ends with `:::` on its own line.

## The shape that works

1. **The promise.** One line. What they'll have done by the end.
2. **Two or three short paragraphs.** Why this matters, with something real in it. No warm-up.
3. **What they need,** if they need anything.
4. **The steps.** Three to ten of them. Each one starts with a short command in bold, then says how or why.
5. **A picture where they'd get lost.**
6. **What goes wrong.** Every chapter. If they don't know one, a mistake you looked up is fine, as long as the book doesn't say it happened to them.
7. **How they know it worked.** Every chapter. Something they can see, hear or count.

Use the same shape in every chapter, so by the third one they know where to look. If the promise or the opening says a number, like "four photos," count the steps and make sure all four are there.

**How long?** As long as what they told you. Most chapters come out between 150 and 600 words. Past 900, there are two chapters in there. A chapter of 200 words with a drawing fills about three pages, counting its opening page, and Amazon needs 24 for the whole book. The maker also leaves a page or two for the reader's own notes. If it comes out short, don't pad it. Ask for one more mistake, one more story or one more picture.

## Keep their voice

- Use the words they used. If they say "gunk," it's gunk.
- Write "I" for them and "you" for the reader.
- Short sentences. Everyday words. Contractions.
- Keep the jokes. Cut the ones that need explaining.
- Say it like a person. Leave out "in this chapter, we'll explore," "it's important to note," "whether you're a beginner or a pro," "delve," "elevate," "seamless," and neat little sayings at the end of every part.
- No long dashes. Use a period or a comma.
- Change what they said only to make it clear. When you add a sentence they didn't say, keep track of it, and show them.
- The line under the chapter title is a promise about that chapter. "You'll know what's feeding your pond" works. Don't start every one the same way.

## The kitchen test

Read each step as if you're standing there with the thing in your hands.

| Doesn't pass | Passes |
|---|---|
| Find good light. | Put the mug beside the window, with the window on your left. |
| Mix until ready. | Stir until the spoon leaves a line that stays for two seconds. |
| Brush the coat thoroughly. | Lift the top layer with one hand, and brush what's under it, from the skin out. |
| Feed the fish properly. | Drop in what they finish in five minutes. Then stop. |

If you can't fix a vague step from their answers, don't make up a number. Ask.

## Pictures

- **Photos** go in `photos`, as JPG or PNG, and any file name works. An iPhone HEIC photo has to be saved as JPG first. Bigger is better. Amazon wants 300 dots per inch, so a photo that fills the page width needs to be about 1,400 pixels wide, and one on an opening page about 1,850. Don't shrink them, the maker does it.
- Captions say what to look at. "The glare is right on the pattern," not "Mug by window."
- **Drawings** go in `drawings`, as SVG files you write. They're great for what a photo can't show, like a map from above, a slice through the ground, where things go in a room, or a before and after. Draw things, not people. Hands, legs and animals come out wrong, so ask for a photo of those.
  - Start with `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 500">`.
  - Use only `var(--ink)` for lines and words, and `var(--tint)`, `var(--mid)` and `var(--paper)` for fills, so they print right in every look.
  - Lines 4 or thicker. Words at least 34 in a picture 900 wide, or 46 if you make it `"small"`. Six words or fewer each, never touching a line.
  - A drawing for an opening page can be big and bold, like a poster. Make the viewBox `0 0 1000 780`, fill it with `var(--ink)`, and use a few white shapes. Look at the ones in `assets/practice/petes-pond/drawings` that start with `open`.
  - One idea per drawing. Then look at it on the page. Is anything cut off, touching or upside down? If it's ugly or unclear, fix it once, and if it's still bad, take it out. No picture beats a bad one.
- Say "a drawing" or "a diagram" when you talk about one. Don't call it a photo.

## The rest of the book

Write these last, when you know what's in it.

- **`find-it-fast.md`**, one page that sends people straight to their problem. It goes right after the contents, and it's the page they'll come back to. Start with a title, like `# What do you see?`, then a table with two columns, like "Fish gulping at the top" and "Chapter 4, right now." Six to eight rows, in the words the reader would use. Say the chapter, here and everywhere else, not the page. Page numbers move when a chapter grows, and a Kindle doesn't have any. Skip it if the book only works in order.
- **`chapters/00-start-here.md`**, the opening. One or two pages. Start with the moment the reader's stuck in, in the reader's own words from question 3. Then who you are in one line, and how to use the book.
- **`chapters/99-….md`**, a closing page if the book needs one, like the whole year on one page, or everything to buy in one list. Make it out of what's already in the chapters.
- **`about.md`**, about them. Short, true, in their voice, and one thing the reader can do next. A website is fine in the printed book. Write it as `[words](https://address)`.
- **`back-cover.txt`**. The first line is the hook, which is the problem in a sentence or two. Then two short paragraphs, then three to five lines starting with `-` that say what they'll be able to do. Every line needs a chapter behind it. Leave out prices, websites, reviews and how much money they'll make. Amazon prints a barcode in the bottom corner, and the maker tells you if the words run into it.
- **`small-print.txt`**, if the book needs a line about safety, or says it's a practice book.
- **`ai-record.txt`**, because Amazon asks. Write down only what's true today. "Then edited by me" goes in after they've really edited it:

```
TEXT: Written by Claude from my spoken answers, then edited by me. (Amazon counts this as AI-generated.)
PICTURES: photos/before.jpg and after.jpg are mine. drawings/feeding.svg was made by Claude.
COVER: The photo is mine. The layout was made by Claude.
TRANSLATION: none
FACTS LOOKED UP: see research.txt
```
