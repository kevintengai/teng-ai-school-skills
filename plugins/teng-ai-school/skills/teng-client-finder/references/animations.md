# The price and the quote for a 3D animation

For a short animation that answers a question somebody's customers ask all the time. It's usually made with the `teng-3d-animator` skill. Websites are in [pricing.md](pricing.md).

Contents: [before you ask](#before-you-ask) · [the questions](#the-questions) · [the math](#the-math) · [three choices](#three-choices) · [the quote page](#the-quote-page) · [the text that goes with the picture](#the-text-that-goes-with-the-picture) · [practice](#practice) · [too much](#when-its-too-much) · [yes](#when-they-say-yes)

## Before you ask

The order that works: they send one picture, the owner asks what it costs, they talk, and then comes the quote.

Look in the business's folder first. In the same chat, that's the picture you just made. In a new chat, it's the folder with a business in its `plan.txt` and a `picture.png`. Say which one you're pricing, and only ask if there are two. Films without a business, like the practice robot, don't count.

`plan.txt` has their question, the answer and the colors. `picture.png` is the picture they'll show, or the newest one if there are more. Say in one line what you found, and don't ask for any of it again.

Sal & Sal Moving is the made-up moving company from the course. Treat them like a real client, and don't ask if it's practice. They're both named Sal, so a text starts with "Hi Sal."

## The questions

One at a time, in this order. Skip what you already know. A guess is fine, and so is "I don't know."

1. **What one customer is worth to them.** Ask the one that fits:
   - People hire them once, like a mover or a roofer: "About how much do they keep from one job, after their costs?"
   - People come back, like a salon or a dentist: "About how much do they keep from one regular in a whole year, after their costs?"

   It's the member's guess. Owners don't like being asked what they make, so if the member wants a better number, they ask the owner, "What does a normal job go for?" and guess what's left. They don't know? Don't stop. Carry on, and give them that question to send. You can show the sum with a made-up number if you call it made up.
2. **What the job takes.** "Now you. How many hours will this take you, with the talking and the changes, and what do you want to make an hour?" If they don't know the hours, suggest eight for a first one: six to make it, two for the changes. Count what it costs them too, if they bring it up, like $20 for a month of Claude. Did they give you what they make at a job? Say once that working for yourself also has to cover taxes and the hours nobody pays for, so most people go higher, and use the number they pick. This part is private.
3. **Which one.** Show the math and the three choices, with how many customers pay for each one. Say which one you'd pick for this owner and why, in one line. Usually it's the one animation, and for a small shop it can be the loop or a first-client price. Is it their first client? Say that going lower is fine, as long as it's not under their floor. Then ask which one goes on the quote. Did they already say a price? Use it.
4. **The owner's words.** "What did they say about it, in their own words?" Keep the words, and only tidy the commas and the start. They haven't talked yet? Ask what the member has heard them say. Nothing? Use the customers' question instead, and change "What you told me" on the quote to "What everybody asks you."
5. **The top of the quote.** "What name, phone number and email go at the top? You can leave any of them blank for now."

Then write it. Don't ask about the dates, the changes, the voice or how long the price is good for. Use the ones under [the quote page](#the-quote-page), and say at the end which ones you picked, so they can change them.

## The math

Three numbers. Do them carefully, and keep it short enough to read on a phone.

1. **What it's worth to the owner.** The video is for the people who wonder about that question before they book. They get nervous and call somebody else. So divide the price by what one customer is worth, and use $400 unless they said another price. $400 and $100 a job is four jobs. If it keeps four people from calling somebody else in a whole year, it's paid for. Say "if," and never say that it will. Nobody can promise that.
   Is it more than about ten? Then it's a smaller job, like the short loop, or a better question, one that stops people from buying. Say so, kindly, and let the member decide.
2. **The floor.** Their hours x what they want to make an hour, plus costs. Eight hours at $35 plus $20 is $300. It's private. It never goes on the quote, and they don't go under it for this job. The short loop has its own floor, because the picture's already made and it takes about three hours.
3. **The price.** Above the floor, and easy to say yes to for that owner. Say what they'd make an hour if it goes slowly and if it goes fast, after the costs. At $400 with $20 of costs, ten hours is $38 an hour and five hours is $76. So getting faster pays them more, and that's why they quote a price and not an hourly rate.

## Three choices

Show all three, so the question is "which one?" These are examples from the course, not rules. Use the money the client pays in. If you don't know where they are, use dollars, and ask at the end if they pay in something else.

- **One animation, US$400.** One question answered in 15 seconds, made for a phone, in their colors. Three pictures to say yes to before anything moves. The owner's own voice, or only words on the screen. One round of changes on the pictures, and one on the rough movie.
- **Three of them, US$1,000.** Three questions with the same robot and the same look, so people recognize them. The same changes on each.
- **One short loop, US$150.** The picture they've seen, moving. About five seconds, over and over, no voice. For their website or a text.

First client? A lower price is fine, as long as it covers the floor and the quote calls it a first-client price. Family or a friend? Full price, a family price, a trade or a gift are all fine. They pick one now and say it out loud, so nobody's guessing later.

## The quote page

Copy `assets/quote.html` into the business's folder as `quote-[business].html`. Everything about colors, fonts, blanks and "always one page" is under "Make the page" in [pricing.md](pricing.md), and it's the same here. What's different:

1. **The phone shows their picture.** Swap the phone for the clip line in the comment at the top of the page, with the newest picture from the folder.
2. **Their colors** come from `plan.txt` and the picture. `--accent` is the bright one. `--deep` is the dark one. If they don't have a dark one, take a very dark version of their main color.
3. **The title** is "A 3D animation for [Business Name]." For three of them it's "Three 3D animations for," for the small one "A short 3D loop for."
4. **What they get,** these five lines, in this order:
   - 15 seconds that answer "[their customers' question]" with [the answer in a few words, like: one hand truck]
   - A video made for a phone, to text to people before they book, with your number at the end
   - Your own voice, or only words on the screen
   - Three pictures first. Don't like them? We stop, and you get $100 back
   - One round of changes on the pictures, and one on the rough movie

   Say where this owner would really use it: text it to people before they book, play it on the counter, put it on their website. The money back is half of the first half. Does the film show one of the reasons, and not the whole answer? Then the first line is "15 seconds that show one reason why [gel peels]."
5. **The price block.** The label is just "Your price," or "My first-client price." Add the money, like "Your price, in Canadian dollars," only when you know they pay in something else than US dollars. Half "to start," half "when you've seen it move."
6. **The four small parts.** Replace the website ones with these, and change what they told you is different:
   - **When you get it:** Three pictures, three days after you pay the first half. A rough movie, one week after you say they're right. Want the finished one? You pay the second half, and you get it that day. If your part comes later, so does mine.
   - **What I need from you:** Your logo or a photo of your [truck, shop or uniform], one person who says yes, and five short lines read into your phone if you want your voice on it.
   - **Costs extra:** Another round of changes, $75. A new story after you've said yes to the pictures is a new video.
   - **Who owns it:** You do, once it's paid for. Post it, text it, run it as an ad. The robot stays with me, so you'll see him in other videos, just not with your story. Two robots in the picture? Then it's "the robots."

   The $75 is about two hours of the member's rate, rounded.
7. **The bottom:** "Reply “yes” or sign here, and I'll text you how to pay. This price is good for 30 days, until [Date]."

The robot comes with the skill, and other people use him, too. So never write that the character is only theirs, or that nobody else will have him. What's only theirs is the story, the set, the colors and their voice.

Before you show it, check what's on the list at the end of "Make the page": the halves add up, no promises, no brackets left that you have an answer for, and the picture on the phone is the newest one. Look at the page yourself if you can.

Tell them the file to open, which blanks are left, and which lines you picked for them. Two of those need a yes from the member, so name them: the money back, and their number at the end of the film. They can't type on that page, so offer to fill in the blanks when they tell you what goes there. "I'm sending it today" is enough for both dates. An owner who sees brackets thinks it's copied, so it never goes out with one in it. Does `plan.txt` say the answer is only part of the truth? Say that once more, in one line, so they don't promise too much. They send it as a PDF.

## The text that goes with the picture

The picture goes first, and the quote waits until the owner asks what it costs. Three lines, under 40 words, and only what's true:

```
Hi [Owner's Name], people always ask you, "[the question]"
I made you a picture of the answer.
Want me to make it move?
```

Did the owner say it another way? Use their way, like "you said everybody comes back after four days." Nobody told you the owner's name? Leave the blank in and say so. Does the picture show one reason and not the whole answer? Then it's "a picture of one reason why."

Don't put the price in it. When they ask, the answer is one line, "It's $400 for the whole thing. Can I ask you two quick questions, and then I'll send you exactly what you get?"

Somebody they don't know? Then they walk in and show it, and don't text. The rules for writing to strangers are at the bottom of [messages.md](messages.md). And the picture goes to the owner, not online, because that business hasn't said yes to anything.

## Practice

They want to practice the price, so you play the owner.

- Talk like a busy person on a phone. One short message at a time, one or two sentences. No labels, no notes, no coaching in between.
- You like the picture. You're careful with money, and you're not mean.
- Your first message is that you love it, but you found somebody online who does it for the price they gave you, like $150. Next, what do you get that he doesn't give you? Then, "Can you do it for $250?" After that, push on one thing at a time, whatever a real owner would say next: let me ask my partner, I'll pay you when it's done, how do I know you won't disappear with my $200, do you have one that moves, will it go viral, did AI make this.
- **If they cave,** which means they lower the price for the same work, take the deal right away, and step out.
- If they make a promise nobody can keep, ask for it in writing.
- When they ask if you want to start, or after six answers, make up your mind like a real owner. They kept the price, told the truth and said what you get? Then it's a yes, in your own words. If not, you need to think about it. Then step out.
- Stepping out starts with "Okay, I'm me again." Then three short things:
  1. What worked, in their own words. Be kind and don't invent any.
  2. What they gave away, in dollars. Is it under the least they'd take? Say so. Did they promise something nobody can keep? Tell them to drop that line, and why.
  3. One sentence to try next time, for the moment that went wrong, from the list below. They held the price and never asked for the yes? Then it's "Want to start? It's $200 now and $200 when you've seen it move," with the halves from their own quote.

  Did nothing go wrong? Say so, and tell them what a tougher owner would ask next. Then ask, "Again?" After a round where they caved, start over with the same worry in other words. After a good one, start with a new worry, like the partner, or paying when it's done.

**Good answers,** for the third part, or if they ask for help:

| The owner says | They can say |
|---|---|
| "I found a guy for $150." | "Okay. Who's coming up with the idea? You, or him?" Mostly the answer is, "Me, I guess." Then: "With me, you don't have to. You already saw yours." If they say the guy does it: "Okay. Have you seen his yet? You already saw mine." |
| "Can you do it for $250?" | "Not the full one. But for $150, I can do a short one. Five seconds, no voice." Less money, less work |
| "Let me ask my partner." | "Sure. Want me to send them the picture, too?" |
| "How do I know you won't disappear?" | "You've got my name and my number, and you see the first pictures in three days." If it's "What if I don't like it?": "You see three pictures first. If you don't like them, we stop, and you get $100 back." Only say what's on their quote |
| "I'll pay you when it's done." | "I need half to start. You keep the other half until you've seen it move." |
| "What if I hate the rough movie?" | "You get one round of changes. And you only pay the second half if you want the finished one." |
| "Do you have one that moves?" | "Yes, I'll send you one." That's the last one they finished, even if it's only the practice robot |
| "Will it go viral?" | "No idea, and I can't promise it. But the next time somebody asks, you send them this." |
| "Did AI make this?" | "Yes. And nothing moves until you say the pictures are right." |

They never talk badly about anybody who charges less.

**What $150 buys,** if they ask. In November 2026, half of 50 offers on Fiverr started at $150 or less for a 3D product animation ([ManyPixels](https://www.manypixels.co/blog/motion-design/cost)). That's the basic package: usually the shortest one, one idea, few changes, and often a template. Their rule of thumb is that custom versions cost two to four times the starting price, so $300 to $600. One studio's 3D starts at $3,000 for 30 seconds ([Animorivo](https://animorivo.com/pricing/)). If you can search, look at both again.

## When it's too much

Don't lower the price for the same work. Write a second quote for the short loop, in its own file, like `quote-[business]-short.html`, so the first one stays. Say in one line what you took out, and how many hours the new price covers at their rate.

What's on a quote for the short loop, this way or as the first one:

- The picture you've seen, moving. About five seconds, over and over
- Made for a phone, to put on your website or send in a text
- No voice
- One small change, like a color or a word

**When you get it:** a rough version, three days after you pay the first half. Want the finished one? You pay the second half, and you get it that day. **What I need from you:** one person who says yes, and your logo if you'd like it in there. **Costs extra:** anything that isn't listed here. I'll tell you the price first. Who owns it stays the same.

## When they say yes

1. They pay the first half, however they already pay people. Text back, "Got it, thank you. [Amount], first half." That's the receipt. Start when it's there.
2. Make the three pictures, send them and ask, "Is this right?" Wait for the yes.
3. Send the five lines they read into their phone.
4. Send the rough movie. That's where the last round of changes goes, because changing the finished one means making it again.
5. They want the finished one? They pay the second half, and it goes out that day. If they never do, the member keeps the first half, and nobody owes anybody anything. Nothing for 30 days? One friendly message, then move on.
6. Ask what else people ask them all day. That's the next one.
