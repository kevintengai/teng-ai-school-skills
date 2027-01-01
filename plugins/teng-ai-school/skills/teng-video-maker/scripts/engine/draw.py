"""Puts the picture, the frame around it and the words together. Part of the locked engine."""
import functools

import numpy as np
from PIL import Image

from .media import H, W
from .type import round_mask


@functools.lru_cache(8)
def _black_to(amount):
    return [int(v * (1 - amount / 100)) for v in range(256)] * 3


@functools.lru_cache(64)
def _mask(w, h, r, t):
    return round_mask(w, h, r, t, over=2)


def place(picture, wide, tall, zoom=1.0, focus=(0.5, 0.5)):
    """Crop a picture to a shape and zoom in a little. The focus spot stays where it is, so a face doesn't drift."""
    ph, pw = picture.shape[:2]
    shape, zoom = wide / tall, max(1.0, zoom)
    cw, ch = (pw, pw / shape) if pw / ph < shape else (ph * shape, ph)
    cw, ch = cw / zoom, ch / zoom
    x, y = focus[0] * (pw - cw), focus[1] * (ph - ch)
    size = (int(round(wide)), int(round(tall)))
    if (pw, ph) == size and zoom == 1.0:
        return Image.fromarray(picture)
    return Image.fromarray(picture).resize(size, Image.BILINEAR, box=(x, y, x + cw, y + ch))


def paint(scene, picture, f, zoom=1.0, focus=(0.5, 0.5), second=None, rects=None, zoom2=1.0, focus2=(0.5, 0.5)):
    """One finished frame."""
    if second is not None:
        page, a, b, _ = rects
        base = Image.new("RGB", (W, H), page)
        for pic, (x, y, w, h, r, t), z, c in ((picture, a, zoom, focus), (second, b, zoom2, focus2)):
            part = place(pic, w, h, z, c)
            base.paste(part, (int(x), int(y)), _mask(int(w), int(h), r, t) if r or t else None)
    else:
        x, y, w, h, r, t = scene.panel(f)
        if scene.page is None or (w >= W - 0.5 and h >= H - 0.5):
            base = place(picture, W, H, zoom, focus)
        else:
            base = Image.new("RGB", (W, H), scene.page)
            part = place(picture, w, h, zoom, focus)
            mask = _mask(part.width, part.height, round(r), round(t)) if r >= 1 or t >= 1 else None
            base.paste(part, (int(round(x)), int(round(y))), mask)
    dark = scene.dim(f) if scene.dim else 0
    if dark > 0.01:
        base = base.point(_black_to(int(round(dark * 100))))
    for soft in (scene.shade, scene.under):
        if soft:
            base.paste(soft[0], (0, soft[1]), soft[0])
    for part in scene.parts:
        part.paint(base, f)
    return base


def edge_color(picture):
    """If a picture sits on a plain background, the color of that background. Otherwise None."""
    ph, pw = picture.shape[:2]
    k = max(4, pw // 60)
    edges = np.concatenate([picture[:k].reshape(-1, 3), picture[-k:].reshape(-1, 3), picture[:, :k].reshape(-1, 3), picture[:, -k:].reshape(-1, 3)]).astype(float)
    return tuple(int(v) for v in np.median(edges, 0)) if edges.std(0).max() < 9 else None
