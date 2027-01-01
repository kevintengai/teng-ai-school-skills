"""Three finished looks. Each one decides the light, the place, and how wood, plastic, metal and glass look in it.

    toy     a sunny workbench. Shiny plastic, real wood, tools blurred on the wall. Warm and playful
    clay    a little paper stage. Everything is soft modelling clay. Gentle and handmade
    studio  one big color, like a product photo. Clean and modern. Takes the brand's color
"""
from .basics import *


def _noise_bump(m, scale, strength, detail=3, stretch=(1, 1, 1), dist=.01):
    N, L = nodes(m)
    tc, mp, nz, bp = (N.new('ShaderNode' + n) for n in ('TexCoord', 'Mapping', 'TexNoise', 'Bump'))
    mp.inputs['Scale'].default_value = stretch
    nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = scale, detail
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = strength, dist
    L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs['Vector']); L.new(nz.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], bsdf(m).inputs['Normal'])
    return m


def _grain(m, color, dark, along, seed, much=.75, fine=15, long=1.1, bump=.16):
    """wood: streaks that run one way (along: 0 is x, 1 is y, 2 is z)"""
    N, L = nodes(m)
    tc, sc, nz, mr, mx, bp = (N.new('ShaderNode' + n) for n in ('TexCoord', 'VectorMath', 'TexNoise', 'MapRange', 'Mix', 'Bump'))
    sc.operation, mx.data_type = 'MULTIPLY_ADD', 'RGBA'
    sc.inputs[1].default_value, sc.inputs[2].default_value = tuple(long if i == along else fine for i in range(3)), (seed, seed * 1.7, seed * .6)
    nz.inputs['Detail'].default_value, nz.inputs['Scale'].default_value = 3, 1
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value, mr.inputs['To Max'].default_value = .46, .70, much
    k = sockets(mx)
    k['A_Color'].default_value, k['B_Color'].default_value = (*rgb(color), 1), (*rgb(dark), 1)
    L.new(tc.outputs['Object'], sc.inputs[0]); L.new(sc.outputs[0], nz.inputs['Vector']); L.new(nz.outputs[0], mr.inputs['Value'])
    L.new(mr.outputs[0], k['Factor_Float']); L.new(k['Result_Color'], bsdf(m).inputs['Base Color'])
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = bump, .01
    L.new(nz.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], bsdf(m).inputs['Normal'])
    return m


