"""Writes down everything that was said, with times, then finds the best take of every line. Part of the locked engine."""
import difflib
import json
import os
import re

import numpy as np

from .hush import behind
from .media import CLIP, SOUND, Trouble, level, probe, sound
from .plan import plain

NUMBERS = set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen "
              "twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million first second third half".split())


def natural(name):
    return [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", name)]


def clip_files(folder):
    place = os.path.join(folder, "clips")
    if not os.path.isdir(place):
        raise Trouble("There's no folder called clips here yet. Make one, and put the phone videos in it.")
    files = sorted((f for f in os.listdir(place) if f.lower().endswith(CLIP + SOUND) and not f.startswith(".")), key=natural)
    if not files:
        raise Trouble("The clips folder is empty. Copy the videos from the phone into it.")
    return [os.path.join(place, f) for f in files]


def model(size="base.en", get=False):
    """Load the listener. It only downloads one when `get` is on, and that needs a yes from the person first."""
    try:
        from faster_whisper import WhisperModel
    except ModuleNotFoundError:
        raise Trouble("The part that listens isn't set up yet. Run the setup first (references/setup.md).")
    except (ImportError, OSError) as e:
        raise Trouble(f"The part that listens won't start on this computer. Run the setup again (references/setup.md). It said: {e}")
    import logging
    import ctranslate2
    logging.disable(logging.WARNING)
    ctranslate2.set_log_level(logging.ERROR)
    mine = os.path.join(os.path.expanduser("~"), "teng-video-tools", "models")
    home = os.environ.get("TENG_MODELS") or (mine if os.path.isdir(mine) else None)
    local = os.path.join(home, size) if home else ""
    threads = max(2, min(8, (os.cpu_count() or 4) - 1))

    def here():
        return bool(local) and os.path.exists(os.path.join(local, "model.bin"))

    if get and not here():
        from faster_whisper.utils import download_model
        local = os.path.join(mine, size)
        download_model(size, output_dir=local)
    why = ""
    for kind in ("int8", "auto"):  # the first one is quick, and some laptops can't do it
        try:
            return WhisperModel(local if here() else size, device="cpu", compute_type=kind, cpu_threads=threads, local_files_only=True)
        except (OSError, ValueError, RuntimeError) as e:
            why = e
    if here():
        raise Trouble(f"The part that listens won't start on this computer. Run the setup again (references/setup.md). It said: {why}")
    how_big = {"base.en": "150 MB", "base": "150 MB", "small.en": "490 MB", "small": "490 MB"}.get(size, "big")
    raise Trouble(f"The part that listens ({size}) isn't on this computer yet. "
                  + ("Run the setup first (references/setup.md)." if size == "base.en" else f"It's a {how_big} download, so ask first. Then run this again and add --download."))


def made_up(part):
    """In the quiet after the last word, the listener makes things up, like "thank you for watching." It gives itself away.
    It isn't sure, in a piece too short to be a line, or it's more words than anybody could say in that time."""
    long = part.end - part.start
    return (part.avg_logprob < -1.0 and (part.no_speech_prob > 0.85 or long < 1.5)) or len(part.words or []) > 4 + 7 * long


def hear(path, ears, language=None, hint=""):
    """Every word in one clip, with times."""
    audio = sound(path, rate=16000, channels=1)[:, 0]
    if len(audio) < 1600:
        return []
    db = level(audio, 16000)
    if np.percentile(db, 95) < -52:
        return []
    audio = audio * min(20.0, 0.2 / (np.sqrt(np.mean(audio[np.abs(audio) > np.percentile(np.abs(audio), 70)] ** 2)) + 1e-6))
    # One steady try. Left alone, it thinks a line read three times is a mistake, and starts guessing.
    parts, _ = ears.transcribe(np.clip(audio, -1, 1).astype(np.float32), language=language, beam_size=5, word_timestamps=True, vad_filter=True,
                               vad_parameters=dict(min_silence_duration_ms=300, speech_pad_ms=160), condition_on_previous_text=False, initial_prompt=hint or None,
                               temperature=0, compression_ratio_threshold=None)
    words = []
    for part in parts:
        if made_up(part):
            continue
        for w in part.words or []:
            if w.probability > 0.05 and w.word.strip():
                words.append(dict(text=w.word.strip(), start=round(float(w.start), 3), end=round(float(w.end), 3), sure=round(float(w.probability), 2)))
    return words


def split(words, gap=0.45):
    parts, now = [], []
    for w in words:
        if now and w["start"] - now[-1]["end"] > gap:
            parts.append(now)
            now = []
        now.append(w)
    if now:
        parts.append(now)
    return [dict(start=p[0]["start"], end=p[-1]["end"], text=" ".join(w["text"] for w in p), words=p) for p in parts]


def settings(folder):
    """What the last listen used, so the next steps don't have to be told again."""
    path = os.path.join(folder, "work", "heard.json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        kept = json.load(f)
    return {k: kept.get(k) for k in ("language", "better")}


def noise_note(clip):
    """What to do about a fan or a TV behind somebody's voice. Only this can tell, because it knows when they're talking."""
    gap = clip.get("behind")
    if gap is None or gap >= 22:
        return ""
    return f"something's on behind the voice, like a fan or a TV. Put \"hush\": {1 if gap < 18 else 0.5} on the lines from this clip"


def listen(folder, size="base.en", language=None, hint="", say=print, again=False, get=False):
    """Listen to every clip that changed since last time. Saves work/heard.json and work/heard.txt."""
    files = clip_files(folder)
    work = os.path.join(folder, "work")
    os.makedirs(work, exist_ok=True)
    path = os.path.join(work, "heard.json")
    old = {}
    if os.path.exists(path) and not again:
        with open(path, encoding="utf-8") as f:
            old = json.load(f).get("clips", {})
    clips, ears = {}, None
    for f in files:
        name, stamp = os.path.basename(f), [os.path.getsize(f), int(os.path.getmtime(f)), size]
        if name in old and old[name].get("stamp") == stamp:
            clips[name] = old[name]
            continue
        info = probe(f)
        words, gap = [], None
        if info["sound"]:
            ears = ears or model(size, get)
            say(f"Listening to {name}, {info['seconds']:.0f} seconds")
            words = hear(f, ears, language, hint)
            gap = behind(f, [(w["start"], w["end"]) for w in words], info["seconds"])
        clips[name] = dict(seconds=round(info["seconds"], 2), stamp=stamp, behind=gap if gap is None else round(gap, 1), parts=split(words))
        if noise_note(clips[name]):
            say(f"{name}: {noise_note(clips[name])}")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dict(clips=clips, language=language, better=size.startswith("small")), f, ensure_ascii=False, indent=0)
    lines = []
    for name, c in clips.items():
        lines.append(f"{name}  ({c['seconds']:.1f} seconds)" + ("" if c["parts"] else "  nobody talks in this one") + (f"  {noise_note(c)}" if noise_note(c) else ""))
        lines += [f"  {p['start']:7.2f} to {p['end']:7.2f}  {p['text']}" for p in c["parts"]]
        lines.append("")
    with open(os.path.join(work, "heard.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return clips


def same(a, b):
    if a == b:
        return True
    if (a.isdigit() and (b.isdigit() or b in NUMBERS)) or (b.isdigit() and a in NUMBERS):
        return True
    return len(a) > 3 and len(b) > 3 and difflib.SequenceMatcher(None, a, b).ratio() > 0.78


def match(script, heard):
    """How much of a line was said, in order. Gives back (words found, place of the last one)."""
    row = [0] * (len(heard) + 1)
    for s in script:
        new = [0]
        for j, h in enumerate(heard):
            new.append(row[j] + 1 if same(s, h) else max(row[j + 1], new[j]))
        row = new
    return row


def tries(line, clips):
    """Every attempt at one line, in the order it was filmed."""
    script = [p for p in (plain(w) for w in re.split(r"[\s\-–—]+", line.replace("*", ""))) if p]
    n, out = len(script), []
    for c, (name, clip) in enumerate(clips.items()):
        words = [w for p in clip["parts"] for w in p["words"]]
        said = [plain(w["text"]) for w in words]
        begins = [i for i in range(len(said)) if same(script[0], said[i]) or (n > 1 and same(script[1], said[i]) and (i == 0 or not same(script[0], said[i - 1])))]
        for k, i in enumerate(begins):
            far = min(len(said), i + int(n * 1.5) + 4)
            row = match(script, said[i:far])
            best = None
            for j in range(1, far - i + 1):
                if row[j] == 0:
                    continue
                gap = max([words[x + 1]["start"] - words[x]["end"] for x in range(i, i + j - 1)] or [0])
                score = 2 * row[j] / (n + j) - (0.12 if gap > 1.1 else 0) + (0.03 if same(script[-1], said[i + j - 1]) else 0)
                if best is None or score > best[0] + 1e-9:
                    best = (score, j, row[j])
            opens = same(script[0], said[i]) and (n < 2 or (i + 1 < len(said) and same(script[1], said[i + 1])))
            if best and best[2] >= max(1, min(2, n)) and (opens or best[0] >= 0.62):
                score, j, hits = best
                out.append(dict(clip=name, order=(c, words[i]["start"]), first=i, last=i + j - 1, score=round(score, 3), full=hits / n >= 0.86 and same(script[-1], said[i + j - 1]) or hits == n,
                                text=" ".join(w["text"] for w in words[i:i + j]), start=words[i]["start"], end=words[i + j - 1]["end"]))
    out.sort(key=lambda t: -t["score"])
    kept = []
    for t in out:
        if not any(t["clip"] == k["clip"] and t["first"] <= k["last"] and k["first"] <= t["last"] for k in kept):
            kept.append(t)
    return sorted((t for t in kept if t["score"] > 0.3), key=lambda t: t["order"])


def quiet_spots(db, bar, least=16):
    """Every stretch of silence, as (start, end) in hundredths of a second."""
    out, start = [], None
    for k, v in enumerate(np.append(db, 99)):
        if v < bar and start is None:
            start = k
        elif v >= bar and start is not None:
            if k - start >= least:
                out.append((start, k))
            start = None
    return out


def edges(path, words, first, last, pause=0.34):
    """Where to cut, so no word gets chopped. Soft sounds in the middle of a word are short, so only a real silence counts.
    Long pauses inside the line come out too."""
    lo = max(0.0, words[first]["start"] - 1.0)
    hi = words[last]["end"] + 1.4
    db = level(sound(path, lo, hi - lo, 16000, 1), 16000)
    db = np.convolve(np.pad(db, 1, mode="edge"), np.ones(3) / 3, "valid")
    floor, top = np.percentile(db, 8), np.percentile(db, 92)
    bar = min(floor + 9, floor + 0.3 * (top - floor))
    spots = [(lo + a / 100, lo + b / 100) for a, b in quiet_spots(db, bar)]
    if last + 1 < len(words) and words[last + 1]["start"] - words[last]["end"] < 0.12:
        tail, extra = plain(words[last]["text"]), plain(words[last + 1]["text"])
        if extra and len(extra) < len(tail) and difflib.SequenceMatcher(None, extra, tail[-len(extra):]).ratio() >= 0.5:
            last += 1  # the end of a word, written down as a word of its own
    a, z = words[first]["start"], words[last]["end"]
    before = words[first - 1]["end"] if first else lo
    after = next((w["start"] for w in words[last + 1:] if w["sure"] >= 0.3 and w["end"] - w["start"] >= 0.04), hi)
    come_in = [e for s, e in spots if e <= a + 0.20 and e > before - 0.15]
    start = come_in[-1] - 0.045 if come_in else max(before, a - 0.06)
    go_out = [s for s, e in spots if s >= z - 0.10 and (s < after + 0.12)]
    end = go_out[0] + 0.075 if go_out else min(after - 0.01, z + 0.14) if after < hi else z + 0.25
    cuts, now = [], max(0.0, start)
    for s, e in spots:
        if s > now + 0.25 and e < end - 0.2 and e - s > pause:
            cuts.append((round(now, 2), round(s + 0.07, 2)))
            now = e - 0.05
    cuts.append((round(now, 2), round(end, 2)))
    return cuts


def find_takes(folder, plan, clips, say=print):
    """Fill in the sound for every spoken line that doesn't have one. Changes the plan, and gives back a report."""
    report, missing = [], []
    spoken = [b for v in plan["openings"].values() for b in v] + list(plan.get("rest", [])) + ([plan["ending"]] if plan.get("ending") else [])
    for b in spoken:
        for key, text in (("voice", b.get("say")), ("voice_other", b.get("say_other"))):
            if not text or b.get(key):
                continue
            found = tries(text, clips)
            good = [t for t in found if t["full"]]
            line = text.replace("*", "")
            if not good:
                missing.append(dict(line=line, closest=max(found, key=lambda t: t["score"])["text"] if found else ""))
                continue
            best = max(t["score"] for t in good)
            pick = [t for t in good if t["score"] >= best - 0.07][-1]
            path = os.path.join(folder, "clips", pick["clip"])
            words = [w for p in clips[pick["clip"]]["parts"] for w in p["words"]]
            cuts = edges(path, words, pick["first"], pick["last"])
            b[key] = f"clips/{pick['clip']}@" + "+".join(f"{a:.2f}-{z:.2f}" for a, z in cuts)
            report.append(dict(line=line, tries=len(found), used=found.index(pick) + 1, clip=pick["clip"], at=pick["start"], heard=pick["text"],
                               dropped=[t["text"] for t in found if t is not pick], pauses=len(cuts) - 1))
    return report, missing
