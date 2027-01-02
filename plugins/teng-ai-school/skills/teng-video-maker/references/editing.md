# Editing with edit.json

You write a plan, the engine makes the video. The commands, in order:

| Command | What it does | Then you |
|---|---|---|
| `video.py clips FOLDER` | Makes `work/clips.jpg`, three pictures from every clip, and says what's wrong with any of them, and what to put in the plan for it | Open the picture and decide what shows what |
| `video.py clips FOLDER IMG_0412.mov` | A closer look at one clip: twenty pictures, with the second on each. `IMG_0412.mov@2-4` looks at a part of it | Find where the thumb leaves the lens, or the exact second something happens |
| `video.py listen FOLDER` | Writes down every word in every clip, and says if a fan or a TV is on behind somebody | Read `work/heard.txt`. Only needed if somebody talks |
| *(write edit.json)* | | See below |
| `video.py takes FOLDER` | Finds the best take for every `say` line, skips the flubs and the long pauses, and writes it into edit.json | Read what it kept and what it left out. Anything NOT FOUND wasn't filmed, or was said differently |
| `video.py storyboard FOLDER A` | Draws the video in a few seconds, and says MOVE THESE WORDS when they sit on what you're showing | Open the picture. Fix faces, crops and words here, because it's fast |
| `video.py make FOLDER A` | Makes the real video and its cover | |
| `video.py check FOLDER` | Watches and listens to it, and lists what to fix | Open the pictures it names. See checks.md |
| `video.py make FOLDER B C` | The other two, after they like the first one. Right away if they said "just build it" | Check again |
| `video.py make FOLDER --other` | The TikTok and YouTube versions, with the other ending. They're saved next to the first ones, as `A (other apps).mp4` | Check them too |

`video.py frame FOLDER A 3.2` saves one full-size picture when you need a closer look.

They talk in another language? Add `--language es` (or `fr`, `vi` and so on) to `listen` the first time. If it keeps mishearing them, `--better` listens harder. Both can need a download, 150 to 490 MB, so it stops and tells you. Ask them, then run it again with `--download`.

## The plan

```json
{
  "look": "loud",
  "accent": "#1F6BFF",
  "brand": "Bright Side Cleaning",
  "word": "CLEAN",
  "get": "my price list",
  "link": "Link in my profile",
  "openings": {
    "A": [{"title": "Stop *spraying* your mirror.", "show": "clips/IMG_0412.mov@1.5"}],
    "B": [{"title": "These two mirrors are the *same age.*", "show": "clips/IMG_0415.mov@0"}],
    "C": [{"title": "What are these *black marks?*", "show": "clips/IMG_0415.mov@2"}]
  },
  "rest": [
    {"words": "The spray can get *behind the glass.*", "show": "clips/IMG_0412.mov@4"},
    {"words": "So spray *the cloth.*", "show": "clips/IMG_0413.mov@0.5"}
  ],
  "ending": {"show": "clips/IMG_0414.mov@0"}
}
```

**Around the edges**

| | |
|---|---|
| `look`, `accent` | See looks.md |
| `paper`, `behind` | The page color, and the color behind a cut-out product photo. Leave both out most of the time. See looks.md |
| `brand` | Only its first letter shows, in the little comment picture |
| `word`, `get` | The comment word, and what they get. The ending reads "Type CLEAN and I'll send you my price list," so write `get` to fit that sentence |
| `link` | The ending for TikTok and YouTube. Leave it out and it says "Ask me in the comments," which is always true |
| `music` | A song file they're allowed to use, like `"music/soft.mp3"`. It stays under the voice by itself |
| `cover` | Pick the cover picture: `{"A": "clips/IMG_0412.mov@2"}`. Leave it out and it uses the opening. `check` puts all three side by side in `work/covers.jpg`. If two look the same, pick a different one |
| `effects` | `false` turns off the small typing and message sounds |
| `turn` | For a clip that's lying on its side: `{"clips/IMG_0412.mov": "right"}`. Or `"left"`, or `"over"` if it's upside down. It goes here, and not in a moment, because it's true everywhere you use that clip. `clips.jpg` shows which way is up |

**A moment** is one thought. Each opening is a list of moments, usually one. `rest` is the same in all three.

