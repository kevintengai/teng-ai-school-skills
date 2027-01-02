"""Looks at the clips before, and the finished videos after. Part of the locked engine."""
import difflib
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

from . import build as B
from . import listen as L
from . import plan as P
from . import under
from .looks import BOTTOM, LEFT, TOP
from .media import CLIP, H, IPHONE, PHOTO, SOUND, W, Trouble, stops, from_iphone, level, loudness, probe, sound, still
from .type import Face, parse, round_mask, wrap

SMALL = "manrope-semibold.ttf"


def label(draw, x, y, text, size=17, fill=(255, 255, 255), room=None):
    face = Face(SMALL, size)
    words = [w for w, _ in parse(text.replace("*", ""))]
    lines = wrap([min(face.width(w), room or 9999) for w in words], face.space, room or 9999) or [(0, len(words))]
    for i, (a, b) in enumerate(lines):
        face.write(draw, x, y + face.cap + i * size * 1.25, " ".join(words[a:b]), fill)
    return y + len(lines) * size * 1.25


def voices(samples):
    """How much of a clip has somebody talking in it, from 0 to 1. It hears a TV in the next room, too, and Claude can't."""
    try:
        from faster_whisper.vad import VadOptions, get_speech_timestamps
        said = get_speech_timestamps(samples, VadOptions(threshold=0.5, min_silence_duration_ms=400))
    except Exception:  # the part that listens isn't set up, and looking at the clips works without it
        return 0.0
    return sum(s["end"] - s["start"] for s in said) / max(1, len(samples))


def darkness(shots):
    """What to put in "light" for a clip that was filmed in the dark. 0 if it's fine. Something bright on a dark page is fine, too."""
    light = np.concatenate([(s @ [0.2126, 0.7152, 0.0722]).ravel() for s in shots])
    bright, top = np.percentile(light, 90), np.percentile(light, 97)
    if bright >= 112 or top >= 140:
        return 0
    need = np.log2(0.4 / max((bright / 255) ** 2.2, 0.0005)) / stops(1)
    return float(np.clip(round(need * 2) / 2, 0.5, 3))


