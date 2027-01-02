"""Reads edit.json and works out what happens on every frame. Part of the locked engine."""
import difflib
import json
import os
import re

from .media import FPS, TURNS, Trouble, full_path, from_iphone, probe

KEYS = {"title", "say", "say_other", "words", "voice", "voice_other", "show", "also", "secs", "at", "focus", "focus2", "zoom", "speed", "sound", "light", "hold", "whole", "face", "happens", "hush"}
TOP_KEYS = {"look", "accent", "paper", "behind", "brand", "word", "get", "link", "openings", "rest", "ending", "cover", "music", "effects", "turn", "note"}


def load(folder):
    path = os.path.join(folder, "edit.json")
    if not os.path.exists(path):
        raise Trouble("There's no edit.json in this folder yet.")
    try:
        with open(path, encoding="utf-8-sig") as f:
            plan = json.load(f)
    except json.JSONDecodeError as e:
        raise Trouble(f"edit.json has a typo on line {e.lineno}: {e.msg}.")
    turns(plan, folder)
    odd = set(plan) - TOP_KEYS
    if odd:
        raise Trouble(f"edit.json has something I don't know: {', '.join(sorted(odd))}. I know {', '.join(sorted(TOP_KEYS))}.")
    if not plan.get("openings"):
        raise Trouble("edit.json needs at least one opening.")
    return plan


def peek(folder):
    """The plan, if there's one yet. Looking at the clips works without it."""
    try:
        return load(folder)
    except Trouble:
        return {}


def turns(plan, folder):
    """Remember which clips are lying on their side, and which way to turn them: {"clips/IMG_0412.mov": "right"}."""
    TURNS.clear()
    asked = plan.get("turn") or {}
    if not isinstance(asked, dict):
        raise Trouble("In edit.json, \"turn\" needs the name of the clip, like \"turn\": {\"clips/IMG_0412.mov\": \"right\"}.")
    for name, way in asked.items():
        places = [os.path.join(folder, name), os.path.join(folder, "clips", os.path.basename(name))]
        path = next((x for x in places if os.path.exists(x)), None)
        if not path:
            raise Trouble(f"edit.json says to turn {name}, and I can't find it. Check the name.")
        quarter = {"right": 1, "over": 2, "left": 3}.get(str(way).strip().lower())
        if quarter is None:
            try:
                quarter = round(float(way) / 90) % 4
            except (TypeError, ValueError):
                raise Trouble(f"I can turn {name} \"right\", \"left\" or \"over\", and edit.json says \"{way}\".")
        TURNS[full_path(from_iphone(path))] = quarter


def page_words(path, keys=None):
    """What somebody wrote in the top part of one of the pages, like your-posts.html. Not the design, and not the notes."""
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        text = f.read()
    if "const page" not in text:
        return ""
    text = re.sub(r"(?m)(^|\s)//.*$", "", text.split("const page", 1)[1].split("</script>", 1)[0])
    quoted = r"\"(?:[^\"\\]|\\.)*\"|`(?:[^`\\]|\\.)*`|'(?:[^'\\]|\\.)*'"
    found = re.findall(rf"\b(?:{'|'.join(keys)})\s*:\s*({quoted})" if keys else f"({quoted})", text)
    return "\n".join(q[1:-1].replace("\\n", "\n").replace('\\"', '"') for q in found)


def spot(text, folder, what):
    """'clips/a.mov@3.2-5.9' becomes (path, start, end). The end can be left off."""
    found = re.fullmatch(r"(.+?)(?:@([\d.]+)(?:-([\d.]+))?)?", str(text).strip())
    path = from_iphone(os.path.join(folder, found[1]) if not os.path.isabs(found[1]) else found[1])
    info = probe(path)
    start = float(found[2] or 0)
    end = float(found[3]) if found[3] else None
    if not info["photo"] and start >= info["seconds"]:
        raise Trouble(f"{what}: {found[1]} is only {info['seconds']:.1f} seconds long, so it can't start at {start}.")
    if end is not None and end <= start:
        raise Trouble(f"{what}: the end ({end}) has to come after the start ({start}).")
    return path, start, min(end, info["seconds"]) if end and not info["photo"] else end


