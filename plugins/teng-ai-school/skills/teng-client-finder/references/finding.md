# Finding and checking businesses

## Search

You need web search. If you don't have it, say so and ask them to paste a list from Google Maps instead.

Look for independent businesses, not chains or franchises. Try a few angles, because the ones who need help are rarely at the top:
- `[type of business] [town]`, then page two and three
- `[type of business] near [neighborhood]`
- a local directory, the chamber of commerce or a market's vendor list

**Only check an address you actually saw** in a search result, a directory, a map listing or on something the person gave you. Never guess one from the business name. A guessed address can belong to somebody else, and then everything you say about it is wrong.

Leave these out: businesses that have clearly closed, sites that are already great, and directories or services that sell leads ("get free quotes from local pros"). Businesses with only a social page go on a separate line, because they may want a first website.

Think about the season. If the work is seasonal, say when owners are likely to be around, and whether they do something else in the off months.

## Check every site, in two passes

**First pass, all of them.** If Python and internet access are available, run it with the full path to this skill's folder:
```
python "<this skill's folder>/scripts/look_at_site.py" https://first.example https://second.example
```
It opens each homepage once and reports what's in the code: whether it opens, has a phone layout, has a number you can tap, is secure, and which year is at the bottom. It helps you decide what to look at. It isn't enough to put a business on the list.

**Second pass, every business that might make the list.** Open the site at phone size, about 390 wide. Wait a few seconds, scroll to the bottom and back up, and then judge it. Some pages look empty until they finish loading. If you can't open pages yourself, say so, and give them the list as "not checked yet."

What you're looking for, most important first:
1. Can a customer reach them within five seconds on a phone, without opening a menu?
2. Does the first screen say what they do and where?
3. Can you read it without zooming?
4. Is anything wrong or old: hours, prices, a past event, a dead link?
5. Does it open quickly?

Write what you saw, not what you think. "The phone number is inside a picture, so you can't tap it" is useful. "Bad design" isn't.

Two things that look like problems and often aren't: an old year at the bottom of a site that's otherwise kept up, and a plain design that already works. Leave those out.

## When a site is down, blank or parked

This can be the best lead on the list, or a business that's gone. Don't rate it. Put it under **"Site isn't working"** with exactly what you saw, then:
1. Make sure the address is really theirs (it's on their map listing, their van or their social page).
2. Look for a sign they're still open, like a recent review or post.
3. Try again another day before anybody contacts them.

## The list

| Business | Website | On a phone | Reaching them | Out of date | The one thing | Help needed |
|---|---|---|---|---|---|---|

Help needed is High, Medium or Low. High means a customer on a phone would probably give up.

If you find fewer good ones than they asked for, stop there. Say how many you checked and offer another town or another kind of business. Three real leads beat eight padded ones.

Then a short note: how many you looked at, how many you couldn't open, and your three picks.

## Looking at one site

1. Open it on a phone screen and on a computer. Read every page that matters: home, services, contact.
2. Answer: what do they do, for whom, where, and what would a new customer want to know first?
3. Find the one thing. If you see five problems, choose the one that stops people from calling.
4. Write down the facts the site states (services, area, hours, phone, years) in `facts.txt`. Only what's written there. Mark anything that looks old as "ask the owner."
5. Tell them honestly if it isn't a good lead. A decent website is a reason to move on.

## clients.csv

```
business,website,contact,how you know them,the one thing,help needed,checked on,example link,message sent,day 3,day 10,status,notes
```
- How you know them: friend, customer, neighbor, stranger
- Status: to look at, site down, example made, sent, replied, talking, quote sent, yes, no, stop
- Dates as YYYY-MM-DD

When somebody says no or asks not to be contacted, mark it "stop" and never suggest them again.
