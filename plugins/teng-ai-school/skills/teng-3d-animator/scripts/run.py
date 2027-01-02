"""Runs a film. Blender does all of it, so nothing else has to be installed.

    "<blender>" -b --factory-startup --python-exit-code 3 -P "<skill>/scripts/run.py" -- <job> "<folder>/scene.py" [settings]

Jobs, in the order you need them:
    look     pictures of a few seconds on one page, with the words on them.   at=0,2.5,7     big=1 for a sharper one     words=0 without the words
    sketch   a storyboard: the question on top, one picture for each shot, and its name under it.   at=1,5,12 (one second for each shot)
    check    looks at every frame for feet that slide, things that go through each other, and things that leave the picture
    draft    a small, rough movie to judge the timing, and a list of what happens when. Takes a minute or two.   name=draft-long-wait keeps the old one
    time     renders three real frames and says how long all of them will take
    final    renders every frame and makes the finished video. Stopped halfway? Run it again and it carries on
    movie    only the sound, the words and the joining. Use it after changing captions, sounds or the voice, once there is a final
    voice    listens to a recording and says when every phrase starts and ends.   file=voice.m4a
    cover    one big picture, 1080 by 1920, without the words.   at=12.5     name=blue saves it as blue.png     words=1 puts the question on it
    hello    one big picture of him: he stops what he's doing at that second, looks at us, grins and waves. Nothing in the film changes.   at=5.8
    blend    saves the whole thing as a Blender file, for somebody who wants to open it and look around

name= gives the picture or the movie another name, like name=old

Everything it makes goes into the folder next to scene.py.
"""
import hashlib, math, os, runpy, shutil, sys, tempfile, time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(os.path.dirname(HERE), 'assets', 'engine')
sys.path.insert(0, ENGINE)
import bpy
if bpy.app.version < (5, 0, 0):
    raise SystemExit(f'>> This is Blender {bpy.app.version_string}, and that is too old for this kit. Install Blender 5.2 next to it, the old one can stay. See references/blender.md')
import numpy as np


def say(*a):
    print('>>', *a, flush=True)


def load(path):
    if not os.path.exists(path):
        raise SystemExit(f'>> There is no file at {path}')
    try:
        g = runpy.run_path(path)
    except SystemExit:
        raise
    except BaseException as e:
        import linecache, traceback
        mine = [f for f in traceback.extract_tb(e.__traceback__) if os.path.normcase(f.filename) == os.path.normcase(path)]
        n = mine[-1].lineno if mine else getattr(e, 'lineno', 0) or 0
        raise SystemExit(f'>> Line {n} of {os.path.basename(path)} has a mistake: {linecache.getline(path, n).strip()}\n>> {type(e).__name__}: {e}')
    if 'film' not in g:
        raise SystemExit('>> The scene file has to make a Film and call it film')
    return g['film']


def picture(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1, :, :3].copy()


def setup(film, kind):
    """kind: look, draft or final"""
    s = film.scene
    r, e = s.render, s.eevee
    r.engine = 'BLENDER_EEVEE'
    def put(o, name, v):
        try:
            setattr(o, name, v)
        except Exception:
            pass
    good = kind == 'final'
    put(e, 'taa_render_samples', {'look': 12, 'draft': 6, 'final': film.samples}[kind])
    put(e, 'use_raytracing', good); put(e, 'use_shadows', True); put(e, 'use_fast_gi', True)
    put(e, 'shadow_ray_count', 2 if good else 1); put(e, 'shadow_step_count', 6)
    put(e, 'motion_blur_steps', 3)
    if hasattr(e, 'ray_tracing_options'):
        put(e.ray_tracing_options, 'resolution_scale', '2'); put(e.ray_tracing_options, 'trace_max_roughness', .4)
    r.use_motion_blur, r.motion_blur_shutter = good, .45                                   # a rough movie doesn't need it, and it's twice as fast without
    put(r, 'motion_blur_position', 'START')
    r.use_persistent_data = True
    r.image_settings.file_format = 'PNG'
    put(r.image_settings, 'color_mode', 'RGB'); put(r.image_settings, 'compression', 20)
    r.film_transparent = False


