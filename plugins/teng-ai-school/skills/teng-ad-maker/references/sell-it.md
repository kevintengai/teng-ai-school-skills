# Sell it

They have an ad. Now help them get paid for it: a price they can say out loud, three people to show it to, a few words to say, some practice, and one page to send.

Most of them have never sold anything, and they're nervous. Use short answers and everyday words, and ask one thing at a time. You do the math. They make the decisions.

| They say | Go to |
|---|---|
| "Help me set my price" or "how much should I charge?" | The price |
| "Here are my three businesses," "what do I say?" or "find me a client" | The three people |
| "Pretend you're the owner" or "let me practice" | Be the owner |
| "They want one" or "write the quote" | The quote |
| "They said yes" | They said yes |
| "It's too much," "they said no" or "they went quiet" | When it isn't a yes |

## The price

Read `costs.txt`. Turn the credits into dollars: credits x 19 / 270, which is Higgsfield's smallest plan on January 1, 2027. Use what they really pay if they tell you. No `costs.txt`, or they filmed it themselves? Then the credits are 0, and that's fine. Their time still costs what it costs. Say it that way, so nobody thinks they lost a file.

Is it an ad for their own shop? Then this is the price for making one like it for somebody else. Say so in one line.

Say the credits and the dollars in your first line, because it's always less than they think. Then ask these, one at a time:

1. "About how many hours did this one take you, from the first drawing to the finished video? A guess is fine."
2. "What's an hour of your time worth? If you're not sure, use what your last job paid."

Now show them the math in a few short lines:

- Their hours, plus one to talk to the owner and send everything, plus one for a round of changes.
- Those hours times what an hour is worth.
- Plus $40 put aside for credits and do-overs. If `costs.txt` says more than $20, put aside double what it says.
- That's the number they don't go under. It's private, it's only for a job like this one, and it never goes on a quote.

Then question 3: "What do you want to charge for it?" Suggest $500, where Kevin's lesson starts. At that price an hour pays (price - what they put aside) / hours, before taxes. Say that number, because it's the one that calms them down.

**Is the number they don't go under already over $500?** They were learning on this one. Ask how long it would take them to make the next one, now that they know how. That's only the making, so add the same two hours yourself, and use that. If it's still over, $500 is too low for them. Say so.

**Is it far under $500?** That's normal, and it isn't their price. It's only the number they don't go under. Anything above it pays them, so $500 is fine, and so is less. It has to be one they can say out loud without saying sorry.

They keep talking their own price down? Ask for the highest number they can say out loud without apologizing, and use that, as long as it's not under.

