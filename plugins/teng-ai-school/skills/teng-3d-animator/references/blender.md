# Blender

Blender is the free 3D program that makes the pictures. You run it in the background. They never have to open it.

This kit is made for **Blender 5.2 LTS.** Newer versions will probably work. Older ones than 5.0 won't, and it says so. If that's all they have, ask if you can install 5.2 next to it. The old one can stay.

## Find it

Look in `plan.txt` first, in case the path is already there. Then look in the usual places, newest first.

**Windows** (PowerShell):
```powershell
"$env:ProgramFiles\Blender Foundation\*\blender.exe", "${env:ProgramFiles(x86)}\Steam\steamapps\common\Blender\blender.exe", "$env:LOCALAPPDATA\Programs\Blender*\*\blender.exe", "$env:USERPROFILE\Downloads\blender-*\blender.exe", "$env:USERPROFILE\Desktop\blender-*\blender.exe" | Where-Object { Test-Path $_ } | ForEach-Object { (Get-Item $_).FullName }
```

**Mac:**
```bash
ls -d /Applications/Blender*.app/Contents/MacOS/Blender ~/Applications/Blender*.app/Contents/MacOS/Blender 2>/dev/null
```

Then run `"<that path>" --version`. Write the path into `plan.txt`. If you can't find it but they say they have it, ask them to drag the Blender icon into the chat.

## It isn't there yet

**Look at the computer before you send them anywhere.** It needs:

- Windows 10 or 11 (64-bit), or a Mac with an Apple chip (M1 or newer). On a Mac with an Intel chip, this version won't run.
- 8 GB of memory. 16 or more is a lot nicer.
- A graphics card with 2 GB. Most laptops from the last five or six years are fine, only slower.
- About 3 GB of free space: 1 for Blender, and up to 1 for the pictures of one film.

Windows: `Get-CimInstance Win32_ComputerSystem | Select-Object TotalPhysicalMemory` and `Get-CimInstance Win32_VideoController | Select-Object Name, AdapterRAM`. Mac: `system_profiler SPHardwareDataType`.

If it's clearly too small, **say so before they install anything,** and help them with the plan and the sketches on paper, so they can build it on another computer.

If it's fine, ask: *"I need a free program called Blender to make the pictures. The download is about 370 MB, and you never have to open it. Can I install it for you?"* After a yes:

- **Windows:** `winget install --id BlenderFoundation.Blender --version 5.2.3 -e --accept-package-agreements --accept-source-agreements`. They may have to click Yes in a window.
- **Mac:** `curl -L -o ~/Downloads/blender.dmg https://download.blender.org/release/Blender5.2/blender-5.2.3-macos-arm64.dmg`, then `open ~/Downloads/blender.dmg`, and they drag the icon into Applications. That's the Mac way, and it takes them five seconds.
- **Or they do it themselves:** blender.org, Download, then the "LTS" version. The Windows file is at `https://download.blender.org/release/Blender5.2/blender-5.2.3-windows-x64.msi`.

Only ever from blender.org, winget, Steam or the Microsoft Store. It's always free. If a page asks for money, it's the wrong page.

Then run `look` on the practice robot. If a picture comes out, everything works.

## How long it takes

`time` measures it on their computer. Don't guess.

If it's long:
- `final size=720 samples=12` takes about half the time. It still looks good on a phone, with a little more grain in the shadows.
- `final size=720` alone saves about a third, `samples=12` alone about a quarter.
- Let it run at night, plugged in, with sleep turned off. It saves every picture, so nothing is lost when it stops.
- Run it in the background so you can keep talking to them. Look at how far it is when they ask.
- The first picture after a start is always slow, because Blender mixes its paints first. That's normal.

The `frames` folder can be 1 GB. When they're happy with the video, offer to delete it. Changing only words or sound needs it, and everything else can be rendered again.

## When something goes wrong

| What happens | What to do |
|---|---|
| `Line 24 of scene.py has a mistake` | Your file. Fix the line, run `look` |
| It stops halfway | Run `final` again. It carries on |
| `out of memory` or it closes by itself | Close other programs and games. Then `size=720`. Then fewer small things in the scene |
| Everything is black, or there's an error about the graphics card | The driver is old. Help them update it from the maker's page (NVIDIA, AMD or Intel). On a computer you reach from far away there's often no graphics card, so run it on the computer itself |
| `too old for this kit` | They have a Blender older than 5.0. Install 5.2 next to it, and use the new path |
| `glow` or `shadows` look different than in the example | An older or newer Blender. Fine, unless it bothers you |
| The movie has no sound | The player. Try another one. If it's still silent, `movie` again |
| `It is very quiet` with a voice | Record again, closer |
| They changed a caption and it wants to render everything | Use `movie`, not `final` |
| The Mac says it can't open Blender | System Settings, Privacy & Security, "Open Anyway". They click that themselves |

Only stop Blender windows that you started. They might have their own open.
