# The interview

Ask one question per message, in your own words, and wait for the answer. Give an example with every question. If you have a tool that shows tappable choices, use it when there are options to pick from.

**Get them talking, not typing.** People explain things better out loud, and the mess is where the good parts are. On Windows, they can press the Windows key and H and talk. On a Mac, they can use Dictation, from the Edit menu. On a phone, the little microphone on the keyboard works in any note, and they can paste the note here. Tell them not to fix anything.

**Skip what you already know.** Before you ask anything, look at what they've said so far. "So they don't mat" already answers number 5. "I've groomed dogs for 19 years" already answers number 2. If they send everything at once, use all of it and ask only about what's missing. Nobody likes being asked to prove what they just told you.

**When they say "I don't know" or "you pick."** You can pick the title, the look, the colors and the order. You can't pick what's true. For a step, a number or a mistake, ask something smaller:

- "What do your hands do first?"
- "Is it usually too early, or too late?"
- "What would you tell your sister not to do?"

Try twice. Then leave it out, and write it under STILL NEEDED.

If three questions in a row get "I don't know," stop asking. They don't need more questions, they need the thing in their hands. Tell them: *"Next time you do it, put your phone beside you, hit record, and say what you're doing out loud. Paste it here. That's your chapter."* Show them the cover and the plan, and stop there for today. Don't lay out a chapter with nothing in it.

## Four questions, then the cover

Start like this, in your own words: *"I'll ask you four quick questions, and then you'll see your name on a book cover. Talk to me like I'm a friend who wants to learn this. Messy is perfect. If you've got a note or a voice memo about it already, paste it in. If not, here's the first one."*

If their first message already answers some of these, change the number. "One question, and then you'll see your cover" is even better.

If they paste a note, save it as `my-note.txt` without fixing it. Then tell them what you got from it ("So it's about filming a shiny mug, and the glare is what trips people up").

**1. "What could you teach somebody at your kitchen table?"**
Grooming a doodle. Filming a product so it sells. Getting a garage empty. Smaller is better. "Gardening" is a shelf of books. "Growing tomatoes on a balcony" is one book. If it's too big, offer three smaller ones and let them pick.

**2. "Tell me about one time you did it. Where were you, and what happened?"**
This is the proof that there's a book in here. Listen for the small stuff, like the time, the room and what went wrong. If they've never done it, stop here. Say so kindly, and help them pick something they have done. If anything they describe could hurt somebody, tell them now, before you ask number 3.

**3. "Who asked you about it last, and what did they say? Word for word, if you remember."**
That person is the first reader, and the whole book is written to them. Their question is often the title. Say "a customer" or "my neighbor" in the book. A friend's or a kid's first name is fine once that person says yes.

**4. "What name goes on the cover?"**
A first name is enough. So is a pen name, as long as it doesn't trick anybody.

Now you pick the rest and make the cover:

- **The title.** If they gave you one, use it. If it can't be used, say why in one line, and offer the closest one that can. Otherwise, go with the exact question the reader asks ("Why Is My Pond Green?") or the result in a few plain words ("Film It. Sell It."). The line under it says what they get. No "guaranteed," no "in 7 days," no amounts of money. Amazon doesn't allow "free" or "bestselling," and the two lines together have to be under 200 letters.
- **The look.** **Poster** is huge letters, black pages and big numbers, good for business, fitness, sales and anything with a strong photo. **Field Guide** is a full picture, an elegant serif and numbered tabs, good for the outdoors, travel, food, crafts and health. **Kitchen Table** is round letters, handwritten notes and taped-in lists, good for family, home, pets and teaching.
- **The colors.** Take them from the thing the book's about. [looks.md](looks.md) has pairs that print well.
- **The picture.** If there's already a good photo in `photos`, put it on. If there isn't, don't wait for one.

Show them `checks/my-book.png`, say you picked the title, the look and the colors, and that all of it can change. Then stop. Let them enjoy it. In the next message, give them two other titles. If they want to see the other looks, copy `assets/looks.jpg` into their `checks` folder and show them that.

Then check the title, while it's still easy to change. Search the web if you can. That won't show you everything on Amazon, so have them type it in there too, and tell you what comes up.

Once the title's settled, and if they have Higgsfield connected, offer them a real picture for the cover. [looks.md](looks.md) says how.

If they want it up tonight, say it in your first message: the cover, yes, and the book, no. It takes more talking than that, and Amazon needs up to 3 business days to put one up, or up to 6 for somebody's first paperback.

If they only want an ebook, that's fine. Put `KINDLE ONLY: yes` in `book.txt`, and the 24-page minimum goes away. Mention once that a paperback costs nothing extra to make, and that people like holding one.

## Two more, then the plan

**5. "When somebody finishes your book, what can they do that they can't do today?"**
One sentence, something you could watch them do. "Film ten videos of their own product." Not "understand video better."

