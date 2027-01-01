"""The small pieces everything else is made of: numbers over time, colors, shapes and lamps.

Times are seconds. Colors are hex strings like '#2F88F8'. One unit is about as tall as the robot. x is right, y is away from the camera, z is up.
"""
import bpy, math, os, random
from mathutils import Vector, Matrix, Quaternion, Euler

V = Vector
pi, sin, cos, tan, atan2, sqrt, hypot, rad, deg = math.pi, math.sin, math.cos, math.tan, math.atan2, math.sqrt, math.hypot, math.radians, math.degrees


# ---------------------------------------------------------------- numbers over time
def ease(t, kind='io'):
    """0 to 1, with a feeling. io: slow, fast, slow. in: starts slow. out: ends slow. back: goes a little too far. bounce: lands and bounces"""
    t = max(0., min(1., t))
    if kind in ('io', 'smooth'):
        return t * t * (3 - 2 * t)
    if kind == 'io5':
        return t * t * t * (t * (6 * t - 15) + 10)
    if kind == 'in':
        return t * t
    if kind == 'in3':
        return t ** 3
    if kind == 'out':
        return 1 - (1 - t) ** 2
    if kind == 'out3':
        return 1 - (1 - t) ** 3
    if kind == 'out5':
        return 1 - (1 - t) ** 5
    if kind in ('back', 'back2'):
        c = 1.70158 if kind == 'back' else 2.6
        return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
    if kind == 'bounce':
        for a, b, c in ((1 / 2.75, 0, 0), (2 / 2.75, 1.5 / 2.75, .75), (2.5 / 2.75, 2.25 / 2.75, .9375), (9, 2.625 / 2.75, .984375)):
            if t < a:
                return 7.5625 * (t - b) ** 2 + c
    if kind == 'hold':
        return 0. if t < 1 else 1.
    return t


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b)) if hasattr(a, '__len__') else a + (b - a) * t


def track(t, *keys):
    """a value over time. keys: (second, value) or (second, value, how the trip TO this key moves)"""
    if t <= keys[0][0]:
        return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            return mix(a[1], b[1], ease((t - a[0]) / max(1e-6, b[0] - a[0]), b[2] if len(b) > 2 else 'io'))
    return keys[-1][1]


def smooth(t, *keys):
    """like track, but it flows through its keys without stopping at each one"""
    T, W = [k[0] for k in keys], [k[1] for k in keys]
    if hasattr(W[0], '__len__'):
        return tuple(smooth(t, *[(a, v[i]) for a, v in zip(T, W)]) for i in range(len(W[0])))
    if t <= T[0]:
        return W[0]
    if t >= T[-1]:
        return W[-1]
    n = len(T)
    d = [(W[i + 1] - W[i]) / max(1e-6, T[i + 1] - T[i]) for i in range(n - 1)]
    m = [0.] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            h0, h1 = T[i] - T[i - 1], T[i + 1] - T[i]
            w0, w1 = 2 * h1 + h0, h1 + 2 * h0
            m[i] = (w0 + w1) / (w0 / d[i - 1] + w1 / d[i])
    i = max(k for k in range(n - 1) if T[k] <= t)
    h = max(1e-6, T[i + 1] - T[i])
    u = (t - T[i]) / h
    return W[i] * (1 + 2 * u) * (1 - u) ** 2 + m[i] * h * u * (1 - u) ** 2 + W[i + 1] * u * u * (3 - 2 * u) + m[i + 1] * h * u * u * (u - 1)


def turn_short(a, b):
    """the angle b written so the trip from a is the short way round (degrees)"""
    return a + (b - a + 180) % 360 - 180


# ---------------------------------------------------------------- colors and materials
COLORS = {'blue': '#2C86F8', 'light blue': '#7CC4FF', 'navy': '#1B3A6B', 'teal': '#17B6B0', 'mint': '#8FDCC2', 'green': '#3DBB5B', 'dark green': '#1F6B45', 'olive': '#7C8C3A', 'yellow': '#F6B81A', 'gold': '#E5AE2C',
          'orange': '#F47C2A', 'coral': '#F0876B', 'red': '#E8483F', 'maroon': '#8E2A33', 'pink': '#EC5E9B', 'purple': '#7C5BE8', 'lavender': '#B7A5F2', 'brown': '#8A5A3C', 'tan': '#D2A679', 'beige': '#EAD9BF', 'cream': '#FBF1DC',
          'gray': '#8A97A8', 'grey': '#8A97A8', 'silver': '#C6CED8', 'black': '#2B313C', 'white': '#F4F7FB'}