def voice_spot(text, folder, what):
    """Like spot, but the sound can skip the pauses: 'clips/a.mov@1.2-2.5+3.1-4.4'. Gives back (path, [(start, end), ...])."""
    first, *more = str(text).strip().split("+")
    path, start, end = spot(first, folder, what)
    cuts = [(start, end if end is not None else probe(path)["seconds"])]
    for m in more:
        a, b = (float(x) for x in m.split("-"))
        cuts.append((a, min(b, probe(path)["seconds"])))
    return path, cuts


def on_the_cut(words, cuts):
    """Move word times from the clip to the cut version, where the pauses are gone."""
    out = []
    for w in words:
        gone = 0.0
        for (a, b), (c, _) in zip(cuts, cuts[1:]):
            if w["start"] >= c - 0.05:
                gone += c - b
        out.append(dict(w, start=w["start"] - cuts[0][0] - gone, end=w["end"] - cuts[0][0] - gone))
    return out


def plain(word):
    return re.sub(r"[^a-z0-9]", "", word.lower().replace("’", "'"))


def reading_time(text, title=False):
    n = len(text.split())
    return max(2.3, 1.0 + 0.30 * n) if title else max(1.9, 0.8 + 0.29 * n)


def read_first(plan, b, text, voice, other):
    """For a moment where people read, and then something happens. How long they get before it does, in seconds."""
    if voice:
        return sum(z - a for a, z in voice[1]) + 0.3
    if b["part"] != "ending":
        return reading_time(text, bool(b.get("title")))
    word, get = plan.get("word") or "", plan.get("get") or ""
    if other or not word:
        return max(2.2, 0.6 + 0.27 * len(f"{get} {plan.get('link') or 'Ask me in the comments'}".split()))
    return max((38 + 3 * len(word)) / FPS + 1.2, 0.6 + 0.27 * len(f"Type {word} and I'll send you {get}".split()))


def pace_of(b, show, before, what):
    """Line a clip up, so it happens right after people are done reading. Gives back (where the clip starts, its pace, how long it goes on)."""
    info, when = probe(show[0]), float(b["happens"])
    if info["photo"]:
        raise Trouble(f"{what}: nothing happens in a photo, so \"happens\" needs a clip.")
    if not show[1] <= when < info["seconds"] - 0.1:
        raise Trouble(f"{what}: \"happens\" is the second in the clip when it happens. {os.path.basename(show[0])} goes from {show[1]:g} to {info['seconds']:.1f} here, so {when:g} doesn't fit.")
    after = (min(show[2], info["seconds"]) if show[2] and show[2] > when else min(info["seconds"], when + 1.8)) - when
    if b.get("secs"):
        before = max(0.5, float(b["secs"]) - after)
    lead = when - show[1]
    if lead >= before:
        return when - before, None, before, after
    slow = min(1.0, max(0.5, lead / before))  # the part before it plays slower. If that isn't enough, it waits on its first picture
    return show[1], (max(0.0, before - lead / slow), lead, slow), before, after


def clip_time(b, f):
    """Where we are in the clip, f pictures into a moment."""
    t = f / FPS
    if not b["pace"]:
        return b["show"][1] + t * b["speed"]
    wait, until, slow = b["pace"]
    t = max(0.0, t - wait) * slow
    return b["show"][1] + (t if t < until else until + (t - until) / slow)


