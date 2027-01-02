"""Looks at the whole film the way a strict director would, without rendering it."""
import math
import bpy
from mathutils.bvhtree import BVHTree
from .basics import *


def say(*a):
    print('>>', *a, flush=True)


def _geometry(thing):
    """(tree, corners) of everything that belongs to a thing, in the thing's own units"""
    dg = bpy.context.evaluated_depsgraph_get()
    v, f = [], []
    for o in [thing.obj, *thing.obj.children_recursive]:
        if o.type not in ('MESH', 'FONT', 'CURVE'):
            continue
        M = Matrix.Identity(4)
        q = o
        while q is not thing.obj and q is not None:
            M = q.matrix_local @ M
            q = q.parent
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        k = len(v)
        v += [M @ p.co for p in me.vertices]
        f += [tuple(k + i for i in p.vertices) for p in me.polygons]
        ev.to_mesh_clear()
    if not v:
        return None, [V()]
    lo, hi = V([min(p[i] for p in v) for i in range(3)]), V([max(p[i] for p in v) for i in range(3)])
    return BVHTree.FromPolygons(v, f) if f else None, [V((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]


def _spans(times, bad, step, least=0.):
    """turns a list of bad moments into 'from a to b'"""
    out = []
    for t in times:
        if t in bad:
            if out and t - out[-1][1] <= step * 1.6:
                out[-1][1] = t
            else:
                out.append([t, t])
    return [(a, b) for a, b in out if b - a >= least]


def _project(film, t):
    """a function: a point in the world to its place in the picture, 0 to 1 from the left and from the top. None when it's behind us"""
    p, q, lens, *_ = film.camera_at(t)
    inv, w, h = q.inverted(), *film.shape
    sy = 36 / lens
    sx = sy * w / h
    def f(x):
        c = inv @ (V(x) - p)
        return None if c.z > -.01 else (.5 + c.x / -c.z / sx, .5 - c.y / -c.z / sy)
    return f


def run(film):
    from .robot import Robot, HEAD_UP
    step = 1 / 10
    times = [round(k * step, 4) for k in range(int(film.length / step) + 1) if k * step < film.length]
    found = 0
    for r in film.robots:
        r.settle()
    bpy.context.view_layer.update()
    geo = {}
    def g(th):
        if th not in geo:
            geo[th] = _geometry(th)
        return geo[th]

    # the shots
    S = film.shots
    if abs(S[0]['t0']) > .02:
        say(f'The first shot starts at {S[0]["t0"]:.1f}. It has to start at 0'); found += 1
    for a, b in zip(S, S[1:]):
        if abs(a['t1'] - b['t0']) > .02:
            say(f'There is a gap or an overlap between {a["name"]} (ends at {a["t1"]:.2f}) and {b["name"]} (starts at {b["t0"]:.2f})'); found += 1
    if S[-1]['t1'] < film.length - .02:
        say(f'The last shot ends at {S[-1]["t1"]:.1f}, but the film is {film.length:.1f} seconds long'); found += 1

    # is everything important in the picture, and big enough?
    used = [d[0] for r in film.robots for s in (-1, 1) for _, kind, d, _ in r.hands[s] if kind == 'touch'] + [c for r in film.robots for c in r.carries]
    watch = list(dict.fromkeys(list(film.robots) + film.watch + [u for u in used if hasattr(u, 'visible') and u.obj.children_recursive]))
    if not [w for w in film.watch if not isinstance(w, Robot)]:
        say('Tell me which things a stranger has to see to get it, and I watch them in every shot: film.keep_in_view(he, crate)'); found += 1
    for th in watch:
        out, small = set(), set()
        for t in times:
            f = _project(film, t)
            if isinstance(th, Robot):
                H, B = th.head_matrix(t), th.spot(t)
                pts = [H @ V((x, y, z)) for x in (-.33, .33) for y in (-.2, .2) for z in (.02, th.tall)] + [B]
            else:
                if not th.visible(t) or film.shot_at(t)['close']:
                    continue
                M = th.at(t)
                pts = [M @ c for c in g(th)[1]]
            q = [f(p) for p in pts]
            if None in q:
                out.add(t); continue
            x0, x1, y0, y1 = min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q)
            area = max(1e-6, (x1 - x0) * (y1 - y0))
            seen = max(0, min(x1, .99) - max(x0, .01)) * max(0, min(y1, .99) - max(y0, .01)) / area
            if seen < .72:
                out.add(t)
            elif isinstance(th, Robot) and y1 - y0 < .085:
                small.add(t)
        for a, b in _spans(times, out, step, .25):
            say(f'{th.name} is not fully in the picture from {a:.1f} to {b:.1f}. Fine for a close-up, but a stranger has to see it in the shots that explain the trick'); found += 1
        for a, b in _spans(times, small, step, 1.5):
            say(f'{th.name} is very small on a phone from {a:.1f} to {b:.1f}. Bring the camera closer'); found += 1

    # a single picture has no next shot that shows the rest, so nobody gets cut off at the edge
    if len(S) == 1 and film.length <= 5:
        t = film.length / 2
        f = _project(film, t)
        for th in watch:
            if isinstance(th, Robot):
                H = th.head_matrix(t)
                pts = [H @ V((x, 0, z)) for x, z in ((-.39, .25), (.39, .25), (-.28, .02), (.28, .02), (-.2, th.tall), (.2, th.tall))] + [m(s, t).translation for m in (th.hand_matrix, th.foot_matrix) for s in (-1, 1)]
            elif th.visible(t):
                pts = [th.at(t) @ c for c in g(th)[1]]
            else:
                continue
            q = [f(p) for p in pts if f(p)]
            sides = [w for w, over in (('left', any(p[0] < .008 for p in q)), ('right', any(p[0] > .992 for p in q)), ('top', any(p[1] < .008 for p in q)), ('bottom', any(p[1] > .992 for p in q))) if over]
            if sides:
                say(f'{th.name} is cut off at the {" and the ".join(sides)} of the picture. Move the camera back a little, or aim it more to that side'); found += 1

    # a loop has to end the way it began, or people see it jump
    if film.loop:
        a, b = 0., film.length - .001
        far = lambda P, Q: (P.translation - Q.translation).length > .02 or P.to_quaternion().rotation_difference(Q.to_quaternion()).angle > rad(2)
        off = [r.name for r in film.robots if any(far(m(a), m(b)) for m in (r.head_matrix, lambda t: r.hand_matrix(-1, t), lambda t: r.hand_matrix(1, t), lambda t: r.foot_matrix(-1, t)))]
        off += [th.name for th in film.things if th.visible(a) and th.visible(b) and far(th.at(a), th.at(b))]
        cam = film.camera_at(a), film.camera_at(b)
        if (cam[0][0] - cam[1][0]).length > .01:
            off.append('the camera')
        for name in dict.fromkeys(off):
            say(f'{name} is not back where it started at the end, so the loop will jump there'); found += 1

    for r in film.robots:
        # do we see his face?
        away = set()
        for t in times:
            H = r.head_matrix(t)
            eye = H @ V((0, -.2, HEAD_UP))
            if (film.camera_at(t)[0] - eye).normalized().dot((H.to_3x3() @ V((0, -1, 0))).normalized()) < .12:
                away.add(t)
        for a, b in _spans(times, away, step, 1.1):
            say(f'We only see the back of his head from {a:.1f} to {b:.1f}. Move the camera to the side he looks at, or let him look toward us'); found += 1
        # does an arm stretch?
        long = {}
        for t in sorted(set(times) | {round(q['t0'] + d, 4) for q in film.shots for d in (.001, .035, .07) if q['t0'] + d < film.length}):
            B = r.body(t)[0]
            for s in (-1, 1):
                d = (r.hand_matrix(s, t).translation - B @ V((s * .182, .004, .216))).length
                if d > .92:
                    long[t] = max(d, long.get(t, 0))
        if long:
            a, b, worst = min(long), max(long), max(long.values())
            say(f'His arm is {worst:.1f} long between {a:.1f} and {b:.1f}. It should be .4 to .7, so move him closer to what he touches' + ('. If it is right after a cut, give him his new hand pose at exactly that second' if b - a < .15 else '')); found += 1
        # is there something under his feet?
        air = set()
        for t in times:
            on = [q for q in r.ground if q[0] <= t + 1e-6][-1][1]
            if on is None or r.height(t) > .02 or g(on)[0] is None:
                continue
            c = g(on)[1]
            p = r._spot2(t)
            if not (min(q.x for q in c) - .03 <= p.x <= max(q.x for q in c) + .03 and min(q.y for q in c) - .03 <= p.y <= max(q.y for q in c) + .03):
                air.add(t)
        for a, b in _spans(times, air, step):
            on = [q for q in r.ground if q[0] <= (a + b) / 2 + 1e-6][-1][1]
            say(f'He stands next to the {on.name}, not on it, from {a:.1f} to {b:.1f}. If he got off it, say so with on=None'); found += 1

    # does anything go through anything?
    for a, b, allow in film.touching:
        if isinstance(b, Robot):
            a, b = b, a
        tree = g(b)[0]
        if tree is None:
            continue
        hit = set()
        for t in times:
            I = b.at(t).inverted()
            k = I.to_scale().x
            if isinstance(a, Robot):
                B, H = a.body(t)[0], a.head_matrix(t)
                balls = [(B @ V((0, 0, .14)), .17), (H @ V((0, 0, HEAD_UP)), .26)] + [(a.foot_matrix(s, t) @ V((0, -.03, .05)), .05) for s in (-1, 1)] + [(a.hand_matrix(s, t).translation, .035) for s in (-1, 1)]
            else:
                M = a.at(t)
                c = g(a)[1]
                balls = [(M @ q, .0) for q in c] + [(M @ (sum(c, V()) / 8), min((c[4] - c[0]).length, (c[2] - c[0]).length, (c[1] - c[0]).length) * .5)]
            for p, r_ in balls:
                q = I @ p
                n = tree.find_nearest(q)
                if n[0] is None:
                    continue
                inside = (q - n[0]).dot(n[1]) < 0
                if (inside and n[3] > allow) or (not inside and n[3] < r_ * k - allow - .02):
                    hit.add(t); break
        for s, e in _spans(times, hit, step):
            say(f'{a.name} goes through {b.name} from {s:.1f} to {e:.1f}. Look at it up close: look at={(s + e) / 2:.1f} big=1'); found += 1

    # do the words lie on top of something?
    from .cut import box_of
    letters = []
    for th in film.things:                                                                 # words that are part of the scene
        for o in th.own():
            if o.type == 'FONT':
                M, q = Matrix.Identity(4), o
                while q is not th.obj and q is not None:
                    M = q.matrix_local @ M
                    q = q.parent
                letters.append((th, o.data.body.replace('\n', ' '), [M @ V(c) for c in o.bound_box]))
    for (t0, t1, text), hook in [(c, False) for c in film.captions] + [(c, True) for c in film.hooks]:
        L, R_, T, B, _ = box_of(film, text, hook)
        hits = {}
        for t in [q for q in times if t0 <= q < t1]:
            f = _project(film, t)
            things = [(r.name, [r.head_matrix(t) @ V((x, 0, z)) for x in (-.3, .3) for z in (.0, r.tall)] + [r.foot_matrix(s, t).translation for s in (-1, 1)]) for r in film.robots]
            things += [(f'"{w}"', [th.at(t) @ c for c in C]) for th, w, C in letters if th.visible(t) and th.at(t).to_scale().x > .05]
            for name, pts in things:
                q = [f(p) for p in pts]
                if None in q:
                    continue
                x0, x1, y0, y1 = min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q)
                if x1 > 1.02 or x0 < -.02 or y1 - y0 < .008:
                    continue
                deep = min(B, y1) - max(T, y0)
                if min(R_, x1) - max(L, x0) > .015 and deep > .008:
                    hits.setdefault(name, []).append((t, (y1 - T if not hook else B - y0) + .012, film.camera_at(t)[3] * 36 / film.camera_at(t)[2]))
        for name, h in hits.items():
            if len(h) >= 3:
                up = max(q[1] * q[2] for q in h)
                say(f'The words "{text.replace(chr(10), " ")}" lie on top of {name} from {h[0][0]:.1f} to {h[-1][0]:.1f}. ' + (f'Make the z of what the camera looks at about {up:.2f} {"higher" if hook else "lower"} in that shot, or move one of them' if up < 1.2 else 'Move one of them')); found += 1

    # when everybody waits, is something still on its way?
    for t, _ in film.holds:
        a, b = max(0., t - .12), min(film.length - .01, t + .12)
        far = lambda P, Q: (P.translation - Q.translation).length > .05 or P.to_quaternion().rotation_difference(Q.to_quaternion()).angle > rad(4)
        late = [r.name for r in film.robots if (r.spot(a) - r.spot(b)).length > .05]
        late += [th.name for th in dict.fromkeys([w for w in film.watch if not isinstance(w, Robot)] + [q[1] for r in film.robots for q in r.ground if q[1] is not None]) if th.visible(t) and far(th.at(a), th.at(b))]
        if late:
            say(f'{late[0]} is still moving when everybody waits at {t:.1f}, so it goes in slow motion there. Hold a second when nothing is on its way'); found += 1

    # the words
    for a, b in zip(sorted(film.captions), sorted(film.captions)[1:]):
        if b[0] < a[1] - .02:
            say(f'Two captions overlap at {b[0]:.1f}: "{a[2]}" and "{b[2]}"'); found += 1
    for t0, t1, text in film.captions + film.hooks + film.tags:
        need = .5 + .22 * len(text.split())
        last = min(film.real(t1), film.real(film.length)) - film.real(t0)
        if last < need - .02:
            say(f'"{text.replace(chr(10), " ")}" is only there for {last:.1f} seconds. People need {need:.1f} to read it, slow readers more'); found += 1
    if film.word_size > 1.02:
        for text, hook in [(q[2], False) for q in film.captions] + [(q[2], True) for q in film.hooks]:
            if box_of(film, text, hook)[4] < (.036 if hook else .037) * film.word_size * .97:
                say(f'"{text.replace(chr(10), " ")}" can not get that big, it is as wide as the picture already. Use fewer words, or break it into more lines with \\n'); found += 1
    for t0, t1, text in film.captions:
        if len(text) > 34:
            say(f'This caption is long for a phone: "{text}"'); found += 1
    say('Nothing wrong that a computer can see. Now look at it yourself' if not found else f'{found} thing{"s" if found != 1 else ""} to look at')
    return found
