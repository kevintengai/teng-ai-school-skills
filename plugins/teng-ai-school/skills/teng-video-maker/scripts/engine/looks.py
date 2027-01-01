"""The three looks: loud, daylight and hearth. Part of the locked engine, so it stays the same for everybody.

A look knows how to draw four things: the opening line, the captions, a line with no talking, and the ending.
"""
import re

import numpy as np
from PIL import Image, ImageDraw

from .media import H, W
from .type import (Face, blank, clean, fit, lockup, mix, parse, reads_on, rgb, round_mask, see_through, strong_on,
                   with_shadow, word_picture)

FULL = (0, 0, W, H, 0, 0)
LEFT, RIGHT, TOP, BOTTOM = 72, 1008, 256, 1430      # words stay inside this, clear of the apps' own buttons
LOW_RIGHT = 930                                     # lower down, the like and share buttons need the right side


def ease(k):
    k = min(max(k, 0.0), 1.0)
    return 1 - (1 - k) ** 3


def glide(k):
    k = min(max(k, 0.0), 1.0)
    return k * k * k * (k * (6 * k - 15) + 10)


class Part:
    """One thing on the screen: a picture, a place, when it shows up and how."""

    def __init__(self, img, x, y, at=0, move="none", over=5, until=None, box=None):
        self.img, self.x, self.y, self.at, self.move, self.over, self.until, self.box = img, x, y, at, move, over, until, box

    def paint(self, base, f):
        if f < self.at or (self.until is not None and f >= self.until):
            return
        k = (f - self.at + 1) / self.over
        img, x, y, alpha = self.img, self.x, self.y, 1.0
        if k < 1 and self.move != "none":
            e = ease(k)
            if self.move == "rise":
                y, alpha = y + (1 - e) * 34, e
            elif self.move == "fade":
                alpha = e
            elif self.move == "wipe":
                keep = max(2, int(img.width * e))
                img = img.crop((0, 0, keep, img.height))
            else:
                size = 1 + (1 - e) * (0.16 if self.move == "slam" else -0.13)
                new = img.resize((max(1, int(img.width * size)), max(1, int(img.height * size))), Image.BILINEAR)
                x, y, alpha = x - (new.width - img.width) / 2, y - (new.height - img.height) / 2, min(1.0, 0.35 + k)
                img = new
        base.paste(img, (int(round(x)), int(round(y))), see_through(img, alpha))


class Live:
    """Something that redraws itself, like words being typed."""

    def __init__(self, draw, box=None, at=0):
        self.draw, self.box, self.at = draw, box, at

    def paint(self, base, f):
        if f >= self.at:
            self.draw(base, f - self.at)


class Scene:
    """What surrounds the picture for a stretch of time."""

    def __init__(self, parts=(), page=None, panel=None, shade=None, dim=None):
        self.parts = list(parts)
        self.page = page                       # a page color, when the picture sits in a frame
        self.panel = panel or (lambda f: FULL)   # where the picture is: x, y, wide, tall, corners, top corners
        self.shade = shade                     # a gradient behind the words
        self.dim = dim                         # darkens the whole picture: frame -> 0 to 1
        self.under = None                      # a second shade, behind captions


def gradient(top, bottom, color, strongest, flip=False, by=1.0):
    """A soft shade that fades in from one side, reaches full strength part of the way, and holds."""
    k = np.clip(np.linspace(0, 1, bottom - top) / by, 0, 1)
    k = (k * k * (3 - 2 * k)) * strongest * 255
    alpha = np.repeat((k[::-1] if flip else k)[:, None], W, 1).astype(np.uint8)
    img = Image.new("RGBA", (W, bottom - top), (*color, 255))
    img.putalpha(Image.fromarray(alpha))
    return img, top


def line_of_words(words, face, room):
    """Widths of a line, for centering."""
    return sum(face.width(w) for w, _ in words) + face.space * (len(words) - 1)


