"""Looks under the words. Are they on top of the thing the line is about? And do two openings start on the same picture?
Part of the locked engine."""
import itertools
import os
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

from . import build as B
from . import looks
from . import plan as P
from .media import FPS, H, W

TOO_MUCH, ALIKE = 0.28, 0.82  # both tested on about fifty real clips: food, makeup, hands, shops, people talking


def _soft(a, r):
    k = int(r * 2.5) + 1
    w = np.exp(-(np.arange(-k, k + 1) / r) ** 2 / 2)
    w /= w.sum()
    for axis in (0, 1):
        pad = np.pad(a, [(k, k) if x == axis else (0, 0) for x in (0, 1)], mode="reflect")
        a = sum(v * (pad[i:i + a.shape[0]] if axis == 0 else pad[:, i:i + a.shape[1]]) for i, v in enumerate(w))
    return a


def interest(picture):
    """A small map of where the eye goes: what stands out from the rest in color, light or detail, and a bit more in the middle. It adds up to 1."""
    a = np.asarray(picture.convert("RGB").resize((90, 160), Image.BOX)).astype(float)
    light, blue, red = a @ [0.299, 0.587, 0.114], a @ [-0.169, -0.331, 0.5], a @ [0.5, -0.419, -0.081]
    layers = [light * 0.8, blue * 1.6, red * 1.6]
    apart = sum((_soft(c, 1.2) - c.mean()) ** 2 for c in layers) ** 0.5
    near = sum((_soft(c, 2) - _soft(c, 14)) ** 2 for c in layers) ** 0.5
    down, across = np.gradient(light)
    detail = _soft(np.hypot(down, across), 3)
    even = lambda m: np.clip(m / (np.percentile(m, 99) + 1e-6), 0, 1)
    out = even(near) + 0.6 * even(apart) + 0.6 * even(detail)
    y, x = np.mgrid[0:160, 0:90]
    middle = np.exp(-(((x - 45) / 42) ** 2 + ((y - 76) / 70) ** 2) / 2)
    out = np.maximum(out - np.percentile(out, 35), 0) ** 1.5 * (0.35 + 0.65 * middle)
    return out / (out.sum() + 1e-9)


def boxes(scene, f):
    """Where the words are, f pictures into a moment."""
    return [p.box for p in scene.parts if getattr(p, "box", None) and p.at <= f and (getattr(p, "until", None) is None or f < p.until)]


def share(where, found):
    """How much of what the eye goes to is behind the words, from 0 to 1."""
    mask = np.zeros_like(where, bool)
    for x0, y0, x1, y1 in found:
        mask[max(0, int(y0 * 160 / H)):int(np.ceil(y1 * 160 / H)), max(0, int(x0 * 90 / W)):int(np.ceil(x1 * 90 / W))] = True
    return float(where[mask].sum())


def moments(plan, folder, versions):
    """Every moment with words on top of a clip, once. The middle is the same in every version, so it's only there one time."""
    look, heard, out = B.make_look(plan), P.load_heard(folder), []
    for n, v in enumerate(versions):
        at = 0.0
        for b in P.beats(plan, v, folder, heard):
            scene = B.scene_for(b, look, plan)
            if b["part"] != "ending" and not b["also"] and scene.page is None and scene.parts and (n == 0 or b["part"] == "opening"):
                out.append(dict(v=v, b=b, scene=scene, start=at))
            at += b["secs"]
    return look, out


