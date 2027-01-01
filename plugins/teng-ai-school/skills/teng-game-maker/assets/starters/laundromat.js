/* GUS'S. Everybody leaves one sock behind, and Gus is going to find out whose it is.
   Good for laundromats, dry cleaners and repair shops. */
const GAME = {

  /* THE SIGN */
  name: 'GUS’S',
  under: 'LAUNDROMAT',
  start: ['You’re Gus. Grab the lost sock,', 'then find out whose it is.'],

  /* THE LOOK */
  look: 'sunny',
  place: 'shop',
  colors: { main: '#16838a', dark: '#14305c', pop: '#ffd23f' },
  floorKind: 'checks',
  plants: false,

  /* WHO YOU ARE, WHAT YOU CARRY, WHERE IT GOES */
  you: { skin: 'olive', hair: 'bald', beard: 'moustache', beardColor: 'grey', big: true, top: 'red', pattern: 'flowers', bottom: '#6d5a43', tears: true },
  carry: 'sock',
  on: null,
  spot: 'washer',
  signs: ['flower', 'drop', 'bolt'],
  first: 'bolt',

  /* WHAT'S IN THE WAY */
  way: 'bigtv',
  waySays: 'Ricardo! You’re alive?!',

  /* THE FLOOR, FROM ABOVE */
  floor: [
    '............',
    '............',
    '............',
    'W..........W',
    'W..........W',
    '....====....',
    '............',
    '............',
    'g........E..',
    '............',
    '..P.........',
    '.........S.m',
    'b...........',
  ],
  where: { W: 'washer', g: 'gumballs', m: 'magazines', b: 'wetfloor' },

  /* WHO NEEDS YOU, ONE AFTER ANOTHER */
  people: [
    { who: { skin: 'light', hair: 'curls', hairColor: 'white', glasses: true, top: 'purple' }, before: 'That’s my lucky sock!', after: 'Bingo night is saved!' },
    { who: { skin: 'dark', hair: 'locs', hairColor: 'black', top: 'yellow' }, before: 'Gus, are you crying?', after: 'It’s just a sock, Gus.' },
    { who: { skin: 'tan', hair: 'short', hairColor: 'brown', top: 'lime', small: true }, before: 'That’s Mr. Toasty!', after: 'He came home!' },
    { who: { skin: 'brown', hair: 'buzz', hairColor: 'black', beard: 'goatee', outfit: 'jacket', top: 'navy' }, before: 'I’ve been looking since May.', after: 'I threw out the other one.' },
  ],
  others: [
    { who: { skin: 'olive', hair: 'long', hairColor: 'black', top: 'pink' }, empty: 'Is she still married to him?', wrong: 'Not my foot!' },
    { who: { skin: 'fair', hair: 'balding', hairColor: 'grey', top: 'green' }, empty: 'Got change for a five?', wrong: 'I only wear sandals!' },
  ],

  /* WHEN THEY WIN */
  win: 'No sock left behind!',
  count: 'socks',
  button: 'Find us on the map',
  link: '',
};