def go(film, folder, first, last, done=None):
    """renders a row of frames in one go. That is about five times faster than one by one"""
    s = film.scene
    s.frame_start, s.frame_end, s.render.filepath = first, last, os.path.join(folder, '')
    s.render.use_file_extension, s.render.use_overwrite, s.render.use_placeholder = True, False, False
    state = dict(t0=time.time(), told=time.time(), k=0)
    def tick(*_):
        state['k'] += 1
        if done and time.time() - state['told'] > 30:
            state['told'] = time.time()
            done(state['k'], time.time() - state['t0'])
    bpy.app.handlers.render_write.append(tick)
    try:
        bpy.ops.render.render(animation=True)
    finally:
        bpy.app.handlers.render_write.remove(tick)
    return state['k']


def still(film, times, percent, kind='look', words=False):
    setup(film, kind)
    film.scene.render.resolution_percentage = percent
    film.bake(times)
    folder = tempfile.mkdtemp(prefix='still-', dir=film.work)
    go(film, folder, 0, len(times) - 1)
    files = [os.path.join(folder, f'{i:04d}.png') for i in range(len(times))]
    if words:
        from teng3d import cut
        files = cut.with_words(film, files, times, percent / 100)
    return [picture(f) for f in files]


def page(pictures, cols, gap=8, back=.12):
    h, w = pictures[0].shape[:2]
    rows = -(-len(pictures) // cols)
    a = np.ones((rows * h + (rows + 1) * gap, cols * w + (cols + 1) * gap, 3), np.float32) * back
    for i, p in enumerate(pictures):
        y, x = gap + i // cols * (h + gap), gap + i % cols * (w + gap)
        a[y:y + h, x:x + w] = p
    return a


def board(title, pictures, lines, out, color='#2F88F8', wide=2100):
    """a storyboard page: title, pictures next to each other, a number and a line under each one. Blender sets the type"""
    from teng3d import basics as B
    bpy.ops.wm.read_factory_settings(use_empty=True)
    B._mats.clear(); B._fonts.clear()
    s = bpy.context.scene
    n, (h, w) = len(pictures), pictures[0].shape[:2]
    W, gap, edge = 3.0, .09, .15                                                           # the page is 3 wide
    pw = min((W - 2 * edge - gap * (n - 1)) / n, .98)
    ph, x0 = pw * h / w, -(pw * n + gap * (n - 1)) / 2
    def fold(line, room):
        q, rows = '', []
        for word in line.split():
            if len(q + ' ' + word) * .0425 > room and q:
                rows.append(q); q = word
            else:
                q = (q + ' ' + word).strip()
        return rows + [q]
    folded = [fold(line, pw - .16) for line in lines]
    top = .16 + .17 * (title.count('\n') + 1)
    H = top + ph + .20 + .09 * max(2, max(len(q) for q in folded))
    wd = bpy.data.worlds.new('page'); s.world = wd
    if wd.node_tree is None:
        wd.use_nodes = True
    next(q for q in wd.node_tree.nodes if q.type == 'BACKGROUND').inputs[0].default_value = (*B.rgb('#F6F8FC'), 1)
    folder = tempfile.mkdtemp(prefix='board-')
    from teng3d import faces
    size = .125 * min(1., 30 / max(1, max(len(q) for q in title.split('\n'))))
    B.words('title', title, size, _flat(B, 'ink', '#111B2E'), (0, H / 2 - top / 2 - .02, 0), thick=0)
    for i, (p, line) in enumerate(zip(pictures, lines)):
        x, y = x0 + i * (pw + gap) + pw / 2, H / 2 - top - ph / 2
        f = os.path.join(folder, f'{i}.png'); faces.save_png(p, f)
        m = _flat(B, f'picture {i}', '#FFFFFF')
        im = m.node_tree.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(f)
        e = next(q for q in m.node_tree.nodes if q.type == 'EMISSION')
        m.node_tree.links.new(im.outputs[0], e.inputs[0])
        o = B.mesh('picture', [(x - pw / 2, y - ph / 2, 0), (x + pw / 2, y - ph / 2, 0), (x + pw / 2, y + ph / 2, 0), (x - pw / 2, y + ph / 2, 0)], [(0, 1, 2, 3)], m, False)
        uv = o.data.uv_layers.new(name='uv')
        for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[k].uv = c
        B.lathe('dot', [(0, 0), (.062, 0)], _flat(B, 'dot', color), 48, (x - pw / 2 + .062, y - ph / 2 - .13, 0))
        B.words('number', str(i + 1), .075, _flat(B, 'white', '#FFFFFF'), (x - pw / 2 + .062, y - ph / 2 - .131, .01), thick=0)
        rows = folded[i]
        B.words('line', '\n'.join(rows), .068, _flat(B, 'ink', '#111B2E'), (x - pw / 2 + .155, y - ph / 2 - .131 - .043 * (len(rows) - 1), 0), thick=0, align='LEFT')
    cam = bpy.data.objects.new('camera', bpy.data.cameras.new('camera')); s.collection.objects.link(cam); s.camera = cam
    cam.data.type, cam.location = 'ORTHO', (0, 0, 5)
    cam.data.sensor_fit, cam.data.ortho_scale = 'HORIZONTAL', W
    r = s.render
    r.engine, r.resolution_x, r.resolution_y, r.resolution_percentage, r.filepath = 'BLENDER_EEVEE', wide, round(wide * H / W), 100, out
    s.eevee.taa_render_samples = 16
    s.view_settings.view_transform = 'Standard'
    r.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)