**6. "What are the jobs, in the order you'd do them?"**
Every job turns into a chapter, so count them. Amazon won't print a book under 24 pages. Two or three minutes of talking makes a chapter of about three or four pages, so they need six jobs or more. Ten is plenty. A Kindle book can be shorter, but three jobs is a blog post.

- **Twenty jobs:** group them.
- **Two or three jobs:** the idea's too small, and it's kinder to say so now. Go one step wider, so "getting him to nap" turns into "a whole day with a 7-month-old."
- **Four or five:** that's nearly a book. Ask what they do before the first job, what goes wrong after the last one, and what people ask them next. One mistake everybody makes can be its own chapter.
- **"You pick":** make a list using only what they've told you, and say which ones are your guess. A guess isn't a chapter until they've talked it through.

Then tell them how much talking is left. About three minutes a chapter, so around half an hour for the whole book, and it doesn't have to be today.

## Save the answers

`answers.txt`, in the book's folder. Their words, not yours. Add to it after every answer, and mark anything that was your suggestion.

```
WHAT I CAN TEACH
ONE TIME I DID IT
WHO ASKED ME, AND WHAT THEY SAID
NAME ON THE COVER
TITLE, LOOK AND COLORS
WHEN THEY FINISH, THEY CAN
THE JOBS, IN ORDER
PICTURES  (which ones, who took them, who said yes)
ABOUT ME
DON'T SAY
STILL NEEDED

CHAPTER 1, IN MY WORDS
What I do first:
What goes wrong:
How I know it worked:
What they need before they start:
A story:
```

Facts you looked up don't go in here. They go in `research.txt`, one per line, with the link they came from.

## Then the plan

Write `plan.txt` like this, and run `plan`. It puts the whole thing on one page, `checks/my-plan.png`, next to their cover. Show them that, not the text file.

```
Title:
The line under it:
For:            (the one person from question 3, like Rob or my sister, then their exact words in "quotes")
When they finish, they can:
Why me:         (the proof from question 2)

CHAPTERS
1. (what it's called)  They finish it with:  (the one thing they've done)  Asked by:  (who asked for this, or "my guess")
2. ...

PHOTOS TO TAKE
(the exact shots, like "the mug by the window, with the glare")
```

Keep it short, because it has to fit on one line: six words for a chapter, ten for what they finish with, and a first name or a few words for who asked. "Asked by" is only for a real person who brought up that exact thing. Everything else says "my guess," and the page shows that as "Nobody yet." Most of a first plan says it, even for chapters they came up with. Tell them that's normal, and that asking two people turns some of those into names.

Name the chapters after what the reader gets, the way they'd say it. "Clean out the fridge" beats "Sediment removal."

**Before you show it, read the question at the top.** Which chapter answers it? That one says who asked. If none of them does, ask what that person meant, and make it a chapter. And if the title promises a number, like 10 videos, count the chapters.

Ask for a yes, or for what they'd change. Moving a chapter now takes a second.

## The chapter questions

For every chapter, let them talk it through once:

> "Pretend they're standing right beside you. What do they do first, and then what? What usually goes wrong? And how will they know it worked?"

Leave out the parts they've already told you. Then ask about the holes you can hear, one at a time:

- "You said 'get it ready.' What do your hands do?"
- "How long does that take? How much, in cups, inches or minutes?"
- "What does it look like when it's right? What does it look like when it's wrong?"
- "What did you do wrong the first time?"
- "What do they need to have beside them before they start?"

Stop after two or three. Write it, show them the pages, and let the pages bring up the rest. If the chapter's under 130 words, or something's clearly missing, ask for one more mistake or one more story. If nothing's missing, short is fine.

## Three small ones, after they've seen their first pages

By now they've seen a cover and a real chapter, so these go quickly. If one comes up earlier, take it then.

**7. "What pictures have you got?"**
Ask them to put the photos in a folder called `photos`. Look at every one. Tell them which ones you'd use and where, and list the shots that are missing. Phone photos in daylight are fine. Ask if they took these themselves, and if everybody in them said yes. No photos is fine too. You can draw a map, a diagram or a before and after. You can't draw hands, so if hands, hair, food or animals are the whole lesson, tell them early that the book needs a few of their photos.

**8. "What should people know about you, in two lines?"**
Only things that are true.

**9. "Is there anything you don't want in it?"**
Names, a bad day, an old boss. Write it under DON'T SAY.

**Black and white or color inside?** Don't ask. Tell them. The cover and the Kindle book are in color either way, and black and white is right for most how-to books. At $9.99 on Amazon.com, a short one keeps them about $3.69 a copy. Under 72 pages, the only color Amazon has is premium, and then it's about $2.39 at 40 pages and about $1.09 at 60. Pick color when color is the lesson, like paint, food or makeup, and they've got the photos to show it. If they ask for color and have no photos, tell them what it costs and that there's nothing for it to do yet. If they still want it, it's their book. Set `INK: premium color`.
