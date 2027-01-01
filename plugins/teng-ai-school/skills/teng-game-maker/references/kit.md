# What's in the kit

Look at the pictures first: `assets/things.jpg`, `assets/people.jpg` and `assets/places.jpg`. Use the exact names.

## To carry

`letter`, `clippers`, `scissors`, `coffee`, `cupcake`, `cake`, `croissant`, `bread`, `donut`, `pizza`, `burger`, `taco`, `hotdog`, `fries`, `icecream`, `smoothie`, `beer`, `bouquet`, `gift`, `package`, `book`, `key`, `bone`, `fish`, `wrench`, `hammer`, `roller`, `drill`, `bucket`, `spray`, `plunger`, `towels`, `toothbrush`, `tooth`, `dumbbell`, `guitar`, `candle`, `camera`, `lipstick`, `polish`, `ring`, `tire`, `bulb`, `shirt`, `sneaker`, `phone`, `laptop`, `ball`, `crown`, `wateringcan`, `seedling`, `egg`, `medkit`, `glasses`, `yarn`, `bag`, `coin`, `trophy`, `pumpkin`, `lollipop`, `mic`, `gamepad`, `suitcase`, `brush`, `soap`, `noodles`, `sushi`, `jar`, `bottle`, `pie`, `broom`, `shovel`, `net`, `backpack`, `teddy`, `soccer`, `hairdryer`, `paintbrush`, `faucet`, `battery`, `umbrella`, `apple`, `banana`, `handbag`, `boot`, `milk`, `popcorn`, `balloon`, `watch`, `teapot`, `sock`, `laundry`, `chest`, `concha`, `pho`, `potion`, `rocket`, `washer`

Anything below can be carried too. Small, simple shapes read best, because it gets tiny in somebody's hand.

## For the floor

`cat` and `dog` take a color: `where: { c: { thing: 'cat', color: 'orange' } }`.

**You walk around these:** `lamp`, `hedge`, `pot`, `cat`, `dog`, `mailbox`, `bin`, `plant`, `magazines`, `gumballs`, `cart`, `stool`, `sidetable`, `radio`, `coatrack`, `crates`, `barrel`, `bike`, `hydrant`, `tree`, `bush`, `flowers`, `rock`, `chalkboard`, `fishtank`, `cooler`, `weights`, `toys`, `floorlamp`, `parasol`, `balloons`, `cone`, `hose`, `snowman`, `haybale`, `wetfloor`, `tv`, `register`, `arcade`, `grill`, `bookshelf`, `sunflower`, `fridge`, `ladder`, `mower`, `toolbox`, `rocket`, `palm`, `surfboard`, `sandcastle`, `washer`, `ship`, `flag`, `tent`

**You walk over these:** `puddle`, `hair`, `rug`, `mat`, `petals`, `leaves`, `sawdust`, `shells`

Two `lamp`s in the same row get a string of lights between them, or little flags in the daytime.

## In the way

`bench`, `sleeper`, `bigdog`, `table`, `boxes`, `sofa`, `planter`, `roadwork`, `fountain`, `pond`, `logs`, `desk`, `clothes`, `picnic`, `parked`, `display`, `cushions`, `veggies`, `beanbag`, `bigcat`, `armchair`, `laundrycart`, `queue`, `bigtv`, `dragon`, `kraken`, `crater`, `van`, `boat`

- `sleeper` is somebody asleep on a bench with a cat on top. Change them with `way: { thing: 'sleeper', top: 'green', who: { skin: 'brown', hair: 'bald' }, cat: false }`.
- `beanbag` has a kid on it who won't leave. Change who it is the same way, or leave it empty with `who: null`.
- `armchair` is somebody asleep in a chair. Same idea: `way: { thing: 'armchair', color: 'green', who: { ... }, cat: true }`. `awake: true` if they only sit there and yell.
- `queue` is the long line. Put your own people in it with `who: [{ ... }, { ... }, { ... }]`, up to five.
- `bigcat`, `bigdog`, `dragon`, `kraken` and `parked` take a `color`. `bigcat` also takes `stripes: false`.
- `van` takes a `color`, and any sign for its side: `way: { thing: 'van', color: 'teal', sign: 'paw' }`.
- `bigtv` has a soap opera on. `show: 'game'` puts soccer on it.
- Everything needs a `waySays` that fits the place.

