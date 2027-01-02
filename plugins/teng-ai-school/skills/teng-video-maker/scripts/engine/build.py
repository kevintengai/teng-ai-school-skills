"""Turns the plan into a finished video: the sound first, then every picture. Part of the locked engine."""
import difflib
import hashlib
import json
import os

import numpy as np
from PIL import Image

from . import draw, looks, plan as P
from .hush import gaps, hush
from .media import FPS, H, RATE, W, Frames, Still, Trouble, Whole, Writer, level, lift, loudness, probe, run, sound, still, write_wav

STEP = RATE // FPS


# sound

def _fade(s, first, last):
    a, b = min(len(s), int(RATE * first)), min(len(s), int(RATE * last))
    if a:
        s[:a] *= np.linspace(0, 1, a)[:, None]
    if b:
        s[-b:] *= np.linspace(1, 0, b)[:, None]
    return s


def _noise(n, seed):
    return np.random.default_rng(seed).standard_normal(n)


def _soften(x, cut):
    """A simple low-pass, done in one go."""
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    return np.fft.irfft(np.fft.rfft(x) / (1 + (f / cut) ** 4), len(x))


def effect(kind, seed=0):
    """Small sounds, made from scratch so nobody has to license them."""
    if kind == "key":
        t = np.arange(int(RATE * 0.045)) / RATE
        n = _noise(len(t), seed)
        s = (n - _soften(n, 1900)) * np.exp(-t / 0.0045) * 0.05 + np.sin(2 * np.pi * (190 + seed % 5 * 9) * t) * np.exp(-t / 0.011) * 0.09
    elif kind == "tap":
        t = np.arange(int(RATE * 0.07)) / RATE
        s = np.sin(2 * np.pi * 150 * t) * np.exp(-t / 0.016) * 0.16 + _noise(len(t), 3) * np.exp(-t / 0.003) * 0.03
    elif kind == "message":
        t = np.arange(int(RATE * 0.34)) / RATE
        one = np.sin(2 * np.pi * 659.3 * t) * np.exp(-t / 0.075)
        u = np.maximum(t - 0.085, 0)
        two = np.where(t > 0.085, np.sin(2 * np.pi * 987.8 * u) * np.exp(-u / 0.085), 0)
        s = (one * 0.10 + two * 0.11) * np.minimum(t / 0.004, 1)
    else:
        t = np.arange(int(RATE * 0.42)) / RATE
        s = _soften(_noise(len(t), 7), 900) * np.sin(np.pi * t / t[-1]) ** 2 * 0.07
    return np.repeat(s[:, None], 2, 1).astype(np.float32)


def only_noise(path, words, most=8.0):
    """Up to eight seconds of a clip where nobody's talking, to learn what the noise sounds like."""
    found, left = [], most
    for a, b in sorted(gaps(words, probe(path)["seconds"]), key=lambda g: g[0] - g[1]):
        if left > 0.1:
            found.append(sound(path, a, min(b - a, left)))
            left -= b - a
    return np.vstack(found) if found else np.zeros((0, 2), np.float32)


