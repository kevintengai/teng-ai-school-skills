"""The glowing face on the robot's glass. One small picture per frame, drawn with numpy, so nothing has to be installed.

Every eye and mouth is a distance to an edge, so one expression can melt into the next.
"""
import os, shutil
import numpy as np
import bpy

W, H = 576, 384
K = W / 768                                                                               # the shapes were designed on a 768 x 512 glass
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
X, Y = (X - W / 2 + .5) / K, (H / 2 - Y - .5) / K                                         # the middle of the glass is 0, 0 and up is plus
GLOWS = {'cyan': (92, 232, 255), 'green': (120, 255, 170), 'amber': (255, 205, 92), 'pink': (255, 150, 205), 'white': (225, 245, 255)}

# what he feels: eyes, mouth
MOODS = {'calm': ('open', 'smile'), 'neutral': ('open', 'flat'), 'focus': ('focus', 'flat'), 'strain': ('squeeze', 'grit'), 'wow': ('wide', 'oh'), 'happy': ('happy', 'joy'),
         'proud': ('happy', 'smile'), 'sad': ('sad', 'frown'), 'worried': ('sad', 'wobble'), 'annoyed': ('half', 'flat'), 'angry': ('focus', 'grit'), 'asleep': ('shut', 'flat'), 'smirk': ('half', 'smirk'),
         'curious': ('wide', 'flat')}