def _flat(B, name, color):
    """a color that no light changes"""
    if 'flat ' + name in bpy.data.materials:
        return bpy.data.materials['flat ' + name]
    m = bpy.data.materials.new('flat ' + name)
    if m.node_tree is None:
        m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    e, o = N.new('ShaderNodeEmission'), N.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value = (*B.rgb(color), 1)
    L.new(e.outputs[0], o.inputs[0])
    return m


def stamp(film, path, *more):
    """changes when the scene or the kit changes, so old frames never end up in a new film"""
    h = hashlib.sha256(repr(more).encode())
    for p in [path] + [os.path.join(ENGINE, 'teng3d', f) for f in sorted(os.listdir(os.path.join(ENGINE, 'teng3d'))) if f.endswith('.py')]:
        h.update(open(p, 'rb').read())
    return h.hexdigest()


def whole(p):
    """a picture that was cut off halfway doesn't count"""
    try:
        with open(p, 'rb') as f:
            f.seek(-12, 2)
            return b'IEND' in f.read()
    except OSError:
        return False


def render_all(film, path, folder, kind, percent, fps, first=None, last=None):
    film.fps = fps
    setup(film, kind)
    film.scene.render.resolution_percentage = percent
    os.makedirs(folder, exist_ok=True)
    mark, now = os.path.join(folder, 'made from.txt'), stamp(film, path, kind, percent, fps, film.samples)
    ours = lambda: [f for f in os.listdir(folder) if f.endswith('.png') and f[:-4].isdigit()]
    if not os.path.exists(mark) or open(mark).read().strip() != now:
        for f in ours():
            os.remove(os.path.join(folder, f))
        open(mark, 'w').write(now)
    for f in ours():
        if not whole(os.path.join(folder, f)):
            os.remove(os.path.join(folder, f))
    n = film.bake()
    a, b = first or 0, last if last is not None else n - 1
    have = len(ours())
    if have and first is None and last is None:
        say(f'{have} of {n} frames were already done. Carrying on')
    todo = (b - a + 1) - len([f for f in ours() if a <= int(f[:-4]) <= b])
    if todo:
        say(f'Rendering {todo} frames')
        go(film, folder, a, b, lambda k, sec: say(f'{k} of {todo} frames. About {max(1, round(sec / k * (todo - k) / 60))} more minute{"s" if round(sec / k * (todo - k) / 60) > 1 else ""}'))
    return n


def stay_awake():
    """the computer doesn't fall asleep while a long job runs. Nothing in its settings changes, and it's back to normal the moment the job is done"""
    try:
        if sys.platform == 'win32':
            import ctypes
            return bool(ctypes.windll.kernel32.SetThreadExecutionState(0x80000001))
        if sys.platform == 'darwin':
            import subprocess
            subprocess.Popen(['caffeinate', '-i', '-w', str(os.getpid())])
            return True
    except Exception:
        pass
    return False


def moments(film):
    """what happens when, in seconds of the movie, so they can point at one"""
    rows = [(q['t0'], f'shot {i + 1}: {q["name"]}') for i, q in enumerate(film.shots)]
    rows += [(t0, 'words: ' + text.replace('\n', ' ')) for t0, _, text in film.hooks + film.captions]
    rows += [(t - .12, f'wait: {s:g} more second{"s" if s != 1 else ""}') for t, s in film.holds]
    rows += [(t, 'voice: ' + text) for t, text in (film.voice_[1] if film.voice_ else [])]
    rows += [(t, 'sound: ' + kind) for t, kind, *_ in film.sounds if kind in ('thud', 'ding', 'creak', 'splash', 'boing', 'sad', 'sparkle')]
    return [(film.real(t), what + (f'   ({t:.1f} in scene.py)' if abs(film.real(t) - t) > .05 else '')) for t, what in sorted(rows, key=lambda q: q[0]) if 0 <= t < film.length]


