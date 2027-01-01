# Finding and checking businesses

## Search

You need web search. If you don't have it, say so and ask them to paste a list from Google Maps instead.

If they already named the kind of business and the town, don't ask anything first. Start.

1. Run six searches at once, because the ones who need help are rarely at the top: `[type of business] [town]`, page two of it, `[type of business] near [neighborhood]`, and "best [type of business] in [town]" lists.
2. Open three or four directory pages at once that link to real websites, like Yellow Pages, a local list, the chamber of commerce or a market's vendor page. Yellow Pages usually has the most website links. The phone number and street address a directory shows are fine for the contact column.
3. Still short of 15? One more round of up to five searches, at the same time. Then stop, even if it's only ten. Don't look up names one at a time, because that takes longer than everything else together.

Look for independent businesses, not chains or franchises. A town next door is fine if it's a short drive. Say where it is. **Check the town before it counts.** Plenty of cities share a name, so the address or the area code has to match, or it stays out.

**Only check an address you actually saw** in a search result, a directory, a map listing or on something the person gave you. Never guess one from the business name. A guessed address can belong to somebody else, and then everything you say about it is wrong.

Leave these out: businesses that have clearly closed or say they aren't taking new customers, and directories or services that sell leads ("get free quotes from local pros"). Businesses with only a social page go on a separate line, because they may want a first website.

Think about the season. If the work is seasonal, say when owners are likely to be around, and whether they do something else in the off months.

## Check them all on a phone

Run this once, with every address, and the full path to this skill's folder:
```
python "<this skill's folder>/scripts/phone_check.py" . https://first.example https://second.example
```
It opens every homepage at phone size in a hidden browser, prints what it measured, and saves `phones.jpg` in their folder, with all of them side by side. It usually takes less than a minute. **Open `phones.jpg` and look at every one** before you rate anything. When the picture and the numbers disagree, believe the picture. If one still looks half loaded, don't rate it. Put it with the ones to open on a real phone.

No Python, or no Chrome, Edge or Brave? Use your own browser tool at 390 x 844, and only for the ones that might make the list, eight at most. Say which ones you didn't open. `scripts/look_at_site.py` reads only the code of each page, so use it to decide which ones to open, never to rate them.

What you're looking for, most important first:
1. Can a customer reach them within five seconds on a phone, without opening a menu?
2. Does the first screen say what they do and where?
3. Can you read it without zooming?
4. Is anything wrong or old: hours, prices, a past event, a dead link?
5. Does it open quickly?

Write what you saw, not what you think. "The phone number is inside a picture, so you can't tap it" is useful. "Bad design" isn't.

Three things that look like problems and often aren't: a phone number that isn't a link, because many phones call it anyway (it's Low by itself, and only after they've tapped it on a real phone), an old year at the bottom of a site that's otherwise kept up, and a plain design that already works. Those go under "Already fine."

If the address now shows a different business, treat it like a site that's down.

## When you couldn't check it

Some sites block tools like the script. That's not a broken website. List them as "Open these yourself," with no rating.

## When a site is down, blank or parked

This can be the best lead on the list, or a business that's gone. Don't rate it. Put it under **"Site isn't working"** with exactly what you saw, then:
1. Make sure the address is really theirs (it's on their map listing, their van or their social page).
2. Look for a sign they're still open, like a recent review or post. One round of searches for all of them at once is enough.
3. Try again another day before anybody contacts them.

## The list

| Business | Website | On a phone | Reaching them | Out of date | The one thing | Help needed |
|---|---|---|---|---|---|---|

Help needed is High, Medium or Low. High means a customer on a phone would probably give up.

Start with the count in one line, because that's the news: "I looked at 15. Six could use help, four don't open, and five are already fine." Then the table with the ones that need the most help first, the ones that don't open, the fine ones in one line, and your three picks with why.

Most towns don't have 15 bad websites, and that's okay. Never pad the list. If there are fewer than three good ones, offer another town or another kind of business.

Then make the page they'll really look at:
```
python "<this skill's folder>/scripts/make_leads.py" . "dog groomers in Hamilton, Ontario" 15
```
Put in what they searched for and how many websites you looked at, counting the ones that don't open. It makes `leads.html` from `clients.csv` and the phone pictures. Tell them to double-click it, and to open your three picks on their own phone. No Python? Copy `assets/leads.html` into their folder and fill in the three picks by hand, without the pictures.

Run it again every time `clients.csv` changes, with only the folder (`make_leads.py" .`), because it remembers the search. The **notes** column shows on the page, so write notes they'd want to read. **Hide names** at the top blurs every business, for when they share their screen. Tell them about it once.

## Looking at one site

1. Open it on a phone screen and on a computer. Read every page that matters: home, services, contact.
2. Answer: what do they do, for whom, where, and what would a new customer want to know first?
3. Find the one thing. If you see five problems, choose the one that stops people from calling.
4. Write down the facts the site states (services, area, hours, phone, years) in `facts.txt`. Only what's written there. Mark anything that looks old as "ask the owner."
5. Tell them honestly if it isn't a good lead. A decent website is a reason to move on.

## clients.csv

Save every business that needs help and every one that doesn't open as soon as the list is done. The fine ones stay out.

```
business,website,contact,how you know them,the one thing,help needed,checked on,example link,message sent,day 3,day 10,status,notes
```
- How you know them: friend, customer, neighbor, stranger
- Status: to look at, site down, example made, sent, replied, talking, quote sent, yes, no, stop
- Dates as YYYY-MM-DD

When somebody says no or asks not to be contacted, mark it "stop" and never suggest them again.
