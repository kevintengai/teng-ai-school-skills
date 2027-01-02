"""Sound effects made from nothing but numbers, so there's nothing to download and nobody to credit. Also reads, trims and levels a voice recording."""
import math, os, re, wave
import numpy as np

RATE = 48000


def _t(sec):
    return np.arange(int(RATE * sec)) / RATE


def _noise(n, lo, hi, seed=1):
    """noise between two pitches"""
    x = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / RATE)
    x *= np.clip((f - lo * .7) / (lo * .3 + 1), 0, 1) * np.clip((hi * 1.3 - f) / (hi * .3 + 1), 0, 1)
    y = np.fft.irfft(x, n)
    return y / (np.abs(y).max() + 1e-9)


def _sweep(f0, f1, sec, bend=1.):
    t = _t(sec)
    f = f0 + (f1 - f0) * (t / sec) ** bend
    return np.sin(2 * np.pi * np.cumsum(f) / RATE)


def _env(n, attack, decay):
    t = np.arange(n) / RATE
    return np.clip(t / max(attack, 1e-4), 0, 1) * np.exp(-np.maximum(0, t - attack) / decay)


def step(p=1.):                                                                           # a small foot on wood
    t = _t(.09)
    y = np.sin(2 * np.pi * 410 * p * t) * np.exp(-t / .014) + .6 * np.sin(2 * np.pi * 905 * p * t) * np.exp(-t / .008)
    return y + .35 * _noise(len(t), 700, 4200, 3) * np.exp(-t / .006)


def thud(p=1.):                                                                           # something heavy lands
    y = _sweep(128 * p, 46 * p, .42, .5) * _env(int(RATE * .42), .002, .10)
    k = int(RATE * .16)
    y[:k] += .5 * _noise(k, 90, 900, 5) * _env(k, .001, .022)
    return y


def hop(p=1.):
    return _sweep(250 * p, 560 * p, .15, .7) * np.sin(np.pi * _t(.15) / .15) ** .7 * .8


def boing(p=1.):
    t = _t(.55)
    return np.sin(2 * np.pi * 170 * p * t + 9 * np.exp(-t / .16) * np.sin(2 * np.pi * 13 * t)) * np.exp(-t / .17)


def _bell(f, sec, decay):
    t = _t(sec)
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t / (decay / k ** .7)) for k, a in ((1, 1), (2.76, .35), (5.4, .12))) * np.clip(t / .002, 0, 1)


def ding(p=1.):
    return _bell(784 * p, .9, .26)


def sparkle(p=1.):
    out = np.zeros(int(RATE * 1.3))
    for i, k in enumerate((1, 1.25, 1.5, 2, 2.5, 3)):
        b = _bell(1046 * p * k, .7, .16) * (.9 - .08 * i)
        a = int(RATE * .065 * i)
        out[a:a + len(b)] += b[:len(out) - a]
    return out


def pop(p=1.):
    return _sweep(330 * p, 980 * p, .075, .6) * np.sin(np.pi * _t(.075) / .075) ** .5


def click(p=1.):
    n = int(RATE * .03)
    return _noise(n, 1500 * p, 6000 * p, 8) * _env(n, .0005, .004)


def creak(p=1.):                                                                          # wood under strain
    sec = .55
    t = _t(sec)
    rate = 46 + 34 * np.sin(np.pi * t / sec)
    teeth = (np.cumsum(rate) / RATE) % 1
    y = np.exp(-teeth * 9) * np.sin(2 * np.pi * (520 * p + 160 * p * t / sec) * t)
    return y * np.sin(np.pi * t / sec) ** .6


def whoosh(p=1.):
    sec = .5
    n, t = int(RATE * sec), _t(sec)
    a, b = _noise(n, 220 * p, 900 * p, 11), _noise(n, 900 * p, 3200 * p, 12)
    return (a * (1 - t / sec) + b * t / sec) * np.sin(np.pi * (t / sec) ** 1.4) ** 1.6


def splash(p=1.):
    n = int(RATE * .5)
    y = _noise(n, 600 * p, 7000, 21) * _env(n, .004, .09)
    for i in range(5):
        b = pop(p * (1.1 + .25 * i)) * .4
        a = int(RATE * (.06 + .055 * i))
        y[a:a + len(b)] += b
    return y


def drip(p=1.):
    return _sweep(620 * p, 1500 * p, .09, 1.6) * _env(int(RATE * .09), .002, .03)


