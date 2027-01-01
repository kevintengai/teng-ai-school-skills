/* BIG SMILE. Somebody's a little nervous, and you're the nice part.
   Good for dentists, kids' doctors, eye doctors and clinics. small: true makes somebody a kid. */
const GAME = {

  /* THE SIGN */
  name: ['BIG', 'SMILE'],
  under: 'KIDS DENTIST',
  start: ['You’re Dr. Ana. Grab the brush,', 'then find the right kid.'],

  /* THE LOOK */
  look: 'sunny',
  place: 'shop',
  colors: { main: '#16929a', dark: '#173f4a', pop: '#ffc93c' },

  /* WHO YOU ARE, WHAT YOU CARRY, WHERE IT GOES */
  you: { skin: 'olive', hair: 'bun', hairColor: 'black', glasses: true, mask: true, outfit: 'coat', socks: 'orange', shoes: 'white' },
  carry: 'toothbrush',
  carryCall: 'brush',
  spot: 'dentist',
  signs: ['tooth', 'apple', 'sun'],
  first: 'apple',

  /* WHAT'S IN THE WAY */
  way: 'beanbag',
  waySays: 'I live here now.',

  /* THE FLOOR, FROM ABOVE */
  floor: [
    '............',
    '............',
    'F..........T',
    '............',
    '............',
    '....====....',
    'B...........',
    '............',
    '..........P.',
    '...E........',
    '...........C',
    'X.......S...',
    '............',
  ],
  where: { F: 'fishtank', T: 'tv', B: 'bookshelf', C: 'cooler', X: 'toys' },

  /* WHO NEEDS YOU, ONE AFTER ANOTHER */
  people: [
    { who: { skin: 'light', hair: 'pigtails', hairColor: 'red', top: 'pink', small: true }, before: 'Is it gonna hurt??', after: 'That tickled!' },
    { who: { skin: 'dark', hair: 'curls', hairColor: 'black', top: 'yellow', small: true }, before: 'I didn’t brush today.', after: 'So shiny!' },
    { who: { skin: 'tan', hair: 'short', hairColor: 'brown', top: 'purple', small: true }, before: 'Do I get a sticker?', after: 'I got TWO stickers!' },
    { who: { skin: 'fair', hair: 'bob', hairColor: 'blonde', top: 'lime', glasses: true, small: true }, before: 'My tooth is wiggly!', after: 'Can I come back tomorrow?' },
  ],
  others: [
    { who: { skin: 'brown', hair: 'afro', hairColor: 'black', top: 'sky', small: true }, empty: 'Nice socks!', wrong: 'I brushed twice!' },
    { who: { skin: 'fair', hair: 'balding', hairColor: 'grey', top: 'navy' }, empty: 'I’m just the driver.', wrong: 'I’m her dad!' },
  ],
  words: { again: 'Grab a new brush', go: 'Go to the', spot: 'chair' },

  /* WHEN THEY WIN */
  win: 'All smiles!',
  count: 'smiles',
  button: 'Book a cleaning',
  link: '',
};