def words_on_top(folder, versions, picture=False):
    """Gives back a note for every moment where the words sit on what they're about, and another spot would be better.
    With `picture`, it also saves work/under the words.jpg, so somebody can look for themselves."""
    plan = P.load(folder)
    look, found = moments(plan, folder, versions)

    def one(m):
        b, n = m["b"], m["b"]["frames"]
        times = [int(n * 0.3), int(n * 0.8)]
        bare = [B.picture_at(b, m["scene"], look, f, words=False) for f in times]
        maps = [interest(x) for x in bare]
        covers = [share(w, boxes(m["scene"], f)) for w, f in zip(maps, times)]
        others = {}
        for at in ("high", "mid", "low"):
            if at == (b["where"] if b["title"] else b["at"]) or (b["title"] and at == "mid"):
                continue
            there = B.scene_for(dict(b, at=at, where=at), look, plan)
            others[at] = float(np.mean([share(w, boxes(there, f)) for w, f in zip(maps, times)]))
        k = int(np.argmax(covers))
        best = min(others, key=others.get) if others else None
        m.update(cover=float(np.mean(covers)), best=best, bad=bool(best) and np.mean(covers) >= TOO_MUCH and others[best] <= 0.5 * np.mean(covers),
                 shot=bare[k].resize((232, 232 * H // W), Image.LANCZOS), marks=boxes(m["scene"], times[k]))
        return m

    with ThreadPoolExecutor(3) as pool:
        found = list(pool.map(one, found))
    text = lambda m: (m["b"]["title"] or m["b"]["words"] or m["b"]["say"] or "").replace("*", "")
    notes = [f"{m['v']} at {m['start']:.1f} seconds, \"{text(m)}\": the words are right on top of what you're showing. \"at\": \"{m['best']}\" covers a lot less of it." for m in found if m["bad"]]
    if not picture or not found:
        return notes, None
    from .check import label
    cols = min(7, len(found))
    tall = 232 * H // W
    sheet = Image.new("RGB", (cols * 244 + 12, -(-len(found) // cols) * (tall + 84) + 6), (24, 26, 30))
    d = ImageDraw.Draw(sheet)
    for i, m in enumerate(found):
        x, y = 12 + i % cols * 244, 78 + i // cols * (tall + 84)
        shot = m["shot"].copy()
        pen = ImageDraw.Draw(shot, "RGBA")
        for x0, y0, x1, y1 in m["marks"]:
            box = [x0 * 232 / W, y0 * 232 / W, x1 * 232 / W, y1 * 232 / W]
            pen.rectangle(box, fill=(0, 0, 0, 70), outline=(0, 0, 0, 255), width=4)
            pen.rectangle(box, outline=(255, 70, 70, 255) if m["bad"] else (255, 255, 255, 255), width=2)
        sheet.paste(shot, (x, y))
        label(d, x, y - 72, f"{m['v']} at {m['start']:.1f}" + (". Move these words" if m["bad"] else ""), 14, (255, 120, 120) if m["bad"] else (170, 175, 185), 240)
        label(d, x, y - 52, text(m)[:74], 14, (255, 255, 255), 232)
    out = os.path.join(folder, "work", "under the words.jpg")
    sheet.save(out, quality=88)
    return notes, out


def _small(picture):
    a = np.asarray(picture.convert("RGB").resize((18, 32), Image.BOX)).astype(float)
    a = np.stack([a @ [0.299, 0.587, 0.114], (a[..., 0] - a[..., 1]) * 0.7, (a[..., 2] - a[..., 1]) * 0.7])
    return a - a.mean((1, 2), keepdims=True)


def same_start(folder):
    """Two openings that start on almost the same picture look like the same video twice. Gives back a note for each pair."""
    plan = P.load(folder)
    look, heard = B.make_look(plan), P.load_heard(folder)

    def first(v):
        try:
            b = P.beats(plan, v, folder, heard)[0]
        except P.Trouble:  # that one isn't ready yet
            return v, None, False
        return v, _small(B.picture_at(b, looks.Scene(), look, min(10, b["frames"] - 1))), b["talks"]  # only the clip, because the page around it is the same every time

    with ThreadPoolExecutor(3) as pool:
        seen = list(pool.map(first, plan["openings"]))
    notes = []
    for (v, a, one), (w, b, two) in itertools.combinations(seen, 2):
        if a is None or b is None or (one and two):  # the same person talking in the same chair is fine
            continue
        if (a * b).sum() / np.sqrt((a ** 2).sum() * (b ** 2).sum() + 1e-9) > ALIKE:
            notes.append(f"{v} and {w} open on almost the same picture, so they look like the same video. Open one of them on a different clip, or film that thing again from another angle.")
    return notes
