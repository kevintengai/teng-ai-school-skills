/* PETE'S POND CARE. It starts out green, and you make it clear.
   Good for pond care, and with spot: 'pool' for pool cleaning. */
const GAME = {

  /* THE SIGN */
  name: 'PETE’S',
  under: 'POND CARE',
  start: ['You’re Pete. Grab the net,', 'then find the green pond.'],

  /* THE LOOK */
  look: 'sunny',
  place: 'yard',
  colors: { main: '#2f7d4f', dark: '#20402f', pop: '#ffcf4d' },

  /* WHO YOU ARE, WHAT YOU CARRY, WHERE IT GOES */
  you: { skin: 'tan', hair: 'short', hairColor: 'grey', beard: 'full', hat: 'bucket', hatColor: '#c9b27a', outfit: 'overalls', top: 'red', bottom: 'dark' },
  carry: 'net',
  spot: 'pond',
  signs: ['fish', 'leaf', 'drop'],
  first: 'leaf',

  /* WHAT'S IN THE WAY */
  way: 'logs',
  waySays: 'We were here first, Pete.',
  walker: { thing: 'duck', from: 1 },

  /* THE FLOOR, FROM ABOVE */
  floor: [
    '............',
    '............',
    'r..........b',
    '............',
    '............',
    '.....====...',
    '............',
    '..w.........',
    '............',
    '.........E..',
    '............',
    '..P........f',
    'h.......S...',
  ],
  where: { r: 'rock', b: 'bush', f: 'flowers', h: 'hose' },

  /* WHO NEEDS YOU, ONE AFTER ANOTHER */
  people: [
    { who: { skin: 'brown', hair: 'curly', hairColor: 'black', top: 'orange' }, before: 'It’s pea soup back there!', after: 'I can see my toes!' },
    { who: { skin: 'light', hair: 'bun', hairColor: 'white', glasses: true, top: 'purple' }, before: 'Where are my babies?', after: 'Hello, Gerald!' },
    { who: { skin: 'olive', hair: 'short', hairColor: 'black', beard: 'stubble', top: 'sky' }, before: 'Even the frog moved out.', after: 'The frog’s back!' },
  ],
  others: [
    { who: { skin: 'fair', hair: 'bob', hairColor: 'blonde', top: 'pink' }, empty: 'Nice hat, Pete!', wrong: 'Ours is clear!' },
    { who: { skin: 'dark', hair: 'bald', beard: 'goatee', hairColor: 'black', top: 'yellow' }, empty: 'Ours is fine, I think.', wrong: 'I did mine myself!' },
  ],

  /* WHEN THEY WIN */
  win: 'Crystal clear!',
  count: 'ponds',
  button: 'Call Pete',
  link: '',
};
