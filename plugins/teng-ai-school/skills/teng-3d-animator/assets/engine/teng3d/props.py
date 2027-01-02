"""Ready-made things. Each one gives back a Thing, so it can move: crate = film.crate(); crate.move(2, 3, to=(0, 0, 1))

Everything stands on its own bottom: a prop at z=0 touches the ground.
"""
from .basics import *
from .film import Film, Thing
from .looks import _see_through


def prop(fn):
    setattr(Film, fn.__name__, fn)
    return fn


@prop
def crate(film, size=(.98, .92, .88), at=(0, 0, 0), color='#F07A1F', label='', on=None, name='crate'):
    """a wooden crate with boards, corner posts and bolts. label: painted letters on the front, like '3x' or "MOM'S\\nCOUCH". They fit by themselves"""
    X, Y, Z = size
    g = film.group(name, at, on)
    P = g.obj
    k = min(size)
    post, rail, T, foot = .105 * k, .13 * k, .038 * k, .04 * k
    edge = film.look.toy('crate edge ' + color, shade(color, .22), .45)
    wood = lambda c, along: film.paint('wood', c, along=along, dark=shade(c, -.14))
    tones = [shade(color, a) for a in (.10, 0, .16, .04, .12)]
    box('core', (X - .12 * k, Y - .12 * k, Z - .08 * k), (0, 0, Z / 2), raw_mat('inside ' + color, shade(color, -.5), .9), 0, parent=P)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box('post', (post, post, Z), (sx * (X - post) / 2, sy * (Y - post) / 2, Z / 2), wood(color, 2), .016 * k, parent=P, edge=edge)
    for z in (foot + rail / 2, Z - rail / 2 - .004):
        for s in (-1, 1):
            box('rail', (X - 2 * post + .01, .062 * k, rail), (0, s * (Y / 2 - .044 * k), z), wood(shade(color, .03), 0), .014 * k, parent=P, edge=edge)
            box('rail', (.062 * k, Y - 2 * post + .01, rail), (s * (X / 2 - .044 * k), 0, z), wood(shade(color, .03), 1), .014 * k, parent=P, edge=edge)
    n, z0 = 5, foot + rail
    room = Z - rail - z0
    for i in range(n):
        h, z = room / n, z0 + room * (i + .5) / n
        for s in (-1, 1):
            box('board', (X - 2 * post + .02, T, h - .008 * k), (0, s * (Y / 2 - .062 * k), z), wood(tones[i], 0), .007 * k, parent=P)
            box('board', (T, Y - 2 * post + .02, h - .008 * k), (s * (X / 2 - .062 * k), 0, z), wood(tones[(i + 2) % 5], 1), .007 * k, parent=P)
    for i in range(6):
        y = (i + .5) / 6 - .5
        for z in (foot + .016 * k, Z - .020 * k):
            box('board', (X - .08 * k, (Y - .08 * k) / 6 - .007 * k, .030 * k), (0, y * (Y - .08 * k), z), wood(tones[i % 5], 0), .006 * k, parent=P)
    bolt = film.look.toy('bolt', '#16305E', .35)
    for sx in (-1, 1):
        for z in (foot + rail * .3, foot + rail * .75, Z - rail * .28, Z - rail * .74):
            ball('bolt', .0135 * k, (sx * (X - post) / 2, -Y / 2 - .0005, z), bolt, (1, .55, 1), 16, P)
            for sy in (-1, 1):
                ball('bolt', .0135 * k, (sx * (X / 2 + .0005), sy * (Y - post) / 2, z), bolt, (.55, 1, 1), 16, P)
    if label:
        rows = label.split('\n')
        words('label', label, min(Z * .36, Z * .48 / len(rows), (X - 2 * post) * .92 / (.82 * max(len(q) for q in rows))), raw_mat('white paint', '#FFF7EA', .7, glow=.12), (0, -Y / 2 + .062 * k - T / 2 - .003, Z / 2 + .01 * k), (90, 0, 0), P, .003)
    g.half = V((X / 2, Y / 2, Z / 2))
    return g


@prop
def wedge(film, height=.62, width=.95, depth=1.2, at=(0, 0, 0), color='#E8574A', kind='rubber', name='wedge'):
    """a three-sided block, like a big eraser. Something long can tip over its top edge. Its top is at z=height"""
    g = film.group(name, at)
    r = .05
    tip = [(-width / 2, 0), (width / 2, 0), (0, height + r * .62)]
    prism('wedge', rounded(tip, r, 6), depth, film.paint(kind, color), .03, parent=g.obj)
    return g


@prop
def ruler(film, left=1.5, right=3.35, step=.72, width=.92, thick=.085, at=(0, 0, 0), color='#F7C948', on=None, name='ruler'):
    """a wooden ruler that is made to be tipped. Its zero sits in the middle of things: at x=0. Steps count up to both sides, and every number can light up:
    ruler.light(3, 5) at second 5. Its underside is at z=0, so put it on top of a wedge"""
    g = film.group(name, at, on)
    w = film.paint('wood', color, along=0, dark=shade(color, -.12), bump=.08)
    L = left + right
    box('ruler', (L, width, thick), ((right - left) / 2, 0, thick / 2), w, .018, parent=g.obj, edge=film.look.toy('ruler edge', shade(color, .18), .45))
    ink = raw_mat('ruler ink', '#3B2A1A', .6)
    top = thick + .0015
    k = -math.floor(left / step * 10)
    while k * step / 10 <= right - .03:
        x = k * step / 10
        if x > -left + .03:
            long = .30 if k % 10 == 0 else .20 if k % 5 == 0 else .12
            box('tick', (.020 if k % 10 == 0 else .011, long * width * .8, .003), (x, -width / 2 + .02 + long * width * .4, top), ink, 0, parent=g.obj)
        k += 1
    g.numbers = {}
    for n in range(-int(left / step), int((right - .05) / step) + 1):
        m = raw_mat(f'ruler number {n}', '#3B2A1A', .5, glow=0.)
        g.numbers[n] = Thing(film, words('number', str(abs(n)), .19, m, (n * step, -width / 2 + .405, top + .002), (0, 0, 0), None, .004), g, f'number {n}')
    g.step, g.top, g.left, g.right = step, thick, left, right
    def light(n, t, color=None):
        """a round button pops up under the number and the number turns white"""
        c = color or film.color
        m = raw_mat('ruler button ' + c, c, .35, .5, glow=.35)
        b = Thing(film, lathe('button', [(0, .012), (.150, .012), (.164, .008), (.170, 0)], m, 48, (n * step, -width / 2 + .405, top)), g, f'button {n}')
        b.appear(t, .30, 'back2')
        g.numbers[n].move(t, t + .05, by=(0, 0, .012))
        film.recolor(g.numbers[n], t, t + .06, '#FFFFFF')
        film.glow(g.numbers[n], t, 999, .8, '#FFFFFF')
        g.numbers[n].size(t, t + .25, 1.12, 'back2')
        return g
    g.light = light
    return g


@prop
def plank(film, length=4., width=.8, thick=.1, at=(0, 0, 0), color='#D9A066', on=None, name='plank'):
    """a plain wooden board. Its middle is at x=0, its underside at z=0"""
    g = film.group(name, at, on)
    box('plank', (length, width, thick), (0, 0, thick / 2), film.paint('wood', color, along=0), .02, parent=g.obj)
    g.top = thick
    return g


def tilt_to_ground(height, side):
    """how far something tips (degrees) until the end of a side this long touches the ground, when the middle is this high"""
    return deg(math.asin(min(1, height / side)))


# ================================================================ words, marks and arrows
def _stay(film, t, t1):
    """shrinks away just before t1. On a cut it simply stays until the cut"""
    return 1. if any(abs(s['t1'] - t1) < .06 for s in film.shots) else 1 - ease((t - t1 + .18) / .18)


def _facing(film, th, where, lift, size):
    """keeps something turned to the camera, above a place or a thing"""
    def f(t):
        p = where.spot(t) if hasattr(where, 'spot') else V(where)
        q = film.camera_at(t)[1]
        k = size(t) if callable(size) else size
        return Matrix.Translation(p + V(lift)) @ q.to_matrix().to_4x4() @ Matrix.Rotation(-pi / 2, 4, 'X') @ Matrix.Diagonal((max(k, 1e-4),) * 3 + (1,))
    th.drive(f)
    return th


@prop
def label(film, text, where, t0, t1=999, lift=(0, 0, 1.45), size=.2, color='#FFFFFF', ink='#14213A', name='label'):
    """a rounded tag with words that floats over something and always faces us: film.label('+3 mm', he, 4, 7). size is the height of the letters"""
    g = film.group(name)
    w = max(1.1, .78 * max(len(s) for s in text.split('\n')) + .9) * size
    h = size * (1.25 * (text.count('\n') + 1) + .85)
    prism('tag', rounded([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], min(w, h) * .32, 8), size * .28, film.look.toy('tag ' + color, color, .4), size * .07, parent=g.obj)
    words('tag words', text, size, raw_mat('ink ' + ink, ink, .6), (0, -size * .15, 0), (90, 0, 0), g.obj, size * .03)
    grow = lambda t: ease((t - t0) / .28, 'back') * _stay(film, t, t1) if t >= t0 else 0
    film.tags.append((t0, t1, text))
    _facing(film, g, where, lift, grow)
    g.shown = [(t0, True), (t1, False)]
    film.sound('pop', t0, .5)
    return g


