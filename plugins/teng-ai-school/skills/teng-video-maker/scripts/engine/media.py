"""Everything that touches a video, photo or sound file. Part of the locked engine."""
import functools
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading

import numpy as np

W, H, FPS, RATE = 1080, 1920, 30, 48000
PHOTO = (".jpg", ".jpeg", ".png", ".webp")
IPHONE = (".heic", ".heif")
CLIP = (".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi", ".3gp", ".hevc")
SOUND = (".m4a", ".mp3", ".wav", ".aac", ".ogg", ".flac", ".opus")
QUIET = {"creationflags": 0x08000000} if os.name == "nt" else {}
ONE = threading.Lock()
TURNS = {}  # the clips somebody has to turn, and how many quarter turns to the right. plan.load fills it in from edit.json


class Trouble(Exception):
    """Something the person can fix. The message is written for them."""


@functools.lru_cache(None)
def ffmpeg():
    if os.environ.get("TENG_FFMPEG"):
        return os.environ["TENG_FFMPEG"]
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        found = shutil.which("ffmpeg")
        if found:
            return found
    raise Trouble("The video tools aren't set up on this computer yet. Run the setup first (references/setup.md).")


def run(args, **more):
    return subprocess.run([ffmpeg(), "-hide_banner", "-nostdin", *args], capture_output=True, **QUIET, **more)


def is_photo(path):
    return str(path).lower().endswith(PHOTO)


def full_path(path):
    return os.path.normcase(os.path.abspath(str(path)))


def probe(path):
    """What's in a file, the way the person wants to see it. So it's already turned, if edit.json says to turn it."""
    info, k = _probe(str(path)), TURNS.get(full_path(path), 0)
    return dict(info, turn=k, w=info["h"], h=info["w"]) if k % 2 else dict(info, turn=k)


def turned(info):
    """The filter that turns a clip that's lying on its side."""
    return {1: "transpose=1,", 2: "hflip,vflip,", 3: "transpose=2,"}.get(info["turn"], "")


@functools.lru_cache(None)
def _probe(path):
    """Size the right way up, length, frame rate, sound, and if it's an extra-bright phone video (HDR)."""
    if not os.path.exists(path):
        raise Trouble(f"I can't find {path}. Check the name and the folder.")
    if is_photo(path):
        from PIL import Image, ImageOps
        try:
            with Image.open(path) as img:
                clear = img.mode in ("RGBA", "LA", "PA") or "transparency" in img.info
                if clear:
                    clear = img.convert("RGBA").getchannel("A").getextrema()[0] < 20
                w, h = ImageOps.exif_transpose(img).size
        except Exception:
            raise Trouble(f"I can't open {os.path.basename(path)}. Save it as a JPG and try again.")
        return dict(path=str(path), w=w, h=h, seconds=0.0, fps=0, sound=False, hdr="", matrix="", full=False, photo=True, codec="photo", clear=clear)
    text = run(["-i", str(path)]).stderr.decode("utf-8", "replace")
    video = re.search(r"Stream #\S+.*?: Video: (\w+).*", text)
    size = re.search(r"Video:.*?[ ,](\d{2,5})x(\d{2,5})[ ,\[]", text)
    length = re.search(r"Duration: (\d+):(\d+):([\d.]+)", text)
    seconds = int(length[1]) * 3600 + int(length[2]) * 60 + float(length[3]) if length else 0.0
    sound = bool(re.search(r"Stream #\S+.*?: Audio: (?!none)", text))
    if not size:
        if sound:
            return dict(path=str(path), w=0, h=0, seconds=seconds, fps=0, sound=True, hdr="", matrix="", full=False, photo=False, codec="", clear=False)
        raise Trouble(f"I can't open {os.path.basename(path)}. It may not have finished copying from the phone. Copy it again.")
    w, h = int(size[1]), int(size[2])
    turned = re.search(r"rotation of (-?[\d.]+) degrees", text)
    if turned and round(abs(float(turned[1]))) % 180 == 90:
        w, h = h, w
    line = video[0]
    hdr = "hlg" if "arib-std-b67" in line else "pq" if "smpte2084" in line else ""
    matrix = re.search(r"\((?:tv|pc)?,? ?(bt709|smpte170m|bt470bg|bt2020nc|bt2020c)", line)
    fps = re.search(r"([\d.]+) fps", line)
    return dict(path=str(path), w=w, h=h, seconds=seconds, fps=float(fps[1]) if fps else 30.0, sound=sound, hdr=hdr,
                matrix=matrix[1] if matrix else "", full="(pc" in line or "yuvj" in line, photo=False, codec=video[1], clear=False)


