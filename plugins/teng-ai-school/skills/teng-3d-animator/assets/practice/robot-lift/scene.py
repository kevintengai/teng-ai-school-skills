from teng3d import *

film = Film('Robot Lift', look='toy', length=15, fps=24)

# the seesaw: a ruler on an eraser. The crate is 1 step from the middle, and so is he
STEP, H = .72, .62
mid = film.wedge(height=H, width=.95, depth=1.2)
ruler = film.ruler(left=1.5, right=3.35, step=STEP, at=(0, 0, H))
crate = film.crate(at=(-STEP, .02, ruler.top), label='3×', on=ruler)
down, up = -tilt_to_ground(H, 1.5), tilt_to_ground(H, 3.35)          # crate side on the bench, robot side on the bench
TIP, SLAM = 9.95, 10.72                                              # when it starts to tip, when his end hits the bench
ruler.put(0, rot=(0, down, 0))
ruler.wobble(.28, .5, .4, 9).wobble(1.94, .8, .5, 9)
ruler.turn(7.12, 7.35, by=(0, 1.3, 0), ease='out').turn(7.35, 7.75, by=(0, -1.3, 0), ease='in')   # at 3 it almost goes
ruler.turn(TIP, SLAM, to=(0, up, 0), ease='in')
ruler.wobble(SLAM, -2.2, .7, 4)
crate.wobble(7.15, 2.5, .8, 5).wobble(SLAM + .68, 3.5, .7, 4.5).squash(SLAM + .68, .10)
crate.move(SLAM - .02, SLAM + .68, by=(0, 0, 0), arc=.95)

he = film.robot('blue')
he.stand(0, at=(STEP, .12), facing=-28, on=ruler, top=ruler.top)
# 1. he tries
he.look(0, crate).feel(0, 'strain').hop(-.45, height=.5, heavy=1)
he.feel(.55, 'annoyed').look(.5, crate)
he.look(1.0, lambda t: ruler.spot(t, (STEP, -.3, .1))).feel(1.0, 'focus').hop(1.05, height=.58, crouch=.30, heavy=1.3)
he.feel(2.25, 'annoyed').look(2.2, crate)
he.feel(2.62, 'angry')
for k in range(3):
    he.hop(2.62 + k * .28, height=.07, crouch=.07, heavy=.15, arms=None)
he.hand(2.6, 'fists', 'both', .12)
he.look(3.5, lambda t: ruler.spot(t, (STEP * 1.05, -1.6, -.3))).sigh(3.5, 1.3)
# 2. he figures it out
he.look(4.85, lambda t: ruler.spot(t, (STEP * 2.6, -.5, .1))).feel(4.85, 'curious').hand(4.8, 'rest', 'both', .2)
he.look(5.3, lambda t: ruler.spot(t, (STEP * 4, -.6, .5))).idea(5.45)
he.walk(6.05, 6.6, to=(STEP * 2, .12), mood='calm')
he.walk(6.65, 7.15, to=(STEP * 3, .12))
he.feel(7.2, 'wow').hand(7.2, 'out', 'both', .15).look(7.22, lambda t: ruler.spot(t, (STEP * 3, -2, .2)))
he.look(7.8, 'camera').feel(8.0, 'smirk').hand(8.0, 'rest', 'both', .25)
he.look(8.6, lambda t: ruler.spot(t, (STEP * 4.2, -.6, .4))).feel(8.6, 'focus')
he.walk(8.75, 9.75, to=(STEP * 4, .12), stride=.24, facing=52)
# 3. up it goes
he.face(TIP - .1, 26, .3).feel(TIP, 'wow').hand(TIP - .05, 'out', 'both', .2).hand(TIP + .3, 'up', 'both', .25).lift_off(TIP + .25, SLAM + .02, .07)
he.posture(SLAM, SLAM + .1, fade=.10, crouch=.9, squash=.84, nod=12)
he.look(TIP + .1, lambda t: ruler.spot(t, (STEP * 3.9, -3, .4))).look(SLAM + .12, crate)
he.look(SLAM + .95, 'camera')
he.cheer(SLAM + 1.1, 1.5, 3).light(SLAM + 1.1, 15)
he.hand(SLAM + 2.75, 'hips', 'both', .25).feel(SLAM + 2.7, 'proud')

# the numbers light up under his feet
for n, t in ((2, 6.55), (3, 7.12), (4, 9.72)):
    ruler.light(n, t)
    film.sound('ding', t, .5, 1 + .12 * n)
film.sound('creak', 7.12, .4).sound('creak', TIP, .5).sound('whoosh', TIP + .25, .5).sound('thud', SLAM, 1).sound('thud', SLAM + .68, .7, .8).sound('sparkle', SLAM + 1.15, .5)
film.bump(SLAM, 1.4).bump(SLAM + .68, .6)
film.puff(SLAM, (3.25, 0, .02), amount=12, spread=.8, size=.13)
film.sparkle(SLAM + 1.15, he.head_spot, amount=9, spread=.85, size=.15)

film.shot(0, 4.35, view((-.16, 0, 1.26), 7.35, yaw=-33, high=12), view((-.10, 0, 1.20), 6.75, yaw=-29, high=13), name='He jumps next to the middle. Nothing moves.')
film.shot(4.35, 9.45, (4.35, view((.86, 0, 1.36), 4.6, yaw=24, high=32)), (5.9, view((.98, 0, 1.40), 4.8, yaw=25, high=34)), (7.15, view((1.62, 0, 1.62), 5.9, yaw=26, high=37)), (9.45, view((2.0, 0, 1.8), 5.9, yaw=27, high=38)), name='He figures it out and walks to the end.', close=True)
film.shot(9.45, 15, (9.45, view((1.20, 0, 1.0), 11.2, yaw=48, high=20)), (SLAM, view((1.26, 0, .70), 10.9, yaw=49, high=21)), (12.0, view((1.40, 0, .50), 10.3, yaw=51, high=20)), (15, view((1.46, 0, .40), 9.9, yaw=52, high=19)), name='Same robot, same weight. Up it goes.')
film.keep_in_view(he, crate, mid)
film.must_not_touch(he, crate)
film.caption_y = .205                                                # low enough to stay off the red block
film.hook('Can he lift a crate\n3x his weight?', 0, 2.5)
for a, b, words_ in ((2.75, 4.2, 'Not like this.'), (7.25, 8.1, 'Almost...'), (11.35, 12.95, "He didn't get stronger."), (13.0, 15, 'He moved farther\nfrom the middle.')):
    film.caption(a, b, words_)