def closer(folder, asked):
    """Twenty pictures from one clip, with the second on each, to find where something starts or happens. 'IMG_0412.mov@2-4' looks at a part of it."""
    name, _, part = asked.replace("\\", "/").rpartition("@") if re.search(r"@[\d.]+(-[\d.]+)?$", asked) else (asked, "", "")
    name = name.replace("\\", "/").split("/")[-1]
    P.peek(folder)
    path = from_iphone(os.path.join(folder, "clips", name))
    info = probe(path)
    if info["photo"] or not info["w"]:
        raise Trouble(f"{name} isn't a video, so there's nothing to look at more closely.")
    first, last = ([float(x) for x in part.split("-")] + [info["seconds"]])[:2] if part else (0.0, info["seconds"])
    last = min(last, info["seconds"] - 0.05)
    if first >= last:
        raise Trouble(f"{name} is {info['seconds']:.1f} seconds long, so I can't look there.")
    times = np.linspace(first, last, 20)
    wide = info["w"] > info["h"]
    w = 300 if wide else 184
    with ThreadPoolExecutor(4) as pool:
        shots = list(pool.map(lambda t: still(path, t, w), times))
    cols, h = (4, shots[0].shape[0]) if wide else (10, shots[0].shape[0])
    sheet = Image.new("RGB", (cols * (w + 6) + 6, -(-len(shots) // cols) * (h + 28) + 4), (24, 26, 30))
    d = ImageDraw.Draw(sheet)
    for i, (t, s) in enumerate(zip(times, shots)):
        x, y = 6 + i % cols * (w + 6), 24 + i // cols * (h + 28)
        sheet.paste(Image.fromarray(s), (x, y))
        label(d, x + 2, y - 20, f"{t:.2f}", 15, (220, 224, 232))
    out = os.path.join(folder, "work", f"closer {os.path.splitext(name)[0]}.jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out, quality=86)
    return f"{name}, from {first:.1f} to {last:.1f} seconds. The number over each picture is the second. Look at {out}"


def look_at_clips(folder):
    """A picture of every clip, with what to know about each one. Saves work/clips.jpg and gives back the notes."""
    place = os.path.join(folder, "clips")
    if not os.path.isdir(place):
        raise Trouble("There's no folder called clips here yet. Make one, and put the phone videos in it.")
    P.peek(folder)  # if edit.json already turns a clip, show it turned
    notes, rows, width, copies = [], [], 300, {}
    for f in sorted((f for f in os.listdir(place) if not f.startswith(".")), key=L.natural):
        path = os.path.join(place, f)
        if os.path.isdir(path):
            inside = sum(x.lower().endswith(CLIP + SOUND + PHOTO + IPHONE) for _, _, names in os.walk(path) for x in names)
            if inside:
                notes.append(f"{f}: a folder with {inside} clip{'s' if inside > 1 else ''} in it. Move them out of there, straight into clips")
        elif f.lower().endswith(IPHONE):
            try:
                copies[os.path.basename(from_iphone(path))] = f
            except Trouble as e:
                notes.append(f"{f}: {e}")
        elif f.lower().endswith(".zip"):
            notes.append(f"{f}: a zip, the way Google Drive sends more than one clip. Open it, and put what's inside straight into clips")
        elif not f.lower().endswith(CLIP + SOUND + PHOTO + (".aae", ".db", ".ini", ".thm", ".lrv", ".srt", ".xmp", ".txt")):
            notes.append(f"{f}: I can't use this kind of file. Save it as an MP4 or a JPG")
    files = sorted((f for f in os.listdir(place) if f.lower().endswith(CLIP + SOUND + PHOTO) and not f.startswith(".")), key=L.natural)
    if not files:
        raise Trouble("\n".join(notes) if notes else "The clips folder is empty. Copy the videos from the phone into it.")

    def one(name):
        path = os.path.join(place, name)
        try:
            info = probe(path)
        except Trouble as e:
            return name, None, [str(e)], [], False
        said, shots, talk = [], [], False
        if info["w"]:
            times = [0] if info["photo"] else [info["seconds"] * k for k in (0.06, 0.5, 0.92)]
            shots = [still(path, t, width if info["w"] >= info["h"] else 190) for t in times]
            dark = darkness(shots)
            said.append((f"photo, made from {copies[name]}" if name in copies else "photo") if info["photo"] else f"{info['seconds']:.1f} seconds")
            said.append(("wide" if info["w"] > info["h"] else "tall") + (", turned" if info["turn"] else ""))
            if min(info["w"], info["h"]) < 700:
                said.append("small and blurry, film it again if you can")
            if dark:
                said.append(f"dark. If that's not on purpose, use \"light\": {dark:g}" + (" and film it again by a window if you can" if dark > 2 else ""))
            if info["hdr"]:
                said.append("bright phone color, fixed for you")
        else:
            said.append(f"{info['seconds']:.1f} seconds, sound only")
        if info["sound"]:
            s = sound(path, 0, min(info["seconds"], 60), 16000, 1)
            db = level(s, 16000)
            if np.percentile(db, 95) < -52:
                said.append("almost silent")
            elif np.percentile(db, 90) - np.percentile(db, 10) < 21 and np.percentile(db, 10) > -50:
                said.append("a steady noise all the way through, like a fan. \"hush\": 1 if somebody talks in it, \"sound\": false if nobody does")
            if voices(s[:, 0]) > 0.15:
                talk = True
                said.append("voices in it")
        elif not info["photo"]:
            said.append("no sound")
        return name, info, said, shots, talk

    with ThreadPoolExecutor(4) as pool:
        found = list(pool.map(one, files))
    for name, info, said, shots, _ in found:
        notes.append(f"{name}: " + ", ".join(said))
        if shots:
            h = shots[0].shape[0]
            flat = not info["photo"] and info["w"] > info["h"] and not info["turn"]  # lying on its side, maybe. Show it both ways up
            both = [np.asarray(Image.fromarray(shots[1]).transpose(way).resize((max(1, h * h // shots[1].shape[1]), h), Image.LANCZOS)) for way in (Image.ROTATE_90, Image.ROTATE_270)] if flat else []
            strip = Image.new("RGB", (sum(s.shape[1] + 6 for s in [*shots, *both]), h + 50), (24, 26, 30))
            x = 0
            for s in shots:
                strip.paste(Image.fromarray(s), (x, 50))
                d = ImageDraw.Draw(strip, "RGBA")
                for k in (0.25, 0.5, 0.75):
                    d.line((x + s.shape[1] * k, 50, x + s.shape[1] * k, 50 + h), fill=(255, 255, 255, 70))
                    d.line((x, 50 + h * k, x + s.shape[1], 50 + h * k), fill=(255, 255, 255, 70))
                x += s.shape[1] + 6
            for way, s in zip(("left", "right"), both):
                strip.paste(Image.fromarray(s), (x, 50))
                label(ImageDraw.Draw(strip), x + 2, 32, f"\"{way}\"", 13, (255, 214, 102))
                x += s.shape[1] + 6
            d = ImageDraw.Draw(strip)
            label(d, 4, 6, name, 18)
            label(d, 4, 28, ", ".join(s.split(". ")[0] for s in said)[:80], 14, (170, 175, 185))
            rows.append(strip)
    if rows:
        cols = [[], []]
        for r in rows:
            min(cols, key=lambda c: sum(i.height + 10 for i in c)).append(r)
        wide = [max((i.width for i in c), default=0) for c in cols]
        tall = max(sum(i.height + 10 for i in c) for c in cols)
        sheet = Image.new("RGB", (sum(wide) + 30, tall + 10), (24, 26, 30))
        x = 10
        for c, w in zip(cols, wide):
            y = 10
            for i in c:
                sheet.paste(i, (x, y))
                y += i.height + 10
            x += w + 10
        if sheet.width > 1900 or sheet.height > 1900:
            sheet.thumbnail((1900, 1900))
        os.makedirs(os.path.join(folder, "work"), exist_ok=True)
        sheet.save(os.path.join(folder, "work", "clips.jpg"), quality=86)
    talking = [name for name, _, _, _, talk in found if talk]
    if talking:
        notes.append(f"About the voices in {', '.join(talking[:6])}: if that's who they filmed, run listen next. If nobody's talking in the picture, it's a TV or somebody in the room, and people will hear it. Use \"sound\": false there.")
    wide = [name for name, info, _, _, _ in found if info and info["w"] > info["h"] and not info["photo"] and not info["turn"]]
    if wide:
        notes.append(f"About {' and '.join(wide) if len(wide) < 3 else 'the wide ones'}: next to each one there are two small pictures, turned \"left\" and turned \"right\". "
                     f"If one of those is the right way up, the clip's lying on its side. Add \"turn\": {{\"clips/{wide[0]}\": \"right\"}} to edit.json, or \"left\". "
                     "Filmed straight down, at a table or a plate? Then there's no wrong way up, so turn it either way, and it fills the phone. "
                     "If the big ones are the right way up, somebody held the phone sideways. Don't turn it. Only about a third of it fits on a phone, so use \"focus\" on the part that matters, or leave it out and ask for it again with the phone upright.")
    return notes


def phone(picture):
    """Draw the app's own buttons on top, the way people will really see it."""
    k = picture.width / W
    d = ImageDraw.Draw(picture, "RGBA")
    white = (255, 255, 255, 215)
    for y in (1130, 1262, 1394, 1526):
        d.ellipse([(968 - 30) * k, y * k, (968 + 30) * k, (y + 60) * k], outline=white, width=max(2, int(6 * k)))
        d.rounded_rectangle([(968 - 20) * k, (y + 74) * k, (968 + 20) * k, (y + 84) * k], 3, fill=white)
    d.ellipse([48 * k, 1588 * k, 112 * k, 1652 * k], fill=white)
    d.rounded_rectangle([130 * k, 1606 * k, 420 * k, 1632 * k], 4, fill=white)
    for i, w in enumerate((720, 560)):
        d.rounded_rectangle([48 * k, (1680 + i * 44) * k, (48 + w) * k, (1700 + i * 44) * k], 3, fill=(255, 255, 255, 150))
    d.rectangle([0, 1800 * k, W * k, H * k], fill=(0, 0, 0, 190))
    d.rounded_rectangle([48 * k, 96 * k, 250 * k, 132 * k], 5, fill=(255, 255, 255, 150))
    return picture


def sheet_of(path, record, out):
    """Ten moments from the finished video, on a phone."""
    seconds = record["seconds"]
    times = [0.0, 0.7]
    for m in record["moments"]:
        n = 2 if m["seconds"] > (3.2 if m["show"].lower().endswith(PHOTO) else 2.0) or m["part"] == "ending" else 1
        times += [m["start"] + m["seconds"] * (i + 0.62) / n for i in range(n)] if n == 1 else [m["start"] + m["seconds"] * k for k in ((0.56, 0.94) if m["part"] == "ending" else (0.38, 0.9))]
        if m.get("happens") is not None:  # right before it happens, while it does, and after
            times += [m["start"] + m["happens"] + k for k in (-0.1, 0.2, 0.45, 0.8)]
    times = sorted(t for t in times if t < seconds - 0.05)
    while len(times) > 18:
        times.pop(len(times) // 2)
    w = 232
    with ThreadPoolExecutor(5) as pool:
        shots = list(pool.map(lambda t: phone(Image.fromarray(still(path, t, w * 2).copy())).resize((w, w * H // W), Image.LANCZOS), times))
    cols = min(8, len(shots))
    rows = -(-len(shots) // cols)
    sheet = Image.new("RGB", (cols * (w + 8) + 8, rows * (shots[0].height + 32) + 6), (24, 26, 30))
    d = ImageDraw.Draw(sheet)
    for i, (t, s) in enumerate(zip(times, shots)):
        x, y = 8 + i % cols * (w + 8), 28 + i // cols * (s.height + 32)
        sheet.paste(s, (x, y))
        label(d, x + 2, y - 21, f"{t:.1f}", 15, (200, 204, 212))
    sheet.save(out, quality=88)


def heard_back(path, record, ears, language):
    """Listen to the finished video and compare it with the script. Gives back (things to fix, things to listen to)."""
    plan_words, where = [], []
    for m in record["moments"]:
        for w in (m.get("said") or "").split():
            if P.plain(w):
                plan_words.append(P.plain(w))
                where.append(m)
    got = L.hear(path, ears, language)
    said = [P.plain(w["text"]) for w in got]
    trouble, maybe = [], []
    for tag, a, b, c, d in difflib.SequenceMatcher(None, plan_words, said, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        want, have = plan_words[a:b], said[c:d]
        one, two = "".join(want), "".join(have)
        if one[:3] == two[:3] and difflib.SequenceMatcher(None, one, two).ratio() > 0.6:  # "want it" and "wanted" sound the same
            continue
        if one == two or (len(want) == len(have) and all(L.same(x, y) for x, y in zip(want, have))):
            continue
        spot = got[min(c, len(got) - 1)]["start"] if got else 0
        m = where[min(a, len(where) - 1)] if where else None
        if len(" ".join(want)) <= 3 and len(" ".join(have)) <= 3:
            continue
        if want and have:
            trouble.append(f"Around {spot:.1f} seconds I hear \"{' '.join(have)}\" and the script says \"{' '.join(want)}\". Listen to it. If a word got cut, move that take's start or end in edit.json by 0.1 to 0.3.")
        elif want:
            trouble.append(f"Around {spot:.1f} seconds I don't hear \"{' '.join(want)}\".")
        elif len(have) == 1:
            maybe.append(f"Around {spot:.1f} seconds I might hear an extra \"{have[0]}\". It's often nothing. Ask them to listen to that spot.")
        else:
            trouble.append(f"Around {spot:.1f} seconds there's an extra \"{' '.join(have)}\".")
    return trouble, maybe


BIG_CLAIMS = r"\b(guarantee[ds]?|best|number one|#1|cheapest|fastest|always|never fails?|proven|certified|licensed|award|thousands|millions|100%)\b"


COUNT = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50}


def claims(texts, offer):
    """Numbers and big promises that aren't in offer.txt."""
    every = dict(COUNT, one=1)
    digits = lambda t: re.sub(r"\b(" + "|".join(every) + r")\b", lambda m: str(every[m[1].lower()]), t, flags=re.I)
    known = digits(re.sub(r"[,$]", "", offer.lower()))
    out = []
    for where, text in texts:
        clean = text.replace("*", "")
        for word in re.findall(r"\b(" + "|".join(COUNT) + r")\b", clean, re.I):
            if not re.search(rf"(?<![\d.]){COUNT[word.lower()]}(?![\d])", known):
                out.append(f"{where} says \"{word}\", and that number isn't in offer.txt. Is it true?")
        for n in re.findall(r"\$?\d[\d,.]*%?", clean):
            bare = re.sub(r"[,$%]", "", n).rstrip(".")
            if bare and not re.search(rf"(?<![\d.]){re.escape(bare)}(?![\d])", known):
                out.append(f"{where} says \"{n.rstrip('.,')}\", and that isn't in offer.txt. Is it true?")
        for c in re.findall(BIG_CLAIMS, clean, re.I):
            if c.lower() not in known:
                out.append(f"{where} says \"{c}\", and that isn't in offer.txt. Can they prove it?")
    return list(dict.fromkeys(out))


def read(folder, name):
    path = os.path.join(folder, name)
    if name.endswith(".html"):
        return P.page_words(path)
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        return f.read()


def check(folder, size="base.en", language=None, say=print):
    plan = P.load(folder)
    fix, look, sheets = [], [], []
    made = sorted(f[:-4] for f in os.listdir(os.path.join(folder, "videos")) if f.endswith(".mp4")) if os.path.isdir(os.path.join(folder, "videos")) else []
    made = [m for m in made if os.path.exists(os.path.join(folder, "work", f"{m}.json"))]
    if not made:
        raise Trouble("There aren't any finished videos to check yet.")
    ears, offer = None, read(folder, "offer.txt")
    for name in made:
        path = os.path.join(folder, "videos", f"{name}.mp4")
        with open(os.path.join(folder, "work", f"{name}.json"), encoding="utf-8") as f:
            record = json.load(f)
        info, mb = probe(path), os.path.getsize(path) / 1e6
        sound_now = loudness(path)
        say(f"{name}: {info['seconds']:.1f} seconds, {mb:.0f} MB")
        if record.get("stamp") and record["version"] in plan["openings"] and record["stamp"] != B.stamp(plan, record["version"], record["other"]):
            fix.append(f"{name} was made before the last change to its part of edit.json. Make it again.")
        if (info["w"], info["h"]) != (W, H):
            fix.append(f"{name} is {info['w']} by {info['h']}. It should be {W} by {H}.")
        if mb > 95:
            fix.append(f"{name} is {mb:.0f} MB. Scheduling tools stop at 100.")
        if info["seconds"] > 45:
            look.append(f"{name} is {info['seconds']:.0f} seconds long. Most of these work best between 12 and 35.")
        if info["seconds"] < 6:
            look.append(f"{name} is only {info['seconds']:.0f} seconds long.")
        heard = level(sound(path, 0, None, 16000, 1), 16000, 0.1)
        if (heard > -50).mean() < 0.5:
            look.append(f"{name} has hardly any sound. Add a song they're allowed to use as \"music\" in edit.json, or film one clip with real sound in it.")
        elif record["talking"] and sound_now and not -16.5 < sound_now["input_i"] < -12:
            fix.append(f"{name} is at {sound_now['input_i']:.0f} for loudness. It should be close to -14.")
        look += [f"{w}" for w in record["warnings"]]
        for m in record["moments"]:
            if m["kind"] in ("title", "words") and m["text"] and not m["talks"]:
                n = len(m["text"].split())
                if n / m["seconds"] > 3.9:
                    fix.append(f"{name} at {m['start']:.1f} seconds shows {n} words for {m['seconds']:.1f} seconds. That's too fast to read. Cut words, or add \"secs\".")
                if n > 16:
                    look.append(f"{name} at {m['start']:.1f} seconds has {n} words on one screen. Split it in two.")
            for x0, y0, x1, y1, _ in m["boxes"]:
                if x0 < LEFT - 30 or x1 > W - LEFT + 30 or y0 < TOP - 30 or y1 > BOTTOM + 95:
                    look.append(f"{name} at {m['start']:.1f} seconds has words close to the edge, where the app puts its own buttons.")
                    break
        if not any(b[4] == 0 for b in record["moments"][0]["boxes"]):
            look.append(f"{name} has no words on the very first picture. People decide in that first second.")
        if record["talking"]:
            ears = ears or L.model(size)
            wrong, maybe = heard_back(path, record, ears, language)
            fix += [f"{name}: {t}" for t in wrong]
            look += [f"{name}: {t}" for t in maybe]
        out = os.path.join(folder, "work", f"check {name}.jpg")
        sheet_of(path, record, out)
        sheets.append(out)
    for name in made:
        twin = os.path.join(folder, "videos", f"{name} (other apps).mp4")
        if os.path.exists(twin) and open(twin, "rb").read() == open(os.path.join(folder, "videos", f"{name}.mp4"), "rb").read():
            fix.append(f"{name} (other apps) is an exact copy of {name}, so it still tells people to type the word. Make it again with --other.")
    says = (plan.get("link") or "").lower()
    if any("other apps" in m for m in made) and "instagram" in says:
        look.append(f"The TikTok and YouTube ending says \"{plan['link']}.\" That isn't true until the link is in their Instagram profile, so tell them"
                    + (", and offer.txt says that link is still needed." if re.search(r"still needed", offer, re.I) else "."))
    elif any("other apps" in m for m in made) and "profile" in says:
        look.append("The TikTok and YouTube ending says the link's in their profile. Is it? TikTok only allows one with 1,000 followers or a verified business account. If not, change \"link\" in edit.json.")
    town = re.search(r"(?im)^where:\s*([^\W\d_][\w' -]+)", offer)
    if town:
        says = [v for v, beats in plan["openings"].items() if town[1].strip().lower() in " ".join(str(b.get(k) or "") for b in beats for k in ("title", "say", "words")).lower()]
        if 0 < len(says) < len(plan["openings"]):
            look.append(f"Only opening {' and '.join(says)} says {town[1].strip()}. Put it in all of them or none, or they won't know if it was the opening or the town that worked.")
    versions = [v for v in plan["openings"] if v in made or f"{v} (other apps)" in made]
    on_top, seen = under.words_on_top(folder, versions, picture=True) if versions else ([], None)
    fix += on_top
    if seen:
        sheets.append(seen)
    look += under.same_start(folder)
    covers = [os.path.join(folder, "covers", f"{v}.jpg") for v in plan["openings"] if os.path.exists(os.path.join(folder, "covers", f"{v}.jpg"))]
    if len(covers) > 1:
        row = Image.new("RGB", (len(covers) * 412 + 12, 744), (24, 26, 30))
        for i, c in enumerate(covers):
            row.paste(Image.open(c).convert("RGB").resize((400, 711), Image.LANCZOS), (12 + i * 412, 16))
        row.save(os.path.join(folder, "work", "covers.jpg"), quality=88)
        sheets.append(os.path.join(folder, "work", "covers.jpg"))
    word = (plan.get("word") or "").upper()
    if word:
        for file in ("offer.txt", "your-videos.html", "your-posts.html", "results.html"):
            text = read(folder, file)
            if text and not re.search(rf"\b{re.escape(word)}\b", text):
                fix.append(f"The word is {word} in the videos, but I can't find {word} in {file}. All of them have to match.")
        if not plan.get("get"):
            fix.append("edit.json doesn't say what they get when they type the word. Add \"get\".")
        if len(word) > 10 or " " in word:
            look.append(f"{word} is a lot to type on a phone. One short word works better.")
    if len(plan["openings"]) < 3:
        look.append(("There's only one opening." if len(plan["openings"]) == 1 else "There are only two openings.") + " Three gives them something to compare.")
    spoken = [(f"Opening {v}", " ".join(str(b.get(k) or "") for b in beats for k in ("title", "say", "words"))) for v, beats in plan["openings"].items()]
    spoken += [("The video", " ".join(str(b.get(k) or "") for b in plan.get("rest", []) for k in ("title", "say", "words"))), ("your-posts.html", P.page_words(os.path.join(folder, "your-posts.html"), ("text", "title", "hello", "gift")))]
    for file in sorted(f for f in os.listdir(folder) if f.endswith(".html")):
        blanks = list(dict.fromkeys(re.findall(r"\[[A-Z][^\]\n]{1,40}\]", read(folder, file))))
        if blanks:
            look.append(f"{file} still has {'a blank' if len(blanks) == 1 else 'blanks'} in it: {', '.join(blanks[:4])}.")
    if offer:
        look += claims(spoken, offer)
    else:
        look.append("There's no offer.txt, so I couldn't check what the videos claim.")
    return fix, list(dict.fromkeys(look)), sheets
