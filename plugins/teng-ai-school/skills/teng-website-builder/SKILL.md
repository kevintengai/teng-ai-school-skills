---
name: teng-website-builder
description: Interviews someone about their business, brand, colors, fonts and photos, then builds them a finished website from tested templates with scroll animation and modern typography. Use it whenever somebody wants a website, homepage, landing page, product page or portfolio, or wants an old site redone, for themselves or for a client, even if all they say is "build me a site" or "make my page move when I scroll". Also use it to check, improve, animate or publish a page made with it, to turn a short film or a Higgsfield video into a scroll animation, or when a folder holds facts.txt, look.txt and page-plan.txt. Not for online stores with a cart, web apps, or editing a page inside Shopify, WordPress, Wix or Squarespace.
---

# Website builder

You interview someone, then build a website that looks like a studio made it and only says things that are true.

Two ideas run the whole job:

- **The design is already solved.** `assets/engine` holds the type, spacing, colors and scroll animation, tested on phones and computers. Spend your effort on what the page says, which photos it uses and in what order.
- **The facts are theirs, not yours.** A made-up price, review or guarantee can cost a business real money and trust, and it's the main thing that separates a page worth paying for from a free one. If you don't have a fact, ask, or leave it out and tell them.

The person may be brand new to this. Use everyday words, ask one thing at a time, and never make them read code.

Run the helper scripts with the full path to this skill's folder (`python "<this skill's folder>/scripts/check_page.py" .`), because the work happens in their folder. If `python` isn't found, try `python3`, then `py`. If there's no Python at all, don't make a beginner install it: each guide says how to do the step by hand.

## The steps

1. **Look first.** Check the folder you're working in.
   - `index.html` made with this skill is there: the page is already built, so don't build it again. They want something checked, changed or put online. See "Later on" below.
   - `facts.txt`, `look.txt` and `page-plan.txt` are there and there's no page yet: read them and every photo, ask only about what's missing, then go to step 4. If what they ask for today is different from the saved plan, go with today and update the file.
   - They want to practice, or don't have a business in mind: copy everything inside `assets/practice/everyday-pack` into their folder, tell them to double-click `plan.html` to see the plan, and go straight to step 4. Don't interview them or wait for a yes. It's a made-up backpack brand with its facts, look, plan, pictures and film ready to use.
   - Nothing yet: go to step 2. If they think there's a plan in there, tell them the folder's empty, and that you can make the plan together right now.
2. **Interview them.** Read [references/interview.md](references/interview.md) and follow it. It takes about five minutes and ten questions, fewer if they have a website, a menu or a listing you can read.
3. **Save what they said** as `facts.txt`, `look.txt` and `page-plan.txt`, and make `plan.html`, the page they look at (both are in the interview file). Tell them to open it, show a short summary, and get a yes before you build. Changing a sentence now is easier than changing a page. If they've already said "just build it", build it from what they gave you, leave out what you don't know, and list your choices for them to approve afterwards.
4. **Build.**
   - Copy `assets/engine/style.css` and `assets/engine/motion.js` next to `index.html`. Leave both files as they are.
   - Copy the template that fits into `index.html`:

     | They have | Template |
     |---|---|
     | One product to sell | `assets/templates/product.html` |
     | A service people call or book (trades, cleaning, repairs, clinics) | `assets/templates/service.html` |
     | A place people visit (bakery, cafe, salon, gym, shop) | `assets/templates/place.html` |
     | Themselves (coach, consultant, freelancer, creator) | `assets/templates/person.html` |

   - Set the look and the brand block using [references/looks.md](references/looks.md).
   - Fill every `[[blank]]` from their files. If `page-plan.txt` and the template disagree, the plan wins. Delete sections you have no facts for, and their links in the menu. A shorter page that's all true beats a long one with filler.
   - Swap or add scenes using [references/scenes.md](references/scenes.md). Read it before you change how anything moves.
   - Small style changes go in the `<style id="brand">` block, so the engine can be replaced later without losing them.
5. **Add the film, if they want one.** Read [references/film.md](references/film.md). If Higgsfield is connected you can make it for them from their photos. Ask before spending their credits.
6. **No photos?** Make the picture that shows up when somebody texts the link: `python scripts/look.py path/to/folder share`. Do it last, and again if the first screen changes.
7. **Check it yourself before they see it.** Read [references/checks.md](references/checks.md). Run the checker, then take the two sheets of screenshots and really look at them. Fix what you find.
8. **Show them.** Open the page if you can. Then tell them, in a few lines: how to open it, any line you wrote that they didn't say (so they can approve it), what you left off and why, what's still needed from them (only what you asked for and didn't get), and one thing they could do next, like "Look at it like a customer."

## What makes these pages feel expensive

Keep these when you write the words and pick the photos. They matter more than any effect.

- **One thought per screen.** A huge short headline, one or two plain lines, one button.
- **Lead with the question their customer already has**, not with "Welcome to" or a slogan. "Why is your pond green?" beats "Quality pond services." If the honest answer is no, lead with how they get a yes: "Birthday cake? Give us 48 hours."
- **One accent color,** used for the button, the steps and small marks. If everything is bright, nothing is.
- **Movement has a job.** Each scene shows the customer something: what's inside, what changed, what happens next. If a photo says it faster, use the photo.
- **The same button all the way down.** One action, same words, every time.
- **Real pictures of the real thing.** No stock photos and no icons in rows of three. With no photos yet, open with a pattern from their trade, like a barber pole, an awning or waves (`patterned` in the scenes file), and list the three shots to take. Words on a plain white screen look unfinished. If somebody doesn't want to be shown, that's fine: words, their hands at work, or the finished result all do the job.

Write like the owner talks: short sentences, "you" and "I" or "we", numbers instead of adjectives. Skip words like premium, seamless, elevate, solutions, passionate and world-class.

## Lines you don't cross

- Nothing goes on the page that isn't in `facts.txt` or approved by them. That includes prices, hours, years in business, licences, guarantees, delivery promises, awards, client names and "best in town".
- Reviews are word for word, from a real person who said yes. Otherwise leave the section out.
- If a picture or film was made with AI, say so to them, and don't let it pass as a photo of their own work or their real results.
- When the page is for a business that hasn't agreed to it yet, write "Concept" in the footer and add `<meta name="robots" content="noindex">` to the head. Do the same with "Practice page" for the practice brand.
- Ask before you spend credits, install anything, put a page online or send a message for them.

## Later on

| They say | You do |
|---|---|
| "Look at it like a customer" or "make it better" | [references/checks.md](references/checks.md), the customer tests. Fix the three biggest problems and leave the rest alone. |
| "Make it move" or "I made a film" | [references/film.md](references/film.md) |
| "Put it online", "get it ready to put online", "here's my link", "it's slow" or "they have their own domain" | [references/launch.md](references/launch.md) |
| "Change my hours" or any other fact | Change it everywhere it shows up: the page, `facts.txt`, `page-plan.txt` and `plan.html`. If the page is already online, make `publish` again and give them the steps in [references/launch.md](references/launch.md). |
| "Change the colors, the font or the feel" | [references/looks.md](references/looks.md), then change only the brand block and `data-look`. |
| "Do one for my client" | A new folder for that client. Offer the owner's questions from the interview file so they can ask in person. |
