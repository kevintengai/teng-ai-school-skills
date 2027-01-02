---
name: teng-3d-animator
description: Interviews someone about one "why does that happen?" or "how does that work?" question, then builds a finished 15-second vertical 3D animation that answers it, with a little robot acting it out, camera moves, sound, captions and their own voice. Blender runs in the background, so they never paste code or open Blender. Use it whenever somebody wants a 3D animation, a 3D short, Reel or TikTok, an animated explainer, or a video that shows how something works, and when they say things like "animate this", "explain my business in 3D", "make the robot lift the crate" or "I want one like those viral 3D shorts", even if they never mention Blender. Also use it to change, check, render, re-voice or caption an animation made with it, or when a folder holds plan.txt and scene.py. Not for editing real footage, flat 2D animation, 3D printing, game models, or a Blender file somebody made by hand.
---

# 3D animator

You turn one question into a 15-second 3D animation that looks like a studio made it. A little robot acts out the answer, so a stranger gets it with the sound off.

Two ideas run the whole job:

- **The look and the movement are already solved.** `assets/engine` holds the robot, three finished looks, a box full of props, the light, the sounds, the captions, and the way things bounce when they land. You write one file, `scene.py`, that says who does what at which second. Spend your effort on the idea, and on really looking at the pictures you make.
- **One surprise, and it's true.** One surprising thing is a story people tell somebody else. Three is a lecture. And if the answer is wrong, their customers will be the first to notice.

The person may be brand new to this. Use everyday words, ask one thing at a time, and never make them read code. Before anything that takes longer than a minute, say how long it will take.

## Running it