def timed_words(say, heard, start, end):
    """Give every written word a time, using what was heard. Spelling comes from the script, timing comes from the voice."""
    written = []
    star = False
    for raw in say.split():
        starts, ends = raw.startswith("*"), raw.rstrip(".,!?;:\"”").endswith("*")
        star = star or starts
        written.append([raw.replace("*", ""), star or "*" in raw, None, None])
        if ends:
            star = False
    heard = [w for w in heard if w["end"] > start + 0.02 and w["start"] < end - 0.02]
    a, b = [plain(w[0]) for w in written], [plain(w["text"]) for w in heard]
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            for i, j in zip(range(i1, i2), range(j1, j2)):
                written[i][2], written[i][3] = heard[j]["start"], heard[j]["end"]
        elif tag == "replace":
            t0, t1, n = heard[j1]["start"], heard[j2 - 1]["end"], i2 - i1
            for k, i in enumerate(range(i1, i2)):
                written[i][2], written[i][3] = t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n
    last = start
    for i, w in enumerate(written):
        if w[2] is None:
            j = next((k for k in range(i, len(written)) if written[k][2] is not None), None)
            stop = written[j][2] if j is not None else end
            n = (j or len(written)) - i
            w[2], w[3] = last, last + max(0.05, (stop - last) / max(1, n))
        w[2] = min(max(w[2], last if i else start), end)
        w[3] = min(max(w[3], w[2] + 0.04), end)
        last = w[3]
    return [dict(text=w[0], star=w[1], start=w[2] - start, end=w[3] - start) for w in written]


def groups(words, chars, most):
    """Cut the words into short captions that follow how the person talks."""
    out, now = [], []
    for i, w in enumerate(words):
        now.append(w)
        size = sum(len(x["text"]) + 1 for x in now) - 1
        after = words[i + 1] if i + 1 < len(words) else None
        stop = after is None or re.search(r"[.!?…]$", w["text"]) or (re.search(r"[,;:]$", w["text"]) and size > chars * 0.45)
        stop = stop or after["start"] - w["end"] > 0.30 or len(now) >= most or size + 1 + len(after["text"]) > chars
        if stop:
            out.append(now)
            now = []
    for i in range(len(out) - 1, 0, -1):
        a, b = out[i - 1], out[i]
        if len(b) == 1 and len(a) > 1 and not re.search(r"[.!?…]$", a[-1]["text"]) and len(b[0]["text"]) + len(a[-1]["text"]) < chars:
            b.insert(0, a.pop())
    return [g for g in out if g]


def to_frames(list_of_groups, total, lead=1):
    """Turn seconds into frames. Each caption stays up until the next one, or a moment after the last word."""
    out = []
    for i, g in enumerate(list_of_groups):
        start = max(0, int(round(g[0]["start"] * FPS)) - lead) if i else 0 if g[0]["start"] < 0.35 else int(round(g[0]["start"] * FPS)) - lead
        after = int(round(list_of_groups[i + 1][0]["start"] * FPS)) - lead if i + 1 < len(list_of_groups) else total
        end = min(after, int(round(g[-1]["end"] * FPS)) + 14) if i + 1 < len(list_of_groups) else total
        words, t = [], start
        for j, w in enumerate(g):
            on = max(t, int(round(w["start"] * FPS)) - lead) if j else start
            off = int(round(g[j + 1]["start"] * FPS)) - lead if j + 1 < len(g) else end
            off = max(on + 1, min(off, end))
            words.append({"text": w["text"], "star": w["star"], "from": on, "to": off})
            t = off
        out.append({"from": start, "to": max(end, start + 2), "words": words})
    return out


