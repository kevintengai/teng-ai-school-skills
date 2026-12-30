#!/usr/bin/env python3
"""Cut a short film into the numbered pictures the scroll plays.

  python film_to_frames.py film/my-film.mp4
  python film_to_frames.py film/my-film.mp4 --focus 0.7      what matters is right of the middle
  python film_to_frames.py film/my-film.mp4 --cut            remove a solid background, like a green screen

Writes film/large and film/small next to the video, then prints the settings for index.html.
Needs ffmpeg. Nothing else.
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path


def find_ffmpeg():
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        sys.exit("ffmpeg isn't installed. Ask before installing it: it's free, and it's what cuts the film into pictures.\n"
                 "  Mac: brew install ffmpeg\n  Windows: winget install Gyan.FFmpeg\n  Linux: apt-get install ffmpeg\n"
                 "  Or, with Python: pip install imageio-ffmpeg")


def run(cmd, **kw):
    result = subprocess.run(cmd, capture_output=True, **kw)
    if result.returncode:
        sys.exit(result.stderr.decode("utf-8", "replace")[-1200:])
    return result


def too_close(ffmpeg, video, begin, seconds, background):
    """How much of the product is nearly the same color as the background (0 to 1)."""
    worst = 0
    for part in (0.02, 0.5, 0.96):
        raw = run([ffmpeg, "-v", "error", "-ss", str(begin + seconds * part), "-i", str(video), "-vf", "scale=160:90,format=rgb24",
                   "-frames:v", "1", "-f", "rawvideo", "-"]).stdout
        near = far = 0
        for i in range(0, len(raw) - 2, 3):
            distance = (sum((raw[i + c] - background[c]) ** 2 for c in range(3)) / 195075) ** 0.5
            if distance >= 0.30:
                far += 1
            elif distance >= 0.045:
                near += 1
        worst = max(worst, near / max(1, near + far))
    return worst


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out", help="folder for the pictures (default: the folder the video is in)")
    ap.add_argument("--frames", type=int, default=110, help="pictures for computers (default 110)")
    ap.add_argument("--small-frames", type=int, default=60, help="pictures for phones (default 60)")
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--quality", type=int, default=66)
    ap.add_argument("--focus", type=float, default=0.5, help="what phones keep in view: 0 is the left edge, 1 is the right edge")
    ap.add_argument("--start", type=float, default=0, help="skip this many seconds at the start")
    ap.add_argument("--end", type=float, help="stop at this second")
    ap.add_argument("--cut", action="store_true", help="make a solid background see-through (green screen works best)")
    ap.add_argument("--cut-strength", type=float, default=0.16)
    args = ap.parse_args()

    ffmpeg, video = find_ffmpeg(), Path(args.video)
    if not video.exists():
        sys.exit(f"I can't find {video}.")
    info = subprocess.run([ffmpeg, "-i", str(video)], capture_output=True).stderr.decode("utf-8", "replace")
    clock = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info)
    size = re.search(r"Video:.*? (\d{2,5})x(\d{2,5})", info)
    if not clock or not size:
        sys.exit("That file doesn't look like a video.")
    length = int(clock[1]) * 3600 + int(clock[2]) * 60 + float(clock[3])
    begin, end = args.start, min(args.end or length, length)
    seconds = end - begin
    if seconds <= 0:
        sys.exit("The end has to come after the start.")
    w, h = int(size[1]), int(size[2])
    out = Path(args.out) if args.out else video.parent

    corner = run([ffmpeg, "-v", "error", "-ss", str(begin), "-i", str(video), "-vf", "crop=iw/16:ih/16:0:0,scale=1:1,format=rgb24",
                  "-frames:v", "1", "-f", "rawvideo", "-"]).stdout
    background = "#%02x%02x%02x" % tuple(corner[:3])

    red, green, blue = corner[:3]
    # Take the green or blue tint off the edges as well.
    spill = ",despill=type=green" if green > max(red, blue) + 40 else ",despill=type=blue" if blue > max(red, green) + 40 else ""
    key = f",colorkey=0x{background[1:]}:{args.cut_strength}:0.06{spill},format=yuva420p" if args.cut else ""
    # Phones hold the screen upright, so keep a 3:4 slice around the part that matters. A cut-out keeps its full width.
    slice_w = f"min(iw\\,ih*3/4)"
    crop = "" if args.cut or w <= h else f"crop={slice_w}:ih:(iw-{slice_w})*{min(1, max(0, args.focus))}:0,"
    report = {}
    for name, count, scale in (("large", args.frames, f"scale='min({args.width},iw)':-2"), ("small", args.small_frames, "scale=-2:'min(1080,ih)'" if not args.cut else "scale=1000:-2")):
        folder = out / name
        if folder.exists():
            for old in folder.glob("[0-9][0-9][0-9].webp"):
                old.unlink()
        folder.mkdir(parents=True, exist_ok=True)
        picture = (crop if name == "small" else "") + scale + ":flags=lanczos" + key
        run([ffmpeg, "-v", "error", "-y", "-ss", str(begin), "-t", str(seconds), "-i", str(video),
             "-vf", f"fps={count / seconds:.6f},{picture}", "-frames:v", str(count), "-c:v", "libwebp", "-quality", str(args.quality), "-compression_level", "5",
             "-start_number", "1", str(folder / "%03d.webp")])
        made = sorted(folder.glob("[0-9][0-9][0-9].webp"))
        if not made:
            sys.exit("No pictures came out. Is the video very short?")
        first = subprocess.run([ffmpeg, "-i", str(made[0])], capture_output=True).stderr.decode("utf-8", "replace")
        dims = re.search(r"Video:.*? (\d{2,5})x(\d{2,5})", first)
        report[name] = {"pictures": len(made), "size": f"{dims[1]}x{dims[2]}" if dims else "?", "mb": round(sum(f.stat().st_size for f in made) / 1e6, 1)}

    lw, lh = report["large"]["size"].split("x")
    place = out.as_posix()
    print(json.dumps(report, indent=1))
    print("Background color in the corner:", background)
    print("\nPut this in index.html:")
    print(f'<div class="media{" fits" if args.cut else ""}" data-film="{place}/large" data-film-small="{place}/small" '
          f'data-frames="{report["large"]["pictures"]}" data-frames-small="{report["small"]["pictures"]}" data-play=".04 .92">')
    print(f'  <img src="{place}/large/001.webp" width="{lw}" height="{lh}" alt="what the film shows, start to finish">\n</div>')
    if args.cut and too_close(ffmpeg, video, begin, seconds, corner[:3]) > 0.35:
        print("\nThis cut-out will have holes in it: too much of the product is close to the background color."
              f"\nRun it again without --cut and set the section background to {background}, or remake the film on a solid bright green background.")
    if report["large"]["mb"] > 9:
        print(f'\nHeads up: {report["large"]["mb"]} MB is heavy. Try --frames 80 or --quality 55.')


if __name__ == "__main__":
    main()