def soundtrack(beats, plan, folder, out):
    total = sum(b["frames"] for b in beats) * STEP
    voice, near, fx = (np.zeros((total, 2), np.float32) for _ in range(3))
    at, noisy, talking = 0, [], False
    for b in beats:
        n = b["frames"] * STEP
        if b["voice"]:
            path, cuts = b["voice"]
            s = np.vstack([_fade(sound(path, a, z - a), 0.006, 0.012) for a, z in cuts])
            if b["hush"]:
                s = hush(s, only_noise(path, b.get("around", [])), [(w["start"], w["end"]) for w in b.get("timed", [])], b["hush"])
            db = level(s, RATE)
            loud = np.percentile(db[db > db.max() - 40], 75) if db.max() > -60 else -90
            noisy.append(loud - np.percentile(db, 5))
            s *= 10 ** (np.clip(-20 - loud, -14, 20) / 20) if loud > -70 else 0
            s = _fade(s, 0.008, 0.03)[:n]
            voice[at:at + len(s)] += s
            talking = True
        elif b["sound"] is not False and not probe(b["show"][0])["photo"] and probe(b["show"][0])["sound"] and (b["speed"] == 1 or b["sound"]):
            if b["pace"]:  # the picture waits for people to read, and the sound has to land when it happens
                early = int((b["happens"] - b["pace"][1]) * RATE)
                s = np.vstack([np.zeros((early, 2), np.float32), _fade(sound(b["show"][0], b["show"][1], (n - early) / RATE), 0.04, 0)])
            else:
                s = sound(b["show"][0], b["show"][1], n / RATE)
            if b["hush"]:
                s = hush(s, np.zeros((0, 2), np.float32), None, b["hush"])
            db = level(s, RATE)
            if db.max() > -62:
                s *= 10 ** (np.clip(-27 - np.percentile(db, 90), -20, 14) / 20)
                near[at:at + n] += _fade(s, 0.04, 0.06)[:n]
        if plan.get("effects", True):
            for f, kind in b.get("effects", ()):
                s = effect(kind, f)
                p = at + f * STEP
                if p < total:
                    s = s[: total - p]
                    fx[p:p + len(s)] += s
        at += n
    os.makedirs(os.path.dirname(out), exist_ok=True)
    raw = out + ".raw.wav"
    if talking:
        write_wav(raw, voice)
        chain = "highpass=f=75," + ("afftdn=nr=10:nf=-38:tn=1," if noisy and np.median(noisy) < 24 else "") + "acompressor=threshold=-21dB:ratio=2.6:attack=10:release=170:makeup=1.6"
        made = run(["-loglevel", "error", "-i", raw, "-af", chain, "-f", "f32le", "-ac", "2", "-ar", str(RATE), "pipe:1"]).stdout
        voice = np.frombuffer(made, np.float32).reshape(-1, 2)[:total].copy()
        voice = np.vstack([voice, np.zeros((total - len(voice), 2), np.float32)])
    mix = voice + near * (0.7 if talking else 1.0) + fx
    if plan.get("music"):
        song = os.path.join(folder, plan["music"])
        m = sound(song)
        if len(m) < RATE:
            raise Trouble(f"I couldn't read the music file {plan['music']}.")
        m = np.tile(m, (int(np.ceil(total / len(m))), 1))[:total].copy()
        have, want = 20 * np.log10(np.sqrt((m ** 2).mean()) + 1e-7), -41 if talking else -24
        mix = mix + _fade(m * 10 ** ((want - have) / 20), 0.15, 0.9)
    peak = float(np.abs(mix).max())
    if peak > 0.98:
        mix *= 0.98 / peak
    write_wav(raw, mix)
    goal = -14 if talking or plan.get("music") else -19
    seen = loudness(raw)
    if seen and seen["input_i"] > -60:
        pass2 = (f"loudnorm=I={goal}:TP=-1.5:LRA=11:measured_I={seen['input_i']}:measured_TP={seen['input_tp']}:measured_LRA={seen['input_lra']}"
                 f":measured_thresh={seen['input_thresh']}:offset=0:linear=true,aresample={RATE}")
        run(["-y", "-loglevel", "error", "-i", raw, "-af", pass2, "-ar", str(RATE), "-c:a", "pcm_s16le", out])
    else:
        write_wav(out, mix)
    os.remove(raw)
    return talking


# pictures

def brightness_of(path, at, light=0.0):
    """How much shade white words need on this clip. 1 is a normal clip, lower is a dark one."""
    info = probe(path)
    picture = still(path, min(at + 0.3, max(0.0, info["seconds"] - 0.1)) if not info["photo"] else 0, 160)
    if light > 1:
        picture, light = lift(picture / 255.0, light) * 255, 0
    return float(np.clip((picture[: int(picture.shape[0] * 0.6)].mean() * (1 + 0.35 * light) - 25) / 75, 0.2, 1.0))


def same_words(b):
    """Does the title already say what they're saying? Then captions under it would only repeat it."""
    title, said = [P.plain(w) for w in b["title"].split()], [P.plain(w["text"]) for w in b["timed"]]
    same = [m for m in difflib.SequenceMatcher(None, title, said, autojunk=False).get_matching_blocks() if m.size]
    left = len(said) - (same[-1].b + same[-1].size) if same else len(said)  # what they still say after the title is done
    return sum(m.size for m in same) >= 0.6 * len([w for w in title if w]) and left < 3


