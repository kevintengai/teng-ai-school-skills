# Posting the three videos

Nothing gets scheduled or posted until they've watched the finished video and said yes to that video, that caption and that time.

**Look at these first, every time:**

- The word works, and the link behind it opens the right page (dm.md). If that won't be ready by the first day, move the days.
- There's a separate `(other apps)` video for TikTok and YouTube. The normal one says "Type CLEAN," and nothing would answer there.
- What that ending says is true for their profile. Most new TikTok accounts can't have a link yet (scripts.md). If it says "It's on my Instagram," the link has to be in their Instagram profile first (dm.md). Until it's there, keep "Put the link in your Instagram profile" in `todo`.
- You know their account names and their time zone.
- **If any clip was made with AI, the post needs the app's own AI label.** If the tool you're using can't switch it on, they post that one by hand.

## The captions

They go on `your-posts.html` as `captions`, one for each app, with a copy button on each (pages.md).

- **Instagram.** First line: `Type CLEAN and I'll send you my price list.` Then the answer in two or three short lines, for people who read before they watch. Three hashtags at the most, or none.
- **TikTok and YouTube.** No comment word. The first line is the question and the answer together: "Black marks on your mirror? Spray the cloth, not the glass." The last line says where to get it, the same way the ending does. YouTube also needs a `title` for each video, under 70 characters. Use each one's opening line.
- **Facebook** gets the same videos and the same caption as Instagram. Nothing answers by itself there, so they send the link when somebody types the word. Put "Facebook" in `apps`, and the page says so.
- Same facts as `offer.txt`. Nothing new.
- All three videos get the same text. If that changes too, they won't know what worked.

## When

One video a day, three days in a row, at the same time of day. Skip a day when they're closed or can't answer comments. Any time their customers are awake is fine for a first try. If they have insights already, use the busiest hour from there.

Put each one in `posts` on `your-posts.html`, with its day, date, time and cover, like `covers/A.jpg`. The page tells them which file goes to which app. `back` is seven days after the last one. That's when the numbers are fair.

`todo` is for anything that has to happen before the first one goes up, like "Turn the word on in Manychat." Take it out when it's done.

## Way 1. Claude schedules them, with Buffer

Good when they want it off their hands. Checked on Buffer's own pages, January 1, 2027.

1. They make a Buffer account and connect their Instagram, TikTok and YouTube inside Buffer. Instagram has to be Business or Creator, or Buffer can only send a reminder.
2. They add Buffer to Claude: **Connectors, Add, Add custom connector**, paste `https://mcp.buffer.com/mcp`, name it Buffer, sign in. Claude only sees it in a new session, and a new session doesn't remember this one. So fill in `your-posts.html` first, with what's left in `todo`. Then tell them to start a new session in the same folder and say "schedule my posts." If they connected it before December 9, 2026, they have to connect it again to upload from the computer.
3. You list their channels, and show them the page one more time.
4. After a yes, upload each video from the computer. It can be up to 100 MB, and these are far smaller. Schedule it for the exact time. An Instagram video has to be the `reel` type. A YouTube one needs a title and a category.
5. Read the scheduled posts back, and compare them with the page.

**Watch out:** Buffer's tool can also post right away. Always set a time, at least 15 minutes from now, or save a draft. Leave the approval pop-ups on.

On January 1, 2027, Buffer's free plan held 3 channels and 10 waiting posts on each, and it couldn't set a cover picture. The first picture of each video already has the whole opening line on it, so that's fine.

## Way 2. They schedule it themselves

Good when they'd rather not add another account. These come from each app's own help page, read January 1, 2027. Menus move around, so if theirs looks different, ask what they see.

**Instagram, on the phone.** Any public account, up to 30 days ahead.
Create, then Reel. Pick the video, Next. Add the caption. **More options**, turn on **Schedule this reel**, pick the day and time, Done. Go back, then **Schedule**. They can change it later: Profile, Menu, Scheduled content.

**YouTube, on a computer.** studio.youtube.com, **Create**, **Upload videos**. Fill in the title and details, then the **Schedule** card, the day, the time and the time zone, and **Schedule**.

**TikTok, on a computer.** tiktok.com, **Upload**, then switch on the schedule button. Up to 10 days ahead, and a scheduled post can be deleted but not changed. It only works for business accounts, or with 10,000 followers. Everybody else can use Buffer, or post it by hand that day.

The videos have to be on the phone for Instagram. AirDrop, a cable or a cloud folder all work.

Give them one post at a time: the file, the cover from `covers`, and the time. The caption is on the page, with a copy button.

## The day it goes up

- Watch it once on their own phone, with the sound on.
- Type the word from the second account, on the real post.
- Answer every comment for the first hour. That's the part no tool should do.
- If it went up on a different day, change that on the page, and move `back`.
