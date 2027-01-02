"""The little robot. He's about one unit tall, and he faces the camera at facing=0, right at 90, left at -90 and away from us at 180.

Tell him what to do in seconds:
    r = film.robot()
    r.stand(0, at=(0, 0), facing=30)
    r.feel(.4, 'worried').look(.4, crate).hop(1, height=.5).walk(3, 5, to=(2, 0))
His feet stay exactly where he puts them, also on something that tilts (r.stand(0, at=(1, 0), on=plank)).
"""
import colorsys, os
from .basics import *
from . import faces

HEAD_UP, SHOULDER, HIP = .240, {-1: V((-.182, .004, .216)), 1: V((.182, .004, .216))}, {-1: V((-.082, 0, .012)), 1: V((.082, 0, .012))}
STAND, LEG, ARM, BIG, PALM, STEM, BALL = .190, .165, .345, 1.28, .0285, .118, .044
SIDES = {'right': (-1,), 'left': (1,), 'both': (-1, 1)}                                   # his own right and left. Facing us, his right hand is on the left of the picture

# hands next to his body: where, which way the fingers point, which way the palm looks. Written for his left hand
HANDS = {'rest': ((.262, -.030, -.050), (.16, -.22, -1), (-1, -.15, -.1)), 'hips': ((.232, -.030, .075), (-.42, -1, -.10), (-1, .42, -.05)),
         'up': ((.46, -.06, .56), (.38, -.05, 1), (-.2, -1, .1)), 'out': ((.56, -.05, .24), (1, -.1, .22), (0, -.25, -1)), 'ask': ((.43, -.22, .17), (.62, -.7, .25), (0, .1, 1)),
         'chin': ((.10, -.285, .250), (-.35, -.25, 1), (.1, 1, .1)), 'chest': ((.10, -.235, .150), (-1, -.1, .2), (0, 1, 0)), 'front': ((.17, -.42, .16), (0, -1, .05), (-.25, 0, -1)),
         'droop': ((.262, -.085, -.085), (.05, -.25, -1), (-1, -.1, 0)), 'fists': ((.27, -.20, .10), (-.35, -.8, .4), (-1, .2, 0)), 'overhead': ((.20, -.02, .86), (-.1, 0, 1), (-1, 0, .2))}

# how long his arm is in each pose: a little longer than the way to the hand makes it bend
REACH = {'rest': .245, 'droop': .27, 'hips': .36, 'chin': .37, 'chest': .33, 'fists': .31, 'front': .33}


def palette(color):
    """his colors, from one: the head runs from a deeper one at the bottom to a lighter one on top"""
    c = code(color)
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    def lean(most, *poles):
        d = min(((p - h * 360 + 180) % 360 - 180 for p in poles), key=abs)
        return max(-most, min(most, d))
    lit, dark = lambda most: lean(most, 60, 180, 300), lambda most: lean(most, 0, 120, 240)
    def tone(turn, light):
        q = colorsys.hls_to_rgb((h + turn / 360) % 1, max(0, min(1, light)), s)
        return '#' + ''.join(f'{round(255 * x):02X}' for x in q)
    return dict(low=tone(dark(13), l * .84), mid=c, high=tone(lit(9), min(.80, l + .09)), top=tone(lit(13), min(.86, l + .16)), limb=tone(dark(1), min(.72, l + .025)), deep=tone(dark(9), l * .90))


def spot3(p):
    return V((p[0], p[1], p[2] if len(p) > 2 else 0.))


