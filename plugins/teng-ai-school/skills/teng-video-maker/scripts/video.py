#!/usr/bin/env python3
"""Finds the good takes, cuts the videos and checks them. Run it with the Python that setup made (references/setup.md).

  video.py ready                      is this computer set up?
  video.py clips       FOLDER [CLIP]  a picture of every clip, and what to know about each one. With a name, twenty pictures of that one
  video.py listen      FOLDER         write down everything that was said  (--better hears more, --language es for Spanish, --download after a yes)
  video.py takes       FOLDER         find the best take of every "say" line and put it in edit.json
  video.py storyboard  FOLDER [A]     a quick drawing of the video, in a few seconds
  video.py make        FOLDER [A B C] make the finished videos and covers  (--other for TikTok and YouTube endings)
  video.py check       FOLDER         watch and listen to the finished videos, and list what to fix
  video.py frame       FOLDER A 3.2   one full-size picture from a finished video
"""
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = [a for a in sys.argv[1:] if a.startswith("--")]
    language = None
    if "--language" in flags:
        i = sys.argv.index("--language")
        language = sys.argv[i + 1]
        args.remove(language)
    if not args or args[0] not in ("ready", "clips", "listen", "takes", "storyboard", "make", "one", "check", "frame"):
        print(__doc__)
        return 1
    from engine.media import Trouble
    job, folder = args[0], os.path.abspath(args[1]) if len(args) > 1 else os.getcwd()
    try:
        return run(job, folder, args[2:], flags, language)
    except Trouble as e:
        print(f"STOPPED: {e}")
        return 2


def run(job, folder, rest, flags, language):
    from engine import build, check, listen, media, plan as P, under
    kept = listen.settings(folder) if job != "ready" else {}
    language = language or kept.get("language")
    better = "--better" in flags or kept.get("better")
    size = ("small" if language and language != "en" else "small.en") if better else "base" if language and language != "en" else "base.en"
    if job != "ready" and not os.path.isdir(folder):
        raise media.Trouble(f"I can't find the folder {folder}.")

    if job == "ready":
        print("Video tools:", os.path.basename(media.ffmpeg()))
        t = time.time()
        made = media.run(["-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=s=1080x1920:r=30:d=2", "-c:v", "libx264", "-f", "null", "-"])
        print("Making video:", "works" if made.returncode == 0 else "doesn't work. " + made.stderr.decode("utf-8", "replace")[-200:], f"({time.time() - t:.1f} seconds)")
        listen.model("base.en")
        print("Listening: works")
        print("READY" if made.returncode == 0 else "NOT READY")
        return 0 if made.returncode == 0 else 2

    if job == "clips":
        if rest:
            print("\n".join(check.closer(folder, c) for c in rest))
            return 0
        print("\n".join(check.look_at_clips(folder)))
        print(f"Look at {os.path.join(folder, 'work', 'clips.jpg')}. The thin lines mark the quarters, for \"focus\".")

    elif job == "listen":
        t = time.time()
        listen.listen(folder, size, language, hint=hint(folder), again="--again" in flags, get="--download" in flags)
        print(f"Done in {time.time() - t:.0f} seconds. Read {os.path.join(folder, 'work', 'heard.txt')}.")

    elif job == "takes":
        plan = P.load(folder)
        clips = listen.listen(folder, size, language, hint=hint(folder), say=lambda *a: None)
        report, missing = listen.find_takes(folder, plan, clips)
        with open(os.path.join(folder, "edit.json"), "w", encoding="utf-8") as f:
            json.dump(plan, f, ensure_ascii=False, indent=1)
        for r in report:
            print(f"\"{r['line']}\"")
            many = f"{r['tries']} tries, and number {r['used']} was the keeper" if r["tries"] > 1 else "1 try"
            print(f"   {many}. {r['clip']} at {int(r['at'] // 60)}:{r['at'] % 60:04.1f}" + (f", with {r['pauses']} long pause{'s' if r['pauses'] > 1 else ''} taken out" if r["pauses"] else ""))
            for d in r["dropped"]:
                print(f"   left out: \"{d}\"")
        for m in missing:
            print(f"NOT FOUND: \"{m['line']}\"" + (f"  The closest thing I heard was \"{m['closest']}\"." if m["closest"] else "  I didn't hear anything like it."))
        if not report and not missing:
            print("Every spoken line already has its take. Delete a \"voice\" to look for it again.")
        return 0

    elif job == "storyboard":
        for v in rest or list(P.load(folder)["openings"])[:1]:
            out, seconds = build.preview(folder, v, "--other" in flags)
            print(f"{v}: {seconds:.1f} seconds. Look at {out}")
            print("".join(f"  MOVE THESE WORDS  {n}\n" for n in under.words_on_top(folder, [v])[0]), end="")

    elif job == "make":
        plan = P.load(folder)
        names = [v for v in (rest or list(plan["openings"])) if v != "all"] or list(plan["openings"])
        for v in names:
            P.beats(plan, v, folder, P.load_heard(folder), "--other" in flags)
        cores = os.cpu_count() or 4
        side = max(1, min(len(names), 3 if cores >= 8 else 2 if cores >= 4 else 1))
        t, waiting, running, bad = time.time(), list(names), [], []
        while waiting or running:
            while waiting and len(running) < side:
                v = waiting.pop(0)
                running.append((v, subprocess.Popen([sys.executable, os.path.abspath(__file__), "one", folder, v, str(max(2, cores // side)), *[f for f in flags if f == "--other"]])))
            time.sleep(0.2)
            for item in list(running):
                if item[1].poll() is not None:
                    running.remove(item)
                    if item[1].returncode:
                        bad.append(item[0])
        where = f" They're in {os.path.join(folder, 'videos')}, and the covers are in {os.path.join(folder, 'covers')}." if len(bad) < len(names) else ""
        print(f"{len(names) - len(bad)} of {len(names)} done in {time.time() - t:.0f} seconds.{where}")
        return 2 if bad else 0

    elif job == "one":
        build.render(folder, rest[0], "--other" in flags, int(rest[1]) if len(rest) > 1 else 0, say=lambda m: print(m, flush=True))
        if "--other" not in flags:
            build.cover(folder, rest[0])

    elif job == "check":
        fix, look, sheets = check.check(folder, size, language)
        print("\nFIX THESE" if fix else "\nNothing's broken.")
        print("\n".join(f"  - {f}" for f in fix))
        if look:
            print("LOOK AT THESE\n" + "\n".join(f"  - {x}" for x in look))
        print("Now look at these pictures yourself:\n" + "\n".join("  " + s for s in sheets))
        return 0

    elif job == "frame":
        from PIL import Image
        out = os.path.join(folder, "work", f"frame {rest[0]} {rest[1]}.jpg")
        Image.fromarray(media.still(os.path.join(folder, "videos", f"{rest[0]}.mp4"), float(rest[1]), 1080)).save(out, quality=90)
        print(f"Look at {out}")
    return 0


def hint(folder):
    """Names from offer.txt and the scripts, so the listener spells them right."""
    import re
    from engine import check
    text = check.read(folder, "offer.txt") + "\n" + check.read(folder, "your-videos.html")
    return ", ".join(dict.fromkeys(re.findall(r"\b[A-Z][a-zA-Z’']{3,}\b", text)))[:180]


if __name__ == "__main__":
    sys.exit(main())
