# The film list

It goes on `your-videos.html` with the scripts, as `film` (pages.md). That part of the page fits on one computer screen, so they take a photo of it with their phone, and it's in their hand while they film. Nobody has to send a file anywhere.

Start from their scripts, and ask for only the clips the videos need, plus one spare. Eight at the most.

## What goes in it

**The clips,** one each. `shot` is what to do: "Spray the mirror so it drips." `how` is how close: "Close enough to see the drips." `secs` is how long.

- For every line of the script there should be something to look at.
- Make sure they really have it. A matted dog, an old mirror or a messy kitchen might belong to a customer, and then the customer has to say yes.
- One wide, one close, one really close. That's what makes it look edited.
- Get the thing in the middle of the picture. The app covers the bottom and the right side.
- If their hands are busy, the phone goes on a stack of books.

**The rules.** The page already says to hold the phone upright, wipe the lens, face a window, and hold still for a second at both ends. Add one or two in `rules` only when their job needs them, like "Stand to the side, or the mirror shows your phone." The same goes for windows and shiny pots. If they film outdoors, set `outside: true`, and it says to keep the sun behind the phone.

**If somebody talks,** put it in `film`, like "You, talking," "Chest up, phone as high as your eyes," 60 seconds. Then set `say: true`. The page adds a second screen with every line in big letters, and both endings. It tells them to say one line at a time, and to keep recording when they mess up. **Hands on screen with their voice over it?** Set `say: "voice"`, and it tells them to film first and record the lines after, somewhere quiet.

## Tell them in the chat

- Film five seconds, watch it back, and fix what's wrong before you film the rest.
- If you're talking, turn off the fan, the TV and the fridge if you can. Hold the phone close, or use the little microphone on your earphones.
- Messing up is fine. People who do this for a living need eleven tries for one sentence sometimes.
- Only using your voice? Record it as a video in a quiet closet. Nobody will see it. It goes in `clips` with the others.

## While they film

Don't make them wait for you later. Offer to write the captions (posting.md), the messages (dm.md) and the thing they promised (interview.md) now. Nothing goes live until the link is real.

## Getting the clips onto the computer

Ask which phone and which computer, then give only the one that fits. If they're about to go and film, don't ask. Give them the iPhone way and the Android way for this computer.

| | How |
|---|---|
| iPhone to Mac | AirDrop. Select the clips, Share, AirDrop, the Mac. They land in Downloads |
| iPhone to Windows | Plug it in, tap Trust on the phone, open the Photos app, Import. Or put them in iCloud, Google Drive or OneDrive and download them |
| Android to Windows | Plug it in, tap "File transfer" on the phone, then open it in File Explorer, DCIM, Camera |
| Android to Mac | Google Drive or Google Photos, then download them |
| Either one, no cable | Email only works for tiny clips. Use a cloud folder |

Then put them in a folder called `clips`, inside the project folder. The names don't matter.

Photos work too. iPhones save them as HEIC, and `clips` makes a JPG next to each one by itself.

When the clips are in, go to editing.md.