def code(color):
    """any way people write a color, as a code: 'gold', '#abc', '2F88F8', '#2F88F8'"""
    c = str(color).strip()
    if c.lower() in COLORS:
        return COLORS[c.lower()]
    h = c.lstrip('#')
    if len(h) == 3:
        h = ''.join(x * 2 for x in h)
    try:
        int(h, 16)
        if len(h) in (6, 8):
            return '#' + h[:6].upper()
    except ValueError:
        pass
    raise SystemExit(f">> I don't know the color '{color}'. Use a code like #2F88F8, or one of: {', '.join(COLORS)}")


def rgb(h):
    """hex to Blender's own kind of color"""
    h = code(h)
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c)


def hexof(c):
    return '#' + ''.join(f'{round(255 * max(0, min(1, (12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055)))):02X}' for x in c[:3])


def shade(color, amount):
    """lighter with a plus, darker with a minus: shade('#F07A1F', -.2)"""
    color = code(color)
    c = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    t = 255 if amount > 0 else 0
    return '#' + ''.join(f'{round(x + (t - x) * abs(amount)):02X}' for x in c)


_mats = {}


def nodes(m):
    if m.node_tree is None:
        m.use_nodes = True
    return m.node_tree.nodes, m.node_tree.links


def bsdf(m):
    return next(n for n in nodes(m)[0] if n.type == 'BSDF_PRINCIPLED')


def surface(m):
    return next(n for n in nodes(m)[0] if n.type == 'OUTPUT_MATERIAL').inputs['Surface']


def sockets(n):
    """a Mix node repeats its names for every kind of value, so find them by identifier"""
    return {s.identifier: s for s in (*n.inputs, *n.outputs)}


def setin(b, name, value):
    if name in b.inputs:
        b.inputs[name].default_value = value


def raw_mat(name, color='#CCCCCC', rough=.5, coat=0., metal=0., glow=0., spec=.5, sss=0., sheen=0., coat_rough=.08, clear=0., ior=1.45):
    """one plain material. The looks decide how wood, plastic and metal really look: use film.paint() instead"""
    if name in _mats:
        return _mats[name]
    m = _mats[name] = bpy.data.materials.new(name)
    b = bsdf(m)
    setin(b, 'Base Color', (*rgb(color), 1)); setin(b, 'Roughness', rough); setin(b, 'Metallic', metal)
    setin(b, 'Coat Weight', coat); setin(b, 'Coat Roughness', coat_rough); setin(b, 'Specular IOR Level', spec); setin(b, 'Sheen Weight', sheen)
    setin(b, 'IOR', ior); setin(b, 'Transmission Weight', clear)
    if sss:
        setin(b, 'Subsurface Weight', sss); setin(b, 'Subsurface Scale', .05)
    setin(b, 'Emission Color', (*rgb(color), 1)); setin(b, 'Emission Strength', glow)
    if clear:
        try:
            m.surface_render_method = 'DITHERED'
            m.use_raytrace_refraction = True
        except Exception:
            pass
    return m


def fade_color(m, stops, lo, hi, axis=(0, 0, 1)):
    """color that changes along a direction, in the object's own units. stops: [(0..1, hex)]"""
    N, L = nodes(m)
    tc, dot, mr, cr = (N.new('ShaderNode' + n) for n in ('TexCoord', 'VectorMath', 'MapRange', 'ValToRGB'))
    dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = axis
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = lo, hi
    e = cr.color_ramp.elements
    while len(e) < len(stops):
        e.new(.5)
    for el, (p, c) in zip(e, stops):
        el.position, el.color = p, (*rgb(c), 1)
    L.new(tc.outputs['Object'], dot.inputs[0]); L.new(dot.outputs['Value'], mr.inputs['Value']); L.new(mr.outputs[0], cr.inputs[0])
    L.new(cr.outputs[0], bsdf(m).inputs['Base Color'])
    return m


def self_light(m, amount):
    """a little of its own light, so a toy never goes muddy in the shade"""
    N, L = nodes(m)
    b = bsdf(m)
    if b.inputs['Base Color'].links:
        L.new(b.inputs['Base Color'].links[0].from_socket, b.inputs['Emission Color'])
    else:
        b.inputs['Emission Color'].default_value = b.inputs['Base Color'].default_value
    b.inputs['Emission Strength'].default_value = amount
    return m


# ---------------------------------------------------------------- shapes
def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def empty(name, parent=None, loc=(0, 0, 0)):
    o = link(bpy.data.objects.new(name, None))
    o.parent, o.location = parent, loc
    return o