def beats(plan, version, folder, heard, other=False):
    """The list of moments in one version, each with its length in frames."""
    if version not in plan["openings"]:
        raise Trouble(f"There's no opening called {version}. I have {', '.join(plan['openings'])}.")
    raw = [dict(b, part="opening") for b in plan["openings"][version]] + [dict(b, part="rest") for b in plan.get("rest", [])]
    ending = dict(plan.get("ending") or {})
    if other and ending.get("voice_other"):
        ending.update(voice=ending["voice_other"], say=ending.get("say_other"))
    if plan.get("word") or ending:
        raw.append(dict(ending, part="ending"))
    out, last = [], None
    for i, b in enumerate(raw):
        what = f"{version}, {b['part']}, moment {i + 1}"
        odd = set(b) - KEYS - {"part"}
        if "turn" in odd:
            raise Trouble(f"{what}: \"turn\" goes at the top of edit.json, next to \"look\", because the clip's lying down everywhere you use it. Like \"turn\": {{\"clips/IMG_0412.mov\": \"right\"}}.")
        if odd:
            raise Trouble(f"{what} has something I don't know: {', '.join(sorted(odd))}. I know {', '.join(sorted(KEYS))}.")
        voice = voice_spot(b["voice"], folder, what) if b.get("voice") else None
        if b.get("say") and not voice:
            raise Trouble(f"{what} should be spoken (\"{b['say'][:50]}\"), but I don't know which take to use yet. Run takes first. If nobody says it out loud, use words instead of say.")
        show = spot(b["show"], folder, what) if b.get("show") else None
        if not show and voice and probe(voice[0])["w"]:
            show = (voice[0], voice[1][0][0], None)
        if not show and last:
            show = (last["show"][0], last["show"][1] + last["secs"] * last["speed"], None)
            length = probe(show[0])["seconds"]
            if not probe(show[0])["photo"] and show[1] > length - 0.5:
                show = (show[0], max(0.0, length - 1.0), None)
        if not show:
            raise Trouble(f"{what} has no picture. Add \"show\": \"clips/name.mov@0\".")
        text = b.get("title") or b.get("words") or b.get("say") or ""
        pace, happens = None, None
        if b.get("happens") is not None:
            if b.get("speed"):
                raise Trouble(f"{what} has \"happens\" and \"speed\". Take \"speed\" out, because \"happens\" works out the timing by itself.")
            begin, pace, happens, after = pace_of(b, show, read_first(plan, b, text, voice, other), what)
            show, secs = (show[0], begin, show[2]), happens + after
        elif b.get("secs"):
            secs = float(b["secs"])
        elif voice:
            secs = sum(z - a for a, z in voice[1]) + (1.3 if b["part"] == "ending" else 0)
        elif b["part"] == "ending":
            secs = 3.7
        else:
            secs = reading_time(text, bool(b.get("title")))
        frames = max(8, int(round(secs * FPS)))
        beat = dict(part=b["part"], title=b.get("title"), words=b.get("words"), say=b.get("say"), voice=voice, show=show, secs=frames / FPS, frames=frames,
                    also=spot(b["also"], folder, what) if b.get("also") else None, at=b.get("at", "low"), focus=tuple(b.get("focus") or ()), focus2=tuple(b.get("focus2") or (0.5, 0.4)),
                    zoom=float(b.get("zoom", 1)), speed=float(b.get("speed", 1)), sound=b.get("sound"), light=min(3.0, float(b.get("light", 0))), hold=b.get("hold", False), whole=bool(b.get("whole")), face=bool(b.get("face")), pace=pace, happens=happens, hush=min(1.0, float(b.get("hush") or 0)), where="low" if b.get("title") and b.get("at") == "low" else "high", what=what)
        beat["talks"] = bool(voice and os.path.abspath(voice[0]) == os.path.abspath((beat["also"] or show)[0]) and not probe(voice[0])["photo"])
        if beat["talks"] and happens is not None and not beat["also"]:
            raise Trouble(f"{what}: somebody's talking in that clip, so it can't wait for people to read. Take \"happens\" out, and give it more \"secs\" instead.")
        length = probe(show[0])["seconds"]
        if not beat["talks"] and not probe(show[0])["photo"] and "speed" not in b and happens is None:
            room = length - show[1] - 0.1
            if room < beat["secs"]:
                beat["speed"] = max(0.6, room / beat["secs"])  # a clip that's a bit short plays a bit slower, so it doesn't freeze
        if voice and (b.get("say") or b.get("title")):
            said = b.get("say") or b["title"]
            cuts = voice[1]
            inside = [w for w in heard.get(os.path.basename(voice[0]), []) if w["end"] > cuts[0][0] + 0.02 and w["start"] < cuts[-1][1] - 0.02]
            beat["timed"] = timed_words(said, on_the_cut(inside, cuts), 0.0, sum(z - a for a, z in cuts))
            beat["around"] = [(w["start"], w["end"]) for w in heard.get(os.path.basename(voice[0]), [])]  # everything they said in that clip, so the quiet spots are easy to find
        out.append(beat)
        last = beat
    return out


def load_heard(folder):
    path = os.path.join(folder, "work", "heard.json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return {name: [w for part in clip["parts"] for w in part["words"]] for name, clip in json.load(f)["clips"].items()}
