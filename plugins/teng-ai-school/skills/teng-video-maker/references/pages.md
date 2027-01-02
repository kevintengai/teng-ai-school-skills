# The pages they open

Four designed pages, in `assets/pages`. They match the look of the videos. Use them, and never hand anybody a plain text file or a spreadsheet instead.

| Page | What's on it | When |
|---|---|---|
| `your-videos.html` | The three openings the way they'll look, the rest, the ending, a "Film this" screen, and a "Say this" screen if somebody talks | After the interview |
| `your-posts.html` | The days and covers, the captions, and the Manychat messages, with copy buttons | While they film, or once the videos are done. Fill in the rest as you go |
| `results.html` | Which one won, what it brought in, and what to do next. It's also the report for a client | Seven days after the last post |
| `the-thing.html` | What people get when they type the word: a price list, a checklist, a how-to, a size guide. Customers open it on their phone | When the thing they promised doesn't exist yet |

## Filling one in

1. **Copy the file** into their folder with a copy command. Keep the name, except `the-thing.html`, which gets named for what it is, like `price-list.html`.
2. **Read only the first 50 lines.** Everything you change is between `const page = {` and `}`. The notes next to each line say what goes there. Everything under that is the design, so leave it alone.
3. Use the same `look`, `accent`, `paper` and `behind` as `edit.json`, or what's in `offer.txt` if there isn't one yet.
4. On `your-videos.html`, get `say` and `outside` right, because the page picks the window rule from them. For a thing, the window's behind them. When somebody talks, they face it.
5. **Stars go around the one or two words that matter,** like `"Stop *spraying* your mirror."` One pair in a line.
6. Keep the quotes at both ends of every line, and the comma after it. Inside a line, `’` is always safe.
7. Something they haven't told you goes in square brackets, like `[Price]` or `[Phone Number]`. It shows up with a dashed line under it, so nobody misses it. Tell them which ones are left.
8. **Open it for them:** `start "" "<the file>"` in a Windows command window, `Invoke-Item "<the file>"` in PowerShell, `open "<the file>"` on a Mac. If you have a browser tool, look at it yourself first.

Say the important part in the chat too, because not everybody opens the page. If it only says "there's a typo in the top part," a quote or a comma is missing in what you wrote.

**A change later** is the same thing: fix that line in the top part, and ask them to refresh the page. If their page is older than the one in `assets/pages`, copy the new one over it, and put everything between `const page = {` and `}` back in. Then ask them to refresh it, and to take the photo again if they already took one.

## Sending one to somebody

A customer or a client gets a PDF or a link, never the `.html` file, because many phones can't show one.

| | Run this |
|---|---|
| Windows | `powershell -NoProfile -ExecutionPolicy Bypass -File "<this skill's folder>/scripts/pdf.ps1" "<their folder>\price-list.html"` |
| Mac | `bash "<this skill's folder>/scripts/pdf.sh" "<their folder>/price-list.html"` |

It uses the browser that's already on the computer, and there's nothing to install. The PDF lands next to the page, as one long page. Look at it before they send it, and make sure there's no `[blank]` left. The button works in most apps, and not in all of them, so put the number in its words too, like "Text 905-555-0100 to book."

**To get a link for the comment word:** they put the PDF in Google Drive, click Share, choose "Anyone with the link," and copy the link. If they already have a website, putting the page there is better. Then they open that link on their own phone, in a private window, to see what a customer sees.
