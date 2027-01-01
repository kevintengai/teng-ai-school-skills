/* MOON LUNCH. Aliens ordered pizza, and a robot dog wants it too.
   Good for a kid's idea, space, and anything that's a little silly. */
const GAME = {

  /* THE SIGN */
  name: ['MOON', 'LUNCH'],
  start: ['You’re an astronaut. Grab the', 'pizza, then find who ordered.'],

  /* THE LOOK */
  look: 'night',
  place: 'space',
  colors: { main: '#7a5cff', dark: '#151238', pop: '#ffd23f' },

  /* WHO YOU ARE, WHAT YOU CARRY, WHERE IT GOES */
  you: { skin: 'brown', hair: 'puffs', hairColor: 'black', hat: 'spacehelmet', outfit: 'spacesuit', shoes: 'purple' },
  carry: 'pizza',
  spot: 'ufo',
  signs: ['star', 'moon', 'heart'],
  first: 'moon',

  /* WHAT'S IN THE WAY, AND WHO'S COMING AFTER YOU */
  way: 'crater',
  waySays: 'Whoa. A moon hole.',
  walker: { thing: 'robodog', from: 2, chases: true },

  /* THE FLOOR, FROM ABOVE */
  floor: [
    '............',
    '............',
    'r..........f',
    '............',
    '............',
    '...====.....',
    '............',
    '.w.........r',
    '............',
    '..E.........',
    '............',
    'k.......P..r',
    '....S.......',
  ],
  where: { r: 'rock', f: 'flag', k: 'rocket' },

  /* WHO NEEDS YOU, ONE AFTER ANOTHER. They're green unless you say so */
  people: [
    { who: { hair: 'bald', eyes: 3, top: 'purple' }, before: 'I see it! I see it! I see it!', after: 'Zorp zorp!' },
    { who: { hair: 'pigtails', hairColor: '#ff6fb5', small: true, top: 'orange' }, before: 'Is there pineapple??', after: 'Zorp! Pineapple!' },
    { who: { hair: 'curlers', hairColor: 'white', glasses: true, top: 'teal' }, before: 'I waited 100 moons.', after: 'It’s cold. I love it.' },
  ],
  others: [
    { who: { hair: 'mohawk', hairColor: 'orange', eyes: 1, top: 'red' }, empty: 'No pizza, no talk.', wrong: 'Not my pizza!' },
    { who: { hair: 'bald', top: 'sky' }, empty: 'Blorp! I mean hello.', wrong: 'Blorp! Nope!' },
  ],
  words: { again: 'Grab another one' },

  /* WHEN THEY WIN. No button, so it ends on a big Play again */
  win: 'Moon lunch hero!',
  count: 'pizzas',
};
