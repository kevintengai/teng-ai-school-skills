from teng3d import *

film = Film('Cloudy glass', look='studio', length=15, fps=24, color='#F0876B')
glass = film.pane(1.75, 2.45, at=(-.22, .35, 0), handle=False)
cal = film.calendar('DAY 1', at=(1.02, -.10, 0), size=.72, color='#2C86F8')
cal.put(0, rot=(0, 0, -8))
he = film.robot('blue')

# 1. he wipes it clean, and two days later it's back
fog, marks = film.fog(glass, start=.75), film.spots(glass, -2, -1, amount=90, seed=4)
wipe = film.squeegee(at=(-.22, .255, 2.50), width=1.55, color='#2C86F8')
he.hang(0, 1.62, wipe, grip=(0, -.20, -.46), land=(-.22, -.25))
he.feel(0, 'happy').look(0, 'camera')
wipe.move(.45, 1.85, to=(-.22, .255, .10), ease='in')
film.wipe(wipe, .45, 1.85, fog, marks)
film.sound('whoosh', .6, .6, .8).sound('creak', .65, .45, 1.9)
wipe.vanish(1.95, .14)
he.feel(2.1, 'proud').hand(2.1, 'hips')
film.sparkle(2.15, (-.22, .2, 1.75), amount=6, spread=.8, size=.14, t1=3.15)
cal.flip(3.0, 'DAY 2').flip(3.45, 'DAY 3')
fog.come(3.1, 4.0, .75)
back = film.spots(glass, 3.1, 3.95, amount=90, seed=9)
he.look(3.75, lambda t: (-.1, .35, 1.9), .2).feel(3.8, 'wow').hand(3.75, 'droop')

# 2. one drop, up close
SPOT = V((-.30, .315, .80))
for s in back:
    s.vanish(4.69, .005)
fog.come(4.69, 4.695, 0)
cal.hide(4.7)
bead = film.drop(.17, color='#55B8FF', at=(SPOT.x, SPOT.y - .02, SPOT.z), flat=True)
bead.appear(4.85, .3)
ringed = [(SPOT.x + .22 + r * cos(a), SPOT.z + r * 1.1 * sin(a)) for k in range(54) for a, r in [(2.4 * k, .165 - .012 * (k % 4) - (.05 if k % 9 == 0 else 0))]]
left = film.spots(glass, 6.0, 7.6, size=.017, places=ringed, seed=2)
bead.size(5.7, 7.7, (.02, .02, .02), 'in')
bead.vanish(7.7, .05)
film.sound('drip', 4.87, .8)
he.stand(4.7, at=(.28, .98), facing=-16)                             # behind the glass, looking through it
he.look(4.7, lambda t: tuple(SPOT)).feel(4.7, 'curious').hand(4.7, 'rest')
he.feel(6.7, 'wow').feel(8.0, 'annoyed').look(8.1, 'camera')
clk = film.clock(.36, at=(-.80, 2.0, 0), rim='#2C86F8')
clk.appear(4.69, .01)
clk.run(5.5, 7.7, 24, 'lin')
film.sound('click', 5.5, .3).sound('click', 6.2, .3).sound('click', 6.9, .3).sound('click', 7.6, .3)

# 3. so he gets the water off before it dries
he.stand(9.0, at=(-.98, -.60), facing=22).look(9.0, 'camera').feel(9.0, 'smirk')
for s in left:
    s.vanish(8.99, .005)
clk.vanish(8.99, .005)
cal2 = film.calendar('DAY 1', at=(1.02, -.10, 0), size=.72, color='#2C86F8').only(9.0)
cal2.put(0, rot=(0, 0, -8))
cal2.flip(12.25, 'DAY 2').flip(12.7, 'DAY 3')
wet = [film.drop(film.rnd.uniform(.045, .085), color='#55B8FF', at=(film.rnd.uniform(-.7, .7), glass.front - .015, film.rnd.uniform(.22, 2.25)), flat=True, on=glass, name=f'wet {k}') for k in range(40)]
for w in wet:
    w.appear(8.99, .005)
again = film.squeegee(at=(-.22, .255, 2.50), width=1.55, color='#2C86F8', name='again')
again.appear(8.99, .005)
he.hang(10.1, 11.72, again, grip=(0, -.20, -.46), land=(-.22, -.28))
he.feel(9.8, 'happy')
again.move(10.45, 11.95, to=(-.22, .255, .10), ease='in')
film.wipe(again, 10.45, 11.95, wet)
film.sound('whoosh', 10.6, .6, .8).sound('creak', 10.65, .45, 1.9)
again.vanish(12.0, .14)
he.hand(12.1, 'hips').feel(12.1, 'proud')
he.cheer(12.95, 1.1, 2).hand(14.15, 'hips').feel(14.15, 'proud')
film.mark('check', glass, 12.95, lift=(0, -.25, 1.75), size=.62)
film.sparkle(12.95, (-.22, .2, 1.6), amount=8, spread=.95, size=.14)

film.shot(0, 4.7, view((.10, .1, 1.17), 7.3, yaw=9, high=8), view((.12, .1, 1.17), 6.7, yaw=5, high=8), name='Clean on day 1. Cloudy again on day 3.')
film.shot(4.7, 9.0, view((-.14, .4, .60), 3.35, yaw=-10, high=6, focus=SPOT), view((-.14, .4, .64), 2.9, yaw=-5, high=5, focus=SPOT), name='The water dries. The minerals stay.', close=True)
film.shot(9.0, 15, view((.0, .1, .94), 7.5, yaw=-10, high=8), view((.08, .1, .88), 6.9, yaw=-3, high=7), name='He wipes it while it is wet. Still clear.')
film.keep_in_view(he, glass)
film.hook("Why's your shower glass\ncloudy again?", 0, 2.9)
for a, b, w in ((4.95, 6.2, 'The water dries.'), (6.6, 8.3, 'The minerals stay.'), (9.1, 10.9, "So don't let it dry."), (12.95, 14.85, 'Still clear on day 3.')):
    film.caption(a, b, w)
