#!/usr/bin/env python3
"""Puts a short ad together: joins the shots, adds the name and the button as real lettering,
mixes the voice, music and sound, and checks the result.

Runs on Higgsfield's own computer (through sandbox_exec), or on their own computer with the tools the school's video skill sets up.

  python3 make_ad.py build ad.json                  makes ad.mp4 and check.jpg, and prints a report
  python3 make_ad.py sheet shot1.mp4 shot2.mp4      8 frames of each clip on one picture (sheet.jpg)
  python3 make_ad.py compare photo.jpg a.png b.png  the real photo beside the new pictures (compare.jpg)
  python3 make_ad.py listen music.mp3               the length and the loud moments of a sound file
  python3 make_ad.py takes ad.json                  finds each reading of the line in one long recording

What goes in ad.json is in references/finish.md. Files can be names or https links.
"""
import hashlib, json, math, os, re, shutil, subprocess, sys, tempfile, urllib.request
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

SIZES = {"tall": (1080, 1920), "wide": (1920, 1080), "feed": (1080, 1350)}
# Phone apps cover the top, the bottom and the edges of a tall video with their own buttons and captions.
SAFE = {"tall": (.065, .145, .86, .645), "wide": (.05, .08, .95, .90), "feed": (.06, .08, .94, .86)}  # left, top, right, bottom
GOOGLE = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONTS = {"serif": ("instrumentserif/InstrumentSerif-Regular.ttf", None), "poster": ("anton/Anton-Regular.ttf", None),
         "sans": ("geist/Geist%5Bwght%5D.ttf", 800), "calm": ("geist/Geist%5Bwght%5D.ttf", 600), "serif2": ("playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf", 400),
         "chinese": ("notosanssc/NotoSansSC%5Bwght%5D.ttf", 700), "korean": ("notosanskr/NotoSansKR%5Bwght%5D.ttf", 700), "caption": ("montserrat/Montserrat%5Bwght%5D.ttf", 700)}
LOOKS = {  # how the name and the button are set. Tested on finished ads, so change the color and leave the rest.
    "morning":   dict(font="serif", track=-.03, lead=.90, caps=False, lockup=False, ink="#FFFFFF", button="#FFC341", shade=(20, 10, 4), dark="#2E1B0F"),
    "oldschool": dict(font="poster", track=-.004, lead=1.06, caps=True, lockup=True, ink="#FFF6E6", button="#D9382B", shade=(15, 8, 4), dark="#1E120B"),
    "night":     dict(font="sans", track=-.055, lead=.96, caps=False, lockup=False, ink="#FFFFFF", button="#7CC4F2", shade=(0, 0, 0), dark="#0E1116"),
    "studio":    dict(font="calm", track=-.045, lead=1.00, caps=False, lockup=False, ink="#FFFFFF", button="#FFFFFF", shade=(0, 0, 0), dark="#14161A"),
}


def ffmpeg(known=[]):
    """The video tool. It's already on Higgsfield's computer. On theirs, it's in the folder the school's video skill made."""
    if not known:
        found = shutil.which("ffmpeg")
        if not found:
            try: import imageio_ffmpeg; found = imageio_ffmpeg.get_ffmpeg_exe()
            except Exception: raise SystemExit("There's no video tool on this computer yet. Read \"No Higgsfield?\" in references/finish.md.")
        known.append(found)
    return known[0]


def run(*cmd, folder=None):
    r = subprocess.run([ffmpeg() if cmd[0] == "ffmpeg" else cmd[0], *cmd[1:]], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=folder)
    if r.returncode:
        raise SystemExit(f"{cmd[0]} stopped: {(r.stderr or r.stdout).strip()[-700:]}")
    return r.stdout


