"""Joins the frames, the sound, the voice and the words into one video. Blender's own editor does it, so no other program is needed."""
import os, re
import bpy
import numpy as np
from . import sounds
from .basics import rgb, font_for


def say(*a):
    print('>>', *a, flush=True)


def listen(path):
    """tells where every phrase in a recording starts and ends"""
    if not os.path.exists(path):
        raise SystemExit(f'>> There is no recording at {path}')
    a = sounds.read(path)
    P = sounds.phrases(a)
    db = sounds.loudness(a)
    say(f'{os.path.basename(path)} is {len(a) / sounds.RATE:.1f} seconds long, with {len(P)} phrases')
    for i, (s, e) in enumerate(P):
        say(f'  phrase {i + 1}: {s:.2f} to {e:.2f}   ({e - s:.1f} seconds)')
    if len(db):
        if np.percentile(db, 92) < -42:
            say('It is very quiet. Ask them to record again, closer to the phone')
        if np.abs(a).max() > .985:
            say('The loudest parts are cut off. Ask them to record again, a little further from the phone')
        if np.percentile(db, 92) - np.percentile(db, 10) < 18:
            say('There is a lot of noise behind the voice. A quieter room would help')
    return P


def left_out(left):
    """tells which pieces of the recording aren't in the film, and why"""
    twice, other = [x for x in left if x[2] > .5], [x for x in left if x[2] <= .5]
    if twice:
        say('Said again after that, so the first try is left out: ' + ', '.join(f'{s:.2f} to {e:.2f}' for s, e, _ in twice))
    if other:
        say('Not one of the lines, so it is left out: ' + ', '.join(f'{s:.2f} to {e:.2f}' for s, e, _ in other))
    if any(e - s > 1 for s, e, _ in other):
        say('One of those is longer than a second. Ask them what they say there, in case it is a line that is missing from the list')


def lines_of(text, most=19):
    """long words on the screen become two even lines"""
    if '\n' in text or len(text) <= most:
        return text
    w = text.split()
    k = min(range(1, len(w)), key=lambda i: max(len(' '.join(w[:i])), len(' '.join(w[i:])) + .01), default=0)
    return ' '.join(w[:k]) + '\n' + ' '.join(w[k:]) if k else text


def box_of(film, text, hook=False):
    """where words sit in the picture: (left, right, top, bottom), 0 to 1 from the top left"""
    rows = lines_of(text).split('\n')
    W, H = film.shape
    k = film.word_size
    size = min(.036 * k, .82 * W / H / (.585 * max(len(r) for r in rows))) if hook else min(.037 * k, .88 * W / H / (.56 * max(len(r) for r in rows)))
    wide, high, mid = .29 * size * H / W * max(len(r) for r in rows) + (.02 if hook else 0), size * (.62 * len(rows) + (.35 if hook else 0)), .135 if hook else 1 - film.caption_y
    return .5 - wide, .5 + wide, mid - high, mid + high, size


def chunks(text, start, end, longest=17):
    """splits a sentence into captions of two to four words, timed by how long the words are"""
    words, out, now = text.split(), [], []
    for w in words:
        if now and (len(' '.join(now + [w])) > longest or re.search(r'[.,!?…]$', now[-1])):
            out.append(now); now = []
        now.append(w)
    if now:
        if out and len(now) == 1 and len(now[0]) < 5 and not re.search(r'[.!?]$', out[-1][-1]):
            out[-1] += now
        else:
            out.append(now)
    for a, b in zip(out, out[1:]):                                                        # no word stands alone
        if len(b) == 1 and len(a) > 2 and not re.search(r'[.,!?…]$', a[-1]):
            b.insert(0, a.pop())
    size = [sum(len(w) for w in c) + 1.5 * len(c) + (3 if re.search(r'[.,!?…]$', c[-1]) else 0) for c in out]
    t, k, res = start, (end - start) / sum(size), []
    for c, s in zip(out, size):
        res.append((t, t + s * k, ' '.join(c)))
        t += s * k
    return res


def timed(text, pieces):
    """the captions of one line, in seconds of the recording. When somebody takes a breath in the middle, the words wait for it"""
    w, out = text.split(), []
    while len(pieces) > 1 and len(w) > 1:
        (s, e), after = pieces[0], pieces[1][0]
        size = [len(x) + 1.5 for x in w]
        share = (e - s) / sum(b - a for a, b in pieces)
        k = min(range(1, len(w)), key=lambda i: abs(sum(size[:i]) / sum(size) - share) - (.25 if re.search(r'[.,!?;:…]$', w[i - 1]) else 0))
        c = chunks(' '.join(w[:k]), s + .04, e)
        out += c[:-1] + [(c[-1][0], min(after, e + .3), c[-1][2])]
        w, pieces = w[k:], pieces[1:]
    return out + chunks(' '.join(w), pieces[0][0] + .04, pieces[-1][1])


