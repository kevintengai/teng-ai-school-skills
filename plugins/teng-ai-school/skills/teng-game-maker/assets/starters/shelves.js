/* SLOW BURN. The product is the star, and nobody has to talk.
   Good for candles, books, gifts, clothes, hardware and anything with a shelf. */
const GAME = {

  /* THE SIGN */
  name: ['SLOW', 'BURN'],
  under: 'CANDLES',
  start: ['The shop opens in a minute.', 'Put each candle where it goes.'],

  /* THE LOOK */
  look: 'golden',
  place: 'shop',
  colors: { main: '#6b7a4c', dark: '#3a2b22', pop: '#f0b65a' },

  /* WHO YOU ARE, WHAT YOU CARRY, WHERE IT GOES */
  you: { skin: 'light', hair: 'bob', hairColor: 'grey', outfit: 'overalls', top: 'cream', bottom: 'main', glasses: true },
  carry: 'candle',
  spot: 'shelf',
  signs: ['flower', 'snow', 'lemon'],
  first: 'lemon',

  /* WHAT'S IN THE WAY */
  way: 'boxes',
  waySays: 'This way up!',

  /* THE FLOOR, FROM ABOVE */
  floor: [
    '............',
    '............',
    '..........k.',
    'L...........',
    '............',
    '..====......',
    '............',
    '.........F..',
    '............',
    '.S..........',
    '......r..E..',
    'P..........S',
    '............',
  ],
  where: { k: 'cat', L: 'floorlamp', F: 'bag', r: 'rug' },

  /* HOW MANY, AND WHAT THE SHELVES SAY */
  people: [
    { before: 'Something smells missing.', after: 'Mmm, lemon!' },
    { before: 'One gap left here!', after: 'Just right!' },
    { before: 'Last one!', after: 'Open the doors!' },
  ],
  others: [
    { empty: 'All full here!', wrong: 'Wrong smell!' },
    { empty: 'Nope, not me!', wrong: 'Too fancy for me!' },
  ],
  words: { again: 'Grab the next one' },

  /* WHEN THEY WIN */
  win: 'We’re open!',
  count: 'candles',
  button: 'Shop the candles',
  link: '',
};