| | |
|---|---|
| `title` | The opening line, big. Only for openings |
| `words` | Words on the screen when nobody's talking |
| `say` | Somebody says this out loud. `takes` finds it, and it becomes the captions. Write it the way the script says it |
| `show` | The clip or photo to look at, and the second to start: `"clips/a.mov@3.5"`. With `say` and no `show`, you see the person talking |
| `also` | A second clip, for a split screen. `show` goes on top, `also` goes under it. Put the proof on top and the face below. It works for openings too, and the words sit between the two |
| `secs` | How long it stays. Leave it out: talking lasts as long as the voice, and words last as long as they take to read |
| `at` | Where the words go: `"low"` (normal), `"mid"` or `"high"`. An opening line always sits up high, and in `loud` you can move it with `"low"` |
| `focus` | For a wide clip or a close crop, the spot that matters, from 0 to 1 across and down: `[0.7, 0.5]`. The lines on `clips.jpg` mark 0.25, 0.5 and 0.75 |
| `focus2` | The same, for the `also` clip |
| `zoom` | `1.3` moves closer, around the `focus` spot. `1` is the lowest. On somebody talking, `"zoom": 1.2, "focus": [0.5, 0]` brings their face lower, so there's room for the opening line |
| `whole` | `true` shows a wide clip from edge to edge. It's for a product on a plain background. A room or a person gets tiny with it, so use `focus` for those |
| `speed` | `2` is twice as fast, good for cleaning, building and icing |
| `light` | `0.5` or `1` for a dim clip, `2` for a dark room, and `3` is the most. `clips` says which one to use |
| `sound` | `false` mutes the clip's own sound. Use it when `clips` hears voices and nobody's talking in the picture. That's a TV, or somebody in the room |
| `hush` | `1` turns down what's behind somebody's voice, like a fan, a fridge or a TV, and `0.5` does half of that. Put it on every line from that clip. It gets quieter, and it's never all the way gone. A dog or a siren stays |
| `happens` | For a moment where people read first, and then something happens: the second in the clip when it does, like `2.1`. It's made for the ending, for when they ask for it. The timing works itself out, so leave out `secs` and `speed` |
| `hold` | `true` stops the slow zoom |
| `face` | `true` when there's a face in the opening and nobody's talking, so the title stays above it |
| `voice` | `takes` fills this in, like `"clips/a.mov@12.40-15.10"`. A `+` skips a pause |

Put `*stars*` around the one or two words that matter. They get the color.

## Which shape is it?

**Hands, no talking.** `title` and `words`, like the plan above. Three to five moments. Start each clip where something's already happening, not where the hand reaches in.

**Only their voice.** Every line has `say`, and a `show` from a different clip:
```json
{"say": "Now you can see all the way to the *window.*", "show": "clips/room.mov@6"}
```

**Talking to the camera.** The opening has both. The title is the line they say, or a shorter version of it if it's over ten words:
```json
"A": [{"title": "Your pond is *eating leftovers.*", "say": "Your pond is eating leftovers."}]
```
The title can also ask the question while their voice gives the answer. When the two are different, the captions show up by themselves.

In the middle, switch to what they're talking about with `show`, or split the screen with `show` and `also`:
```json
{"say": "One pound can feed up to *500 pounds* of algae.", "show": "clips/pond.mov@2", "also": "clips/me.mov"}
```
Don't stay on the face for more than two lines in a row if there's anything to show.

If the last line is spoken, give it to the ending: `"ending": {"say": "Type CLEAN and I'll send you my price list.", "say_other": "My price list is in my profile.", "show": "clips/c.mov@0"}`.

**"Let people read it, then it happens."** When they ask for that, like somebody biting the cake or the cat walking in, find the second with `clips FOLDER IMG_0416.mov`, and give it to `happens`:
```json
"ending": {"show": "clips/IMG_0416.mov", "happens": 2.1}
```
If it takes longer than two seconds to finish, give `show` an end, like `"clips/IMG_0416.mov@0-6"`. Only do it when they ask. A clip that went wrong stays out of the first video, and goes on the list of what you left out, so they get to say, "Wait, use that one."

## Fixing things

| It looks or sounds like this | Change this |
|---|---|
| Words cover a face, a hand, the product, or whatever the line's about | `at`, or `focus`. `check` and `storyboard` say where there's more room. In an opening: `face` keeps the line above the head, `"at": "low"` moves it down in `loud`, or split the screen with `also` |
| The important thing is cut off | `focus`. A wide clip only keeps about a third of its width. Look at the start and the end of the moment, because heads move |
| A product on a plain background gets a straight edge cut through it | `whole`, then `zoom` until it's big enough |
| A word gets chopped | The start or end time in that line's `voice`, by 0.1 to 0.3 |
| The wrong take | Find the one you want in `heard.txt`, and type its times into `voice` |
| A line feels slow | Cut it. Then `speed`, for a clip with no talking |
| Too fast to read | Fewer words first. Then `secs` |
| The clip ran out | Start it earlier, or use another one |
| It's dark | `light`, up to `3`. If it's still gray or full of speckles, film it again by a window |
| The whole picture is lying on its side | `turn` |
| They held the phone sideways, so it's wide | Nothing makes it taller. `focus` on the part that matters. If that doesn't fit, leave the clip out, say so, and ask them to film it again with the phone upright. Filmed straight down at a table? Then `turn` it, and it fills the phone |
| You can hear a fan or a TV behind them | `hush` on every line from that clip. If it's still loud, film it again with it off |
| Something happens before people are done reading | `happens` |
| It says a video is open in another window | They're still watching the old one. Ask them to close it, then make it again |
| Two moments in a row look the same | A different clip, or `zoom` on one of them |
| Two videos open on the same picture | Another clip for one of the openings, or a different `show` second, `zoom` and `focus`. If they only filmed it one way, ask for five more seconds from the side |
| The clip's own sound is only wind, traffic or hum | `"sound": false`, and add `music` if they have some |
| There's hardly any sound | Use a clip with real sound in it, like the spray, the clippers or the knife. Or add `music` |

Change `edit.json`, look at a new storyboard, then make only the videos that changed.