def spoken(film, length):
    """(the voice in pieces, every caption), in seconds of the finished film"""
    R = film.real
    words, voice = [(R(a), R(b), text) for a, b, text in film.captions], []
    if film.voice_:
        file, lines, cuts = film.voice_
        lines = [(R(t), text) for t, text in lines]
        path = file if os.path.isabs(file) else os.path.join(film.folder, file)
        if not os.path.exists(path):
            say(f'note: {file} is not in the folder yet, so this version has no voice. The captions are there already')
            for i, (t, text) in enumerate(lines):
                end = min(lines[i + 1][0] - .1 if i + 1 < len(lines) else length - .4, t + .9 + len(text) * .062)
                words += chunks(text, t, end)
        else:
            a = sounds.read(path)
            P = cuts
            if not P:
                found, left = sounds.match(a, [text for _, text in lines], more=True) or (None, [])
                if not found:
                    listen(path)
                    raise SystemExit(f'>> The film has {len(lines)} lines, and I hear fewer pieces than that. Ask for a new recording with a full second of quiet between the lines, or give the times yourself: film.voice("{file}", lines=[...], cuts=[(start, end), ...])')
                P, Q = [(s, e) for s, e, _ in found], [x for _, _, k in found for x in k]
                left_out(left)
                if left or any(len(k) > 1 for _, _, k in found):
                    for (s, e, k), (_, text) in zip(found, lines):
                        say(f'"{text[:38]}" is {s:.2f} to {e:.2f} in the recording' + (f', {len(k)} pieces put together' if len(k) > 1 else ''))
            else:
                Q = sounds.phrases(a)
            if len(P) != len(lines):
                raise SystemExit(f'>> There are {len(P)} cuts and {len(lines)} lines. Every line needs its own (start, end)')
            a = sounds.level(a)
            last = 0.
            for (s, e), (t, text) in zip(P, lines):
                if last - .3 < t < last + .04:                                             # a hair too early: let the other line finish
                    t = last + .04
                if t < last - .02:
                    say(f'note: the line "{text[:30]}..." starts at {t:.2f}, but the one before it only ends at {last:.2f}. They talk over each other. Move it, or make that shot longer')
                if t + e - s > length:
                    say(f'note: the line "{text[:30]}..." ends {t + e - s - length:.1f} seconds after the film does. Make the film longer')
                q = a[int(s * sounds.RATE):int(e * sounds.RATE)].copy()
                f = int(.012 * sounds.RATE)
                q[:f] *= np.linspace(0, 1, f); q[-f:] *= np.linspace(1, 0, f)
                voice.append((t, q))
                inside = [(max(s, x), min(e, y)) for x, y in Q if min(e, y) - max(s, x) > .1]
                words += [(t + x - s, t + y - s, c) for x, y, c in timed(text, inside or [(s, e)])]
                last = t + e - s
    words.sort()
    return voice, [(s, min(e, words[i + 1][0]) if i + 1 < len(words) and words[i + 1][0] > s else e, c) for i, (s, e, c) in enumerate(words)]      # two captions never sit on top of each other


def track_of(film, fps, n):
    """the soundtrack as a file, and the captions that come with the voice"""
    length = n / fps
    voice, words = spoken(film, length)
    cues = [(film.real(t), kind, vol, pitch) for t, kind, vol, pitch in film.sounds]
    path = sounds.write(os.path.join(film.work, 'mix.wav'), sounds.mix(length, cues, voice, film.effects, film.volume))
    return path, words


def fonts():
    """a function: text to the right font for it"""
    loaded = {}
    def font(text):
        name = font_for(text)
        if name and name not in loaded:
            loaded[name] = bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', name))
        return loaded.get(name)
    return font


def _text(S, font, text, t0, t1, fps, n, channel, size, y, color='#FFFFFF', box=None, wrap=.86):
    a, b = max(0, round(t0 * fps)), min(n, round(t1 * fps))
    if b <= a:
        return None
    try:
        s = S.new_effect(name=text[:20], type='TEXT', channel=channel, frame_start=a + 1, length=b - a)
    except TypeError:                                                                     # older Blender wants the last frame instead
        s = S.new_effect(name=text[:20], type='TEXT', channel=channel, frame_start=a + 1, frame_end=b + 1)
    s.text, s.font_size, s.color, s.location, s.wrap_width = text, size, (*rgb(color), 1), (.5, y), wrap
    if font:
        s.font = font
    for k, v in (('anchor_x', 'CENTER'), ('anchor_y', 'CENTER'), ('alignment_x', 'CENTER'), ('align_x', 'CENTER'), ('align_y', 'CENTER')):
        try:
            setattr(s, k, v)
        except Exception:
            pass
    if box:
        s.use_box, s.box_color, s.box_margin = True, (*rgb(box), 1), .016
        try:
            s.box_roundness = .35
        except Exception:
            pass
    else:
        s.use_outline, s.outline_color, s.outline_width = True, (.012, .016, .03, 1), .11
        s.use_shadow, s.shadow_color = True, (0, 0, 0, .55)
        for k, v in (('shadow_offset', .03), ('shadow_blur', .25)):
            try:
                setattr(s, k, v)
            except Exception:
                pass
    s.blend_type = 'ALPHA_OVER'
    return s


