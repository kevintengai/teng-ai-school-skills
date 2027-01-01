/* NINA'S TACOS. People line up outside.
   Good for food trucks, farmers markets, festivals, pop-ups and fundraisers. Try place: 'yard' for a field. */
const GAME = {

  /* THE SIGN */
  name: 'NINA’S TACOS',
  start: ['You’re Nina. Grab the taco,', 'then find who ordered it.'],

  /* THE LOOK */
  look: 'golden',
  place: 'street',
  colors: { main: '#c8402f', dark: '#3d211b', pop: '#f2b134' },

  /* WHO YOU ARE, WHAT YOU CARRY, WHERE IT GOES */
  you: { skin: 'olive', hair: 'bun', hairColor: 'black', outfit: 'apron', top: 'white', apron: 'main', flower: true },
  carry: 'taco',
  spot: 'stall',
  signs: ['flame', 'lemon', 'leaf'],
  first: 'flame',

  /* WHAT'S IN THE WAY */
  way: 'picnic',
  waySays: 'Hey! We’re eating here!',

  /* THE FLOOR, FROM ABOVE */
  floor: [
    '............',
    '............',
    'L..........L',
    '............',
    '.....====...',
    '...c........',
    '............',
    '............',
    '.E........b.',
    'H...........',
    '......P.....',
    '..........S.',
    '..S.........',
  ],
  where: { L: 'lamp', c: 'cat', b: 'barrel', H: 'hydrant' },

  /* WHO NEEDS YOU, ONE AFTER ANOTHER */
  people: [
    { who: { skin: 'tan', hair: 'short', beard: 'stubble', hat: 'hardhat', hatColor: 'yellow', outfit: 'vest' }, before: 'I get twelve minutes!', after: 'Best twelve minutes!' },
    { who: { skin: 'light', hair: 'ponytail', hairColor: 'blonde', top: 'teal' }, before: 'Extra spicy, please!', after: 'So hot! So good!' },
    { who: { skin: 'dark', hair: 'afro', hairColor: 'black', top: 'purple' }, before: 'I’m not sharing.', after: 'Okay, two more!' },
  ],
  others: [
    { who: { skin: 'brown', hair: 'bald', beard: 'goatee', hairColor: 'black', top: '#4f9fb8' }, empty: 'I’m still deciding.', wrong: 'I had the burrito!' },
    { who: { skin: 'fair', hair: 'curly', hairColor: 'grey', glasses: true, top: '#6fae7d' }, empty: 'Smells amazing!', wrong: 'No onions for me!' },
  ],

  /* WHEN THEY WIN */
  win: 'Lunch is served!',
  count: 'tacos',
  button: 'Find the truck today',
  link: '',
};
