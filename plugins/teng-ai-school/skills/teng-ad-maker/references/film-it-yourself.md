# Film it on your phone

Same line, same plan, same three shots. A real product in good light looks great, and it's always the right cake.

**Practicing with the bakery?** Their cake doesn't have to look like ours. Any cake works, and so does anything else in the kitchen, like cookies or a loaf of bread. Ask what they've got before you write the lines. If it isn't a chocolate cake, leave our cake photo out, and change the product, the customer, the facts, the line and what can never change in `brief.txt`, so the ad says what people see. There's nothing to pay for, so leave out the credits, and use the three shots below, 5, 4 and 6 seconds.

## Give them this list

Fill it in from their plan and keep it to one screen, so they can take a photo of it and have it on their phone. Under each shot, give one line for where the phone goes, and two or three short lines for what happens, second by second. Any longer and it doesn't fit on a phone. Assume they're filming alone, so say what the phone leans on.

The order they film in can be different from the order in the ad. For a before and after, they film every "before" shot first, then the real work gets done, and then they film the "after." Say it in that order, so the "after" is real. They watch the "before" videos back before the work starts, because nobody can film those twice. If a shot messes up the product, like a spatula in the frosting or a bite out of the burger, they film the clean ones first.

> **Before you start**
> - Wipe the lens with your shirt.
> - Film in daylight, by a window or outside, lamps off. Morning or late afternoon is best.
> - Clear the table. Everything that isn't the product goes.
> - Hold the phone upright for a phone ad.
> - Press and hold on the product until the focus locks.
> - Press record, count to three, then start. That way the good part starts at second 3.
>
> **Shot 1: [the best detail]**
> Get close. Fill the screen. Hold still for 10 seconds.
>
> **Shot 2: [the hands, or the fix starting]**
> Step back. Film 10 seconds of somebody really doing it.
>
> **Shot 3: [the whole thing]**
> Keep the product a little below the middle, and the whole top half of the screen empty. Move a little closer, very slowly, then hold still. 10 seconds. (Alone, with the phone leaning on something? Just hold still.)
>
> Do each one three times, and keep your favorite of each.

Elbows against your ribs, or the phone on a stack of books. Slow is better than smooth.

**A night look?** Swap the daylight line for this one: "Film after dark, with one strong light close by, like a porch light or a street lamp. Turn the others off." Phones get grainy in the dark, so have them send you one test shot first.

**Somebody else in the picture?** That includes a customer, their kid, their dog and their house. Get a yes in a text first. Keep faces, house numbers and license plates out unless they said yes. With an animal or a hot stove, somebody else holds the phone.

## Photos instead of clips

Some people would rather take three pictures that match their plan, and let the ad move slowly over them. Give them the same kind of list, one screen long, with their own shots in it. Say "Take a picture of this list, so it's on your phone." What matters for photos:

- Daylight, the window on the same side in all three, lamps off. Lean the phone on something, and use the timer.
- **Shots that should line up, like the mirror and the chair:** don't move the phone or the seat in between.
- **The last one:** the top of the head, or the product, sits just below the middle. Everything above it is an empty wall, because that's where the name and the button go.
- A before and after needs a real after. Tell them to take that one when the job's really done.
- On an iPhone, Settings, Camera, Formats, Most Compatible. Otherwise the photo may not open on a Windows computer.
- Three tries each. Email the best ones to themselves at full size, and name them 1, 2 and 3.

When the photos are in, check them like any other picture, show them on the storyboard, and say which one to take again and why. Tell them it'll be photos with a slow move, not video, and that photos don't make any sound.

## Getting the clips to the computer

Make a folder called `clips` and open it for them. AirDrop on a Mac. Anywhere else, they email them to themselves one at a time, like they did with their photos. All three together are usually too big. If one still is, Gmail and the iPhone's Mail app send a link, and they download it from there. A cable works too. If an iPhone clip won't open on Windows, they can set Settings, Camera, Formats to Most Compatible and film it again.

## Pick the best seconds

Can you look inside a video here? Then look, pick the best seconds of each, and say why. That takes the tools from "Put it together" below, so set those up first if they asked for the finished ad, too. `make_ad.py sheet` puts a few moments of a video in one picture. If you can't, start each one at second 3, because the first seconds are usually the phone being put down. Open the storyboard and ask what they see: is anything dark, shaky or covered, and should one start earlier or later? Then change `from` and open it again.

Nothing has to be cut yet. Put each video's name in its shot's `clip` in the storyboard, with `from` at the second where the good part starts, and open it. The boxes play one after the other, so they see their ad. Most phone videos play right in the browser. If a box says it won't play, and Higgsfield is connected, its computer can save it as an MP4: `ffmpeg -i IMG_4411.MOV -c:v libx264 -pix_fmt yuv420p -c:a aac 1.mp4`. Otherwise they film it again with Most Compatible turned on.

Only ask them to film one again if a customer would notice, like a thumb over the lens, a dark picture or the product cut off. Say what to do differently, in one line.

**They can't film it again?** Don't get stuck there. Try these in order, and say in one line what you did.

1. Use the seconds without the problem. Three good seconds beat six bad ones, and another shot can run longer.
2. Is it up in the empty wall, where the name goes? Put `wall` in that shot, a little under the thumb or the lamp. It's in the table in [finish.md](finish.md). Check a big frame after.
3. Take a clean frame from another shot, and use it as a photo with a slow `move`.
4. Nothing good left? Make the ad with the two shots that work. Never cover or repaint the product to save a shot.

## Put it together

**Higgsfield is connected?** Send the clips up and use its computer. That part doesn't use credits, and they get the same lettering, captions and sound check as everybody else. [finish.md](finish.md)

**Not connected?** Their own computer can do the same thing, after one setup. Same lettering, same captions, and they never open a video app. It's at the end of [finish.md](finish.md), under "No Higgsfield?" Offer that first.

**They don't want to record their voice today?** That's fine. Leave `voice` out and keep the line in `script`, and it goes on screen instead. Tell them they can add their voice any time, and that an ad with a voice sells better.

**Can't set that up, or they'd rather do it on their phone?** If they'll post it from their phone, they should join it on their phone, and the clips never have to leave it. Ask which video app they already have. None? Instagram's Edits does all of this on an iPhone and on Android, and so does CapCut where they can still get it. Ask before they install one, and have them skip anything marked Pro. Their voice and their videos are already on the phone. Pictures go over the way their photos came, by AirDrop or email. On a Windows laptop, Clipchamp is probably already there. Give them one list with the real seconds filled in. Say what to do, not where every button is, because the buttons move. When they're stuck, ask for a screenshot.

1. A new tall project, 9:16.
2. The three clips in order, and the seconds to keep of each.
3. The sound of the clips turned down to about a quarter.
4. Their voice. They can record it right in the app, or send the file over from the voice recorder. Slide it, so the last words land in shot 3. If there's a long wait, cut the voice before the last sentence and move only that part.
5. Music from the app's library, without singing, turned down until the voice is easy to hear. An ad is business, so check that the track says commercial use is fine. A song from the radio will get the ad taken down.
6. The business name when shot 3 starts, then the button words while they say them. Both stay until the end, for at least three seconds. If the button says call or text, the number goes under it.
7. Keep the words out of the top seventh of the screen and the bottom third, because apps cover those.
8. Captions, if the app can make them. Check how it spelled the name.
9. Save it in 1080p.

Then check it with the three screenshots in [checks.md](checks.md).

Want a shot they can't film, like a splash in slow motion? Mix them. One Higgsfield clip and two real ones can look great together, as long as the light matches.