def join(film, folder, out, fps, n, scale):
    files = [f'{f:04d}.png' for f in range(n)]
    gone = [f for f in files if not os.path.exists(os.path.join(folder, f))]
    if gone:
        raise SystemExit(f'>> {len(gone)} frames are missing, the first one is {gone[0]}. Run final again and it makes only those')
    wav, words = track_of(film, fps, n)
    W, H = (int(round(k * scale / 2)) * 2 for k in film.shape)
    c = bpy.data.scenes.new('cut')
    r = c.render
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = W, H, 100, fps
    c.frame_start, c.frame_end = 1, n
    c.view_settings.view_transform = 'Standard'
    c.sequence_editor_create()
    S = c.sequence_editor.strips if hasattr(c.sequence_editor, 'strips') else c.sequence_editor.sequences
    pic = S.new_image(name='film', filepath=os.path.join(folder, files[0]), channel=1, frame_start=1)
    for f in files[1:]:
        pic.elements.append(f)
    S.new_sound(name='sound', filepath=wav, channel=2, frame_start=1)
    font = fonts()
    for k, (t0, t1, text) in enumerate(words):
        _text(S, font(text), lines_of(text), t0, t1, fps, n, 3 + k % 2, H * box_of(film, text)[4], film.caption_y, wrap=.96)
    for k, (t0, t1, text) in enumerate((film.real(a), film.real(b), text) for a, b, text in film.hooks):
        _text(S, font(text), lines_of(text), t0, t1, fps, n, 6 + k % 2, H * box_of(film, text, True)[4], .865, '#14213A', '#FFFFFF', .96)
    i = r.image_settings
    if hasattr(i, 'media_type'):
        i.media_type = 'VIDEO'
    i.file_format = 'FFMPEG'
    f = r.ffmpeg
    f.format, f.codec, f.audio_codec, f.audio_bitrate, f.audio_mixrate = 'MPEG4', 'H264', 'AAC', 192, 48000
    f.constant_rate_factor, f.ffmpeg_preset, f.gopsize = 'HIGH', 'GOOD', fps
    try:
        f.audio_channels = 'STEREO'
    except Exception:
        pass
    r.use_sequencer, r.use_file_extension, r.filepath = True, False, out
    bpy.ops.render.render(animation=True, scene=c.name)
    bpy.data.scenes.remove(c)
    return out


def with_words(film, files, times, scale):
    """puts the question and the captions on single pictures, the way they will look in the film. times: seconds in scene.py. Gives back the new files"""
    _, words = spoken(film, film.real(film.length))
    shown = [([(q[2], False) for q in words if q[0] <= film.real(t) < q[1]], [(q[2], True) for q in film.hooks if q[0] <= t < q[1]]) for t in times]
    if not any(a or b for a, b in shown):
        return files
    W, H = (int(round(k * scale / 2)) * 2 for k in film.shape)
    c = bpy.data.scenes.new('words')
    r, n, font = c.render, len(files), fonts()
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = W, H, 100, 24
    c.frame_start, c.frame_end = 1, n
    c.view_settings.view_transform = 'Standard'
    c.sequence_editor_create()
    S = c.sequence_editor.strips if hasattr(c.sequence_editor, 'strips') else c.sequence_editor.sequences
    pic = S.new_image(name='film', filepath=files[0], channel=1, frame_start=1)
    for f in files[1:]:
        pic.elements.append(os.path.basename(f))
    for i, (a, b) in enumerate(shown):
        for k, (text, hook) in enumerate(a + b):
            y, color, box = (.865, '#14213A', '#FFFFFF') if hook else (film.caption_y, '#FFFFFF', None)
            _text(S, font(text), lines_of(text), i / 24, (i + 1) / 24, 24, n, 2 + k, H * box_of(film, text, hook)[4], y, color, box, .96)
    out = os.path.join(film.work, 'with words', '')
    os.makedirs(out, exist_ok=True)
    i = r.image_settings
    if hasattr(i, 'media_type'):
        i.media_type = 'IMAGE'
    i.file_format, i.color_mode = 'PNG', 'RGB'
    r.use_sequencer, r.use_file_extension, r.filepath = True, True, out
    bpy.ops.render.render(animation=True, scene=c.name)
    bpy.data.scenes.remove(c)
    return [os.path.join(out, f'{k + 1:04d}.png') for k in range(n)]
