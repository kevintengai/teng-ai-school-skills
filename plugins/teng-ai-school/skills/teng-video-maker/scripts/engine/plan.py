"""Reads edit.json and works out what happens on every frame. Part of the locked engine."""
import difflib
import json
import os
import re

from .media import FPS, Trouble, from_iphone, probe

KEYS = {"title", "say", "say_other", "words", "voice", "voice_other", "show", "also", "secs", "at", "focus", "focus2", "zoom", "speed", "sound", "light", "hold", "whole", "face"}
TOP_KEYS = {"look", "accent", "paper", "behind", "brand", "word", "get", "link", "openings", "rest", "ending", "cover", "music", "effects", "note"}


def load(folder):
    path = os.path.join(folder, "edit.json")
    if not os.path.exists(path):
        raise Trouble("There's no edit.json in this folder yet.")
    try:
        with open(path, encoding="utf-8-sig") as f:
            plan = json.load(f)
    except json.JSONDecodeError as e:
        raise Trouble(f"edit.json has a typo on line {e.lineno}: {e.msg}.")
    odd = set(plan) - TOP_KEYS
    if odd:
        raise Trouble(f"edit.json has something I don't know: {', '.join(sorted(odd))}. I know {', '.join(sorted(TOP_KEYS))}.")
    if not plan.get("openings"):
        raise Trouble("edit.json needs at least one opening.")
    return plan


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
        if b.get("secs"):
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
                    zoom=float(b.get("zoom", 1)), speed=float(b.get("speed", 1)), sound=b.get("sound"), light=float(b.get("light", 0)), hold=b.get("hold", False), whole=bool(b.get("whole")), face=bool(b.get("face")), where="low" if b.get("title") and b.get("at") == "low" else "high", what=what)
        beat["talks"] = bool(voice and os.path.abspath(voice[0]) == os.path.abspath((beat["also"] or show)[0]) and not probe(voice[0])["photo"])
        length = probe(show[0])["seconds"]
        if not beat["talks"] and not probe(show[0])["photo"] and "speed" not in b:
            room = length - show[1] - 0.1
            if room < beat["secs"]:
                beat["speed"] = max(0.6, room / beat["secs"])  # a clip that's a bit short plays a bit slower, so it doesn't freeze
        if voice and (b.get("say") or b.get("title")):
            said = b.get("say") or b["title"]
            cuts = voice[1]
            inside = [w for w in heard.get(os.path.basename(voice[0]), []) if w["end"] > cuts[0][0] + 0.02 and w["start"] < cuts[-1][1] - 0.02]
            beat["timed"] = timed_words(said, on_the_cut(inside, cuts), 0.0, sum(z - a for a, z in cuts))
        out.append(beat)
        last = beat
    return out


def load_heard(folder):
    path = os.path.join(folder, "work", "heard.json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return {name: [w for part in clip["parts"] for w in part["words"]] for name, clip in json.load(f)["clips"].items()}