def mesh(name, v, f, m=None, smooth_=True, parent=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in v], [], f)
    me.update()
    for p in me.polygons:
        p.use_smooth = smooth_
    if m:
        me.materials.append(m)
    o = link(bpy.data.objects.new(name, me))
    o.parent = parent
    return o


def subsurf(o, level=2):
    s = o.modifiers.new('s', 'SUBSURF')
    s.levels = s.render_levels = level
    return o


def box(name, size, loc, m, bevel=.01, rot=(0, 0, 0), parent=None, seg=3, edge=None):
    """a box with rounded edges. rot in degrees. edge: another material for the rounded part"""
    x, y, z = (k / 2 for k in size)
    o = mesh(name, [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)],
             [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, True, parent)
    o.location, o.rotation_euler = loc, [rad(r) for r in rot]
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments, b.harden_normals = min(bevel, min(x, y, z) * .98), seg, True
        if edge:
            o.data.materials.append(edge)
            b.material = 1
    return o


def prism(name, outline, depth, m, bevel=.02, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=3, axis='y'):
    """push a flat outline [(x, z), ...] through a depth along y (or [(x, y), ...] up along z). Good for wedges, arrows, tools and letters"""
    n, d = len(outline), depth / 2
    put = (lambda p, q, h: (p, h, q)) if axis == 'y' else (lambda p, q, h: (p, q, h))
    v = [put(p, q, -d) for p, q in outline] + [put(p, q, d) for p, q in outline]
    area = sum(outline[i - 1][0] * outline[i][1] - outline[i][0] * outline[i - 1][1] for i in range(n))
    ccw = (area > 0) == (axis == 'z')
    f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    o = mesh(name, v, f if ccw else [q[::-1] for q in f], m, True, parent)
    o.location, o.rotation_euler = loc, [rad(r) for r in rot]
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments, b.harden_normals, b.limit_method, b.angle_limit = bevel, seg, True, 'ANGLE', rad(25)
    return o


def squircle(a, c, n, seg):
    """points of a rounded rectangle around the middle. n=2 is an ellipse, 4 and up is boxy"""
    out = []
    for k in range(seg):
        ct, st = cos(2 * pi * k / seg), sin(2 * pi * k / seg)
        r = (abs(ct / a) ** n + abs(st / c) ** n) ** (-1 / n)
        out.append((r * ct, r * st))
    return out


def rounded(points, r, steps=8):
    """a polygon with round corners, as points around it"""
    out, n = [], len(points)
    for i in range(n):
        p, a, b = V((*points[i], 0)), V((*points[i - 1], 0)), V((*points[(i + 1) % n], 0))
        u, w = (a - p).normalized(), (b - p).normalized()
        half = u.angle(w) / 2
        d, c = r / math.tan(half), p + (u + w).normalized() * (r / sin(half))
        s, e = p + u * d - c, p + w * d - c
        for k in range(steps + 1):
            q = s.normalized().slerp(e.normalized(), k / steps) * r + c
            out.append((q.x, q.y))
    return out