def _hdr_lut(kind):
    """A table that turns extra-bright phone color into normal color, so it isn't washed out. Made once, then reused.
    Clips get read a few at a time, and videos get made side by side, so the first one to finish it wins."""
    path = os.path.join(tempfile.gettempdir(), f"teng-{kind}-to-normal-v2.cube")
    with ONE:
        if not os.path.exists(path):
            _make_lut(kind, path)
    return path


def _make_lut(kind, path):
    n = 33
    g = np.linspace(0, 1, n)
    b, gr, r = np.meshgrid(g, g, g, indexing="ij")
    v = np.stack([r, gr, b], -1).reshape(-1, 3)
    luma = np.array([0.2627, 0.6780, 0.0593])
    if kind == "hlg":
        a, bb, c = 0.17883277, 0.28466892, 0.55991073
        scene = np.where(v <= 0.5, v ** 2 / 3, (np.exp((v - c) / a) + bb) / 12)
        light = scene * np.maximum(scene @ luma, 1e-6)[:, None] ** 0.2 * 1000
    else:
        m1, m2, c1, c2, c3 = 0.1593017578, 78.84375, 0.8359375, 18.8515625, 18.6875
        p = v ** (1 / m2)
        light = (np.maximum(p - c1, 0) / (c2 - c3 * p)) ** (1 / m1) * 10000
    x = light / 203.0
    turn = np.array([[1.6605, -0.5876, -0.0728], [-0.1246, 1.1329, -0.0083], [-0.0182, -0.1006, 1.1187]])
    x = np.maximum(x @ turn.T, 0)
    peak = np.maximum(x.max(-1, keepdims=True), 1e-6)
    knee = 0.72
    top = np.where(peak > knee, knee + (1 - knee) * (1 - np.exp(-(peak - knee) / (1 - knee) * 0.8)), peak)
    x = np.clip(x / peak * top, 0, 1)
    out = np.where(x < 0.0031308, 12.92 * x, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - 0.055)
    part, temp = tempfile.mkstemp(prefix="teng-", suffix=".cube")
    with os.fdopen(part, "w") as f:
        f.write(f"LUT_3D_SIZE {n}\n" + "\n".join("%.5f %.5f %.5f" % tuple(t) for t in np.clip(out, 0, 1)) + "\n")
    try:
        os.rename(temp, path)  # never over one that's there already, because ffmpeg may be reading it
    except OSError:
        os.remove(temp)
        if not os.path.exists(path):
            raise


def stops(light):
    """How far a dark clip gets lifted, in stops, like on a camera."""
    return 1.5 * light


def lift(x, light):
    """Where each brightness ends up, from 0 to 1, in a really dark clip. The bright parts bend instead of blowing out."""
    x = np.asarray(x, float)
    y = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4) * 2 ** stops(light)
    y = np.where(y > 0.5, 1 - 0.5 * np.exp(-(y - 0.5) / 0.5), y)
    return np.where(y <= 0.0031308, 12.92 * y, 1.055 * np.maximum(y, 1e-9) ** (1 / 2.4) - 0.055)


