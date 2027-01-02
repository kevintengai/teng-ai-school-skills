"""The film itself: things that move, the camera, the sounds, and putting every frame in place.

All times are seconds from the start of the film. Nothing here renders: scripts/run.py does that.
"""
import bpy, math, os, random, tempfile
from .basics import *


class Thing:
    """anything that can move. Every call adds to its own timeline and gives the thing back, so calls can be chained:
        crate.move(2, 3, to=(0, 0, 1)).turn(2, 3, by=(0, 0, 90))"""

    def __init__(self, film, obj, on=None, name=None):
        self.film, self.obj, self.parent, self.name = film, obj, on, name or obj.name
        self.keys = {'loc': [(0., tuple(obj.location), 'io')], 'rot': [(0., tuple(deg(a) for a in obj.rotation_euler), 'io')], 'size': [(0., tuple(obj.scale), 'io')]}
        self.arcs, self.extra, self.fn, self.shown, self._memo = [], [], None, [], {}
        film.things.append(self)

    # ---- where it is
    def local(self, t):
        loc, rot, size = (track(t, *self.keys[k]) for k in ('loc', 'rot', 'size'))
        loc, rot = V(loc), V(rot)
        for t0, t1, h in self.arcs:
            if t0 < t < t1:
                u = (t - t0) / (t1 - t0)
                loc.z += 4 * h * u * (1 - u)
        k = V(size)
        for f in self.extra:
            a, b, c = f(t)
            loc, rot, k = loc + V(a), rot + V(b), V((k.x * c[0], k.y * c[1], k.z * c[2]))
        return pose(loc, rot, k)

    def at(self, t):
        """the thing's matrix in the world at this second"""
        q = round(t, 5)
        if q not in self._memo:
            M = self.fn(t) if self.fn else self.local(t)
            self._memo[q] = (self.parent.at(t) @ M) if self.parent and not self.fn else M
        return self._memo[q]

    def spot(self, t, p=(0, 0, 0)):
        """a point on the thing (in its own units), in the world"""
        return self.at(t) @ V(p)

    # ---- moving it
    def _add(self, ch, t0, t1, value, kind):
        K = self.keys[ch]
        if t0 < 0 and len(K) == 1:                                                         # it was already on its way when the film starts
            K[0] = (t0, K[0][1], 'io')
        if t0 < K[-1][0] - 1e-6:
            print(f"note: {self.name} starts a new {ch} at {t0:.2f} before the last one ends at {K[-1][0]:.2f}. I let the last one finish first")
            t0 = K[-1][0]
        K.append((t0, K[-1][1], 'io'))
        K.append((max(t1, t0 + 1e-3), tuple(value), kind))
        self._memo.clear()
        return self

    def move(self, t0, t1, to=None, by=None, ease='io', arc=0):
        """go somewhere. to: a place, by: a distance. arc: how high it swings on the way"""
        a = self.keys['loc'][-1][1]
        if arc:
            self.arcs.append((t0, t1, arc))
        return self._add('loc', t0, t1, to if to is not None else [p + q for p, q in zip(a, by)], ease)

    def turn(self, t0, t1, to=None, by=None, ease='io'):
        """turn, in degrees (x, y, z)"""
        a = self.keys['rot'][-1][1]
        return self._add('rot', t0, t1, to if to is not None else [p + q for p, q in zip(a, by)], ease)

    def size(self, t0, t1, to, ease='io'):
        """grow or shrink. to: one number, or (x, y, z)"""
        return self._add('size', t0, t1, (to,) * 3 if not hasattr(to, '__len__') else to, ease)

    def put(self, t, loc=None, rot=None, size=None):
        """be somewhere from this second on, with no trip. At 0 it sets how the thing starts. Later, use it exactly on a cut"""
        for ch, v in (('loc', loc), ('rot', rot), ('size', (size,) * 3 if size is not None and not hasattr(size, '__len__') else size)):
            if v is not None:
                if t <= 0:                                                                 # where it starts. Moves it was told before stay
                    K, v = self.keys[ch], tuple(v)
                    if ch == 'size' and len(K) > 1 and K[0][1][0] < 2e-3:                  # it pops up later: then this is how big it gets
                        self.keys[ch] = [(k[0], k[1] if k[1][0] < 2e-3 else tuple(a * b for a, b in zip(k[1], v)), *k[2:]) for k in K]
                        continue
                    old, i = K[0][1], 0
                    while i < len(K) and K[i][1] == old:
                        K[i] = (K[i][0], v, *K[i][2:]); i += 1
                    continue
                K = self.keys[ch]
                K.append((max(t - 1e-4, K[-1][0]), K[-1][1], 'io')); K.append((t, tuple(v), 'hold'))
        self._memo.clear()
        return self

    def appear(self, t, dur=.35, ease='back'):
        """pop into the picture"""
        if t + dur <= 0:                                                                   # it was always there
            return self
        t = max(0., t)
        full = self.keys['size'][-1][1]
        self.keys['size'] = [(0., (1e-3,) * 3, 'io')]
        self.shown.append((t, True))
        return self._add('size', t, t + dur, full, ease)

    def vanish(self, t, dur=.2):
        self._add('size', t, t + dur, (1e-3,) * 3, 'in')
        self.shown.append((t + dur, False))
        return self

    def shake(self, t0, t1, amount=.02, speed=13, turn=1.5):
        """tremble in place, strongest in the middle"""
        def f(t):
            if not t0 <= t <= t1:
                return (0, 0, 0), (0, 0, 0), (1, 1, 1)
            k = min(1, (t - t0) / .15, (t1 - t) / .15)
            a = 2 * pi * speed * t
            return (amount * k * sin(a), 0, amount * .4 * k * abs(sin(a * .9))), (0, turn * k * sin(a * 1.13 + 1), 0), (1, 1, 1)
        self.extra.append(f)
        return self

    def wobble(self, t, amount=6, dur=.9, speed=3.2, axis='y'):
        """get bumped, and settle down"""
        i = 'xyz'.index(axis)
        def f(s):
            r = [0, 0, 0]
            if t <= s <= t + dur:
                r[i] = amount * sin(2 * pi * speed * (s - t)) * (1 - (s - t) / dur) ** 2
            return (0, 0, 0), r, (1, 1, 1)
        self.extra.append(f)
        return self

    def squash(self, t, amount=.15, dur=.35):
        """land softly: flat for a moment, then tall, then normal"""
        def f(s):
            if not t <= s <= t + dur:
                return (0, 0, 0), (0, 0, 0), (1, 1, 1)
            u = (s - t) / dur
            k = 1 - amount * cos(2 * pi * u * 1.25) * (1 - u) ** 1.5 * min(1, u * 9)
            return (0, 0, 0), (0, 0, 0), (1 / math.sqrt(k), 1 / math.sqrt(k), k)
        self.extra.append(f)
        return self

    def drive(self, fn):
        """for anything special: fn(second) gives its matrix in the world"""
        self.fn = fn
        self._memo.clear()
        return self

    def only(self, t0, t1=1e9):
        """it's there between these two seconds and nowhere else: for things that belong to one shot"""
        self.shown += [(t0, True), (t1, False)]
        return self

    def hide(self, t0, t1=1e9):
        """gone between these two seconds, for the shots that are about something else"""
        self.shown += [(t0, False), (t1, True)]
        return self

    def visible(self, t):
        if self.parent and not self.parent.visible(t):
            return False
        L = sorted(self.shown, key=lambda q: q[0])
        on = not L[0][1] if L else True
        for a, v in L:
            if t >= a - 1e-6:
                on = v
        return on

    def fades(self):
        """does it ever come or go, by itself or with what it belongs to?"""
        return bool(self.shown or (self.parent and self.parent.fades()))

    def own(self):
        """the Blender objects that are this thing, without the other things that ride on it"""
        others = {th.obj for th in self.film.things if th is not self}
        out, todo = [], [self.obj]
        while todo:
            o = todo.pop()
            out.append(o)
            todo += [c for c in o.children if c not in others]
        return out

    def moves(self):
        return bool(self.fn or self.extra or self.arcs or any(len(k) > 1 for k in self.keys.values()) or (self.parent and self.parent.moves()))


