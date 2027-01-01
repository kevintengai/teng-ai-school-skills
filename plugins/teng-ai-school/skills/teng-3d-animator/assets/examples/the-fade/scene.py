from teng3d import *

film = Film('The fade', look='clay', length=15, fps=24, color='#2F88F8')
HAIR, SKIN = '#43291C', '#E2A279'
CUT1, CUT2 = 4.7, 10.2

# the practice head, its hair in strips so the clippers can take them one by one
head = film.head(1.18, at=(-.50, .35, 0), skin=SKIN)
head.put(0, rot=(0, 0, -60)).hide(CUT1, CUT2)
strips = []
for a, b in ((0, 100), (100, 122), (122, 146), (146, 360)):
    h = film.hair(head.scalp(fade=True, part=(a, b)), amount=round(2600 * (b - a) / 360), color=HAIR, long=.215, to=.295, thick=.036, on=head, seed=a + 1, name=f'hair {a}')
    h.grow(-1, -.5)
    strips.append(h)
stool = film.crate(size=(.92, .85, .62), at=(.70, .02, 0), color='#E9B44C').hide(CUT1, CUT2)
cal = film.calendar('DAY 1', at=(1.03, -.80, 0), size=.52).hide(CUT1, CUT2)
clip = film.clippers(color='#E5483B').hide(CUT1, CUT2)

def place(turn, high, tip=0):
    """where the clippers are when their blade lies on the head"""
    p, n = head.skin(turn, high, .16)
    w = head.at(0) @ p
    m = head.at(0).to_3x3() @ n
    return tuple(w), (-tip, 0, deg(math.atan2(m.x, -m.y)))

def stroke(t, k):
    """one stroke up the head: strip k gets short"""
    turn = (93, 112, 134)[k]
    a, ra = place(turn, .98 if k else 1.22, 4)
    b, rb = place(turn, 1.58, 30)
    clip.move(t - .16, t, to=a).turn(t - .16, t, to=ra)
    clip.move(t, t + .38, to=b, ease='out').turn(t, t + .38, to=rb)
    strips[k].grow(t + .08, t + .30, 0)
    film.sound('creak', t, .25, 2.4)
    film.puff(t + .2, tuple(V(b) + V((.05, -.12, -.1))), amount=8, spread=.42, size=.05, color=HAIR)

he = film.robot('teal')
he.stand(0, at=(-.12, -.10), facing=-38, on=stool, top=.62)
a, ra = place(93, 1.18, 4)
clip.put(0, loc=a, rot=ra)
he.touch(0, clip, spot=(0, -.075, -.36), side=(0, -1, 0), which='right', fingers=(-.9, 0, .35)).hand(0, 'hips', 'left')
AT = lambda t: (-.30, -.85, 1.30)                                 # where the clippers work, seen from him
he.look(0, AT).feel(0, 'focus')

# 1. a perfect fade. Seven days later it's gone
for k, t in enumerate((.45, 1.05, 1.65)):
    stroke(t, k)
rest_at = ((.28, -.58, 1.06), (0, 0, -20))
clip.move(2.25, 2.55, to=rest_at[0]).turn(2.25, 2.55, to=rest_at[1])
he.face(2.2, -18).look(2.2, 'camera').feel(2.2, 'proud')
film.sparkle(2.3, (-.35, -.2, 1.75), amount=6, spread=.62, size=.15, t1=3.3)
cal.flip(3.0, 'DAY 4').flip(3.45, 'DAY 7')
for h in strips:
    h.grow(3.0, 4.0)
he.look(3.7, lambda t: (-.3, -.1, 1.5)).feel(3.85, 'wow')