@prop
def mark(film, kind, where, t0, t1=999, lift=(0, 0, 1.6), size=.5, name='mark'):
    """a big check, cross, question or exclamation mark that pops up and faces us. kind: check, cross, question, alert"""
    g = film.group(name)
    color = {'check': '#2FB865', 'cross': '#E5483B', 'question': '#F6B81A', 'alert': '#F47C2A'}[kind]
    m, white = film.look.toy('mark ' + color, color, .3), film.look.toy('mark white', '#FFFFFF', .35)
    lathe('mark', [(0, -.11), (.44, -.11), (.5, -.05), (.5, .05), (.44, .11), (0, .11)], m, 64, (0, 0, 0), (90, 0, 0), g.obj)
    if kind in ('question', 'alert'):
        words('mark', '?' if kind == 'question' else '!', .55, white, (0, -.13, 0), (90, 0, 0), g.obj, .05)
    else:
        bars = [((-.115, -.065), .26, 45), ((.07, .03), .50, -45)] if kind == 'check' else [((0, 0), .56, 45), ((0, 0), .56, -45)]
        for (x, z), long, a in bars:
            o = box('mark', (.13, .10, long), (x, -.14, z), white, .05, (0, 0, 0), g.obj)
            o.rotation_euler = (0, rad(-a), 0)
    grow = lambda t: size * ease((t - t0) / .3, 'back2') * _stay(film, t, t1) if t >= t0 else 0
    _facing(film, g, where, lift, grow)
    g.shown = [(t0, True), (t1, False)]
    film.sound('ding' if kind == 'check' else 'pop', t0, .5)
    return g


@prop
def arrow(film, a, b, color=None, thick=.06, bend=.25, on=None, name='arrow'):
    """a round arrow from one place to another. bend lifts its middle. Let it show up with .appear(second)"""
    a, b = V(a), V(b)
    g = film.group(name, a, on)
    m = film.look.toy('arrow ' + (color or film.color), color or film.color, .3)
    mid = (b - a) / 2 + V((0, 0, (b - a).length * bend * 2))
    pts = [(b - a) * u * u + mid * 2 * u * (1 - u) for u in (k / 23 for k in range(24))]
    end = (pts[-1] - pts[-3]).normalized()
    o = tube('arrow', 22, thick, m, g.obj)
    set_tube(o, [p for p in pts[:22]])
    c = lathe('arrow', [(0, -thick * .4), (thick * 2.3, -thick * .4), (thick * 2.45, 0), (thick * .5, thick * 4.1), (0, thick * 4.4)], m, 40, parent=g.obj)
    c.location, c.rotation_euler = pts[21], end.to_track_quat('Z', 'Y').to_euler()
    return g


@prop
def sign(film, text, at=(0, 0, 0), size=.22, color='#FFFFFF', ink='#14213A', post=True, on=None, name='sign'):
    """a board with words on a wooden post"""
    g = film.group(name, at, on)
    lines = text.split('\n')
    w, h = (.80 * max(map(len, lines)) + 1.3) * size, size * (1.5 * len(lines) + .9)
    z = (.55 if post else 0) + h / 2
    wood = film.paint('wood', '#B9814E', along=2)
    if post:
        for x in (-w * .28, w * .28):
            box('post', (.07, .07, z + h * .2), (x, .05, (z + h * .2) / 2), wood, .012, parent=g.obj)
    box('board', (w, .07, h), (0, 0, z), film.look.toy('board ' + color, color, .45), .03, parent=g.obj)
    words('words', text, size, raw_mat('ink ' + ink, ink, .6), (0, -.04, z), (90, 0, 0), g.obj, .008)
    return g


# ================================================================ time
@prop
def clock(film, r=.55, at=(0, 0, 0), color='#F4F7FB', rim=None, on=None, name='clock'):
    """a round clock that stands up and looks at us. clock.run(2, 5, hours=48) spins its hands"""
    g = film.group(name, at, on)
    P, ink = g.obj, raw_mat('ink #14213A', '#14213A', .6)
    Zc = r * 1.12
    lathe('clock', [(0, -.12 * r), (r * .9, -.12 * r), (r, -.06 * r), (r * 1.08, .10 * r), (r * 1.08, .2 * r), (r * .9, .28 * r), (0, .28 * r)], film.look.toy('clock rim ' + (rim or film.color), rim or film.color, .3), 72, (0, 0, Zc), (90, 0, 0), P)
    lathe('clock', [(0, .29 * r), (r * .88, .29 * r), (r * .9, .27 * r)], film.look.toy('clock face ' + color, color, .4), 72, (0, 0, Zc), (90, 0, 0), P)
    for k in range(12):
        a = pi / 6 * k
        box('tick', (.05 * r, .02 * r, (.17 if k % 3 == 0 else .09) * r), (sin(a) * r * .74, -.30 * r, Zc + cos(a) * r * .74), ink, .01 * r, (0, deg(a), 0), P)
    for x in (-.5, .5):
        box('foot', (.16 * r, .3 * r, .16 * r), (x * r, 0, .06 * r), film.look.toy('clock rim ' + (rim or film.color), rim or film.color, .3), .05 * r, parent=P)
    hands = []
    for long, thick, d in ((.42, .085, .32), (.64, .06, .35)):
        h = film.group(name + ' hand', (0, -d * r, Zc), g)
        box('hand', (thick * r, .03 * r, long * r), (0, 0, long * r * .42), ink, .012 * r, parent=h.obj)
        hands.append(h)
    lathe('pin', [(0, .40 * r), (.06 * r, .38 * r), (.07 * r, .30 * r)], film.look.toy('pin', '#E5483B', .3), 24, (0, 0, Zc), (90, 0, 0), P)
    hands[0].put(0, rot=(0, -60, 0)); hands[1].put(0, rot=(0, 0, 0))
    def run(t0, t1, hours=12, ease='io'):
        hands[0].turn(t0, t1, by=(0, 30 * hours, 0), ease=ease); hands[1].turn(t0, t1, by=(0, 360 * min(hours, 24), 0), ease=ease)
        film.sound('whoosh', t0, .35)
        return g
    g.run = run
    return g


@prop
def calendar(film, text='DAY 1', at=(0, 0, 0), size=.9, color=None, on=None, name='calendar'):
    """a desk calendar with big words. calendar.flip(4, 'DAY 3') turns the page"""
    g = film.group(name, at, on)
    P, w, h = g.obj, size, size * .82
    c = color or '#E5483B'
    box('base', (w * 1.05, .42 * size, .07 * size), (0, .06 * size, .035 * size), film.look.toy('calendar ' + c, c, .35), .025 * size, parent=P)
    lean = -14
    back = film.group(name + ' back', (0, .0, .05 * size), g)
    back.put(0, rot=(lean, 0, 0))
    box('card', (w, .05 * size, h), (0, .03 * size, h / 2), film.look.toy('calendar ' + c, c, .35), .02 * size, parent=back.obj)
    for x in (-.3, .3):
        o = tube('ring', 12, .018 * size, film.paint('metal', '#C9CED3'), back.obj, 6)
        set_tube(o, [(x * w, .02 * size + .06 * size * cos(a), h + .05 * size * sin(a)) for a in (2 * pi * k / 11 for k in range(12))])
    paper, ink, pages = film.look.toy('calendar paper', '#FFFDF8', .5), raw_mat('ink #14213A', '#14213A', .6), []
    def page(words_, d):
        p = film.group(name + ' page', (0, -d, h * .98), back)
        box('page', (w * .92, .012 * size, h * .90), (0, 0, -h * .47), paper, .004, parent=p.obj)
        L = words_.split('\n') if '\n' in words_ else words_.split(' ') if len(words_) > 5 else [words_]
        for i, s in enumerate(L):
            big = size * (.34 if len(L) == 1 else .17 if i == 0 else .32) * min(1, 3.2 / max(1, len(s) * (.5 if i == 0 and len(L) > 1 else .9)))
            z = -h * .47 if len(L) == 1 else -h * (.24 if i == 0 else .58)
            words('page words', s, big, ink, (0, -.012 * size, z), (90, 0, 0), p.obj, .004)
        pages.append(p)
        return p
    page(text, .012 * size)
    def flip(t, words_, dur=.35):
        page(words_, .004 * size).appear(max(0, t - .01), .01)
        old = pages[-2]
        old.turn(t, t + dur, by=(-165, 0, 0), ease='io').vanish(t + dur, .05)
        film.sound('click', t, .5)
        return g
    g.flip = flip
    return g


# ================================================================ water and glass
@prop
def drop(film, size=.12, at=(0, 0, 0), color='#3DA9F5', flat=False, on=None, name='drop'):
    """one drop of water (or anything liquid). flat=True: a bead on something upright, like a window, that looks toward -y. flat='up': a bead that lies on top of something"""
    g = film.group(name, at, on)
    m, shine, s = film.paint('liquid', color), raw_mat('shine', '#FFFFFF', .3, glow=.9), size
    if flat == 'up':
        o = ball(name, s, (0, 0, s * .68), m, (1, 1, .74), 32, g.obj)
        lights = [((-.40, -.66, 1.02), .15, (1.2, .6, .7)), ((-.62, -.62, .80), .065, (1, .6, 1)), ((.50, -.72, .38), .085, (1.4, .5, .6))]
    elif flat:
        o = ball(name, s, (0, 0, 0), m, (1, .42, 1.12), 32, g.obj)
        lights = [((-.36, -.335, .52), .15, (1.25, .25, .8)), ((-.56, -.31, .22), .065, (1, .3, 1)), ((.44, -.33, -.50), .085, (1.5, .25, .6))]
    else:
        o = lathe(name, [(0, -1), (.42, -.90), (.72, -.62), (.80, -.28), (.66, .12), (.38, .60), (.14, 1.05), (0, 1.35)], m, 32, parent=g.obj, sub=1)
        o.scale = (s,) * 3
        lights = [((-.34, -.68, -.10), .13, (.8, .3, 1.5)), ((-.26, -.56, .30), .06, (1, .3, 1))]
    for (x, y, z), r, k in lights:                                                         # the little lights that make it look wet
        q = ball('shine', r * s, (x * s, y * s, z * s), shine, k, 16, g.obj)
        q.visible_shadow = False
    return g


