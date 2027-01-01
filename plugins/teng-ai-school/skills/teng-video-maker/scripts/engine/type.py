"""Letters, line breaks, and the little pictures each word becomes. Part of the locked engine."""
import colorsys
import functools
import itertools
import re
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FONTS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts"))


@functools.lru_cache(None)
def _font(file, size):
    path = file if os.path.isabs(file) else os.path.join(FONTS, file)
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.BASIC)


@functools.lru_cache(None)
def _has(file, char):
    f = _font(file, 40)
    return char.isspace() or bytes(f.getmask(char)) != bytes(f.getmask("\uffff"))


def clean(text, file):
    """Drop what the font can't draw (emoji, mostly), so nobody sees an empty box."""
    text = text.replace("\u00a0", " ").replace("...", "…")
    return " ".join("".join(c if _has(file, c) else "" for c in text).split())


class Face:
    """One font at one size, with letter spacing."""

    def __init__(self, file, size, track=0.0):
        self.file, self.size, self.f, self.track = file, int(size), _font(file, int(size)), track * size
        self.cap = -self.f.getbbox("H", anchor="ls")[1]
        self.xh = -self.f.getbbox("x", anchor="ls")[1]
        self.top = -min(self.f.getbbox(c, anchor="ls")[1] for c in "bdÉ")
        self.drop = self.f.getbbox("gpy", anchor="ls")[3]
        self.space = self.f.getlength(" ") + self.track

    def rise(self, text):
        """How far accents stick up above the capitals."""
        return max(0, -min(self.f.getbbox(c, anchor="ls")[1] for c in text) - self.cap) if text else 0

    def steps(self, text):
        """Where each letter starts."""
        x, out = 0.0, []
        for i, c in enumerate(text):
            out.append(x)
            pair = text[i:i + 2]
            x += self.f.getlength(pair) - self.f.getlength(pair[1]) if len(pair) == 2 else self.f.getlength(c)
            x += self.track
        return out, x - self.track if text else 0.0

    def width(self, text):
        return self.steps(text)[1]

    def write(self, draw, x, baseline, text, fill):
        for c, dx in zip(text, self.steps(text)[0]):
            draw.text((x + dx, baseline), c, font=self.f, fill=fill, anchor="ls")


def parse(text, upper=False):
    """Split into words. *Stars* mark the words that matter. Gives back (word, starred)."""
    words, now, star, starred = [], "", False, False
    for c in text + " ":
        if c == "*":
            star = not star
            continue
        if c.isspace():
            if now:
                words.append((now.upper() if upper else now, starred))
            now, starred = "", False
        else:
            now += c
            starred = starred or star
    return words


