from teng3d import *

film = Film('The leak', look='toy', length=15, fps=24, color='#2F88F8')
CUT1, CUT2 = 4.6, 10.0
house = film.dollhouse(width=2.9, depth=1.2, wall='#F0CF9A', at=(0, .3, 0))
ATTIC, WET, DROP = house.floor(1), .80, .33                          # the hole is high on the beam, and the water lets go low
top, low = V(house.spot(0, house.beam(WET))), V(house.spot(0, house.beam(DROP)))
front = top.y

# the hole: a dark gap in the roof edge, two splinters and a shingle that stands up
dark, wood = film.look.toy('hole', '#20160F', .9), film.paint('wood', '#C98F55', along=0)
hole = film.group('hole', tuple(top + V((-.10, -.045, .12))))
hole.put(0, rot=(0, -42, 0))
box('gap', (.30, .05, .22), (0, 0, 0), dark, .01, parent=hole.obj)
for x, a in ((-.13, 28), (.12, -22)):
    box('splinter', (.03, .05, .17), (x, -.02, -.02), wood, .006, (0, a, 0), hole.obj)
flap = box('shingle', (.34, .34, .035), (-.22, .15, .25), film.look.toy('roof #3B4A57', '#3B4A57', .7), .012, (0, -58, 0), hole.obj)

# the stain under the low end, a bucket, and rain over the hole
def stain(r):
    return [(r * (1 + .16 * sin(3 * a) + .09 * sin(5 * a + 1)) * cos(a), .62 * r * (1 + .16 * sin(3 * a) + .09 * sin(5 * a + 1)) * sin(a)) for a in (2 * pi * k / 48 for k in range(48))]
spot_ = film.group('stain', (low.x, front - .012, ATTIC - .075))
for r, c, y in ((.34, '#B98A4E', 0), (.27, '#D9B27A', -.004), (.15, '#C59A5E', -.008)):
    prism('stain', [(x, z * .32) for x, z in stain(r)], .01, film.look.toy('stain ' + c, c, .8), 0, (0, y, 0), parent=spot_.obj)
spot_.put(0, size=.8).size(8.6, 9.6, 1.05)
bucket = film.group('bucket', (low.x, -.55, 0))
tin = film.look.toy('bucket', '#E5483B', .3)
lathe('bucket', [(0, .02), (.17, .02), (.19, .04), (.235, .34), (.25, .35), (.25, .37), (.225, .37), (.18, .06), (0, .06)], tin, 48, parent=bucket.obj, sub=1)
lathe('water', [(0, .28), (.215, .28)], film.look.toy('water', '#3DA9F5', .1), 40, parent=bucket.obj)

def drip(t, a, b, fall=.42, size=.05, sound=True):
    """one drop: it hangs, lets go, and lands with a little splash"""
    d = film.drop(size, at=a).only(t - .3, t + fall)
    d.appear(t - .3, .3, 'out').move(t, t + fall, to=b, ease='in')
    if sound:
        film.sound('drip', t + fall, .5)
    film.puff(t + fall, b, 4, .12, .03, '#8FD0FF')

ceiling = (low.x, -.55, ATTIC - .16)
for t in (.1, .95, 2.9, 3.75):                                       # drip, drip, into the bucket
    drip(t, ceiling, (low.x, -.55, .30))
cloud = film.group('cloud', (top.x - .10, front - .05, top.z + 1.02))
puffy = film.look.toy('cloud', '#F2F6FB', .8)
melt('cloud', [ball('p', r, (x, 0, z), puffy, (1, .8, .85), 24) for x, z, r in ((-.30, 0, .15), (-.10, .06, .21), (.13, .05, .19), (.32, -.01, .13))], puffy, .016, 10, cloud.obj)
cloud.put(CUT2, loc=(top.x - .42, front - .05, top.z + 1.72))
cloud.extra.append(lambda t: ((.05 * sin(t * .8), 0, .02 * sin(t * 1.7)), (0, 0, 0), (1, 1, 1)))
for k in range(56):                                                  # rain from the cloud, right into the hole
    t = -.3 + k * .20
    x = top.x - .10 + film.rnd.uniform(-.13, .13)
    far = (-.32, .70, .12) if t > CUT2 - .05 else (0, 0, 0)            # in the last shot the cloud hangs higher, so we see his face
    film.drop(.042, at=(x + far[0], front - .06, top.z + .92 + far[1])).only(t, t + .27 + far[2]).move(t, t + .27 + far[2], to=(x * .5 + (top.x - .1) * .5, front - .06, top.z + .14), ease='in')

