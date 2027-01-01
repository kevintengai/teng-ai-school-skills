"""Sound effects made from nothing but numbers, so there's nothing to download and nobody to credit. Also reads, trims and levels a voice recording."""
import math, os, wave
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


def match(a, texts):
    """which piece of a recording belongs to which line: [(start, end, [phrase numbers]), ...], or None when it can't tell.
    People pause in the middle of a line, so pieces are put together until the lengths fit the words"""
    for gap in (.32, .22, .15):                                                            # fewer pieces than lines? Listen for shorter pauses
        P = phrases(a, gap)
        if len(P) >= len(texts):
            break
    n, m = len(P), len(texts)
    if n < m or not m:
        return None
    say = [max(1, len(t)) for t in texts]
    speed = sum(e - s for s, e in P) / sum(say)
    INF = 1e9
    best = [[(INF, 0)] * (m + 1) for _ in range(n + 1)]
    best[0][0] = (0., 0)
    for j in range(1, m + 1):
        want = speed * say[j - 1]
        for i in range(j, n + 1):
            for k in range(j - 1, i):                                                      # phrases k to i-1 are line j
                if best[k][j - 1][0] >= INF:
                    continue
                talk, inside = sum(e - s for s, e in P[k:i]), sum(P[q + 1][0] - P[q][1] for q in range(k, i - 1))
                c = best[k][j - 1][0] + ((talk - want) / (want + .3)) ** 2 + .9 * inside
                if c < best[i][j][0]:
                    best[i][j] = (c, k)
    out, i = [], n
    for j in range(m, 0, -1):
        k = best[i][j][1]
        out.append((P[k][0], P[i - 1][1], list(range(k + 1, i + 1))))
        i = k
    return out[::-1]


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