def _see_through(name, color, strength=.18, rough=.05, tint=.55):
    """glass and water that stay clear on any graphics card: a light edge, a clean middle"""
    from . import basics
    if name in basics._mats:
        return basics._mats[name]
    m = raw_mat(name, color, rough, .8, spec=.6)
    N, L = nodes(m)
    lw, mr, tr, mx = (N.new('ShaderNode' + n) for n in ('LayerWeight', 'MapRange', 'BsdfTransparent', 'MixShader'))
    lw.inputs[0].default_value = .35
    mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = strength, .92
    c = rgb(color)
    tr.inputs[0].default_value = (*[1 - (1 - x) * tint for x in c], 1)
    L.new(lw.outputs['Facing'], mr.inputs['Value']); L.new(mr.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(bsdf(m).outputs[0], mx.inputs[2]); L.new(mx.outputs[0], surface(m))
    m.surface_render_method = 'BLENDED'
    m.use_transparency_overlap = False
    return m


class Look:
    name, sky, ambient, exposure = 'toy', '#CFE0F5', .5, 0.

    def __init__(self, film):
        self.film, self.n = film, 0
        w = bpy.data.worlds.new('sky')
        film.scene.world = w
        if w.node_tree is None:
            w.use_nodes = True
        bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
        bg.inputs[0].default_value, bg.inputs[1].default_value = (*rgb(self.sky), 1), self.ambient
        film.scene.view_settings.view_transform, film.scene.view_settings.exposure = 'Khronos PBR Neutral', self.exposure
        self.place()

    def place(self):
        pass

    def key(self, kind, color, more):
        return f'{kind} {color} ' + ' '.join(f'{k}={v}' for k, v in sorted(more.items()))

    def toy(self, name, color, rough=.28):
        """what the robot is made of"""
        return raw_mat(name, color, rough, .65)

    def paint(self, kind, color, **more):
        """kind: plastic, wood, metal, rubber, glass, paper, cloth, liquid, glow, stone. wood takes along=0, 1 or 2 for the way the grain runs"""
        name = self.key(kind, color, more)
        from . import basics
        if name in basics._mats:
            return basics._mats[name]
        if kind == 'wood':
            self.n += 1
            return _grain(raw_mat(name, color, .48, .14), color, more.get('dark') or shade(color, -.18), more.get('along', 0), more.get('seed', self.n * 2.3), bump=more.get('bump', .16))
        if kind == 'metal':
            return raw_mat(name, color, more.get('rough', .28), .0, metal=1.)
        if kind == 'rubber':
            return _noise_bump(raw_mat(name, color, .62, 0, spec=.35), 60, .05)
        if kind == 'glass':
            return _see_through(name, color, more.get('solid', .07), .04, .28)
        if kind == 'liquid':
            return _see_through(name, color, more.get('solid', .34), .05, .75)
        if kind == 'paper':
            return _noise_bump(raw_mat(name, color, .85, 0, spec=.2), 90, .04)
        if kind == 'cloth':
            return _noise_bump(raw_mat(name, color, .95, 0, spec=.1, sheen=.5), 130, .12)
        if kind == 'glow':
            return raw_mat(name, color, .4, glow=more.get('strength', 2.5))
        if kind == 'stone':
            return _noise_bump(raw_mat(name, color, .88, 0, spec=.25), 7, .35, 6, dist=.03)
        return raw_mat(name, color, more.get('rough', .28), .65)

    def dust(self, color=None):
        c = color or self.dust_color
        name = 'dust ' + c
        from . import basics
        new = name not in basics._mats
        m = raw_mat(name, c, 1., glow=.16)
        if new:
            N, L = nodes(m)
            lw, mr, tr, mx = (N.new('ShaderNode' + n) for n in ('LayerWeight', 'MapRange', 'BsdfTransparent', 'MixShader'))
            lw.inputs[0].default_value = .5
            mr.interpolation_type = 'SMOOTHSTEP'
            mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value, mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = .08, .80, .70, 0
            L.new(lw.outputs['Facing'], mr.inputs['Value']); L.new(mr.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(bsdf(m).outputs[0], mx.inputs[2]); L.new(mx.outputs[0], surface(m))
            m.surface_render_method = 'BLENDED'
            m.use_transparency_overlap = False
        return m
    dust_color = '#E9D9C2'


class Toy(Look):
    """a workbench in the afternoon"""
    name, sky, ambient = 'toy', '#BFD4EE', .42

    def place(self):
        f = self.film
        for i in range(11):                                                                 # the bench: real boards, each with its own grain
            y = -7.3 + i * 1.72
            c = ('#E0C39B', '#D8B98F', '#E4C9A3', '#DBBD94', '#E1C59E')[i % 5]
            box('bench', (64, 1.70, .5), ((i * 3.7) % 5 - 2, y, -.25), self.paint('wood', c, along=0, dark=shade(c, -.20), seed=i * 7.1, bump=.18), .025)
        wall = raw_mat('wall', '#3E6C78', .85, spec=.2)
        N, L = nodes(wall)                                                                 # a pegboard: rows of little holes
        geo, sep = N.new('ShaderNodeNewGeometry'), N.new('ShaderNodeSeparateXYZ')
        L.new(geo.outputs['Position'], sep.inputs[0])
        parts = []
        for k in (0, 2):
            a, b, c = N.new('ShaderNodeMath'), N.new('ShaderNodeMath'), N.new('ShaderNodeMath')
            a.operation, b.operation, c.operation = 'DIVIDE', 'FRACT', 'SUBTRACT'
            a.inputs[1].default_value, c.inputs[1].default_value = .82, .5
            L.new(sep.outputs[k], a.inputs[0]); L.new(a.outputs[0], b.inputs[0]); L.new(b.outputs[0], c.inputs[0])
            parts.append(c)
        cb, ln, mr, mx = N.new('ShaderNodeCombineXYZ'), N.new('ShaderNodeVectorMath'), N.new('ShaderNodeMapRange'), N.new('ShaderNodeMix')
        ln.operation, mx.data_type = 'LENGTH', 'RGBA'
        L.new(parts[0].outputs[0], cb.inputs[0]); L.new(parts[1].outputs[0], cb.inputs[1]); L.new(cb.outputs[0], ln.inputs[0]); L.new(ln.outputs['Value'], mr.inputs['Value'])
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = .10, .15
        k = sockets(mx)
        k['A_Color'].default_value, k['B_Color'].default_value = (*rgb('#2F5F6C'), 1), (*rgb('#3F7482'), 1)
        L.new(mr.outputs[0], k['Factor_Float']); L.new(k['Result_Color'], bsdf(wall).inputs['Base Color'])
        side = raw_mat('side wall', '#3A6D7B', .9, spec=.15)
        mesh('wall', [(-26, 10.5, -6), (26, 10.5, -6), (26, 10.5, 30), (-26, 10.5, 30)], [(0, 1, 2, 3)], wall, False)
        for x in (-26, 26):
            mesh('wall', [(x, 10.5, -6), (x, -30, -6), (x, -30, 30), (x, 10.5, 30)], [(0, 1, 2, 3)], side, False)
        self.tools()
        self.clutter()
        lamp((-7.5, -8.5, 11), (.2, .3, .6), 3.2, 2500, '#FFEFD6')                          # the sun from the upper left, warm
        lamp((6.5, -8.0, 5.0), (.3, 0, .8), 5.5, 520, '#DCEAFF', spec=.25)                  # the room from the right, cool and soft
        lamp((4.8, 5.2, 6.2), (.2, 0, .9), 2.4, 800, '#FFF3DD')                             # a light from behind, so he stands out from the wall
        lamp((-5.0, 4.4, 4.2), (-.2, 0, .9), 2.0, 380, '#FFE2B8')
        lamp((-3.0, 6.5, 9.0), (-1.5, 10.5, 4.5), 3.5, 900, '#FFD9A0')                      # and one that warms the wall

    def tools(self):
        red, yel, blu, steel, wood = self.paint('plastic', '#D9483B'), self.paint('plastic', '#F2B12E'), self.paint('plastic', '#3B7DD8'), self.paint('metal', '#AEB8C0', rough=.35), self.paint('wood', '#C98F55', along=2)
        y = 10.1
        def hang(name, x, z, turn, parts):
            g = empty(name, None, (x, y, z))
            g.rotation_euler = (0, rad(turn), 0)
            for o in parts:
                o.parent = g
        hang('hammer', -4.6, 5.2, 8, [box('h', (.42, .34, 4.2), (0, 0, -1.2), wood, .15), box('h', (2.3, .62, .78), (0, 0, 1.1), steel, .14), box('h', (.5, .7, .9), (1.1, 0, 1.1), red, .1)])
        ring = rounded([(-.95, .2), (-.95, 1.1), (-.35, 1.1), (-.35, .55), (.35, .55), (.35, 1.1), (.95, 1.1), (.95, .2), (.38, -.45), (-.38, -.45)], .14, 4)
        hang('wrench', -1.4, 6.4, -12, [box('w', (.58, .24, 3.6), (0, 0, -2.0), steel, .1), prism('w', ring, .3, steel, .04)])
        hang('driver', 1.4, 5.6, 6, [lathe('d', [(0, -2.2), (.40, -2.1), (.46, -1.4), (.38, -.6), (.46, .1), (.3, .35), (0, .35)], yel, 24), rod('d', .1, 2.6, steel, (0, 0, 1.6))])
        hang('driver', 2.9, 5.2, -5, [lathe('d', [(0, -2.0), (.36, -1.9), (.42, -1.3), (.34, -.6), (.42, .1), (.28, .3), (0, .3)], red, 24), rod('d', .09, 2.1, steel, (0, 0, 1.3))])
        blade = [(-.5, -2.6), (.5, -2.6), (.95, 2.2), (-.5, 2.2)]
        hang('saw', 5.6, 5.9, 18, [prism('s', blade, .08, steel, .01), box('s', (1.7, .4, 1.3), (.1, 0, 2.7), blu, .25)])

    def clutter(self):
        """big everyday things around him, so you can tell how small he is"""
        f = self.film
        cream, stripe, coffee = self.paint('plastic', '#F6EEDF', rough=.2), self.paint('plastic', '#E2574C', rough=.2), raw_mat('coffee', '#3A1E10', .12, .6)
        g = empty('mug', None, (3.35, 4.9, 0))
        lathe('mug', [(0, .04), (.74, .04), (.86, .12), (.90, .4), (.90, 1.85), (.86, 1.92), (.80, 1.85), (.80, .3), (0, .22)], cream, 64, parent=g, sub=1)
        lathe('mug', [(.907, .62), (.912, .66), (.912, 1.02), (.907, 1.06)], stripe, 64, parent=g)
        lathe('mug', [(0, 1.62), (.805, 1.62)], coffee, 48, parent=g)
        h = tube('handle', 14, .12, cream, g)
        set_tube(h, [(.86 + .62 * sin(pi * i / 13), 0, .55 + .85 * i / 13) for i in range(14)])
        g.rotation_euler.z = rad(-35)
        t = empty('tape', None, (-5.2, 6.9, 0))
        t.rotation_euler.z = rad(30)
        yel, blk, steel = self.paint('plastic', '#F4B72F'), self.paint('rubber', '#22272E'), self.paint('metal', '#C9CED3', rough=.3)
        box('tape', (1.55, .82, 1.45), (0, 0, .74), yel, .28, parent=t, seg=6)
        lathe('tape', [(0, .03), (.44, .03), (.48, .0), (.48, -.05)], blk, 48, (0, -.42, .76), (90, 0, 0), t)
        box('tape', (1.1, .5, .03), (1.15, 0, .09), yel, .01, parent=t); box('tape', (.05, .56, .2), (1.7, 0, .12), steel, .01, parent=t)
        for x, y, a, s in ((4.9, 3.1, 32, 1.), (-3.1, 1.6, 118, 1.), (5.4, 1.9, 70, 1.1)):                # nothing lies in front: that's where the words go
            self.screw((x, y, 0), a, s)
        for x, y, s in ((4.3, 2.6, 1.), (-2.5, 2.1, .9), (-4.3, 2.4, 1.2)):
            self.nut((x, y, 0), s)
        p = empty('pencil', None, (-1.9, 4.9, .13))
        p.rotation_euler = (0, 0, rad(-12))
        self.pencil(p, length=3.3)

    def screw(self, at, turn, s=1.):
        m = self.paint('metal', '#D8B36A', rough=.32)
        g = empty('screw', None, (at[0], at[1], at[2] + .115 * s))
        g.rotation_euler, g.scale = (0, rad(83), rad(turn)), (s, s, s)
        lathe('screw', [(0, .36), (.13, .36), (.14, .33), (.055, .24)], m, 28, parent=g)
        prof = [(.055, .24)]
        for k in range(9):
            z = .22 - k * .062
            r = .052 * (1 - max(0, k - 5) * .22)
            prof += [(r, z), (r + .026, z - .02), (r, z - .045)]
        lathe('screw', prof + [(0, -.37)], m, 20, parent=g)
        return g

    def nut(self, at, s=1.):
        m = self.paint('metal', '#B9C2CA', rough=.3)
        g = empty('nut', None, at)
        g.scale = (s, s, s)
        n, R, r, h = 6, .20, .105, .13
        v, f = [], []
        k = 36
        for z in (0, h):
            v += [(min(R / max(.866, cos((a := 2 * pi * i / k) % (pi / 3) - pi / 6)) * .93, R) * cos(a), min(R / max(.866, cos(a % (pi / 3) - pi / 6)) * .93, R) * sin(a), z) for i in range(k)]
            v += [(r * cos(2 * pi * i / k), r * sin(2 * pi * i / k), z) for i in range(k)]
        for i in range(k):
            j = (i + 1) % k
            f += [(i, j, 2 * k + j, 2 * k + i), (k + j, k + i, 3 * k + i, 3 * k + j), (2 * k + i, 2 * k + j, 3 * k + j, 3 * k + i), (j, i, k + i, k + j)]
        o = mesh('nut', v, f, m, True, g)
        b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments, b.limit_method, b.harden_normals = .012, 2, 'ANGLE', True
        return g

    def pencil(self, g, color='#3DA35D', length=4.6):
        hexa = [(.13 * cos(pi / 3 * i), .13 * sin(pi / 3 * i)) for i in range(6)]
        prism('pencil', hexa, length, self.paint('plastic', color), .012, (0, 0, 0), (0, 0, 90), g)
        w = self.paint('wood', '#E9C08E', along=2)
        lathe('pencil', [(.118, 0), (.03, .34), (0, .36)], w, 24, (length / 2, 0, 0), (0, 90, 0), g)
        lathe('pencil', [(.036, 0), (.012, .10), (0, .11)], raw_mat('lead', '#2B2B30', .4), 16, (length / 2 + .315, 0, 0), (0, 90, 0), g)
        rod('pencil', .135, .22, self.paint('metal', '#D9C08A', rough=.3), (-length / 2 - .08, 0, 0), (0, 90, 0), g)
        rod('pencil', .125, .26, self.paint('rubber', '#EE8FA0'), (-length / 2 - .30, 0, 0), (0, 90, 0), g, edge=.4)


class Clay(Look):
    """a little paper stage with layers of hills. Everything on it is modelling clay"""
    name, sky, ambient, dust_color = 'clay', '#FFEBD0', .30, '#FFF3E0'

    def clay(self, name, color, rough=.78):
        from . import basics
        new = name not in basics._mats
        m = raw_mat(name, color, rough, 0, spec=.28, sss=.10)
        if new:
            N, L = nodes(m)                                                                # thumb marks, and a fine skin on top of them
            tc, big, fine, mx, bp = (N.new('ShaderNode' + n) for n in ('TexCoord', 'TexNoise', 'TexNoise', 'Math', 'Bump'))
            big.inputs['Scale'].default_value, big.inputs['Detail'].default_value = 7.5, 1.2
            fine.inputs['Scale'].default_value, fine.inputs['Detail'].default_value = 46, 2
            mx.operation = 'MULTIPLY_ADD'
            mx.inputs[1].default_value = .16
            bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = .85, .06
            L.new(tc.outputs['Object'], big.inputs['Vector']); L.new(tc.outputs['Object'], fine.inputs['Vector'])
            L.new(fine.outputs[0], mx.inputs[0]); L.new(big.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], bsdf(m).inputs['Normal'])
        return m

    def toy(self, name, color, rough=.28):
        return self.clay(name, color)

    def paint(self, kind, color, **more):
        if kind in ('glass', 'liquid', 'glow'):
            return super().paint(kind, color, **more)
        if kind == 'paper':
            return super().paint('paper', color, **more)
        return self.clay('clay ' + color, color)

    def place(self):
        sky = raw_mat('paper sky', '#F6DDBB', .95, spec=.1)
        mesh('sky', [(-40, 13, -8), (40, 13, -8), (40, 13, 40), (-40, 13, 40)], [(0, 1, 2, 3)], sky, False)
        for x in (-30, 30):
            mesh('sky', [(x, 13, -8), (x, -30, -8), (x, -30, 40), (x, 13, 40)], [(0, 1, 2, 3)], sky, False)
        ground = self.paint('paper', '#E9C79B')
        lathe('ground', [(0, 0), (30, 0), (30, -.6)], ground, 96, (0, 2, 0))
        r = random.Random(4)
        for i, (y, c, h, amp) in enumerate(((4.9, '#86BFA0', 1.25, .5), (6.9, '#5FA389', 2.5, .8), (9.2, '#3F8379', 3.9, 1.1))):   # hills cut from paper, one behind the other
            a, b = r.uniform(0, 6), r.uniform(.28, .42)
            top = [(x * .5, h + amp * (.6 * sin(x * .5 * b * 2 + a) + .4 * sin(x * .5 * b * 4.3 + a * 2))) for x in range(-60, 61)]
            prism('hill', [(-30, -1)] + [(30, -1)] + top[::-1], .16, self.paint('paper', c), .03, (0, y, 0))
        lathe('sun', [(0, -.09), (1.5, -.09), (1.56, -.05), (1.56, .05), (1.5, .09), (0, .09)], self.paint('paper', '#F7B955'), 64, (3.6, 11.2, 8.6), (90, 0, 0))
        white = self.paint('paper', '#FFFDF6')
        for x, y, z, s in ((-3.9, 8.4, 8.0, 1.), (1.2, 10.2, 10.4, .8), (6.4, 7.6, 6.6, .85), (-8.0, 10., 6.2, 1.1)):               # clouds on a string
            pts = []
            for cx, cz, q in ((-1.15, 0, .55), (-.45, .42, .74), (.45, .36, .68), (1.15, 0, .52)):
                pts.append((cx, cz, q))
            out = []
            for k in range(72):
                an = 2 * pi * k / 72
                best = max(((cx * cos(an) + cz * sin(an)) + math.sqrt(max(0, q * q - (cx * sin(an) - cz * cos(an)) ** 2)) for cx, cz, q in pts if q * q >= (cx * sin(an) - cz * cos(an)) ** 2), default=.4)
                out.append((best * cos(an) * s, max(-.42, best * sin(an)) * s))
            prism('cloud', out, .14, white, .03, (x, y, z))
            rod('string', .012, 14, raw_mat('string', '#CDB89A', .9), (x, y, z + 7.3 * 1))
        for x, y, s in ((-3.3, 3.4, 1.), (3.7, 2.9, .8), (5.6, 4.0, 1.15), (-5.8, 3.9, 1.2)):
            self.tree((x, y, 0), s)
        for x, y, s in ((-2.5, -.9, .16), (2.9, -1.3, .2), (3.3, -.95, .11), (-3.2, .9, .2)):
            ball('pebble', s, (x, y, s * .42), self.clay('clay pebble', '#D9A877'), (1.2, 1, .7), 24)
        lamp((-7.5, -6.0, 9.0), (.1, .2, .5), 2.6, 1750, '#FFF0DA')                          # the sun, low from the left, so everything throws a shadow
        lamp((7.0, -7.0, 4.5), (.2, 0, .8), 7.0, 230, '#DDE6FF', spec=.2)
        lamp((4.0, 3.6, 5.6), (.1, 0, .9), 2.2, 460, '#FFEBC4')
        lamp((-3, 2.5, 11), (0, 11, 3.5), 5, 800, '#FFE6C2')

    def tree(self, at, s=1.):
        g = empty('tree', None, at)
        g.scale = (s, s, s)
        rod('trunk', .13, 1.1, self.clay('clay trunk', '#A9714B'), (0, 0, .5), parent=g)
        leaf = self.clay('clay leaf', '#E8785A')
        for x, y, z, r in ((0, 0, 1.55, .62), (-.38, .05, 1.25, .42), (.40, -.05, 1.30, .44), (.05, -.25, 1.15, .36)):
            ball('leaf', r, (x, y, z), leaf, (1, 1, .92), 32, g)
        return g


class Studio(Look):
    """one big color, soft light and a shiny floor, like a product photo. The whole place takes the brand's color"""
    name, sky, ambient, dust_color = 'studio', '#E9EEF8', .34, '#FFFFFF'

    def toy(self, name, color, rough=.28):
        return raw_mat(name, color, rough * .8, .9, coat_rough=.04)

    def paint(self, kind, color, **more):
        if kind == 'plastic':
            return raw_mat(self.key(kind, color, more), color, more.get('rough', .2), .9, coat_rough=.04)
        return super().paint(kind, color, **more)

    def place(self):
        import colorsys
        hls = lambda c: colorsys.rgb_to_hls(*(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))
        mixed = lambda h, light, sat: '#' + ''.join(f'{round(255 * max(0, min(1, x))):02X}' for x in colorsys.hls_to_rgb(h, max(0, min(1, light)), sat))
        brand = self.film.color
        h, l, s = hls(self.film.back or brand)
        dark = l < (.40 if self.film.back else .24)
        if dark:                                                                           # black, navy, dark green: the walls are that color, and the brand color shines on them
            l = min(l, .15)
            bh, bl, bs = hls(brand)
            self.tones = pale, mid, deep = mixed(h, max(.045, l * .62), s), mixed(h, l + .07, s * .9), mixed(bh, min(.42, max(.20, bl * .8)), bs * .9)
        elif self.film.back:
            self.tones = pale, mid, deep = mixed(h, min(.88, l), min(.6, s)), mixed(h, min(.80, l * .88), min(.6, s)), mixed(*[q for q in (hls(brand)[0], min(.55, hls(brand)[1]), hls(brand)[2])])
        else:
            self.tones = pale, mid, deep = mixed(h, .80, min(.42, s)), mixed(h, .66, min(.44, s)), mixed(h, .47, min(.55, s))
        m = raw_mat('studio', pale, .46 if dark else .30, .05 if dark else .15, spec=.25 if dark else .4)
        prof = [(-30, 0), (4.5, 0)] + [(4.5 + 4.5 * sin(a), 4.5 - 4.5 * cos(a)) for a in (pi / 2 * i / 20 for i in range(1, 21))] + [(9, 40)]
        v = [(x, y, z) for y, z in prof for x in (-45, 45)]
        mesh('studio', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)], m)
        A, B = raw_mat('studio shape a', mid, .45, .1), raw_mat('studio shape b', deep, .45, .1)      # a few big simple shapes behind, like a set in a photo studio
        arch = [(-2.1, 0), (2.1, 0)] + [(2.1 * cos(a), 3.6 + 2.1 * sin(a)) for a in (pi * i / 30 for i in range(31))]
        prism('arch', arch, .9, A, .06, (-2.3, 5.4, 0))
        lathe('disc', [(0, -.25), (1.75, -.25), (1.85, -.15), (1.85, .15), (1.75, .25), (0, .25)], B, 96, (2.7, 6.3, 3.9), (90, 0, 0), sub=0)
        lathe('step', [(0, .34), (1.52, .34), (1.60, .26), (1.60, 0)], B, 96, (3.6, 3.6, 0))
        lathe('step', [(0, .7), (.95, .7), (1.02, .63), (1.02, 0)], A, 96, (3.9, 3.9, 0))
        ball('ball', .46, (3.9, 3.8, 1.16), raw_mat('studio ball', '#FFFFFF', .2, .8), seg=48)
        ball('ball', .34, (-3.6, 2.9, .34), raw_mat('studio ball b', deep, .2, .8), seg=48)
        if dark:                                                                           # a light behind him on both sides, so he stands out from the dark
            self.dust_color = '#8C93A3'
            next(q for q in self.film.scene.world.node_tree.nodes if q.type == 'BACKGROUND').inputs[1].default_value = .16
            lamp((-6.0, -6.5, 9.0), (.1, .1, .6), 2.8, 1750, '#FFFAF2')
            lamp((6.5, -6.0, 4.5), (.2, 0, .8), 5.0, 420, '#EAF1FF', spec=.5)
            lamp((4.6, 3.4, 5.0), (.1, 0, .8), 1.6, 1500, '#FFFFFF', spec=.6)
            lamp((-4.8, 3.0, 4.2), (-.1, 0, .8), 1.6, 1200, '#FFFFFF', spec=.6)
            lamp((0, 3.0, 8.5), (.3, 9, 1.0), 5, 700, '#FFFFFF', spec=0)
            return
        lamp((-6.0, -6.5, 9.0), (.1, .1, .6), 2.8, 1500, '#FFFAF2')
        lamp((6.5, -6.0, 4.5), (.2, 0, .8), 5.0, 260, '#EAF1FF', spec=.5)
        lamp((4.4, 4.2, 6.5), (.1, 0, .9), 2.0, 680, '#FFFFFF')
        lamp((-4.8, 3.6, 4.0), (-.1, 0, .9), 1.6, 300, '#FFFFFF')
        lamp((-2.5, 1.0, 9), (.5, 9, 3.0), 4, 620, '#FFFFFF')


LOOKS = {'toy': Toy, 'clay': Clay, 'studio': Studio}