class Robot:
    def __init__(self, film, color='blue', on=None, name='robot'):
        self.film, self.name, self.colors = film, name, palette(color)
        self.legs_, self.face_way, self.feet, self.ground = [], [(0., 0., 'io')], {-1: [], 1: []}, [(0., on, 0.)]
        self.acts, self.looks, self.moods, self.hands, self.hops, self.extra_up = [], [(-9., 'ahead', .01)], [(-9., 'calm', .01)], {-1: [(-9., 'rest', None, .01)], 1: [(-9., 'rest', None, .01)]}, [], []
        self.lit, self.blinks, self._memo, self._hmemo, self._wire, self.auto, self.carries = [], [], {}, {}, {}, {-1: [], 1: []}, []
        self.hidden, self.tall, self.antenna = [], .48, 0.                                 # how tall his head is with a hat on, and how far the hat lifts his antenna
        self.steps_heard = True
        self._build()
        self.head_spot = Part(lambda t: self.head_matrix(t) @ V((0, 0, HEAD_UP)))
        self.middle = Part(lambda t: self.body(t)[0] @ V((0, 0, .25)))
        film.robots.append(self)
        self.stand(0, at=(0, 0), on=on)

    # ================================================================ what he can do
    def stand(self, t, at=(0, 0), facing=None, on='same', top=0.):
        """be here from this second on. at: (x, y), or (x, y, z) for a step or a roof. on: something he stands on (then `at` is measured on that thing),
        top: how high its surface is, on=None: back on the ground. At 0 it sets where he starts. Later, use it exactly on a cut"""
        if on != 'same':
            self.ground = [g for g in self.ground if g[0] < t - 1e-6] + [(t, on, top)]
        elif top:
            self.ground = [g for g in self.ground if g[0] < t - 1e-6] + [(t, self.ground[-1][1], top)]
        at = spot3(at)
        self.legs_ = [q for q in self.legs_ if q['t0'] < t - 1e-6] + [dict(t0=t, t1=t, a=at, b=at, jump=True)]
        if facing is not None:
            if t <= 0:
                self.face_way = [(0., float(facing), 'io')]
            else:
                self.face_way += [(t - 1e-4, self.face_way[-1][1], 'io'), (t, float(facing), 'hold')]
        w = self.face_way[-1][1]
        for s in (-1, 1):
            x, y = self._stance(s, at, w)
            self.feet[s] = [q for q in self.feet[s] if q['t1'] <= t + 1e-6 and t > 0] + [dict(t0=t, t1=t, x=x, y=y, z=at.z, w=w + s * 11, up=0., jump=True)]
        return self

    def face(self, t, facing, dur=.35):
        """turn his whole body, with two little steps"""
        w0 = self.face_way[-1][1]
        w1 = turn_short(w0, facing)
        self.face_way += [(t, w0, 'io'), (t + dur, w1, 'io')]
        p = self._spot2(t)
        for i, s in enumerate((-1, 1) if w1 > w0 else (1, -1)):
            x, y = self._stance(s, p, w1)
            a = t + dur * .42 * i
            self._foot(s, a, a + dur * .55, x, y, w1 + s * 11, .035, p.z)
        return self

    def walk(self, t0, t1, to, facing=None, cheat=18, stride=.30, mood=None):
        """walk somewhere on what he stands on. He turns the way he goes, but keeps his face a little toward us (cheat, in degrees)"""
        a, b = self._spot2(t0), spot3(to)
        d = b - a
        way = deg(math.atan2(d.x, -d.y)) if d.length > 1e-4 else self.face_way[-1][1]
        if facing is None:
            facing = way - cheat * (1 if sin(rad(way)) > 0 else -1) * abs(sin(rad(way)))
        w0 = self.face_way[-1][1]
        w1 = turn_short(w0, facing)
        self.face_way += [(t0, w0, 'io'), (t0 + min(.3, (t1 - t0) * .4), w1, 'io')]
        self.legs_.append(dict(t0=t0, t1=t1, a=a, b=b, jump=False))
        n = max(2, round(d.length / stride))
        T = (t1 - t0) / (n + .6)
        lead = 1 if sin(rad(w1)) * 1 >= 0 else -1
        for i in range(n + 1):
            s = lead if i % 2 == 0 else -lead
            u = min(1., (i + 1.15) / (n + .15)) if i < n - 1 else 1.
            p = a + d * u
            x, y = self._stance(s, p, w1)
            at = t0 + i * T
            self._foot(s, at + .06 * T, at + 1.02 * T, x, y, w1 + s * 9, .058, p.z)
        def f(t):
            if not t0 <= t <= t1:
                return {}
            k = min(1, (t - t0) / .16, (t1 - t) / .16)
            ph = (t - t0) / T
            return dict(crouch=.10 * k + .13 * k * (.5 + .5 * cos(2 * pi * ph)), lean=7 * k, side=-lead * 3.2 * k * cos(pi * ph), nod=-3 * k + 2 * k * cos(2 * pi * ph + .6), tilt=lead * 2.2 * k * cos(pi * ph + .5))
        self.acts.append(f)
        self.walks = getattr(self, 'walks', []) + [(t0, t1, T, lead)]
        if mood:
            self.feel(t0, mood)
        return self

    def hop(self, t, height=.45, to=None, heavy=1., crouch=.24, arms='out'):
        """crouch, jump, land. t is when he starts to crouch. The landing is at t + crouch + the time in the air (about .5 for a height of .45).
        to: land somewhere else. heavy: how hard he lands (puff, sound, camera)"""
        air = 2 * math.sqrt(2 * height / 15.)
        t1, t2 = t + crouch, t + crouch + air
        self.hops.append((t1, t2, height))
        if to is not None:
            a, b = self._spot2(t), spot3(to)
            self.legs_.append(dict(t0=t1, t1=t2, a=a, b=b, jump=False, air=True))
            w = self.face_way[-1][1]
            for s in (-1, 1):
                x, y = self._stance(s, b, w)
                self._foot(s, t1, t2, x, y, w + s * 11, 0., b.z)
        K = [(t, 0), (t + crouch * .78, 1, 'out'), (t1, -.25, 'in'), (t1 + air * .25, -.10), (t2 - .05, .05), (t2 + .055, 1.02 * min(1.2, .55 + heavy * .45), 'out'), (t2 + .24, -.12), (t2 + .40, 0)]
        S = [(t, 1), (t + crouch * .78, .88, 'out'), (t1 + .02, 1.14, 'in'), (t1 + air * .5, 1.02), (t2 - .02, 1.08), (t2 + .055, .80 + .05 * (1 - heavy), 'out'), (t2 + .19, 1.06), (t2 + .34, 1)]
        N = [(t, 0), (t + crouch * .7, 12), (t1, -12), (t1 + air * .5, -4), (t2, 4), (t2 + .08, 17), (t2 + .26, -5), (t2 + .42, 0)]
        end = t2 + .45
        k = min(1., .42 + height * 1.3)                                                    # a small hop is a small landing
        self.acts.append(lambda u: dict(crouch=k * track(u, *K), squash=1 + k * (track(u, *S) - 1), nod=k * track(u, *N), lean=k * track(u, *N) * .55) if t <= u <= end else {})
        if arms:
            self.hand(t, 'droop', 'both', .16).hand(t1 - .03, arms, 'both', .15)._after(t1 - .03, t2 + .02, 'droop', 'both', .09)._after(t1 - .03, t2 + .24, 'rest', 'both', .22)
        if heavy > 0:
            self.film.sound('hop', t1, .28).sound('thud', t2, min(1, .5 * heavy + .15))
            self.film.puff(t2 - .01, lambda_spot(self, t2), amount=round(5 + 3 * heavy), spread=.34 + .12 * heavy, size=.062 + .02 * heavy)
            self.film.bump(t2, .5 * heavy)
        self.landed = t2
        return self

    def look(self, t, at='camera', dur=.26):
        """turn his head to a Thing, a place, 'camera' or 'ahead'"""
        if t <= 0:
            self.looks = [(-9., at, .01)]
        else:
            self.looks.append((t, at, dur))
        return self

    def feel(self, t, mood, dur=.10):
        """calm, neutral, focus, strain, wow, happy, proud, sad, worried, annoyed, angry, asleep, smirk, curious"""
        if mood not in faces.MOODS:
            raise SystemExit(f"He can't feel '{mood}'. Pick one of: {', '.join(faces.MOODS)}")
        if t <= 0:
            self.moods = [(-9., mood, .01)]
        else:
            self.moods.append((t, mood, dur))
        return self

    def hand(self, t, where, which='both', dur=.25, offset=(0, 0, 0)):
        """put his hands somewhere: rest, hips, up, out, ask, chin, chest, front, droop, fists, overhead"""
        for s in SIDES[which]:
            self._give(s, t, where, V(offset), dur)
        return self

    def _give(self, s, t, kind, data, dur):
        """a new job for one hand. At 0 it's how he starts"""
        if t <= 0:
            self.hands[s] = [(-9., kind, data, .01)] + [e for e in self.hands[s] if e[0] > 0]
        else:
            self.hands[s].append((t, kind, data, dur))

    def _after(self, t0, t, where, which='both', dur=.25):
        """what his hands do by themselves when a move is over, like coming down after a jump. It's dropped when he was given something else to do since t0"""
        for s in SIDES[which]:
            e = (t, where, V(), dur)
            self.hands[s].append(e)
            self.auto[s].append((t0, e))
        return self

    def touch(self, t, thing, spot=(0, 0, 0), side=(0, -1, 0), which='right', fingers=(0, 0, 1), dur=.3):
        """lay a hand on something. spot: where on the thing, side: which way that surface looks (both in the thing's own units)"""
        for s in SIDES[which]:
            self._give(s, t, 'touch', (thing, V(spot), V(side), V(fingers)), dur)
        return self

    def point(self, t, at, which='right', dur=.25):
        """point at a Thing or a place"""
        for s in SIDES[which]:
            self._give(s, t, 'point', at, dur)
        return self

    def wave(self, t0, t1, which='right'):
        for s in SIDES[which]:
            self._give(s, t0, 'wave', t0, .3)
        return self._after(t0, t1, 'rest', which, .3)

    def hold(self, thing, t0, t1=None, which='right', grip=(0, 0, 0)):
        """carry something from a second on. It stays upright like a cup, turns when he turns, and goes where his hand goes.
        grip: the place on the thing that lies in his palm. thing.turn(...) still tips it, for pouring or spraying"""
        s, g, before = SIDES[which][0], V(grip), thing.fn
        self.carries.append(thing)
        def f(t):
            if t < t0:
                return before(t) if before else (thing.parent.at(t) @ thing.local(t) if thing.parent else thing.local(t))
            if t1 is not None and t >= t1:                                                # he let go: it stays there, and its next move starts there
                L, K = thing.local(t), thing.keys['loc']
                u = next((ease((t - a[0]) / max(1e-6, b[0] - a[0]), b[2]) for a, b in zip(K, K[1:]) if b[0] > t1 + 1e-6 and a[1] != b[1]), 0.)
                L.translation += (f(t1 - 1e-4).translation - thing.local(t1).translation) * (1 - u)
                return L
            way = Matrix.Rotation(rad(track(t, *self.face_way) - track(t0, *self.face_way)), 4, 'Z')
            L = way @ thing.local(t)
            H = self.hand_matrix(s, t)
            palm = H @ V((0, .01, PALM))
            L.translation = palm - L.to_3x3() @ g
            return L
        thing.drive(f)
        return self

    def cheer(self, t, dur=1.2, hops=2):
        """arms up, little jumps"""
        self.feel(t, 'happy').hand(t, 'up', 'both', .2)
        d = dur / max(1, hops)
        for k in range(hops):
            self.hop(t + k * d, height=.16, heavy=.25, crouch=.14, arms=None)
        return self

    def sigh(self, t, dur=1.2):
        """give up for a moment: everything hangs"""
        self.feel(t, 'sad').hand(t, 'droop', 'both', .35)
        self.acts.append(lambda u: {k: v * track(u, (t, 0), (t + .45, 1), (t + dur, 1), (t + dur + .3, 0)) for k, v in dict(crouch=.42, lean=10, nod=17).items()} | dict(squash=1 - .05 * track(u, (t, 0), (t + .45, 1), (t + dur, 1), (t + dur + .3, 0))) if t <= u <= t + dur + .3 else {})
        self.film.sound('sad', t + .1, .35)
        return self

    def think(self, t, dur=1.):
        """a hand on his chin, head to one side"""
        self.hand(t, 'chin', 'right', .28).hand(t, 'chest', 'left', .28)
        self.acts.append(lambda u: dict(tilt=10 * track(u, (t, 0), (t + .3, 1), (t + dur, 1), (t + dur + .25, 0)), nod=-4 * track(u, (t, 0), (t + .3, 1), (t + dur, 1), (t + dur + .25, 0))) if t <= u <= t + dur + .25 else {})
        return self._after(t, t + dur, 'rest')

    def idea(self, t):
        """his antenna lights up"""
        self.feel(t, 'wow').light(t, t + 1.4)
        self.acts.append(lambda u: dict(crouch=track(u, (t, 0), (t + .08, .3), (t + .2, -.35), (t + .5, 0)), squash=track(u, (t, 1), (t + .08, .94), (t + .2, 1.07), (t + .45, 1))) if t <= u <= t + .5 else {})
        self.film.sound('ding', t + .05, .6)
        return self

    def light(self, t0, t1):
        """the ball on his antenna glows"""
        self.lit.append((t0, t1))
        return self

    def shrug(self, t, dur=.9):
        self.hand(t, 'ask', 'both', .2)._after(t, t + dur, 'rest')
        self.acts.append(lambda u: dict(crouch=-.12 * track(u, (t, 0), (t + .18, 1), (t + dur, 1), (t + dur + .2, 0)), tilt=8 * track(u, (t, 0), (t + .2, 1), (t + dur, 1), (t + dur + .2, 0))) if t <= u <= t + dur + .2 else {})
        return self

    def strain(self, t0, t1):
        """push, pull or lift as hard as he can, and shake"""
        self.feel(t0, 'strain')
        def f(u):
            if not t0 <= u <= t1:
                return {}
            k = min(1, (u - t0) / .2, (t1 - u) / .15)
            return dict(crouch=.35 * k + .05 * k * sin(u * 52), side=1.0 * k * sin(u * 61), tilt=1.6 * k * sin(u * 71), squash=1 + .03 * k * sin(u * 9))
        self.acts.append(f)
        for a in range(int((t1 - t0) / .32)):
            self.sweat(t0 + .15 + a * .32, 1 if a % 2 else -1)
        return self

    def hello(self, t, mood='happy'):
        """only for a picture: whatever he was doing at this second, he stops, looks at us, grins and waves. Gives back where the camera goes"""
        _, on, top = [g for g in self.ground if g[0] <= t + 1e-6][-1]
        p = self._spot2(t)
        self.ground, self.legs_, self.feet = [(0., on, top)], [], {-1: [], 1: []}
        self.acts, self.hops, self.extra_up, self.auto = [], [], [], {-1: [], 1: []}
        self.looks, self.moods = [(-9., 'camera', .01)], [(-9., mood, .01)]
        self.hands = {SIDES['left'][0]: [(-9., 'hips', V(), .01)], SIDES['right'][0]: [(-9., 'up', V(), .01)]}
        self.stand(0, at=p, facing=6)
        self._memo.clear(); self._hmemo.clear()
        hat = max(0., self.tall + self.antenna - .48)                                      # a tall hat needs more room
        q = self.spot(t)
        return dict(look=q + V((-.03, 0, .40 + hat * .30)), dist=3.55 + hat * 1.1, yaw=10, high=13, lens=50, blur=1.1, focus=None, roll=0)

    def posture(self, t0, t1, fade=.2, **amount):
        """hold a posture. crouch: 1 is deep, lean: degrees forward, side: degrees to his left, nod: chin down, tilt: head to his left, squash: 1.1 is tall, .9 is flat"""
        def f(u):
            if not t0 <= u <= t1 + fade:
                return {}
            k = min(ease((u - t0) / fade), 1 - ease((u - t1) / fade))
            return {a: (1 + (v - 1) * k if a == 'squash' else v * k) for a, v in amount.items()}
        self.acts.append(f)
        return self

    def lift_off(self, t0, t1, height):
        """leave the ground a little, like on a ride that drops away under him"""
        self.extra_up.append(lambda u: height * sin(pi * (u - t0) / (t1 - t0)) ** 1.0 if t0 < u < t1 else 0.)
        return self

    def hang(self, t0, t1, thing, grip=(0, 0, 0), land=None, floor=0.):
        """hold on to something with both hands and go where it goes: a rope, a hook, a squeegee. grip: where on the thing.
        He jumps up by himself and grabs it at t0 (at 0 he's already hanging there). When it brings him down, he lands and keeps holding it.
        At t1 he lets go and stands at land=(x, y)"""
        from .film import Thing
        g = V(grip)
        def feet(t):
            p = thing.at(t) @ g + V((sin((t - t0) * 7) * .05 * math.exp(-max(0, t - t0) * .9), -.10, -1.03))
            return V((p.x, p.y, max(floor, p.z)))
        low = Thing(self.film, empty(self.name + ' hangs'), name=self.name + ' hangs').drive(lambda t: Matrix.Translation(feet(t)))
        if t0 > .7:                                                                        # the jump up
            a, up = t0 - .34, .34
            G, here, b = self.ground_at(a), self._spot2(a), feet(t0)
            q = G.inverted() @ b
            high = b.z - (G @ V((q.x, q.y, here.z))).z
            self.legs_.append(dict(t0=a, t1=t0, a=here, b=V((q.x, q.y, here.z)), jump=False, air=True))
            for s in (-1, 1):
                x, y = self._stance(s, V((q.x, q.y)), self.face_way[-1][1])
                self._foot(s, a, t0, x, y, self.face_way[-1][1] + s * 11, 0., here.z)
            self.extra_up.append(lambda t: high * (1 - (1 - (t - a) / up) ** 2) if a <= t < t0 else 0.)
            C = [(a - .24, 0), (a - .05, 1.1, 'out'), (a, -.25, 'in'), (t0 + .1, 0)]
            self.acts.append(lambda u: dict(crouch=track(u, *C), squash=1 - .11 * track(u, *C), nod=9 * track(u, *C)) if a - .24 <= u <= t0 + .1 else {})
            self.hand(a - .24, 'droop', 'both', .15).hand(a - .02, 'overhead', 'both', .2)
            self.film.sound('hop', a, .28)
        else:
            self.stand(t0, at=(0, 0), on=low)
        self.stand(t0, at=(0, 0), on=low)
        for s in (-1, 1):
            self._give(s, t0, 'touch', (thing, g + V((s * .10, 0, 0)), V((0, -1, 0)), V((0, 0, 1))), .08)
        down = next((q for q in (t0 + (t1 - t0) * k / 200 for k in range(201)) if feet(q).z <= floor + 1e-4), None)
        if down is not None and feet(t0).z > floor + .1:                                   # the landing
            D = [(down, 0), (down + .07, .9, 'out'), (down + .26, 0)]
            self.acts.append(lambda u: dict(crouch=track(u, *D), squash=1 - .14 * track(u, *D)) if down <= u <= down + .26 else {})
            self.film.sound('thud', down, .55).bump(down, .6).puff(down, feet(down), 6, .4, .07)
        self._after(t0, t1, 'rest')
        e = feet(t1)
        self.stand(t1, at=land if land is not None else (e.x, e.y), on=None, top=floor)
        return self

    def sweat(self, t, side=1):
        m = self.film.paint('liquid', '#38B0FF')
        o = lathe('sweat', [(0, -1), (.42, -.90), (.72, -.62), (.80, -.28), (.66, .12), (.38, .60), (.14, 1.05), (0, 1.35)], m, 24, sub=1)
        from .film import Thing
        r = self.film.rnd
        a, b, c = r.uniform(.27, .33), r.uniform(.9, 1.3), r.uniform(1.1, 1.45)
        def f(u):
            w = u - t
            M = self.head_matrix(t)
            p = M @ V((side * a, -.05, .47)) + V((side * b * w, -.35 * w, c * w - 2.9 * w * w))
            d = V((side * b, -.35, c - 5.8 * w))
            k = max(1e-4, .040 * ease(min(1, w / .1), 'back') * (1 - ease((w - .33) / .14)))
            return Matrix.Translation(p) @ (-d).to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((k, k, k, 1))
        th = Thing(self.film, o).drive(f)
        th.shown = [(t, True), (t + .48, False)]
        return self

    def wear(self, what, color=None, backwards=False):
        """something for his job: 'hard hat', 'chef hat', 'cap', 'crown', 'glasses', 'bow tie'. backwards=True turns a cap around. Anything else: build it with parent=he.head,
        where the top of his head is at z=.48, his face at y=-.23 and his ears at x=-.37 and .37"""
        f, H, T, Z = self.film, self.head, self.torso, HEAD_UP
        toy = lambda c, r=.35: f.look.toy(f'{self.name} {what} {c}', c, r)
        self.tall, self.antenna = {'hard hat': (.64, .125), 'chef hat': (.73, .17), 'cap': (.61, .10), 'crown': (.66, .02)}.get(what, (self.tall, self.antenna))
        if what == 'hard hat':
            m = toy(color or '#FFD21F', .25)
            lathe('hat', [(.262, -.01), (.258, .03), (.235, .09), (.18, .145), (.09, .175), (0, .18)], m, 48, (0, 0, Z + .190), parent=H, sub=1).scale = (1.12, .96, 1)
            lathe('hat', [(.24, -.014), (.315, -.014), (.327, 0), (.315, .014), (.24, .014)], m, 48, (0, -.02, Z + .190), parent=H).scale = (1.10, .98, 1)
            box('hat', (.075, .40, .05), (0, 0, Z + .352), m, .022, parent=H)
        elif what == 'chef hat':
            m = toy(color or '#FFFFFF', .75)
            lathe('hat', [(.215, 0), (.222, .01), (.222, .09), (.20, .10)], m, 48, (0, 0, Z + .200), parent=H, sub=1).scale = (1.15, .95, 1)
            bumps = [ball('p', .118, (cos(a) * .175, sin(a) * .145, Z + .335), m, (1, 1, .85), 24) for a in (2 * pi * k / 7 for k in range(7))] + [ball('p', .18, (0, 0, Z + .355), m, (1.1, .95, .66), 28)]
            melt('hat', bumps, m, .014, 10, H)
        elif what == 'cap':
            m = toy(color or f.color)
            lathe('cap', [(.262, -.01), (.258, .04), (.235, .09), (.18, .135), (.09, .160), (0, .165)], m, 48, (0, 0, Z + .185), parent=H, sub=1).scale = (1.10, .96, 1)
            o = prism('cap', rounded([(-.215, 0), (.215, 0), (.17, .21), (-.17, .21)], .09, 6), .028, m, .012, (0, -.20, Z + .195), (0, 0, 180), H, axis='z')
            o.rotation_euler = (rad(8), 0, rad(180))
            if backwards:
                o.location.y, o.rotation_euler = -o.location.y, (rad(-8), 0, 0)
        elif what == 'crown':
            m = toy(color or '#F8BE2E', .18)
            v, F, n = [], [], 60
            for k in range(n):
                a, q = 2 * pi * k / n, (k % 12) / 12
                top = .085 + .085 * abs(1 - 2 * q)
                for r, z in ((.215, 0), (.225, top), (.205, top), (.195, 0)):
                    v.append((r * cos(a) * 1.08, r * sin(a) * .95, Z + .215 + z))
            for k in range(n):
                j = (k + 1) % n
                F += [(4 * k + i, 4 * j + i, 4 * j + (i + 1) % 4, 4 * k + (i + 1) % 4) for i in range(4)]
            mesh('crown', v, F, m, False, H)
            for k in range(5):
                a = 2 * pi * k / 5
                ball('jewel', .022, (cos(a) * .225 * 1.08, sin(a) * .225 * .95, Z + .215 + .185), toy('#E5483B', .15), seg=16, parent=H)
        elif what == 'glasses':
            m = toy(color or '#22272E', .25)
            for s in (-1, 1):
                lathe('glasses', [(.078, -.012), (.098, -.012), (.102, 0), (.098, .012), (.078, .012), (.074, 0), (.078, -.012)], m, 40, (s * .105, -.262, Z + .005), (90, 0, 0), H)
                o = tube('glasses', 6, .011, m, H, 6)
                set_tube(o, [(s * (.20 + .125 * u), -.258 + .25 * u ** 1.5, Z + .02) for u in (k / 5 for k in range(6))])
            o = tube('glasses', 6, .011, m, H, 6)
            set_tube(o, [(-.03 + .06 * u, -.268, Z + .012 + .01 * sin(pi * u)) for u in (k / 5 for k in range(6))])
        elif what == 'bow tie':
            m = toy(color or '#E5483B')
            for s in (-1, 1):
                loft('tie', [(.0, .020, .018, 2.4), (.05, .045, .022, 2.6), (.10, .052, .020, 2.8), (.112, .030, .012, 2.6), (.115, 0)], m, 'z', 24, 1, T, (0, 0, 0)).matrix_local = Matrix.Translation((0, -.150, .238)) @ Matrix.Rotation(rad(90 * s), 4, 'Y')
            ball('tie', .026, (0, -.155, .238), m, (1, .8, 1.1), 20, T)
        else:
            raise SystemExit(f">> He can't wear '{what}'. Pick one of: hard hat, chef hat, cap, crown, glasses, bow tie. Or build it with parent=he.head")
        return self

    # ================================================================ where everything is at a second
    def _stance(self, s, p, w):
        a = rad(w)
        return p.x + cos(a) * s * .088 + sin(a) * .0, p.y + sin(a) * s * .088

    def _foot(self, s, t0, t1, x, y, w, up, z=0.):
        last = self.feet[s][-1]
        t0 = max(t0, last['t1'])
        self.feet[s].append(dict(t0=t0, t1=max(t1, t0 + .05), x=x, y=y, z=z, w=turn_short(last['w'], w), up=up, jump=False))
        if up > 0 and self.steps_heard:
            self.film.sound('step', max(t1, t0 + .05), .22, 1. if s > 0 else .92)

    def _spot2(self, t):
        """where he is on his ground: x, y"""
        q = [g for g in self.legs_ if g['t0'] <= t + 1e-6][-1]
        if q['jump'] or t >= q['t1']:
            return q['b'].copy()
        u = (t - q['t0']) / (q['t1'] - q['t0'])
        if q.get('air'):
            return q['a'].lerp(q['b'], u)
        r = min(.5, .16 / (q['t1'] - q['t0']))                                            # speeds up, walks evenly, slows down
        e = u * u / (2 * r) if u < r else u - r / 2 if u < 1 - r else (1 - r) - (1 - u) ** 2 / (2 * r)
        return q['a'].lerp(q['b'], e / (1 - r))

    def ground_at(self, t):
        """the matrix of what he stands on"""
        _, on, top = [g for g in self.ground if g[0] <= t + 1e-6][-1]
        M = on.at(t) if on is not None else Matrix.Identity(4)
        return M @ Matrix.Translation((0, 0, top))

    def height(self, t):
        h = sum(4 * h * ((t - a) / (b - a)) * (1 - (t - a) / (b - a)) for a, b, h in self.hops if a < t < b)
        return h + sum(f(t) for f in self.extra_up)

    def spot(self, t, p=(0, 0, 0)):
        """where he stands in the world, plus p. The camera and the puffs use this"""
        q = self._spot2(t)
        return self.ground_at(t) @ V((q.x, q.y, q.z)) + V((0, 0, self.height(t))) + V(p)

    def _posture(self, t):
        q = dict(crouch=0., lean=0., side=0., nod=0., tilt=0., squash=1.)
        for f in self.acts:
            for k, v in f(t).items():
                if k == 'squash':
                    q[k] *= v
                else:
                    q[k] += v
        L = self.film.real(self.film.length)
        b = sin(2 * pi * self.film.real(t) / (L / max(1, round(L / 2.6)) if self.film.loop else 2.6))   # he breathes, also while everybody waits
        q['squash'] *= 1 + .006 * b
        return q

    def body(self, t):
        """(matrix of his body, his posture)"""
        k = round(t, 5)
        if k in self._memo:
            return self._memo[k]
        q = self._posture(t)
        G = self.ground_at(t)
        w = track(t, *self.face_way)
        up = (V((0, 0, 1)) * .8 + (G.to_3x3() @ V((0, 0, 1))).normalized() * .2).normalized()
        hip = STAND - .095 * q['crouch']
        p = self.spot(t) + up * max(.085, hip)
        sq = max(.6, min(1.35, q['squash']))
        M = Matrix.Translation(p) @ V((0, 0, 1)).rotation_difference(up).to_matrix().to_4x4() @ Matrix.Rotation(rad(w), 4, 'Z') @ Matrix.Rotation(rad(q['side']), 4, 'Y') @ Matrix.Rotation(rad(q['lean']), 4, 'X') @ Matrix.Diagonal((1 / math.sqrt(sq), 1 / math.sqrt(sq), sq, 1))
        self._memo[k] = (M, q, w)
        return self._memo[k]

    def _aim(self, t, target, w, eye):
        """which way his head has to turn to see it: yaw, nod"""
        if target == 'ahead':
            return w, 0.
        p = self.film.camera_at(t)[0] if isinstance(target, str) and target == 'camera' else target.spot(t) if hasattr(target, 'spot') else target(t) if callable(target) else V(target)
        d = V(p) - eye
        return turn_short(w, deg(math.atan2(d.x, -d.y))), -deg(math.asin(max(-1, min(1, d.z / max(1e-4, d.length)))))

    def _gaze(self, t):
        M, q, w = self.body(t)
        eye = M @ V((0, 0, .300 + HEAD_UP))
        i = max(k for k, l in enumerate(self.looks) if l[0] <= t + 1e-6)
        y1, n1 = self._aim(t, self.looks[i][1], w, eye)
        e = 1.
        if i:
            e = ease((t - self.looks[i][0]) / self.looks[i][2], 'back') if t < self.looks[i][0] + self.looks[i][2] else 1.
            if e != 1.:
                y0, n0 = self._aim(t, self.looks[i - 1][1], w, eye)
                y1a, n1a = y1, n1
                y1, n1 = y0 + (turn_short(y0, y1) - y0) * e, n0 + (n1 - n0) * e
                lead = (turn_short(y1, y1a) - y1, n1a - n1)
            else:
                lead = (0, 0)
        else:
            lead = (0, 0)
        y, n = max(w - 82, min(w + 82, y1)), max(-40, min(36, n1))
        hy, hn = w + (y - w) * .86, n * .78                                                # the head does most of it, the eyes do the rest
        lx, ly = ((y - hy) + .35 * lead[0]) * 1.25, -((n - hn) + .35 * lead[1]) * 1.4
        return hy, hn, max(-44, min(44, lx)), max(-34, min(38, ly))

    def head_matrix(self, t):
        k = round(t, 5)
        if k not in self._hmemo:
            M, q, w = self.body(t)
            y, n, *_ = self._gaze(t)
            sq = 1 + (self._posture(self._since(t, .03))['squash'] - 1) * .45
            self._hmemo[k] = Matrix.Translation(M @ V((0, 0, .300))) @ Matrix.Rotation(rad(y), 4, 'Z') @ Matrix.Rotation(rad(n + q['nod']), 4, 'X') @ Matrix.Rotation(rad(q['tilt']), 4, 'Y') @ Matrix.Diagonal((1 / math.sqrt(sq), 1 / math.sqrt(sq), sq, 1))
        return self._hmemo[k]

    def foot_matrix(self, s, t):
        L = [q for q in self.feet[s] if q['t0'] <= t + 1e-6]
        q = L[-1]
        G = self.ground_at(t)
        h, tip = self.height(t), 0.
        if q['jump'] or t >= q['t1']:
            x, y, z, w, up = q['x'], q['y'], q['z'], q['w'], 0.
        else:
            a = L[-2]
            u = max(0., min(1., (t - q['t0']) / (q['t1'] - q['t0'])))
            e = ease(u) if q['up'] else u
            x, y, z, w = (a[k] + (q[k] - a[k]) * e for k in 'xyzw')
            up = q['up'] * sin(pi * u ** .85)
            tip = 24 * sin(2 * pi * min(1, u * 1.05)) * (1 if u < .5 else .6) * min(1, q['up'] / .05)
        if h > .02:
            tip -= 26 * min(1, h / .2)                                                     # in the air his toes hang down
        M = G @ Matrix.Translation((x, y, z + up)) @ Matrix.Rotation(rad(w), 4, 'Z')
        M = Matrix.Translation((0, 0, h * .97)) @ M
        return M @ Matrix.Translation((0, -.08, 0)) @ Matrix.Rotation(rad(tip), 4, 'X') @ Matrix.Translation((0, .08, 0))

    def _since(self, t, lag):
        """a moment ago, but never before the last time he was suddenly somewhere else"""
        return max([0., t - lag] + [q['t0'] for q in self.legs_ if q['jump'] and q['t0'] <= t + 1e-6])

    def _by_body(self, t, s, at, fingers, palm, lag=.03):
        M = self.body(self._since(t, lag))[0]
        m = lambda q: V((q[0] * s, q[1], q[2]))
        R = M.to_3x3().normalized()
        return aim(M @ m(at), R @ m(fingers), R @ m(palm))

    def _hand_pose(self, s, ev, t):
        _, kind, data, _ = ev
        if kind in HANDS:
            at, fi, pa = HANDS[kind]
            at = V(at) + (data if isinstance(data, V) else V())
            if kind == 'rest':
                sw = 0.
                for t0, t1, T, lead in getattr(self, 'walks', []):
                    if t0 <= t <= t1:
                        sw = s * lead * cos(pi * (t - t0) / T) * min(1, (t - t0) / .15, (t1 - t) / .15)
                at = at + V((0, .11 * sw, .012 * abs(sw)))
                fi = (fi[0], fi[1] + .45 * sw, fi[2])
            return self._by_body(t, s, at, fi, pa, .045 if kind in ('rest', 'droop') else .02)
        if kind == 'wave':
            a = 24 * sin(2 * pi * (t - data) * 1.9)
            return self._by_body(t, s, (.50 + .10 * sin(rad(a)), -.10, .50), (sin(rad(8 + a)), -.05, cos(rad(8 + a))), (0, -1, .05))
        if kind == 'point':
            M = self.body(t)[0]
            sh = M @ V((s * .182, .004, .216))
            p = data.spot(t) if hasattr(data, 'spot') else V(data)
            d = (p - sh).normalized()
            return aim(sh + d * .46, d, V((0, 0, -1)) if abs(d.z) < .8 else M.to_3x3() @ V((0, 1, 0)))
        if kind == 'touch':
            thing, spot, side, fingers = data
            M = thing.at(t)
            R = M.to_3x3().normalized()
            n = (R @ side).normalized()
            return aim(M @ spot + n * PALM, R @ fingers, -n)
        raise SystemExit(f"His hands can't do '{kind}'. Pick one of: {', '.join(HANDS)}")

    def hand_matrix(self, s, t):
        L = self.hands[s]
        i = max(k for k, e in enumerate(L) if e[0] <= t + 1e-6)
        H = self._hand_pose(s, L[i], t)
        u = (t - L[i][0]) / max(1e-3, L[i][3])
        if i and u < 1:
            H0 = self._hand_pose(s, L[i - 1], t)
            H = blend(H0, H, ease(u))
            R = self.body(t)[0].to_3x3().normalized()
            H.translation += R @ V((s * .07, -.02, 0)) * sin(pi * u)                       # round the outside, not through his belly
        return H

    # ================================================================ every frame
    def settle(self):
        """puts everything he was told in the right order"""
        self.moods.sort(key=lambda q: q[0]); self.looks.sort(key=lambda q: q[0])
        for s in (-1, 1):
            mine = [e for _, e in self.auto[s]]
            for t0, e in self.auto[s]:
                if any(t0 + 1e-3 < o[0] <= e[0] and o is not e and o not in mine for o in self.hands[s]):
                    self.hands[s] = [o for o in self.hands[s] if o is not e]
            self.auto[s] = []
            self.hands[s].sort(key=lambda q: q[0]); self.feet[s].sort(key=lambda q: (q['t0'], q['t1']))
        cuts = [q['t0'] for q in self.legs_ if q['jump'] and q['t0'] > 0]                  # what starts on a cut is there at once, nothing glides in from the last shot
        now = lambda L: [(e[0] - .002, *e[1:-1], .001) if any(abs(e[0] - c) < .0015 for c in cuts) else e for e in L]
        self.looks, self.moods = now(self.looks), now(self.moods)
        for s in (-1, 1):
            self.hands[s] = now(self.hands[s])
        self._memo.clear(); self._hmemo.clear()
        return self

    def prepare(self, times):
        n = len(times)
        self.settle()
        r, t, self.blinks = random.Random(11), 1.1, []                                     # he blinks now and then, and when he turns his head far
        while t < self.film.real(self.film.length) - (.2 if self.film.loop else 0):
            self.blinks.append(t); t += r.uniform(1.7, 3.6)
        states = []
        for t in times:
            i = max(k for k, m in enumerate(self.moods) if m[0] <= t + 1e-6)
            e1, m1 = faces.MOODS[self.moods[i][1]]
            e0, m0 = faces.MOODS[self.moods[i - 1][1]] if i else (e1, m1)
            u = ease((t - self.moods[i][0]) / self.moods[i][2])
            te = tm = u
            if e1 in ('open', 'wide', 'half', 'focus', 'sad'):
                T = self.film.real(t)
                for b in self.blinks:
                    if b <= T < b + .16 and u >= 1:
                        q = (T - b) / .16
                        e0, te = ('shut', ease((q - .55) / .45)) if q > .55 else (e1, 1 - ease(q / .35))
                        if q <= .55:
                            e0, e1, te = e1, 'shut', ease(q / .35)
            _, _, lx, ly = self._gaze(t)
            states.append((e0, e1, te, m0, m1, tm, lx, ly, t * 30))
        folder = os.path.join(self.film.work, f'{self.name} face')
        self.drawn = faces.write_faces(folder, states)
        im = self.face_tex
        im.image = bpy.data.images.load(os.path.join(folder, '0000.png'))
        im.image.source = 'SEQUENCE'
        im.image_user.frame_duration, im.image_user.frame_start, im.image_user.frame_offset, im.image_user.use_auto_refresh = n, 0, -1, True
        self._spring(times)

    def _spring(self, times):
        """the antenna is a ball on a springy wire: it lags behind his head and swings on"""
        p, v, step = None, V(), 1 / 240
        k, c = (2 * pi * 4.3) ** 2, 2 * .20 * 2 * pi * 4.3
        cuts = {round(q['t0'], 3) for q in self.legs_ if q['jump'] and q['t0'] > 0}
        self._wire = {}
        want = {}
        for f, t in enumerate(times):
            want.setdefault(round(t / step), []).append(f)
        for q in range(round(-.5 / step), round(max(times) / step) + 2):
            t = q * step
            H = self.head_matrix(max(0, t))
            a, up = H @ V((0, 0, HEAD_UP + .262 + self.antenna)), (H.to_3x3() @ V((0, 0, 1))).normalized()
            goal = a + up * STEM
            if p is None or any(abs(t - c0) < step for c0 in cuts):
                p, v = goal.copy(), V()
            v += ((goal - p) * k - v * c) * step
            p = p + v * step
            d = (p - a).normalized() * STEM
            if d.angle(up) > 1.1:
                d = up.lerp(d.normalized(), 1.1 / d.angle(up)).normalized() * STEM
            p = a + d
            for f in want.get(q, ()):
                self._wire[f] = (a.copy(), up.copy(), p.copy())

    def key(self, f, t):
        B, _, _ = self.body(t)
        H = self.head_matrix(t)
        for o in self.hidden if f == 0 else ():
            o.hide_render = True
        key_matrix(self.torso, f, B); key_matrix(self.head, f, H)
        for s in (-1, 1):
            Hm, Fm = self.hand_matrix(s, t), self.foot_matrix(s, t)
            key_matrix(self.hand_[s], f, Hm); key_matrix(self.foot_[s], f, Fm)
            set_tube(self.arm[s], self._arm(s, B, H, Hm, t), f); set_tube(self.leg[s], self._leg(s, B, Fm), f)
        a, up, p = self._wire.get(f) or self._wire[max(self._wire)]
        a = a - up * .02
        mid = a + up * (STEM * .62)
        set_tube(self.stem, [(a * (1 - u) ** 2 + mid * 2 * u * (1 - u) + p * u * u) for u in (k / 9 for k in range(10))], f)
        key_matrix(self.bulb, f, Matrix.Translation(p))
        on = max([min(ease((t - a_) / .12), 1 - ease((t - b_) / .3)) for a_, b_ in self.lit] or [0])
        e = bsdf(self.bulb_mat).inputs['Emission Strength']
        e.default_value = .12 + 1.15 * on
        e.keyframe_insert('default_value', frame=f)
        self.bulb_lamp.data.energy = 9 * on
        self.bulb_lamp.data.keyframe_insert('energy', frame=f)
        self.bulb_lamp.location = p + V((0, -.03, .05))
        self.bulb_lamp.keyframe_insert('location', frame=f)

    @staticmethod
    def _bend(a, b, l0, l1, hint):
        d = b - a
        k = max(abs(l0 - l1) + 1e-3, min(l0 + l1 - 1e-4, d.length))
        u = d.normalized()
        x = (l0 * l0 - l1 * l1 + k * k) / (2 * k)
        side = hint - u * hint.dot(u)
        side = side.normalized() if side.length > 1e-5 else u.orthogonal().normalized()
        return a + u * x + side * math.sqrt(max(0, l0 * l0 - x * x))

    @staticmethod
    def _soft(a, e, b, n, q=.5):
        """a limb as a soft tube: straight, one round bend, straight"""
        P, Q, out = a.lerp(e, 1 - q * .9), b.lerp(e, 1 - q * .9), []
        for i in range(n):
            t = i / (n - 1)
            if t < .22:
                out.append(a.lerp(P, t / .22))
            elif t > .78:
                out.append(Q.lerp(b, (t - .78) / .22))
            else:
                w = (t - .22) / .56
                out.append(P.lerp(e, w).lerp(e.lerp(Q, w), w))
        return out

    def _reach(self, s, t):
        L = self.hands[s]
        i = max(k for k, e in enumerate(L) if e[0] <= t + 1e-6)
        a = REACH.get(L[i][1], .30)
        return mix(REACH.get(L[i - 1][1], .30), a, ease((t - L[i][0]) / max(1e-3, L[i][3]))) if i else a

    def _arm(self, s, B, H, M, t):
        a, b = B @ SHOULDER[s], M @ V((0, -.078 * BIG, 0))
        R = B.to_3x3().normalized()
        high = max(0, min(1, (b.z - a.z) / .35 + .2))
        hint = V((s * .85, .55, -.35)).lerp(V((s, .05, -.1)), high)
        L = max(self._reach(s, t), (b - a).length * 1.03)
        P = self._soft(a, self._bend(a, b, L / 2, L / 2, R @ hint), b, 20)
        I, C, r = H.inverted(), V((0, 0, HEAD_UP)), .044                                   # an arm goes round his head, never through it
        out, hit = [], False
        for p in P:
            q = I @ p - C
            k = 1 - (abs(q.z) / (.234 + r)) ** 3 - (abs(q.y) / (.236 + r)) ** 3
            if k > 0 and q.x * s < (.322 + r) * k ** (1 / 3):
                q.x, hit = s * (.322 + r) * k ** (1 / 3), True
            out.append(H @ (q + C))
        if hit:
            for _ in range(6):
                out = [out[0]] + [(out[i - 1] + out[i] * 2 + out[i + 1]) / 4 for i in range(1, len(out) - 1)] + [out[-1]]
        return out

    def _leg(self, s, B, F):
        a, b = B @ HIP[s], F @ V((0, .006, .070))
        R = B.to_3x3().normalized()
        L = max(LEG, (b - a).length * 1.02)
        return self._soft(a, self._bend(a, b, L / 2, L / 2, R @ V((s * .75, -.9, .1))), b, 12)

    # ================================================================ how he's built
    def _build(self):
        f, c, n = self.film, self.colors, self.name
        toy = f.look.toy
        head = fade_color(toy(n + ' head', c['mid'], .26), [(0, c['low']), (.40, c['mid']), (.78, c['high']), (1, c['top'])], -.25, .25, (-.30, 0, .95))
        limb, deep = toy(n + ' limb', c['limb'], .28), toy(n + ' deep', c['deep'], .30)
        white = fade_color(toy(n + ' white', '#F3F7FF', .34), [(0, '#CFDCF8'), (.38, '#F1F5FF'), (1, '#FFFFFF')], .0, .24)
        glove, navy, gold = toy(n + ' glove', '#F8FAFF', .42), toy('robot navy', '#14294F', .35), toy('robot gold', '#FFC341', .24)
        lip = toy('robot lip', '#D7E6FF', .30)
        for m, k in ((head, .14), (limb, .12), (deep, .10), (white, .11), (glove, .14), (gold, .10)):
            self_light(m, k)
        T, H = self.torso, self.head = empty(n + ' body'), empty(n + ' head')
        torso = loft('torso', [(0, 0), (.001, .080, .066, 2.4), (.022, .142, .118, 2.6), (.066, .184, .150, 2.8), (.128, .198, .162, 2.9), (.190, .190, .155, 2.8),
                               (.238, .160, .130, 2.6), (.270, .112, .092, 2.4), (.284, .055, .045, 2.2), (.286, 0)], white, 'z', 32, 2, T)
        skin = self._on(torso)
        self._plate('badge', rounded([(-.094, -.066), (.094, -.066), (.094, .066), (-.094, .066)], .040), skin, .011, navy, T, (0, .142))
        self._plate('play', rounded([(-.026, -.037), (.040, 0), (-.026, .037)], .009), lambda x, z: skin(x, z) - .011, .011, gold, T, (0, .142))
        lathe('neck', [(.070, .262), (.074, .285), (.074, .315), (.066, .335)], navy, 40, parent=T)
        lathe('hips', [(0, -.030), (.060, -.026), (.098, -.004), (.110, .024), (.100, .040)], navy, 40, parent=T, sub=1).scale = (1.12, .92, 1)
        Z = HEAD_UP
        loft('head shell', [(-.150, .232, .150, 4.2), (-.206, .236, .154, 4.2), (-.229, .243, .161, 4.2), (-.238, .257, .175, 4.1), (-.231, .275, .193, 4.0), (-.204, .296, .212, 3.8),
                            (-.150, .313, .227, 3.6), (-.080, .322, .235, 3.4), (.0, .324, .237, 3.3), (.080, .316, .231, 3.1), (.150, .290, .211, 2.9), (.206, .234, .169, 2.7),
                            (.236, .140, .100, 2.4), (.246, 0)], head, 'y', 40, 2, H, (0, 0, Z))
        vis = raw_mat(n + ' glass', '#0E1B3D', .16, .0, spec=.6)
        loft('visor', [(-.232, 0), (-.2315, .080, .052, 2.6), (-.2275, .155, .101, 3.4), (-.219, .212, .138, 4.0), (-.206, .234, .152, 4.2), (-.165, .238, .156, 4.2)], vis, 'y', 40, 2, H, (0, 0, Z))
        loft('lip', [(-.196, .2330, .1510, 4.2), (-.2235, .2350, .1530, 4.2), (-.2285, .2395, .1575, 4.2), (-.2235, .2440, .1620, 4.2), (-.196, .2460, .1640, 4.2)], lip, 'y', 40, 2, H, (0, 0, Z))
        button = self_light(toy(n + ' button', c['top'], .28), .1)
        for s in (-1, 1):
            ball('shoulder', .053, SHOULDER[s], limb, parent=T)
            lathe('ear', [(0, .060), (.050, .060), (.066, .056), (.086, .046), (.096, .026), (.097, .0), (.090, -.02)], deep, 48, (s * .312, -.012, Z), (0, s * 90, 0), H, 1)
            lathe('ear button', [(0, .070), (.030, .069), (.043, .063), (.047, .052)], button, 48, (s * .312, -.012, Z), (0, s * 90, 0), H, 1)
        lathe('antenna foot', [(0, .034), (.012, .034), (.018, .026), (.034, .010), (.040, -.004)], navy, 40, (0, 0, Z + .234), parent=H, sub=1)
        self.stem = tube('stem', 10, .0095, navy)
        self.bulb_mat = raw_mat(n + ' bulb', '#FFB21F', .22, .8, glow=.12)
        self.bulb = ball('bulb', BALL, (0, 0, 0), self.bulb_mat)
        self.bulb_lamp = lamp((0, 0, 0), (0, 0, 1), .06, 0, '#FFCF5A', 'POINT')
        # the face: a strip of little pictures on the glass
        N, L = nodes(vis)
        tc, sp, cb, mp, face, back = (N.new('ShaderNode' + q) for q in ('TexCoord', 'SeparateXYZ', 'CombineXYZ', 'Mapping', 'TexImage', 'TexImage'))
        L.new(tc.outputs['Object'], sp.inputs[0]); L.new(sp.outputs[0], cb.inputs[0]); L.new(sp.outputs[2], cb.inputs[1]); L.new(cb.outputs[0], mp.inputs[0])
        mp.inputs['Location'].default_value, mp.inputs['Scale'].default_value = (.5, .5, 0), (1 / .48, 1 / .32, 1)
        path = os.path.join(f.work, 'glass.png')
        if not os.path.exists(path):
            faces.save_png(faces.glass(), path)
        back.image = bpy.data.images.load(path)
        for q in (back, face):
            q.extension = 'EXTEND'
            L.new(mp.outputs[0], q.inputs[0])
        b = bsdf(vis)
        L.new(back.outputs[0], b.inputs['Base Color']); L.new(face.outputs[0], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = 1.05
        self.face_tex = face
        # hands and feet
        self.hand_, self.foot_, self.arm, self.leg = {}, {}, {}, {}
        for s in (-1, 1):
            h = self.hand_[s] = empty(n + ' hand')
            self._glove(s, glove).parent = h
            ball('wrist', .0465, (0, -.070 * BIG, 0), navy, (1, .70, .92), parent=h)
            ball('arm end', .0420, (0, -.078 * BIG, 0), limb, parent=h)
            self.arm[s], self.leg[s] = tube('arm', 20, .0420, limb), tube('leg', 12, .0470, deep)
            q = self.foot_[s] = empty(n + ' foot')
            loft('shoe', [(.012, .060, .092, 2.5), (.016, .066, .099, 2.6), (.034, .0685, .102, 2.6), (.056, .062, .092, 2.5), (.076, .046, .066, 2.3), (.088, .024, .032, 2.1), (.090, 0)], limb, 'z', 32, 2, q, (0, -.030, 0))
            loft('sole', [(0, 0), (.0005, .058, .090, 2.5), (.004, .067, .100, 2.6), (.014, .0695, .1035, 2.6), (.020, .064, .097, 2.6), (.021, 0)], navy, 'z', 32, 1, q, (0, -.030, 0))

    @staticmethod
    def _on(o):
        """gives a function: how far forward the skin of this object is at (x, z)"""
        from mathutils.bvhtree import BVHTree
        bpy.context.view_layer.update()
        ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = ev.to_mesh()
        tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
        ev.to_mesh_clear()
        return lambda x, z: (tree.ray_cast(V((x, -2, z)), V((0, 1, 0)))[0] or V((0, 0, 0))).y

    @staticmethod
    def _plate(name, outline, skin, high, m, parent, mid, rings=((0, 1), (.55, 1), (.80, .98), (.92, .82), (.985, .45), (1.0, .0), (1.0, -.6))):
        """a raised badge that follows the skin under it"""
        v, f, n = [V((mid[0], skin(*mid) - high, mid[1]))], [], len(outline)
        for t, h in rings[1:]:
            for p, q in outline:
                x, z = mid[0] + p * t, mid[1] + q * t
                v.append(V((x, skin(x, z) - high * h, z)))
        f += [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)]
        for r in range(len(rings) - 2):
            a, b = 1 + r * n, 1 + (r + 1) * n
            f += [(a + k, a + (k + 1) % n, b + (k + 1) % n, b + k) for k in range(n)]
        return mesh(name, v, f, m, True, parent)

    @staticmethod
    def _glove(side, m):
        """a chunky mitten: soft fingers that melt together, and a thumb. Fingers along +y, palm toward +z"""
        parts = [ball('p', 1, (0, -.012, 0), m, (.054, .056, .029))]
        for x, y, a, l in ((-.031, .022, .10, .036), (0, .027, 0, .041), (.031, .022, -.10, .036)):
            parts.append(ball('p', 1, (x + sin(-a) * l * .3, y + l * .45, 0), m, (.0235, .024 + l * .62, .0265), rot=(0, 0, deg(a))))
        parts.append(ball('p', 1, (-side * .056, .002, .005), m, (.0205, .038, .0215), rot=(0, 0, deg(side * .72))))
        bpy.context.view_layer.update()
        v, f = [], []
        for o in parts:
            k = len(v)
            v += [o.matrix_world @ p.co for p in o.data.vertices]
            f += [tuple(k + i for i in p.vertices) for p in o.data.polygons]
            bpy.data.objects.remove(o)
        o = mesh('glove', v, f, m)
        r = o.modifiers.new('r', 'REMESH'); r.mode, r.voxel_size, r.use_smooth_shade = 'VOXEL', .004, True
        q = o.modifiers.new('q', 'SMOOTH'); q.factor, q.iterations = .5, 16
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        for p in me.vertices:                                                              # flat where things lie on it
            p.co *= BIG
            p.co.z = p.co.z if p.co.z < .020 * BIG else .020 * BIG + (p.co.z - .020 * BIG) * .45
        o.modifiers.clear(); o.data = me
        if not me.materials:
            me.materials.append(m)
        for p in me.polygons:
            p.use_smooth = True
        return o


class Part:
    """a part of him that other things can follow: he.head, he.middle"""
    def __init__(self, fn):
        self.fn = fn

    def spot(self, t, p=(0, 0, 0)):
        return self.fn(t) + V(p)


def lambda_spot(robot, t):
    """the place under his feet at one second, for puffs"""
    class Spot:
        def spot(self, _t, p=(0, 0, 0)):
            q = robot._spot2(t)
            return robot.ground_at(t) @ V((q.x, q.y, q.z)) + V(p)
    return Spot()