def sad(p=1.):                                                                            # two soft notes that go down
    out = np.zeros(int(RATE * .95))
    for a, f0, f1, sec in ((0, 392, 380, .32), (.34, 330, 292, .58)):
        t = _t(sec)
        y = (_sweep(f0 * p, f1 * p, sec) + .3 * _sweep(f0 * p * 2, f1 * p * 2, sec)) * np.sin(np.pi * np.clip(t / sec, 0, 1)) ** .6
        k = int(RATE * a)
        out[k:k + len(y)] += y[:len(out) - k]
    return out * .7


KINDS = {f.__name__: f for f in (step, thud, hop, boing, ding, sparkle, pop, click, creak, whoosh, splash, drip, sad)}
LEVEL = {'step': .30, 'thud': .85, 'hop': .22, 'boing': .35, 'ding': .30, 'sparkle': .26, 'pop': .30, 'click': .25, 'creak': .32, 'whoosh': .34, 'splash': .36, 'drip': .32, 'sad': .28}


def read(path):
    """any recording, as one channel at our rate. Blender reads the file, so phone recordings work"""
    import aud
    s = aud.Sound(path)
    rate, ch = s.specs
    a = np.asarray(s.data(), np.float32).reshape(-1, int(ch)).mean(axis=1)
    if int(rate) != RATE:
        n = int(len(a) * RATE / rate)
        a = np.interp(np.arange(n) * rate / RATE, np.arange(len(a)), a).astype(np.float32)
    return a


def loudness(a, hop_=.02):
    """how loud every little piece is, in decibels"""
    n = int(RATE * hop_)
    k = len(a) // n
    return 20 * np.log10(np.sqrt((a[:k * n].reshape(k, n) ** 2).mean(axis=1)) + 1e-6)


def phrases(a, gap=.32, pad=.06):
    """where somebody is talking: [(start, end), ...] in seconds. A pause longer than `gap` splits two phrases"""
    db = loudness(a)
    if not len(db):
        return []
    loud, quiet = np.percentile(db, 92), np.percentile(db, 12)
    on = db > max(quiet + (loud - quiet) * .38, loud - 30)
    out, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j + 1 < len(on) and (on[j + 1] or on[j + 1:j + 1 + int(gap / .02)].any()):
                j += 1
            if (j - i) * .02 > .16:
                out.append((max(0., i * .02 - pad), min(len(a) / RATE, (j + 1) * .02 + pad)))
            i = j + 1
        i += 1
    return out