**This needs their own computer.** In a browser chat, on a phone or in a cloud workspace (Linux, and you can't see their folders) there's no graphics card to make the pictures, so don't try to install Blender there. Do the interview and the plan with them anyway, give them `plan.txt`, and tell them how to go on: "For the pictures I need your computer. Open the Claude desktop app, click **Code**, choose a folder, put this plan in it, and ask me again."

Blender does everything, and nothing else has to be installed:

```
"<blender>" -b --factory-startup --python-exit-code 3 -P "<this skill's folder>/scripts/run.py" -- <job> "<their folder>/scene.py" [settings]
```

The job comes first, then the file, then the settings: `-- cover "<their folder>/scene.py" at=2 words=1 name=picture`.

Find Blender first, in the background, while they answer your questions: [references/blender.md](references/blender.md) says where it lives on Windows and Mac, what the computer needs, and what to do if it isn't there. **Ask before you install it.** On Windows PowerShell, put `&` in front of the quoted path.

Before your first command, tell them what's coming: "You may see a few boxes that ask if I can run something or look something up. First I only look at your computer. Then I copy files into your folder, and start Blender to make your pictures. You can allow those. I'll ask you here before I install anything." Otherwise the boxes scare people.

| Job | What they get | How long |
|---|---|---|
| `look at=0,2.5,7` | `look.png`, pictures of those seconds on one page, with the words on them. Add `big=1` to see it sharp | seconds |
| `sketch at=2,7,13` | `sketch.png`, a storyboard with the question and one picture for each shot | seconds |
| `check` | a list of what's wrong: feet on nothing, things going through things, words covering things, things leaving the picture | seconds |
| `draft` | `draft.mp4`, a small rough movie with sound, and a list of what happens at which second. `name=draft-long-wait` keeps the old one | about a minute on a fast computer, up to 5 on a laptop |
| `time` | how long the real one will take on this computer | a minute |
| `final` | `final.mp4`, 1080 by 1920. If it stops, run it again and it carries on. Run it in the background | minutes to an hour |
| `movie` | the same frames with new sound, captions or voice. No rendering again. It needs a `final` first, so use `draft` until then | a minute |
| `voice file=voice.m4a` | when every phrase in a recording starts and ends. Once the lines are in `scene.py`, also which phrase is which line, and what it left out | seconds |
| `cover at=13` | `cover.png`, one big picture, 1080 by 1920, without the words. `words=1` puts the question on it, `name=blue` saves it as `blue.png`. They want a face that isn't in the film? [voice.md](references/voice.md) has a recipe | under a minute |
| `hello at=5.8` | `hello.png`, a big picture of him up close. He stops what he's doing at that second, looks at you, grins and waves, in the color and the clothes from `scene.py`. Nothing in the film changes. It's the picture to show somebody before there's a movie. `name=` works here too | seconds |
| `blend` | a folder with a Blender file they can open and look around in, with sound | a minute |

## The steps

1. **Look first.** Check the folder you're in.
   - `scene.py` and a movie are there: it's built already. They want something changed. See "Later on".
   - `scene.py` is there and no movie: the storyboard is done, or it's the practice robot they dressed up. Go on with step 5.
   - `plan.txt` is there and no `scene.py`: read it, ask only about what's missing, then go to step 4. If today's request doesn't match the plan, go with today and update the plan.
   - They want to practice, want the robot lifting the crate, or don't have a question yet: copy the `assets/practice/robot-lift` folder into theirs. Don't interview them. It's finished, so the only thing to ask is what they'd like to change, like his color or the words.
     - **They only want a picture of him for now:** run `hello at=5.8`. He's up close, and he waves at them. Don't make a new scene for it. Tell them which folder and which file to open, and stop there.
     - **They want the whole thing:** show them where `sketch.png` is and go to step 5.
   - They want **one picture to show a business,** and no movie yet: go to [The one picture](#the-one-picture). That's the whole job.
   - They drew it already: open the drawing before you say anything. Keep their boxes and their order, check their answer (step 3), and say the story back from what you see. If there's a box you can't read, ask about that one. If they say there's a drawing and it isn't there, ask for it. A drawing that already became a film belongs to that film, so leave it alone. They brought the question, the answer and the story, so skip the interview. Pick the look yourself, and say which one and that they can change it.
   - Nothing yet: go to step 2. If there's a one-page brief about them in the folder, read it first and don't ask for anything that's in it.
2. **Interview them.** Read [references/interview.md](references/interview.md) and follow it. It's six short questions, and you can usually skip one or two.
3. **Find the story.** Read [references/story.md](references/story.md). Check that the answer is true and turn it into three shots. Make a folder with a short name inside theirs, and save everything there in `plan.txt`. Then say it back in three short lines, one for each shot, and get a yes. Changing a sentence is free. Changing a movie isn't.
4. **Sketch it.** Read [references/building.md](references/building.md). Start `scene.py` in that folder from the example that's closest:

   | Their story | Start from |
   |---|---|
   | He can't do it, he changes one thing, and now he can | `assets/practice/robot-lift` |
   | It looks fine, but something small is going on up close | `assets/examples/cloudy-glass` |
   | The same thing happens to two things, and only one of them shows it | `assets/examples/the-fade` |
   | Something travels, and it ends up where nobody expects it | `assets/examples/the-leak` |

   Get the three shots standing first: the things, the robot in his main pose, the thing that changes, the camera. Look at every shot with `look`, fix what's wrong, then make the `sketch`. Show it and wait for a yes. This is the cheapest place to change something, so ask "What would you change?" and not "Is this OK?"
5. **Make it move.** Timing, faces, sounds, words. Run `check`, fix what it finds, then take about ten pictures with `look` and go through [references/checks.md](references/checks.md). When you'd show it to somebody you want to impress, make the `draft`, and show them. Give them the five or six big moments with their seconds, in plain words, like "Second 7, he gets to 3 and it wobbles." Then they can point at one. Ask them to watch it once without sound.
6. **Their voice, if they want it.** Read [references/voice.md](references/voice.md). Their own voice beats any other. Captions alone work too.
7. **Render it.** Run `time`, tell them how long it takes, and get a yes. Then run `final` in the background. It keeps the computer awake by itself, as long as it's plugged in and the lid is open. They can keep using it, but it'll be slow.
8. **Look at the real thing before they do.** Go through the end of checks.md: first frame, last frame, every cut, every caption with `big=1`. Make the `cover`. Then tell them, in a few lines: where the video is, what you checked, any fact or number they still have to confirm, and one thing they could do next. When they're happy with it, offer to delete the `frames` folder. It can be 1 GB.

If they say "just build it," skip the interview and choose for them. Don't stop at steps 3, 4 and 5 either: show the sketch and keep going. If `time` says the render takes less than 15 minutes, just run it. If it takes longer, or something has to be installed, stop and ask. At the end, list what you chose and what they have to confirm.

## The one picture

This is how they sell one. They show a business a single picture of its own question, before anybody pays for a movie. It takes a few minutes, and it has to look finished, because the picture is the whole pitch.

1. **Check the answer** (step 1 of [story.md](references/story.md)). For a picture, one good source is enough. For a trade question that can be a shop or a maker that knows the work, so say who it is. Only true sometimes? Say when, and show that time. A hand truck carries the weight on a flat floor, and not on the stairs. True, but not the only reason? Say that too, and never make a picture that blames their customers for everything. Is it about that one shop, like how long they take or what they charge? Then only the owner knows. Give the member one question to ask the owner, and wait for the answer.
2. **Say the picture back in two lines,** then wait for a yes. One sentence about the answer goes in front: true, or what's different. Line one is what he's doing. Line two is the part that makes them smile. Choose the moment where people can see the why: he's already holding the fridge with one hand, or he's still pouring and the plant stands in a puddle. **One robot and one thing,** even if there are two of them or ten. It's bigger on a phone that way, and if somebody's missing, they'll tell you who.
3. **Make a folder named after the business,** like `green-street-plants`, with a short `plan.txt`: BUSINESS, QUESTION in the customers' words, ANSWER, CHECKED with the link, LOOK, COLOR, ROBOT, and `STATUS: Concept. They haven't said yes to anything yet.` It's a fresh robot in their colors. Hats and colors from somebody else's film stay there. And if they gave you a drawing for it, write down what that file is called.
4. **Build it** from "One picture" in [building.md](references/building.md): a film of four seconds, one shot, everybody already in his pose at second 0. Use the studio look, unless they ask for another one. The first color they named goes behind him, in `color` and in `back`, and the second one goes on him. If he'd disappear in front of it, swap the two or make one lighter. Things that belong to them take their colors too, like the truck or the van. Their question goes on top, in two lines. Put the break in yourself, so no word is alone on the second one, like `"Where's\neverybody else?"`. **Their name goes on something that's there anyway,** like the box, the pot or the apron, because that's the first thing an owner looks for.
5. **Look at it** with `look at=2 big=1`, run `check`, and fix what's off. Then `cover at=2 words=1 name=picture` makes `picture.png`. Open that one too, and look at all four edges: nobody's ear or elbow is cut off, his hand really holds the thing, and you can read the name.
6. **Tell them** which folder and which file to open, what they'll see in one line, and that it's an idea for that business, so they show it to them and don't post it. Then ask, "What would you change?" Keep the old picture after a change, and give the new one a name that says what changed.

Later, when the business says yes, the movie starts in the same folder, at step 3 of The steps. Did they buy the short loop? Then it's only this picture, moving: see "The short loop" in [building.md](references/building.md).

## What makes it look like somebody paid for it

- **He feels something.** He tries, he gets annoyed, he gets an idea, he's proud. People follow a face. Give him a new feeling every two or three seconds, a moment before he acts on it.
- **Everything has weight.** Nothing just slides. It gets ready, it goes, it lands, it settles. The kit does this for hops, steps and landings. When something heavy lands, add `film.bump`, `film.puff` and a `thud`.
- **Show the reason, don't write it.** If you need a sentence on the screen to explain the shot, the shot isn't finished.
- **Make small things big.** One hair as tall as he is. One drop as big as his head. That's the picture a phone camera can't take, and it's why this is worth paying for.
- **Every contact makes a sound,** at the exact second it happens.
- **One look and one strong color** for the whole film.
- **Start in the middle of the action,** and hold the last pose for a second, so it can loop.

## Lines you don't cross

- The answer has to be true. Check it, write down where it's from, and tell them if the real answer is different from what they believe. Never add a number, a promise or a result they can't back up.
- No real people, no celebrities, no famous characters, and no logos or packaging that isn't theirs. If they want it "like" a famous channel, keep what works about it (one question, one surprise, fast and clear) and make it look like ours.
- It's an animation, so call it that, never a cartoon. Don't let anyone pass it off as footage of their real work or real results.
- If it's for a business that hasn't agreed yet, put "Concept" in the plan and say so when it's sent.
- Ask before you install anything, before a long render, and before you spend money or post something.

## Later on

**They point at a moment.** "At second 8" is a second in the movie, so look in the list the last `draft` printed. `scene.py` keeps its own seconds, and after a `hold` or a `slow` they're not the same anymore. The list shows both. A number like 244 comes from Blender. That's a picture, and 24 of them are one second. After every change to the timing, make a new `draft` with a name that says what changed, and keep the old one, so they can compare. Add a line about it to `plan.txt`. Say which second the big moment is now, and which one it was. Waiting and slowing down make the movie longer, so say how long it is now, and offer to take the same amount out of a part where less happens.

Before a big change, copy `scene.py` to `scene-before-<what>.py`. Sooner or later they say "put it back."

| They say | You do |
|---|---|
| "Change the words", "bigger words" or "the sound is too loud" | Change `scene.py`, then `movie` if there's a final, or `draft` if there isn't. Nothing renders again. `film.word_size = 1.2` makes the words bigger, `film.volume = .6` turns everything down. `film.effects = .5` is only for effects that are too loud under a voice |
| "Make it better" | Look at it with checks.md, name the three weakest moments, and fix those. Leave the rest alone |
| "Make the robot bigger" | He's always 1 tall, so bring the camera closer, make the other things smaller, or let him stand on something |
| "Make them wait" or "hold that for a second" | `film.hold(8.3, 1)` adds a second of waiting at 8.3. He keeps breathing and blinking, and everything after it comes later. Pick a second when he only looks, never in the middle of a step, a jump or a fall. Keep a short line on the screen while they wait, like "Almost...", so they know what they're waiting for. It also has to stay true: the crate can't wait at 4, because there he's already winning. At 3 it's a tie, so there it can |
| "It goes too fast" or "slower there" | `film.slow(4.5, 9, 1.3)` makes that part a third longer, and everything in it comes along: the moves, the words, the sounds. Nothing else in the file changes. A `hold` inside it stays as long as it was. Look for the part that really goes by too fast, because the quiet end of a shot gets longer too |
| "That part is boring" or "take a second out" | `film.slow(3.3, 6.7, 1 - 1 / 3.4)` takes out exactly one second: 1 minus the seconds you take out, divided by how long that part is. Under .7 it looks like somebody pressed fast forward, so spread it over a longer part. Run `check`, because the words have to stay long enough to read |
| "Change his color", "give him a hat" or "move that" | Change only that, and run `check`. Are they working on a picture? Leave the old one alone and make the same picture again, same job and same second, with a name that says what changed, like `name=hello-yellow`. Tell them that name. Change the `ROBOT` line in `plan.txt` too, so the next film starts with the same one. Is there a movie? `look` at those seconds, then show a `draft` before the long render. If he takes the color of what he's standing on, tell them, because his legs will disappear on a phone. If that's their brand's color, keep him that way and change what's behind his legs, like `film.ruler(..., color='#F2EEE6')` |
| "Here's my voice" | [references/voice.md](references/voice.md) |
| "Make the picture move" or "the short loop" | "The short loop" in [building.md](references/building.md): about five seconds that play over and over, with no voice |
| "Make another one" or "a series" | A new folder. Keep the robot, the look, the color and the way it ends, so people recognize it. Change the question, the place and the surprise |
| "Do one for my client" | A new folder for that client, and ask the interview's questions about their customers. No yes from the client yet? [The one picture](#the-one-picture) first |
| "What should I charge?" or "write the quote" | The `teng-client-finder` skill does that. It has a page for 3D animations, and it takes `plan.txt` and `picture.png` from this folder |
| "Can I open it in Blender?" or "Can I look around in it?" | `blend`. Then tell them, in their words: open the `blender` folder and double-click the file. The first time, a welcome box opens, and they click **Continue**. They see the whole set, and the bright box in the middle is what a phone sees. To walk around him, click the little ball with the X, Y and Z at the top right, hold it and drag. The little camera below it goes back to the phone. The space bar plays it, choppy the first time, and stops it. The left and right arrow keys go one picture at a time, and the number at the bottom that changes with every tap is the picture they're on. They can't break anything, so they close it without saving. To send it to somebody, they send the whole `blender` folder, and the other person needs Blender 5.2. The words are only in the movie |
| "It's slow", "it stopped", or any error | [references/blender.md](references/blender.md). Fix it yourself. Never hand them an error message |
