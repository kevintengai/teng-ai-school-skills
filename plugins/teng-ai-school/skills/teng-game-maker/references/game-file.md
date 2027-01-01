# Writing game.js

Copy a starter, then change **everything** that's about somebody else: the name, the person, the lines, the three customers, the signs, the colors, the floor. If two games come out with the same floor and the same jokes, you've made a template, not a game.

| Starter | Its places | Good for |
|---|---|---|
| `barber.js` | `chair` | Barbers, salons, nails, tattoos, spas |
| `dentist.js` | `dentist` | Dentists, kids' doctors, clinics |
| `bakery.js` | `counter` (or `table`) | Bakeries, cafes, restaurants, ice cream, pharmacies |
| `market.js` | `stall` | Food trucks, markets, festivals, fundraisers |
| `groomer.js` | `pet` | Groomers, vets, pet shops, walkers |
| `garage.js` | `car` | Mechanics, car washes, tires, dealers |
| `laundromat.js` | `washer` | Laundromats, dry cleaners, repairs |
| `homes.js` | `house` | Realtors, cleaners, plumbers, roofers, movers |
| `shelves.js` | `shelf` | Anything you sell |
| `garden.js` | `garden` | Landscapers, farms, garden centers |
| `pond.js` | `pond` (or `pool`) | Pond care, pool cleaning |
| `deliveries.js` | `building` | Florists, caterers, couriers, and any drawing where the three places have names |
| `gym.js` | `stand` | Gyms, dance, tailors, photos, schools, sports |
| `treasure.js` | `mermaid`, then `door` | A kid's idea, anything at the beach, and how a second level works |
| `moon.js` | `ufo` | A kid's idea, space and aliens |
| `../practice/night-courier/game.js` | `door` | Streets at night, pizza, letters. With `place: 'shop'`, rooms in a hotel, office or school |

See them all in `assets/places.jpg`. Three things from the kit work as places too: `spot: ['rocket', 'tent', 'ship']`. Nothing fits? Take the closest one by what people do there, and draw what's missing. If a place is known for one thing and it isn't in the kit, [draw that](draw.md). It's the first thing they'll look for.

## Every line in the file

| Line | What it is |
|---|---|
| `name` | The big words on the sign. Up to 12 letters a line. Two lines: `['SLOW', 'BURN']`. A long one gets split by itself |
| `under` | Small words under the name, like `BARBER SHOP` |
| `start` | Two short lines on the first screen: who you are, and what to do |
| `look` | `sketch`, `night`, `sunny`, `golden` or `oldschool` |
| `place` | `street`, `shop` (indoors), `yard` (grass), `beach` or `space` (the moon. In `golden` it looks like Mars) |
| `colors` | `main` is their color and goes on the sign and the button. `dark` is for words. `pop` is the bright one |
| `you` | The player. See People in [kit.md](kit.md). The name of any thing works too, like `you: 'coin'` |
| `carry` | What you pick up. `carryCall` is the word for it, if the name sounds odd: `carryCall: 'can'` |
| `serve` | What happens when you bring it: `give`, `cut`, `wash`, `fix`, `water`, `paint` or `snap`. It guesses from the thing, so only set it when the guess is wrong, or for something you drew |
| `spot` | The kind of place, from the table above |
| `signs` | Three different signs, left to right. `first` is where the very first one goes. After that the signs move around between customers, so people have to look |
| `way` | The big thing in the middle. `waySays` is what it says when you bump it. `null` for nothing. Some take a color or a person: `way: { thing: 'bigcat', color: 'orange' }` |
| `floor`, `where` | The map, below |
| `people` | One for each customer, in order. Up to eight |
| `others` | The two who don't need it |
| `win`, `count` | `Looking sharp!` and `haircuts`, so it reads "3 haircuts in 25 seconds" |
| `button`, `link` | The one button, and where it goes: `https://`, `tel:`, `sms:` or `mailto:`. A phone number also shows under the button. No button at all gives a big Play again |

**When you need them**