def _pill(cx, cy, w, h):
    r = min(w, h) / 2
    qx, qy = np.abs(X - cx) - w / 2 + r, np.abs(Y - cy) - h / 2 + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def _stroke(pts, r):
    d = np.full_like(X, 1e9)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        vx, vy = bx - ax, by - ay
        t = np.clip(((X - ax) * vx + (Y - ay) * vy) / (vx * vx + vy * vy + 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(X - ax - vx * t, Y - ay - vy * t))
    return d - r


def _blob(pts, r):
    """a filled outline with rounded corners"""
    d = _stroke(pts + pts[:1], 0)
    inside = np.zeros_like(X, bool)
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        c = (ay > Y) != (by > Y)
        inside ^= c & (X < (bx - ax) * (Y - ay) / ((by - ay) if by != ay else 1e-9) + ax)
    return np.where(inside, -d, d) - r


EYE = 164                                                                                 # how far each eye is from the middle


def _eye(kind, s, cx, cy, k):
    if kind == 'open':
        return _pill(cx, cy, 98, 160)
    if kind == 'shut':
        return _pill(cx, cy - 14, 116, 24)
    if kind == 'wide':
        return _pill(cx, cy + 6, 122, 178)
    if kind == 'focus':                                                                   # the inner top corner is cut off: he means it
        return np.maximum(_pill(cx, cy - 6, 108, 142), (X - cx) * (-s * .42) + (Y - cy - 26) * .91)
    if kind == 'half':                                                                    # the lid is halfway down: not impressed
        return np.maximum(_pill(cx, cy - 4, 106, 156), (Y - cy - 14))
    if kind == 'sad':                                                                     # the outer top corner is cut off
        return np.maximum(_pill(cx, cy - 4, 102, 150), (X - cx) * (s * .44) + (Y - cy - 30) * .90)
    if kind == 'squeeze':
        a = 54 + 4 * np.sin(k * 2.3)
        return _stroke([(cx + s * a, cy + a * .86), (cx - s * a * .72, cy), (cx + s * a, cy - a * .86)], 18)
    if kind == 'happy':
        return _stroke([(cx + 62 * t, cy + 34 - 62 * t * t) for t in np.linspace(-1, 1, 13)], 21)
    return _pill(cx, cy, 98, 160)


def _mouth(kind, cx, cy, k):
    if kind == 'smile':
        return _stroke([(cx + 44 * t, cy + 20 * t * t - 14) for t in np.linspace(-1, 1, 9)], 12)
    if kind == 'frown':
        return _stroke([(cx + 42 * t, cy - 22 * t * t + 4) for t in np.linspace(-1, 1, 9)], 12)
    if kind == 'smirk':
        return _stroke([(cx + 40 * t + 8, cy + 20 * max(0, t) ** 2 - 8) for t in np.linspace(-1, 1, 9)], 12)
    if kind == 'flat':
        return _stroke([(cx - 33, cy - 4), (cx + 33, cy + 4)], 12)
    if kind == 'oh':
        return _pill(cx, cy - 8, 58, 68)
    if kind in ('grit', 'wobble'):
        h = 11 if kind == 'grit' else 7
        return _stroke([(cx + x, cy + (h if i % 2 else -h) * (1 + .25 * np.sin(k * 2.1 + i))) for i, x in enumerate((-66, -40, -13, 14, 41, 67) if kind == 'grit' else (-46, -23, 0, 23, 46))], 11)
    if kind == 'joy':
        top = [(cx - 74, cy + 16), (cx + 74, cy + 16)]
        return _blob(top + [(cx + 74 * np.cos(a), cy + 16 - 66 * np.sin(a)) for a in np.linspace(.22, np.pi - .22, 13)], 7)
    return _stroke([(cx - 33, cy - 4), (cx + 33, cy + 4)], 12)


def draw(e0, e1, te, m0, m1, tm, lx, ly, k, glow='cyan'):
    """eyes melt from e0 to e1 (te), the mouth from m0 to m1 (tm). lx, ly: where he looks. k: a number that shakes the strained ones"""
    G, WHITE = np.array(GLOWS.get(glow, GLOWS['cyan']), np.float32) / 255, np.array([240, 252, 255], np.float32) / 255
    shake = 1.6 * np.sin(k * 2.4) if e1 == 'squeeze' else 0
    out = np.zeros((H, W, 3), np.float32)
    for s in (-1, 1):
        cx, cy = s * EYE + lx, 16 + ly + shake
        d = _eye(e1, s, cx, cy, k) * te + (_eye(e0, s, cx, cy, k) * (1 - te) if te < 1 else 0)
        a, g = np.clip(.5 - d * K / 1.5, 0, 1)[..., None], (np.exp(-np.maximum(d, 0) / 30) * .40)[..., None]
        out = 1 - (1 - out) * (1 - g * G)
        out = out * (1 - a) + a * G * (1 - .10 * np.clip((cy - Y) / 90, 0, 1)[..., None])
        full = ('open', 'wide', 'focus', 'half', 'sad')
        shine = (te if e1 in full else 0) + ((1 - te) if e0 in full else 0)
        if shine > .02:                                                                   # the little white light in each eye
            up = {'focus': 14, 'half': -16, 'sad': 10}.get(e1, 44)
            h = np.clip(.5 - (np.hypot((X - cx + 17) / 17, (Y - cy - up) / 20) - 1) * 9, 0, 1)[..., None] * min(1, shine) * (d < 0)[..., None]
            out = out * (1 - h) + h
    d = _mouth(m1, lx * .8, -92 + ly * .8, k) * tm + (_mouth(m0, lx * .8, -92 + ly * .8, k) * (1 - tm) if tm < 1 else 0)
    a, g = np.clip(.5 - d * K / 1.5, 0, 1)[..., None], (np.exp(-np.maximum(d, 0) / 22) * .22)[..., None]
    out = 1 - (1 - out) * (1 - g * G)
    return out * (1 - a) + a * WHITE


def glass():
    """the dark glass itself: a little lighter at the top left, with one curved line of light"""
    t = np.clip((-X * .55 + Y * .85) / 420 + .42, 0, 1)[..., None]
    c0, c1 = np.array([9, 20, 48], np.float32) / 255, np.array([32, 54, 104], np.float32) / 255
    p = c0 + (c1 - c0) * t ** 1.4
    arc = [(-318 + 150 * (1 - np.cos(a)), 62 + 128 * np.sin(a)) for a in np.linspace(.15, 1.45, 14)]
    a = np.clip(.5 - _stroke(arc, 11) * K / 2, 0, 1)[..., None] * .55
    return p * (1 - a) + a * np.array([88, 122, 190], np.float32) / 255


def save_png(a, path):
    """numpy picture (0 to 1, top row first) to a file, with Blender's own writer"""
    h, w = a.shape[:2]
    im = bpy.data.images.new('out', w, h, alpha=False)
    buf = np.ones((h, w, 4), np.float32)
    buf[..., :3] = np.clip(a, 0, 1)[::-1]
    im.pixels.foreach_set(buf.ravel())
    im.filepath_raw, im.file_format = path, 'PNG'
    im.save()
    bpy.data.images.remove(im)


def write_faces(folder, states, glow='cyan'):
    """states: one per frame, (e0, e1, te, m0, m1, tm, lx, ly, k). Frames that look the same are copied, not drawn again"""
    os.makedirs(folder, exist_ok=True)
    seen = {}
    for i, (e0, e1, te, m0, m1, tm, lx, ly, k) in enumerate(states):
        moving = 'squeeze' in (e0, e1) or {'grit', 'wobble'} & {m0, m1}
        te, tm = round(te, 2), round(tm, 2)
        key = (e1 if te >= 1 else e0, e1, te, m1 if tm >= 1 else m0, m1, tm, round(lx / 2) * 2, round(ly / 2) * 2, round(k, 2) if moving else 0)
        path = os.path.join(folder, f'{i:04d}.png')
        if key in seen:
            shutil.copyfile(seen[key], path)
        else:
            save_png(draw(*key, glow), path)
            seen[key] = path
    return len(seen)
