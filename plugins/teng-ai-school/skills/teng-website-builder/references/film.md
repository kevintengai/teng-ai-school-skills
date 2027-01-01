# The scroll film

A short video gets cut into about 110 pictures, and the visitor's scroll flips through them. It's the part that makes people ask how you did it.

Before you make one, finish this sentence with them: *"By the end of the film, the customer has seen ______."* What's inside, what's causing the problem, how it's made. If there's no good ending, use changing photos instead (scenes.md).

## 1. Get the film

**They already have a video.** Put it in a folder called `film`. Four to ten seconds, one continuous shot, no cuts, no words on it.

**Higgsfield is connected** (you have tools such as `generate_video`, `estimate_video_cost` and `media_upload`). Offer to make it:

1. Pick a start photo and, if you can, an end photo from the same spot: closed and open, before and after, far and close. With only one, use it as the start and describe the ending.
2. Read the video tool's own instructions, because models and settings change. You need one that accepts a start image, and an end image if you have two. Ask for 5 to 8 seconds, 16:9, 1080p, and **no sound**.
3. Get the price with the estimate tool. Tell them what it costs and what you'll make, and **wait for a yes**. It's their credits. If there's a cheaper setting that still does the job, show both prices and suggest starting with the cheaper one. It's usually plenty for a scroll film, and they can always try the other one after.
4. Upload the photos, make the video, wait for it to finish, and show it to them. If something changed that shouldn't have (a logo, a strap, a face), say so and offer another take with the price.
5. Download it into `film/` with a clear name.

**Higgsfield isn't connected.** Tell them how to make it themselves: open Higgsfield, choose a video model that takes a first and last frame, add their photos, paste your prompt, turn sound off, and save the video in the `film` folder. Or connect it once and you'll do this part for them next time: at claude.ai/customize/connectors they add a custom connector named Higgsfield with the address `https://mcp.higgsfield.ai/mcp`, then sign in to their own Higgsfield account. Making videos uses their Higgsfield credits.

## 2. Write the prompt

Say what the camera does, what changes, and what must stay the same. One move only.

**A product opens** (sits on the page, no box around it)
```
The camera stays still. The [product] turns around once, then opens, and what's inside floats out. Keep its shape, colors and logo exactly the same. Same light and the same plain dark background from start to finish. No text and no people.
```
**Going down to the cause** (ponds, drains, engines, teeth)
```
One continuous shot. The camera starts at the surface, sinks slowly, and stops on [the cause]. Natural light. Nothing else changes. No text and no people.
```
**Close-up to the whole place** (food, workshops, salons)
```
One continuous shot. Start very close on [the detail] and pull back slowly until we see [the person] working in [the place]. Warm natural light. Keep the [detail] exactly the same. No text.
```
**Before to after**
```
The camera doesn't move. [The before] slowly becomes [the after]. The building, the trees and the light stay exactly the same. No text and no people.
```

**The background matters.** For a product, pick one:
- *The page color.* Put the photos on the same plain color as the section and say "the same plain dark background from start to finish." The film melts into the page.
- *Green screen.* If you want giant words behind the product, put the photos on solid bright green (or bright pink if the product is green) and say "the same solid bright green background from start to finish." Then cut it out with `--cut`.

## 3. Cut it into pictures

```
python scripts/film_to_frames.py film/their-video.mp4
```

- `--focus 0.7` if the important part is right of the middle. Phones only show an upright slice. After that, leave `--focus` on the page at the center, or phones crop it twice.
- `--start 0.5 --end 6` to trim a slow start.
- `--cut` makes a solid background see-through, for giant words behind a product. It's made for green screen. A dark product on a dark background won't cut cleanly, and the script tells you when that happens.

It writes `film/large` and `film/small` and prints the block to paste into the page.

It needs ffmpeg, a free tool. If it's missing, ask before you install it. If Python isn't there, run ffmpeg yourself:
```
ffmpeg -i film/their-video.mp4 -vf "fps=110/SECONDS,scale=1600:-2" -c:v libwebp -quality 66 film/large/%03d.webp
ffmpeg -i film/their-video.mp4 -vf "fps=60/SECONDS,crop=ih*3/4:ih,scale=-2:1080" -c:v libwebp -quality 66 film/small/%03d.webp
```
Replace SECONDS with the length of the video. Then count the pictures in each folder and use those numbers.

## 4. Put it in the page

- `data-film` and `data-film-small` point at the folders. `data-frames` and `data-frames-small` are how many pictures are in each.
- `data-play=".04 .92"` plays the film during that part of the scroll, so the first and last pictures hold for a moment.
- `src` on the `img` is the first picture. It shows right away while the rest load.
- Time the words to what's on screen. Scroll to each line and make sure it matches the picture behind it.
- Add `fits` to `.media` to show the whole picture instead of filling the screen (cut-out products).

Aim for under 7 MB for `large` and under 3 MB for `small`. If it's heavier, use `--frames 80` or `--quality 55`.

## 5. Try to break it

Scroll slowly, then fast. Stop halfway. Go back up. Do it again at phone size. The film should follow, stop and reverse, the words should never sit on top of each other, and nothing should flash.
