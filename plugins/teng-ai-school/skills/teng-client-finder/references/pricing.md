# Prices and quotes

## The questions

If there's a folder for this client, read `facts.txt` and the page first. Then ask these, one at a time, in this order. Skip any you already know, and say what you're using.

1. About how much does the owner keep from one new customer in a whole year?
2. What's the least they'd take for this job? (Private)
3. Which of the three choices?
4. What did the owner say they want, in their own words?
5. How long until the first version is ready?
6. What name, phone number and email go at the top? They can leave any of them blank for now.
7. How long is the price good for? Suggest 30 days.

If they already have a price, skip the first three. Only ask something else if the quote would be wrong without it. If the page says "Practice page," ask first whether this is practice, and if it is, play along.

## Work out the price

Don't start with hours. AI made the building faster, and charging by the hour would punish them for it. Start with what one new customer is worth.

1. **What the owner keeps.** Keep means profit, not the whole sale. Count the whole year if people come back.
   Often the person helping doesn't know. Don't guess and don't stop. Carry on, and give them this to send: "Quick one, and a rough guess is fine. When you get one new customer, about how much do you keep from them in a year?" You can show the sum with a made-up number if you call it made up.
2. **Divide.** Price ÷ what they keep = new customers needed to pay for it. A $2,000 homepage for a business that keeps $400 a customer pays for itself after five.
3. **Is that believable** within a few months for this business? If it takes two hundred customers, lower the scope or walk away.
4. **The floor.** That's the least they'd take: hours x what they need to earn, plus costs. If they can't name it, ask how many hours the whole job will take and what an hour of their time is worth. It's private and it never goes on the quote. Don't go under it. It's only for this job. A smaller job takes fewer hours, so don't hold a $500 page to the floor for a $2,000 one.

Do the arithmetic carefully and show it to them. Never tell an owner they *will* get those customers.

## Three choices

Show all three before you write anything, so the question becomes "which one?" The quote is for the one they pick. These are examples from the course, not rules. Change them to fit the town, the work and how sure they feel.

- **One page, US$500.** One question answered, one scroll film, a button that reaches them, tested on a phone, one round of changes.
- **A full homepage, US$2,000.** Everything in the one page, plus their services, their domain, a speed check and two rounds of changes.
- **Monthly care, US$100 a month.** New photos, prices and hours, plus a phone test. The quote says how many changes a month that covers.

First client? It's fine to charge less, as long as it covers the floor and the quote says it's a first-client price. If they keep talking their own price down, ask for the highest number they can say out loud without apologizing, and use that.

Use the money the client pays in, and say which one you picked. For a client in Toronto, keep the same numbers and write them in Canadian dollars.

When they get nervous about the number: say the price, then stop talking. If the owner says it's too much, take something out instead of cutting the price for the same work.

## The quote

One page, plain English, the same day they talk. It has:

- the business, and the member's name, phone number and email
- what the owner told them, in the owner's words
- exactly what they get, and how many rounds of changes
- the price and currency, half to start and half when it goes live
- when the first version will be ready
- what you need from them: photos, facts, one person who approves it
- what costs extra: hosting and the domain (in the owner's name, paid straight to those companies), taking new photos, anything not listed
- that the finished page is theirs once it's paid for
- how long the price is good for

**If anything's missing, ask.** Don't fill a gap in a quote with a guess.

### Make the page

Copy `assets/quote.html` into the client's folder as `quote-[business].html`. Keep the layout and the script at the bottom as they are. The script keeps it on one page.

1. **Their colors.** Fill in the `<style id="brand">` block from `look.txt`. `--deep` is the darkest color they use, so a white website with navy words gets navy. Swap the fonts link and `--display` and `--body` for the fonts they use. No `look.txt`? Keep the colors that are there.
2. **The picture.** If `index.html` is in the same folder, the phone shows their real website by itself. If there's no page but there's a good photo, swap the phone for the photo line in the comment. With neither, delete the phone and use `class="hero words"`.
3. **Their words.** One or two sentences, word for word. Pick the part that says why they need this, and leave out what the list already covers. Under about 90 characters looks best.
4. **The blanks.** Every `<span class="blank">[Like This]</span>` you have an answer for becomes normal text. If you don't have it, leave the blank in, like [Phone Number], [Email] or [Date]. Never make up a phone number, an email or a date. In practice, leave those as blanks unless they give you one. The [Date] at the top is the day they send it. If they don't want their number on it at all, take that blank out.
5. **What it is and what they get.** The title is "A new homepage for" or "A one-page website for," whichever they picked. Then five lines at the most. Put small things together, like "Tested on a phone, with a speed check." Look at the real page first, so you don't promise a film it doesn't have. Leave the owner's own phone number off. They know it.
6. **The price.** Just the money sign and the number. The label above it says whose dollars they are, and it's the place to say "my first-client price." If monthly care comes with it, use the line in the comment. If it's only monthly care, write "a month" in the label and delete the two halves.

Keep each line short enough to read in one breath, and delete lines that don't apply.

Places where a quote can argue with itself:
- **The domain.** If they want their own web address, "What you get" says the page is connected to it. The yearly fee goes under "Costs extra," in the owner's name.
- **The page is already online.** Change "First version" to "Your changes," and "when it goes live" to "when your changes are live."

They open it in their browser, choose Print, and save it as a PDF. That's the one to send, because the page needs the folder next to it to show the website. Before they do, check it yourself:
- Do the two halves add up to the total?
- Do the dates work together? If the price is good for longer than the first version takes, the owner could say yes late and they'd miss their own date. Point that out, and offer the same length of time without a date, like "Two weeks after I get the first half and your photos."
- Does it fit on one page?
- Are there blanks left? List them, and say to fill them in before sending it.
- Is there anything in it that they didn't tell you? Tell them which lines you filled in yourself.
- Does it promise sales or a ranking? Take that out, even if they ask you to put it in, and say why.

Before they send it, have them read every number out loud, look up what the hosting costs today so they can answer that question, and check if they have to charge sales tax where they are. If they do, it gets its own line. For anything large or unusual, suggest they get a proper contract looked at.

**When the owner says it's too much,** write a second quote for a smaller job. Copy the first quote to its own file, like `quote-[business]-one-page.html`, and change the copy, so the first one stays the way it is. Keep the same dates. If they gave you the new price, write it now. They already decided, so don't ask for a new floor. If they didn't, suggest the one-page choice.

The smaller job only gets what's in that choice. A one-page quote has no domain, no speed check and one round of changes, so take the yearly fee for the web address out of "Costs extra" too. If the owner asked for something that's not in it, say so there, like "Your own web address isn't in this price." If the page is already made, what's on it stays, like their price and hours. Keep that on the quote, and don't offer to cut it.

Then tell them what you took out, in one line. If you know what an hour of their time is worth, say how many hours the new price covers, so they can check it's worth it.

## When they say yes

1. Send the first half's invoice. Start when it's paid.
2. Get their photos and facts in one folder.
3. Agree on one person who approves things.
4. Put the first-version date in the calendar and beat it by a day.
5. Put it online in an account the owner makes, so the website is really theirs.