def stamp(plan, version, other=False):
    """Changes when something this video really uses changes. Each ending has its own words."""
    ending = {k: v for k, v in (plan.get("ending") or {}).items() if k.endswith("_other") == other or k not in ("say", "voice", "say_other", "voice_other")}
    parts = [plan.get(k) for k in ("look", "accent", "paper", "behind", "brand", "link" if other else "word", "get", "music", "effects", "rest")] + [ending, plan["openings"].get(version)]
    used = json.dumps(parts, ensure_ascii=False)
    turned = {k: v for k, v in (plan.get("turn") or {}).items() if os.path.basename(k) in used}
    if turned:
        parts.append(turned)
    return hashlib.md5(json.dumps(parts, sort_keys=True).encode()).hexdigest()


UNDER = 0.62  # how far down a product stands when giant letters are over it


def stands_low(b, look):
    """In `loud`, the first line is so big that it lands on a product that's shown whole. So the line stays small, and the product goes under it."""
    return bool(look.name == "loud" and b["title"] and b["where"] == "high" and not b["also"] and not b["focus"] and (b["whole"] or probe(b["show"][0])["clear"]))


def scene_for(b, look, plan, other=False):
    """The look's drawing for one moment."""
    b["effects"], b["low"] = [], stands_low(b, look)
    if b["part"] == "ending":
        word, get = plan.get("word", ""), plan.get("get", "the link")
        if other or not word:
            link = plan.get("link") or "Ask me in the comments"
            return look.ending(word, get, b["frames"], link=link)
        t0, per = 15, 3
        done = t0 + len(word) * per + 9
        b["effects"] = [(0, "swoosh")] + [(t0 + i * per, "key") for i in range(len(word))] + [(done, "tap"), (done + 9, "message")]
        return look.ending(word, get, b["frames"])
    if b["title"] and b["also"]:  # a split screen: the words go on the seam, so they miss both pictures
        talk = b.get("timed") and not same_words(b)
        parts, _ = look.tell(b["title"], b["frames"], "high" if talk else "seam", now=True)
        if talk:
            parts += look.say(P.to_frames(P.groups(b["timed"], look.say_chars, look.say_words), b["frames"]), "seam")[0]
        return looks.Scene(parts)
    if b["title"]:
        scene = look.opening(b["title"], b["frames"], face=b["talks"] or b["face"] or b["low"], at=b["where"], bright=brightness_of(b["show"][0], b["show"][1], b["light"]))
        if b.get("timed") and not same_words(b):
            parts, shade = look.say(P.to_frames(P.groups(b["timed"], look.say_chars, look.say_words), b["frames"]), "high" if b["where"] == "low" and scene.page is None else "low" if scene.page is None else "floor")
            scene.parts += parts
            scene.under = shade if scene.page is None else None
        if scene.page is not None:
            b["effects"] = [(max(0, b["frames"] - 15), "swoosh")]
        return scene
    at = "seam" if b["also"] and b["at"] == "low" else b["at"]
    if b["words"]:
        parts, shade = look.tell(b["words"], b["frames"], at)
    elif b.get("timed"):
        parts, shade = look.say(P.to_frames(P.groups(b["timed"], look.say_chars, look.say_words), b["frames"]), at)
    else:
        parts, shade = [], None
    return looks.Scene(parts, shade=shade)


class Chain:
    """Several stretches of the same clip, one after the other, so the picture skips the same pauses the voice does."""

    def __init__(self, make, cuts, count):
        lengths, used = [], 0
        for i, (a, z) in enumerate(cuts):
            stop = count if i == len(cuts) - 1 else min(count, int(round(sum(y - x for x, y in cuts[:i + 1]) * FPS)))
            lengths.append(max(0, stop - used))
            used = max(used, stop)
        self.todo = [(a, n) for (a, _), n in zip(cuts, lengths) if n]
        self.make, self.now, self.left, self.cut, self.short = make, None, 0, 0, 0
        self.info = None

    def next(self):
        if not self.left:
            if self.now:
                self.close()
                self.cut += 1
            a, self.left = self.todo.pop(0)
            self.now = self.make(a, self.left)
            self.info = self.now.info
        self.left -= 1
        return self.now.next()

    def close(self):
        if self.now:
            self.short += self.now.short
            self.now.close()
            self.now = None


