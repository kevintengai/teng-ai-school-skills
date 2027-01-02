# Their voice, the captions and posting it

## What they say

Write it from the three shots. **Fifteen seconds is about 35 words.** One short line for each thing we see, in words they'd really use, with the question first and the surprise last. Read it to yourself: if you run out of breath, it's too long.

> Can a tiny robot lift a crate three times his weight?
> Not like this.
> But watch what happens when he walks away from it.
> Same robot. Same crate.
> He just moved farther from the middle.

Don't describe the picture. The picture does that. Say the thing it can't.

Give it to them as a numbered list, and tell them this:

- "Record it on your phone, in a room with a bed or curtains. Hold the phone a hand away from your mouth."
- "Say one line, then **stop for a full second**, then the next one. The pauses tell me where the lines are."
- "Messed up? Don't start over. Stop for a second, and say that line again."
- "Put the recording in the folder with your animation." (m4a, mp3, wav, and most phone recordings work. No recorder on the phone? A video works too, and only its sound gets used.)

## Put it in

**You can't hear the words, only where they start and stop.** So you need the exact words they said, because those go on the screen. Did they change a line, or did they never tell you? Ask them to type what they said, word for word. Never guess, and never use the lines from `plan.txt` if you're not sure.

1. Find the recording. Beginners often drop it one folder up, so look there too, and copy it next to `scene.py`. More than one? Take the newest, and tell them which one you used. Then `voice file=voice.m4a` lists every phrase with its start and end. It also says when the recording is too quiet, too loud or noisy. If it is, ask for a new one. It takes them a minute.
2. Fewer phrases than lines? They didn't pause. Ask for a new recording. More phrases than lines is fine, because **it sorts them by itself.** A breath in the middle of a line stays in. "Um, okay, is it on?" before the first line goes out, and so does a line they started over, or the whole thing from the top. It keeps the last try.
3. Add it to `scene.py`, and run `voice` once more. Now it says which piece is which line, and what it left out. It goes by how long the pieces are and how alike they sound, and it doesn't know the words. So tell them what you left out, like "You started line 3 twice, so I used the second one." If a long piece is left out and it isn't a second try, ask them what they say there.

```python
film.voice('voice.m4a', [
    (0.2, 'Can a tiny robot lift a crate three times his weight?'),
    (3.4, 'Not like this.'),
    (5.2, 'But watch what happens when he walks away from it.'),
    (9.6, 'Same robot. Same crate.'),
    (12.0, 'He just moved farther from the middle.'),
])
# only if it still picks the wrong pieces: film.voice('voice.m4a', [...], cuts=[(0.3, 3.1), (4.0, 4.9), ...])
```

The first number is when that line starts, in the seconds of `scene.py`. After a `film.slow` or a `film.hold` those aren't the seconds of the movie anymore. `voice` and `draft` print a list with both, so look there instead of working it out. When they say "half a second later," they mean the movie.

**Where a line goes:** start it right when we see what it's about, or a hair later. Too early gives it away. Nobody talks in the second before the big moment. The last line can run over the ending, but it has to stop a little before the movie does.

The captions come by themselves, in small pieces, in time with the words. So copy the file to `scene-before-voice.py`, and take out every `film.caption(...)` line that they now say out loud. Keep the one that's on the screen while everybody waits and nobody talks, and move it a little if it touches a line. Any other caption that lands on their voice goes out, too. People change their mind about their own voice. Keep the hook, and if the voice starts with the question, let the hook say it in fewer words.

4. **The picture follows the voice.** If a line is longer than its shot, move the cut and everything after it. A few hundredths of a second off is fine. Half a second isn't. When the timing of the movement changed, it has to be rendered again. If only the sound changed, `movie` is enough.
5. Check it: `check` again, and `look` at the seconds where the captions change.

The sound effects step back by themselves while somebody talks. Still too loud under the voice? `film.effects = .5`. Everything too loud? `film.volume = .6`.

Don't copy anybody's voice, and don't use a computer voice and say it's them. No voice at all is better than a stranger's.

## Music

The film has none, on purpose. The apps let them add a song they're allowed to use, and that's the safe way. Tell them to keep it low under the voice.

## The cover

`cover at=...` makes one big picture. Pick the second with his best face and the problem in the same picture. That's usually right before the answer, not after it.

No second has both, or they want a face that isn't in the film? Make one just for the cover. This is `cover-scene.py`, next to `scene.py`, and the movie stays the way it is:

```python
import os, runpy
g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scene.py'))
film, he, crate, view = g['film'], g['he'], g['crate'], g['view']           # the names from their scene.py
he.look(.56, 'camera').feel(.56, 'worried').sweat(.66, 1).sweat(.70, -1)    # a moment when he stands still
film.shots, film.bumps = [], []
film.shot(0, film.length, view((-.28, 0, 1.25), 7.1, yaw=-25, high=13), close=True)
```

Then run `cover` on that file, with `at=.8`. Look at it. His whole face and the whole problem have to be in the picture, and not right at the edge, because the apps cut some of it off.

## Posting it

Give them these, so they can paste them:

- **A title:** their question, word for word, the way a customer would type it. Under 60 letters.
- **A description:** the answer in two sentences, what they do and where.
- **One line for a customer:** "You asked me this last week, so I made you a video." Sending it to people who already asked is the easiest way to use it.

Put the title in one box they can copy and the description in another one, so they don't have to drag over the words.

End the description with who made it and how to reach them, because that's the whole point for a business. If you don't know, ask. Never make up a website or a phone number.

**Two questions YouTube asks,** and people get both wrong:

- **Is it made for kids?** A cute robot isn't enough for a yes. If it's for their customers, it's No, and a yes turns off the comments. If it really is for children, it has to be Yes.
- **AI use, or altered content?** That's only about things that look real. A toy robot on a ruler doesn't, so it's No. Yes is right as soon as something could fool somebody, and it doesn't hurt the video.

Other apps ask it differently. If one asks plainly if AI was used to make it, the answer is yes.
