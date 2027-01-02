# Building scene.py

One file says who does what at which second. Write it in the order of the film, in the order things happen, with a comment line for each beat. Read the example that's closest to your story before you start, and copy from it.

Contents: [the smallest film](#the-smallest-film) · [one picture](#one-picture) · [the short loop](#the-short-loop) · [the stage](#the-stage) · [the robot](#the-robot) · [moving things](#moving-things) · [props](#props) · [your own props](#your-own-props) · [the camera](#the-camera) · [sounds and words](#sounds-and-words) · [recipes](#recipes) · [notes you may see](#notes-you-may-see)

## The smallest film

```python
from teng3d import *

film = Film('Heavy box', look='toy', length=9, fps=24, color='#2F88F8')
CUT = 4.5                                                       # where the camera changes

# 1. he pushes as hard as he can
box1 = film.moving_box(at=(.9, 0, 0), label='BOOKS').hide(CUT)
he = film.robot('blue')
he.stand(0, at=(-.5, 0), facing=70).look(0, box1).feel(0, 'happy')
he.walk(.2, .9, to=(.06, 0), facing=70)
he.touch(.9, box1, spot=(-.31, 0, .30), side=(-1, 0, 0), which='both')
he.strain(1.2, 2.8)
box1.shake(1.2, 2.8, .008)
he.hand(2.9, 'rest').walk(2.9, 3.4, to=(-.25, 0), facing=35).look(3.0, 'camera').sigh(3.3, .9)

# 2. the same box on wheels, and he only needs one hand
cart = film.plank(1.0, .7, .07, at=(.9, 0, .20)).only(CUT)
wheels = [film.wheel(.13, .08, (x, y, -.07), on=cart) for x in (-.34, .34) for y in (-.30, .30)]
box2 = film.moving_box(at=(0, 0, .07), label='BOOKS', on=cart)
he.stand(CUT, at=(.06, 0), facing=62).look(CUT, 'camera').feel(CUT, 'smirk')
he.touch(CUT, box2, spot=(-.31, 0, .22), side=(-1, 0, 0), which='left').hand(CUT, 'hips', 'right')
GO, STOP = CUT + .7, CUT + 2.9
cart.move(GO, STOP, by=(1.5, 0, 0))
he.walk(GO, STOP, to=(1.56, 0), facing=62)
for w in wheels:
    w.roll(GO, STOP, 1.5)
film.sound('whoosh', GO, .3)
he.feel(STOP, 'proud').hand(STOP, 'hips').look(STOP, 'camera')
film.sparkle(STOP + .1, he.head_spot, amount=7)

film.shot(0, CUT, view((.25, 0, .42), 5.6, yaw=30), view((.30, 0, .42), 5.0, yaw=34), name='He pushes. It stays where it is.')
film.shot(CUT, 9, view((.45, 0, .55), 6.0, yaw=24), view((.45, 0, .55), 5.6, yaw=20), follow=cart, name='Same box, on wheels. One hand.')
film.keep_in_view(he, box1, box2)
film.hook("Why won't it move?", 0, 2.4)
film.caption(CUT + .9, 8.7, 'Let the wheels carry it.')
```

The file has to end up with a `Film` called `film`. `length` is in seconds. `color` is the brand color: the studio look, arrows and lit numbers take it. Two brand colors, or a dark one? `Film(look='studio', color='gold', back='black')` gives the studio black walls and lets the gold shine. `back` takes any color. `color` is also the big round shape behind him, so don't use the color of the thing the film is about. In the toy and clay looks the place keeps its own colors, so put the brand color on what matters: him, the van, the cup, the sign.

## One picture

For a single picture, everything stands still. Four seconds, one shot, and everybody has his pose from second 0. This one's for a plant shop:

```python
from teng3d import *

film = Film('Why does my plant look so sad?', look='studio', length=4, color='#F2A7B8', back='#F2A7B8')

# the thing, and you can already see the answer: it's standing in a puddle. Their name is on the pot
plant = film.plant(size=.95, at=(-.42, .10, 0), pot='#F7F4EC', leaf='#3E8E4F').droop(-1, -.5, -42)
lathe('puddle', [(0, .02), (.62, .02), (.69, .012), (.70, 0)], film.paint('liquid', '#4FB6E8', solid=.6), 64, (-.34, -.05, 0))
words('name', 'GREEN\nSTREET', .085, film.look.toy('name', '#3E8E4F', .4), (0, -.30, .26), (90, 0, 0), plant.obj)

# him, proud of himself, looking right at us
he = film.robot('green')
he.stand(0, at=(.56, -.02), facing=-30).look(0, 'camera').feel(0, 'happy')
mug = film.cup(size=.40, color='#2F88F8', drink='#8FD3F5').put(0, rot=(0, -62, 0))
he.hand(0, 'up', 'right').hold(mug, 0, which='right', grip=(.16, .06, .16)).hand(0, 'hips', 'left')
for z in (.70, .56):
    film.drop(size=.065, at=(-.24, -.10, z))

here = view((.02, 0, .82), 5.8, yaw=-8)                         # no captions on a picture, so they can stand lower than in a film
film.shot(0, 4, here, here, name='A little more water.')
film.hook('Why does my plant\nlook so sad?', 0, 4)
film.keep_in_view(he, plant)
```

`look at=2 big=1` to see it, `check`, then `cover at=2 words=1 name=picture` when it's good. Come as close as the sides allow: with a hand on his hip he's about .9 wide, and the picture is .40 x dist wide. What to look for: his face and his hand, nothing cut off at the sides, and the thing and the background in two colors you can tell apart. Nothing that matters goes in the lowest fifth, because a quote shows the picture on a phone and cuts that part off.

## The short loop

The picture they've already seen, moving for about five seconds, over and over, without a voice. It goes on a website or in a text.

1. Copy `scene.py` to `scene-loop.py`. Give the film `length=5, loop=True`, and make the 4 in the shot and in the hook a 5. With `loop=True`, the camera and his breathing end exactly where they began.
2. The shot keeps its one camera, and the question stays on.
3. One or two small things happen, and **at the end everything is back where it started:**
```python
truck.turn(.6, 1.5, by=(0, 6, 0)).turn(1.7, 2.6, by=(0, -6, 0))                 # he rocks it with one hand, and it comes right back
other.hand(2.4, 'up', 'left', .4).hand(3.9, 'out', 'left', .4)                  # the other one lifts his cup to us, and takes it down again
```
4. `look at=0,1.5,2.6,3.2,4.9`, then `check`. It tells you if something isn't back where it started. Then `draft name=loop-rough` to show them. After a yes, `final name=loop`. It's a couple of minutes on most computers, so say how long and start.

## The stage

- x goes right, y goes **away from us**, z goes up. The ground is z=0. The camera looks toward +y.
- **The robot is 1 tall.** Everything else is measured against him.
- Keep the action between x -3 and 3, and y -1.5 and 2. Behind that is the scenery: `toy` has a mug, a pencil and a wall of tools, `clay` has trees and paper hills, `studio` has big simple shapes.
- Nothing decorative stands in front of the action, because the words go there.

## The robot

`he = film.robot('blue')`. Two of them? Call it again with a name, `film.robot('blue', name='the other one')`, and stand them about 1 apart. Everywhere a color goes, a code like `'#2F88F8'` works, and so do names like blue, navy, teal, green, yellow, gold, orange, coral, red, pink, purple, brown, tan, gray, black and white. Pick one for him that stands out from the background. Every call gives him back, so you can chain them. `t` is always a second in the film.

| Call | What he does |
|---|---|
| `stand(t, at=(x, y), facing=0, on=thing, top=.1)` | Is here from `t` on. At 0 it's where he starts. Later, use it exactly on a cut. Facing: 0 is toward us, 90 right, -90 left, 180 away. `on`: he stands on that thing and moves with it, `at` is then measured on that thing, and `top` is how high its surface is. `on=None` puts him back on the ground. For a step, a roof or a floor upstairs, add a height: `at=(x, y, z)`. `walk` and `hop` take `to=(x, y, z)` too, so he can climb |
| `walk(t0, t1, to=(x, y))` | Walks. About 1.2 units a second looks natural. He keeps his face a bit toward us |
| `face(t, facing)` | Turns with two little steps |
| `hop(t, height=.45, to=None, heavy=1)` | Crouches, jumps, lands with dust, a thud and a camera bump. `to`: lands somewhere else |
| `look(t, what)` | Head and eyes turn to a thing, a place `(x, y, z)`, `'camera'`, `'ahead'`, or a function of time |
| `feel(t, mood)` | calm, neutral, focus, strain, wow, happy, proud, sad, worried, annoyed, angry, asleep, smirk, curious |
| `hand(t, where, which='both')` | rest, hips, up, out, ask, chin, chest, front, droop, fists, overhead. `which`: right, left or both (**his** right is on our left when he faces us) |
| `touch(t, thing, spot=(0, 0, 0), side=(0, -1, 0), which='right')` | Lays his hand on a thing and keeps it there while it moves. `spot`: where on the thing. `side`: which way that surface looks. He has to stand close: his arm is about .45 long. Give the hand .4 seconds to get there, and take a `look` at it, because his big head can hide it |
| `hold(thing, t0, t1=None, which='right', grip=(x, y, z))` | He carries it between these seconds. It stays upright, turns when he turns, and goes where his hand goes, so move the hand with `hand(t, 'front', 'right')`. `grip` is the place on the thing that lies in his palm, like `(0, .15, .3)` for the back of a bottle. `thing.turn(...)` still tips it. When he lets go, it stays there, and its next `move` starts there |
| `hang(t0, t1, thing, grip=(0, 0, 0), land=(x, y))` | Jumps up, grabs it at `t0`, goes where it goes, lets go at `t1` |
| `point(t, what)`, `wave(t0, t1)`, `shrug(t)`, `think(t, dur)`, `sigh(t, dur)`, `cheer(t, dur, hops)`, `idea(t)` | What they say. `idea` lights up the ball on his antenna, with a ding |
| `strain(t0, t1)` | Pushes as hard as he can. He shakes and sweats |
| `wear('hard hat')` | Dresses for the job: hard hat, chef hat, cap, crown, glasses, bow tie, with `color=`. `wear('cap', backwards=True)` turns the cap around. His antenna stands up over a hat. Under a low roof, `he.antenna = 0` tucks it in. Anything else: build it with `parent=he.head`. In there, the top of his head is at z=.48, his face at y=-.23, and his ears at x=-.37 and .37 |
| `posture(t0, t1, crouch=, lean=, side=, nod=, tilt=, squash=)` | Any other pose. `lean` is degrees forward, `side` to his left, `crouch` 1 is deep |
| `lift_off(t0, t1, height)` | Floats up for a moment, when what he stands on drops away |

`he.head_spot` and `he.middle` are places other things can follow. A hand gesture that returns by itself (after a hop, a shrug) never overrules something you gave him to do in between.

**On a cut, tell him everything again** at exactly that second: `he.stand(CUT, ...).look(CUT, ...).feel(CUT, ...).hand(CUT, 'rest')`. What starts on a cut is there at once. What you leave out carries over from the last shot.

**Act in this order:** eyes, then head, then feeling, then body. He looks at the crate at 2.0, his mood changes at 2.1, he moves at 2.3. That's what makes him think.

## Moving things

Every prop is a `Thing`. Rotations are in degrees.

| Call | What it does |
|---|---|
| `move(t0, t1, to=(x, y, z))` or `by=` | Goes there. `arc=.5` swings up on the way |
| `turn(t0, t1, to=(x, y, z))` or `by=` | Turns |
| `size(t0, t1, 1.5)` or `(x, y, z)` | Grows or shrinks |
| `put(t, loc=, rot=, size=)` | Is suddenly there. Use `t=0` for how it starts, or exactly on a cut |
| `appear(t)`, `vanish(t)` | Pops in, shrinks away |
| `only(t0, t1)`, `hide(t0, t1)` | On screen only between these seconds, or gone between them. For things that belong to one shot |
| `shake(t0, t1, .02)`, `wobble(t, 6)`, `squash(t, .15)` | Trembles, gets bumped and settles, lands softly |
| `spot(t, (x, y, z))` | Where a point on it is at that second |
| `drive(fn)` | For anything special: `fn(t)` gives its matrix in the world |
| `film.every_frame(fn)` | `fn(frame, t)` runs on every frame, for shapes that bend: `set_tube(o, points, frame)` moves a tube |
| `film.hold(t, 1)` | Everybody waits there for one more second, and he keeps breathing and blinking. For the pause right before the big moment. Use a second when nothing is on its way |
| `film.slow(t0, t1, 1.3)` | That part takes a third longer, with everything in it. The seconds in your file stay the same, and `look`, `sketch` and `cover` use those too. If they say "at 15 seconds, fix that," they mean the movie, so look for the moment and not the number |

`ease=`: `'io'` (default, slow-fast-slow), `'in'` (falls, speeds up), `'out'` (slows down), `'back'` (goes a bit too far and comes back), `'bounce'`, `'lin'`. **Falling is `'in'`. Arriving is `'out'` or `'back'`. Never use `'lin'` for something alive.**

Put a thing on another thing with `on=`: then it rides along, and `at` is measured on that thing.

Also: `film.glow(thing, t0, t1, 2.5)` lights it up, `film.recolor(thing, t0, t1, '#E5483B')` melts it to another color (plain colors only, not wood), `film.puff(t, place)` is dust, `film.sparkle(t, place, amount=8)` is stars that stay until the shot ends, `film.bump(t, 1)` shakes the camera, `film.steam(place, t0, t1)` is steam or smoke.

## Props

Everything stands on its own bottom and looks toward us. All of them take `at=(x, y, z)`, `on=`, and nearly all take a color. Look at the top of each one in `assets/engine/teng3d/props.py` for the rest of its settings.

| For | Props and what they can do |
|---|---|
| Lifting and weight | `crate(label='3×')`, `moving_box(label='BOOKS')`, `plank`, `wedge`, `ruler` with `.light(3, t)` for a number that lights up, `handtruck`, `fridge`, `wheel` with `.roll(t0, t1, far)`, `rope(a, b)` that follows two things, `tilt_to_ground(height, side)` for the angle where a seesaw touches the ground |
| Water, heat, air | `drop` (falling), `drop(flat=True)` on a window, `drop(flat='up')` lying on a roof or a table, `tank` with `.fill(t0, t1, .3)` and `.water` to recolor, `pipe([(0,0,0), (0,0,1), (1,0,1)])` with `.along(0 to 1)` for things that travel in it, `thermometer` with `.to(t0, t1, .9)`, `ice(size=(w, d, h))`, `flame`, `sun`, `cup`, and `flow([place, place, ...], t0, t1, color=)`: arrows that keep travelling, for air, heat, water, money or traffic |
| Cleaning | `pane` (a sheet of glass), `fog(pane)` with `.come(t0, t1, .7)`, `spots(pane, t0, t1)`, `squeegee`, `spray`, and `film.wipe(tool, t0, t1, fog, spots)`, which clears whatever the tool passes |
| Body and hair | `head` (a barber's practice head) with `.scalp(fade=True)`, `hair(where)` with `.grow(t0, t1)`, `clippers`, `tooth` |
| Time and money | `clock` with `.run(t0, t1, hours=12)`, `calendar('DAY 1')` with `.flip(t, 'DAY 3')`, `coin`, `battery` with `.drain(t0, t1)` |
| Places and things | `dollhouse(floors=1)`, open at the front, for leaks, heat, pipes and cables: `house.floor(1)` is how high the next floor is, `house.beam(u)` and `house.roof(u)` are places along the roof. `house`, `car` with `.go(t0, t1, far)`, `plant` with `.grow` and `.droop`, `phone('3 missed\ncalls')` with `.show(t, 'text')`, `magnifier`, `sign('OPEN')` |
| Pointing things out | `label('+3 mm', place, t0, t1)` is a tag that always faces us, `mark('check', place, t0)` also does cross, question and alert, `arrow(a, b)`, `trail([place, place, ...], t0, t1)` is a line that draws itself, like water down a beam or a route |

**How big they are,** next to him (he's 1 tall and .75 wide). Wide x tall:

- Up to his knees: coin .4 x .4, flame .2 x .3, drop .2 x .3, cup .6 x .5, moving box .6 x .5, wheel .4 x .4, plant .7 x 1.2
- Up to his chest or head: crate 1 x .9, calendar .9 x .8, spray .4 x .75, squeegee .8 x .6, clippers .2 x .8, magnifier 1.2 x 1.2, clock 1.2 x 1.2, car 2.7 x 1.2, sign 1 x 1.1
- As big as he is or bigger: tooth .9 x 1.2, battery .7 x 1.2, thermometer .4 x 1.3, phone .7 x 1.4, tank 2.2 x 1.6, house 1.8 x 1.6, hand truck .7 x 1.7, fridge .7 x 1.75, practice head 1.1 x 1.9, glass pane 2.7 x 3.5, doll's house 3.5 x 2.9 (one floor and the attic)

Most of them take `size=`, or their own width and height. Everything can be made smaller with `thing.put(0, size=.7)`.

## Your own props

Most questions need one thing that isn't in the box. Build it from simple shapes, **chunky and round, like a toy.** Two to six shapes are enough. Nobody misses the details, but everybody sees a sharp edge. `rot=(x, y, z)` is in degrees, here too.

```python
tap = film.group('tap', at=(0, .2, 1.4))                        # a handle, so all the parts move together
steel = film.paint('metal', '#C9D2D8')                          # plastic, wood, metal, rubber, glass, liquid, paper, cloth, glow, stone
rod('neck', .10, .7, steel, (0, 0, .35), parent=tap.obj)
box('spout', (.6, .16, .14), (-.3, -.05, .66), steel, .05, parent=tap.obj)
ball('knob', .13, (0, 0, .78), film.look.toy('knob', '#E5483B', .3), parent=tap.obj)
```

| Shape | Good for |
|---|---|
| `box(name, (x, y, z), place, paint, bevel)` | anything square. The bevel is the round edge, so never leave it at 0 |
| `ball(name, r, place, paint, (sx, sy, sz))` | and everything egg-shaped |
| `rod(name, r, length, paint, place, rot)` | bars, legs, handles. Stands up along z |
| `lathe(name, [(radius, height), ...], paint)` | anything you could make on a pottery wheel: cups, bottles, bulbs, knobs |
| `prism(name, [(x, z), ...], depth, paint, bevel)` | a flat outline pushed through: arrows, letters, tools. `rounded(points, r)` rounds its corners |
| `loft(name, [(height, half width, half depth, squareness), ...], paint)` | bodies, shoes, soap bars |
| `o = tube(name, n, r, paint, parent)` then `set_tube(o, points)` | cables, handles, hoses, smiles. Give it exactly n points |
| `melt(name, [shapes], paint)` | several shapes melted into one soft one: a tooth, a heart, a cloud, an animal |
| `words(name, text, size, paint, place, (90, 0, 0), parent)` | 3D letters that look toward us |

`film.look.toy(name, color, roughness)` is the nicest paint for toys and parts in all three looks. See-through things: `film.paint('glass', '#CFEFFA', solid=.1)`, where 0 is invisible and 1 is solid. The math is there already: `sin`, `cos`, `tan`, `atan2`, `sqrt`, `pi`, `rad`, `deg`, and `V((x, y, z))` for a place you can add and subtract. Turn one finished shape into something that moves with `film.thing(shape)`. Give parts `parent=thing.obj`.

## The camera

`view(look, dist, yaw=0, high=12)`: `look` is the point in the middle of the picture, `dist` how far away, `yaw` walks around to the right, `high` looks down from above.

- The picture is about **.72 × dist tall and .40 × dist wide.** At 7 that's 5 tall and 2.8 wide. He fills a fifth of it.
- 4 to 5 is a close-up, 6 to 7.5 is normal, 9 to 11 is wide.
- **Leave room for words.** The question sits in the top fifth, the captions about three quarters down. Keep what matters between them. That means looking a little *below* the middle of your subject: `look z = its middle - .04 × dist`.
- Phones cover the right edge with buttons. Keep faces out of the last tenth.
- `film.shot(t0, t1, view_a, view_b, name='...')` drifts slowly from one to the other. That's enough movement for nearly every shot. For more stops: `film.shot(t0, t1, (0, view_a), (2, view_b), (4, view_c))`. `follow=thing` travels along.
- **See his face.** When he turns to the right, walk the camera to the right too: `yaw=25` to `40`. When he turns left, minus. From straight ahead you only see his ear. If what he looks at is beside or behind him, aim his eyes at a place in front of it, like `he.look(t, (x, -.9, z))`. Nobody notices, and everybody sees his face.
- Push in a little when it gets interesting. Cut when something changes: a place, a size, a day. Jump at least 30 degrees or go clearly closer, or the cut looks like a mistake.
- Shots have to touch: one ends at the second the next one starts. Use a name for that second (`CUT = 4.5`), so everything moves along when you change it.
- `film.shot(..., close=True)` tells `check` it's a close-up on purpose.
- `focus=thing` keeps that sharp. `blur=.6` is very soft behind, `4` is sharp.
- `name=` is the line under the picture on the storyboard. Under 40 letters, a whole sentence.

`film.keep_in_view(he, crate)` tells `check` what a stranger has to see: him, the thing it's about, and the thing that changes. `film.must_not_touch(he, crate)` looks for things going through each other.

## Sounds and words

`film.sound(kind, t, volume=.7, pitch=1)`: step, thud, hop, boing, ding, sparkle, pop, click, creak, whoosh, splash, drip, sad. Steps, hops, landings, labels and page flips already make their own. Pitch .8 is bigger, 1.3 is smaller.

`film.hook("Why does your fade\nlook old in a week?", 0, 2.6)` is the white card on top. `film.caption(t0, t1, 'The water dries.')` is a caption. Long ones break into two even lines by themselves. They sit at `film.caption_y = .235`, measured from the bottom. Anything from .2 to .3 stays clear of the buttons. `film.word_size = 1.2` makes the question and the captions bigger, until a line is as wide as the picture. After that only fewer words help. With a voice, the captions come from `film.voice(...)`, see voice.md.

## Recipes

- **Time goes by:** `calendar.flip` two or three times, half a second apart, while the thing changes. For hours, `clock.run`.
- **Go inside or up close:** cut, `hide(CUT1, CUT2)` the first set, build a giant version at the same spot with `only(CUT1, CUT2)`, and put him next to it. `hide` brings the first set back after CUT2. If shot 3 gets a new set, use `only(0, CUT1)` for the old one, or you'll have two on top of each other.
- **Before and after:** the same camera in shot 1 and 3.
- **Something is already moving in the first picture:** start it before 0. `drop.move(-.3, .4, to=...)` and `he.hop(-.2)` both work.
- **Cut something open:** a floor, a back wall and no front wall. The `dollhouse` is that for buildings. For a machine, build the back half and put the moving parts in front of it.
- **A door or a lid:** a group with its middle at the hinge, the door built to one side of it, then `turn`. Open it away from the camera, or it hides what's inside.
- **Two things next to each other:** the same camera, the same distance from him, a word on each one, and the same thing happens to both at the same second.
- **Something travels through a pipe:** `p = film.pipe([...], kind='glass')`, then a ball with `drive(lambda t: Matrix.Translation(p.along((t - 2) / 3)))`.
- **Many small things:** a `for` loop with `film.rnd.uniform(a, b)`, so they're a little different each time. Under about 150.
- **Something liquid changes color:** `film.recolor(tank.water, 2, 5, '#6E8F2E')`.
- **He rides it:** `he.stand(t, at=(0, 0), on=thing, top=.4)`.
- **Something heavy on a hand truck:** `truck = film.handtruck(at=(.1, 0, .17), color='#1E3A6E')`, then `fridge = film.fridge(at=truck.load, on=truck)`, which comes strapped in. `truck.put(0, rot=(0, -34, 0))` has it tipped back already, and `truck.turn(1, 1.8, by=(0, -34, 0))` tips it. At about 34 the weight is over the wheels. He stands at `at=(-.82, -.08), facing=42` and holds the side of it: `he.touch(t, truck, spot=(.13, -.24, .98), side=(-1, 0, 0), which='left')`.
- **Two of them and one big thing:** the second one goes in front on the right, so he hides as little as possible. With the hand truck from above, this fits: `film.moving_box(label='SMITH', at=(.88, -.95, 0), size=(.92, .60, .40))` with their name on it, the second one on top with `other.stand(0, at=(.88, -.93, .40), facing=-35).look(0, (-2.6, -4.5, 1.4))`, and the camera at `view((.23, 0, .90), 8, yaw=8, high=9)`. A name on the fridge would be behind him, so put it on the box. A hat in his own color disappears, so give it another one. A cap that's turned around only shows from the side, which is why he's turned.
- **Holding a cup:** `he.hand(0, 'out', 'left').hold(cup, 0, which='left', grip=(0, 0, .03))` holds it out to the side, and `'up'` holds it next to his face. Steam goes on the cup, `film.steam(cup, -2, 4)`, but only in a movie. In a picture it looks like little white balls.
- **Their name and number at the end:** the last caption, for at least two seconds, while he holds his last pose: `film.caption(12.9, 15, 'Sal & Sal Moving\n555-0142')`. Does the voice go right up to the end? Then `film.hold(14.8, 2)` makes room for it.
- **He should react to where something is now:** `he.look(t, thing)`. He follows it by himself.

## Notes you may see

| It says | It means |
|---|---|
| `is still moving when everybody waits` | Move the `film.hold` to a second when he only looks |
| `is only there for 0.7 seconds` | Words or a label that go by too fast to read |
| `starts a new loc before the last one ends` | Two moves of the same thing overlap. Start the second one later |
| `The scene file has to make a Film and call it film` | The variable has another name |
| `He can't feel '...'` or `His hands can't do '...'` | Pick a word from the lists above |
| `gets its color from a pattern, so recolor can not change it` | Use a plain color for that part: `film.look.toy(...)` |
| A Python error with a line number | Your file. Fix that line and run `look` again. It's over in seconds |