NUMBERS = {"one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "twenty", "thirty", "forty", "fifty", "hundred", "thousand", "million"}
LITTLE = {"a", "an", "the", "of", "to", "my", "your", "our", "in", "on", "at", "for", "and", "or"}


def ties(words, poster=False):
    """How much it hurts to start a new line at each word. "2 days" and words with the same star belong together."""
    out, run = [0.0], [0] * len(words)
    for i, (_, s) in enumerate(words):  # how many starred words sit together
        if s:
            run[i] = 1 + (run[i - 1] if i and words[i - 1][1] else 0)
    for i in range(len(words) - 2, -1, -1):
        if words[i][1] and words[i + 1][1]:
            run[i] = run[i + 1]
    for i, ((a, s), (b, t)) in enumerate(zip(words, words[1:])):
        bare = re.sub(r"[^a-z0-9]", "", a.lower())
        ends = re.search(r"[.,!?;:]$", a)
        out.append(0.0 if ends else 0.4 if bare.isdigit() or bare in NUMBERS else (0.2 if run[i] == 2 else 0.06 if poster or run[i] > 4 else 0.12) if s and t else 0.12 if bare == "i" else 0.05 if bare in LITTLE else 0.0)
    return out


def wrap(widths, space, room, lines=None, tied=None):
    """Break words into balanced lines. Gives back a list of (first, past-the-last), or None if they don't fit."""
    n = len(widths)
    if not n or max(widths) > room:
        return None
    total = lambda a, b: sum(widths[a:b]) + space * (b - a - 1)

    @functools.lru_cache(None)
    def best(a, left):
        if a == n:
            return (0.0, ()) if left == 0 or lines is None else None
        if lines is not None and left == 0:
            return None
        pick = None
        for b in range(a + 1, n + 1):
            w = total(a, b)
            if w > room:
                break
            rest = best(b, left - 1 if lines is not None else 0)
            if rest is None:
                continue
            last = b == n
            cost = ((room - w) / room) ** 2 * (0.35 if last else 1.0) + rest[0]
            if last and a > 0 and b - a == 1 and w < room * 0.35:
                cost += 0.5
            if lines is None:
                cost += 0.25
            if tied and b < n:
                cost += tied[b]
            if pick is None or cost < pick[0]:
                pick = (cost, ((a, b), *rest[1]))
        return pick

    found = best(0, lines or 0)
    return list(found[1]) if found else None


def fit(words, file, track, room, tall, biggest, smallest, most_lines, lead):
    """The biggest size where the words fit in the space, a little smaller if that keeps words together. Gives back (face, lines)."""
    tied, found = ties(words), None
    for size in range(biggest, smallest - 1, -2):
        if found and size < found[1].size * 0.8:
            break
        face = Face(file, size, track)
        widths = [face.width(w) for w, _ in words]
        for k in range(1, most_lines + 1):
            lines = wrap(widths, face.space, room, k, tied)
            if lines and face.cap + (len(lines) - 1) * size * lead + face.drop <= tall:
                hurt = max([tied[a] for a, _ in lines[1:]], default=0.0)
                if len(words) > 2 and any(b - a == 1 and widths[a] < room * 0.45 for a, b in lines):
                    hurt = max(hurt, 0.15)  # one short word alone on a line looks like a mistake
                if any(re.search(r"[.!?]$", words[i][0]) for a, b in lines for i in range(a, b - 1)):
                    hurt = max(hurt, 0.12)  # a new sentence starts on a new line
                if hurt < 0.1:
                    return face, lines
                if not found or hurt < found[0]:
                    found = (hurt, face, lines)
    if found:
        return found[1], found[2]
    face = Face(file, smallest, track)
    widths = [min(face.width(w), room) for w, _ in words]
    return face, wrap(widths, face.space, room) or [(0, len(words))]


def lockup(words, file, track, room, tall, biggest, smallest, gap):
    """A poster block. Every line is as wide as the space, so short lines get huge. Gives back [(face, first, past-the-last)]."""
    n = len(words)
    unit = Face(file, 200, track)
    widths = [unit.width(w) / 200 for w, _ in words]
    space = unit.space / 200
    cap = unit.cap / 200
    best, tied, stars = None, ties(words, poster=True), [s for _, s in words]
    for k in range(1, min(4, n) + 1):
        for cuts in itertools.combinations(range(1, n), k - 1):
            edges = (0, *cuts, n)
            sizes = [min(biggest, room / (sum(widths[a:b]) + space * (b - a - 1))) for a, b in zip(edges, edges[1:])]
            height = sum(s * cap for s in sizes) + gap * (k - 1)
            shrink = min(1.0, tall / height)
            sizes = [s * shrink for s in sizes]
            if min(sizes) < smallest:
                continue
            filled = sum(s * (sum(widths[a:b]) + space * (b - a - 1)) for s, a, b in zip(sizes, edges, edges[1:])) / (room * k)
            score = min(sizes) * 1.0 + sum(sizes) / k * 0.25 + filled * 90 - max(sizes) / min(sizes) * 9 - sum(tied[c] for c in cuts) * 300
            if any(stars):  # the word they starred should be the biggest thing there, not a word like "this"
                big = lambda want: max([s for s, a, b in zip(sizes, edges, edges[1:]) if any(stars[a:b]) == want], default=0)
                score -= max(0, big(False) - big(True)) * 0.5
            if best is None or score > best[0]:
                best = (score, [(int(s), a, b) for s, a, b in zip(sizes, edges, edges[1:])])
    if not best:
        return None
    return [(Face(file, s, track), a, b) for s, a, b in best[1]]


def blank(w, h):
    return Image.new("RGBA", (max(1, int(round(w))), max(1, int(round(h)))), (0, 0, 0, 0))


def round_mask(w, h, radius, top=None, over=3):
    """A soft-edged rounded shape. `top` gives the top corners their own radius, for arches."""
    w, h = int(round(w)), int(round(h))
    top = radius if top is None else top
    big = Image.new("L", (w * over, h * over), 0)
    d = ImageDraw.Draw(big)
    r, t = min(radius, w / 2, h / 2) * over, min(top, w / 2, h) * over
    W, H = w * over, h * over
    d.rectangle((t, 0, W - t, H - r), fill=255)
    d.rectangle((0, t, W, H - r), fill=255)
    if r:
        d.rounded_rectangle((0, H - 2 * r - 1, W, H - 1), r, fill=255)
    else:
        d.rectangle((0, H - 1, W, H), fill=255)
    if t:
        d.pieslice((0, 0, 2 * t, 2 * t), 180, 270, fill=255)
        d.pieslice((W - 2 * t, 0, W, 2 * t), 270, 360, fill=255)
    return big.resize((w, h), Image.LANCZOS)


def with_shadow(picture, blur, strength, drop=0, color=(0, 0, 0), grow=0):
    """Put a soft shadow under a picture. Gives back (picture, how far it grew on each side)."""
    pad = int(blur * 2.2) + abs(int(drop)) + grow
    out = blank(picture.width + pad * 2, picture.height + pad * 2)
    shape = Image.new("L", out.size, 0)
    shape.paste(picture.getchannel("A"), (pad, pad + int(drop)))
    if grow:
        shape = shape.filter(ImageFilter.MaxFilter(grow * 2 + 1))
    shape = shape.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: min(255, int(v * strength)))
    shade = Image.new("RGBA", out.size, (*color, 255))
    shade.putalpha(shape)
    out = Image.alpha_composite(out, shade)
    top = blank(*out.size)
    top.paste(picture, (pad, pad))
    return Image.alpha_composite(out, top), pad


