/* SAM SELLS HOMES. You go to them.
   Good for realtors, cleaners, plumbers, roofers, movers, painters and anybody who comes to your house. */
const GAME = {

  /* THE SIGN */
  name: ['SAM SELLS', 'HOMES'],
  start: ['You’re Sam. Grab the key,', 'then find the right house.'],

  /* THE LOOK */
  look: 'sunny',
  place: 'yard',
  colors: { main: '#2f74c9', dark: '#14305c', pop: '#ffc93c' },

  /* WHO YOU ARE, WHAT YOU CARRY, WHERE IT GOES */
  you: { skin: 'tan', hair: 'bob', hairColor: 'brown', outfit: 'suit', top: 'dark', tie: 'pop' },
  carry: 'key',
  spot: 'house',
  signs: ['tree', 'sun', 'bell'],
  first: 'sun',

  /* WHAT'S IN THE WAY */
  way: 'pond',
  waySays: 'Ribbit. Not for sale.',

  /* THE FLOOR, FROM ABOVE */
  floor: [
    '............',
    '............',
    'T..........M',
    '............',
    '............',
    '.....====..d',
    '..b.........',
    '............',
    '.........S..',
    'h...........',
    '...P........',
    '.........E..',
    '.S.........T',
  ],
  where: { T: 'tree', M: 'mailbox', d: 'duck', b: 'flowers', h: 'hose' },

  /* WHO NEEDS YOU, ONE AFTER ANOTHER */
  people: [
    { who: { skin: 'brown', hair: 'curly', hairColor: 'black', top: 'orange' }, before: 'Is it ours yet?', after: 'We’re home!' },
    { who: { skin: 'light', hair: 'short', hairColor: 'red', beard: 'full', top: 'green' }, before: 'We sold the couch already!', after: 'Our first house!' },
    { who: { skin: 'olive', hair: 'long', hairColor: 'black', top: 'pink' }, before: 'The cat picked this one.', after: 'The cat approves!' },
  ],
  others: [
    { empty: 'I already live here!', wrong: 'I like my old key!' },
    { empty: 'Nice suit, Sam!', wrong: 'Wrong driveway!' },
  ],

  /* WHEN THEY WIN */
  win: 'Welcome home!',
  count: 'families',
  button: 'See open houses',
  link: '',
};
