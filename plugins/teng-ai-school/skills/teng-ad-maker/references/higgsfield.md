# Making it in Higgsfield

## Is it connected?

Look for tools such as `generate_image`, `generate_video`, `estimate_video_cost`, `media_upload` and `sandbox_exec`. Their names may have something in front. Read each tool's own instructions before the first time you use it, because models and settings change, and what the tool says beats what's written here.

Not there? They connect it once: at claude.ai/customize/connectors they add a custom connector named Higgsfield with the address `https://mcp.higgsfield.ai/mcp`, then sign in to their own Higgsfield account. After that they start a new chat, so you can see it. Making pictures and clips uses their own credits.

## Money first

**Get the price from the estimate tools every time, before you say a number.** That part doesn't use credits, and prices move. The clips below were on sale until January 3, 2027. Before the sale they were about double.

| Piece | Credits on January 1, 2027 |
|---|---|
| A picture, `nano_banana_3` at 2K | 0.75, also with more thinking turned on for faces |
| A clip, `seedance_2_6_flash` at 1080p | 3 a second, on sale |
| The same clip at 720p | 1.5 a second, on sale |
| 15 seconds of music | about 2 |
| A short AI voice | less than 1 |
| Joining, lettering, captions and mixing | 0 |

**Which size?** Get the price of both. The finished ad comes out at full size either way, and on a phone it's hard to tell them apart. For practice and first tries, plan on 720p and say what 1080p would cost. For an ad they'll sell or post, show both prices and let them pick. Call them "the smaller size" and "the full size," because nobody new knows what 720p means.

A comfortable limit is the whole ad plus one redo of the longest clip. If theirs is lower, tell them before you start what it doesn't leave room for.

- Look at `balance` first. Their limit can't be more than they have, and if it's close, tell them what they couldn't redo.
- Say the whole price with the plan. Their yes covers the pictures. Ask once more before the clips and the music, with the price and what's left under their limit.
- A yes covers what you described. A redo is a new question, unless they told you to keep going up to their limit.
- Want to say it in dollars? A credit is somewhere around 5 to 7 cents, depending on their plan. Say "about."
- If they run low, say what's left and what you can still do. Don't push them to buy more.

Keep `costs.txt` going from the first picture:

```
LIMIT: 80 credits

WHAT                       CREDITS   KEPT?
Picture 1, the frosting    0.75      yes
Picture 2, the hands       0.75      no, six fingers
Picture 2 again            0.75      yes
Clip 1, 5 seconds          15        yes

TOTAL SO FAR: 17.25 credits
```

## Send their photo or their voice up

1. Call `media_upload` with the file's name. It gives you an address and a ready-made `curl` line.
2. Run that line from their folder. Windows and Mac both have `curl`. It should answer 200.
3. Call `media_confirm`. Now you have a media ID for the picture tools and a link for the edit.

**Keep the boxes down.** Every Higgsfield tool and every command can pop up a permission box, and ten in a row scares people. Send all their photos in one `media_upload`, one command and one `media_confirm`. Make both tries of a picture in one request with `count` at 2. Save the pictures and open the page in one command. That's about six boxes for the first picture, after two or three to check the price. Tell them how many are coming.

Tell them once that the photo goes up to their own Higgsfield account. If it won't go, `media_upload_widget` lets them pick the file themselves.

## Pictures

- Model `nano_banana_3`, resolution `2k`, and `9:16` for a tall ad, `16:9` for a wide one.
- The product photo goes in as a reference (`image_references`), in every picture. Faces: two photos of the person first, then the scene, with more thinking turned on.
- Make picture 1, check it, then use its light words for the others.
- Put them beside the real photo and look. If you can open the pictures from their folder yourself, do that, because it saves a box. If you can't, use Higgsfield's computer:

```
cd ~/ad && python3 make_ad.py compare [link to their photo] [link to picture 1] [link to picture 2]
```
Ask for `/home/user/ad/compare.jpg` in `image_paths`, so you can see it. How to put `make_ad.py` there is in [finish.md](finish.md). Use what you see, not what you hoped for.

Save the good ones in their folder as `pictures/1.png`, `2.png` and `3.png` with `curl -L -o`, and put those names in the storyboard. The tries you didn't pick go in `pictures/not used`, so when they open picture 1 and press the arrow key, they get 2 and then 3. Write the job ID of every picture you kept at the bottom of `costs.txt`. In a new chat, that ID still works, and nothing has to go up again.

**Now look at the last box of the storyboard,** because the name and the button are already on it. Do they touch a face or the product?

- **Only just?** Try `size` at 0.8 in the storyboard. That's free.
- **Right across it?** Fix the picture now. A new picture is under a credit, and a new clip isn't. Don't start over. Send that same picture back as the first reference, with their photos after it, and ask for one change: "Make the first reference image again with one change: the camera is tilted up, so the person sits lower in the frame. The top of the hair is a little below the exact middle of the picture. Everything else stays exactly the same."

Zoom in on the background too. Made-up words hide on chairs, bottles and screens. Then show the storyboard to them and ask one thing: "Is that your cake?"

## Clips

- Model `seedance_2_6_flash`, mode `omni_reference`, `1080p` or `720p`, same shape as the picture, sound on. 4 to 9 seconds each.
- The approved picture goes in as `start_image`, by its job ID. For a pull back, the second picture goes in as `end_image`, and it's one clip of 9 seconds.
- They take two to five minutes, and a picture takes one or two. Use the time: read the line out loud together, or make the music.
- **Keep the boxes down here too.** About six for a clip: send the picture up (skip it when `costs.txt` has its job ID), make the clip, wait, one command that saves it and makes the sheet, and one that opens the plan. Look at the sheet once, carefully. Don't pull frames in five separate commands.
- Tell them what it did differently from what you said it would do, even when it's better. Sometimes the surprise is the best part, and then they keep it.
- Look at each one before the next:

```
cd ~/ad && python3 make_ad.py sheet [link to clip 1]
```
Ask for `/home/user/ad/sheet.jpg` in `image_paths`. First, middle, last: same product, same hands, same face, nothing melting, no writing that wasn't there before.

Save the good ones as `clips/1.mp4`, `2.mp4` and `3.mp4`, and the others in `clips/not used`. Put the names in the storyboard. A pull back fills two boxes with one clip, so use the same name twice, with `from` set to the second where box two starts. Write the job IDs at the bottom of `costs.txt`.

**Almost right? Try what's free first.**

1. Use the good part. Four good seconds out of six is a shot. In the storyboard that's `from` and `seconds`, and in `ad.json` it's `start` and `seconds`.
2. Too short now? Give the missing seconds to a clip that has some left over, or let the ad be 13 seconds.
3. The camera creeps in, and a head or the product reaches the name? `size` at 0.8, in the storyboard and in `ad.json`.

Show them that in the plan before you talk about paying. None of it works? Then change one thing in the prompt, say what it is and what it costs, and wait for their yes. A clip that came out wrong still costs the same, so tell them that before the first one.

## When something goes wrong

| What happened | What to do |
|---|---|
| A model in this file is gone | Use the tool that lists models. You want one that starts from a picture, makes 1080p and isn't the most expensive. Check its price first |
| A picture or clip gets refused | Usually a real brand, a famous person or a child. Change that part, and tell them why |
| It's been more than ten minutes | Check the job again before you send another one, or they pay twice |
| The product keeps changing | Smaller camera move. Name the three details that change. Go back to the real photo as the reference |
| Extra writing shows up | "No signs, no labels, no words, no letters" at the end, and a simpler background |
