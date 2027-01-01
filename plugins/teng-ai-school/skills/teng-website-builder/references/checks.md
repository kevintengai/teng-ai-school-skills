# Checks

## Before they see it

1. **Run the checker.**
   ```
   python scripts/check_page.py path/to/folder
   ```
   It compares every number and claim with `facts.txt`, and finds blanks, missing files, dead links and hard-to-read buttons. Fix everything under "Fix these first". For "Look at these", decide yourself or ask.

   If Python isn't there, do it by hand: point at every sentence on the page and find it in `facts.txt`. Then search the page for `[[`.

2. **Look at it.**
   ```
   python scripts/look.py path/to/folder
   ```
   It scrolls the page for you and saves two sheets in a `checks` folder: `phone.png` and `computer.png`. Open both and look at every screen. It also opens the phone menu, measures the words and buttons, and prints what it finds. It takes about 20 seconds, longer on a busy computer. A line caught half-faded is just the scroll in motion, not a mistake. It uses Chrome, Edge or Brave if one is on the computer.

   If that doesn't work, use whatever browser tool you have, at 390 x 844 and at 1440 x 900, and take a picture every half screen on the way down. Look for:
   - words on top of the subject, or on a bright patch where you can't read them
   - giant words you can't make out because the product covers the middle letters (lower it with `--room`, in scenes.md)
   - a headline longer than three lines on a phone
   - a face or product cropped badly (change `--focus`)
   - big empty gaps, or two lines showing at once
   - the first screen: can you tell what it is, who it's for and what to tap?

   If you're using your own browser tool and it runs JavaScript in the page, run `scripts/check_in_browser.js` at both sizes.

3. **Tap everything.** Every button, the menu, the answer button and the directions link. Call and email links should have the right number and address in them. The scripts don't press buttons for you, so if you can't either, say so and ask them to try each one.

4. If you couldn't open the page yourself, say so plainly and ask them to look at it on their phone.

## Like a customer

For "make it better" or "is it good enough to sell?":

- **Five seconds.** Look at the first screen for five seconds. What is it selling? What would you tap? If either answer is fuzzy, fix the headline first.
- **Cover the logo.** Which sentences could be on any competitor's page? Replace each with something only this business can say, from `facts.txt`.
- **Still wondering.** What would a buyer still want to know after reading it? Usually it's the price, the area, how long it takes, or what happens after they call. Answer from `facts.txt`, or ask.
- **One job.** Is there one clear thing to do on every screen?

Do it in this order:

1. Tell them what a customer would still be wondering, most important first, in three short lines.
2. If one of those needs a fact you don't have, ask for it now, in one question, before you change anything. Never fill it in yourself.
3. Fix the three biggest problems. Don't add new sections unless one of the fixes needs it, and leave what already works alone. Put any new fact in `facts.txt` and `plan.html` too.
4. Show them each change and why, in one line each, and tell them to refresh the page.

Suggest they show it to one person on a phone, say nothing, and watch where they get stuck. That's worth more than another round from you.