def view(look, dist, yaw=0, high=12, lens=50, blur=1.1, focus=None, roll=0):
    """where the camera stands. look: the point it looks at. dist: how far away. yaw: 0 is straight from the front, plus walks around to the right.
    high: how many degrees above the point (0 is eye level, 90 is straight down). lens: 35 is wide, 50 is normal, 85 is close. blur: .6 is very soft behind, 1.1 is normal, 4 is sharp"""
    return dict(look=V(look), dist=dist, yaw=yaw, high=high, lens=lens, blur=blur, focus=focus, roll=roll)


class Film:
    def __init__(self, title='My animation', look='toy', length=15., fps=24, color='#2F88F8', back=None, size=(1080, 1920), seed=7, loop=False):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        from . import basics
        basics._mats.clear(); basics._fonts.clear()
        self.title, self.length, self.fps, self.color, self.shape, self.rnd = title, float(length), fps, code(color), size, random.Random(seed)
        self.things, self.robots, self.shots, self.sounds, self.captions, self.lines, self.bumps, self.watch, self.touching, self.notes = [], [], [], [], [], [], [], [], [], []
        self.slows, self.holds, self.tags = [], [], []
        self.loop = loop                                                                   # True: it plays over and over, so the camera and his breathing end where they began
        self.word_size = 1.                                                                # 1.2 makes the question and the captions bigger
        self.volume = 1.                                                                   # everything together. 0 is silent
        self.inputs, self.hooks, self.voice_, self.effects, self.caption_y, self.samples, self.folder, self.values, self.leaving, self.each = [], [], None, 1., .235, 24, '.', [], [], []
        self.back = code(back) if back else None                                           # the studio's walls, when they should have another color
        self.work = tempfile.mkdtemp(prefix='teng3d-')
        s = self.scene = bpy.context.scene
        s.render.resolution_x, s.render.resolution_y = size
        from .looks import LOOKS
        self.look = LOOKS[look](self)
        self.cam = link(bpy.data.objects.new('camera', bpy.data.cameras.new('camera')))
        s.camera = self.cam
        d = self.cam.data
        d.sensor_fit, d.sensor_height, d.clip_start, d.clip_end, d.dof.use_dof = 'VERTICAL', 36, .05, 300, True

    # ---- making things
    def thing(self, obj, on=None, name=None):
        """turn a Blender object into something that can move"""
        return Thing(self, obj, on, name)

    def group(self, name='group', at=(0, 0, 0), on=None):
        """an invisible handle: give it to parts as parent=thing.obj, and they all move together"""
        return Thing(self, empty(name, None, at), on, name)

    def paint(self, kind, color='#CCCCCC', **more):
        """a material in this film's look. kind: plastic, wood, metal, rubber, glass, paper, cloth, liquid, glow, stone"""
        return self.look.paint(kind, color, **more)

    def robot(self, color=None, on=None, name='robot'):
        from .robot import Robot
        return Robot(self, color or self.color, on, name)

    # ---- light and color over time
    def glow(self, what, t0, t1, strength=2.5, color=None, fade=.15):
        """light a thing (or a material) up between two seconds"""
        for m in self._materials(what):
            b = bsdf(m)
            if color:
                setin(b, 'Emission Color', (*rgb(color), 1))
            base = b.inputs['Emission Strength'].default_value
            self.inputs.append((b.inputs['Emission Strength'], lambda t, base=base: base + (strength - base) * min(ease((t - t0) / fade), 1 - ease((t - t1) / fade))))
        return self

    def recolor(self, what, t0, t1, to):
        """melt from the color it has to another one"""
        for m in self._materials(what):
            s = bsdf(m).inputs['Base Color']
            if s.links:
                print(f'note: {m.name} gets its color from a pattern, so recolor can not change it. Make that part with a plain color')
                continue
            a, b = tuple(s.default_value), (*rgb(to), 1)
            self.inputs.append((s, lambda t, a=a, b=b: mix(a, b, ease((t - t0) / max(1e-3, t1 - t0)))))
        return self

    def _materials(self, what):
        if isinstance(what, bpy.types.Material):
            return [what]
        o = what.obj if isinstance(what, Thing) else what
        out = []
        for q in [o, *o.children_recursive]:
            for s in q.material_slots:
                if s.material and s.material not in out:
                    out.append(s.material)
        return out

    # ---- the camera
    def shot(self, t0, t1, *views, follow=None, name='', close=False):
        """one shot, from a second to a second. Give it one view, or two to drift from the first to the second, or [(second, view), ...].
        follow: a Thing the camera travels with. close=True: a close-up, so it's fine when things leave the picture"""
        K = [v if isinstance(v, tuple) else None for v in views]
        if None in K:
            n = len(views)
            K = [(t0 + (t1 - t0) * (i / max(1, n - 1)), v) for i, v in enumerate(views)]
        self.shots.append(dict(t0=float(t0), t1=float(t1), keys=K, follow=follow, name=name or f'shot {len(self.shots) + 1}', close=close))
        return self

    def bump(self, t, strength=1.):
        """the camera feels something heavy land"""
        self.bumps.append((t, strength))
        return self

    def slow(self, t0, t1, times=1.3):
        """this part of the film takes longer, and everything in it comes along: the moves, the words, the sounds. 1.3 is a third longer, .8 is faster.
        The seconds in scene.py stay what they are"""
        self.slows.append((float(t0), float(t1), float(times)))
        return self

    def hold(self, t, seconds=1.):
        """everybody waits at this second, for the pause right before the big moment. He keeps breathing and blinking, and everything after it comes later.
        Pick a second when nothing is on its way somewhere"""
        self.holds.append((float(t), float(seconds)))
        return self.slow(t - .12, t + .12, 1 + seconds / .24)

    def real(self, t):
        """a second in scene.py as a second in the finished film"""
        return t + sum((k - 1) * max(0., min(t, b) - a) for a, b, k in self.slows)

    def story(self, T):
        """the other way round"""
        if not self.slows:
            return T
        B = sorted({0., self.length, self.length + 1} | {x for a, b, _ in self.slows for x in (a, b) if 0 < x < self.length})
        for a, b in zip(B, B[1:]):
            if T <= self.real(b) or b == B[-1]:
                return a + (T - self.real(a)) * (b - a) / max(1e-9, self.real(b) - self.real(a))

    def shot_at(self, t):
        for s in self.shots:
            if s['t0'] - 1e-6 <= t < s['t1'] - 1e-6:
                return s
        return self.shots[-1]

    def camera_at(self, t):
        s = self.shot_at(t)
        K = s['keys']
        ride = V()
        if s['follow'] is not None:
            f = s['follow']
            p = (lambda q: f.spot(q)) if hasattr(f, 'spot') else (lambda q: V(f(q)))
            ride = p(t) - p(s['t0'])
        g = lambda k: smooth(t, *[(a, v[k] if k != 'look' else tuple(v[k])) for a, v in K]) if len(K) > 2 else track(t, *[(a, v[k] if k != 'look' else tuple(v[k])) for a, v in K])
        look, dist, yaw, high, lens, blur, roll = V(g('look')), g('dist'), rad(g('yaw')), rad(g('high')), g('lens'), g('blur'), g('roll')
        look = look + ride
        off = V((sin(yaw) * cos(high), -cos(yaw) * cos(high), sin(high))) * dist
        T = self.real(t)                                                                   # it keeps going while everybody waits
        a, b = (2 * pi * T / self.real(self.length),) * 2 if self.loop else (T * .9, T * 1.27)
        sway = V((sin(a) * .0022, 0, sin(b + 1) * .0016)) * dist                            # never quite still, like somebody is holding it
        shake = V()
        for b, k in self.bumps:
            if b <= t <= b + .45:
                u = (t - b) / .45
                shake += V((sin(u * 31) * .3, 0, cos(u * 26))) * (.0062 * k * dist * (1 - u) ** 2.2)
        pos, aim_at = look + off + sway + shake, look + shake * .55
        q = (aim_at - pos).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), rad(roll))
        foc = next((v['focus'] for a, v in reversed(K) if a <= t + 1e-6 and v['focus'] is not None), K[0][1]['focus'])
        to = foc.spot(t) if hasattr(foc, 'spot') else V(foc) if foc is not None else look
        fwd = q @ V((0, 0, -1))
        return pos, q, lens, max(.2, (to - pos).dot(fwd)), blur

    # ---- sound, words
    def sound(self, kind, t, volume=.7, pitch=1.):
        """a sound effect: step, thud, hop, ding, pop, creak, whoosh, sparkle, boing, splash, click, sad"""
        self.sounds.append((float(t), kind, float(volume), float(pitch)))
        return self

    def caption(self, t0, t1, text):
        """words on the screen from a second to a second"""
        self.captions.append((float(t0), float(t1), text))
        return self

    def hook(self, text, t0=0., t1=2.6):
        """the line on top that stops somebody from scrolling. Short: it has to be read in two seconds"""
        self.hooks.append((float(t0), float(t1), text))
        return self

    def voice(self, file, lines, cuts=None):
        """their recording. lines: [(second it starts in the film, 'the words'), ...], one for every phrase in the recording. The captions come by themselves.
        cuts: [(start, end), ...] in the recording, if the pauses don't split it right"""
        self.voice_ = (file, [(float(a), b) for a, b in lines], cuts)
        return self

    def keep_in_view(self, *things):
        """the things a stranger has to see to get it. The check tells you when one of them leaves the picture"""
        self.watch += list(things)
        return self

    def must_not_touch(self, a, b, allow=.02):
        """two things that should never go through each other. The check looks at every frame"""
        self.touching.append((a, b, allow))
        return self

    def every_frame(self, fn):
        """for anything special: fn(frame, second) runs on every frame while everything is put in its place"""
        self.each.append(fn)
        return self

    # ---- small things that make it feel alive
    def puff(self, t, at, amount=7, spread=.45, size=.09, color=None):
        """dust where something lands. at: a place, or a Thing"""
        p = at.spot(t) if hasattr(at, 'spot') else V(at)
        m = self.look.dust(color)
        for k in range(amount):
            a = 2 * pi * (k + self.rnd.uniform(-.25, .25)) / amount
            far, up, big, life = spread * self.rnd.uniform(.6, 1.1), self.rnd.uniform(.03, .14), size * self.rnd.uniform(.6, 1.15), self.rnd.uniform(.45, .7)
            o = ball('puff', 1, (0, 0, 0), m, seg=20)
            o.visible_shadow = False
            def f(s, a=a, far=far, up=up, big=big, life=life):
                u = (s - t) / life
                e = ease(u, 'out3')
                k_ = big * ease(min(1, u / .25), 'out') * (1 - ease((u - .35) / .65))
                return pose((p.x + cos(a) * far * e, p.y + sin(a) * far * e, p.z + big * .5 + up * e), (0, 0, 0), max(1e-4, k_))
            th = Thing(self, o).drive(f)
            th.shown = [(t, True), (t + life, False)]
        return self

    def sparkle(self, t, at, amount=6, spread=.9, size=.13, colors=('#FFC341', '#FFFFFF'), t1=None):
        """little stars for a happy moment. They stay until the end of that shot, or until t1"""
        for k in range(amount):
            a = 2 * pi * (k + .5 * self.rnd.random()) / amount
            r = spread * self.rnd.uniform(.75, 1.2)
            big, late, seed = size * self.rnd.uniform(.55, 1.1), self.rnd.uniform(0, .3), self.rnd.uniform(0, 6)
            c = colors[k % len(colors)]
            n, v = 48, []
            for j in range(n):
                b = 2 * pi * j / n
                q = (abs(cos(b)) ** .52 + abs(sin(b)) ** .52) ** (-1 / .52)
                v.append((q * cos(b) * .8, q * sin(b)))
            P = [(x, -.1, z) for x, z in v] + [(x * .86, -.16, z * .86) for x, z in v] + [(x, .1, z) for x, z in v] + [(0, -.2, 0), (0, .12, 0)]
            F = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)] + [((j + 1) % n, j, 2 * n + j, 2 * n + (j + 1) % n) for j in range(n)] + [(n + j, n + (j + 1) % n, 3 * n) for j in range(n)] + [(2 * n + (j + 1) % n, 2 * n + j, 3 * n + 1) for j in range(n)]
            o = mesh('sparkle', P, F, raw_mat('sparkle ' + c, c, .35, .4, glow=.9))
            o.visible_shadow = False
            def f(s, a=a, r=r, big=big, late=late, seed=seed):
                u = s - t - late
                c0 = at.spot(s) if hasattr(at, 'spot') else V(at)
                out = .55 + .45 * ease(u / .5, 'out3')
                grow = max(1e-4, big * ease(u / .4, 'back2') * (1 + .12 * sin(u * 6 + seed)) * (1 - ease((s - t1 + .2) / .2) if t1 else 1))
                P_, q_, *_ = self.camera_at(s)                                              # they always face us
                M = Matrix.Translation(c0 + q_ @ V((cos(a) * r * out, sin(a) * r * out * .9, .25))) @ q_.to_matrix().to_4x4() @ Matrix.Rotation(-pi / 2, 4, 'X')
                return M @ Matrix.Rotation(.2 * sin(u * 2.5 + seed), 4, 'Y') @ Matrix.Diagonal((grow, grow, grow, 1))
            th = Thing(self, o).drive(f)
            th.shown = [(t + late, True)]
            self.leaving.append((th, t, t1))
        return self

    # ---- every frame
    def frames(self):
        return max(1, round(self.real(self.length) * self.fps))

    def bake(self, times=None):
        """puts everything in its place on every frame. times: only these seconds, one frame each, for stills and sketches"""
        if not self.shots:
            raise SystemExit('This film has no camera yet. Add film.shot(...)')
        s, still = self.scene, times is not None
        if not still:
            times = [self.story(f / self.fps) for f in range(self.frames() + 1)]                       # one more than we need, so the last frame can blur too
        s.render.fps, s.frame_start, s.frame_end = self.fps, 0, len(times) - (1 if still else 2)
        shot = [self.shots.index(self.shot_at(t)) for t in times]
        for th, t, t1 in self.leaving:
            th.shown = th.shown[:1] + [(t1 or self.shot_at(t)['t1'] - .5 / self.fps, False)]
        self.leaving = []
        for r in self.robots:
            r.prepare(times)
        parts = {th: th.own() for th in self.things if th.fades()}
        for f, t in enumerate(times):
            for th in self.things:
                if f == 0 or th.moves():
                    key_matrix(th.obj, f, th.at(t))
                if th in parts:
                    on = th.visible(t)
                    if f == 0 or on != th.was:
                        th.was = on
                        for o in parts[th]:
                            o.hide_render = not on
                            o.keyframe_insert('hide_render', frame=f)
            for r in self.robots:
                r.key(f, t)
            p, q, lens, far, blur = self.camera_at(t)
            self.cam.rotation_mode = 'QUATERNION'
            last = self.cam.get('_q')
            if last is not None and sum(a * b for a, b in zip(q, last)) < 0:
                q.negate()
            self.cam['_q'] = tuple(q)
            d = self.cam.data
            self.cam.location, self.cam.rotation_quaternion, d.lens, d.dof.focus_distance, d.dof.aperture_fstop = p, q, lens, far, blur
            self.cam.keyframe_insert('location', frame=f); self.cam.keyframe_insert('rotation_quaternion', frame=f)
            d.keyframe_insert('lens', frame=f); d.dof.keyframe_insert('focus_distance', frame=f); d.dof.keyframe_insert('aperture_fstop', frame=f)
            for sock, fn in self.inputs:
                sock.default_value = fn(t)
                sock.keyframe_insert('default_value', frame=f)
            for fn in self.each:
                fn(f, t)
            for key, fn in self.values:
                key.value = fn(t)
                key.keyframe_insert('value', frame=f)
        straight_keys([f for f in range(len(times) - 1) if shot[f + 1] != shot[f]], all_hold=still)   # nothing slides across a cut
        return s.frame_end + 1