def brighten(light):
    """The filters for a dark room. They keep the color strong, because lifting a dark clip turns it gray."""
    x = np.concatenate([np.linspace(0, 0.12, 9), np.linspace(0.12, 1, 17)[1:]])
    curve = " ".join(f"{a:.4f}/{min(1.0, b):.4f}" for a, b in zip(x, lift(x, light)))
    s, (r, g, b) = 1 + 0.05 * light, (0.2126, 0.7152, 0.0722)
    row = lambda i: ":".join(f"{'rgb'[i]}{'rgb'[j]}={k * (1 - s) + (s if i == j else 0):.4f}" for j, k in enumerate((r, g, b)))
    return f"format=gbrp10le,curves=interp=pchip:all='{curve}',colorchannelmixer={row(0)}:{row(1)}:{row(2)},format=rgb24"


def brighter(img, light):
    """The same thing for a photo."""
    from PIL import Image
    x = np.arange(256) / 255
    y = lift(x, light) if light > 1 else np.interp(x, [0, 0.25, 0.6, 1], [0, 0.25 + 0.16 * light, 0.6 + 0.14 * light, 1])
    bands = list(img.split())
    table = [int(round(v * 255)) for v in np.clip(y, 0, 1)]
    return Image.merge(img.mode, [b.point(table) for b in bands[:3]] + bands[3:])


@functools.lru_cache(None)
def _can_clean():
    return b" hqdn3d " in run(["-filters"]).stdout


def clean_up(light):
    """A dark clip is full of speckles, and making it brighter makes them brighter too. So they come out first."""
    return f"hqdn3d={2 * light:.1f}:{2 * light:.1f}:{4 * light:.1f}:{4 * light:.1f}," if light > 1 and _can_clean() else ""


def color_fix(info, light=0.0):
    """The filters that bring any phone's color to normal RGB."""
    last = brighten(light) if light > 1 else "format=rgb24"
    matrix = info["matrix"] or ("bt709" if max(info["w"], info["h"]) >= 1000 else "smpte170m")
    name = {"smpte170m": "bt601", "bt470bg": "bt601", "bt2020nc": "bt2020", "bt2020c": "bt2020"}.get(matrix, matrix)
    side = "full" if info["full"] else "limited"
    if info["hdr"]:
        cube = os.path.basename(_hdr_lut(info["hdr"]))  # only its name, and ffmpeg starts in that folder. A name like O'Brien in the path would break it
        return f"scale=in_color_matrix=bt2020:in_range={side}:out_range=full,format=gbrp10le,lut3d=file={cube}:interp=tetrahedral,{last}"
    return f"scale=in_color_matrix={name}:in_range={side}:out_range=full,{last}"


def from_iphone(path):
    """iPhones save photos as HEIC, and most programs can't open those. This makes a JPG next to it, once, and gives back its name."""
    path = str(path)
    out = os.path.splitext(path)[0] + ".jpg"
    if not path.lower().endswith(IPHONE) or not os.path.exists(path):
        return path
    with ONE:
        if not os.path.exists(out):
            from PIL import Image
            made = run(["-loglevel", "error", "-i", path, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "pipe:1"]).stdout
            try:
                img = Image.open(io.BytesIO(made)).convert("RGB")
            except Exception:
                raise Trouble(f"I can't open {os.path.basename(path)}. Open it on the phone or the computer, save it as a JPG, and put that in the folder.")
            with open(path, "rb") as f:
                head = f.read(1 << 20)
            k = head.find(b"colrprof")  # the phone's own notes about its color
            part = f"{out}.{os.getpid()}"
            img.save(part, "JPEG", quality=95, icc_profile=head[k + 8:k - 4 + int.from_bytes(head[k - 4:k], "big")] if k > 4 else None)
            try:
                os.rename(part, out)
            except OSError:
                os.remove(part)
                if not os.path.exists(out):
                    raise
    return out


