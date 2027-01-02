# The shots

Every ad is three shots that add up to 15 seconds. Each one starts as a picture, and then the picture moves.

## Pick a shape

| Shape | Good for | Shot 1 | Shot 2 | Shot 3, with the words |
|---|---|---|---|---|
| **The close-up** | Food, candles, flowers, jewelry, anything you want to touch | 5 seconds. The best detail fills the screen | 4 seconds. Pull back to the hands making it | 6 seconds. The whole thing, calm space around it |
| **Before and after** | Hair, tailoring, repairs, dog grooming | 5 seconds. The problem, straight-faced and funny | 4 seconds. The fix starts, with everything in the same spot on screen | 6 seconds. The result, and somebody who's happy about it |
| **The big moment** | Shoes, drinks, tools, cars, sports, tech | 5 or 6 seconds. One action in slow motion | 4 seconds. The person reacts | 5 or 6 seconds. The product, standing still |
| **The one question** | Clinics, gyms, ponds, insurance, anything people are confused about | 5 seconds. The thing they're worried about | 4 seconds. The reason, as a picture | 6 seconds. The calm answer: the place or the person |

If two fit, take the one where shot 1 would make somebody stop scrolling with the sound off. That can be the best part, like a cheese pull. It can also be the problem, as long as it's fun to look at, like hair that won't lie down. Pick whichever matches the first words of their line.

Selling a service? Then the product is the place, the person and the tools, and photos of those are your reference. If the button sends people somewhere real, like a truck or a shop, show it in shot 3.

Clips can't be shorter than 4 seconds. If you need less, make 4 and use the best part.

## Write the picture

Build it in this order. Plain sentences work better than lists of keywords.

1. **What it is.** "Photorealistic film still from a warm TV commercial. Vertical 9:16."
2. **The light and the place,** from [looks.md](looks.md). Use the same words in all three shots, so they match.
3. **What we see,** and where it sits in the frame. For the close-up, "extreme close-up" isn't enough, and you get the whole cake top. Say "Macro shot. One swirl is bigger than the frame. The frosting fills the picture from edge to edge. We can not see the edge of the cake, the table or the room."
4. **What can't change.** "Use the cake in the reference photo. Keep it exactly the same: the swirls on top, the smooth sides, the height, the white stand."
5. **Room for the words,** in the last shot. Tall: "The main subject sits a little below the middle. The whole top half is calm and empty." With a person: "The top of the hair is a little below the exact middle of the picture." It often comes out too high anyway, so check it on the storyboard. Wide: "The subject is on the right. The left half is calm and empty."
   If the camera moves closer in that shot, the product grows toward the words. Leave a bit more room than you think, or make the name smaller with `size` at 0.85.
6. **What to leave out.** "No signs, no labels, no words, no letters, no numbers, no logos anywhere. Nobody else in the picture."

Always give it the real photo as the reference, in every shot. An AI picture never takes its place, because copies of copies drift.

**When two shots should line up,** like the mirror and the barber chair, the finished picture 1 goes in next to the real photos. The order is their two face photos, picture 1, then the photo of the place. Then say, "The first three reference images show the same person. The face is in exactly the same spot and exactly the same size as in the third reference image." Both tries lined up so well that one could be laid over the other. It works for a product too: "The cake is in exactly the same spot and exactly the same size as in the second reference image." Don't describe the spot in percent. That's a guess. Two shots that aren't framed alike, like a close-up of the glaze and then hands cutting a slice, don't have to line up. Leave that line out, and tell them in a few words.

**Their own label or sign** is the one exception on writing. Say "The label stays exactly as it is in the reference photo. There are no other words, letters or logos anywhere." Then read every letter, in every picture and every frame. One wrong letter means a redo. Small print turns to mush, so keep it soft or turned away in the close-up. Still wrong? Use their real photo as the first frame of that clip, with the smallest move there is.