def loft(name, rings, m, axis='z', seg=48, sub=1, parent=None, loc=(0, 0, 0)):
    """a skin over rings along one axis. ring: (position on the axis, half width, half height, squareness). A ring of width 0 closes the end.
    axis z: width is x, height is y.   axis y: width is x, height is z"""
    v, f, rows = [], [], []
    put = (lambda p, q, h: (p, q, h)) if axis == 'z' else (lambda p, q, h: (p, h, q))
    for r in rings:
        if r[1] <= 0:
            rows.append([len(v)])
            v.append(put(0, 0, r[0]))
        else:
            rows.append(list(range(len(v), len(v) + seg)))
            v += [put(p, q, r[0]) for p, q in squircle(r[1], r[2], r[3], seg)]
    for A, B in zip(rows, rows[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            q = (A[0], B[j], B[k]) if len(A) == 1 else (A[k], A[j], B[0]) if len(B) == 1 else (A[k], A[j], B[j], B[k])
            f.append(q if axis == 'z' else q[::-1])
    o = mesh(name, v, f, m, True, parent)
    o.location = loc
    return subsurf(o, sub) if sub else o


def lathe(name, prof, m, seg=40, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, sub=0):
    """spin a list of (radius, height) around z: cups, wheels, bottles, knobs. rot in degrees"""
    v, f, rows = [], [], []
    for r, z in prof:
        if r <= 1e-6:
            rows.append([len(v)]); v.append((0, 0, z))
        else:
            rows.append(list(range(len(v), len(v) + seg)))
            v += [(r * cos(2 * pi * k / seg), r * sin(2 * pi * k / seg), z) for k in range(seg)]
    for A, B in zip(rows, rows[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            f.append((A[0], B[j], B[k]) if len(A) == 1 else (A[k], A[j], B[0]) if len(B) == 1 else (A[k], A[j], B[j], B[k]))
    o = mesh(name, v, f, m, True, parent)
    o.location, o.rotation_euler = loc, [rad(r) for r in rot]
    return subsurf(o, sub) if sub else o


def ball(name, r, loc, m, scale=(1, 1, 1), seg=32, parent=None, rot=(0, 0, 0)):
    n = seg // 2
    o = lathe(name, [(r * sin(pi * i / n) if 0 < i < n else 0, -r * cos(pi * i / n)) for i in range(n + 1)], m, seg, loc, rot, parent)
    o.scale = scale
    return o


def rod(name, r, length, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=32, edge=.15):
    """a round bar along z, with softened ends"""
    e = min(r * edge, length * .2)
    return lathe(name, [(0, -length / 2), (r - e, -length / 2), (r - e * .3, -length / 2 + e * .3), (r, -length / 2 + e), (r, length / 2 - e), (r - e * .3, length / 2 - e * .3), (r - e, length / 2), (0, length / 2)],
                 m, seg, loc, rot, parent)


def tube(name, n, r, m, parent=None, res=10):
    """a round tube through n points that can move on every frame (see set_tube)"""
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps, c.resolution_u = '3D', r, res, True, 1
    s = c.splines.new('POLY')
    s.points.add(n - 1)
    s.use_smooth = True
    c.materials.append(m)
    o = link(bpy.data.objects.new(name, c))
    o.parent = parent
    return o


def set_tube(o, pts, frame=None):
    P = o.data.splines[0].points
    for i, p in enumerate(pts):
        P[i].co = (*p, 1)
        if frame is not None:
            P[i].keyframe_insert('co', frame=frame)


_fonts = {}


def melt(name, parts, m, grain=.012, soft=12, parent=None):
    """melts several shapes that touch into one soft shape, like clay: a tooth, a heart, a cloud, an animal. parts: things made with ball, box, rod, lathe or loft.
    grain: how fine (small is smoother and slower), soft: how much the seams melt away"""
    bpy.context.view_layer.update()
    dg, v, f = bpy.context.evaluated_depsgraph_get(), [], []
    for o in parts:
        ev = o.evaluated_get(dg)
        me, k = ev.to_mesh(), len(v)
        v += [o.matrix_world @ p.co for p in me.vertices]
        f += [tuple(k + i for i in p.vertices) for p in me.polygons]
        ev.to_mesh_clear()
    for o in parts:
        bpy.data.objects.remove(o)
    o = mesh(name, v, f, m)
    r = o.modifiers.new('r', 'REMESH'); r.mode, r.voxel_size, r.use_smooth_shade = 'VOXEL', grain, True
    q = o.modifiers.new('q', 'SMOOTH'); q.factor, q.iterations = .5, soft
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear(); o.data = me
    if not me.materials:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    o.parent = parent
    return o


def letters(path):
    """every character a font file can show"""
    import struct
    if path in _letters:
        return _letters[path]
    b, out = open(path, 'rb').read(), set()
    at = next(struct.unpack('>L', b[20 + 16 * i:24 + 16 * i])[0] for i in range(struct.unpack('>H', b[4:6])[0]) if b[12 + 16 * i:16 + 16 * i] == b'cmap')
    for i in range(struct.unpack('>H', b[at + 2:at + 4])[0]):
        q = at + struct.unpack('>L', b[at + 8 + 8 * i:at + 12 + 8 * i])[0]
        kind = struct.unpack('>H', b[q:q + 2])[0]
        if kind == 4:
            n = struct.unpack('>H', b[q + 6:q + 8])[0] // 2
            for a, z in zip(struct.unpack(f'>{n}H', b[q + 16 + 2 * n:q + 16 + 4 * n]), struct.unpack(f'>{n}H', b[q + 14:q + 14 + 2 * n])):
                out |= set(range(a, z + 1)) - {0xFFFF}
        elif kind == 12:
            for j in range(struct.unpack('>L', b[q + 12:q + 16])[0]):
                a, z = struct.unpack('>LL', b[q + 16 + 12 * j:q + 24 + 12 * j])
                out |= set(range(a, z + 1))
    _letters[path] = out
    return out


_letters = {}


def font_for(text):
    """the first of our fonts that has every letter in this text, or None for Blender's own, which knows every alphabet"""
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
    for name in ('Montserrat-Black.ttf', 'Montserrat-Bold.otf'):
        p = os.path.join(here, name)
        if os.path.exists(p) and all(ord(c) in letters(p) or c in ' \n' for c in text):
            return name
    return None


def font(name='Montserrat-Black.ttf'):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', name)
    if name not in _fonts:
        _fonts[name] = bpy.data.fonts.load(path) if os.path.exists(path) else None
    return _fonts[name]


def words(name, text, size, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, thick=.01, align='CENTER'):
    """real 3D letters. size is the height of a capital. With rot (0, 0, 0) they lie flat and read from the front, with (90, 0, 0) they stand up"""
    c = bpy.data.curves.new(name, 'FONT')
    c.body, c.size, c.extrude, c.align_x, c.align_y = text, size / .7, thick, align, 'CENTER'
    c.bevel_depth, c.bevel_resolution = min(thick * .4, size * .02), 2
    f = font_for(text)
    if f and font(f):
        c.font = font(f)
    c.materials.append(m)
    o = link(bpy.data.objects.new(name, c))
    o.location, o.rotation_euler, o.parent = loc, [rad(r) for r in rot], parent
    return o


def lamp(loc, tgt, size, watts, color='#FFFFFF', kind='AREA', size_y=None, spec=1.):
    d = bpy.data.lights.new('lamp', kind)
    d.energy, d.color, d.specular_factor = watts, rgb(color), spec
    if kind == 'AREA':
        d.size = size
        if size_y:
            d.shape, d.size_y = 'RECTANGLE', size_y
    elif kind == 'SUN':
        d.angle = size
    else:
        d.shadow_soft_size = size
    try:
        d.use_shadow_jitter = True
    except Exception:
        pass
    o = link(bpy.data.objects.new('lamp', d))
    o.location, o.rotation_euler = loc, (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False
    return o


# ---------------------------------------------------------------- putting things in place on a frame
def key_matrix(o, f, M):
    """one key per frame for everything, so nothing is left to Blender's own easing"""
    loc, q, s = M.decompose()
    o.rotation_mode = 'QUATERNION'
    last = o.get('_q')
    if last is not None and sum(a * b for a, b in zip(q, last)) < 0:                       # the same turn written the other way round would spin it the long way
        q.negate()
    o['_q'] = tuple(q)
    o.location, o.rotation_quaternion, o.scale = loc, q, s
    for k in ('location', 'rotation_quaternion', 'scale'):
        o.keyframe_insert(k, frame=f)


def straight_keys(hold=(), all_hold=False):
    """every key goes straight to the next one. On the frames in `hold` nothing moves until the next key, so a cut is a clean cut"""
    hold = set(hold)
    for a in bpy.data.actions:
        if hasattr(a, 'layers') and len(a.layers):
            curves = [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
        else:
            curves = list(getattr(a, 'fcurves', []))
        for c in curves:
            n = len(c.keyframe_points)
            at = [0.] * (2 * n)
            c.keyframe_points.foreach_get('co', at)
            c.keyframe_points.foreach_set('interpolation', [0 if all_hold or round(at[2 * i]) in hold else 1 for i in range(n)])      # 0 holds, 1 is a straight line
            c.update()


def aim(at, fingers, palm):
    """a matrix at a place, with +y along `fingers` and +z along `palm`"""
    F = V(fingers).normalized()
    P = V(palm)
    P = P - F * P.dot(F)
    P = P.normalized() if P.length > 1e-5 else F.orthogonal().normalized()
    R = Matrix((F.cross(P), F, P)).transposed()
    return Matrix.Translation(at) @ R.to_4x4()


def blend(M0, M1, t):
    a, b = M0.to_quaternion(), M1.to_quaternion()
    if a.dot(b) < 0:
        b.negate()
    s = M0.to_scale().lerp(M1.to_scale(), t)
    return Matrix.Translation(M0.translation.lerp(M1.translation, t)) @ a.slerp(b, t).to_matrix().to_4x4() @ Matrix.Diagonal((*s, 1))


def pose(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    """a matrix from a place, a turn in degrees (x, y, z) and a size"""
    s = (scale,) * 3 if not hasattr(scale, '__len__') else scale
    return Matrix.Translation(loc) @ Euler([rad(r) for r in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((*[max(1e-4, abs(k)) for k in s], 1))