| Line | What it is |
|---|---|
| `words` | Any words on the screen: `grab`, `again`, `go`, `spot`, `tryThe`, `drop`. "Take it to the" is `go`, then the sign, then `spot` |
| `goods` | What's on the shelves behind a `counter`. It guesses for bakeries, cafes and a few others. `goods: ['book', 'candle']`, or `null` for bottles and boxes |
| `between` | Something on the wall between the places, like `'pole'` for a barber |
| `buildings` | For `spot: 'building'`, three of these: `{ name: 'Library', color: '#e9e4da', top: '#5a6b8c', roof: 'dome' }`. `color` is the walls, `top` is the roof, and `roof` is `flat`, `peak`, `steeple`, `dome` or `tower` (a castle) |
| `stay` | `true` keeps every sign over its own place. `building`, your own things and numbered rooms do this by themselves |
| `floorKind` | `checks`, `wood`, `tiles`, `rubber` or `carpet`. Outside, `wood` makes a deck with a rail. On the `beach` that's a pier or a pirate ship |
| `path`, `plants` | `path: false` takes away what the game puts on the ground by itself: the stepping stones, the hopscotch and the bike. `plants: false` takes the plants off the bottom of tall phones |
| `on` | What the thing sits on. Indoors it's a stool or a small table, outdoors it's the ground. Also `'barrel'`, `'crates'`, `'haybale'`, `'rock'`, or `null` for the ground |
| `walker` | Something that wanders around: `{ thing: 'puppy', from: 2 }` shows up at customer 2. Put a `w` on the floor. `chases: true` makes it come after you, slower than you walk. If it catches you, it bumps you and yells. You don't drop anything. `follows: true` makes it a friend who stays right behind you and never gets in the way: `{ thing: 'kitten', follows: true, says: 'Wait up!' }`. `says` changes the words, `color` the color. Any size works, even `kraken` |
| `hint` | `true` makes the sign over the right place flash while they're carrying it. Only if people keep freezing, because finding it is the fun part |
| `weather` | `snow`, `petals`, `leaves` or `rain`. Good for a holiday version |
| `logo`, `logoOn` | A picture from the `pictures` folder, for the big sign. It sits on a white card. For a white logo, `logoOn: 'dark'` or any color, or `'none'` |
| `signSize` | `1.15` makes the name on the first screen bigger, `0.9` smaller. The banner inside the room stays the same. The printed sign is `sign`, below |
| `next` | A small line under the last button, like `'Street 2 is on its way'`. Take it out when it stops being true |
| `concept` | `true` until the owner says yes. Or your own words, like `'For Nana'` |
| `online` | The public address, once there is one. The printed sign needs it |
| `sign` | The printed sign's words: `{ big: 'Bored?', say: 'Scan me and play', small: '...' }` |
| `madeBy` | A small credit at the end: `{ name: 'Maya', link: 'https://...' }`. For a client's game, ask the owner first. For a kid, first name only |
| `lang` | Two letters, like `'es'`, when the game isn't in English. See the last section |

## The floor

Thirteen rows of twelve letters, seen from above. The three places are just past the top edge.

```
floor: [
  '...o........',     row 1, right in front of the places
  '............',
  'c...........',
  '............',
  'H..L====L..G',     the thing in the way
  '............',
  '............',
  '.........S..',
  '..E.........',     what you pick up
  '........P...',     you
  'M....S.....T',
  '............',
  '............',     row 13, under their thumb
],
where: { o: 'cart', c: 'dog', H: 'magazines', L: 'plant', G: 'gumballs', M: 'radio', T: 'coatrack' },
```

- `P` is you. `E` is what you pick up. `S` is where the next one lands, so use one or two, with open floor around them. `====` is the thing in the way, always four in a row. `w` is where the walker starts, so keep it away from `P` and `E`. A dot is empty floor.
- Any other letter is yours. Say what it is in `where`. For a color, use `c: { thing: 'cat', color: 'orange' }`.
- **Keep the top two rows clear in front of each place.** Those are letters 2 and 3, 6 and 7, 10 and 11. Small things fit at 4, 5, 8 and 9.
- **Put `====` between what you pick up and the places,** so people have to go around.
- **Keep `P` and `E` four to seven letters apart,** in the bottom half, where people can see both.
- Put the big things along the walls, and leave at least two letters of space to walk through.
- Move things around for every game. The dog can be by the door, and the thing in the way can be off to one side, as long as people still have to go around it.
- The game adds a few things by itself: stepping stones on the grass, a hopscotch and a bike on the street, and plants or leaves along the bottom of tall phones.

`check` tells you in plain words if something's blocked. If it says somebody can't finish with a customer, give `S` more room.

## The people