def photo(path):
    from PIL import Image, ImageCms, ImageOps
    with Image.open(path) as img:
        notes = img.info.get("icc_profile")
        img = ImageOps.exif_transpose(img)
        if notes and img.mode == "RGB":  # phones and cameras save a wider range of color. Left alone, it looks a little dull
            try:
                wide = ImageCms.ImageCmsProfile(io.BytesIO(notes))
                if "srgb" not in ImageCms.getProfileDescription(wide).lower():
                    img = ImageCms.profileToProfile(img, wide, ImageCms.createProfile("sRGB"), outputMode="RGB")
            except Exception:
                pass
        k = TURNS.get(full_path(path), 0)
        if k:
            img = img.transpose({1: Image.ROTATE_270, 2: Image.ROTATE_180, 3: Image.ROTATE_90}[k])
        return img.convert("RGBA")


def plain_color(small):
    """The color of a picture's background, if it's all one color."""
    w = small.shape[1]
    k = max(2, w // 50)
    edge = np.concatenate([small[:k * 2, :k * 3], small[-k * 2:, :k * 3], small[:k * 2, -k * 3:], small[-k * 2:, -k * 3:]]).reshape(-1, 3).astype(float)
    return tuple(int(v) for v in np.median(edge, 0)) if edge.std(0).max() < 11 else None


def backdrop(small):
    """What goes around a picture that's shown whole: its own plain background, or a soft blur of itself."""
    from PIL import Image, ImageFilter
    h, w = small.shape[:2]
    plain = plain_color(small)
    if plain:
        return Image.new("RGB", (W, H), plain)
    img = Image.fromarray(small).resize((W // 8, H // 8), Image.BILINEAR, box=(w * 0.28, 0, w * 0.72, h)).filter(ImageFilter.GaussianBlur(9))
    return img.resize((W, H), Image.BICUBIC).point([int(v * 0.55) for v in range(256)] * 3)


class Still:
    """A photo, ready to be used like a clip."""

    def __init__(self, path, size, focus=(0.5, 0.5), back=(255, 255, 255), whole=False, middle=None, light=0.0):
        from PIL import Image
        self.info, self.short, self.cut = probe(path), 0, 0
        img, (w, h) = photo(path), size
        if light:
            img = brighter(img, light)
        if self.info["clear"] or whole:
            page = Image.new("RGBA", size, (*back, 255)) if self.info["clear"] else backdrop(np.asarray(img.convert("RGB"))).convert("RGBA").resize(size)
            thing = img.crop(img.getchannel("A").getbbox()) if self.info["clear"] else img
            k = min(w * (0.82 if self.info["clear"] else 1.0) / thing.width, h * (0.41 if self.info["clear"] else 0.56) / thing.height)
            thing = thing.resize((max(1, int(thing.width * k)), max(1, int(thing.height * k))), Image.LANCZOS)
            page.alpha_composite(thing, (int((w - thing.width) / 2), max(0, int(h * (middle or (0.34 if self.info["clear"] else 0.42)) - thing.height / 2))))
            self.picture = np.asarray(page.convert("RGB"))
        else:
            k = max(w / img.width, h / img.height)
            cw, ch = w / k, h / k
            x, y = min(max(focus[0] * img.width - cw / 2, 0), img.width - cw), min(max(focus[1] * img.height - ch / 2, 0), img.height - ch)
            self.picture = np.asarray(img.convert("RGB").resize(size, Image.LANCZOS, box=(x, y, x + cw, y + ch)))

    def next(self):
        return self.picture

    def close(self):
        pass


class Whole:
    """A wide clip shown from edge to edge, with its background carried out to fill the phone."""

    def __init__(self, path, start, count, speed, light, pace=None, middle=None):
        info = probe(path)
        k = min(W / info["w"], H * 0.62 / info["h"])
        w, h = int(info["w"] * k) // 2 * 2, int(info["h"] * k) // 2 * 2
        self.inner = Frames(path, start, count, (w, h), (0.5, 0.5), speed, light, pace)
        self.info, self.page, self.at, self.cut = info, None, (int((W - w) / 2), int(H * (middle or 0.44) - h / 2)), 0

    @property
    def short(self):
        return self.inner.short

    def next(self):
        from PIL import Image
        small = self.inner.next()
        if self.page is None:
            self.page, self.plain = backdrop(small), plain_color(small)
        out = self.page.copy()
        out.paste(Image.fromarray(small), self.at)
        return np.asarray(out)

    def close(self):
        self.inner.close()


class Frames:
    """Reads a stretch of a clip as pictures, already scaled and cropped. Call next() once per video frame.
    `pace` is for a moment where people read first, and then something happens: (seconds on the first picture, seconds of clip
    until it happens, and how fast that part plays). After that, it plays at its own speed."""

    def __init__(self, path, start, count, size, focus=(0.5, 0.45), speed=1.0, light=0.0, pace=None):
        self.info = info = probe(path)
        self.size = (w, h) = size
        self.count, self.last, self.short = count, None, 0
        scale = max(w / info["w"], h / info["h"])
        cw, ch = min(info["w"], int(w / scale) // 2 * 2), min(info["h"], int(h / scale) // 2 * 2)
        x = int(min(max(focus[0] * info["w"] - cw / 2, 0), info["w"] - cw)) // 2 * 2
        y = int(min(max(focus[1] * info["h"] - ch / 2, 0), info["h"] - ch)) // 2 * 2
        steps = [f"setpts=(PTS-STARTPTS)/{speed:.4f}", f"fps={FPS}"]
        if pace:
            wait, until, slow = pace
            steps = [f"setpts='if(lt(T-STARTT,{until:.4f}),(T-STARTT)/{slow:.4f},{until / slow:.4f}+T-STARTT-{until:.4f})/TB'", f"fps={FPS}"]
            if wait > 0.01:
                steps.append(f"tpad=start_duration={wait:.4f}:start_mode=clone")
        steps += [f"{turned(info)}crop={cw}:{ch}:{x}:{y}", clean_up(light) + color_fix(info, light), f"scale={w}:{h}:flags=bicubic"]
        if 0 < light <= 1:
            steps.append(f"curves=all='0/0 0.25/{min(0.25 + 0.16 * light, 0.5):.3f} 0.6/{min(0.6 + 0.14 * light, 0.85):.3f} 1/1'")
        args = [ffmpeg(), "-hide_banner", "-loglevel", "error", "-nostdin"]
        args += ["-ss", f"{max(start, 0):.3f}", "-i", os.path.abspath(path), "-an", "-sn", "-dn"]
        args += ["-vf", ",".join(steps), "-frames:v", str(count), "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"]
        self.proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=w * h * 3, cwd=tempfile.gettempdir(), **QUIET)
        self.bytes = w * h * 3

    def next(self):
        if self.proc:
            data = self.proc.stdout.read(self.bytes)
            if len(data) == self.bytes:
                self.last = np.frombuffer(data, np.uint8).reshape(self.size[1], self.size[0], 3)
                return self.last
            if self.last is None:
                why = self.proc.stderr.read().decode("utf-8", "replace")[-300:]
                raise Trouble(f"I couldn't read a picture from {os.path.basename(self.info['path'])} there. Is the time inside the clip? It's {self.info['seconds']:.1f} seconds long. {why}")
            self.close()
        self.short += 1
        return self.last

    def close(self):
        if self.proc:
            self.proc.stdout.close()
            self.proc.stderr.close()
            self.proc.kill()
            self.proc.wait()
            self.proc = None


def still(path, at, width=360):
    """One picture from a clip, for contact sheets. Returns an RGB array."""
    info = probe(path)
    height = round(width * info["h"] / info["w"] / 2) * 2
    if info["photo"]:
        from PIL import Image
        img = photo(path)
        page = Image.new("RGBA", img.size, (128, 128, 128, 255))
        page.alpha_composite(img)
        return np.asarray(page.convert("RGB").resize((width, height), Image.LANCZOS))
    out = run(["-loglevel", "error", "-ss", f"{max(at, 0):.3f}", "-i", os.path.abspath(path), "-vf", f"{turned(info)}{color_fix(info)},scale={width}:{height}", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"],
              cwd=tempfile.gettempdir()).stdout
    if len(out) != width * height * 3:
        return np.zeros((height, width, 3), np.uint8)
    return np.frombuffer(out, np.uint8).reshape(height, width, 3)


def sound(path, start=0.0, seconds=None, rate=RATE, channels=2):
    """Sound as floats, shaped (samples, channels). Silence if the clip has none."""
    info = probe(path)
    want = None if seconds is None else int(round(seconds * rate))
    if not info["sound"]:
        return np.zeros((want or 0, channels), np.float32)
    args = ["-loglevel", "error", "-ss", f"{max(start, 0):.4f}", "-i", path, "-vn", "-sn", "-dn"]
    if seconds is not None:
        args += ["-t", f"{seconds + 0.05:.4f}"]
    raw = run([*args, "-af", "aresample=async=1", "-ac", str(channels), "-ar", str(rate), "-f", "f32le", "pipe:1"]).stdout
    data = np.frombuffer(raw, np.float32).reshape(-1, channels).copy()
    if want is not None:
        data = data[:want] if len(data) >= want else np.vstack([data, np.zeros((want - len(data), channels), np.float32)])
    return data


def level(samples, rate, window=0.01):
    """How loud it is every 10 ms, in dB."""
    mono = samples.mean(1) if samples.ndim > 1 else samples
    n = max(1, int(rate * window))
    k = len(mono) // n
    if not k:
        return np.array([-90.0])
    return 20 * np.log10(np.sqrt((mono[: k * n].reshape(k, n) ** 2).mean(1)) + 1e-7)


def write_wav(path, samples, rate=RATE):
    import wave
    data = (np.clip(samples, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as f:
        f.setnchannels(data.shape[1] if data.ndim > 1 else 1)
        f.setsampwidth(2)
        f.setframerate(rate)
        f.writeframes(data.tobytes())


def loudness(path):
    """Overall loudness (LUFS) and the loudest peak (dB)."""
    text = run(["-i", path, "-vn", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"]).stderr.decode("utf-8", "replace")
    found = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", text)
    if not found:
        return None
    data = json.loads(found[0])
    return {k: float(data[k]) if "inf" not in data[k] else -99.0 for k in ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")}


class Writer:
    """Takes finished pictures and a sound file, and writes the video."""

    def __init__(self, path, sound_path, threads=0, quality=19):
        args = [ffmpeg(), "-hide_banner", "-loglevel", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
                "-i", sound_path, "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                "-c:v", "libx264", "-preset", "veryfast" if threads and threads < 3 else "fast", "-crf", str(quality), "-maxrate", "14M", "-bufsize", "28M", "-profile:v", "high",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-threads", str(threads),
                "-c:a", "aac", "-b:a", "192k", "-ar", str(RATE), "-movflags", "+faststart", "-shortest", path]
        self.path = path
        self.log = tempfile.TemporaryFile()
        self.proc = subprocess.Popen(args, stdin=subprocess.PIPE, stderr=self.log, **QUIET)

    def add(self, picture):
        try:
            self.proc.stdin.write(picture)
        except (BrokenPipeError, OSError):
            self.log.seek(0)
            raise Trouble("The video stopped saving. " + self.log.read().decode("utf-8", "replace")[-300:])

    def finish(self):
        self.proc.stdin.close()
        if self.proc.wait():
            self.log.seek(0)
            raise Trouble("The video didn't save. " + self.log.read().decode("utf-8", "replace")[-300:])
        self.log.close()
