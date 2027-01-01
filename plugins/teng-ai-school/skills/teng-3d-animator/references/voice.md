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
- "Messed up? Pause, say that line again, and tell me which ones you said twice."
- "Put the recording in the folder with your animation." (m4a, mp3, wav, and most phone recordings work.)

## Put it in

1. Find the recording. Beginners often drop it one folder up, so look there too, and copy it next to `scene.py`. Then `voice file=voice.m4a` lists every phrase with its start and end. It also says when the recording is too quiet, too loud or noisy. If it is, ask for a new one. It takes them a minute.
2. Count. A pause in the middle of a line is fine: the pieces are put together by themselves, and it tells you which ones. If they said a line twice, pick the good one yourself with `cuts=`. If there are fewer phrases than lines, they didn't pause. Ask for a new recording.
3. Add it to `scene.py`:

```python
film.voice('voice.m4a', [
    (0.2, 'Can a tiny robot lift a crate three times his weight?'),
    (3.4, 'Not like this.'),
    (5.2, 'But watch what happens when he walks away from it.'),
    (9.6, 'Same robot. Same crate.'),
    (12.0, 'He just moved farther from the middle.'),
])
# only if it picked the wrong pieces: film.voice('voice.m4a', [...], cuts=[(0.3, 3.1), (4.0, 4.9), ...])
```

The first number is when that line starts **in the film**, in the same seconds as the rest of the file. `film.slow` moves it along by itself. The captions come by themselves, in small pieces, in time with the words. So take out the `film.caption(...)` lines, after you've copied the file to `scene-before-voice.py`. People change their mind about their own voice. Keep the hook, and if the voice starts with the question, let the hook say it in fewer words.

4. **The picture follows the voice.** If a line is longer than its shot, move the cut and everything after it. A few hundredths of a second off is fine. Half a second isn't. When the timing of the movement changed, it has to be rendered again. If only the sound changed, `movie` is enough.
5. Check it: `check` again, and `look` at the seconds where the captions change.

The sound effects step back by themselves while somebody talks. Still too loud under the voice? `film.effects = .5`. Everything too loud? `film.volume = .6`.

Don't copy anybody's voice, and don't use a computer voice and say it's them. No voice at all is better than a stranger's.

## Music

The film has none, on purpose. The apps let them add a song they're allowed to use, and that's the safe way. Tell them to keep it low under the voice.

## The cover

`cover at=...` makes one big picture. Pick the second with his best face and the problem in the same picture. That's usually right before the answer, not after it.

## Posting it

Give them these, so they can paste them:

- **A title:** their question, word for word, the way a customer would type it. Under 60 letters.
- **A description:** the answer in two sentences, what they do and where.
- **One line for a customer:** "You asked me this last week, so I made you a video." Sending it to people who already asked is the easiest way to use it.

It's an animation and nobody will think it's real footage. Some apps still ask if it was made with AI. Answer yes when they ask.