def shape(a):
    """what a piece of talking sounds like: 12 numbers for every 1/50 second. Two takes of the same words look alike"""
    h, n = RATE // 50, RATE // 25
    a = np.pad(a, (0, max(0, n + h - len(a))))
    w = a[np.arange(n)[None] + h * np.arange((len(a) - n) // h + 1)[:, None]] * np.hanning(n)
    m = 1127 * np.log(1 + np.fft.rfftfreq(n, 1 / RATE) / 700)[None]
    edge = np.linspace(1127 * math.log(1 + 120 / 700), 1127 * math.log(1 + 6500 / 700), 26)
    bands = np.clip(np.minimum((m - edge[:-2, None]) / (edge[1:-1] - edge[:-2])[:, None], (edge[2:, None] - m) / (edge[2:] - edge[1:-1])[:, None]), 0, None)
    return np.log(np.abs(np.fft.rfft(w)) ** 2 @ bands.T + 1e-7) @ np.cos(np.pi * np.outer(np.arange(24) + .5, np.arange(1, 13)) / 24)


def far(A, B):
    """how different A is from the beginning of B. One of them may be faster. The end counts extra, or "same robot" would be the start of "same crate" """
    n = len(A)
    B = B[:int(n * 1.7) + 6]
    m = len(B)
    if n < 6 or m < n * .6:
        return 9.
    D = np.sqrt(((A[:, None] - B[None]) ** 2).sum(-1))
    cost, came = np.full((n, m), 1e9), np.zeros((n, m), int)
    cost[0, :6] = D[0, :6]
    for i in range(1, n):
        way = np.full((3, m), 1e9)                                                         # both move on, B skips one, A skips one
        way[0, 1:] = cost[i - 1, :-1]
        way[1, 2:] = cost[i - 1, :-2] + .15
        if i > 1:
            way[2, 1:] = cost[i - 2, :-1] + D[i - 1, 1:] + .15
        came[i] = way.argmin(0)
        cost[i] = way.min(0) + D[i]
    j, i, h = int(cost[-1].argmin()), n - 1, n // 2
    whole = float(cost[-1, j])
    if whole > 1e8:
        return 9.
    while i > h:                                                                           # walk back to the middle
        i, j = (i - 2, j - 1) if came[i, j] == 2 else (i - 1, j - 1 - came[i, j])
    first = float(cost[i, j])
    return max(whole / n, .5 * whole / n + .5 * (whole - first) / (n - 1 - i))


def again(a, P):
    """for every phrase, 0 to 1: are these the words that come again later? Then they started over, that line or the whole thing"""
    F = [shape(a[int(s * RATE):int(e * RATE)]) for s, e in P]
    n = len(F)
    if n < 4:
        return [0.] * n
    every = np.concatenate(F)
    F = [(f - every.mean(0)) / (every.std(0) + 1e-6) for f in F]
    like = np.zeros((n, n))
    for i, f in enumerate(F):
        d = {j: far(f, g) for j, g in enumerate(F) if j != i}
        other = sorted(v for v in d.values() if v < 9)
        usual = float(np.median(other[len(other) // 3:])) if len(other) > 2 else 0.        # what two different sentences are like in this voice
        for j in range(i + 1, n if usual else 0):
            like[i, j] = min(1., max(0., (.84 - d[j] / usual) / .16))
    def both(i, j):                                                                        # further away, it only counts when a phrase next to it comes again next to it, too
        side = [(i + x, j + y) for x, y in ((1, 1), (1, 2), (2, 1), (2, 2), (-1, -1), (-1, -2), (-2, -1), (-2, -2))]
        return min(like[i, j], max(like[x, y] for x, y in side if 0 <= x < y < n) if any(0 <= x < y < n for x, y in side) else 0.)
    return [max([0.] + [like[i, j] if j < i + 4 else both(i, j) for j in range(i + 1, n)]) for i in range(n)]


def match(a, texts, more=False):
    """which piece of a recording belongs to which line: [(start, end, [its pieces]), ...], or None when it can't tell.
    People pause in the middle of a line, talk before the first one, and start a line over. So pieces get put together, and pieces get left out.
    It goes by how long and how alike they are. It doesn't know the words. more=True also gives the ones it left out: [(start, end, how sure we are that it's said again), ...]"""
    m, top = len(texts), None
    say = [sum(3.5 if c.isdigit() else 1 for c in t) or 1 for t in texts]                  # numbers take longer to say than they look
    echo = [w[:1] and w[0] in w[1:] for w in (re.findall(r"[^\W_]+", t.lower()) for t in texts)]       # "Same robot. Same crate." sounds like starting over, and it isn't
    stops = [len(re.findall(r'[.!?,;:]\s+\S', t)) for t in texts]                         # where people take a breath, and some of them take a long one
    for round_, gap in enumerate((.32, .22, .15)):                                         # two lines stuck together? Listen for shorter pauses
        P = phrases(a, gap)
        n = len(P)
        if not m or n < m or n > 80:
            continue
        rep = again(a, P)
        plain = [.55 if e - s < .7 else .75 for s, e in P]                                  # leaving a piece out costs something, and a lot less when it's said again
        drop = [[(p - (p - .1) * r * (0 if j == m else .4 if echo[j] else 1)) * (.7 if j in (0, m) else 1) for j in range(m + 1)] for p, r in zip(plain, rep)]       # people chat before the first line and after the last one
        talk = np.concatenate([[0.], np.cumsum([e - s for s, e in P])])
        rest = np.array([.5 * ((P[q + 1][0] - P[q][1]) / .6) ** 2 for q in range(n - 1)] + [0.])
        breath, rest = (np.concatenate([[0.], np.cumsum(x)]) for x in (np.minimum(rest / 2, .45), rest))
        for speed in np.geomspace(9, 24, 14):                                              # letters a second
            best = [[(1e9, 0, True)] * (m + 1) for _ in range(n + 1)]
            best[0][0] = (0., 0, True)
            for i in range(1, n + 1):
                best[i][0] = (best[i - 1][0][0] + drop[i - 1][0], i - 1, True)
                for j in range(1, min(i, m) + 1):
                    want = .22 + say[j - 1] / speed
                    b = (best[i - 1][j][0] + drop[i - 1][j], i - 1, True)
                    for k in range(max(j - 1, i - 6), i):                                  # phrases k to i-1 are line j
                        quiet = breath if i - 1 - k <= stops[j - 1] else rest
                        c = best[k][j - 1][0] + ((talk[i] - talk[k] - want) / (.2 + .25 * want)) ** 2 + quiet[i - 1] - quiet[k] + .1 * (i - 1 - k) + (.7 * max(rep[k:i]) if i - k < 2 or not echo[j - 1] else 0)
                        if c < b[0]:
                            b = (c, k, False)
                    best[i][j] = b
            c = best[n][m][0] + .5 * (math.log(speed / 15) / .3) ** 2 + .25 * round_
            if top is None or c < top[0]:
                out, left, i, j = [], [], n, m
                while i:
                    _, k, gone = best[i][j]
                    if gone:
                        left.append((*P[k], rep[k]))
                    else:
                        out.append((P[k][0], P[i - 1][1], P[k:i]))
                        j -= 1
                    i = k
                top = (c, out[::-1], left[::-1])
    return None if top is None else top[1:] if more else top[1]


def level(a, target=-17.):
    """bring a voice to the same loudness every time, measured only where somebody talks"""
    db = loudness(a)
    talk = db[db > np.percentile(db, 92) - 22]
    return a * 10 ** ((target - 10 * math.log10(np.mean(10 ** (talk / 10)))) / 20)


def loud(a):
    """how loud people hear it, measured the way apps measure it (LUFS)"""
    z = np.exp(-2j * np.pi * np.fft.rfftfreq(len(a)))
    H = (1.53512485958697 - 2.69169618940638 * z + 1.19839281085285 * z ** 2) / (1 - 1.69065929318241 * z + .73248077421585 * z ** 2) * (1 - 2 * z + z ** 2) / (1 - 1.99004745483398 * z + .99007225036621 * z ** 2)
    k = np.fft.irfft(np.fft.rfft(a) * np.abs(H), len(a))
    hop_, c = RATE // 10, np.concatenate([[0.], np.cumsum(k.astype(np.float64) ** 2)])
    at = np.arange(0, max(1, len(a) - 4 * hop_), hop_)
    p = 2 * (c[np.minimum(at + 4 * hop_, len(a))] - c[at]) / (4 * hop_) + 1e-12           # two speakers
    p = p[-.691 + 10 * np.log10(p) > -70] if (-.691 + 10 * np.log10(p) > -70).any() else p
    p = p[10 * np.log10(p) > 10 * np.log10(p.mean()) - 10]
    return -.691 + 10 * np.log10(p.mean())


def mix(length, cues, voice=None, effects=1., volume=1.):
    """the whole soundtrack. cues: (second, kind, volume, pitch). voice: [(second it starts, samples), ...]"""
    n = int(RATE * length)
    out = np.zeros(n + RATE, np.float32)
    talk = np.zeros(n + RATE, np.float32)
    for t, a in voice or []:
        k = int(t * RATE)
        a = a[:max(0, len(talk) - k)]
        talk[k:k + len(a)] += a
    made = {}
    for t, kind, vol, pitch in cues:
        if kind not in KINDS:
            print(f"note: there's no sound called '{kind}'. Pick one of: {', '.join(KINDS)}")
            continue
        if t >= length:
            continue
        key = (kind, round(pitch, 3))
        if key not in made:
            y = KINDS[kind](pitch).astype(np.float32)
            made[key] = y / (np.abs(y).max() + 1e-9)
        y = made[key] * vol * LEVEL[kind] * effects
        k = int(max(0, t) * RATE)
        y = y[:len(out) - k]
        out[k:k + len(y)] += y
    if voice:                                                                             # effects step back while somebody talks
        w = int(RATE * .05)
        busy = np.convolve((np.abs(talk) > .02).astype(np.float32), np.ones(w) / w, 'same') > .02
        out *= 1 - .45 * np.convolve(busy.astype(np.float32), np.ones(w * 3) / (w * 3), 'same')
    s = (out + talk)[:n]
    s[-int(RATE * .15):] *= np.linspace(1, 0, int(RATE * .15))
    if np.abs(s).max() < 1e-4 or volume <= 0:
        return s * 0
    want, g = (-15. if voice else -17.), 1.                                               # every film comes out equally loud, and the peaks get rounded off
    for _ in range(4):
        g = min(12., g * 10 ** ((want - loud(np.tanh(s * g) * .93)) / 20))
    return np.tanh(s * g) * .93 * min(1., volume)


def write(path, a):
    w = wave.open(path, 'wb')
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE)
    s = (np.clip(a, -.98, .98) * 32767).astype('<i2')
    w.writeframes(np.repeat(s[:, None], 2, axis=1).tobytes())
    w.close()
    return path