he = film.robot('orange').wear('hard hat')
he.antenna = 0                                                       # the attic is low, so his antenna stays tucked into the hat
# 1. the stain is here. The hole is over there
he.stand(0, at=(.18, -.60), facing=-42).look(0, lambda t: (low.x, -.5, ATTIC)).feel(0, 'curious')
he.walk(1.35, 1.95, to=(low.x + .10, -.62), facing=-12).look(1.35, lambda t: (low.x, -.6, 1.6))
drip(2.0, ceiling, (low.x + .10, -.60, 1.10), .22)                   # one on his hard hat
film.sound('ding', 2.22, .5, 1.5)
he.posture(2.22, 2.30, fade=.08, crouch=.5, nod=14).feel(2.24, 'annoyed').look(2.5, 'camera')
he.walk(2.75, 3.25, to=(.30, -.62), facing=-25)
he.look(3.3, tuple(top + V((0, -.9, 0)))).feel(3.3, 'wow').point(3.35, tuple(top + V((0, -.5, 0))), 'right')

# 2. in the attic: follow the water
he.stand(CUT1, at=(.16, -.05, ATTIC), facing=-8).look(CUT1, tuple(top)).feel(CUT1, 'curious').hand(CUT1, 'rest')
run_ = film.trail([tuple(top), tuple(low)], 5.9, 8.1, r=.026)
he.look(5.9, lambda t: top.lerp(low, ease((t - 5.9) / 2.2))).feel(6.6, 'wow').point(6.7, tuple(low), 'right')
drip(8.5, tuple(low - V((0, .02, .03))), (low.x, front - .02, ATTIC + .02), .24, .07)
film.sound('splash', 8.74, .5)
he.hand(8.9, 'rest').look(9.0, 'camera').feel(9.0, 'happy').idea(9.05)

# 3. he fixes the hole, not the stain
RIDGE = ATTIC + 1.45 * math.tan(rad(42)) + .20
he.stand(CUT2, at=(.06, .05, RIDGE), facing=-35).look(CUT2, tuple(top)).feel(CUT2, 'focus').hand(CUT2, 'up', 'both')
patch = film.group('patch', tuple(top + V((-.14, -.06, 1.15)))).only(CUT2)
box('patch', (.56, .50, .05), (0, .22, 0), wood, .015, parent=patch.obj)
for x in (-.19, .19):
    for y in (.02, .42):
        ball('nail', .022, (x, y, .03), film.paint('metal', '#C9D2D8'), (1, 1, .5), 16, patch.obj)
patch.put(0, rot=(0, -42, 0)).move(10.55, 10.85, to=tuple(top + V((-.17, -.06, .20))), ease='in').squash(10.85, .2)
hole.hide(10.85)
he.hop(10.35, height=.22, crouch=.18, heavy=.3, arms=None).hand(10.8, 'droop', 'both', .12)
film.sound('thud', 10.85, 1).bump(10.85, 1).puff(10.85, tuple(top + V((-.17, -.1, .2))), 9, .4, .07)
run_.hide(11.2)
drip(10.45, ceiling, (low.x, -.55, .30))
he.hand(11.3, 'hips').feel(11.3, 'proud').look(11.3, 'camera')
film.mark('check', (low.x, -.60, .86), 11.9, lift=(0, 0, 0), size=.42)
film.sparkle(11.95, he.head_spot, amount=7, spread=.62, size=.13)
he.cheer(12.0, 1.0, 2).hand(13.1, 'hips').feel(13.1, 'proud')

film.shot(0, CUT1, view((-.02, 0, 1.42), 9.6, yaw=-5, high=7), view((-.02, 0, 1.40), 9.1, yaw=-2, high=7), name='The drip is here. The hole is up there.')
film.shot(CUT1, CUT2, view((-.28, .1, 1.98), 5.5, yaw=-6, high=5), view((-.32, .1, 1.94), 5.1, yaw=-2, high=4), name='The water runs down the wood first.', close=True)
film.shot(CUT2, 15, view((-.02, 0, 1.56), 9.9, yaw=7, high=8), view((-.02, 0, 1.56), 9.3, yaw=3, high=8), name='So he fixes the hole, not the stain.')
film.keep_in_view(he, house)
film.hook("Why isn't the stain\nunder the hole?", 0, 2.6)
for a, b, w in ((4.65, 6.35, 'Rain gets in up here.'), (6.5, 8.2, 'It runs down the wood.'), (8.4, 9.8, 'Then it drops.'), (11.9, 14.8, 'So look higher up.')):
    film.caption(a, b, w)
