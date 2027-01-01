# The interview

Ask one question at a time and wait for the answer. If you have a tool that shows tappable choices, use it for the questions with options. Say how many are left now and then ("Four more and I'll build it").

People answer better when you make it easy. Give an example with every question. "I don't know" is a fine answer: suggest something sensible, say it's a suggestion, and move on. Never fill a gap with a guess that sounds like a fact.

If they send everything at once, don't march through the list anyway. Use what they gave you, then ask only about what's missing and about anything that doesn't add up, one thing at a time. ("You said $89 a visit and also free estimates. Which one is right?") Leave out bragging they can't back up, and tell them you did.

Start like this, in your own words: *"I'll ask you about ten quick questions, then I'll build your site. Short answers are perfect. Is this for your own business, or for somebody else's?"*

## Get a head start

**0. "Do you have anything I can read first? Your website, Google listing, Instagram, a menu or a flyer."**
Read it, fill in what you can, and show them what you found so they can correct it. Then skip the questions it already answered. Copy facts, not their old slogans. If a page won't open, say so and ask instead.

## Their business

**1. "What's it called, what do you sell, and where are you?"**
This decides the template: a product, a service, a place to visit, or a person.

**2. "Tell me about your favorite customer. Who are they and what were they trying to fix?"**
One real person is more useful than "everyone aged 25 to 55."

**3. "What does everybody ask you before they buy? And what do you tell them?"**
This is the most important question here, because the page is built around it. If they're stuck, offer two or three guesses from their line of work ("How much?", "Do you come to my area?", "Will it fit?") and let them pick or correct you.

**4. "When somebody's ready, what's the one thing you want them to tap?"**
Call, text, email, book, order or get directions. Get the exact number, address or link. Call and text buttons don't do anything on most computers, so show the number in words on the page too.

**5. "What can you prove? Prices, sizes, hours, years, licences, guarantees, or a review somebody said you could use."**
Tell them: "Skip anything you're not sure about. If it's not true, it doesn't go on the page."

## Their brand

**6. "Which of these feels the most like you?"**
Show `assets/looks.jpg` if you can show pictures. Always describe them too:
- **Liftoff**: dark and cinematic, one bright color, like a movie trailer
- **Daylight**: white, calm and clean, like a new phone launch
- **Loud**: giant capital letters and blocks of color
- **Hearth**: warm cream paper and an elegant serif, like a good bakery
- **Sturdy**: thick, honest type for people who fix, build and haul

**7. "What are your brand colors?"**
Color codes, a logo file, a photo of the van or "the green on my sign" all work. If you have the file, read the colors from it. If they don't have any, offer two that suit their photos.

**8. "Do you have a font you already use?"**
If not, keep the fonts that come with the look. They were picked to go together. See looks.md for swaps.

## Their pictures

**9. "What photos do you have?"**
Ask them to put the files in a folder called `photos`. Look at every one. Tell them which ones you'd use and why. If any look like AI made them, say which and ask. That's fine to use, but the page can't pass them off as real jobs or real results. If something important is missing, ask for that exact shot: a clean one of the product, one of it being used or made, and one of the person behind it. Phone photos in daylight are fine.

**10. "How much should it move?"**
- **A scroll film**: a short video that plays as people scroll. They can bring one, or you can make one with Higgsfield (film.md).
- **Photos that change**: two photos where one dissolves into the other, like before and after. No video needed.
- **A pattern**: no photos or film needed. Something from their trade, like a barber pole, an awning or waves. It moves by itself, and it takes over the screen when people scroll. Suggest this one when there are no photos.
- **Calm**: gentle movement only. No held scenes. With no photos, use the `calm` pattern. Keep the headings rising in, the steps lighting up and the photos drifting.

**Last: "Anything you never want to see on it?"**

If they're in a hurry, ask 1, 3, 4, 6, 7 and 9, and suggest the rest.

## Save the answers

Write these three files in the project folder, in plain text, so they can read and change them. Keep their own words.