def readers(b, scene, look):
    """Open the clip (or two) for one moment, at the sizes it needs."""
    path, start, _ = b["show"]
    cuts = b["voice"][1] if b["talks"] and len(b["voice"][1]) > 1 else None
    info = probe(path)
    if b["also"]:
        rects = look.split()
        _, top, bottom, _ = rects
        size = lambda r: (int(r[2] * 1.05) // 2 * 2, int(r[3] * 1.05) // 2 * 2)
        two = b["also"]
        below = lambda a, n: Still(two[0], size(bottom), b["focus2"], look.behind, light=b["light"]) if probe(two[0])["photo"] else Frames(two[0], a, n, size(bottom), b["focus2"], 1.0, b["light"])
        above = Still(path, size(top), b["focus"] or (0.5, 0.5), look.behind, light=b["light"]) if info["photo"] else Frames(path, start, b["frames"], size(top), b["focus"] or (0.5, 0.5), b["speed"], b["light"], b["pace"])
        return above, Chain(below, cuts, b["frames"]) if cuts else below(two[1], b["frames"]), rects
    wide = W
    if scene.page is not None:
        shapes = [scene.panel(f) for f in range(0, b["frames"], 4)]
        need = max(min(p[2], W) / max(1, min(p[3], H - p[1])) for p in shapes)
        wide = int(min(H * need, info["w"] * H / info["h"])) // 2 * 2
        wide = max(W, wide)
    if info["photo"]:
        return Still(path, (wide, H), b["focus"] or (0.5, 0.5), look.behind, b["whole"], UNDER if b.get("low") else None, b["light"]), None, None
    if b["whole"]:
        return Whole(path, start, b["frames"], b["speed"], b["light"], b["pace"], UNDER if b.get("low") else None), None, None
    whole = lambda a, n: Frames(path, a, n, (wide, H), b["focus"] or ((0.5, 0.42) if b["talks"] else (0.5, 0.5)), b["speed"], b["light"], b["pace"])
    return Chain(whole, cuts, b["frames"]) if cuts else whole(start, b["frames"]), None, None


def anchor(b, scene):
    """The spot that stays put when the picture is cropped or zoomed. Faces sit a little higher when they're in a card, so there's room for words."""
    if b["focus"]:
        return 0.5 if not b["talks"] else b["focus"][0], b["focus"][1]
    if b["part"] == "ending":  # a bit lower, so the comment and the reply don't land on it
        _, _, w, h, _, _ = scene.panel(999)
        spare = H - min(H, W * h / w)
        return 0.5, max(0.0, 0.5 - 110 / spare) if spare > 1 else 0.5
    if b.get("low"):
        return 0.5, UNDER
    if probe(b["show"][0])["clear"]:
        return 0.5, 0.34  # a cut-out product grows from its own middle, so its top never gets sliced
    if not b["talks"]:
        return 0.5, 0.5
    return (0.5, 0.66) if scene.page is not None else (0.5, 0.46)


def blend(scene, reader):
    """If a clip's plain background is almost the page color, use the clip's color for the page, so no edge shows."""
    plain = getattr(reader, "plain", None)
    if plain and scene.page is not None and max(abs(a - b) for a, b in zip(plain, scene.page)) < 16:
        scene.page = plain


def picture_at(b, scene, look, f, words=True):
    """One picture of a moment, drawn straight from the plan. Without the words, it shows what's under them."""
    last = probe(b["show"][0])["seconds"] - 0.2
    now = dict(b, frames=1, pace=None, show=(b["show"][0], min(P.clip_time(b, f), last) if last > 0 else 0.0, None))
    if b["talks"]:
        t = f / FPS
        for a, z in b["voice"][1]:
            if t <= z - a:
                break
            t -= z - a
        now["voice"] = (b["voice"][0], [(a + t, z)])
        if b["also"]:
            now["also"] = (b["also"][0], a + t, None)
        else:
            now["show"] = (b["show"][0], a + t, None)
    r, two, rects = readers(now, scene, look)
    image = r.next()
    blend(scene, r)
    drawn = scene if words else looks.Scene(page=scene.page, panel=scene.panel)
    picture = draw.paint(drawn, image, f, b["zoom"], anchor(b, scene), two.next() if two else None, rects, 1.0, (0.5, 0.46))
    for x in (r, two):
        if x:
            x.close()
    return picture


def preview(folder, version, other=False, width=216):
    """A quick storyboard of one version, drawn straight from the plan. Takes a few seconds."""
    from concurrent.futures import ThreadPoolExecutor
    plan = P.load(folder)
    look = make_look(plan)
    beats = P.beats(plan, version, folder, P.load_heard(folder), other)
    jobs = []
    for b in beats:
        scene, n = scene_for(b, look, plan, other), b["frames"]
        at = [0, int(n * 0.55), n - 3] if b["part"] == "opening" and b["title"] else [int(n * 0.5), n - 2] if b["part"] == "ending" else [int(n * 0.3), int(n * 0.8)] if b["say"] else [int(n * 0.6)]
        if b["happens"] is not None:  # right before it happens, the middle of it, and the end
            k = int(b["happens"] * FPS)
            at = sorted({min(at[0], k - 1), k - 1, min(n - 2, k + (n - k) // 3), n - 2})
        jobs += [(b, scene, f) for f in at]

    def one(job):
        b, scene, f = job
        return picture_at(b, scene, look, f).resize((width, width * H // W), Image.LANCZOS)

    with ThreadPoolExecutor(4) as pool:
        cells = list(pool.map(one, jobs))
    cols = min(len(cells), 9)
    rows = -(-len(cells) // cols)
    sheet = Image.new("RGB", (cols * (width + 8) + 8, rows * (width * H // W + 8) + 8), (138, 143, 152))
    for i, c in enumerate(cells):
        sheet.paste(c, (8 + i % cols * (width + 8), 8 + i // cols * (c.height + 8)))
    os.makedirs(os.path.join(folder, "work"), exist_ok=True)
    out = os.path.join(folder, "work", f"storyboard {version}{' (other apps)' if other else ''}.jpg")
    sheet.save(out, quality=88)
    return out, sum(b["frames"] for b in beats) / FPS


def make_look(plan):
    name = plan.get("look", "loud")
    if name not in looks.LOOKS:
        raise Trouble(f"I don't have a look called {name}. I have {', '.join(looks.LOOKS)}.")
    return looks.LOOKS[name](plan.get("accent"), plan.get("brand", ""), plan.get("paper"), plan.get("behind"))


def swap_in(new, old, name):
    """Put the new video where the old one was. Windows says no while somebody's still watching the old one."""
    try:
        if os.path.exists(new):
            os.replace(new, old)
    except PermissionError:
        raise Trouble(f"{name}.mp4 is open in another window, so I can't save over it. Close that video, and make it again.")


def render(folder, version, other=False, threads=0, say=print):
    plan = P.load(folder)
    look = make_look(plan)
    beats = P.beats(plan, version, folder, P.load_heard(folder), other)
    scenes = [scene_for(b, look, plan, other) for b in beats]
    name = version + (" (other apps)" if other else "")
    work = os.path.join(folder, "work")
    os.makedirs(work, exist_ok=True)
    os.makedirs(os.path.join(folder, "videos"), exist_ok=True)
    wav = os.path.join(work, f"{name}.wav")
    talking = soundtrack(beats, plan, folder, wav)
    target = os.path.join(folder, "videos", f"{name}.mp4")
    temp = os.path.join(work, f"{name}.part.mp4")
    swap_in(target, target, name)  # find out now, and not after all that work
    writer = Writer(temp, wav, threads)
    total, done, warn, before = sum(b["frames"] for b in beats), 0, [], None
    record = []
    for b, scene in zip(beats, scenes):
        one, two, rects = readers(b, scene, look)
        photo = probe(b["show"][0])["photo"]
        base = b["zoom"]
        if b["talks"] and not b["also"]:
            if before and before[0] == b["show"][0] and before[1] == base:
                base *= 1.11
            before = (b["show"][0], base)
        else:
            before = None
        push = 0.0 if b["hold"] else 0.11 if photo else 0.025 if b["talks"] else 0.055
        for f in range(b["frames"]):
            k = f / max(1, b["frames"] - 1)
            image = one.next()
            if not f:
                blend(scene, one)
            jump = 1.09 if b["talks"] and not b["also"] and getattr(one, "cut", 0) % 2 else 1.0
            zoom = base * (1 + push * k) * jump
            picture = draw.paint(scene, image, f, zoom, anchor(b, scene), two.next() if two else None, rects, 1 + 0.02 * k, (0.5, 0.46))
            writer.add(picture.tobytes())
            done += 1
            if done % 90 == 0:
                say(f"{name}: {done * 100 // total}%")
        for r in (one, two):
            if r:
                if r.short > 6:
                    warn.append(f"{b['what']}: {os.path.basename(r.info['path'])} ran out {r.short / FPS:.1f} seconds early, so its last picture is held. If it looks stuck, start the clip earlier or make this moment shorter.")
                r.close()
        if b["pace"] and b["pace"][0] > 0.6:
            warn.append(f"{b['what']}: {os.path.basename(b['show'][0])} only has {b['pace'][1]:.1f} seconds before it happens, so it waits on its first picture for {b['pace'][0]:.1f} seconds. If that looks stuck, use a clip that starts earlier.")
        record.append(dict(part=b["part"], start=(done - b["frames"]) / FPS, seconds=b["frames"] / FPS, show=os.path.basename(b["show"][0]), talks=b["talks"], happens=b["happens"],
                           text=(b["title"] or b["words"] or b["say"] or "").replace("*", ""), said=((b["say"] or b["title"] or "") if b["voice"] else "").replace("*", ""), kind="title" if b["title"] else "words" if b["words"] else "say" if b["say"] else "",
                           boxes=[[round(v) for v in p.box] + [p.at] for p in scene.parts if getattr(p, "box", None)]))
    writer.finish()
    swap_in(temp, target, name)
    os.remove(wav)
    with open(os.path.join(work, f"{name}.json"), "w", encoding="utf-8") as f:
        json.dump(dict(version=version, other=other, stamp=stamp(plan, version, other), seconds=total / FPS, talking=talking, word=plan.get("word", ""), moments=record, warnings=warn), f, indent=1, ensure_ascii=False)
    say(f"{name}: done, {total / FPS:.1f} seconds")
    for w in warn:
        say("  " + w)
    return target


def cover(folder, version):
    """The still people see on the profile, with the opening line fully drawn."""
    plan = P.load(folder)
    look = make_look(plan)
    first = P.beats(plan, version, folder, {})[0]
    chosen = plan.get("cover")
    if isinstance(chosen, dict):
        chosen = chosen.get(version)
    path, at, _ = P.spot(chosen, folder, "cover") if chosen else (first["show"][0], first["show"][1] + first["secs"] * 0.45, None)
    text = first["title"] or first["words"] or first["say"] or ""
    two = None if chosen or not first["also"] else (first["also"][0], first["also"][1] + first["secs"] * 0.45, None)
    b = dict(first, show=(path, at, None), frames=1, pace=None, also=two, talks=first["talks"] and not two)
    b["low"] = stands_low(b, look)
    scene = looks.Scene(look.tell(text, 60, "seam", now=True)[0]) if two else look.opening(text, 60, still=True, face=first["talks"] or first["face"] or b["low"], at=first["where"], bright=brightness_of(path, at, first["light"]))
    r, second, rects = readers(b, scene, look)
    image = r.next()
    blend(scene, r)
    picture = draw.paint(scene, image, 0, first["zoom"], anchor(dict(first, low=b["low"]), scene), second.next() if second else None, rects, 1.0, (0.5, 0.46))
    for x in (r, second):
        if x:
            x.close()
    os.makedirs(os.path.join(folder, "covers"), exist_ok=True)
    out = os.path.join(folder, "covers", f"{version}.jpg")
    picture.save(out, quality=93)
    return out