def both_clocks(film):
    """film.slow and film.hold move things, so a second of the movie is another second in scene.py"""
    if film.slows:
        say('To move something, use the seconds of scene.py. Second of the movie = second in scene.py: ' + ', '.join(f'{T} = {film.story(T):.2f}' for T in range(1, int(film.real(film.length)))))


def main():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if len(a) < 2:
        raise SystemExit(__doc__)
    job, path = a[0], os.path.abspath(a[1])
    opt = dict(x.split('=', 1) for x in a[2:] if '=' in x)
    here = os.path.dirname(path)
    began = time.time()
    from teng3d import faces, sounds
    from teng3d import cut, checks

    if job == 'voice':
        rec = path if not path.endswith('.py') else os.path.join(here, opt.get('file', 'voice.m4a'))
        cut.listen(rec)
        film = load(path) if path.endswith('.py') and os.path.exists(path) else None
        lines = film.voice_ if film else None
        found, left = (sounds.match(sounds.read(rec), [text for _, text in lines[1]], more=True) if lines else None) or ([], [])
        for (s, e, k), (t, text) in zip(found, lines[1] if lines else []):
            say(f'  {s:.2f} to {e:.2f} is the line "{text[:46]}", at second {film.real(t):.1f} of the movie' + (f'. {len(k)} pieces put together' if len(k) > 1 else ''))
        cut.left_out(left)
        if lines:
            both_clocks(film)
        return
    film = load(path)
    film.folder = here
    film.samples = int(opt.get('samples', getattr(film, 'samples', 24)))
    spots = [float(x) for x in opt['at'].split(',')] if 'at' in opt else None

    if job in ('look', 'sketch'):
        if spots is None:
            spots = [(q['t0'] + q['t1']) / 2 for q in film.shots] if job == 'sketch' else [film.length * k / 8 for k in range(8)]
        big = opt.get('big') == '1'
        ims = still(film, spots, 60 if big else 42 if job == 'sketch' else 30, words=job == 'look' and opt.get('words') != '0')
        name = opt.get('name', job).removesuffix('.png') + '.png'
        if job == 'sketch':
            lines = [film.shot_at(t)['name'] for t in spots]
            board(film.hooks[0][2] if film.hooks else film.title, ims, lines, os.path.join(here, name), film.color)
        else:
            faces.save_png(page(ims, min(len(ims), 3 if big else 5)), os.path.join(here, name))
        say(f'{name} has {len(ims)} pictures, at seconds {", ".join(f"{t:g}" for t in spots)}, left to right. {time.time() - began:.0f} seconds')
        if any(abs(film.real(t) - t) > .05 for t in spots):
            say(f'Those are the seconds in scene.py. Because of film.slow, in the movie they are {", ".join(f"{film.real(t):.1f}" for t in spots)}')
    elif job == 'check':
        checks.run(film)
    elif job == 'draft':
        folder = os.path.join(film.work, 'draft')
        n = render_all(film, path, folder, 'draft', 40, 12)
        name = opt.get('name', 'draft').removesuffix('.mp4') + '.mp4'
        cut.join(film, folder, os.path.join(here, name), 12, n, .4)
        say(f'{name} is ready, {n / 12:.1f} seconds long. It took {time.time() - began:.0f} seconds to make. What happens when, in seconds of this movie:')
        for t, what in moments(film):
            say(f'  {t:5.1f}  {what}')
        both_clocks(film)
    elif job == 'time':
        still(film, [film.length * .1], 100, 'final')                                      # the first one is always slow, so it doesn't count
        spots = [film.length * (k + .5) / 6 for k in range(6)]
        t0 = time.time()
        still(film, spots, 100, 'final')
        each = (time.time() - t0) / 6
        total = each * film.frames() / 60
        say(f'One frame takes about {each:.1f} seconds here. All {film.frames()} frames will take about {max(1, round(total))} minute{"s" if round(total) > 1 else ""}' + (f', or {total / 60:.1f} hours' if total > 90 else ''))
        if total > 60:
            say('That is long. Ask if they want it smaller: final size=720 samples=12 takes about half the time and still looks good on a phone')
    elif job in ('final', 'movie'):
        size = int(opt.get('size', 1080))
        percent = round(100 * size / film.shape[0])
        folder = os.path.join(here, 'frames')
        fps = int(opt.get('fps', film.fps))
        if job == 'final':
            say('The computer stays awake until this is done. Keep it plugged in, with the lid open' if stay_awake() else 'Turn sleep off on this computer until this is done, and keep it plugged in')
            n = render_all(film, path, folder, 'final', percent, fps, int(opt['first']) if 'first' in opt else None, int(opt['last']) if 'last' in opt else None)
            if 'first' in opt or 'last' in opt:
                return say('This part is done')
        else:
            n = len([f for f in os.listdir(folder) if f.endswith('.png') and f[:-4].isdigit()]) if os.path.isdir(folder) else 0
            if not n:
                raise SystemExit('>> There are no finished pictures yet, so there is nothing to join. Use draft until the first final is done')
        out = os.path.join(here, opt.get('name', 'final') + '.mp4')
        cut.join(film, folder, out, fps, n, percent / 100)
        say(f'{os.path.basename(out)} is ready, {n / fps:.1f} seconds long. It took {(time.time() - began) / 60:.1f} minutes')
    elif job == 'blend':
        n = film.bake()
        setup(film, 'final')
        folder = os.path.join(here, 'blender')
        os.makedirs(folder, exist_ok=True)
        for im in bpy.data.images:                                                         # his faces are a row of little pictures, so they have to come along
            if im.source in ('FILE', 'SEQUENCE') and im.filepath and os.path.exists(bpy.path.abspath(im.filepath)):
                src = bpy.path.abspath(im.filepath)
                to = os.path.join(folder, os.path.basename(os.path.dirname(src)) if im.source == 'SEQUENCE' else '')
                shutil.copytree(os.path.dirname(src), to, dirs_exist_ok=True) if im.source == 'SEQUENCE' else shutil.copy(src, to)
                im.filepath = os.path.join(to, os.path.basename(src))
        for f in bpy.data.fonts:                                                           # and so does the font
            if f.filepath and not f.filepath.startswith('<') and not f.packed_file:
                f.pack()
        wav, _ = cut.track_of(film, film.fps, n)                                           # with its sound
        shutil.copy(wav, os.path.join(folder, 'sound.wav'))
        s = film.scene
        s.sequence_editor_create()
        (s.sequence_editor.strips if hasattr(s.sequence_editor, 'strips') else s.sequence_editor.sequences).new_sound(name='sound', filepath=os.path.join(folder, 'sound.wav'), channel=1, frame_start=0)
        s.render.use_sequencer, s.sync_mode = False, 'FRAME_DROP'
        s.frame_set(0)
        for screen in bpy.data.screens:                                                    # through the camera, with light and color
            for area in screen.areas:
                for sp in area.spaces:
                    if sp.type == 'VIEW_3D':
                        sp.shading.type, sp.region_3d.view_perspective, sp.overlay.show_overlays = 'MATERIAL', 'CAMERA', False
                        sp.shading.use_scene_lights = sp.shading.use_scene_world = True
        out = os.path.join(folder, os.path.basename(here) + '.blend')
        bpy.ops.wm.save_as_mainfile(filepath=out, relative_remap=True)
        say(f'Saved {out}. Open it in Blender 5.2 and press the space bar to play it. To send it to somebody, send the whole blender folder')
    elif job in ('cover', 'hello'):
        t = spots[0] if spots else film.length - 1 if job == 'cover' else 1.
        if job == 'hello':
            if not film.robots:
                raise SystemExit('>> There is nobody in this film to wave. Use cover')
            film.shots, film.bumps = [], []
            film.shot(0, film.length, film.robots[0].hello(t), close=True)
        im = still(film, [t], 100, 'final', words=opt.get('words') == '1')[0]
        name = opt.get('name', job).removesuffix('.png') + '.png'
        faces.save_png(im, os.path.join(here, name))
        say(f'{name} is the picture at second {t:g}')
    else:
        raise SystemExit(__doc__)


SCRAP = tempfile.tempdir = tempfile.mkdtemp(prefix='teng3d-')                                  # everything temporary goes in here, and it's gone when the job is done
try:
    main()
finally:
    shutil.rmtree(SCRAP, ignore_errors=True)