**An example that worked** (wide, night look):
```
High-end advertising photograph look, photorealistic, 16:9. A single brand-new white sneaker stands on a rain-soaked city street at night. Water droplets on the leather catch the light. Behind it the city is only soft round lights in teal and warm red, mirrored on the wet ground. The sneaker sits in the right third of the frame, side view turned slightly toward the camera, toe pointing left. The left side is open, dark and uncluttered. Camera almost touching the ground. Absolutely no logos, stripes, symbols, words, letters or signs. No people.
```

### Hands and people

- **Just hands:** "We only see the baker's hands and a plain apron. The top of the frame cuts them off at the shoulders, so the head and face are completely out of the picture. Natural hands with five fingers."
- **Them:** the photos go in first, the plain face before the smiling one, and then the product photo. Turn on more thinking if the picture tool has that setting. These words worked: "The person in the first two reference photos is the baker. The likeness is the most important thing: the same [broad, full face with round cheeks], the same [dark eyes], the same [nose], the same [lips], the same [short black hair]. Do not slim the face and do not change the features." Describe the face you see, in kind, plain words. Make two, because faces are the hardest and a picture costs less than a credit. Somebody who knows them should recognize them right away.
- Waist up or closer. A whole person filmed from down low gets giant feet. Keep the low camera for shoes and products.

## Make it move

The picture already says what everything looks like. The clip prompt only says what happens, what doesn't, and what we hear. The order that works:

1. "A warm TV commercial. Photorealistic, one continuous shot with no cuts, 35mm film look."
2. **What happens, by the second.** One action for each part. "0-2s: … 2-4s: … 4-5s: …"
3. **One camera move,** from the list below.
4. **What stays exactly the same.** Name it again.
5. **The sound.** "Sound: buzzing clippers and a quiet, warm barber shop. No music and no speech."
6. "No text, no captions, no signs, no logos."

Use the picture as the first frame (`start_image`). **A pull back is one clip, not two.** Shot 1's picture is the first frame, shot 2's picture is the last one (`end_image`), and the clip is 9 seconds. These words came out right the first time: "0-4s: extreme close-up of thick, glossy chocolate frosting. The metal spatula slowly smooths the frosting beside the little peak and lifts away, and the camera drifts very slowly around the swirl. 4-9s: in one smooth, slow move the camera pulls back and comes down to eye level, until we see the whole cake on its white stand and the baker behind the table." Two clips that both start on the same picture would jump at the cut. It costs the same, and then the close-up ad is two clips, 9 seconds and 6.

**An example that worked:**
```
A warm, funny TV commercial. Photorealistic, one continuous shot with no cuts, 35mm film look, early morning light. The man looks at himself in the bathroom mirror, and the camera is the mirror. 0-2s: he stares at his reflection, completely deadpan, and blinks once, slowly. 2-4s: without changing his expression he raises one hand and presses the big wave of hair flat against his head. 4-5s: he takes his hand away and the hair springs straight back up. The camera holds still. His face stays exactly the same person from start to finish. Natural small movements, real skin, real hair, a natural hand with five fingers. Sound: a quiet bathroom, a soft rustle of hair. No music and no speech. No text, no captions, no signs, no logos.
```

## Camera moves that don't break things

All of these were used in finished ads.

| Move | The words | Good for |
|---|---|---|
| Hold | "The camera holds completely still." | Faces, comedy, the last 3 seconds |
| Closer | "The camera moves a few centimetres closer, very slowly." | The last shot, before it holds |
| Slide | "The camera glides a few centimetres to the right, very slowly." | A product standing still |
| Drift | "The camera drifts very slowly around the swirl." | Texture, close up |
| Pull back | "The camera pulls straight back in one smooth move until we see the whole cake and the baker's hands." | From a detail to the whole thing |
| Slow motion | "In extreme slow motion, a wide crown of water bursts up around it." | The big moment |
| Mirror | "The camera is the mirror." | Somebody looking at themselves |
| Sink | "The camera starts at the surface and sinks slowly until it stops on the cause." | Going down to what's causing the problem |

If a product bends, melts or slides, the move is too big. Cut it in half before you pay for another try.
