# Something that isn't in the kit

Look at `assets/things.jpg` first. There are almost 200 things, and a close one that looks great beats a perfect one that looks homemade. If it really isn't there, here's what you can do. Tell them if you swapped something.

## Their own picture

Good for their product or their logo. Put the file in a folder called `pictures` next to `game.js`. PNG with a see-through background looks best. Keep it under 300 KB and about 400 pixels wide.

```
logo: 'logo.png',                                        // goes on the big sign instead of the name

things: {
  pack: { picture: 'backpack.png', size: [34, 40] },     // how wide and tall it is in the game
},
carry: 'pack',
```

Only use pictures they own. If the picture has a solid background, ask for one without it, or draw it instead. The logo goes on a white card, about the size of the sign. If the logo is white, set `logoOn: 'dark'`.

## One special detail on a person

Crumbs in the beard, a name tag, a parrot on the shoulder. Keep the person from the kit, so they still walk and turn around, and draw the detail on top with `extra`:

```
you: { skin: 'brown', hair: 'long', beard: 'full', outfit: 'stripes',
  extra(d) {
    if (d.facing === 'front') d.box(-9, -26, 7, 4, 1, 'white');            // a name tag
    if (d.facing !== 'back') d.thing('duck', 11, -27, 0.5);                // a duck on the shoulder
  } },
```

`d.facing` is `front`, `side` or `back`. From the side they always look right, and the game flips it for you. The feet are at 0, the chest goes from -30 to -13, and the middle of the head is at -38. The head is 9 wide each way, and the eyes are at 3.4 on each side. They shrink along with the person. On a kid (`small`), the middle of the head is at -35 and it's 11 wide each way. Look at all three in the close up.

It works on anybody: `you`, the customers, somebody in `way`, and inside `d.person`. Before you draw, check [kit.md](kit.md) for `pattern`, `big`, `tears`, `dance`, `socks`, two different `shoes`, curlers and antennas. Those are already done.

## Draw it yourself

```
things: {
  ferret: {
    size: [46, 30],            // how wide and tall
    moves: true,               // only if it uses d.t to move
    says: 'Dook dook!',        // when you bump into it
    sound: 'growl',            // snore, bark, meow, growl, boo, giggle, honk, quack, beep or ribbit
    draw(d) {
      d.oval(-2, -9, 18, 8, '#a9794f');                                   // body
      d.oval(-4, -7, 12, 4, '#f0dcc0');                                   // lighter belly
      d.oval(15, -17, 8, 7.5, '#a9794f');                                 // head
      d.circle(13, -18, 1.3, 'black'); d.circle(19, -18, 1.3, 'black');   // eyes
      d.line([[-18, -8], [-24, -14 + Math.sin(d.t * 6) * 2]], 5, '#7a5233');   // tail, wagging
    },
  },
},
```

It stands on 0, 0, right in the middle. Left is minus and **up is minus,** so a thing 30 tall goes from 0 up to -30.

| | |
|---|---|
| `d.box(x, y, wide, tall, round, color)` | from its top left corner |
| `d.oval(x, y, halfWide, halfTall, color, tilt)` | from its middle |
| `d.circle(x, y, size, color)` | |
| `d.line([[x, y], [x, y]], thick, color)` | round ends, any number of points |
| `d.shape([[x, y], ...], color)` | straight sides, filled in |
| `d.path('M0 0C...z', color)` and `d.curve('M0 0C...', thick, color)` | drawn like an SVG path |
| `d.sign('paw', x, y, size, color)` | any of the signs |
| `d.words('OPEN', x, y, tall, color)` | |
| `d.thing('goose', x, y, 1.4)` | something from the kit, bigger or smaller. `d.thing('cat', x, y, 1, { color: 'white' })` |
| `d.person({ hair: 'curls', small: true }, x, y, 1.2)` | somebody from the kit. At size 1 they're 47 tall. Add `{ mood: 'asleep', legs: false }` for a mood, or to sit them behind something. Moods are ok, glad, sad, wow, sleepy and asleep |
| `d.at(x, y, 1.5, () => { ... }, tilt)` | everything you draw in there gets moved and resized together |
| `d.zzz(x, y)` | the z's over somebody asleep |
| `d.shade(color, 0.2)` | lighter. Minus is darker |
| `d.t` | the seconds, for things that move |
| `d.main`, `d.dark`, `d.pop` | their colors |
| `d.ink` | dark in the daytime and light at night, so thin lines show in every look. `d.night` is true in Night Lights |

Any color word works too. To put your own thing on the floor, give it a letter in `where`. To block the way with it, use `way`. What it says comes from `waySays`, and from its own `says` if there isn't one. To make it wander around, follow you or chase you, use `walker`. Draw it facing right, and the game turns it around. Any size works, and a big one is scarier. Need something big that's only small in the kit? `biggoose: { size: [104, 60], moves: true, says: 'HONK!', draw(d) { d.thing('goose', 0, 0, 1.45); } }`.

**Your own three places.** `spot: ['booth', 'booth', 'booth']`. Nobody's standing there until you draw them, so put the customer in yourself with `d.who`:

```
booth: {
  size: [84, 96], moves: true,
  draw(d) {
    d.box(-40, -92, 80, 92, 6, d.main);
    d.person(d.who, 0, -24, 1.35, { mood: d.done ? 'glad' : 'sad', legs: false });
    d.box(-42, -30, 84, 30, 4, d.dark);                                       // the front of it
  },
},
```

`d.done` is true once they've got what they wanted, so give it something happy to do. The sign goes on a little post at the bottom left. The places are 120 apart, so you can paint up to 60 to each side for a background that joins up. Give each customer an `at`. In `who` you can only use the words from [kit.md](kit.md), plus `kind`, which is yours: `who: { kind: 'grumpy' }`, and then `if (d.who.kind === 'grumpy')` in your drawing.

**What makes it look like it belongs**

- About 30 to 40 wide and tall for something you carry, 100 to 115 wide for something in the way, 80 wide and 100 tall for a place.
- Chunky. In somebody's hand it's about as big as a fingernail, so a long thin thing turns into a stick. Tilt it, make it fat, and use a strong color.
- Something see-through, like a net or a glass, needs a dark rim.
- Four to ten simple shapes. A main shape, a darker part underneath, a lighter part on top, one small highlight.
- Round corners, no outlines, and solid colors that aren't pure black or pure white.
- Draw the one detail that makes it *that* thing. A ferret is long. A teapot has a spout.

**If you play as your own drawing,** it can't turn around or move its legs. That's fine for a coin or a ghost. For a person, use the kit and `extra`.

Then run `check`. Your drawings show up big and tiny in `checks/screens.png`, after the close up. Look at them in the look they're in, because a dark line disappears at night. Cover the label. If you couldn't tell what the tiny one is, draw it again simpler.