def measure(*args):  # ffmpeg writes its measurements to the error stream
    return subprocess.run([ffmpeg(), "-hide_banner", "-nostats", *args, "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr


def fetch(url, out):
    """Downloads a file once. Python on some Macs doesn't trust any website, so curl gets a try, too."""
    part = out + ".part"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=90) as r, open(part, "wb") as f: shutil.copyfileobj(r, f)
    except Exception as e:
        if not shutil.which("curl") or subprocess.run(["curl", "-fsSL", "--max-time", "90", "-A", "Mozilla/5.0", "-o", part, url], capture_output=True).returncode: raise e
    os.replace(part, out)


def get(path):
    """A file name, or an https link that gets downloaded once."""
    if not str(path).startswith("http"):
        if not os.path.exists(path):
            raise SystemExit(f"I can't find {path}. Check the name, or use its https link.")
        return path
    name = hashlib.md5(path.split("?")[0].encode()).hexdigest()[:6] + "_" + re.sub(r"[^\w.-]", "_", path.split("?")[0].split("/")[-1])[-70:]
    if not os.path.exists(name):
        try: fetch(path, name)
        except Exception as e: raise SystemExit(f"This link didn't work: {path}\n{e}. Get a fresh link for that file and try again.")
    return name


def info(path):
    """Length, size the right way up, frame rate, sound, and if it's an extra-bright phone video (HDR)."""
    if shutil.which("ffprobe"):
        d = json.loads(run("ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate,color_transfer:stream_side_data=rotation", "-of", "json", path))
        v = next((s for s in d.get("streams", []) if s["codec_type"] == "video"), None); w, h, fps, hdr = 0, 0, 24, ""
        if v:
            w, h = v["width"], v["height"]; hdr = BRIGHT.get(v.get("color_transfer"), "")
            if any(abs(x.get("rotation", 0)) in (90, 270) for x in v.get("side_data_list", [])): w, h = h, w
            a, b = map(int, v["r_frame_rate"].split("/")); fps = a / max(b, 1)
        return dict(seconds=float(d["format"].get("duration", 0)), w=w, h=h, fps=fps, sound=any(s["codec_type"] == "audio" for s in d.get("streams", [])), hdr=hdr)
    text = subprocess.run([ffmpeg(), "-hide_banner", "-i", path], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr  # the small tool kit has no ffprobe, so read what ffmpeg says about the file
    size = re.search(r"Video:.*?[ ,](\d{2,5})x(\d{2,5})[ ,\[]", text); length = re.search(r"Duration: (\d+):(\d+):([\d.]+)", text); fps = re.search(r"([\d.]+) fps", text); turn = re.search(r"rotation of (-?[\d.]+) degrees", text)
    w, h = (int(size[1]), int(size[2])) if size else (0, 0)
    if turn and round(abs(float(turn[1]))) % 180 == 90: w, h = h, w
    return dict(seconds=int(length[1]) * 3600 + int(length[2]) * 60 + float(length[3]) if length else 0.0, w=w, h=h, fps=float(fps[1]) if fps else 24, sound=bool(re.search(r"Stream #\S+.*?: Audio: (?!none)", text)), hdr=next((k for n, k in BRIGHT.items() if n in text), ""))


BRIGHT = {"arib-std-b67": "hlg", "smpte2084": "pq"}


def normal(path, start, seconds, hdr, out):
    """New phones film extra bright (HDR), and that comes out gray in a normal video. This turns it into normal color."""
    import numpy as np
    n = 33; g = np.linspace(0, 1, n); b, gr, r = np.meshgrid(g, g, g, indexing="ij"); v = np.stack([r, gr, b], -1).reshape(-1, 3)
    if hdr == "hlg":
        scene = np.where(v <= .5, v ** 2 / 3, (np.exp((v - .55991073) / .17883277) + .28466892) / 12); bright = scene * np.maximum(scene @ np.array([.2627, .6780, .0593]), 1e-6)[:, None] ** .2 * 1000
    else:
        q = v ** (1 / 78.84375); bright = (np.maximum(q - .8359375, 0) / (18.8515625 - 18.6875 * q)) ** (1 / .1593017578) * 10000
    x = np.maximum(bright / 203 @ np.array([[1.6605, -.5876, -.0728], [-.1246, 1.1329, -.0083], [-.0182, -.1006, 1.1187]]).T, 0); peak = np.maximum(x.max(-1, keepdims=True), 1e-6)
    x = np.clip(x / peak * np.where(peak > .72, .72 + .28 * (1 - np.exp(-(peak - .72) / .28 * .8)), peak), 0, 1); x = np.clip(np.where(x < .0031308, 12.92 * x, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055), 0, 1)
    folder = os.path.dirname(os.path.abspath(out)); open(os.path.join(folder, "normal.cube"), "w").write(f"LUT_3D_SIZE {n}\n" + "\n".join("%.5f %.5f %.5f" % tuple(t) for t in x) + "\n")
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-t", f"{seconds:.3f}", "-i", os.path.abspath(path), "-vf", "scale=in_color_matrix=bt2020:in_range=limited:out_range=full,format=gbrp10le,lut3d=file=normal.cube:interp=tetrahedral,scale=out_color_matrix=bt709:out_range=limited,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-c:a", "aac", "-b:a", "192k", os.path.abspath(out), folder=folder)  # only the name of the table, because a folder like O'Brien breaks the filter
    return out


def font(kind, size, failed=set()):
    """The fonts come with this skill. Higgsfield's computer downloads them once, and so does anybody who needs Chinese or Korean."""
    path, weight = FONTS[kind]; name = os.path.basename(path).replace("%5B", "_").replace("%5D", ""); saved = os.path.join(tempfile.gettempdir(), name)
    for place in (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts", name), saved):
        try: f = ImageFont.truetype(place, size); break
        except OSError: pass
    else:
        try:
            if kind in failed: raise OSError
            fetch(GOOGLE + path, saved); f = ImageFont.truetype(saved, size)
        except Exception:
            if kind not in failed: failed.add(kind); print("LOOK  The right font didn't download, so the lettering is a plain one. Run it again when the internet's better.")
            for plain in ("DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf"):  # Higgsfield's computer, Windows, a Mac
                try: return ImageFont.truetype(plain, size)
                except OSError: pass
            return ImageFont.load_default(size)
    if weight:
        f.set_variation_by_axes([weight])
    return f


def missing(text, kind):
    """Letters a font can't draw. They'd show up as empty boxes."""
    f = font(kind, 60); shape = lambda c: (f.getmask(c).size, bytes(f.getmask(c))); empty = shape("\uffff")
    return [c for c in dict.fromkeys(text) if not c.isspace() and shape(c) == empty]


def fitting(kind, text):
    """The look's own font, or a close one when it can't draw every letter, like the ở in phở."""
    for k in (kind, "serif2" if kind == "serif" else "calm", "calm", "chinese", "korean"):
        if not missing(text, k): return k
    print("LOOK  I can't draw these letters: " + " ".join(missing(text, "calm")) + ". Write them in English letters, or show their real sign in the last shot."); return kind


def rgb(c):
    c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def light(c):  # how bright a color is to the eye, 0 to 1
    f = lambda v: v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    r, g, b = (f(v / 255) for v in c); return .2126 * r + .7152 * g + .0722 * b


def contrast(a, b):
    a, b = sorted((light(a), light(b)), reverse=True); return (a + .05) / (b + .05)


def width(text, f, track):
    return f.getlength(text) + track * f.size * max(len(text) - 1, 0)


def write(draw, x, y, text, f, track, color):
    """Letter by letter, so the spacing can be tighter than the font's own."""
    for i, ch in enumerate(text):
        draw.text((x + f.getlength(text[:i + 1]) - f.getlength(ch) + i * track * f.size, y), ch, font=f, fill=color)


def splits(words, most=3):
    if len(words) == 1 or most == 1:
        return [[" ".join(words)]]
    out = [[" ".join(words)]]
    for i in range(1, len(words)):
        out += [[" ".join(words[:i])] + rest for rest in splits(words[i:], most - 1)]
    return out


def lettering(name, button, look, shape, side="left", color=None, flip=False, under="", big=1.0):
    """Two see-through pictures the size of the video, one with the name and one with the button, plus where they sit."""
    W, H = SIZES[shape]; L = LOOKS[look]; l, t, r, b = SAFE[shape]
    big = min(max(float(big), .5), 1.15)
    box_w = int(W * big * (.74 if shape == "tall" else .36 if shape == "wide" else .70))
    box_h = int(H * big * (.27 if shape == "tall" else .36 if shape == "wide" else .30))
    name, button = name.strip().replace("'", "’"), button.strip().replace("'", "’")
    text = name.upper() if L["caps"] else name; face = fitting(L["font"], text); small = fitting("calm", button)
    white = color or L["button"]; white = L["dark"] if flip and rgb(white) == (255, 255, 255) else white
    best = None
    for lines in splits(text.split()):
        probe = font(face, 200)
        if L["lockup"] and len(lines) > 1:  # poster style: every line as wide as the others
            sizes = [200 * box_w / max(width(x, probe, L["track"]), 1) for x in lines]
            sizes = [min(s, min(sizes) * 1.9) for s in sizes]
            k = min(1, box_h / sum(s * L["lead"] for s in sizes)); sizes = [s * k for s in sizes]
        else:
            s = min(200 * box_w / max(width(x, probe, L["track"]) for x in lines), box_h / (len(lines) * L["lead"]), H * big * (.115 if shape != "wide" else .18))
            sizes = [s] * len(lines)
        score = min(sizes) * (1 + .12 * (len(lines) == 2))
        if len(lines) > 1 and re.search(r"[’']s$", lines[0], re.I) and " " not in lines[0]: score *= 1.35  # "Lou's" gets its own line, so "Barber Shop" stays together
        if best is None or score > best[0]:
            best = (score, lines, [max(int(x), 20) for x in sizes])
    _, lines, sizes = best
    fonts = [font(face, s) for s in sizes]
    bh = int(min(W, H) * .104 * (1 + big) / 2); bf = font(small, int(bh * .48)); bw = int(width(button, bf, -.03) + bh * 1.0)
    if bw > box_w * 1.12:
        bf = font(small, int(bf.size * box_w * 1.12 / bw)); bw = int(width(button, bf, -.03) + bh * .9)
    under = (under or "").strip().replace("'", "’"); uf = font(fitting("calm", under), int(bh * .40)) if under else None
    if under and width(under, uf, -.01) > box_w * 1.12: uf = font(fitting("calm", under), int(uf.size * box_w * 1.12 / width(under, uf, -.01)))
    high = sum(s * L["lead"] for s in sizes); gap = bh * .5; low = int(bh * .30 + uf.size * 1.25) if under else 0; total = high + gap + bh + low
    x0 = int(W * l); y0 = int(H * t + (H * .02 if shape != "wide" else (H * (b - t) - total) / 2))
    if side == "right":
        x0 = int(W * r - max(max(width(a, f, L["track"]) for a, f in zip(lines, fonts)), bw, width(under, uf, -.01) if under else 0))
    words, btn = Image.new("RGBA", (W, H)), Image.new("RGBA", (W, H))
    d, y = ImageDraw.Draw(words), y0
    for a, f in zip(lines, fonts):
        up, down = f.getmetrics(); write(d, x0 - f.getbbox(a[0])[0], y + (f.size * L["lead"] - (up + down)) / 2, a, f, L["track"], rgb(L["dark"] if flip else L["ink"]) + (255,)); y += f.size * L["lead"]
    by = int(y0 + high + gap); fill = rgb(white); ink = (16, 20, 26) if contrast(fill, (16, 20, 26)) >= contrast(fill, (255, 255, 255)) else (255, 255, 255)
    d = ImageDraw.Draw(btn); d.rounded_rectangle((x0, by, x0 + bw, by + bh), bh // 2, fill=fill + (255,))
    up, down = bf.getmetrics(); write(d, x0 + (bw - width(button, bf, -.03)) / 2, by + (bh - (up + down)) / 2, button, bf, -.03, ink + (255,))
    def lift(img, soft, drop, strength):  # a soft shadow, so it reads on any picture
        a = img.getchannel("A"); s = Image.new("RGBA", (W, H), L["shade"] + (0,)); s.putalpha(a.filter(ImageFilter.GaussianBlur(soft)).point(lambda v: min(255, int(v * strength))))
        base = Image.new("RGBA", (W, H)); base.alpha_composite(s, (0, drop)); base.alpha_composite(img); return base
    wide = max(max(width(a, f, L["track"]) for a, f in zip(lines, fonts)), bw, width(under, uf, -.01) if under else 0)
    words, btn = lift(words, 20, 6, 0 if flip else .55), lift(btn, 26, 18, .2 if flip else .45); small_box = None
    if under:  # small letters need a tighter, darker shadow than big ones
        line = Image.new("RGBA", (W, H)); uy = by + bh + int(bh * .30); write(ImageDraw.Draw(line), x0 + 2, uy, under, uf, -.01, rgb(L["dark"] if flip else L["ink"]) + (255,))
        small_box = (x0, uy, int(x0 + width(under, uf, -.01)), uy + int(uf.size * 1.25))
        for soft, strong in ((uf.size * .55, 1.5), (uf.size * .16, 1.1)) if not flip else (): btn.alpha_composite(lift(line, soft, 1, strong))
        btn.alpha_composite(line)
    return words, btn, (x0, y0, int(x0 + wide), by + bh + low), small_box


def shade(shape, side, color, strength):
    """A soft dark fade behind the lettering."""
    W, H = SIZES[shape]; n = H if shape != "wide" else W; reach = {"tall": .62, "feed": .66, "wide": .60}[shape]
    line = [int(255 * strength * max(0, 1 - i / (n * reach)) ** 1.15) for i in range(n)]
    if side == "right" and shape == "wide": line.reverse()
    strip = Image.new("L", (1, n) if shape != "wide" else (n, 1)); strip.putdata(line)
    img = Image.new("RGBA", (W, H), color + (0,)); img.putalpha(strip.resize((W, H))); return img


def loudness(path):
    t = measure("-i", path, "-af", "loudnorm=print_format=json")
    try: return json.loads(t[t.rindex("{"):t.rindex("}") + 1])
    except ValueError: return {"input_i": "-inf"}


def level(src, out, target, extra=""):
    """Brings a sound file to an even loudness, measured first so it doesn't pump."""
    m = loudness(src)
    if "inf" in m["input_i"] or float(m["input_i"]) < -65:
        run("ffmpeg", "-v", "error", "-y", "-i", src, "-ar", "48000", "-ac", "2", out); return
    f = f"loudnorm=I={target}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    run("ffmpeg", "-v", "error", "-y", "-i", src, "-af", (extra + "," if extra else "") + f, "-ar", "48000", "-ac", "2", out)


def frame(path, at, box=None):
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as t: pass
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{max(at, 0):.3f}", "-i", path, "-frames:v", "1", t.name)
    img = Image.open(t.name).convert("RGB"); img.load(); os.unlink(t.name)
    if box: img.thumbnail(box)
    return img


def label(img, text):
    f = font("calm", max(15, img.width // 16)); d = ImageDraw.Draw(img, "RGBA"); w = f.getlength(text)
    d.rectangle((0, 0, w + 16, f.size + 12), fill=(0, 0, 0, 170)); d.text((8, 4), text, font=f, fill="white"); return img


def save(img, out, most=480_000):
    q = 88
    while True:
        img.save(out, quality=q)
        if os.path.getsize(out) <= most or q <= 40: return
        q -= 8


def levels(path):
    """How loud it is, every 0.02 seconds."""
    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", get(path), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout
    a = memoryview(raw[:len(raw) // 2 * 2]).cast("h"); step = 160
    return [10 * math.log10(sum(v * v for v in a[i:i + step]) / step / 1.07e9 + 1e-9) for i in range(0, len(a) - step, step)]


def listen(path):
    db = levels(path); jump = [db[i] - sum(db[max(0, i - 8):i]) / max(1, min(8, i)) if i > 2 else 0 for i in range(len(db))]; picks = []
    for i in sorted(range(len(db)), key=lambda i: -jump[i]):
        if db[i] > -42 and all(abs(i - j) > 20 for j in picks): picks.append(i)
        if len(picks) == 8: break
    loud = [i for i, v in enumerate(db) if v > -45]
    return dict(seconds=round(len(db) * .02, 2), starts=round(loud[0] * .02, 2) if loud else 0, fades=round(loud[-1] * .02, 2) if loud else 0, moments=[(round(i * .02, 2), round(jump[i])) for i in sorted(picks)])


def readings(words, script):
    """Finds every time they read the line in one long recording, by following along in the script."""
    from difflib import SequenceMatcher
    said, want = [plain(w[0]) for w in words], [plain(x) for x in script.split()]; most = min(7, len(want)); out, far = [], 99
    same = lambda a, b: a == b or SequenceMatcher(None, a, b).ratio() > .72
    again = want + want  # after the last word, the next reading starts over
    score = lambda i, p: sum(same(said[i + k], again[p + k]) for k in range(min(most, len(said) - i))) / most
    for i in range(len(said)):
        where = max(range(len(want)), key=lambda p: (score(i, p), -p))  # the spot in the line these next words fit best
        if where <= 1 and same(said[i], want[where]) and score(i, where) > .4 and far >= min(2, len(want) - 1): out.append([i, len(said)]); far = 0
        elif out: far += 1
    for a, b in zip(out, out[1:]): a[1] = b[0]
    done = []
    for a, b in out:  # leave out the "okay, one more" after a reading
        last = max((m.b + m.size for m in SequenceMatcher(None, want, said[a:b], autojunk=False).get_matching_blocks() if m.size), default=b - a); done.append(words[a:a + last])
    return done


def edges(reads, db):
    """Where to cut each reading: in the quiet before its first word, and in the quiet after its last one."""
    order = sorted(db); line = (order[len(db) // 10] + order[len(db) * 19 // 20]) / 2; runs, now = [], None
    for i, v in enumerate(db + [line]):
        if v < line and i < len(db): now = i if now is None else now
        elif now is not None:
            if i - now >= 18: runs.append((now * .02, i * .02))
            now = None
    out = []
    for n, r in enumerate(reads):
        low = reads[n - 1][-1][1] + .1 if n else 0; second = r[1][1] if len(r) > 1 else r[0][2]; last = r[-1][1] + .1; after = reads[n + 1][0][2] if n + 1 < len(reads) else len(db) * .02
        before = [b for a, b in runs if a >= low - .3 and b <= second + .1]; behind = [a for a, b in runs if last <= a <= after]
        out.append((round(max(0, before[-1] - .12 if before else r[0][1] - .2), 2), round(min(behind[0] + .35, len(db) * .02) if behind else r[-1][2] + .3, 2)))  # soft endings, like the y in availability, need the extra
    return out


def sentences(reading, script):
    """The second each sentence of one reading starts, for cutting a shorter version."""
    from difflib import SequenceMatcher
    want = script.split(); first = [0] + [i + 1 for i, w in enumerate(want[:-1]) if re.search(r"[.?!]$", w)]; when = {}
    for m in SequenceMatcher(None, [plain(w) for w in want], [plain(w[0]) for w in reading], autojunk=False).get_matching_blocks():
        for k in range(m.size): when[m.a + k] = reading[m.b + k][1]
    return [(round(max(0, when[i] - .15), 2), " ".join(want[i:i + 3]), i) for i in first if i in when]


def ending(script):
    """The first word of the part that waits for the button. A short question right before it comes along, like "Have a date in mind? Check availability." """
    want = script.split(); first = [0] + [i + 1 for i, w in enumerate(want[:-1]) if re.search(r"[.?!]$", w)]; c = first[-1]
    return first[-2] if len(first) > 2 and want[c - 1].endswith("?") and c - first[-2] <= 7 else c


def takes(path):
    """Each reading, split at the long silences. Only for when nothing can listen to the words."""
    db = levels(path); order = sorted(db); quiet, loud = order[len(db) // 10], order[len(db) * 19 // 20]; line = (quiet + loud) / 2; out = []
    for i, v in enumerate(db):
        if v < line: continue
        if out and i - out[-1][1] < 55: out[-1][1] = i
        else: out.append([i, i])
    return [(max(0, round(a * .02 - .15, 2)), round(b * .02 + .25, 2)) for a, b in out if b - a > 8]


def noises(path, spans):
    """A truck or a fan under a reading. Between words it should get a lot quieter, so two seconds that never do have something else in them."""
    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", get(path), "-af", "lowpass=f=3500", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout
    a = memoryview(raw[:len(raw) // 2 * 2]).cast("h"); step = 160; db = [10 * math.log10(sum(v * v for v in a[i:i + step]) / step / 1.07e9 + 1e-9) for i in range(0, len(a) - step, step)]; out = []
    talk = sorted(db)[int(len(db) * .95)] if db else 0  # how loud the talking is
    for f, t in spans:
        loud = [k for k in range(int(f / .02), int(t / .02) - 90, 5) if min(db[k:k + 90], default=-90) > talk - 18]
        out.append((round(loud[0] * .02, 1), round(loud[-1] * .02 + 1.8, 1)) if loud else None)
    return out


def timed_words(voice, script):
    """Every word of the voice with its time. The spelling comes from the script when there is one."""
    from faster_whisper import WhisperModel
    from difflib import SequenceMatcher
    import numpy
    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", voice, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    sound = numpy.frombuffer(raw, dtype=numpy.int16).astype("float32") / 32768
    near = os.path.join(os.path.expanduser("~"), "teng-video-tools", "models", "base.en")  # where the school's video skill puts it
    ears = WhisperModel(near if os.path.exists(os.path.join(near, "model.bin")) else "base.en", device="cpu", compute_type="int8"); hear = lambda **k: [w for s in ears.transcribe(sound, word_timestamps=True, condition_on_previous_text=False, temperature=0, compression_ratio_threshold=None, log_prob_threshold=None, **k)[0] for w in s.words]
    try: heard = hear(vad_filter=True) or hear()  # skip the silences first, or it can miss the start of a reading. And no second guesses: the same line three times in a row looks like a mistake to it
    except Exception: heard = hear()
    words = [[w.word.strip(), float(w.start), float(w.end)] for w in heard]; db = levels(voice); order = sorted(db) or [0]; line = (order[len(order) // 10] + order[len(order) * 19 // 20]) / 2
    for w in words:  # a word after a silence can claim the whole silence, so start it where the sound starts
        if w[2] - w[1] < .7: continue
        k, first = min(int(w[2] / .02), len(db)) - 1, int(w[1] / .02)
        while k > first and db[k] < line: k -= 1
        hush = 0
        while k > first and hush < 10: hush = hush + 1 if db[k] < line else 0; k -= 1
        if hush >= 10: w[1] = (k + 11) * .02 - .06
    if script and words:
        want = script.split(); key = plain; times = [None] * len(want)
        for what, a, b, c, d in SequenceMatcher(None, [key(w) for w in want], [key(w[0]) for w in words], autojunk=False).get_opcodes():
            if what == "equal" or (what == "replace" and b - a == d - c): times[a:b] = [w[1:] for w in words[c:d]]  # it can hear "Lose" when you say "Lou's". The time is still right
            elif what == "replace": first, each = words[c][1], (words[d - 1][2] - words[c][1]) / (b - a); times[a:b] = [[first + each * k, first + each * (k + 1)] for k in range(b - a)]
        for i, t in enumerate(times):
            if t is None:
                a = next((times[j][1] for j in range(i - 1, -1, -1) if times[j]), 0); b = next((times[j][0] for j in range(i + 1, len(times)) if times[j]), a + .4); times[i] = [a, max(b, a + .1)]
        words = [[w, *t] for w, t in zip(want, times)]
    return words


plain = lambda x: re.sub(r"(’s|'s)$|[^\w]", "", x.lower())


def breath(voice, words, k, need, head=None):
    """Moves the last sentence later, onto the last shot. Some of the wait goes at the start, the rest into the pause before that sentence."""
    if not k: return (need if head is None else head), 0, ""
    ends = lambda i: bool(re.search(r"[.?!]$", words[i][0])); c = k
    while c > 0 and not ends(c - 1): c -= 1
    d = c - 1
    while d > 0 and not ends(d - 1): d -= 1
    if c > 0 and d > 0 and words[c - 1][0].endswith("?") and c - d <= 7: c = d  # "Have a date in mind? Check availability." stays together
    db = levels(voice); a, b = int(words[c - 1][1] / .02) + 4, int(words[c][1] / .02) + 3
    if c == 0 or b - a < 4 or b >= len(db): return (need if head is None else head), 0, ""
    i = min(range(a, b), key=lambda i: sum(db[max(0, i - 1):i + 2])); first = min(need * .4, .8); wait = min(need - first, 2.5); first = need - wait
    if head is not None: first, wait = head, need - head
    if db[i] > max(db) - 18 or wait < .35: return (need if head is None else head), 0, ""  # no real gap between the two, so just start later
    at = i * .02; out = voice + ".new.wav"
    run("ffmpeg", "-v", "error", "-y", "-i", voice, "-filter_complex", f"[0:a]asplit[a][b];[a]atrim=0:{at:.3f},afade=t=out:st={max(at - .05, 0):.3f}:d=0.05,apad=pad_dur={wait:.3f}[x];[b]atrim={at:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.03[y];[x][y]concat=n=2:v=0:a=1[o]", "-map", "[o]", "-ar", "48000", "-ac", "2", out); os.replace(out, voice)
    for w in words[c:]: w[1] += wait; w[2] += wait
    return first, wait, " ".join(w[0] for w in words[c:c + 4]) + ("…" if len(words) > c + 4 else "")


def caption_lines(words, name, until, cuts=()):
    """Short captions. The name of the business never gets split over two of them."""
    own = {plain(x) for x in name.split()}; units = []
    for w, a, b in words:
        if units and plain(w) in own and plain(units[-1][0].split()[-1]) in own and not re.search(r"[.?!,]$", units[-1][0]): units[-1] = [units[-1][0] + " " + w, units[-1][1], b]
        else: units.append([w, a, b])
    lines, now = [], []
    for u in units:
        if now and len(" ".join(x[0] for x in now + [u])) > 24: lines.append(now); now = []
        now.append(u)
        if re.search(r"[.?!,]$", u[0]): lines.append(now); now = []
    if now: lines.append(now)
    say = lambda l: " ".join(x[0] for x in l)
    for a, b in zip(lines, lines[1:]):  # one word alone on the screen looks like a mistake, so the word before it comes along
        if len(b) == 1 and len(a) > 1 and not re.search(r"[.?!,]$", a[-1][0]) and len(say(a[:-1])) >= 8 and len(say([a[-1], b[0]])) <= 24: b.insert(0, a.pop())
    out = []
    for n, a in enumerate(lines):  # one at a time: each one stays until the next, and never on top of it
        begin, end = a[0][1], a[-1][2]; after = lines[n + 1][0][1] if n + 1 < len(lines) else until
        end = after if 0 <= after - end < 1 else end + .35
        end = min([c for c in cuts if a[-1][2] + .25 <= c < end] + [end])  # once it's been said, it doesn't hang over into the next shot
        if begin < until - .2: out.append((begin, max(min(end, after, until), begin + .1), " ".join(x[0] for x in a)))
    return out


def quiet_words(script, button, until, start=.3):
    """No voice? Then the line goes on screen, spread out until the name shows up. The button says its own words, so those stay out."""
    words = script.split(); b = [plain(x) for x in button.split()]
    if len(words) > len(b) and [plain(w) for w in words[-len(b):]] == b: words = words[:-len(b)]
    size = [max(len(plain(w)), 3) + (4 if re.search(r"[.?!]$", w) else 2 if w.endswith(",") else 0) for w in words]; each = (until - .15 - start) / max(sum(size), 1); out, t = [], start
    for w, n in zip(words, size): out.append([w, t, t + n * each]); t += n * each
    return out


def caption(text, W, size, x0, x1):
    """One caption on a see-through strip. White letters with a soft dark edge, on two lines when it's long. Gives back the strip, and how far its last line is from the top."""
    f = font(fitting("caption", text), size); words = text.split(); lines = [text]
    if f.getlength(text) > x1 - x0 and len(words) > 1: k = min(range(1, len(words)), key=lambda k: abs(f.getlength(" ".join(words[:k])) - f.getlength(" ".join(words[k:])))); lines = [" ".join(words[:k]), " ".join(words[k:])]
    step = int(size * 1.22); pad = size; top = pad + step * len(lines); ink = Image.new("L", (W, top + pad)); d = ImageDraw.Draw(ink); edge = Image.new("L", ink.size); e = ImageDraw.Draw(edge)
    for i, line in enumerate(lines):
        x = (x0 + x1) / 2 - f.getlength(line) / 2; y = pad + step * i; d.text((x, y), line, font=f, fill=255); e.text((x, y + 2), line, font=f, fill=255, stroke_width=max(2, size // 20), stroke_fill=255)
    strip = Image.new("RGBA", ink.size, (0, 0, 0, 0)); soft = Image.new("RGBA", ink.size, (0, 0, 0, 0)); soft.putalpha(edge.filter(ImageFilter.GaussianBlur(size * .16)).point(lambda v: int(v * .72))); strip.alpha_composite(soft)
    thin = Image.new("RGBA", ink.size, (0, 0, 0, 0)); thin.putalpha(edge.filter(ImageFilter.GaussianBlur(1)).point(lambda v: int(v * .55))); strip.alpha_composite(thin)
    white = Image.new("RGBA", ink.size, (255, 255, 255, 0)); white.putalpha(ink); strip.alpha_composite(white); return strip, top


def moving(photo, out, W, H, seconds, move, focus, fps=24):
    """Turns a still photo into a shot, with one slow camera move: closer, back, left, right or still."""
    im = ImageOps.exif_transpose(Image.open(photo)).convert("RGB"); room = 1.12; k = max(W * room / im.width, H * room / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); n = round(seconds * fps); cx = W * room / 2 + (im.width - W * room) * focus; cy = im.height / 2
    p = subprocess.Popen([ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / max(n - 1, 1); z = {"closer": 1.10 - .10 * t, "back": 1.0 + .10 * t}.get(move, 1.0); x = cx + W * .05 * {"right": 2 * t - 1, "left": 1 - 2 * t}.get(move, 0)
        p.stdin.write(im.resize((W, H), Image.BICUBIC, box=(x - W * z / 2, cy - H * z / 2, x + W * z / 2, cy + H * z / 2)).tobytes())
    p.stdin.close()
    if p.wait(): raise SystemExit(f"I couldn't turn {photo} into a shot.")
    return out


def walled(path, out, start, seconds, line):
    """Turns everything above a line into plain wall, made from the strip right under it. For a thumb, a lamp or a light switch up where the name goes.
    The strip comes from seven moments of the shot, so somebody walking by doesn't end up in it. Gives back the seconds where something reaches the line."""
    i = info(path); w, h = int(i["w"]), int(i["h"]); y = round(h * min(max(line, .02), .7)); soft = max(6, h // 40); tall = y + soft; times = [seconds * (k + .5) / 7 for k in range(7)]
    strips = [frame(path, start + t).convert("RGB").resize((w, h)).crop((0, tall, w, tall + max(4, h // 90))).resize((w, 1), Image.BOX) for t in times]; rows = [[j.getpixel((x, 0)) for x in range(w)] for j in strips]
    calm = [tuple(sorted(r[x][c] for r in rows)[3] for c in range(3)) for x in range(w)]; row = Image.new("RGB", (w, 1))
    for x, c in enumerate(calm): row.putpixel((x, 0), c)
    wall = row.resize((w, 9)).filter(ImageFilter.GaussianBlur(w / 36)).crop((0, 4, w, 5)).resize((w, tall)); fade = Image.new("L", (1, tall))
    for k in range(tall): fade.putpixel((0, k), 255 if k < y - soft else int(255 * (tall - k) / (2 * soft)))
    wall.putalpha(fade.resize((w, tall))); wall.save(out + ".png")
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-t", f"{seconds:.3f}", "-i", path, "-loop", "1", "-i", out + ".png", "-filter_complex", "[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[v]", "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-c:a", "aac", "-b:a", "192k", out)
    return out, [t for t, r in zip(times, rows) if sum(abs(light(q) - light(c)) > .12 for q, c in zip(r, calm)) > w * .012]


def whole(path, out, W, H, start, seconds, fps, side):
    """Keeps the whole picture when a clip has the wrong shape. The rest of the screen is the edge of the same scene, stretched and out of focus, so the words get a calm place."""
    i = info(path); even = lambda v: int(v) // 2 * 2; up = i["w"] / i["h"] > W / H  # up: a wide clip on a tall screen
    size = even(W * i["h"] / i["w"]) if up else even(H * i["w"] / i["h"]); full = H if up else W
    first = even(H * .375 if H / W > 1.5 else H * .955 - size) if up else even(W * .94 - size if side == "left" else W * .06); first = max(0, min(first, full - size)); last = full - size - first
    soft = min(90, size // 5); mask = Image.new("L", (1, size) if up else (size, 1)); mask.putdata([int(255 * min(1, (j + 1) / soft if first else 1, (size - j) / soft if last else 1)) for j in range(size)])
    mask.resize((W, size) if up else (size, H)).save(out + ".png"); flip, stack = ("vflip", "vstack") if up else ("hflip", "hstack"); d = 6
    near = lambda n: max(2, round(n / d / 2) * 2); box = lambda n: f"{near(W)}:{near(n)}" if up else f"{near(n)}:{near(H)}"  # even numbers only, odd ones crash some versions of ffmpeg
    strip = "crop=iw:ih*.14:0:{}," if up else "crop=iw*.14:ih:{}:0,"; edge = "ih*.86" if up else "iw*.86"  # only the edge, so nobody shows up twice
    parts = [("a", first, strip.format(0) + flip + ","), ("b", size, ""), ("c", last, strip.format(edge) + flip + ",")]; parts = [x for x in parts if x[1] > 0]
    g = f"[0:v]fps={fps},scale={W if up else size}:{size if up else H}:flags=lanczos,setsar=1,split={len(parts) + 1}[clip]" + "".join(f"[{k}]" for k, _, _ in parts) + ";" + "".join(f"[{k}]{fl}scale={box(n)},format=yuv444p[{k}1];" for k, n, fl in parts)
    g += "".join(f"[{k}1]" for k, _, _ in parts) + (f"{stack}={len(parts)}," if len(parts) > 1 else "") + f"gblur=sigma=5,scale={W}:{H}:flags=bicubic,setsar=1[bg];[1:v]format=gray[m];[clip]format=yuv420p[clip1];[clip1][m]alphamerge[over];[bg][over]overlay={f'0:{first}' if up else f'{first}:0'}:shortest=1,format=yuv420p[v]"
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-t", f"{seconds:.3f}", "-i", path, "-loop", "1", "-framerate", str(fps), "-i", out + ".png", "-filter_complex", g, "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-c:a", "aac", "-t", f"{seconds:.3f}", out)
    return first if up else None


def build(plan_file):
    try: P = json.load(open(plan_file, encoding="utf-8-sig"))
    except FileNotFoundError: raise SystemExit(f"I can't find {plan_file} here. Write it first. What goes in it is in references/finish.md.")
    except json.JSONDecodeError as e: raise SystemExit(f"{plan_file} has a typo near line {e.lineno}: {e.msg}. It's usually a missing comma or quote.")
    for need in ("name", "button", "shots"):
        if not P.get(need): raise SystemExit(f'{plan_file} still needs "{need}".')
    shape = P.get("shape", "tall"); look = P.get("look", "morning"); side = P.get("side", "left")
    if shape not in SIZES or look not in LOOKS:
        raise SystemExit(f"shape is one of {', '.join(SIZES)}. look is one of {', '.join(LOOKS)}.")
    W, H = SIZES[shape]; notes = []; ok = lambda t: notes.append("OK    " + t); flag = lambda t: notes.append("LOOK  " + t)
    shots = []; tmp = tempfile.mkdtemp()
    for n, s in enumerate(P["shots"], 1):
        s = {"file": s} if isinstance(s, str) else dict(s); s["file"] = get(s["file"])
        if re.search(r"\.(jpe?g|png|webp)$", s["file"], re.I):
            size = Image.open(s["file"]).size; s["seconds"] = float(s.get("seconds", 5))
            if min(size) < 900: flag(f"Shot {n} is a small photo, {size[0]} by {size[1]}. It may look soft. Use the original from the phone.")
            s["file"] = moving(s["file"], f"{tmp}/photo{n}.mp4", W, H, s["seconds"], s.get("move", "closer"), float(s.get("focus", .5))); s["start"] = 0
        i = s["info"] = info(s["file"]); s["start"] = float(s.get("start", 0))
        if i.get("hdr"): s["file"] = normal(s["file"], s["start"], min(float(s.get("seconds", 99)) + .3, i["seconds"] - s["start"]), i["hdr"], f"{tmp}/normal{n}.mp4"); s["start"] = 0; i = s["info"] = info(s["file"])
        have = i["seconds"] - s["start"]; s["seconds"] = float(s.get("seconds", have))
        if s["seconds"] > have + .06: flag(f"Shot {n} is only {have:.1f} seconds long, so that's what I used."); s["seconds"] = have
        if s.get("wall"):
            s["file"], close = walled(s["file"], f"{tmp}/wall{n}.mp4", s["start"], min(s["seconds"] + .3, have), float(s["wall"])); s["start"] = 0; i = s["info"] = info(s["file"])
            if close: flag(f"In shot {n}, something reaches the wall line around second {close[0]:.0f}. Look at a big frame there. If the wall covers any of it, make wall a little smaller, or use the seconds before that.")
        seen = min(1, (W / H) / (i["w"] / i["h"])) if i["h"] else 1; seen = min(seen, (i["w"] / i["h"]) / (W / H)) if i["h"] else 1; s["above"] = None
        if s.get("fit", P.get("fit")) == "whole" and seen < .97:
            s["above"] = whole(s["file"], f"{tmp}/whole{n}.mp4", W, H, s["start"], s["seconds"], min((24, 25, 30), key=lambda f: abs(f - i["fps"])), side); s["file"], s["start"] = f"{tmp}/whole{n}.mp4", 0; i = s["info"] = info(s["file"]); s["seconds"] = min(s["seconds"], i["seconds"])
        elif seen < .6: flag(f"Shot {n} is the wrong shape for this ad. You only see {seen:.0%} of it. To keep all of it, put \"fit\": \"whole\" in the plan.")
        shots.append(s)
    fps = min((24, 25, 30), key=lambda f: abs(f - shots[0]["info"]["fps"])); total = sum(s["seconds"] for s in shots)
    f_in, f_graph = [], []; opens = total - shots[-1]["seconds"]; words_heard, says, wait = [], None, 0; start = float(P.get("voice_at", .3))
    if P.get("voice"):
        v = get(P["voice"])
        if P.get("voice_cut"): a, b = P["voice_cut"]; run("ffmpeg", "-v", "error", "-y", "-i", v, "-ss", str(a), "-to", str(b), "-ar", "48000", "-ac", "2", f"{tmp}/take.wav"); v = f"{tmp}/take.wav"
        level(v, f"{tmp}/voice.wav", -16, "highpass=f=80,afftdn=nf=-28,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2")
        try: words_heard = [list(x) for x in timed_words(f"{tmp}/voice.wav", P.get("script", ""))]
        except Exception as e: flag(f"I couldn't time the words this round ({type(e).__name__}), so there are no captions. The ad is fine without them, or run it again.")
        b = [plain(x) for x in P["button"].split()]; k = next((k for k in range(len(words_heard) - len(b), -1, -1) if [plain(w[0]) for w in words_heard[k:k + len(b)]] == b), None)
        head = float(P["voice_at"]) - .3 if "voice_at" in P else None
        if k or (head is None and not words_heard):
            need = opens + 1.1 - .3 - (words_heard[k][1] if k else listen(f"{tmp}/voice.wav")["fades"] - 1)
            if need > .3: start, wait, said_at = breath(f"{tmp}/voice.wav", words_heard, k, need, head); start += .3
            if need > .3 and wait: ok(f"I left {wait:.1f} seconds of quiet before “{said_at}”, so the button lands while you say it.")
        for w in words_heard: w[1] += start; w[2] += start
        says = words_heard[k][1] if k is not None else None
        if words_heard and not P.get("script"): flag("There's no script in the plan, so the captions are my best guess at the words. Put the exact words in script.")
        if words_heard and k is None: flag(f"The voice never says “{P['button']}”. If it asks for something else, change the button or the recording so they match.")
    at = float(P.get("words_at", min(max(opens + .3, says - .5) if says else opens + .9, max(total - 3.4, opens + .1)))); hold = total - at
    if says:
        gap = at + .5 - says; (ok if abs(gap) <= 1.2 else flag)(f"The voice says “{P['button']}” at {says:.1f} seconds and the button lands at {at + .5:.1f}." + ("" if abs(gap) <= 1.2 else f" {'Start the voice about ' + format(gap, '.1f') + ' seconds later with voice_at, or make the first shots shorter' if gap > 0 else 'Bring the words in sooner with words_at'}."))
    for n, s in enumerate(shots):
        f_in += ["-ss", f"{s['start']:.3f}", "-t", f"{s['seconds']:.3f}", "-i", s["file"]]
        f_graph.append(f"[{n}:v]fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-{W})*{float(s.get('focus', .5))}:(ih-{H})/2,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[v{n}]")
    f_graph.append("".join(f"[v{n}]" for n in range(len(shots))) + f"concat=n={len(shots)}:v=1:a=0[pic]")
    # the lettering, and a fade behind it that is only as dark as this picture needs
    words, button, (x0, y0, x1, y1), small_box = lettering(P["name"], P["button"], look, shape, side, P.get("color"), False, P.get("under"), P.get("size", 1))
    big = float(P.get("size", 1)); last = shots[-1]
    while last["above"] and y1 > last["above"] + H * .012 and big > .52:
        big -= .04; words, button, (x0, y0, x1, y1), small_box = lettering(P["name"], P["button"], look, shape, side, P.get("color"), False, P.get("under"), big)
    into = min(at - (total - last["seconds"]) + 1, last["seconds"] - .1) + last["start"]
    still = frame(last["file"], into); k = max(W / still.width, H / still.height); still = still.resize((round(still.width * k), round(still.height * k)))
    fx = int((still.width - W) * float(last.get("focus", .5))); still = still.crop((fx, (still.height - H) // 2, fx + W, (still.height - H) // 2 + H))
    behind = still.crop((x0, y0, x1, y1)).resize((40, 40)); ink = rgb(LOOKS[look]["ink"]); dark = LOOKS[look]["shade"]
    tones = sorted((behind.getpixel((x, y)) for x in range(40) for y in range(40)), key=light); bright = tones[int(1600 * .9)]; strength = .22
    flip = light(tones[400]) > .45  # a white or cream picture gets dark letters, instead of a gray fade over it
    if flip: words, button, _, small_box = lettering(P["name"], P["button"], look, shape, side, P.get("color"), True, P.get("under"), big); ink = rgb(LOOKS[look]["dark"]); bright, dark, strength = tones[160], tones[1200], 0
    while strength < .80 and contrast(ink, tuple(int(c * (1 - strength * .8) + d * strength * .8) for c, d in zip(bright, dark))) < 4.5: strength += .04
    after = contrast(ink, tuple(int(c * (1 - strength * .8) + d * strength * .8) for c, d in zip(bright, dark)))
    if P.get("corner"):  # on screen the whole time, above the part the app covers
        f = font("calm", int(min(W, H) * .030)); tag = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(tag); wide = f.getlength(P["corner"]); px = int(W * SAFE[shape][2] - wide) if side == "left" else int(W * SAFE[shape][0]); py = int(H * .152 - f.size * 1.45) if shape == "tall" else int(H * SAFE[shape][3] - f.size * 1.9)
        d.rounded_rectangle((px - f.size * .7, py - f.size * .35, px + wide + f.size * .7, py + f.size * 1.45), f.size, fill=(0, 0, 0, 120)); d.text((px, py - f.size * .08), P["corner"], font=f, fill=(255, 255, 255, 235))
    layers = [shade(shape, side, dark, strength), words, button]; n = len(shots)
    if small_box:  # the small line sits lower, where the fade is nearly gone, so it gets its own look
        spot = Image.alpha_composite(still.convert("RGBA"), layers[0]).convert("RGB").crop(small_box).resize((60, 8)); spots = sorted((spot.getpixel((x, y)) for x in range(60) for y in range(8)), key=light); worst = spots[24] if flip else spots[455]
        if contrast(ink, worst) < 2.2: flag(f"Part of “{P['under']}” sits on something {'dark' if flip else 'bright'}. Look at it closely. If it's hard to read, slide the picture over with focus, or make the words smaller with size.")
    for j, img in enumerate(layers):
        img.save(f"{tmp}/{j}.png"); f_in += ["-loop", "1", "-framerate", str(fps), "-t", f"{total:.3f}", "-i", f"{tmp}/{j}.png"]
        f_graph.append(f"[{n + j}:v]format=rgba,fade=t=in:st={at - .25 + [0, .25, .75][j]:.3f}:d={[.6, .45, .3][j]}:alpha=1[o{j}]")
    slide = lambda t, px: f"'if(lt(t,{t:.3f}),{px},if(lt(t,{t + .5:.3f}),{px}*pow(1-(t-{t:.3f})/0.5,3),0))'"
    f_graph += ["[pic][o0]overlay=0:0[p0]", f"[p0][o1]overlay=0:{slide(at, 34)}[p1]", f"[p1][o2]overlay=0:{slide(at + .5, 26)}[p2]"]
    if P.get("corner"):
        tag.save(f"{tmp}/corner.png"); f_in += ["-loop", "1", "-framerate", str(fps), "-t", f"{total:.3f}", "-i", f"{tmp}/corner.png"]; f_graph[-1] = f_graph[-1].replace("[p2]", "[p2a]"); f_graph.append(f"[p2a][{n + 3}:v]overlay=0:0[p2]")
    extra = 1 if P.get("corner") else 0
    # the sound: what the clips recorded, the music, and the voice on top
    for s_n, s in enumerate(shots):
        out = f"{tmp}/own{s_n}.wav"; d = s["seconds"]
        if s["info"]["sound"] and s.get("sound", 0) != "off":
            m = re.search(r"mean_volume: (-?[\d.]+)", measure("-ss", str(s["start"]), "-t", str(d), "-i", s["file"], "-vn", "-af", "volumedetect")); mean = float(m.group(1)) if m else -60
            gain = max(-3, min(18, -33 - mean)) + float(s.get("sound", 0)) if mean > -58 else 0
            run("ffmpeg", "-v", "error", "-y", "-ss", str(s["start"]), "-t", str(d), "-i", s["file"], "-vn", "-af", f"aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={d},atrim=0:{d},volume={gain}dB,afade=t=in:d=0.08,afade=t=out:st={max(d - .1, 0)}:d=0.1", out)
        else:
            run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={d}", out)
    open(f"{tmp}/own.txt", "w").write("".join(f"file 'own{i}.wav'\n" for i in range(len(shots))))
    run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/own.txt", "-c", "copy", f"{tmp}/own.wav")
    tracks, graph = ["-i", f"{tmp}/own.wav"], ["[0:a]anull[own]"]; names = ["[own]"]; voice = P.get("voice"); caps = []
    if voice:
        heard = listen(f"{tmp}/voice.wav"); ends = start + heard["fades"]; said = P.get("script", "")
        tracks += ["-i", f"{tmp}/voice.wav"]; graph.append(f"[1:a]adelay={int(start * 1000)}:all=1,apad=whole_dur={total},atrim=0:{total},asplit[voice][key]"); names.append("[voice]")
        if ends > total: flag(f"The voice runs {ends - total:.1f} seconds past the end. Cut some words, or read it a bit faster.")
        else: ok(f"The voice ends at {ends:.1f} seconds, with {total - ends:.1f} to spare.")
        talk = heard["fades"] - heard["starts"] - wait
        if said and talk > 0:
            rate = len(said.split()) / talk; (flag if rate > 3.4 else ok)(f"{len(said.split())} words in {talk:.1f} seconds." + (" That's rushed. Cut a few." if rate > 3.4 else " An easy pace."))
        if P.get("captions", True) and words_heard: caps = caption_lines(words_heard, P["name"], at, [sum(s["seconds"] for s in shots[:k]) for k in range(1, len(shots))])
    elif P.get("script") and P.get("captions", True): caps = caption_lines(quiet_words(P["script"], P["button"], at), P["name"], at)
    if P.get("music"):
        m = get(P["music"]); speed = float(P.get("music_speed", 1)); drop, land = P.get("music_drop"), P.get("drop_at"); off = float(drop) / speed - float(land) if drop is not None and land is not None else float(P.get("music_start", 0))
        run("ffmpeg", "-v", "error", "-y", "-i", m, "-af", f"aresample=48000,aformat=channel_layouts=stereo,atempo={speed}," + (f"atrim={off}:{off + total},asetpts=PTS-STARTPTS" if off >= 0 else f"adelay={int(-off * 1000)}:all=1,atrim=0:{total}") + f",apad=whole_dur={total},atrim=0:{total},afade=t=in:d=0.05,afade=t=out:st={total - .5}:d=0.5", f"{tmp}/m.wav")
        heard = listen(f"{tmp}/m.wav")
        if heard["fades"] < total - 1.2: flag(f"The music stops at {heard['fades']:.1f} seconds, before the ad does. Use a longer one, or start it later.")
        level(f"{tmp}/m.wav", f"{tmp}/music.wav", -25 if voice else -19); tracks += ["-i", f"{tmp}/music.wav"]; i = 2 if voice else 1
        graph.append(f"[{i}:a][key]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=350[music]" if voice else f"[{i}:a]anull[music]"); names.append("[music]")
    elif voice: graph[-1] = graph[-1].replace(",asplit[voice][key]", "[voice]")
    graph.append("".join(names) + f"amix=inputs={len(names)}:normalize=0:duration=longest,alimiter=limit=0.9:level=0,atrim=0:{total}[mix]")
    run("ffmpeg", "-v", "error", "-y", *tracks, "-filter_complex", ";".join(graph), "-map", "[mix]", "-ar", "48000", f"{tmp}/mix.wav"); level(f"{tmp}/mix.wav", f"{tmp}/final.wav", -14)
    end = "[p2]"
    if caps:
        size = int(min(W, H) * .052); low = int(H * (1 - float(P["captions_at"]))) if P.get("captions_at") else int(H * (1 - SAFE[shape][3]) + H * (-.005 if shape == "tall" else .055 if P.get("corner") else .02))
        if all(s["above"] for s in shots): low = H - min(s["above"] for s in shots) + int(H * .012)  # the picture starts lower down, so the captions sit in the calm part above it
        x0, x1 = int(W * .09), int(W * (.85 if shape == "tall" else .91)); first = len([x for x in f_in if x == "-i"])
        for j, (a, b, t) in enumerate(caps):
            strip, top = caption(t, W, size, x0, x1); strip.save(f"{tmp}/c{j}.png"); f_in += ["-i", f"{tmp}/c{j}.png"]
            f_graph.append(f"{end}[{first + j}:v]overlay=0:{H - low - top}:enable='between(t,{a:.3f},{b - .001:.3f})'[c{j}]"); end = f"[c{j}]"
        ok("Captions: " + " / ".join(t for _, _, t in caps) + "  (check the spelling)")
    sound_at = len([x for x in f_in if x == "-i"]); out = P.get("out", "ad.mp4"); f_in += ["-i", f"{tmp}/final.wav"]; f_graph.append(f"{end}format=yuv420p[v]")
    run("ffmpeg", "-v", "error", "-y", *f_in, "-filter_complex", ";".join(f_graph), "-map", "[v]", "-map", f"{sound_at}:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", out)
    i = info(out); I = loudness(out)
    right = abs(i["seconds"] - float(P.get("length", 15))) <= .6
    (ok if right else flag)(f"{out}: {i['seconds']:.1f} seconds, {i['w']} by {i['h']}, {os.path.getsize(out) / 1e6:.1f} MB." + ("" if right else f" The plan was {float(P.get('length', 15)):g} seconds. Change a shot, or put the new number in length."))
    (ok if hold >= 3 else flag)(f"The name and the button stay up for {hold:.1f} seconds." + ("" if hold >= 3 else " Three is the least people need to read them. Start the words sooner."))
    (ok if after >= 3.5 else flag)(f"The lettering stands out {after:.1f} to 1 from the picture." + ("" if after >= 3.5 else " That's hard to read. Use a last shot that's darker or calmer behind the words."))
    loud = float(I["input_i"]); (ok if loud > -20 else flag)(f"Loudness {loud:.0f} LUFS. Phone apps play most videos at about -14." if loud > -20 else "You can barely hear it. Turn it up, or add the music or the voice." if voice or P.get("music") else "There's no voice and no music, " + ("only what the shots recorded." if any(s["info"]["sound"] and s.get("sound", 0) != "off" for s in shots) else "and the shots don't have any sound, so it's silent.") + " If they wanted it that way, that's fine.")
    # one picture to look at: the shots, then the last frame on a phone with the app's own buttons drawn in
    marks, t = [], 0
    for s in shots:  # the first and last moment of every shot, and one about every three seconds in between
        m = max(2, round(s["seconds"] / 3) + 1); marks += [t + .15 + (s["seconds"] - .4) * k / (m - 1) for k in range(m)]; t += s["seconds"]
    marks = sorted(set(marks[:10] + [min(at + 1.3, total - .4)] + ([(caps[0][0] + caps[0][1]) / 2] if caps else [])))  # and the first caption, because that's the first thing people read
    cell = (300, 534) if shape == "tall" else (480, 270) if shape == "wide" else (360, 450); tiles = [label(frame(out, x, cell), f"{x:.1f}s") for x in marks]
    phone = frame(out, total - .3); d = ImageDraw.Draw(phone, "RGBA"); l, tp, r, b = SAFE[shape]
    if shape == "tall":
        for box in ((0, 0, W, int(H * .14)), (0, int(H * .65), W, H), (int(W * .87), int(H * .4), W, int(H * .65))): d.rectangle(box, fill=(255, 40, 90, 70))
    phone.thumbnail(cell); tiles.append(label(phone, "on a phone")); per = 4; rows = math.ceil(len(tiles) / per)
    sheet = Image.new("RGB", (per * (cell[0] + 8), rows * (cell[1] + 8)), (25, 25, 25))
    for j, im in enumerate(tiles): sheet.paste(im, (j % per * (cell[0] + 8), j // per * (cell[1] + 8)))
    save(sheet, "check.jpg"); print("\n".join(notes)); print("\nNow look at check.jpg yourself. Do the words sit on a face or on the product? Is anything cut off? I can't see that.")


def main():
    for out in (sys.stdout, sys.stderr):
        try: out.reconfigure(encoding="utf-8", errors="replace")  # so the curly quotes don't break an older Windows window
        except Exception: pass
    if len(sys.argv) < 2:
        print(__doc__); return
    if len(sys.argv) < 3 or sys.argv[1] not in ("build", "sheet", "compare", "listen", "takes"):
        raise SystemExit(__doc__)
    job, files = sys.argv[1], sys.argv[2:]
    if job == "build": build(files[0])
    elif job == "listen":
        for f in files:
            x = listen(f); print(f"{f}: {x['seconds']} seconds, sound from {x['starts']} to {x['fades']}. Loud moments: " + ", ".join(f"{t}s (+{j})" for t, j in x["moments"]))
    elif job == "takes":
        plan = json.load(open(files[0], encoding="utf-8-sig")) if files[0].endswith(".json") else {"voice": files[0], "script": " ".join(files[1:])}; voice, line = get(plan["voice"]), plan.get("script", "")
        reads, everything = [], []
        try: everything = timed_words(voice, ""); reads = readings(everything, line) if line else []; found = [(a, b, " ".join(w[0] for w in r)) for r, (a, b) in zip(reads, edges(reads, levels(voice)) if reads else [])]
        except Exception as e: found = []; print(f"I couldn't listen to the words ({type(e).__name__}).")
        if not found: print("I split this at the silences, so check each piece. With the line in script, I can follow along instead."); found = [(a, b, "") for a, b in takes(voice)]
        under = noises(voice, [(a, b) for a, b, _ in found]); size = max(len(line.split()), 1); whole_ones = [b - a for a, b, t in found if len(t.split()) >= size * .7]
        good, page = 0, []
        for n, (a, b, t) in enumerate(found, 1):
            full = not t or len(t.split()) >= size * .7; pace = "" if len(whole_ones) < 2 else ", the slowest" if b - a == max(whole_ones) else ", the fastest" if b - a == min(whole_ones) else ""
            if not full: print(f'A false start from {a} to {b}, so leave it out. {t}'); continue
            good += 1; print(f'Reading {good}. {a} to {b}, {b - a:.1f} seconds{pace}. {t}\n   "voice_cut": [{a}, {b}]')
            if b - a > float(plan.get("length", 15)) - .4: print("   that's longer than the ad, so it won't fit. They can read it faster, or cut a few words")
            if under[n - 1]: print("   something loud is going on under it, from {} to {} seconds, like a truck or a fan".format(*under[n - 1]))
            parts = [(max(x, a), w, i) for x, w, i in sentences(reads[n - 1], line)] if reads else []; held = next((x for x, _, i in parts if i and i == ending(line)), None); page.append(f"{{ from: {a}, to: {b}" + (f", last: {held}" if held else "") + " }")
            if parts: print("   sentences start at " + ", ".join(f"{x} ({w}…)" for x, w, _ in parts))
        kept = {id(w) for r, (_, _, t) in zip(reads, found) if len(t.split()) >= size * .7 for w in r}; rest, last = [], None
        for w in everything if reads else []:
            if id(w) in kept: last = None; continue
            if last is None or w[1] - last > 1.2: rest.append([])
            rest[-1].append(w[0]); last = w[2]
        if rest: print("It also heard this, and none of it's in a reading: " + " / ".join(" ".join(x) for x in rest)[:400])
        if page: print("\nFor their storyboard, with the same numbers on the buttons:\n  readings: [" + ", ".join(page) + "],")
    elif job == "compare":
        tiles = [Image.open(get(f)).convert("RGB") for f in files]; h = 620
        tiles = [label(im.resize((round(im.width * h / im.height), h)), "THE REAL ONE" if n == 0 else str(n)) for n, im in enumerate(tiles)]
        sheet = Image.new("RGB", (sum(im.width + 8 for im in tiles), h), (25, 25, 25)); x = 0
        for im in tiles: sheet.paste(im, (x, 0)); x += im.width + 8
        sheet.thumbnail((2000, 2000)); save(sheet, "compare.jpg"); print("compare.jpg is ready. Look for anything that changed: shape, color, size, decoration, label.")
    else:
        rows = []
        for f in files:
            p = get(f); i = info(p); per = 8 if i["w"] < i["h"] else 4; cell = (230, 410) if i["w"] < i["h"] else (440, 248)
            tiles = [label(frame(p, i["seconds"] * (k + .02) / 7.2, cell), f"{i['seconds'] * k / 7.2:.1f}s") for k in range(8)]
            r = Image.new("RGB", (per * (cell[0] + 6), math.ceil(8 / per) * (cell[1] + 6)), (25, 25, 25))
            for k, im in enumerate(tiles): r.paste(im, (k % per * (cell[0] + 6), k // per * (cell[1] + 6)))
            rows.append(r); print(f"{f}: {i['seconds']:.1f} seconds, {i['w']} by {i['h']}")
        sheet = Image.new("RGB", (max(r.width for r in rows), sum(r.height + 10 for r in rows)), (90, 90, 90)); y = 0
        for r in rows: sheet.paste(r, (0, y)); y += r.height + 10
        save(sheet, "sheet.jpg"); print("sheet.jpg is ready. Compare the first and last frames of each clip.")


if __name__ == "__main__":
    main()