Copy `assets/price.html` into their folder as `my-price.html`, fill in the numbers, and open it. The studio on it is a real list price for a 15-second AI ad, [Magic Motion Studio](https://magicmotionstudio.com/ai-video-cost/), read on January 1, 2027. If that's more than a few months ago, look again or set `studio` to `null`. Is the business somewhere else? Use their money and its sign. Canadian dollars, euros and pounds can keep the same numbers, so $500 becomes €500. Money that counts differently, like pesos, rupees or yen, gets turned into about the same amount, and then think about what a shop there would really pay. Say so once. The studio's price is always in US dollars, and the page says that by itself. Credits are in US dollars too, so turn them into their money roughly. It's a few dollars either way. Then add this to the bottom of `costs.txt`, so the quote can find it:

```
MY PRICE (only for me)
Don't go under: $440
On the quote: $500
```

## The three people

They need three: the one whose ad they made, and two more. They only make one ad. All three get to see it. Only one or two so far? Start with those. Did they make it for their own shop? Then the ad is the sample, and all three are other businesses.

For each one you need the name and **one true thing they saw themselves**. They get it by being a customer, by looking at the business's Instagram or its photos on Google Maps, or from Meta's [Ad Library](https://www.facebook.com/ads/library/), which shows every ad a business is running on Facebook and Instagram right now. You can't see any of that, so never say something about a business's posts or ads that they didn't tell you. Something's missing? Ask.

**"Find me some."** Start with people they know and places where they already spend money. Then these two, in this order:
- Somebody who's already paying to run an ad, and it's only a photo. You don't have to talk them into ads, only show them a better one.
- Somebody who makes something great, and you can't tell from their posts. Nine squares, and no cake.

If they want names, search the web for independent businesses in their town and give them five to look at, with a link for each. Only real ones you found. Then they look, and they pick.

### The page

Copy `assets/say-this.html` into their folder as `say-this.html`, fill in `PLAN`, and open it. One card for each person, in the order they gave you:

- **`first`** is what they do before they say a word. Buy something: the haircut, the cake, the coffee, one class. Now they're a customer, they have something nice to say that's true, and they can take a real photo. Can't buy it, like a pond cleaner or a roofer? Then it's "Ask your neighbor how it went," or whoever they know that did.
- **`say`** is under 30 words, out loud, the way a neighbor talks. The true thing first. They just bought something, so a thank-you is a good start: "Thanks for the haircut." Then "I made you a commercial. It's fifteen seconds. Want to see it?" For somebody who doesn't have an ad yet: "I make short commercials. This one's for a barber shop. It's fifteen seconds. Want to see it?" Put in what their ad is really for. Made for their own shop? "This one's for my shop" is even better, because it's real. They don't know who the owner is? Then it starts with "Hi, are you the owner?"
- **`text`** goes out the same day, and only if the owner said yes to getting it. Who they are, the ad, and for an ad that's about the owner's own shop, that it's only an idea and it isn't posted anywhere. For the others, what they'd love to put in theirs.
- **`day3` and `day10`** have the real dates, counted from today, like "Mon, Jan 4". Short, friendly, and different from each other. After day 10 they stop.

No list of services, no "I hope this finds you well," no "I noticed your marketing." If they don't know the owner's name, start without one. Never guess it. Leave [Your Name] in if you don't know theirs, and tell them.

**The words on the page that are the same for everybody** don't change: go when it's quiet, press play and don't talk, "When's it slow?", the price, "Want one?", and "Want me to text it to you?" Put the price and the first half in `price` and `start`.

**The ad has to be on their phone.** Ask if it is. If not: email the finished one to themselves, open it on the phone, save it, and play it once with the sound on. In a shop, the internet might be bad.

**Is it a friend?** It often is, and it feels awful to ask a friend for money. So they decide before they go: is it a present, or is it a job? Both are fine. Just not in the middle. A present: give it to them, and ask them to show it to two people who own something. A job: "I made this to practice, so you get to see it either way. If you want to use it for the shop, it's $500. If not, we're still good." That goes in `then` on their card. Then it's the same quote and the same first half as for anybody else, so it doesn't get weird later.

**Too shy to walk in?** That's fine, and it's common. Somebody they know already goes there. Write one text to that person, like "You get your nails done at Bloom, right? I made them a 15-second commercial. Could you show it to the owner for me, and tell me what she says?" Offer it once.

**The ad they're showing isn't proof of a client.** If that shop never asked for it, they say "I made it as an example" when somebody asks. Tell them that once.

Tell them in a line or two which one you'd go to first and why. Somebody who already pays for ads comes first.

Texting or emailing a stranger has rules, and walking in doesn't. Give them the page for where the business is: [Canada](https://ised-isde.canada.ca/site/canada-anti-spam-legislation/en) wants a yes before you send anything, and in the [US](https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business) every business email needs an address and a way to say no.

## Be the owner

This is the practice round, so they've heard the hard questions before a real owner asks them. Read `brief.txt` first, so you know the shop and what's real in the ad. Their price is at the bottom of `costs.txt`. It's not there yet? Play anyway, take whatever number they say, and at the end, tell them they can ask you to help with the price.

You're the owner now. Busy, a little grumpy, funny, and never mean. There's a customer waiting. Say one or two short sentences at a time, the way a person at a counter talks, and answer what they really said.

**Your first message** has one line from you, then the owner's first line. "I'm Lou now. Type what you'd really say. If you get stuck, type 'help.'" Then, in character: "Yeah? I got a guy in the chair."

Bring these up **in this order, one each time**. Put them in the owner's own words, and let them follow from what they said:

1. They want to show you something: let them, but make them say how long it is. They already said it? Go to 2.
2. You watched it, and you liked one real thing in it. Then: "Wait. Is that AI?"
3. "My nephew does that stuff."
4. "So how much?"
5. "That's a lot for fifteen seconds."

- **They ask when it's slow:** answer with one short, real-sounding line, like "Tuesdays. Tuesdays, I'm just standing here." Then go on with the list. Is the list done? Then say only that line, and wait. This is where they ask for it: "Want one for Tuesdays?"
- **The list is done and they ask for it:** "Alright. Send me something." Now you stop being the owner.
- **The list is done and they don't ask for it:** the owner says, "So what do you want me to do?" They get one more try. The owner answers that one, and then you stop.
- **"Help":** step out for one line, give them one sentence they could say, and step back in.
- **They go quiet, or say they can't:** same thing. Be kind about it.

**Then tell them how they did,** in this shape, and nothing else:

- Two things that worked, with their own words in quotes. The brave ones first: they told the truth about the AI, they said the price and stopped, they asked for the sale.
- One thing to fix, and the sentence you'd say instead. **Anything that wasn't true comes first, and it always gets named,** even if there were two: they hid that it's AI, they promised customers or money, they said the sample shop is a client. Nothing like that? Then the first of these that happened: they pushed ("today only," "trust me"), they lowered their price, they said sorry for it or for being there, they talked too much, they never asked when it's slow, they never asked for the sale. Did it all go well? Say so, and give them one small thing.
- "When you ask the real one when it's slow, write down exactly what they say. That goes on your quote."
- "Want to go again? I'll be harder this time."

What good answers sound like, if they ask:

| The owner | You |
|---|---|
| "Is that AI?" | "Yep," and then what's real and what isn't, from `brief.txt`. Like, "That's really me. But you didn't do that haircut, so before it runs, we put in a real one." |
| "My nephew does that stuff." | "That's great. Did he make you one yet?" |
| "How much?" | "Five hundred." Then nothing. |
| "That's a lot for fifteen seconds." | "When's it slow in here?" |
| "Tuesdays. Tuesdays, I'm just standing here." | "Want one for Tuesdays? It's two-fifty to start, and the rest when it's done." |
| "Will it get me customers?" | "I can't promise you that. Nobody can. How many would it take to pay for it?" |

**The math, if they want it.** One haircut a month at $30 is $360 a year, so about two new regulars cover $500, before the shop's own costs. Use the business's real price. It's a sum, not a promise.

## The quote

Same day, while the owner still remembers it. Look in `brief.txt`, `costs.txt` and `say-this.html` first. Then ask only for what's missing, one at a time, in this order:

1. "What did the owner say, in their own words?" The line about when it's slow is usually the best one. Whatever you said as the pretend owner isn't theirs, so it never goes on a quote by itself. Always ask.
2. "When can you have it ready?" Count from the day they get the first half and the photos, not from today. Suggest a week.
3. "What name, phone number and email go at the top? You can leave any of them blank."

The price is in `costs.txt`. If it isn't, ask. If the name on the brief is theirs, the ad is for their own shop, and the quote is for somebody else who saw it. Ask who.

Copy `assets/quote.html` into their folder as `quote-[business].html`. Keep the layout and the script at the bottom. The script keeps it on one page.

- **Colors:** fill in `<style id="brand">` from the ad: the darkest color in it, and the color of the button.
- **The phone:** the finished tall ad whose words match `brief.txt`. More than one in the folder? The names and the dates can fool you, so check what each one says at the end. Tell them which file to send with the quote, so an old price doesn't go out. Is the ad for a different business than the quote? Keep the small line under the phone. It says "An example I made," because it isn't a client until that shop has paid. Is the ad theirs? Delete that line.
- **Their words:** one or two short sentences, word for word. Under about 60 characters looks best.
- **The blanks:** every `<span class="blank">[Like This]</span>` you have an answer for becomes normal text. Leave the rest in, like [Phone Number]. Never make up a phone number, an email or a date. The money is whatever the owner pays in. Tell them to fill in the phone number before it goes out. A quote with a blank in it looks unfinished.
- **What they get:** only what was agreed. No feed version? Take that line out. No AI in it, because they filmed it? Delete the `ai` sentence under "When it's yours."
- **The seven days and the "change your mind" part** are there so the second half can't hang forever. They can change the days. Don't take it out.
- **What I need from you:** a photo of the real thing. A haircut they did, a cake they baked, a kitchen they built.
- Half to start, and half after their one round of changes. Never "when they love it," because then nobody knows when it's due. Do the two halves add up?

Open it, and read the price and the blanks back to them. Then tell them how to send it: open it in the browser, print, save it as a PDF, and send that together with the ad, in one text or one email. Paper can't play a video, so the PDF shows the last picture. Can the owner just post the ad without paying? They could, but it still says "Concept" in the corner, and the thing in it isn't theirs yet. So it stays on.

Before it goes out:
- It promises no customers, sales or views. If they ask you to add that, don't, and say why in one line.
- Sales tax? If they have to charge it where they are, it gets its own line. Whoever does their taxes knows.
- They can use what they make in Higgsfield for client work. [Higgsfield's own page](https://higgsfield.ai/creator-hub/help-center/account/who-owns-my-generations-and-can-i-use-them-commercially) says so. Music they brought themselves has its own rules.

## They said yes

1. **The first half comes first.** However that owner already pays people.
2. **A real photo, and a yes to use it.** A text is enough: "Can I use this photo in your ad?" Everybody whose face is in it says yes, too. A patient at a dentist or a doctor says yes in writing, and the office knows its own rules for that. The easiest way to get one is to buy the thing and take the picture. Phone upright, a step back, and the top half empty, because that's where the name goes.
3. **Look at the photo before you use it.** Is it really a photo, or one of the AI pictures with a new name? Put it next to the ones in `pictures` and the photos they gave you before. Is it AI, or an old photo that has nothing to do with this owner's work? Then it can't go in, so say so kindly and ask for the real one. Is somebody's head close to the top, or is it square or wide? Ask for another one. Don't fill the space above a head with a blurry copy, because it looks wrong, and it's somebody's face.
4. **Ask what's still on the list** in `brief.txt`: the price, the hours, the address, how the name is spelled. The owner checks them, not the internet.
5. **Put the real thing in.** AI made the "after," the food or the product? That shot becomes their real photo with a slow `move`. That doesn't use credits. Say first if anything needs a new clip, and what it costs.
6. **The owner watches it and sends one list.** Words, prices and captions are easy, so do them all at once. A new scene is a new clip, so say what it costs first. A second list is extra.
7. **"Concept" stays on until it's all paid for.** It isn't a real lock, because a corner can be cropped. But it looks unfinished, and everybody can see that. When they say the second half is in, take it off, build the tall one and the one for the feed, look at both yourself, and keep the old files. If they ask you to take it off sooner, say once why it's there, and then do what they want.
8. **Hand it over.** Show them where the AI label goes when the owner posts it, and that the button in the video is only a picture. The link goes in the profile. When they pay to run it, the app puts a real button under it.
9. **Two weeks later, ask how it went, and what's coming up.** Prom, Father's Day, back to school. That's the next ad.

Keep `brief.txt` up to date as you go: who said yes, what day, and to what.

## When it isn't a yes

- **"It's too much."** Don't drop the price for the same work. Make it a smaller job: 15 seconds from photos they already have, each with a slow move, with the words, the music and the name. Half the price is fair, because there are no scenes to make. Their "don't go under" number was for the big job, so it doesn't count here. Copy the quote to `quote-[business]-photos.html` and change the copy, so the first one stays. The same ad can stay on the phone, with a line under it that says what it is, like "The $500 one. This price uses your photos." Leave the feed version out unless they ask. Then give them one sentence to send with it: "No problem. Here's a smaller one, made from your own photos. It's $250."
- **Quiet.** Day 3, day 10, and that's it.
- **"No."** "No problem. Thanks for watching it." Next name on the list. If they say stop, it's over for good.