class Look:
    name, head, head_track, small, small_track = "", "", 0.0, "manrope-semibold.ttf", -0.02
    upper = False
    say_chars, say_words = 24, 5

    def __init__(self, accent=None, brand="", paper=None, behind=None):
        self.accent = rgb(accent or self.default_accent)
        self.brand = brand
        self.on_accent = reads_on(self.accent)
        if paper:
            self.paper = rgb(paper)
            self.ink = reads_on(self.paper, dark=self.ink)
        # what a cut-out product stands on: the page if they chose one, or a strong color, so the card and the arch still show
        self.behind = rgb(behind) if behind else self.paper if paper or self.name == "loud" else self.stage()

    def stage(self):
        return self.accent

    def words(self, text):
        return parse(clean(text, self.head), self.upper)

    def place(self, at, low=1335, mid=960, high=430):
        return {"low": low, "mid": mid, "high": high, "seam": 890, "floor": 1455}.get(at, low)

    # the comment that gets typed, and the message that comes back

    def typing(self, word, get, x, y, wide, start, reply=True, where=""):
        letter = (self.brand or word or "A").strip()[:1].upper()
        face, button = Face(self.small, 50, -0.02), Face(self.small, 40, -0.02)
        tall, ink = 116, (20, 21, 24)
        card = blank(wide, tall)
        card.paste(Image.new("RGBA", (wide, tall), (255, 255, 255, 255)), (0, 0), round_mask(wide, tall, tall / 2))
        d = ImageDraw.Draw(card)
        dot = 76
        card.paste(Image.new("RGBA", (dot, dot), (*self.accent, 255)), (20, 20), round_mask(dot, dot, dot / 2))
        f2 = Face(self.small, 40)
        f2.write(d, 20 + (dot - f2.width(letter)) / 2, 20 + dot / 2 + f2.cap / 2, letter, self.on_accent)
        base_line = tall / 2 + face.cap / 2
        empty, pad = with_shadow(card, 26, 0.30, 14)
        shown = word.upper()
        cache = {}

        def bar(typed, caret, sent):
            key = (typed, caret, sent)
            if key not in cache:
                img = empty.copy()
                dd = ImageDraw.Draw(img)
                if typed:
                    face.write(dd, pad + 118, pad + base_line, shown[:typed], ink)
                else:
                    face.write(dd, pad + 118, pad + base_line, "Add a comment", (128, 131, 139))
                if caret:
                    cx = pad + 118 + (face.width(shown[:typed]) + 7 if typed else -5)
                    dd.rectangle((cx, pad + 32, cx + 4, pad + tall - 32), fill=ink)
                post = "Sent" if sent else "Post"
                color = (104, 107, 115) if sent else (0, 112, 240) if typed else (170, 200, 245)
                button.write(dd, pad + wide - 40 - button.width(post), pad + tall / 2 + button.cap / 2, post, color)
                cache[key] = img
            return cache[key]

        per = 3
        done = start + len(shown) * per + 9
        answer = None
        if reply:
            said = clean(f"Here’s {get}.", self.small)
            bf, bl = fit(parse(said), self.small, -0.02, wide - 210, 150, 48, 34, 2, 1.18)
            ws = parse(said)
            bw = max(line_of_words(ws[a:b], bf, 0) for a, b in bl) + 76
            bh = bf.cap + (len(bl) - 1) * bf.size * 1.18 + 74
            bubble = blank(bw, bh)
            bubble.paste(Image.new("RGBA", bubble.size, (*self.accent, 255)), (0, 0), round_mask(bubble.width, bubble.height, 46))
            bd = ImageDraw.Draw(bubble)
            yy = 37 + bf.cap
            for a, b in bl:
                xx = 38
                for w, _ in ws[a:b]:
                    bf.write(bd, xx, yy, w, self.on_accent)
                    xx += bf.width(w) + bf.space
                yy += bf.size * 1.18
            bubble, bp = with_shadow(bubble, 26, 0.30, 14)
            answer = Part(bubble, x + wide - bw - bp, y + tall + 26 - bp, at=done + 9, move="pop", over=5)

        def draw(base, f):
            typed = 0 if f < start else min(len(shown), (f - start) // per + 1)
            sent = f >= done
            img = bar(typed, not sent and (f < start and (f // 12) % 2 == 0 or start <= f), sent)
            if done - 3 <= f < done + 2:
                small = img.resize((int(img.width * 0.985), int(img.height * 0.985)), Image.BILINEAR)
                base.paste(small, (int(x - pad + (img.width - small.width) / 2), int(y - pad + (img.height - small.height) / 2)), small)
            else:
                base.paste(img, (int(x - pad), int(y - pad)), img)
            if answer:
                answer.paint(base, f)

        return Live(draw, box=(x, y, x + wide, y + tall + (150 if reply else 0))), done + 9

    def profile_link(self, line, x, y, wide, start):
        """The ending for apps where a comment can't send a message."""
        words, ink = parse(clean(line, self.small)), (20, 21, 24)
        face, lines = fit(words, self.small, -0.02, wide - 166, 70, 50, 38, 1, 1.1)
        if max(line_of_words(words[a:b], face, 0) for a, b in lines) > wide - 166 or len(lines) > 1:
            face, lines = fit(words, self.small, -0.02, wide - 166, 130, 44, 28, 2, 1.25)
        tall = 116 if len(lines) == 1 else 156
        card = blank(wide, tall)
        card.paste(Image.new("RGBA", (wide, tall), (255, 255, 255, 255)), (0, 0), round_mask(wide, tall, 58))
        d = ImageDraw.Draw(card)
        top = (tall - 76) // 2
        card.paste(Image.new("RGBA", (76, 76), (*self.accent, 255)), (20, top), round_mask(76, 76, 38))
        if re.search(r"link|profile|bio", line, re.I):  # a chain for a link, a speech bubble for anything else
            for box in ((38, top + 30, 62, top + 46), (54, top + 30, 78, top + 46)):
                d.rounded_rectangle(box, 8, outline=self.on_accent, width=5)
        else:
            d.rounded_rectangle((39, top + 22, 77, top + 48), 9, fill=self.on_accent)
            d.polygon([(47, top + 44), (47, top + 57), (60, top + 46)], fill=self.on_accent)
        lead = face.size * 1.25
        at = (tall - face.cap - lead * (len(lines) - 1)) / 2 + face.cap
        for a, b in lines:
            xx = 118
            for w, _ in words[a:b]:
                face.write(d, xx, at, w, ink)
                xx += face.width(w) + face.space
            at += lead
        img, pad = with_shadow(card, 26, 0.30, 14)
        return Part(img, x - pad, y - pad, at=start, move="rise", over=8, box=(x, y, x + wide, y + tall))


class Loud(Look):
    """Giant capitals and blocks of color."""
    name, head, head_track, default_accent, upper = "loud", "anton.ttf", 0.004, "#D8FF3E", True
    paper, ink = (11, 12, 15), (255, 255, 255)
    say_chars, say_words = 17, 3

    def block(self, face, line, fill, back, pad_x=26, pad_y=20, wide=None, clear=False):
        """A line of type on a solid block. `clear` leaves the block out, and keeps the words in the same place."""
        w = line_of_words(line, face, 0)
        up = max(0, face.rise("".join(t for t, _ in line)) - pad_y // 2)
        img = Image.new("RGBA", (int(wide or w + pad_x * 2), int(face.cap + pad_y * 2 + up)), (*back, 0 if clear else 255))
        d = ImageDraw.Draw(img)
        x = (img.width - w) / 2 if wide else pad_x
        for text, star in line:
            face.write(d, x, pad_y + face.cap + up, text, self.accent if star and back != self.accent else fill)
            x += face.width(text) + face.space
        return img

    def opening(self, text, frames, still=False, face=False, at="high", bright=1.0):
        words = self.words(text)
        room, top = RIGHT - LEFT, 270
        tall = 470 if face else 760  # when somebody's talking, the words stay above their head
        lines = lockup(words, self.head, self.head_track, room, tall, 420, 76 if face else 92, 20) if len(words) <= 10 else None
        parts, y = [], top
        if lines:
            any_star = any(s for _, s in words)
            loud = [all(s for _, s in words[a:b]) for _, a, b in lines] if any_star else [False] * len(lines)
            if not any(loud):
                part_star = [any(s for _, s in words[a:b]) for _, a, b in lines]
                loud = part_star if any_star else [i == len(lines) - 1 for i in range(len(lines))]
            for i, (face, a, b) in enumerate(lines):
                line = [(w, False) for w, _ in words[a:b]]
                up = face.rise("".join(w for w, _ in line))
                y += max(0, up - 14) if i else 0
                if loud[i]:
                    img = self.block(face, line, self.on_accent, self.accent, 26, 24, None)
                    on = 0 if still else 7 + i * 2
                    if on:  # the whole line is there from the first picture, then the color sweeps in
                        bare, pad = with_shadow(self.block(face, line, (255, 255, 255), (0, 0, 0), 26, 24, None, clear=True), 20, 0.75, 4)
                        parts.append(Part(bare, LEFT - 26 - pad, y - pad, 0, "none", 1, on + 5, box=(LEFT, y + 24, LEFT - 52 + img.width, y + img.height - 24)))
                    parts.append(Part(img, LEFT - 26, y, on, "wipe" if on else "none", 5, box=(LEFT - 26, y, LEFT - 26 + img.width, y + img.height)))
                    y += img.height + 20
                else:
                    wide = line_of_words(line, face, 0)
                    img = blank(wide + 24, face.top + face.drop + 24)
                    d, x = ImageDraw.Draw(img), 12
                    for w, s in words[a:b]:
                        face.write(d, x, face.top + 12, w, self.accent if s else (255, 255, 255))
                        x += face.width(w) + face.space
                    img, pad = with_shadow(img, 20, 0.75, 4)
                    parts.append(Part(img, LEFT - 12 - pad, y + face.cap - face.top - 12 - pad, 0, box=(LEFT, y, LEFT + wide, y + face.cap)))
                    y += face.cap + 22
        else:
            type_, breaks = fit(words, self.head, self.head_track, room, tall, 150, 70, 7, 1.12)
            for i, (a, b) in enumerate(breaks):
                x, base = LEFT, y + type_.cap
                for w, s in words[a:b]:
                    on = 7 + i * 2 if s and not still else 0
                    if on:
                        img, l, u = word_picture(type_, w, (255, 255, 255), (20, 0.75, 4))
                        parts.append(Part(img, x - l, base - u, 0, "none", 1, on + 4))
                    img, l, u = word_picture(type_, w, self.accent if s else (255, 255, 255), (20, 0.75, 4))
                    parts.append(Part(img, x - l, base - u, on, "fade" if on else "none", 4, box=(x, y, x + type_.width(w), base)))
                    x += type_.width(w) + type_.space
                y += type_.size * 1.12
        # a bright clip needs shade behind white words, and a dark one would turn to mud
        fade, soft, shade = 10, 0.26 * bright, gradient(0, min(H, int(y) + 420), (0, 0, 0), 0.62 * bright, flip=True)
        if at == "low":
            down = 1428 - int(y) + 20
            for p in parts:
                p.y += down
                p.box = p.box and (p.box[0], p.box[1] + down, p.box[2], p.box[3] + down)
            shade = gradient(max(0, top + down - 420), H, (0, 0, 0), 0.62 * bright, by=0.6)
        return Scene(parts, shade=shade,
                     dim=lambda f: soft if still else soft * (1 - glide((f - (frames - fade)) / fade)))

    def say(self, groups, at="low"):
        y, parts = self.place(at), []
        for g in groups:
            words = [(w["text"].upper(), w.get("star")) for w in g["words"]]
            face, breaks = fit(words, self.head, 0.006, 770, 260, 118, 66, 2, 1.12)
            tall = face.cap + (len(breaks) - 1) * face.size * 1.12
            for i, (a, b) in enumerate(breaks):
                base = y - tall / 2 + face.cap + i * face.size * 1.12
                x = W / 2 - line_of_words(words[a:b], face, 0) / 2
                for j in range(a, b):
                    text, star = words[j]
                    wide = face.width(text)
                    on, off = g["words"][j]["from"], g["words"][j]["to"]
                    box = (x, base - face.cap, x + wide, base)
                    plain, l, u = word_picture(face, text, self.accent if star else (255, 255, 255), (13, 1.15, 3, (0, 0, 0), 2))
                    lit, _, _ = word_picture(face, text, self.accent, (13, 1.15, 3, (0, 0, 0), 2))
                    if on > g["from"]:
                        parts.append(Part(plain, x - l, base - u, g["from"], "pop", 4, on, box))
                    parts.append(Part(lit, x - l, base - u, on, "pop" if on == g["from"] else "none", 4, off, box))
                    if off < g["to"]:
                        parts.append(Part(plain, x - l, base - u, off, "none", 1, g["to"], box))
                    x += wide + face.space
        return parts, gradient(1000, H, (0, 0, 0), 0.52, by=0.38) if at == "low" else None

    def tell(self, text, frames, at="low", now=False):
        words = self.words(text)
        for most in range(140 if now else 116, 60, -4):
            face, breaks = fit(words, self.head, 0.006, LOW_RIGHT - LEFT - 52, 620, most, 62, 5, 1.0)
            tall = len(breaks) * (face.cap + 40) + (len(breaks) - 1) * 9
            if tall <= 640:
                break
        y = {"low": 1428 - tall, "mid": 960 - tall / 2, "high": 290, "seam": 930 - tall}.get(at, 1428 - tall)
        parts = []
        for i, (a, b) in enumerate(breaks):
            line = words[a:b]
            whole = all(s for _, s in line)
            img = self.block(face, line, self.on_accent if whole else (255, 255, 255), self.accent if whole else self.paper, 26, 20)
            parts.append(Part(img, LEFT, y, 0 if now else i * 3, "none" if now else "wipe", 5, box=(LEFT, y, LEFT + img.width, y + img.height)))
            y += img.height + 9
        return parts, None

    def ending(self, word, get, frames, link="", still=False):
        page, ink = self.accent, self.on_accent
        parts, y = [], TOP + 6
        if link:
            lines = lockup(parse(clean(get, self.head), True), self.head, self.head_track, RIGHT - LEFT, 520, 300, 80, 18)
        else:
            lines = None
            f1 = Face(self.head, 128, 0.006)
            img, l, u = word_picture(f1, "TYPE", ink)
            parts.append(Part(img, LEFT - l, y + f1.cap - u, 0, box=(LEFT, y, LEFT + f1.width("TYPE"), y + f1.cap)))
            y += f1.cap + 30
            lines = lockup([(word.upper(), False)], self.head, self.head_track, RIGHT - LEFT, 370, 470, 60, 0)
        for i, (face, a, b) in enumerate(lines or []):
            text = word.upper() if not link else " ".join(w for w, _ in parse(clean(get, self.head), True)[a:b])
            img, l, u = word_picture(face, text, ink)
            parts.append(Part(img, LEFT - l, y + face.cap - u, 0 if still else 2 + i * 2, "slam", 6, box=(LEFT, y, LEFT + face.width(text), y + face.cap)))
            y += face.cap + 30
        if not link:
            ws = parse(clean(f"and I’ll send you {get}", self.head), True)
            face, breaks = fit(ws, self.head, 0.01, RIGHT - LEFT, 190, 84, 50, 2, 1.16)
            for i, (a, b) in enumerate(breaks):
                line = " ".join(w for w, _ in ws[a:b])
                img, l, u = word_picture(face, line, ink)
                parts.append(Part(img, LEFT - l, y + face.cap - u, 4 + i, "fade", 5, box=(LEFT, y, LEFT + face.width(line), y + face.cap)))
                y += face.size * 1.16
        edge = int(y + 96)
        if link:
            parts.append(self.profile_link(link, LEFT, edge - 58, LOW_RIGHT - LEFT, 8))
        else:
            parts.append(self.typing(word, get, LEFT, edge - 58, LOW_RIGHT - LEFT, 15)[0])

        def panel(f):
            k = 1 if still else ease((f + 1) / 8)
            return (0, edge * k, W, H - edge * k, 0, 0)
        return Scene(parts, page=page, panel=panel)

    def split(self):
        return (11, 12, 15), (0, 0, W, 884, 0, 0), (0, 896, W, H - 896, 0, 0), 890


class Daylight(Look):
    """White, calm and clean."""
    name, head, head_track, default_accent = "daylight", "manrope-semibold.ttf", -0.045, "#1F6BFF"
    paper, ink = (255, 255, 255), (17, 18, 21)
    say_chars, say_words = 20, 4

    def heading(self, text, room, tall, biggest, smallest, most, still, center=False, y=TOP + 6, step=5):
        words = self.words(text)
        face, breaks = fit(words, self.head, self.head_track, room, tall, biggest, smallest, most, 1.1)
        star = strong_on(self.accent, self.paper)
        parts = []
        for i, (a, b) in enumerate(breaks):
            base = y + face.cap + i * face.size * 1.1
            x = W / 2 - line_of_words(words[a:b], face, 0) / 2 if center else LEFT
            for w, s in words[a:b]:
                on = 0 if still or i == 0 else 5 + i * step
                if on:  # the whole line is there from the first picture, then it lights up
                    img, l, u = word_picture(face, w, mix(self.ink, self.paper, 0.58))
                    parts.append(Part(img, x - l, base - u, 0, "none", 1, on + 6))
                img, l, u = word_picture(face, w, star if s else self.ink)
                parts.append(Part(img, x - l, base - u, on, "fade" if on else "none", 6, box=(x, base - face.cap, x + face.width(w), base)))
                x += face.width(w) + face.space
        return parts, y + face.cap + (len(breaks) - 1) * face.size * 1.1 + face.drop

    def opening(self, text, frames, still=False, face=False, at="high", bright=1.0):
        parts, y = self.heading(text, RIGHT - LEFT, 560, 150, 78, 5, still, y=330 if still else TOP + 6)
        top, grow = int(y + 66), 15

        def panel(f):
            k = 0 if still else glide((f - (frames - grow)) / grow)
            return (36 * (1 - k), top * (1 - k), W - 72 * (1 - k), H - top * (1 - k) + 60 * (1 - k), 0, 60 * (1 - k))
        for p in parts:
            p.until = None if still else min(p.until or frames, frames - grow + 4)
        return Scene(parts, page=self.paper, panel=panel)

    def pill(self, lines, face, accent_words=(), pad=(38, 30), radius=34):
        """A white card with a few lines on it."""
        lead = face.size * 1.16
        wide = max(line_of_words(l, face, 0) for l in lines) + pad[0] * 2
        tall = face.cap + (len(lines) - 1) * lead + pad[1] * 2 + face.drop * 0.45
        img = blank(wide, tall)
        img.paste(Image.new("RGBA", img.size, (*self.paper, 255)), (0, 0), round_mask(img.width, img.height, radius))
        d = ImageDraw.Draw(img)
        star = strong_on(self.accent, self.paper)
        for i, line in enumerate(lines):
            x, base = pad[0], pad[1] + face.cap + i * lead
            for w, s in line:
                face.write(d, x, base, w, star if s else self.ink)
                x += face.width(w) + face.space
        out, grown = with_shadow(img, 24, 0.26, 12)
        return out, grown, img.size

    def say(self, groups, at="low"):
        y, parts = self.place(at), []
        for g in groups:
            words = [(w["text"], w.get("star")) for w in g["words"]]
            face, breaks = fit(words, self.head, -0.035, 690, 200, 74, 50, 2, 1.16)
            marks = sorted({g["from"], *[w["from"] for w in g["words"]]})
            for n, on in enumerate(marks):
                off = marks[n + 1] if n + 1 < len(marks) else g["to"]
                if off <= on:
                    continue
                now = [(w, s or g["words"][i]["from"] <= on < g["words"][i]["to"]) for i, (w, s) in enumerate(words)]
                img, grown, (w, h) = self.pill([now[a:b] for a, b in breaks], face)
                x0, y0 = W / 2 - w / 2, y - h / 2
                parts.append(Part(img, x0 - grown, y0 - grown, on, "pop" if n == 0 else "none", 4, off, (x0, y0, x0 + w, y0 + h)))
        return parts, None

    def tell(self, text, frames, at="low", now=False):
        words = self.words(text)
        face, breaks = fit(words, self.head, -0.04, 740, 560, 108 if now else 92, 56, 5, 1.16)
        img, grown, (w, h) = self.pill([words[a:b] for a, b in breaks], face, pad=(46, 42), radius=44)
        y = {"low": 1428 - h, "mid": 960 - h / 2, "high": 290, "seam": 944 - h}.get(at, 1428 - h)
        return [Part(img, LEFT - grown, y - grown, 0, "none" if now else "rise", 8, box=(LEFT, y, LEFT + w, y + h))], None

    def ending(self, word, get, frames, link="", still=False):
        shown = word.upper()
        parts, y = self.heading(f"*{get[:1].upper() + get[1:]}*" if link else f"Type *{shown}*", RIGHT - LEFT, 420, 190, 84, 3 if link else 1, still)
        if not link:
            ws = self.words(f"and I’ll send you {get}.")
            face, breaks = fit(ws, self.head, -0.035, RIGHT - LEFT, 200, 78, 52, 2, 1.18)
            y += 30
            for i, (a, b) in enumerate(breaks):
                line = " ".join(w for w, _ in ws[a:b])
                img, l, u = word_picture(face, line, mix(self.ink, self.paper, 0.26))
                parts.append(Part(img, LEFT - l, y + face.cap - u, 3, "rise", 8, box=(LEFT, y, LEFT + face.width(line), y + face.cap)))
                y += face.size * 1.18
        top = int(y + 100)
        if link:
            parts.append(self.profile_link(link, LEFT, top - 58, LOW_RIGHT - LEFT, 8))
        else:
            parts.append(self.typing(word, get, LEFT, top - 58, LOW_RIGHT - LEFT, 15)[0])

        def panel(f):
            k = 1 if still else glide((f + 1) / 13)
            return (36 * k, top * k, W - 72 * k, H - top * k + 60 * k, 0, 60 * k)
        return Scene(parts, page=self.paper, panel=panel)

    def split(self):
        return self.paper, (28, 28, W - 56, 858, 44, 44), (28, 910, W - 56, H - 938, 44, 44), 898


class Hearth(Daylight):
    """Warm cream and an elegant serif."""
    name, head, head_track, default_accent = "hearth", "instrument-serif.ttf", -0.022, "#B5502B"
    slanted = "instrument-serif-italic.ttf"

    def stage(self):
        return mix(self.accent, (44, 30, 21), 0.35)

    paper, ink = (246, 238, 224), (44, 30, 21)
    say_chars, say_words = 22, 4

    def heading(self, text, room, tall, biggest, smallest, most, still, center=True, y=TOP + 6, step=6):
        words = self.words(text)
        face, breaks = fit(words, self.head, self.head_track, room, tall, int(biggest * 1.14), int(smallest * 1.1), most, 1.0)
        lean = Face(self.slanted, face.size, self.head_track)
        star = strong_on(self.accent, self.paper)
        parts = []
        wide = lambda w, s: (lean if s else face).width(w)
        for i, (a, b) in enumerate(breaks):
            base = y + face.cap + i * face.size
            x = W / 2 - (sum(wide(w, s) for w, s in words[a:b]) + face.space * (b - a - 1)) / 2
            for w, s in words[a:b]:
                on = 0 if still or i == 0 else 5 + i * step
                if on:
                    img, l, u = word_picture(lean if s else face, w, mix(self.ink, self.paper, 0.58))
                    parts.append(Part(img, x - l, base - u, 0, "none", 1, on + 8))
                img, l, u = word_picture(lean if s else face, w, star if s else self.ink)
                parts.append(Part(img, x - l, base - u, on, "fade" if on else "none", 8, box=(x, base - face.cap, x + wide(w, s), base)))
                x += wide(w, s) + face.space
        return parts, y + face.cap + (len(breaks) - 1) * face.size + face.drop

    def opening(self, text, frames, still=False, face=False, at="high", bright=1.0):
        parts, y = self.heading(text, RIGHT - LEFT, 560, 158, 84, 5, still, y=340 if still else TOP + 10)
        top, grow = int(y + 62), 17

        def panel(f):
            k = 0 if still else glide((f - (frames - grow)) / grow)
            return (110 * (1 - k), top * (1 - k), W - 220 * (1 - k), H - top * (1 - k) + 60 * (1 - k), 0, 430 * (1 - k))
        for p in parts:
            p.until = None if still else min(p.until or frames, frames - grow + 4)
        return Scene(parts, page=self.paper, panel=panel)

    def say(self, groups, at="low"):
        if at in ("seam", "floor"):
            return super().say(groups, at)
        y, parts = self.place(at), []
        star = strong_on(mix(self.accent, (255, 244, 226), 0.35), (30, 20, 14), 7.0)
        for g in groups:
            words = [(w["text"], w.get("star")) for w in g["words"]]
            face, breaks = fit(words, self.head, -0.012, 760, 240, 112, 72, 2, 1.0)
            lean = Face(self.slanted, face.size, -0.012)
            wide = lambda w, s: (lean if s else face).width(w)
            tall = face.cap + (len(breaks) - 1) * face.size
            for i, (a, b) in enumerate(breaks):
                base = y - tall / 2 + face.cap + i * face.size
                x = W / 2 - (sum(wide(w, s) for w, s in words[a:b]) + face.space * (b - a - 1)) / 2
                for w, s in words[a:b]:
                    img, l, u = word_picture(lean if s else face, w, star if s else (255, 250, 240), (16, 1.1, 3, (20, 12, 6), 2))
                    parts.append(Part(img, x - l, base - u, g["from"], "fade", 5, g["to"], (x, base - face.cap, x + wide(w, s), base)))
                    x += wide(w, s) + face.space
        return parts, gradient(1000, H, (22, 13, 7), 0.54, by=0.38) if at == "low" else None

    def tell(self, text, frames, at="low", now=False):
        words = self.words(text)
        face, breaks = fit(words, self.head, self.head_track, 760, 560, 140 if now else 122, 76, 5, 1.0)
        lean = Face(self.slanted, face.size, self.head_track)
        star = strong_on(self.accent, self.paper)
        wide = lambda w, s: (lean if s else face).width(w)
        rows = [sum(wide(w, s) for w, s in words[a:b]) + face.space * (b - a - 1) for a, b in breaks]
        w, h = max(rows) + 108, face.cap + (len(breaks) - 1) * face.size + face.drop * 0.6 + 96
        img = blank(w, h)
        img.paste(Image.new("RGBA", img.size, (*self.paper, 255)), (0, 0), round_mask(img.width, img.height, 26))
        d = ImageDraw.Draw(img)
        for i, (a, b) in enumerate(breaks):
            x, base = (img.width - rows[i]) / 2, 50 + face.cap + i * face.size
            for t, s in words[a:b]:
                (lean if s else face).write(d, x, base, t, star if s else self.ink)
                x += wide(t, s) + face.space
        img, grown = with_shadow(img, 28, 0.30, 14, (30, 18, 8))
        x0 = min(W / 2 - w / 2, LOW_RIGHT + 20 - w)
        y = {"low": 1428 - h, "mid": 960 - h / 2, "high": 290, "seam": 944 - h}.get(at, 1428 - h)
        return [Part(img, x0 - grown, y - grown, 0, "none" if now else "fade", 8, box=(x0, y, x0 + w, y + h))], None

    def ending(self, word, get, frames, link="", still=False):
        shown = word.upper()
        parts, y = self.heading(f"*{get[:1].upper() + get[1:]}*" if link else f"Type *{shown}*", RIGHT - LEFT, 420, 200, 90, 3 if link else 1, still)
        if not link:
            ws = self.words(f"and I’ll send you {get}.")
            face, breaks = fit(ws, self.head, -0.015, RIGHT - LEFT, 210, 92, 60, 2, 1.05)
            y += 26
            for i, (a, b) in enumerate(breaks):
                line = " ".join(w for w, _ in ws[a:b])
                img, l, u = word_picture(face, line, mix(self.ink, self.paper, 0.18))
                x = W / 2 - face.width(line) / 2
                parts.append(Part(img, x - l, y + face.cap - u, 4, "fade", 9, box=(x, y, x + face.width(line), y + face.cap)))
                y += face.size * 1.05
        top = int(y + 92)
        if link:
            parts.append(self.profile_link(link, LEFT + 40, top + 150, LOW_RIGHT - LEFT - 40, 8))
        else:
            parts.append(self.typing(word, get, LEFT + 40, top + 150, LOW_RIGHT - LEFT - 40, 15)[0])

        def panel(f):
            k = 1 if still else glide((f + 1) / 15)
            return (110 * k, top * k, W - 220 * k, H - top * k + 60 * k, 0, 430 * k)
        return Scene(parts, page=self.paper, panel=panel)

    def split(self):
        return self.paper, (28, 28, W - 56, 858, 30, 30), (28, 910, W - 56, H - 938, 30, 30), 898


LOOKS = {"loud": Loud, "daylight": Daylight, "hearth": Hearth}