```
people: [
  { who: { skin: 'tan', hair: 'wild', hairColor: 'black', cape: 'navy' },
    then: { hair: 'neat', outfit: 'suit' },
    before: 'I’ve got a wedding!', after: 'Wedding ready!' },
],
others: [
  { who: { skin: 'fair', hair: 'curly' }, empty: 'Take your time!', wrong: 'Just a trim!' },
],
```

- **Everybody sees `before`, then `after`.** When you bring it to the right person, they say `before`, you do your thing, and they say `after`. That's the joke and the punchline, so put the best lines there and in `waySays`.
- **Is the punchline yours?** Use `reply` in place of `after`, and you say it: `before: 'Does he bite?', reply: 'Only snacks.'` It's the best way to get in what the owner always says.
- `wrong` is when you bring it to somebody by mistake. The game adds "Try the" and the sign, so don't write that part.
- `empty` is what the other two say when somebody knocks with nothing. A lot of people never see it.
- `then` is what changes about them. Use it when your job changes how people look, like hair or a clean shirt.
- `at: 'heart'` puts somebody at the place under that sign. Use it for `building`, where the hospital is always the hospital. The `others` can have it too, one for each place, so everybody's line fits where they are.
- `before`, `after` and `empty` stay under 30 letters. `wrong` stays under 22.
- Mix up ages, skin, hair and clothes. It should look like the real line at that counter.
- For `shelf` and `garden` nobody needs a `who`. The shelves and the plants do the talking.
- For `pet`, the words come from the animal, or from its owner. `who` is `{ pet: 'dog', color: '#d99a58', muddy: true, ears: 'pointy', patch: true, bow: 'pink' }`. Pets can be `dog`, `cat` or `bunny`.
- For `car`, put the color inside `who`: `who: { skin: 'tan', car: 'red' }`. The right one smokes, or it's dirty if you add `muddy: true`.
- For `mermaid`, `who` can have a `tail` color.

Use curly quotes inside the words (’ “ ”), so they never break the file.

## More levels

Get one screen right first. When people finish and ask for more, add levels. Everything you don't mention stays the same as the first one, so each level only needs what's different:

```
levels: [
  {},
  { call: 'Street 2', look: 'golden', way: 'roadwork', waySays: 'Road’s closed!', signs: ['bell', 'cloud', 'bolt'], first: 'bell',
    floor: [ ... ], people: [ ... ], others: [ ... ] },
],
```

Almost anything can change: `look`, `place`, `colors`, `spot`, `way`, `walker`, `where`, `people`. Only the name, the button and the ending are for the whole game. Give every level its own people, jokes and floor. A new floor needs its own `P`, `E`, `S` and `w`. `walker: null` leaves the walker out. `call` is the name that flashes up in between. If the first game only had one customer, `count` needs to be a word for more than one now, like `letters`.

## Another language

Only the people talk in it, and the buttons stay in English? Write just their lines, and change `tryThe` in `words` so it matches. Leave `lang` out.

The whole game? Write every line in their language and set `lang`. That's `start`, every `before`, `after`, `empty` and `wrong`, `waySays`, `win`, `count` and the button.

**Spanish is built in.** With `lang: 'es'` the buttons, the hints and the printed sign come out in Spanish by themselves. Just say what they pick up, with its article: `carryCall: 'la concha'`.

**Any other language** needs its own buttons too, and its own printed sign. `check` lists whatever is still in English.

```
lang: 'fr',
words: { grab: 'Prends la baguette', again: 'Encore une', go: 'Cherche', spot: '', tryThe: 'Cherche', drop: 'Oups !',
  start: 'Jouer', replay: 'Rejouer', thumb: 'Glisse ton doigt pour marcher', keys: 'Marche avec les flèches',
  of: 'sur', inTime: 'en', seconds: 'secondes', best: 'Ton record :', newBest: 'Nouveau record !', noLink: 'La page s’ouvre ici.',
  soundOn: 'Mettre le son', soundOff: 'Couper le son' },
sign: { big: 'Tu attends ?', say: 'Scanne et joue', small: 'Ça s’ouvre sur ton téléphone. Rien à télécharger.' },
```

`go` and `tryThe` are followed by the little sign, so "Cherche" and then the heart. That way no word has to match "the." The big sign can draw any accent, even the ones in phở.

Jokes are the first thing to go wrong in another language. Have somebody who grew up speaking it read every line before it goes up, and say that when you hand it over.