def word_picture(face, text, fill, shadow=None):
    """One word as a picture. Gives back (picture, left, up) measured from where the word starts on its baseline."""
    w = face.width(text)
    side = int(face.size * 0.12) + 2
    img = blank(w + side * 2, face.top + face.drop + side * 2)
    face.write(ImageDraw.Draw(img), side, face.top + side, text, fill)
    left, up = side, face.top + side
    if shadow:
        img, pad = with_shadow(img, *shadow)
        left, up = left + pad, up + pad
    return img, left, up


def see_through(picture, amount):
    if amount >= 0.999:
        return picture.getchannel("A")
    return ImageChops.multiply(picture.getchannel("A"), Image.new("L", picture.size, int(255 * max(0, amount))))


def rgb(color):
    c = color.lstrip("#")
    if len(c) == 3:
        c = "".join(x * 2 for x in c)
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def brightness(color):
    part = [(v / 255 / 12.92) if v / 255 <= 0.03928 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in color]
    return 0.2126 * part[0] + 0.7152 * part[1] + 0.0722 * part[2]


def contrast(a, b):
    a, b = sorted((brightness(a), brightness(b)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def reads_on(color, dark=(14, 15, 18), light=(255, 255, 255)):
    """Near-black or white, whichever is easier to read on this color."""
    return dark if contrast(color, dark) >= contrast(color, light) else light


def mix(a, b, k):
    return tuple(int(round(x + (y - x) * k)) for x, y in zip(a, b))


def strong_on(color, back, need=3.0):
    """Nudge a color until it can be read on a background. It gets deeper, not muddier."""
    if contrast(color, back) >= need:
        return color
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in color))
    down = brightness(back) > 0.3
    for i in range(1, 41):
        k = i / 40
        now = tuple(int(round(v * 255)) for v in colorsys.hls_to_rgb(h, l * (1 - k) if down else l + (1 - l) * k, min(1, s + (0.25 * k if s > 0.08 else 0))))
        if contrast(now, back) >= need:
            return now
    return (0, 0, 0) if down else (255, 255, 255)