@prop
def pane(film, width=2.6, height=3.4, at=(0, 0, 0), color='#BFE9F2', frame='#C9D2D8', handle=True, on=None, name='glass'):
    """a standing pane of glass in a metal frame: a shower door, a window, the front of a tank. Its front looks toward -y, its bottom is at z=0"""
    g = film.group(name, at, on)
    P, m = g.obj, film.paint('metal', frame, rough=.25)
    box('glass', (width, .05, height), (0, 0, height / 2), film.paint('glass', color), .01, parent=P)
    for x in (-1, 1):
        box('frame', (.09, .13, height + .09), (x * width / 2, 0, height / 2), m, .03, parent=P)
    for z in (0, height):
        box('frame', (width + .09, .13, .09), (0, 0, z + (.045 if z == 0 else 0)), m, .03, parent=P)
    if handle:
        o = tube('handle', 12, .035, m, P, 8)
        set_tube(o, [(width * .36, -.03 - .16 * sin(pi * k / 11) ** .5, height * (.42 + .2 * k / 11)) for k in range(12)])
    g.front, g.wide, g.high = -.025, width, height
    return g


@prop
def spots(film, pane_, t0, t1, amount=60, size=.04, color='#FFFFFF', seed=3, area=None, places=None, name='spot'):
    """white marks that show up one by one on a pane, like dried water. Gives back a list: film.wipe(tool, t0, t1, *marks) takes them off.
    area: (left, right, bottom, top) on the pane. places: [(x, z), ...] if you want to put each one yourself"""
    r, out = random.Random(seed), []
    w, h = pane_.wide / 2 - .09, pane_.high
    a = area or (-w, w, .12, h - .12)
    ring, film_ = raw_mat('mark ring ' + color, color, .9, glow=.35), _see_through('mark film ' + color, color, .30, .9, 0.)
    P = places or [(r.uniform(a[0], a[1]), r.uniform(a[2], a[3])) for _ in range(amount)]
    for k, (x, z) in enumerate(P):
        s, n, q0 = size * r.uniform(.45, 1.35), 36, r.uniform(.70, .86)
        wob = lambda b: 1 + .045 * sin(2 * b + k) + .03 * sin(3 * b + k * 2)
        v = [(q * cos(b) * s * wob(b), 0, q * sin(b) * s * 1.06 * wob(b)) for q in (q0, 1) for b in (2 * pi * j / n for j in range(n))]
        g = film.group(f'{name} {k}', (x, pane_.front - .006, z), pane_)
        o = mesh(name, v, [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)], ring, True, g.obj)
        f = mesh(name, [(p[0], .002, p[2]) for p in v[:n]] + [(0, .002, 0)], [(j, (j + 1) % n, n) for j in range(n)], film_, True, g.obj)
        o.visible_shadow = f.visible_shadow = False
        g.appear(t0 + (t1 - t0) * k / max(1, len(P) - 1), .25, 'out')
        out.append(g)
    return out