# 2. two hairs, up close: one from the side, one from the top
slab = film.group('skin').only(CUT1, CUT2)
box('skin', (3.7, 1.5, .46), (0, .1, .23), film.paint('plastic', SKIN), .12, parent=slab.obj, seg=6)
ink = raw_mat('ink', '#3A2418', .6)
words('sides', 'SIDES', .19, ink, (-1.0, -.655, .23), (90, 0, 0), slab.obj, .01)
words('top', 'TOP', .19, ink, (1.04, -.655, .23), (90, 0, 0), slab.obj, .01)
LONG, R, UP = .40, .135, (5.35, 6.75)
new = []
for x, tall in ((-1.08, LONG), (1.08, 2.05)):
    old = film.thing(lathe('hair', [(0, 0), (R, 0), (R, tall - .16), (R * .8, tall - .05), (R * .4, tall), (0, tall)], film.look.toy('hair ' + HAIR, HAIR, .5), 40, (x, -.1, .46), sub=1), slab, 'old hair')
    old.move(*UP, by=(0, 0, LONG))
    n = film.thing(lathe('hair', [(0, 0), (R * 1.01, 0), (R * 1.01, LONG), (0, LONG)], film.look.toy('new hair', film.color, .5), 40, (x, -.1, .46)), slab, 'new hair')
    n.put(0, size=(1, 1, .002)).size(*UP, (1, 1, 1))
    new.append(n)
    film.label('+3 mm', (x + (.47 if x < 0 else -.47), -.30, .74), 5.5, CUT2, lift=(0, 0, 0), size=.125)
film.sound('creak', 5.4, .35, 1.3)
he.stand(CUT1, at=(0, .15), facing=0, on=slab, top=.46).hand(CUT1, 'rest').feel(CUT1, 'curious').look(CUT1, lambda t: (-1.08, -.3, .9))
he.look(6.0, lambda t: (1.08, -.3, 1.9), .35)
he.look(7.05, lambda t: (-1.08, -.3, 1.2)).feel(7.05, 'wow').point(7.1, (-1.08, -.2, 1.1), 'right')
film.label('2×', (-1.08, -.15, 1.25), 7.15, CUT2, lift=(0, 0, .30), size=.27, color='#F6B81A')
film.sound('ding', 7.2, .6)
he.look(8.65, lambda t: (1.08, -.3, 2.7), .3).feel(8.65, 'curious').hand(8.6, 'rest', 'both', .2)
he.look(9.35, 'camera').feel(9.35, 'neutral').shrug(9.35, .8)

# 3. fresh again
he.stand(CUT2, at=(-.12, -.10), facing=-38, on=stool, top=.62).look(CUT2, AT).feel(CUT2, 'focus')
clip.put(CUT2, loc=a, rot=ra)
he.touch(CUT2, clip, spot=(0, -.075, -.36), side=(0, -1, 0), which='right', fingers=(-.9, 0, .35), dur=.01).hand(CUT2, 'hips', 'left', .01)
for k, t in enumerate((10.5, 11.05, 11.6)):
    stroke(t, k)
clip.move(12.2, 12.5, to=rest_at[0]).turn(12.2, 12.5, to=rest_at[1])
cal.flip(12.35, 'DAY 1')
he.face(12.15, -14).look(12.15, 'camera').feel(12.2, 'happy')
film.sparkle(12.35, (-.35, -.2, 1.75), amount=8, spread=.66, size=.16)
film.sound('sparkle', 12.35, .5)
he.feel(13.4, 'proud')

film.shot(0, CUT1, view((.06, .1, 1.02), 7.4, yaw=4, high=8), view((.06, .1, 1.04), 6.9, yaw=1, high=8), name='Fresh on day 1. Old by day 7.')
film.shot(CUT1, CUT2, view((0, 0, .92), 7.9, yaw=-5, high=9), view((0, 0, .94), 7.6, yaw=4, high=8), name='Both hairs grow 3 mm. One just doubled.')
film.shot(CUT2, 15, view((.06, .1, 1.02), 7.3, yaw=-4, high=8), view((.06, .1, 1.04), 6.8, yaw=2, high=8), name='He redoes the sides. Fresh again.')
film.keep_in_view(he, head)
film.hook('Why does your fade\nlook old in a week?', 0, 2.6)
for t0, t1, w in ((4.75, 6.85, 'Every hair grows\n3 mm a week.'), (6.87, 8.5, "On the sides, that's double."), (8.52, CUT2, "On top, you can't tell."), (12.5, 14.8, 'So the fade goes first.')):
    film.caption(t0, t1, w)
