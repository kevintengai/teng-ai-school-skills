# Watching somebody play

You can catch a bug. You can't be confused, because you already know where everything is. So this part needs a person, and it's the most useful ten minutes in the whole job.

## Hand it over and zip it

Tell them exactly this:

1. Find somebody who's never seen it. Put the game in front of them and say, "Can you try this?" Nothing else. Before it's online that's your laptop. Arrow keys work, and so does dragging the mouse like a thumb. Once it's online, use your phone, because that's how everybody else will play it.
2. Don't help. Not a word, not a point, not a "no, the other one." When they look at you, smile.
3. Watch the first ten seconds. **Where do they go first?**
4. Write down where they stopped, what they said, and if they played again without being asked.
5. Then ask one question: "What were you supposed to do?"

One person is enough to find the first problem. Five will show you most of them.

## Write it down

Save what they tell you in `test-notes.md`. No names. If they didn't say whether somebody did a step, put a `?` and ask.

```
| Player | Started | Picked it up | Got around it | Found the right one | Finished | Smiled | Played again | Where they got stuck |
|---|---|---|---|---|---|---|---|---|
| 1 | yes | no | | | | | | Walked straight to the door with empty hands |
```

Then count how many made it to each step, and find **the biggest drop.** That's the only thing to fix today. If everybody finished, fix the first place where somebody slowed down, because that's the one they hit before anything else. Keep what you saw apart from what you think it means. If they say "she hated it," ask what she did.

## Find the fix

| What happened | Try one of these |
|---|---|
| Went to a place with empty hands | They didn't see the thing. Move `E` to where they looked first, or turn on the lights. In the pencil version, `glow: true` |
| Picked it up, then froze | They didn't notice the sign on it. In the pencil version, turn on the lights first, because then the signs glow. Still? Use signs with very different shapes and colors. Last resort: `hint: true` |
| Tried the wrong place, then another wrong one | The hint isn't landing. Make the `wrong` line shorter |
| Kept walking into the thing in the way | Once is the joke. Four times is a problem. Slide it over a letter or two, so the gap on one side is obvious and they still have to go around |
| Stopped after the first customer | They thought it was over. Make the second one funnier, or the walk shorter |
| Finished and put it down | Fine, if they smiled. If not, the lines are too ordinary |
| Didn't tap the button | Say what happens: "Book your next haircut," not "Learn more" |
| "Is there another level?" | That's the best thing anybody can say. Add one |

Change **one** thing, run `check`, and test it on somebody new. The first person already knows the trick. If you change three things, nobody knows which one worked.

Five people are a clue, not proof. Keep the notes, and put the date and the one change under each round, so the next fix starts from what really happened.