## Wanders around

`duck`, `chicken`, `puppy`, `robot`, `goose`, `kraken`, `crab`, `robodog`, `ghost`, `kitten`, `kid`. Each one makes its own noise. Give it different words with `says`, and a `color` if it's a `kitten`, `puppy`, `robodog` or `kraken`. `kid` takes a `who`. `cat` and `dog` work too, and anything else in the kit can slide around if you ask it to.

## Signs

Pick three that belong to them, in different shapes. Each color is the one the sign comes in. If two are the same color, the game changes one.

- **blue:** `star`, `bone`, `tooth`, `drop`, `scissors`, `anchor`, `cloud`, `snow`
- **orange:** `sun`, `paw`, `cup`, `carrot`, `hammer`, `shoe`, `ball`, `bread`
- **yellow:** `moon`, `lemon`, `bolt`, `key`, `crown`, `comb`, `bell`, `egg`
- **pink:** `heart`, `flower`, `camera`
- **red:** `tulip`, `pizza`, `cherry`, `apple`, `flame`, `car`, `moustache`, `mushroom`, `umbrella`, `clock`
- **green:** `leaf`, `house`, `tree`, `shirt`, `flag`
- **teal:** `fish`, `wrench`, `diamond`, `fork`, `gear`, `wave`
- **purple:** `dumbbell`, `note`, `book`, `glasses`, `cat`

One or two letters or numbers work too, like `signs: ['1', '2', '3']` for rooms.

## People

Everything's optional. For short curly hair use `curls`, and `curly` for long. A fishing hat is `bucket`. Colors can be `main`, `dark`, `pop`, a plain word or a code.

| | |
|---|---|
| `skin` | light, fair, tan, olive, brown, dark |
| `hair` | braid, puffs, curlers, short, neat, buzz, bald, balding, long, bob, bun, ponytail, pigtails, curly, curls, afro, locs, wild, mohawk |
| `hairColor` | black, brown, blonde, red, grey, white, or any color |
| `beard`, `beardColor` | stubble, full, goatee, moustache |
| `glasses` | `true`, or `'sun'` for sunglasses |
| `hat`, `hatColor` | antennas, spacehelmet, cap, helmet, hardhat, chef, beanie, cowboy, straw, bucket, headband, bandana, scarf, crown, santa, party |
| `outfit` | tee, apron, suit, coat, scrubs, overalls, vest, hoodie, dress, stripes, jacket, tank, spacesuit |
| `top`, `bottom`, `shoes`, `apron` | colors. Two different shoes: `shoes: ['black', 'lime']` |
| `boots` | a color. Tall ones, like rain boots |
| `pattern`, `patternColor` | flowers, dots, hearts, cherries, stars, leaves, plaid, stripes. It goes on the shirt, or on the apron |
| `big`, `tears`, `dance` | `true`. A big person, somebody who's crying, and somebody who can't stand still |
| `eyes` | `1` or `3`, for aliens. `skin` can be any code, like `#7bd66b` for green |
| `tie` | `true` or a color. A bow tie, or a real tie on a suit |
| `socks`, `earrings`, `mask`, `flower`, `bag` | `true` or a color |
| `phone` | `true`. They're always on it |
| `small` | `true` for a kid |
| `cape` | a color. The barber's cape, for `chair` |
| `tail` | a color, for `mermaid` |
| `extra` | a drawing on top of them, for the one detail nobody else has. See [draw.md](draw.md) |
