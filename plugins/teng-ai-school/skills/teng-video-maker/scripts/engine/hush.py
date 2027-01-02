"""Turns down what's behind a voice, like a fan, a fridge or a TV. Part of the locked engine."""
import numpy as np

from .media import RATE, level, sound

SIZE, HOP = 2048, 512


def gaps(words, seconds, least=0.3, near=0.12):
    """The spots where nobody's talking, so only the noise is left. Times are in seconds. Words are (start, end)."""
    out, last = [], 0.0
    for start, end in [*sorted(words), (seconds + near, seconds + near)]:
        if start - near - (last + near if last else 0.0) >= least:
            out.append((last + near if last else 0.0, start - near))
        last = max(last, end)
    return out


def behind(path, words, seconds):
    """How much louder the voice is than whatever's behind it, in dB. None if there's nothing to go by."""
    spots = gaps(words, seconds)
    if not words or sum(b - a for a, b in spots) < 0.6:
        return None
    db = level(sound(path, 0, None, 16000, 1), 16000)
    cut = lambda pairs: np.concatenate([db[int(a * 100):int(b * 100)] for a, b in pairs] or [np.array([])])
    quiet, voice = cut(spots), cut(words)
    if len(quiet) < 30 or len(voice) < 30:
        return None
    return float(np.percentile(voice, 75) - np.percentile(quiet, 70))


def _parts(x):
    pad = np.pad(x, (SIZE, SIZE + HOP))
    return np.lib.stride_tricks.sliding_window_view(pad, SIZE)[::HOP]


def _blur(x):
    """Average every spot with the ones around it, so the leftovers don't sound like tiny bells."""
    for axis in (0, 1):
        pad = np.pad(x, [(1, 1) if a == axis else (0, 0) for a in (0, 1)], mode="edge")
        x = (pad[:-2] + pad[1:-1] + pad[2:]) / 3 if axis == 0 else (pad[:, :-2] + pad[:, 1:-1] + pad[:, 2:]) / 3
    return x


def _floor(noise, voice):
    """How loud the noise is at every pitch. Some of the quiet spots have an "um" in them that nobody wrote down, so anything
    almost as loud as the voice doesn't count, and only the calmer part of the rest does."""
    loud = noise.sum(1)
    calm = noise[loud < np.percentile(voice.sum(1), 75) / 8]
    if len(calm) < 8:  # no quiet spot to learn from? Then the quietest moments have to do
        calm = voice
    loud = calm.sum(1)
    found = calm[loud <= np.percentile(loud, 60 if calm is not voice else 12)].mean(0) * 1.15
    return np.convolve(np.pad(found, 2, mode="edge"), np.ones(5) / 5, "valid") + 1e-12


def hush(samples, noise, talk, amount, rate=RATE):
    """`samples` is the voice with the noise behind it, `noise` is the noise alone, and `talk` is when the words are, as (start, end).
    Each pitch gets turned down by how much of it is noise, and the spots between the words get turned down a bit more."""
    n = len(samples)
    if not amount or n < SIZE:
        return samples
    window = np.sqrt(0.5 - 0.5 * np.cos(2 * np.pi * np.arange(SIZE) / SIZE))
    tell = lambda x: np.fft.rfft(_parts(x) * window, axis=1)
    power = lambda x: np.abs(tell(x.mean(1))[3:-4]) ** 2
    floor = _floor(power(noise) if len(noise) > SIZE * 4 else np.zeros((0, SIZE // 2 + 1)), power(samples))
    now = _blur(np.abs(tell(samples.mean(1))) ** 2) + 1e-12
    gain = np.maximum(np.sqrt(np.maximum(1 - 2 * floor / now, 0)), 10 ** (-20 * amount / 20))
    out = np.zeros((n + 2 * SIZE + HOP, samples.shape[1]))
    for c in range(samples.shape[1]):
        back = np.fft.irfft(tell(samples[:, c]) * gain, SIZE, axis=1) * window
        for i, part in enumerate(back):
            out[i * HOP:i * HOP + SIZE, c] += part
    out = out[SIZE:SIZE + n] / 2
    if talk:
        open_ = np.zeros(n)
        for a, b in talk:
            open_[max(0, int((a - 0.10) * rate)):max(0, int((b + 0.16) * rate))] = 1
        half = int(rate * 0.045)
        total = np.concatenate([[0.0], np.cumsum(np.pad(open_, half, mode="edge"))])  # a quick way to smooth something this long
        open_ = (total[2 * half + 1:] - total[:-2 * half - 1]) / (2 * half + 1)
        low = 10 ** (-9 * amount / 20)
        out *= (low + (1 - low) * open_)[:, None]
    return out.astype(np.float32)
