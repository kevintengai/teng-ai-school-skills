# Voice, music and putting it together

## Their voice

Tell them, in your own words:

> Use the voice recorder on your phone. On an iPhone it's called Voice Memos. Clap once where you are. If you hear the room, go somewhere softer, like a parked car or a closet full of clothes. Hold the phone a hand away from your mouth, and read the line three times in one recording: normal, a bit slower, and once to a friend, starting with their name. Did you mess up? Take a breath and say the whole line again. Then email it to yourself, download it on this computer, and put it in your ad folder.

Any sound file works, wherever they put it. Move it into a folder called `sound`. The mix cleans up the hum and evens out the loudness, and the friend's name gets cut off.

**Three readings in one file?** That's normal. This runs on Higgsfield's computer. Not connected? It runs on theirs, after one setup, so go to "No Higgsfield?" at the end of this file first. Put `voice`, `script` and `button` in `ad.json` (it's below), then run this:

```
python3 make_ad.py takes ad.json
```

It follows along in the script and prints every reading with its seconds, and which one was the slowest and the fastest. False starts don't get a number. Read the words it heard. If the end of the line is missing, give it another second. It also prints where each sentence starts.

**Let them hear it on their ad.** Nobody should have to hunt for seconds in a sound file. In their storyboard, put the file in `recording`, and copy the `readings` line it printed. Open it, and say in one line what you left out. It prints that too, and people love hearing it, like "I left out the 'oh my god' and Mike." Every reading gets a button that plays the whole ad with their voice, and the last words wait until the last box is up, like in the finished ad. If there's no `readings` in their storyboard, it's from an older version, so copy its `AD` part into the new `assets/storyboard.html` first. Then ask one thing: which one sounds like you? When they pick, copy that reading's `voice_cut` into `ad.json`.

A reading with a truck, a dog or a phone in it still gets a button, but say so.

**AI voice:** needs Higgsfield, and costs less than 1 credit. `list_voices` gives every voice a link to a sample. Send them two as short links, like "[Listen to Ainsley](…)", and let them choose. In a hurry? Pick one and say which. Have it read the line exactly as it is in `script.txt`. New words later mean a new reading. Say it's an AI voice if anybody asks.

Never copy a real person's voice, unless it's theirs and they asked.

## Music

Use the music words from [looks.md](looks.md), say the price, and make 15 seconds without singing. Or use their own track, if they have the right to use it in an ad. A song from the radio will get the ad taken down.

The music rarely follows the seconds exactly, and it may come back longer. So find its big moment and slide it onto a cut:

```
python3 make_ad.py listen [link to the music]
```

It prints the loud moments. Put the biggest one in `music_drop`, and the second of the cut or the splash in `drop_at`. That's the trick that makes it feel expensive. Morning music has no big moment, so leave both out there.

## Put it together on Higgsfield's computer

Higgsfield isn't connected? Their own computer can do all of this. See the end of this file.

This runs through `sandbox_exec`. It doesn't use credits and nothing gets installed on their computer.

**1. Put the tool there.** Once per session.

```
mkdir -p ~/ad && cd ~/ad && curl -sSfL -o make_ad.py https://raw.githubusercontent.com/kevintengai/teng-ai-school-skills/main/plugins/teng-ai-school/skills/teng-ad-maker/scripts/make_ad.py && python3 make_ad.py
```

It answers with its own instructions. If the address doesn't work, upload `scripts/make_ad.py` from this skill's folder with `media_upload`, confirm it as a `file`, and `curl` the link you get.

**2. Write `ad.json`** in the same folder. Files are the links to their clips, music and voice.

```
{
  "name": "Willow Bakery",
  "button": "Check availability",
  "look": "morning",
  "shape": "tall",
  "shots": [
    {"file": "https://…/clip1.mp4", "seconds": 9},
    {"file": "https://…/clip2.mp4", "seconds": 6}
  ],
  "voice": "https://…/voice.m4a",
  "script": "Planning a birthday? Take a look at Willow Bakery's chocolate cake. Have a date in mind? Check availability.",
  "music": "https://…/music.mp3"
}
```

| Setting | What it does |
|---|---|
| `shape` | `tall` for phones, `wide` for YouTube and TV, `feed` for the square-ish post |
| `look` | `morning`, `oldschool`, `night` or `studio` |
| `color` | Their own button color, like `"#1E7A46"` |
| `under` | Small letters under the button, like `"519 555 0142"` or `"Friday to Sunday, 11 to 8"` |
| `fit` | `"whole"` keeps the whole picture when a clip has the wrong shape, like a wide clip in a tall ad. The rest of the screen becomes a soft blur of the same place, and the words go there. It looks best when the edge of the picture is simple, like a street, a wall or a table |
| `size` | `0.8` makes the name smaller, when it bumps into a face or the product |
| `side` | `right` puts the words on the right, on a wide ad |
| In a shot: `start`, `seconds` | Which part of the clip to use |
| In a shot: `focus` | 0 to 1. Where to look when a wide clip gets cut for a tall ad. 0.8 is toward the right |
| In a shot: `move` | A shot can be a photo too. `closer`, `back`, `left`, `right` or `still` moves slowly over it. No clips at all? See "Only photos" below |
| In a shot: `wall` | 0 to 1. Everything above that line turns into plain wall, made from the strip right under it. For a thumb, a lamp or a light switch up where the name goes. Only when it's a plain wall behind it, and never where it touches the product. Look at a big frame after |
| In a shot: `sound` | Louder or quieter in steps, like `4` or `-6`. `"off"` mutes it |
| `script` | The exact words of the voice. It spells the captions, and it finds the moment the button gets said. No voice? Put it in anyway. The line goes on screen, a few words at a time, until the name shows up |
| `voice_cut` | `[12.1, 21.6]` uses only that part of the recording |
| `voice_at` | Leave it out. The voice starts early, waits a moment before the last sentence, and says the button while it lands. Put a second here to start sooner or later, like when a word should land on something that happens in the clip. It still waits before the last sentence |
| `words_at` | Leave it out. It's the second the name shows up |
| `music_drop`, `drop_at` | The music's big moment, and the second it should land on |
| `music_start` | Skips the first seconds of the music |
| `captions` | On when there's a `script` or a voice. `false` turns them off |
| `captions_at` | Only when the captions sit on somebody's mouth, or on the product for more than a second. 0 is the top of the screen and 1 is the bottom. On a tall ad they end at 0.65, right above the part the app covers, so go up from there, not down |
| `music_speed` | 1.06 is a touch faster. Stay between 0.94 and 1.08 |
| `corner` | Small words in the corner, like `"Concept"`. On a tall ad they go at the top, out of the way of the captions |
| `length` | The seconds, if it isn't a 15-second ad |
| `out` | The name of the finished file. Use a new one for a second version, so it doesn't replace the first |

**3. Build it and look at it.**

```
cd ~/ad && python3 make_ad.py build ad.json
```

Ask for `/home/user/ad/check.jpg` in `image_paths`. It prints lines that start with OK or LOOK. Fix every LOOK, or know why it's fine. It can't see, so you have to: do the name and the button sit on a face or on the product? A caption that crosses it for a second is fine. Can you read every digit of the phone number? Take one big frame and look at that too: `ffmpeg -v error -y -ss 13 -i ad.mp4 -frames:v 1 -vf scale=720:-2 big.jpg`. In the check picture, the red areas on the phone are where the app puts its own buttons.

Changing the words, the button, the music or the cuts doesn't use credits. So try things.

**Only photos?** Nothing in them moves by itself, so the first seconds have to work harder. Start on a tight crop of the best part for about a second and a half, cut to the whole picture, and bring in the next one by second 3. This makes the crop, and `ad.json` takes its name like any other file:

```
ffmpeg -v error -y -i picture1.png -vf "crop=iw*0.6:ih*0.6" close.png
```

They want to see it before there's a voice? Give each shot a `move` in the storyboard, like `closer`, and open it. The page does the moving, so nothing gets made and no box pops up. Leave `clip` empty. 3, 5 and 7 seconds work better than 5, 4 and 6 here, and the last one holds `still` or barely moves. Use the same words in `ad.json` later.

Photos don't have any sound, so don't promise a spatula or a sizzle. And tell them what it is: photos with a slow move, not video.

**4. Bring it home.** The ad is on Higgsfield's computer until you do this, and that computer gets cleared after a day.

1. Call `media_upload` with the name you want, like `willow-bakery-ad.mp4`.
2. In `sandbox_exec`, run the `curl` line it gives you from `~/ad`, with the real file name.
3. When it says 200, call `media_confirm` as a `video`. You get a link.
4. Save it in their folder: `curl -L -o "willow-bakery-ad.mp4" [link]`. Then open it for them.

## No Higgsfield? Their own computer can do it

The same tool finds the readings, builds the ad, changes the words and makes the other shapes right there. Nothing goes up anywhere, and it doesn't use credits. It can't make music or an AI voice, so they use their own track or go without. Then change the `music` line in their storyboard, so the plan says what's true.

It needs a few parts. The school's video skill, `teng-video-maker`, sits next to this skill's folder, and it knows how to put them there.

1. **See if they're there.** Run `../teng-video-maker/scripts/video.py ready` with the Python in the folder `teng-video-tools` in their home folder: `env/Scripts/python.exe` on Windows, `env/bin/python` on a Mac. Don't use any other Python on a Mac. READY means they're set.
2. **Not there?** Do what `../teng-video-maker/references/setup.md` says, once. Ask first, in plain words: "To put your ad together, I need to set up a few tools on your computer. It's about 320 MB to download, it takes up about 700 MB, and it takes three to ten minutes. You only do it once, and it all goes in one folder you can delete. Okay?" Say the same thing in place of "to cut videos" in that file.
3. **Use that Python for everything in this file** that runs on Higgsfield's computer: `<that python> "<this skill's folder>/scripts/make_ad.py" takes ad.json`. Make a folder called `work` in theirs, put `ad.json` in it, and run it from there. Files are names, like `../clips/1.mp4` and `../sound/New Recording 12.m4a`, and `out` is `../lous-barber-ad.mp4`, so the ad lands where they'll see it. Look at `check.jpg` in `work` yourself.

Their pictures with a slow `move` work as shots here too, so nobody needs a clip or a video app. If `teng-video-maker` isn't there, or their computer won't take the tools, like a work laptop or an old Mac, give them the phone list in [film-it-yourself.md](film-it-yourself.md).
