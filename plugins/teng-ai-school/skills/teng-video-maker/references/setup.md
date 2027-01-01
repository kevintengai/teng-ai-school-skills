# Setting up the video tools

Once per computer. It takes three to ten minutes, mostly downloading.

Say it like this, and wait for a yes: *"To cut videos, I need to put a few tools on your computer. It's about 320 MB to download, and it takes up about 700 MB. It all goes in one folder called teng-video-tools. You don't need a password, and if you ever want it gone, you delete that folder. Okay to do that?"*

| | Run this |
|---|---|
| Windows | `powershell -NoProfile -ExecutionPolicy Bypass -File "<this skill's folder>/scripts/setup.ps1"` |
| Mac | `bash "<this skill's folder>/scripts/setup.sh"` |

It can run longer than two minutes, so run it in the background if you can, and tell them what's happening while they wait.

It ends with READY and the Python to use from then on:

- Windows: `teng-video-tools\env\Scripts\python.exe` in their user folder
- Mac: `teng-video-tools/env/bin/python` in their home folder

## What it puts there

Python, ffmpeg (it reads and writes video), and Whisper (it listens and writes down the words). On Windows, also a few small files from Microsoft that new computers don't have yet. They're all free to use, and everything runs on their own computer. The clips don't get uploaded anywhere.

## When it doesn't work

| What happens | What to do |
|---|---|
| It stops halfway | Run it again. It picks up where it stopped |
| It stops twice in the same place, or it never says READY | Delete the `teng-video-tools` folder and run it once more. Nothing of theirs is in there |
| A Mac asks to install "command line developer tools" | They can press Cancel. This doesn't need them |
| Windows blocks one of the programs (Smart App Control) | Don't turn that off. Use the way without tools, below |
| "No compatible wheels" on a Mac | The Mac is older than macOS 13. Use the way without tools, below |
| The antivirus asks about it | Show them what it is. Don't tell them to turn the antivirus off |
| A work computer says no | That's the company's rule. Use the way without tools |
| The computer has under 3 GB free | Ask them to make some room first. The videos need space too |

It needs Windows 10 or newer, or macOS 13 or newer.

## The way without tools

You can still do everything except the cutting. Write `cut-list.md` with, for each video: which clip, what to keep, the exact words for each screen, how long each screen stays up, and the ending. They put it together in Instagram's own Edits app on the phone. Tell them honestly that it's slower, and that the look won't match the pictures.