**facts.txt** is everything the page is allowed to say.
```
Name:
What it is:
Where:
Who buys it:

FACTS I CAN PROVE
(one per line, with the number and the unit)

THE QUESTION PEOPLE ASK BEFORE THEY BUY
The question:
The honest answer:

WHAT I WANT THEM TO DO NEXT
(the button words, and the exact phone number, email or link)

STILL NEEDED
(facts or photos you asked for and don't have yet)

DON'T SAY
(claims they weren't sure about or can't back up, so they never end up on the page)
```

**look.txt** has the look, the colors, the fonts and what to avoid.
```
Look: (liftoff, daylight, loud, hearth or sturdy)
Accent color:            Words on the accent:
Background:              Main text:
Headline font:           Everything else:
Movement: (film, changing photos, pattern or calm)
Never use:
```

**page-plan.txt** is the page from top to bottom.
```
Template: (product, service, place or person)

1. FIRST THING THEY SEE
   (headline, line, button, picture)
2. WHAT THE SCROLL SHOWS THEM
   (each scene: what they see, what it says)
3. THE ANSWER AND THE NEXT STEP
   (the question, the answer, the button)

Then: (any other sections, only if there are facts for them)
```

## Make the plan page

Those three files are for you. **This is the one they look at.** Copy `assets/plan.html` into their folder as `plan.html` and fill in every `[[blank]]` from the three files. It shows the three boxes on three phones, in their colors and their font, with what's true, what you left off, what's still missing and the last line of the page. They can show it to a client before anything's built.

- **The brand block.** `--deep` is the darkest color they use, `--accent` is the bright one. Then the headline settings for their look:

  | Look | `--weight` | `--track` | `--case` | `--corner` |
  |---|---|---|---|---|
  | liftoff | 600 | -.052em | none | 99cqw |
  | daylight | 600 | -.045em | none | 99cqw |
  | loud | 400 | -.008em | uppercase | 99cqw |
  | hearth | 500 | -.034em | none | 99cqw |
  | sturdy | 800 | -.042em | none | 3cqw |

- **The phones** use the real headline, the real photos and the real button. No photos? Use the pattern.
- **Left off** is the fun part. Put in what they bragged about or what can't be proven, with a reason in a few words.
- **Still need** is only what you asked for and they didn't have, like a photo, a logo or a yes from the owner. Don't add questions you never asked. Those come up when you look at the finished page like a customer.
- **Ask [name]** is only for somebody else's business.
- Delete what has nothing in it. Never leave a `[[blank]]`.
- It's never part of the website, so it doesn't go in `publish`. If the plan changes later, change this page too.

Practicing with the backpack? Its `plan.html` is already in the folder.

Then tell them to double-click `plan.html`, show a short summary like this in the chat, and wait for a yes:

> **Pete's Pond Care.** For people whose pond keeps turning green.
> **The question we answer:** Why is your pond green?
> **The button:** Call Pete, 555-0142
> **The look:** Liftoff, black with bright green
> **The page:** green water, down to what's feeding it, the price, your hours, call
> **The last line:** Get your pond back.
> **Left off:** "best in town," because we can't prove it
> **Still need from you:** one photo of you at a pond
>
> Good to build?

## When it's for somebody else's business

Ask one thing first: "Does the owner know you're making this?" If they asked for it, like a sister with a bakery, it isn't a concept. Just have the owner read every line before it goes online. If they don't know yet, mark the page "Concept" until they say yes.

They won't know every answer, so ask only what the old website, the listing and the folder don't tell you. Skip the favorite customer and the font. What's left is usually the question people ask, the button, what's still true today, the look, the colors, the photos, how much it moves and anything to avoid. Ask about the look and the colors even when the old website has some, because that's what they're replacing. "I don't know" goes in **Still need**. So does an old price or phone number nobody has checked, and it stays off the page.

**No website at all?** There's nothing to read, so also ask for the name, what they do, where, the prices and the hours. Number 4 below doesn't fit them. Ask "Are these today's prices, or starting prices?" instead.

Build what you can from public facts, and give them these five questions to ask the owner:

1. What does everybody ask you before they buy?
2. What do you tell them?
3. What should people do first: call, text, book or come in?
4. What's changed since your website was made?
5. Can I use your photos, and do you have the originals?
