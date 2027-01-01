/* IRON ROOM. Somebody's standing there, ready for you.
   Good for gyms, dance studios, tailors, photographers, schools and sports teams. */
const GAME = {

  /* THE SIGN */
  name: ['IRON', 'ROOM'],
  under: 'GYM',
  start: ['You’re the coach. Grab the weight,', 'then find who needs it.'],

  /* THE LOOK */
  look: 'night',
  place: 'shop',
  colors: { main: '#e0358f', dark: '#171a44', pop: '#39e0c8' },
  floorKind: 'rubber',

  /* WHO YOU ARE, WHAT YOU CARRY, WHERE IT GOES */
  you: { skin: 'dark', hair: 'buzz', hairColor: 'black', beard: 'goatee', outfit: 'tank', top: 'main', bottom: 'black' },
  carry: 'dumbbell',
  carryCall: 'weight',
  spot: 'stand',
  signs: ['bolt', 'flame', 'crown'],
  first: 'bolt',

  /* WHAT'S IN THE WAY */
  way: 'sleeper',
  waySays: 'This counts as stretching.',
  walker: { thing: 'robot', from: 2 },

  /* THE FLOOR, FROM ABOVE */
  floor: [
    '............',
    '............',
    'C..........T',
    '............',
    '............',
    'W....====...',
    '............',
    '..w.........',
    '............',
    '....E.....S.',
    '............',
    'A........P..',
    '..S.........',
  ],
  where: { C: 'cooler', T: 'tv', W: 'weights', A: 'arcade' },

  /* WHO NEEDS YOU, ONE AFTER ANOTHER */
  people: [
    { who: { skin: 'light', hair: 'long', hairColor: 'blonde', outfit: 'tank', top: 'teal' }, before: 'One more set!', after: 'New record!' },
    { who: { skin: 'tan', hair: 'short', hat: 'headband', hatColor: 'pop', outfit: 'tank', top: 'yellow' }, before: 'I said January. It’s January.', after: 'I did it!' },
    { who: { skin: 'brown', hair: 'bun', hairColor: 'grey', top: 'purple', glasses: true }, before: 'I’m 74. Hand it over.', after: 'Too light!' },
  ],
  others: [
    { who: { skin: 'olive', hair: 'locs', hairColor: 'black', outfit: 'hoodie', top: 'orange' }, empty: 'Is this your towel?', wrong: 'It’s my rest day!' },
    { who: { skin: 'fair', hair: 'balding', hairColor: 'brown', top: 'green' }, empty: 'Just here for the TV.', wrong: 'I pulled something!' },
  ],

  /* WHEN THEY WIN */
  win: 'Strong work!',
  count: 'sets',
  button: 'Try a free class',
  link: '',
};
