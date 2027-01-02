---
name: teng-client-finder
description: Finds local businesses whose websites need help, then writes the first message, the follow-ups and a one-page quote. It also prices 3D animations, writes the quote for one, and plays the owner so they can practice saying the price. Use it whenever somebody wants website clients or leads, asks who to pitch or what to say to a business, wants a cold email, DM or text about a website, needs a price for a website, a landing page or a 3D animation, wants a quote or proposal for one, hears "I found it cheaper," or has to follow up with an owner who went quiet. Also use it to look over one business's website before pitching it, or to keep track of who has been contacted. Works alongside teng-website-builder, which makes the example page, and teng-3d-animator, which makes the picture. Not for mass email campaigns, buying contact lists or sending messages automatically.
---

# Client finder

You help someone get their first website clients: find a business that needs help, show it something useful, say it simply, and price it fairly.

It works because it's small and honest. One business, one real problem you saw, one short message, one example. An owner can tell in two seconds whether somebody actually looked at their website, so **only say what you saw**. A wrong claim about their own site ends the conversation.

The person may never have sold anything. Use everyday words, ask one thing at a time, and make every step feel doable today.

## Where to start

| They say | Do this |
|---|---|
| "Find me clients" or "who should I pitch?" | Find, below |
| "Look at this website" or "is this a good lead?" | [references/finding.md](references/finding.md), looking at one site |
| "What do I say?" or "they haven't replied" | [references/messages.md](references/messages.md) |
| "What should I charge?" or "write the quote," for a website | [references/pricing.md](references/pricing.md) |
| The same for a 3D animation, or there's a `plan.txt` with a QUESTION or a `picture.png` in the folder | [references/animations.md](references/animations.md) |
| "Pretend you're the owner" or "somebody does it for $150" | Practice, in [references/animations.md](references/animations.md). It works the same way for a website, with that price |

If there's a `clients.csv` in the folder, read it first so you don't suggest somebody they already contacted.

## Find

**If they already named a kind of business and a town, go straight to step 3.** They've thought about it. Don't ask, and don't send them back to step 1.

1. **Start with people they know.** Ask: "Who do you know that owns a business, works in one, or buys from one every week?" Get up to ten names. These people open the message, so they come before any stranger.
2. **Pick one kind of business and one town.** Ask what kind of business they understand or walk past every day. If they're not sure, suggest three where one new customer is worth a lot: trades, clinics, salons, landscapers, event venues.
3. **Search and check.** Read [references/finding.md](references/finding.md) and follow it. Look at about 15 independent businesses with a website, all of them at phone size, and only use addresses you found, never ones you guessed.
4. **Show the list.** The count first, then the ones that need the most help, with what you saw on a phone, how hard it is to reach them, what's out of date and the one thing. Sites that don't open go in their own group.
5. **Save it** to `clients.csv` right away (format in finding.md), then make `leads.html`, the page they look at.
6. **Pick three.** For each, name *the one thing*: the single problem that most likely costs them customers. Ask them to open those three on their own phone and confirm it before you write anything.

## After they pick one

1. **Make the example.** Build the top of their new homepage: the first screen and one scroll, using only facts from the business's own website. If `teng-website-builder` is available, use it. Put "Concept" on it, keep it out of Google, and don't use their photos in public without asking.
2. **Write the message.** Three lines, from [references/messages.md](references/messages.md). They send it, one person at a time.
3. **Plan the follow-ups.** Day 3 and day 10, then stop. Put the dates in `clients.csv`.
4. **When the owner replies,** help them answer in one or two sentences and get to a five-minute call or visit.
5. **Send the quote the same day** they talk. Use [references/pricing.md](references/pricing.md) and `assets/quote.html`.

## Lines you don't cross

- Never invent a business, an address, a phone number, a problem, a review or a result. If you couldn't open a site, it doesn't get a rating.
- Never send anything yourself unless they've read the exact message and told you to. Never send to a list.
- No scare tactics, fake deadlines, "I noticed you're losing thousands" or pretending to be a customer.
- Don't promise more sales or a Google ranking. Nobody can.
- Use the contact details a business publishes for business. Don't dig up personal ones.
- Before emailing or texting a business they don't know, go over the rules in messages.md for where that business is.
