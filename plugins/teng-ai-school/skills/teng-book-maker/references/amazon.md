# Getting it onto Amazon

They do every click here. You sit beside them, tell them what's on the next screen, and give them the words to paste. Never sign in, accept terms, answer a question or press Publish for them.

The place is called Kindle Direct Publishing, or KDP, at [kdp.amazon.com](https://kdp.amazon.com). Everything below comes from Amazon's own help pages, read on January 1, 2027. Amazon changes things, so if a button has a different name, ask them to read you what's on the screen. When a number matters, open the page again.

## Do this part early

Open the account the day they start the book, because the checks can take a while.

1. Sign in at KDP with an Amazon account, and set up the two-step sign-in.
2. **Tax information.** Under Your Account, complete the tax profile until it says Complete. Amazon won't publish a book before that. If they need a brand-new US tax number, that alone can take weeks.
3. **Getting Paid.** Add a bank account. The name has to match the bank exactly. Amazon checks it within about five business days.
4. If a banner asks them to verify who they are, they'll need a real ID card in their hand and a selfie.

Never ask for these numbers, and don't let them paste them to you.

## Write listing.txt first

It goes in `upload to amazon`, so everything's in one place to copy from. Make that folder if it isn't there yet. If the book isn't finished, write it from the chapters that are, and say it needs another pass at the end.

```
TITLE:
SUBTITLE:
AUTHOR:

DESCRIPTION

KEYWORDS (up to 7)

CATEGORIES (up to 3)

PRICE
Paperback:
Kindle:
```

- **Title, subtitle and author** have to match the cover and the inside, letter for letter.
- **Description.** Up to 4,000 letters, and about 150 words is plenty. Start with the hook from the back cover, as long as it has no money in it. Say what they'll be able to do, then who wrote it. Leave out chapters that aren't written. Amazon doesn't allow web addresses, phone numbers, emails, reviews, prices, emoji, "new" or "on sale" in here.
- **Keywords.** What the reader would type, two or three words each, like "backyard pond algae" or "clean koi pond." Skip words that are already in the title or the category. Not allowed: other authors, other brands, "free," "bestselling," or Amazon's own program names.
- **Categories.** Up to three. Pick the ones where somebody would look for this exact help, not the biggest ones. They choose from Amazon's own list on the screen, so say yours are suggestions, and take the closest match.

## The price

Run `check`. The report lists what they'd keep on a paperback at four prices, for their own page count. Show them three prices as a small table, in dollars per copy, and say which one you'd pick and why. Under 24 pages, there's no price yet, because Amazon won't print it.

- On Amazon.com, they get 50 percent of the price at $9.98 or less, and 60 percent at $9.99 or more, and then the printing comes out. So $9.99 is almost always the lowest price that makes sense.
- Would somebody feel good about paying that? Thirty pages with no photos isn't there yet. Add their photos and more of what goes wrong first, or start with only the Kindle version, somewhere from $2.99 to $4.99.
- Look at the three books they compared, or open three like theirs on Amazon now. Close to those is fine.
- Somebody else's store has other numbers. In Canada, the line is at 13.99 Canadian dollars.

**The Kindle book.** From $2.99 to $12.99, they can choose 70 percent. Two catches. If there's a paperback, the Kindle price has to be at least 20 percent lower, and Amazon takes out a delivery fee of 15 cents for each megabyte, so a file with big photos costs a little more. Outside those prices, it's 35 percent. About half the paperback price is a good place to start, and never under $2.99.

**Paying back what they spent.** Add up what it cost them, like a proof or a picture tool. Divide it by what they keep per copy, and round up. That's how many copies get them back to zero. Tell them plainly that nobody can promise how many they'll sell.

## Putting in the paperback

If `book.txt` says `KINDLE ONLY: yes`, skip this part and the printed copy, and go to the Kindle book.

On the Bookshelf, they click **Create** and choose the paperback. There are three pages.

**Page one, the book details.** Language, title, subtitle, author, description, keywords and categories all come from `listing.txt`. They own the copyright. It isn't for children unless it is. Leave series and edition empty.

**Page two, the content.**

1. **ISBN.** Take the free one from Amazon. It only works on Amazon, and that's fine.
2. **Ink and paper.** The same as `INK` and `PAPER` in `book.txt`.
3. **Trim size.** The same as `SIZE`. 6 x 9 is the normal choice.
4. **Bleed.** Choose **Bleed**. The pages have art that runs to the edge.
5. **Cover finish.** Matte or glossy, whichever they like.
6. **Manuscript.** Upload `paperback-inside.pdf`.
7. **Cover.** Choose to upload one they already have, and use `paperback-cover.pdf`. Leave the barcode to Amazon.
8. **The AI question.** Amazon asks if AI made any of the text, pictures or translations. Open `ai-record.txt` and answer from it. Pages you wrote from their answers count as AI-generated, even after they edited them. Saying yes is allowed. Hiding it isn't.
9. **Launch the previewer.** Go through every page. If it shows a warning, have them read it to you. Fix it, run `all` again, and upload the new file. When it's right, they approve it.

**Page three, rights and price.** If they made everything in it, they choose all territories. Put in the price. Then they **save it as a draft** and stop. Don't publish yet.

## Order a printed copy before anybody buys one

1. On the Bookshelf, find the paperback and open the menu with the three dots.
2. Choose **Request Printed Proofs**. Pick how many, up to five, and where it's shipping.
3. Submit it. Amazon emails a link within about four hours, and they've got 24 hours to buy it.

They pay for printing and shipping. It comes with "Not for Resale" on it. The delivery date shows up at checkout.

When it arrives, they read the whole thing with a pen. Look at the photos, the edge of every page, and the color of the cover. Fix what's wrong, run `all`, and upload both files again.

## The Kindle book

Create it from the same place. The details are the same, so copy them over. Upload `kindle-book.epub` as the manuscript and `kindle-cover.jpg` as the cover. Answer the AI question the same way. Open the previewer, and tap through the table of contents on the phone size.

**KDP Select** is a choice, and it's free. For 90 days at a time, the Kindle version can only be sold on Amazon, and they get paid when Kindle+ members read it. It's fine to say yes for a first book. It turns itself back on every 90 days until they switch that off, in the book's menu under Manage KDP Select.

## Publish

They read the description one more time, check the price, and press Publish. Then they wait. Amazon says most books show up within 3 business days, and somebody's very first paperback can take up to 6.

**What's locked after that**

| Can change any time | Locked, or nearly |
|---|---|
| The pages and the cover. Upload the new files and publish again | Title, subtitle and author on a paperback, after the first 72 hours. On a Kindle book, right away |
| Price, description, keywords, categories | ISBN and trim size |

If the page count changes by more than 10 percent, Amazon wants a new edition. So get the proof right first.

## When Amazon says something's wrong

| What it says | What to do |
|---|---|
| The page size doesn't match, or the margins are wrong. It may say the file is 6.125 x 9.25 | Their file's fine. That's a 6 x 9 page plus the extra edge that gets trimmed off. Have them pick the same size as `book.txt`, and **Bleed**. That's nearly always it |
| The cover is the wrong size | The page count changed after the cover was made. Run `all` and upload both files again |
| A picture is low resolution | Run `check`, which names the photo and the page. Use the original photo, not one sent through a chat app, or add `"small"` to it |
| Something's outside the margins | Find the page, and shorten the line or make the picture smaller |
| The title doesn't match | The cover, the title page and page one have to match, letter for letter |
| Anything else | Have them paste the exact words. Look it up on Amazon's help pages before you guess |

Only 2 new books of each kind can be created in a week, so don't make test ones.