@prop
def fog(film, pane_, color='#F6F9FB', start=0., name='fog'):
    """a cloudy layer on a pane: dried water, steam, dust or dirt. start: how thick it is at 0, from 0 to 1
        f = film.fog(glass); f.come(3, 4, .7); film.wipe(squeegee, 6, 7.5, f)"""
    w, h = pane_.wide - .08, pane_.high - .05
    nm = f'{pane_.name} {name} {len(film.things)}'
    m = raw_mat(nm, color, .9, 0, spec=.1, glow=.12)
    N, L = nodes(m)
    tc, nz, mr, lv, dt, off, sb, edge, a, c, tr, mx = (N.new('ShaderNode' + q) for q in ('TexCoord', 'TexNoise', 'MapRange', 'Value', 'VectorMath', 'Value', 'Math', 'MapRange', 'Math', 'Math', 'BsdfTransparent', 'MixShader'))
    nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = 2.3, 5
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value, mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = .36, .66, .45, 1.
    dt.operation, sb.operation, a.operation, c.operation = 'DOT_PRODUCT', 'SUBTRACT', 'MULTIPLY', 'MULTIPLY'
    edge.inputs['From Min'].default_value, edge.inputs['From Max'].default_value = -.012, .012
    L.new(tc.outputs['Object'], nz.inputs['Vector']); L.new(nz.outputs[0], mr.inputs['Value']); L.new(tc.outputs['Object'], dt.inputs[0])
    L.new(off.outputs[0], sb.inputs[0]); L.new(dt.outputs['Value'], sb.inputs[1]); L.new(sb.outputs[0], edge.inputs['Value'])      # what the rubber has passed is clear
    L.new(mr.outputs[0], a.inputs[0]); L.new(lv.outputs[0], a.inputs[1]); L.new(a.outputs[0], c.inputs[0]); L.new(edge.outputs[0], c.inputs[1])
    L.new(c.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(bsdf(m).outputs[0], mx.inputs[2]); L.new(mx.outputs[0], surface(m))
    m.surface_render_method = 'BLENDED'
    o = mesh(name, [(-w / 2, 0, .04), (w / 2, 0, .04), (w / 2, 0, h), (-w / 2, 0, h)], [(0, 1, 2, 3)], m, False)
    o.visible_shadow = False
    th = film.thing(o, pane_, name)
    th.put(0, loc=(0, pane_.front - .004, 0))
    th.story = [(-9., 'come', -9., start)]
    def now(t):
        return [e for e in sorted(th.story, key=lambda e: e[0]) if e[0] <= t + 1e-6][-1]
    def level(t):
        e = now(t)
        if e[1] == 'come':
            return e[3] * ease((t - e[0]) / max(1e-3, e[2] - e[0]))
        return level(e[0] - 1e-3) * (1 - ease((t - e[2]) / .1))
    def line(t):
        e = now(t)
        return e[3](min(t, e[2])) if e[1] == 'wipe' else 99.
    def come(t0, t1, much=.7):
        th.story.append((t0, 'come', t1, much))
        return th
    th.come, th.level = come, level
    film.inputs += [(lv.outputs[0], level), (off.outputs[0], line)]
    def aimed(n):
        dt.inputs[1].default_value = tuple(n)
    th.aimed = aimed
    return th


@prop
def wipe(film, tool, t0, t1, *what):
    """everything the edge of a tool passes between two seconds goes away: marks, drops and fog on a pane. The edge is the tool's z=0, and it clears the side it comes from"""
    steps = [t0 + (t1 - t0) * k / 120 for k in range(121)]
    flat = []
    for w in what:
        flat += list(w) if isinstance(w, (list, tuple)) else [w]
    for w in flat:
        P = w.parent
        I = P.at(t0).inverted() if P else Matrix.Identity(4)
        R = (I @ tool.at(t0)).to_3x3().normalized()
        n = R @ V((0, 0, 1))
        way = (I @ tool.spot(t1)) - (I @ tool.spot(t0))
        if way.dot(n) > 0:
            n = -n
        edge = lambda t, I=I, n=n: (I @ tool.spot(t)).dot(n)
        if hasattr(w, 'story'):
            w.aimed(n)
            w.story.append((t0, 'wipe', t1, edge))
            continue
        p = V(w.keys['loc'][-1][1]).dot(n)
        hit = next((t for t in steps if edge(t) <= p), None)
        if hit is not None:
            w.vanish(max(hit - .03, t0), .05)
    return film


# ================================================================ hair, and tools for it
@prop
def hair(film, where, amount=700, color='#3B2A22', long=.06, to=.16, thick=.016, seed=5, on=None, name='hair'):
    """short hair that can grow: h = film.hair(fn); h.grow(2, 5). where(u, v) gives (place, direction, length factor) for u and v from 0 to 1, or None for no hair there.
    long: how long it starts, to: how long it is when it's fully grown"""
    r = random.Random(seed)
    spots_ = []
    while len(spots_) < amount:
        q = where(r.random(), r.random())
        if q:
            spots_.append((V(q[0]), V(q[1]).normalized(), q[2] if len(q) > 2 else 1.))
    def build(add):
        v = []
        for i, (p, d, k) in enumerate(spots_):
            r2 = random.Random(seed * 1000 + i)
            d2 = (d + V((r2.uniform(-.16, .16), r2.uniform(-.16, .16), r2.uniform(-.16, .16)))).normalized()
            a = d2.orthogonal().normalized(); b = d2.cross(a)
            L = long * k * r2.uniform(.85, 1.12) + add * r2.uniform(.9, 1.1)
            bend = V((0, 0, -.25 * add)) * r2.uniform(.2, 1)
            for z, w in ((-.02, 1.), (L * .55, .85), (L, .30)):
                c = p + d2 * z + bend * max(0, z / max(L, 1e-3)) ** 2
                v += [c + (a * cos(t) + b * sin(t)) * thick * w for t in (0, 2 * pi / 3, 4 * pi / 3)]
        return v
    f = []
    for i in range(amount):
        for s in range(2):
            o = i * 9 + s * 3
            f += [(o + j, o + (j + 1) % 3, o + 3 + (j + 1) % 3, o + 3 + j) for j in range(3)]
        f.append((i * 9 + 6, i * 9 + 7, i * 9 + 8))
    ob = mesh(name, build(0.), f, film.look.toy('hair ' + color, color, .5))
    ob.shape_key_add(name='short')
    k = ob.shape_key_add(name='long')
    for p, q in zip(k.data, build(to - long)):
        p.co = q
    th = film.thing(ob, on, name)
    th.length = [(0., 0., 'io')]
    film.values.append((k, lambda t: track(t, *th.length)))
    def grow(t0, t1, much=1., ease='io'):
        th.length += [(t0, th.length[-1][1], 'io'), (t1, much, ease)]
        return th
    th.grow = grow
    return th


@prop
def head(film, size=1., at=(0, 0, 0), skin='#E2A279', stand='#2F5D8C', on=None, name='practice head'):
    """a practice head on a stand, like the ones barbers learn on. It looks toward -y, it's about 2 tall, and its ears are at z=1.15 (times size).
    Hair: film.hair(head.scalp(), on=head) for the same length everywhere, film.hair(head.scalp(fade=True), on=head) for a fade"""
    g = film.group(name, at, on)
    P, s = empty(name + ' parts', g.obj), size
    P.scale = (s, s, s)
    m, dark, base = film.look.toy('skin ' + skin, skin, .55), film.look.toy('skin dark ' + skin, shade(skin, -.16), .6), film.look.toy('stand ' + stand, stand, .35)
    lathe('stand', [(0, 0), (.46, 0), (.50, .03), (.48, .09), (.20, .15), (.17, .26), (.17, .34)], base, 64, parent=P, sub=1)
    loft('neck', [(.24, 0), (.245, .30, .27, 2.3), (.30, .33, .30, 2.3), (.42, .27, .26, 2.2), (.60, .245, .25, 2.1), (.86, .25, .28, 2.1), (.95, 0)], m, 'z', 40, 1, P, (0, .05, 0))
    loft('head', [(.655, 0), (.66, .13, .17, 2.3), (.70, .235, .30, 2.4), (.80, .345, .415, 2.4), (.95, .425, .49, 2.35), (1.15, .475, .545, 2.25), (1.35, .490, .565, 2.15), (1.52, .465, .535, 2.1),
                  (1.68, .395, .455, 2.05), (1.79, .285, .325, 2.), (1.86, .150, .170, 2.), (1.88, 0)], m, 'z', 48, 2, P)
    ball('nose', .085, (0, -.56, 1.05), m, (.85, 1.1, 1.15), 28, P)
    for k in (-1, 1):
        ball('ear', .145, (k * .485, .04, 1.12), m, (.42, .78, 1.1), 28, P)
        ball('ear', .085, (k * .535, .01, 1.12), dark, (.35, .8, 1.15), 24, P)
        arc = lambda r, x0, z0, lo, hi, dep: [(x0 + r * sin(rad(a_)), dep(x0 + r * sin(rad(a_))), z0 + r * cos(rad(a_))) for a_ in (lo + (hi - lo) * i / 11 for i in range(12))]
        skin_y = lambda x: -.555 * math.sqrt(max(0, 1 - (x / .49) ** 2)) - .012
        o = tube('eye', 12, .016, raw_mat('face ink', '#3A2418', .6), P, 8)
        set_tube(o, arc(.085, k * .185, 1.27, 110, 250, lambda x: skin_y(x) + .012))
        o = tube('brow', 12, .026, raw_mat('brow', '#4A2D1E', .7), P, 8)
        set_tube(o, arc(.16, k * .19, 1.29, -38, 38, lambda x: skin_y(x) + .006))
    o = tube('mouth', 12, .017, raw_mat('face ink', '#3A2418', .6), P, 8)
    set_tube(o, [(x, -.505 * math.sqrt(1 - (x / .44) ** 2) - .004, .875 + 2.6 * x * x) for x in (-.115 + .23 * i / 11 for i in range(12))])
    def scalp(fade=False, low=1.10, high=1.74, part=None):
        """part: (from, to) in degrees round the head, only hair there. 0 is the nose, 90 is the head's left ear, 180 the back"""
        def where(u, v):
            z = .72 + (1.90 - .72) * v
            a_ = 2 * pi * u
            c = V((0, 0, 1.28))
            k_ = math.sqrt(max(0, 1 - ((z - 1.28) / .60) ** 2))
            p = V((sin(a_) * .485 * k_, -cos(a_) * .558 * k_, z))
            turn = abs((deg(a_) + 180) % 360 - 180)                                       # how far from the nose
            line = 1.56 if turn < 52 else mix(1.56, 1.16, (turn - 52) / 14) if turn < 66 else 1.10 if turn < 84 else 1.28 if turn < 102 else mix(1.10, .80, ease((turn - 102) / 50))
            if z < line or (part and not part[0] <= (deg(a_) % 360) <= part[1]):
                return None
            d = V((p.x / .485 ** 2, p.y / .558 ** 2, (z - 1.28) / .60 ** 2)).normalized()
            d = (d + V((0, .10 if turn > 60 else -.25, .55 * max(0, (z - 1.45) / .4)))).normalized()
            f = max(0., min(1., (z - low) / (high - low))) ** 1.9 if fade else 1.
            return p * s, d, f
        return where
    g.scalp = scalp
    def skin(turn, high, out=0.):
        """a place on the head, in the head's own units, and which way it looks. turn: 0 is the nose, 90 the head's left ear, 180 the back. high: 1.1 is the ears, 1.9 the top"""
        k_, a_ = math.sqrt(max(0, 1 - ((high - 1.28) / .60) ** 2)) if high > 1.28 else 1. - .16 * ease((1.28 - high) / .5), rad(turn)
        n = V((sin(a_) / .485, -cos(a_) / .558, max(0, (high - 1.28) / .60) * .9)).normalized()
        return V((sin(a_) * .485 * k_, -cos(a_) * .558 * k_, high)) * s + n * out, n
    g.skin = skin
    return g


@prop
def clippers(film, at=(0, 0, 0), color=None, on=None, name='clippers'):
    """a barber's clippers, blade up. The handle hangs down from z=0"""
    g = film.group(name, at, on)
    c, steel = film.look.toy('clippers ' + (color or '#E5483B'), color or '#E5483B', .3), film.paint('metal', '#D5DBE0', rough=.25)
    loft('body', [(-.62, 0), (-.615, .055, .050, 2.6), (-.55, .095, .075, 3), (-.25, .085, .070, 3), (-.06, .115, .085, 3.4), (.02, .125, .080, 4), (.03, 0)], c, 'z', 32, 1, g.obj)
    box('blade', (.25, .07, .09), (0, -.01, .06), steel, .012, parent=g.obj)
    for k in range(9):
        box('tooth', (.014, .05, .05), (-.104 + k * .026, -.01, .125), steel, .004, parent=g.obj)
    box('switch', (.05, .03, .10), (0, -.075, -.28), film.look.toy('mark white', '#FFFFFF', .35), .014, parent=g.obj)
    return g


# ================================================================ moving, cleaning, looking closer
@prop
def wheel(film, r=.22, width=.11, at=(0, 0, 0), color='#2B3138', hub='#F6B81A', on=None, name='wheel'):
    """a wheel that rolls along x. Its middle is at `at`. wheel.roll(2, 4, far=1.5) turns it the right amount"""
    g = film.group(name, at, on)
    lathe('tire', [(r * .62, -width / 2), (r * .9, -width / 2), (r, -width * .3), (r, width * .3), (r * .9, width / 2), (r * .62, width / 2)], film.paint('rubber', color), 56, (0, 0, 0), (90, 0, 0), g.obj)
    lathe('hub', [(0, -width * .38), (r * .5, -width * .38), (r * .64, -width * .3), (r * .64, width * .3), (r * .5, width * .38), (0, width * .38)], film.look.toy('hub ' + hub, hub, .3), 40, (0, 0, 0), (90, 0, 0), g.obj)
    for k in range(5):
        a = 2 * pi * k / 5
        ball('bolt', r * .07, (cos(a) * r * .36, -width * .40, sin(a) * r * .36), film.paint('metal', '#D5DBE0'), (1, .5, 1), 14, g.obj)
    def roll(t0, t1, far, ease='io'):
        g.turn(t0, t1, by=(0, deg(far / r), 0), ease=ease)
        return g
    g.r, g.roll = r, roll
    return g


@prop
def handtruck(film, at=(0, 0, 0), color='#E5483B', on=None, name='hand truck'):
    """a hand truck (a dolly). It tips around its wheels, and z=0 of this thing is the middle of the axle. Stand it up with at=(x, y, truck.r).
    What it carries goes on=truck, with at=truck.load. turn(..., by=(0, -34, 0)) tips it back toward -x"""
    g = film.group(name, at, on)
    m, steel, P = film.look.toy('truck ' + color, color, .32), film.paint('metal', '#C9D2D8', rough=.3), g.obj
    R = .17
    for y in (-.24, .24):
        box('rail', (.055, .055, 1.55), (.12, y, .70), m, .02, parent=P)
        w = film.wheel(R, .09, (0, y * 1.28, 0), on=g, name=name + ' wheel')
        g.__dict__.setdefault('wheels', []).append(w)
    for z in (.18, .55, .92):
        box('bar', (.045, .48, .05), (.12, 0, z), m, .015, parent=P)
    o = tube('grip', 14, .032, film.paint('rubber', '#22272E'), P, 8)
    set_tube(o, [(.12 - .16 * sin(pi * k / 13), .26 * cos(pi * k / 13), 1.46 + .10 * sin(pi * k / 13)) for k in range(14)])
    box('toe', (.50, .52, .035), (.37, 0, -R + .03), steel, .012, parent=P)
    rod('axle', .03, .66, steel, (0, 0, 0), (90, 0, 0), P)
    g.r, g.toe, g.load = R, V((.40, 0, -R + .05)), (.51, 0, -R + .05)
    return g


@prop
def fridge(film, at=(0, 0, 0), color='#F7F4EC', size=1., on=None, name='fridge'):
    """a fridge with two doors, handles and magnets, .72 wide and 1.75 tall. It looks toward -y. On a hand truck: fridge(at=truck.load, on=truck), and then it's strapped in"""
    g = film.group(name, at, on)
    P = empty(name + ' body', g.obj)
    P.scale = (size,) * 3
    white, seam, steel = film.look.toy('fridge ' + color, color, .3), film.look.toy('fridge seam ' + color, shade(color, -.18), .5), film.paint('metal', '#C9D2D8')
    box('body', (.72, .74, 1.75), (0, 0, .875), white, .07, parent=P)
    box('seam', (.725, .02, .022), (0, -.362, 1.16), seam, .004, parent=P)
    for z, long in ((1.42, .34), (.80, .52)):
        rod('handle', .022, long, steel, (-.25, -.41, z), parent=P)
        for s in (-1, 1):
            rod('foot', .016, .06, steel, (-.25, -.385, z + s * long * .40), (90, 0, 0), P)
    for x, z, c in ((.10, 1.52, '#E5483B'), (.20, 1.36, '#F8BE2E'), (.02, 1.34, '#2F88F8')):
        box('magnet', (.09, .02, .07), (x, -.372, z), film.look.toy('magnet ' + c, c, .4), .008, parent=P)
    if hasattr(on, 'load'):                                     # movers strap it to the truck, and they'd notice if it wasn't
        z, h, left = 1.205, .027, -.425 / size
        ring = lambda o: rounded([(left - o, -.376 - o), (.366 + o, -.376 - o), (.366 + o, .376 + o), (left - o, .376 + o)], .075 + o, 6)
        out, inn = ring(.014), ring(0)
        n, v, f = len(out), [], []
        for k, ((a, b), (c, d)) in enumerate(zip(out, inn)):
            v += [(a, b, z - h), (a, b, z + h), (c, d, z + h), (c, d, z - h)]
            i, j = 4 * k, 4 * ((k + 1) % n)
            f += [(i, j, j + 1, i + 1), (i + 1, j + 1, j + 2, i + 2), (i + 3, j + 3, j, i)]
        mesh('strap', v, f, film.look.toy('strap #F6B81A', '#F6B81A', .5), False, P)
        box('buckle', (.13, .035, .09), (.20, -.398, z), steel, .012, parent=P)
    return g


@prop
def moving_box(film, size=(.62, .56, .52), at=(0, 0, 0), label='', color='#C99A66', on=None, name='box'):
    """a cardboard box with tape. label: a word on the front, or two lines with \\n"""
    g = film.group(name, at, on)
    X, Y, Z_ = size
    card, tape = film.paint('paper', color), film.look.toy('tape', '#E8D7B4', .35)
    box('box', (X, Y, Z_), (0, 0, Z_ / 2), card, .018, parent=g.obj)
    box('tape', (X + .004, .09, .006), (0, 0, Z_ + .001), tape, .002, parent=g.obj)
    for s in (-1, 1):
        box('tape', (.006, .09, Z_ * .34), (s * (X / 2 + .001), 0, Z_ * .84), tape, .002, parent=g.obj)
    if label:
        rows = label.split('\n')
        words('label', label, min(.13, Z_ * .5 / len(rows), X * .9 / max(1, max(len(q) for q in rows)) * .95), raw_mat('ink #14213A', '#14213A', .7), (0, -Y / 2 - .003, Z_ * .45), (90, 0, 0), g.obj, .002)
    g.half = V((X / 2, Y / 2, Z_ / 2))
    return g


@prop
def magnifier(film, r=.34, at=(0, 0, 0), color=None, on=None, name='magnifier'):
    """a magnifying glass. The middle of the lens is at `at`, and it looks toward -y"""
    g = film.group(name, at, on)
    m = film.look.toy('magnifier ' + (color or film.color), color or film.color, .3)
    lathe('ring', [(r, -.05), (r * 1.14, -.045), (r * 1.18, 0), (r * 1.14, .045), (r, .05), (r * .96, 0), (r, -.05)], m, 64, (0, 0, 0), (90, 0, 0), g.obj)
    lathe('lens', [(0, -.035), (r * .6, -.028), (r, 0), (r * .6, .028), (0, .035)], film.paint('glass', '#DDF3FB'), 64, (0, 0, 0), (90, 0, 0), g.obj)
    k = r / .34
    h = rod('handle', .06 * k, .62 * k, film.paint('rubber', '#22272E'), (0, 0, 0), (0, 0, 0), g.obj)
    h.location, h.rotation_euler = (r * 1.16 * .707 + .22 * k, 0, -r * 1.16 * .707 - .22 * k), (0, rad(-45), 0)
    return g


@prop
def squeegee(film, at=(0, 0, 0), width=.8, color=None, on=None, name='squeegee'):
    """the rubber edge is at z=0 and runs along x, the handle goes down and toward us"""
    g = film.group(name, at, on)
    m = film.look.toy('squeegee ' + (color or film.color), color or film.color, .3)
    box('rubber', (width, .03, .10), (0, 0, -.03), film.paint('rubber', '#22272E'), .008, parent=g.obj)
    box('bar', (width * .98, .08, .09), (0, -.03, -.10), m, .03, parent=g.obj)
    rod('handle', .045, .55, m, (0, -.13, -.36), (-22, 0, 0), g.obj)
    return g


@prop
def spray(film, at=(0, 0, 0), color=None, label='', on=None, name='spray bottle'):
    """a spray bottle, its nozzle points to -x"""
    g = film.group(name, at, on)
    c = color or film.color
    body, white = film.look.toy('spray ' + c, c, .3), film.look.toy('mark white', '#FFFFFF', .35)
    lathe('bottle', [(0, 0), (.17, 0), (.20, .03), (.20, .38), (.17, .47), (.08, .56), (.07, .62)], body, 48, parent=g.obj, sub=1)
    box('head', (.26, .11, .11), (-.05, 0, .69), white, .03, parent=g.obj)
    box('trigger', (.03, .05, .17), (-.11, 0, .58), white, .012, (0, 18, 0), g.obj)
    rod('nozzle', .028, .06, film.look.toy('pin', '#E5483B', .3), (-.20, 0, .70), (0, 90, 0), g.obj)
    if label:
        words('label', label, min(.07, .36 / (.82 * max(4, len(label)))), white, (0, -.203, .22), (90, 0, 0), g.obj, .003)
    return g


@prop
def battery(film, level=1., at=(0, 0, 0), size=1., on=None, name='battery'):
    """a see-through battery with a fill that can go down. battery.drain(2, 6, to=.15)"""
    g = film.group(name, at, on)
    P, s = g.obj, size
    dark = film.look.toy('battery', '#2B3442', .35)
    lathe('end', [(0, 0), (.30 * s, 0), (.33 * s, .03 * s), (.33 * s, .10 * s), (.30 * s, .12 * s), (0, .12 * s)], dark, 56, parent=P)
    lathe('end', [(0, 1.02 * s), (.30 * s, 1.02 * s), (.33 * s, 1.05 * s), (.33 * s, 1.11 * s), (.30 * s, 1.14 * s), (.12 * s, 1.14 * s), (.12 * s, 1.22 * s), (.10 * s, 1.24 * s), (0, 1.24 * s)], dark, 56, parent=P)
    lathe('glass', [(.305 * s, .11 * s), (.305 * s, 1.03 * s)], film.paint('glass', '#DDEBF5'), 56, parent=P)
    m = raw_mat('battery fill', '#35C46A', .35, .5, glow=.45)
    f = film.thing(lathe('fill', [(0, 0), (.27 * s, 0), (.27 * s, .88 * s), (0, .88 * s)], m, 48, (0, 0, .125 * s)), g, 'fill')
    f.put(0, size=(1, 1, max(.02, level)))
    def drain(t0, t1, to=.12, ease='lin'):
        f.size(t0, t1, (1, 1, max(.02, to)), ease)
        if to < .3:
            film.recolor(f, t0 + (t1 - t0) * .6, t1, '#E5483B'); film.glow(f, t0 + (t1 - t0) * .6, 999, .45, '#E5483B')
        return g
    g.drain = drain
    return g


@prop
def house(film, at=(0, 0, 0), size=1., color='#F3E6CF', roof='#C9533F', on=None, name='house'):
    """a little house. Its door looks toward -y"""
    g = film.group(name, at, on)
    P, s = g.obj, size
    wall, top, dark, glass_ = film.look.toy('wall ' + color, color, .6), film.look.toy('roof ' + roof, roof, .55), film.look.toy('door', '#2F5D8C', .4), raw_mat('window', '#BFE4F5', .15, .6, glow=.25)
    box('wall', (1.5 * s, 1.2 * s, .95 * s), (0, 0, .475 * s), wall, .03 * s, parent=P)
    prism('gable', [(-.75 * s, 0), (.75 * s, 0), (0, .62 * s)], 1.18 * s, wall, .01 * s, (0, 0, .94 * s), parent=P)
    for k in (-1, 1):
        box('roof', (1.10 * s, 1.44 * s, .09 * s), (k * .44 * s, 0, 1.27 * s), top, .03 * s, (0, k * 39.5, 0), P)
    box('door', (.30 * s, .05 * s, .56 * s), (-.30 * s, -.61 * s, .29 * s), dark, .02 * s, parent=P)
    ball('knob', .025 * s, (-.20 * s, -.645 * s, .28 * s), film.look.toy('robot gold', '#FFC341', .24), seg=16, parent=P)
    box('window', (.42 * s, .04 * s, .36 * s), (.32 * s, -.605 * s, .50 * s), glass_, .01 * s, parent=P)
    white = film.look.toy('mark white', '#FFFFFF', .35)
    for dx, dz, w, h in ((0, .20, .50, .05), (0, -.20, .50, .05), (-.23, 0, .05, .44), (.23, 0, .05, .44), (0, 0, .03, .40)):
        box('frame', (w * s, .06 * s, h * s), ((.32 + dx) * s, -.61 * s, (.50 + dz) * s), white, .008 * s, parent=P)
    return g


@prop
def coin(film, r=.2, at=(0, 0, 0), text='$', on=None, name='coin'):
    """a gold coin that stands up and looks toward -y"""
    g = film.group(name, at, on)
    m = film.paint('metal', '#F3B93A', rough=.26)
    lathe('coin', [(0, -.02), (r * .80, -.02), (r * .82, -.035), (r * .97, -.035), (r, -.02), (r, .02), (r * .97, .035), (r * .82, .035), (r * .80, .02), (0, .02)], m, 64, (0, 0, 0), (90, 0, 0), g.obj)
    words('mark', text, r * .95, film.paint('metal', '#D99A1E', rough=.3), (0, -.024, 0), (90, 0, 0), g.obj, .008)
    return g


# ================================================================ water, heat and growing things
@prop
def tank(film, width=2.2, depth=1.2, height=1.5, level=.75, water='#4FB6E8', edge='#2B3442', at=(0, 0, 0), on=None, name='tank'):
    """an open glass tank with water in it: a pond, an aquarium, a pool, a boiler. tank.fill(2, 4, .3) changes how full it is (0 to 1),
    film.recolor(tank.water, 2, 5, '#6E8F2E') turns the water green. tank.surface(t) is how high the water stands"""
    g = film.group(name, at, on)
    P, m, glass_, k = g.obj, film.look.toy('tank ' + edge, edge, .35), film.paint('glass', '#D6EEF7'), .035
    box('bottom', (width, depth, .08), (0, 0, .04), m, .03, parent=P)
    for x in (-1, 1):
        box('side', (k, depth - .04, height), (x * (width - k) / 2, 0, height / 2 + .04), glass_, .008, parent=P)
        for y in (-1, 1):
            box('post', (.06, .06, height), (x * (width - .06) / 2, y * (depth - .06) / 2, height / 2 + .04), m, .02, parent=P)
    for y in (-1, 1):
        box('side', (width - .04, k, height), (0, y * (depth - k) / 2, height / 2 + .04), glass_, .008, parent=P)
        box('rim', (width, .07, .07), (0, y * (depth - .07) / 2, height + .04), m, .02, parent=P)
    for x in (-1, 1):
        box('rim', (.07, depth, .07), (x * (width - .07) / 2, 0, height + .04), m, .02, parent=P)
    full = height - .12
    w = film.thing(box('water', (width - .09, depth - .09, full), (0, 0, full / 2), film.paint('liquid', water, solid=.62, tank=len(film.things)), .012), g, name + ' water')
    w.put(0, loc=(0, 0, .085), size=(1, 1, max(.02, level)))
    for p_ in w.obj.data.vertices:                                                         # grows from the bottom
        p_.co.z += full / 2
    def fill(t0, t1, to, ease='io'):
        w.size(t0, t1, (1, 1, max(.02, to)), ease)
        return g
    g.water, g.fill, g.surface = w, fill, lambda t: g.at(t).translation.z + .085 + full * track(t, *w.keys['size'])[2]
    return g


@prop
def steam(film, at, t0, t1, size=.09, rate=5, color='#FFFFFF', rise=.9):
    """soft little clouds that rise and fade: a hot cup, a dryer, smoke. at: a place or a Thing"""
    m, r = film.look.dust(color), film.rnd
    for k in range(int((t1 - t0) * rate)):
        t, a, b, big, life = t0 + k / rate, r.uniform(-.5, .5), r.uniform(0, 6), size * r.uniform(.6, 1.2), r.uniform(.9, 1.4)
        o = ball('steam', 1, (0, 0, 0), m, seg=20)
        o.visible_shadow = False
        def f(s, t=t, a=a, b=b, big=big, life=life):
            u = max(0., min(1., (s - t) / life))
            p = at.spot(s) if hasattr(at, 'spot') else V(at)
            return pose((p.x + .16 * a + .06 * sin(u * 5 + b), p.y + .05 * cos(u * 4 + b), p.z + rise * u), (0, 0, 0), max(1e-4, big * ease(min(1, u / .3)) * (1 + .5 * u) * (1 - ease((u - .45) / .55))))
        th = film.thing(o).drive(f)
        th.shown = [(t, True), (t + life, False)]
    return film


@prop
def flame(film, size=.3, at=(0, 0, 0), on=None, name='flame'):
    """a flame that flickers. size: how tall"""
    g = film.group(name, at, on)
    for c, k, y in (('#FF7A1A', 1., 0), ('#FFC93C', .62, -.16), ('#FFF3C4', .32, -.24)):
        o = lathe('flame', [(0, 0), (.20, .04), (.31, .16), (.33, .30), (.26, .50), (.14, .74), (.05, .92), (0, 1)], raw_mat('flame ' + c, c, .5, glow=1.3), 32, (0, y * size, .02 * size), parent=g.obj, sub=1)
        o.scale = (k * size, k * size * .8, k * size)
        o.visible_shadow = False
    g.extra.append(lambda t: ((0, 0, 0), (4 * sin(t * 13.1), 6 * sin(t * 17.3 + 1), 0), (1 + .07 * sin(t * 23), 1, 1 + .13 * sin(t * 19.7) + .06 * sin(t * 31))))
    return g


@prop
def thermometer(film, size=1.3, level=.25, at=(0, 0, 0), color='#E5483B', on=None, name='thermometer'):
    """stands up and looks toward -y. thermometer.to(2, 4, .9) makes it rise, from 0 to 1"""
    g = film.group(name, at, on)
    P, s, back = g.obj, size, film.look.toy('thermometer', '#F7FAFD', .4)
    box('board', (.34 * s, .07 * s, 1.0 * s), (0, .03 * s, .52 * s), back, .03 * s, parent=P)
    m, ink = raw_mat('thermometer fill ' + color, color, .3, .5, glow=.35), raw_mat('ink #14213A', '#14213A', .6)
    ball('bulb', .095 * s, (0, -.02 * s, .16 * s), m, (1, .7, 1), 32, P)
    rod('tube', .036 * s, .74 * s, film.look.toy('thermometer tube', '#DCE6F0', .2), (0, -.01 * s, .56 * s), parent=P)
    for k in range(9):
        box('tick', ((.08 if k % 4 == 0 else .05) * s, .008 * s, .012 * s), (.105 * s, -.008 * s, (.28 + .075 * k) * s), ink, 0, parent=P)
    f = film.thing(lathe('fill', [(0, 0), (.040 * s, 0), (.040 * s, .70 * s), (0, .70 * s)], m, 24, (0, -.016 * s, .20 * s)), g, 'fill')
    f.put(0, size=(1, 1, max(.02, level)))
    def to(t0, t1, much, ease='io'):
        f.size(t0, t1, (1, 1, max(.02, much)), ease)
        return g
    g.to = to
    return g


@prop
def plant(film, size=1., at=(0, 0, 0), pot='#D9734E', leaf='#4FA65B', grown=1., on=None, name='plant'):
    """a plant in a pot. With grown=0 it's only a pot: plant.grow(2, 5) makes it come up. film.recolor(plant.leaves, 4, 6, '#B08A3E') lets it dry out, plant.droop(4, 6) lets it hang"""
    g = film.group(name, at, on)
    s, P = size, g.obj
    lathe('pot', [(0, .02), (.20, .02), (.22, .05), (.29, .40), (.33, .41), (.34, .50), (.30, .51), (.28, .44), (0, .43)], film.look.toy('pot ' + pot, pot, .5), 48, parent=P, sub=1).scale = (s, s, s)
    top = film.group(name + ' top', (0, 0, .44 * s), g)
    green = film.look.toy(f'leaf {leaf} {len(film.things)}', leaf, .45)
    o = tube('stem', 12, .022 * s, green, top.obj, 8)
    set_tube(o, [(.03 * s * sin(k * .5), 0, .72 * s * k / 11) for k in range(12)])
    for k, (z, a, L) in enumerate(((.12, 20, .44), (.22, 200, .46), (.32, 90, .42), (.42, 300, .44), (.52, 150, .38), (.62, 340, .34), (.70, 60, .28))):
        q = lathe('leaf', [(0, 0), (.24, .22), (.33, .48), (.20, .82), (0, 1)], green, 20, (0, 0, z * s), (0, 0, 0), top.obj, 1)
        q.scale = (L * s, .16 * L * s, L * s)
        q.rotation_euler = (rad(62 - 5 * k), 0, rad(a))
    top.put(0, size=max(1e-3, grown))
    def grow(t0, t1, to=1., ease='back'):
        top.size(t0, t1, to, ease)
        return g
    def droop(t0, t1, much=38):
        top.turn(t0, t1, by=(0, much, 0))
        return g
    g.grow, g.droop, g.leaves = grow, droop, green
    return g


@prop
def rope(film, a, b, thick=.03, sag=.0, color='#D8B98A', name='rope'):
    """a rope between two things, and it follows them. a and b: a Thing, (Thing, (x, y, z) on it), or a place. sag: how much it hangs through"""
    def end(q):
        if isinstance(q, tuple) and hasattr(q[0], 'spot'):
            return lambda t: q[0].spot(t, q[1])
        return q.spot if hasattr(q, 'spot') else lambda t: V(q)
    A, B, n = end(a), end(b), 20
    o = tube(name, n, thick, film.look.toy('rope ' + color, color, .8), None, 8)
    film.every_frame(lambda f, t: set_tube(o, [A(t).lerp(B(t), k / (n - 1)) - V((0, 0, sag * 4 * (k / (n - 1)) * (1 - k / (n - 1)))) for k in range(n)], f))
    return o


# ================================================================ everyday things
@prop
def cup(film, size=.5, at=(0, 0, 0), color='#F4F1EA', drink='#5B3A26', on=None, name='cup'):
    """a mug with something in it. Hot? film.steam(cup, 0, 15)"""
    g = film.group(name, at, on)
    s, m = size, film.look.toy('cup ' + color, color, .3)
    o = lathe('cup', [(0, .02), (.36, .02), (.42, .07), (.44, .18), (.44, .92), (.42, .96), (.39, .92), (.39, .14), (0, .10)], m, 56, parent=g.obj, sub=1)
    o.scale = (s, s, s)
    lathe('drink', [(0, .80 * s), (.392 * s, .80 * s)], film.look.toy('drink ' + drink, drink, .15), 48, parent=g.obj)
    h = tube('handle', 14, .06 * s, m, g.obj, 10)
    set_tube(h, [((.42 + .30 * sin(pi * i / 13)) * s, 0, (.26 + .46 * i / 13) * s) for i in range(14)])
    return g


@prop
def phone(film, text='', size=1.4, at=(0, 0, 0), screen='#F4F8FF', ink='#14213A', on=None, name='phone'):
    """a phone that stands up and looks toward -y. phone.show(3, '14 missed\\ncalls', '#E5483B') changes what's on it"""
    g = film.group(name, at, on)
    w, h, P = size * .49, size, g.obj
    o = prism('phone', rounded([(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], .075 * size, 8), .055 * size, film.look.toy('phone', '#1B2230', .25), .014 * size, parent=P)
    pages = []
    def page(words_, back, ink_):
        p = film.group(name + ' screen', (0, -(.0285 + .0012 * len(pages)) * size, h / 2), g)
        q = prism('screen', rounded([(-w * .455, -h * .474), (w * .455, -h * .474), (w * .455, h * .474), (-w * .455, h * .474)], .055 * size, 8), .002, raw_mat('screen ' + back, back, .35, .4, glow=.30), 0, parent=p.obj)
        if words_:
            long = max(len(x) for x in words_.split('\n'))
            words('screen words', words_, min(.15 * size, w * 1.18 / max(3, long)), raw_mat('screen ink ' + ink_, ink_, .5), (0, -.004, 0), (90, 0, 0), p.obj, .002)
        pages.append(p)
        return p
    page(text, screen, ink)
    def show(t, words_, back=None, ink_=None):
        pages[-1].hide(t)
        page(words_, back or screen, ink_ or ('#FFFFFF' if back else ink)).only(t)
        film.sound('pop', t, .4)
        return g
    g.show = show
    return g


@prop
def car(film, at=(0, 0, 0), color='#E5483B', size=1., on=None, name='car'):
    """a little toy car, about 2.6 long. It looks toward +x. car.go(1, 3, 4) drives it 4 forward with its wheels turning.
    Places on it don't change with size: the roof is at z=1.2, the hood at (.95, 0, .72), the middle of the windshield at (.43, 0, .94)"""
    g = film.group(name, at, on)
    s, P = 1., empty(name + ' body', g.obj)
    g.put(0, size=size)
    m, glass_, trim = film.look.toy('car ' + color, color, .22), raw_mat('car glass', '#22344F', .12, .8), film.look.toy('car trim', '#2B3138', .5)
    low = [(-1.28, .24), (1.24, .24), (1.32, .36), (1.30, .56), (1.10, .68), (.55, .74), (-1.18, .74), (-1.32, .62), (-1.34, .36)]
    prism('car', rounded(low, .10, 6), 1.18, m, .10, parent=P, seg=5)
    cab = [(-1.00, .70), (.62, .70), (.20, 1.20), (-.72, 1.20)]
    prism('cabin', rounded(cab, .12, 6), 1.02, m, .09, parent=P, seg=5)
    for y in (-1, 1):
        prism('window', rounded([(-.80, .76), (-.24, .76), (-.24, 1.10), (-.62, 1.10)], .05, 5), .02, glass_, .006, (0, y * .512, 0), parent=P)
        prism('window', rounded([(-.14, .76), (.46, .76), (.15, 1.10), (-.14, 1.10)], .05, 5), .02, glass_, .006, (0, y * .512, 0), parent=P)
        ball('light', .10, (1.27, y * .40, .50), raw_mat('headlight', '#FFF6D8', .2, .6, glow=.5), (.45, 1, 1), 24, P)
        ball('light', .08, (-1.31, y * .42, .52), raw_mat('tail light', '#C2281E', .2, .6, glow=.3), (.4, 1, 1), 24, P)
        box('handle', (.16, .03, .03), (-.28, y * .60, .64), trim, .01, parent=P)
    prism('windshield', [(-.44, -.19), (.44, -.19), (.40, .22), (-.40, .22)], .02, glass_, .006, (.425, 0, .94), (-50, 0, 90), P)
    box('bumper', (.10, 1.12, .12), (1.28, 0, .29), trim, .04, parent=P); box('bumper', (.10, 1.12, .12), (-1.31, 0, .29), trim, .04, parent=P)
    wheels = []
    for x in (-.82, .80):
        for y in (-1, 1):
            w = film.wheel(.27 * s, .17 * s, (x * s, y * .55 * s, .27 * s), hub='#E9EDF2', on=g, name=name + ' wheel')
            if y > 0:
                w.put(0, rot=(0, 0, 180))
            wheels.append((w, y))
    def go(t0, t1, far, ease='io'):
        a = g.keys['rot'][-1][1][2]
        g.move(t0, t1, by=(far * cos(rad(a)), far * sin(rad(a)), 0), ease=ease)
        for w, y in wheels:
            w.turn(t0, t1, by=(0, deg(far / (w.r * size)) * (-1 if y > 0 else 1), 0), ease=ease)
        return g
    g.go, g.wheels, g.body = go, [w for w, _ in wheels], P
    return g


@prop
def tooth(film, size=1., at=(0, 0, 0), color='#FBF8F0', on=None, name='tooth'):
    """a big back tooth that stands on its roots, about 1.3 tall. It looks toward -y"""
    g = film.group(name, at, on)
    m = film.look.toy('tooth ' + color, color, .22)
    parts = [loft('p', [(.46, 0), (.47, .24, .20, 2.4), (.56, .34, .29, 2.6), (.74, .43, .37, 2.8), (.92, .45, .39, 2.9), (1.06, .40, .34, 2.7), (1.10, 0)], m, 'z', 40, 1)]
    parts += [ball('p', .19, (x * .20, y * .16, 1.05), m, (1, 1, .72), 24) for x in (-1, 1) for y in (-1, 1)]
    parts += [lathe('p', [(0, 0), (.05, .01), (.10, .12), (.16, .40), (.20, .70), (0, .72)], m, 24, (x * .19, 0, 0), (0, x * 5, 0)) for x in (-1, 1)]
    o = melt('tooth', parts, m, .016, 34, g.obj)
    o.scale = (size,) * 3
    return g


@prop
def sun(film, size=.6, at=(0, 2, 4), color='#FFC83D', on=None, name='sun'):
    """a friendly sun with rays that turn slowly. It looks toward -y"""
    g = film.group(name, at, on)
    m = raw_mat('sun ' + color, color, .4, .4, glow=.55)
    ball('sun', size * .62, (0, 0, 0), m, (1, .45, 1), 48, g.obj)
    rays = film.group('rays', (0, .05, 0), g)
    for k in range(12):
        a = 2 * pi * k / 12
        L = .34 if k % 2 == 0 else .24
        o = loft('ray', [(0, 0), (.001, .085 * size, .05 * size, 2), (L * size, .02 * size, .02 * size, 2), (L * size + .001, 0)], m, 'z', 16, 1, rays.obj)
        o.location, o.rotation_euler = (sin(a) * size * .74, 0, cos(a) * size * .74), (0, a, 0)
    rays.turn(0, 60, by=(0, 360, 0), ease='lin')
    return g


@prop
def pipe(film, points, r=.12, color='#C98A4B', kind='metal', on=None, name='pipe'):
    """a pipe or a hose through a row of places: film.pipe([(0,0,0), (0,0,1), (1,0,1)]). see_through: kind='glass'"""
    g = film.group(name, (0, 0, 0), on)
    P, out = [V(p) for p in points], []
    for i, p in enumerate(P):                                                              # round corners
        if 0 < i < len(P) - 1:
            a, b = P[i - 1], P[i + 1]
            q = min(r * 2.2, (a - p).length * .45, (b - p).length * .45)
            s, e = p + (a - p).normalized() * q, p + (b - p).normalized() * q
            out += [s * (1 - u) ** 2 + p * 2 * u * (1 - u) + e * u * u for u in (k / 6 for k in range(7))]
        else:
            out.append(p)
    long = [0.]
    for a, b in zip(out, out[1:]):
        long.append(long[-1] + (b - a).length)
    def along(u):
        d = max(0., min(1., u)) * long[-1]
        i = next((i for i in range(1, len(long)) if long[i] >= d), len(long) - 1)
        k = (d - long[i - 1]) / max(1e-6, long[i] - long[i - 1])
        return out[i - 1].lerp(out[i], k)
    n = max(12, 8 * len(points))
    o = tube('pipe', n, r, film.paint(kind, color), g.obj, 16)
    set_tube(o, [along(k / (n - 1)) for k in range(n)])
    g.along = along                                                                        # 0 is the start, 1 is the end: for drops that travel through it
    return g


@prop
def trail(film, points, t0, t1, r=.03, color='#3DA9F5', name='trail'):
    """a line that draws itself along a row of places between two seconds: water running down a beam, a cable, a route. trail.hide(t) takes it away"""
    P, long = [V(p) for p in points], [0.]
    for a, b in zip(P, P[1:]):
        long.append(long[-1] + (b - a).length)
    def at(d):
        i = next((i for i in range(1, len(long)) if long[i] >= d - 1e-9), len(long) - 1)
        return P[i - 1].lerp(P[i], (d - long[i - 1]) / max(1e-6, long[i] - long[i - 1]))
    n, g = 28, film.group(name)
    o = tube(name, n, r, film.look.toy('trail ' + color, color, .15), g.obj, 8)
    film.every_frame(lambda f, t: set_tube(o, [at(long[-1] * ease((t - t0) / max(1e-3, t1 - t0)) * k / (n - 1) + 1e-4 * k) for k in range(n)], f))
    g.shown.append((t0, True))
    return g


@prop
def dollhouse(film, width=2.7, depth=1.3, floors=1, attic=True, wall='#6FA39A', outside='#D9573F', roof='#3B4A57', light=1., at=(0, 0, 0), on=None, name='house'):
    """a house that's open at the front, so we see inside: for leaks, heat, pipes, cables, dust. He fits in every room, and in the middle of the attic.
    house.floor(0) is the height of the ground floor, house.floor(1) the one above it (the attic is the last one). Use it for his z or a thing's z.
    light: how bright the lamps inside are, 0 is off. house.beam(u) is a place on the underside of the left roof beam, in front: 0 at the gutter, 1 at the top. house.roof(u) is the same on top of the roof"""
    g = film.group(name, at, on)
    P, wood, paint_, ceiling, brick = g.obj, film.paint('wood', '#D9A066', along=0), film.look.toy('room ' + wall, wall, .7), film.look.toy('ceiling', '#F3EDE2', .7), film.look.toy('outside ' + outside, outside, .6)
    high, slab = 1.32, .11
    step = high + slab
    foot = .07
    for k in range(floors + (1 if attic else 0)):
        z = foot + k * step
        if k:
            box('ceiling', (width + .12, depth, slab - .03), (0, 0, z - slab / 2 - .015), ceiling, .012, parent=P)
        box('floor', (width + (.12 if k else .24), depth + (0 if k else .10), .03 if k else .07), (0, 0, z - (.015 if k else .035)), wood, .01, parent=P)
        if k < floors:
            box('wall', (width, .07, high), (0, depth / 2, z + high / 2), paint_, 0, parent=P)
            for s in (-1, 1):
                box('side', (.10, depth, high), (s * (width / 2 + .01), 0, z + high / 2), brick, .015, parent=P)
            box('window', (.46, .03, .42), (width * .24, depth / 2 - .045, z + high * .60), raw_mat('window', '#BFE4F5', .15, .6, glow=.35), .01, parent=P)
            for dx, dz, w_, h_ in ((0, .23, .54, .05), (0, -.23, .54, .05), (-.25, 0, .05, .50), (.25, 0, .05, .50), (0, 0, .03, .44)):
                box('frame', (w_, .05, h_), (width * .24 + dx, depth / 2 - .05, z + high * .60 + dz), ceiling, .008, parent=P)
    if not attic:
        box('ceiling', (width + .12, depth, slab - .03), (0, 0, foot + floors * step - slab / 2 - .015), ceiling, .012, parent=P)
    base, tilt, over = foot + floors * step, rad(42), .22
    rise, run_ = (width / 2) * math.tan(tilt), width / 2 + over
    long = run_ / cos(tilt)
    if attic:
        prism('gable', [(-width / 2, 0), (width / 2, 0), (0, rise)], .05, film.look.toy('attic', '#7A5138', .8), 0, (0, depth / 2, base), parent=P)
        for s in (-1, 1):
            q = empty('slope', P, (s * run_, 0, base - over * math.tan(tilt)))
            q.rotation_euler = (0, -tilt if s < 0 else tilt + pi, 0)
            up = 1 if s < 0 else -1
            for y in (-depth / 2 + .04, 0, depth / 2 - .04):
                box('beam', (long, .09, .11), (long / 2, y, up * .055), wood, .012, parent=q)
            box('deck', (long + .02, depth + .06, .035), (long / 2, 0, up * .128), film.paint('wood', '#B98253', along=0), .006, parent=q)
            n = 8
            for i in range(n):
                o = box('shingle', (long / n * 1.28, depth + .14, .035), (long * (i + .5) / n, 0, up * (.165 + .004)), film.look.toy('roof ' + roof, roof, .7), .012, parent=q)
                o.rotation_euler = (0, up * rad(5), 0)
        o = rod('ridge', .07, depth + .18, film.look.toy('roof ' + roof, roof, .7), (0, 0, base + rise + .135), (90, 0, 0), P)
    g.floor = lambda k=0: foot + k * step
    under = lambda u, lift=0.: V((-run_ + cos(tilt) * long * u - sin(tilt) * lift, -depth / 2 - .01, base - over * math.tan(tilt) + sin(tilt) * long * u + cos(tilt) * lift))
    g.beam = lambda u: tuple(under(u, -.02))
    g.roof = lambda u: tuple(under(u, .19) + V((0, depth / 2, 0)))
    g.width, g.depth = width, depth
    for z, w in [(foot + k * step + 1.08, 11.) for k in range(floors)] + ([(base + rise * .55, 6.)] if attic else []):       # a warm lamp in every room
        if light:
            q = lamp((0, -depth * .22, z), (0, 0, 0), .16, w * light, '#FFE3B5', 'POINT', spec=0)
            q.parent = P
    return g


@prop
def flow(film, points, t0, t1, color='#FF9A2E', amount=3, size=.30, speed=1.2, name='flow'):
    """arrows that keep travelling along a row of places: air, heat, water, money, traffic. amount: how many at the same time, speed: units a second.
    Blocked halfway? End this one there, and start another flow that turns back"""
    P, long = [V(p) for p in points], [0.]
    for a, b in zip(P, P[1:]):
        long.append(long[-1] + (b - a).length)
    def at(d):
        i = next((i for i in range(1, len(long)) if long[i] >= d - 1e-9), len(long) - 1)
        return P[i - 1].lerp(P[i], (d - long[i - 1]) / max(1e-6, long[i] - long[i - 1])), (P[i] - P[i - 1]).normalized()
    m, s, trip, out = raw_mat('flow ' + color, color, .35, .5, glow=.45), size, long[-1] / speed, []
    shape = rounded([(-.17, -.5), (.17, -.5), (.17, .02), (.40, .02), (0, .5), (-.40, .02), (-.17, .02)][::1], .035, 4)
    for k in range(amount):
        g = film.group(f'{name} {k}')
        prism('arrow', [(x * s, z * s) for x, z in shape], .24 * s, m, .05 * s, parent=g.obj)
        def f(t, k=k):
            u = ((t - t0) / trip + k / amount) % 1. if trip else 0.
            born = t - u * trip                                                            # when this arrow set off: after t1 no new ones start
            p, d = at(u * long[-1])
            grow = min(1., u / .14, (1 - u) / .14) * (1. if born <= t1 else 0.) * ease((t - t0) / .25)
            side = d.cross(V((0, 1, 0)))
            side = side.normalized() if side.length > 1e-3 else V((1, 0, 0))
            front = d.cross(side).normalized()
            R = Matrix((side, -front if front.y < 0 else front, d)).transposed()
            return Matrix.Translation(p) @ R.to_4x4() @ Matrix.Diagonal((max(1e-3, ease(grow)),) * 3 + (1,))
        g.drive(f).only(t0, t1 + trip)
        out.append(g)
    return out


@prop
def ice(film, size=(.8, .6, .7), icicles=4, color='#9FDDF7', seed=2, at=(0, 0, 0), on=None, name='ice'):
    """a chunky block of ice with a little frost on top. Put it over something and let it grow: ice.appear(3, .8), or ice.size(3, 5, 1). icicles hang from its front edge"""
    g, r = film.group(name, at, on), random.Random(seed)
    X, Y, Z_ = size
    k = min(size)
    clear, frost = film.paint('liquid', color, solid=.46), film.look.toy('frost', '#F7FCFF', .75)
    parts = [box('p', (X * .84, Y * .84, Z_ * .88), (0, 0, Z_ * .46), clear, k * .10, (0, 0, r.uniform(-4, 4)))]
    for _ in range(7):
        a, q = r.uniform(0, 2 * pi), r.uniform(.34, .52)
        parts.append(box('p', (X * q, Y * q, Z_ * q), (cos(a) * X * .30, sin(a) * Y * .30, Z_ * r.uniform(.24, .74)), clear, k * .07, (r.uniform(-14, 14), r.uniform(-14, 14), r.uniform(0, 90))))
    melt('ice', parts, clear, max(.012, k * .028), 3, g.obj)
    melt('frost', [ball('p', k * r.uniform(.07, .12), (X * (-.40 + .80 * i / 8), -Y * .12 + Y * r.uniform(-.24, .24), Z_ * r.uniform(.90, .97)), frost, (1.7, 1.3, .62), 18) for i in range(9)], frost, max(.010, k * .020), 6, g.obj)
    for i in range(icicles):
        x, L = X * (-.34 + .68 * (i + .5) / icicles) + r.uniform(-.02, .02) * X, k * r.uniform(.16, .34)
        lathe('icicle', [(0, -L), (k * .018, -L * .72), (k * .045, -L * .2), (k * .055, 0), (0, k * .03)], frost, 20, (x, -Y * .43, Z_ * .10), parent=g.obj, sub=1)
    return g
