/* GREEN THUMB. Something needs looking after.
   Good for florists, landscapers, farms, garden centers and pond care. */
const GAME = {

  /* THE SIGN */
  name: ['GREEN', 'THUMB'],
  under: 'GARDEN CENTER',
  start: ['You’re Ivy. Grab the can,', 'then save the thirsty one.'],

  /* THE LOOK */
  look: 'sunny',
  place: 'yard',
  colors: { main: '#2f8f5b', dark: '#1f4434', pop: '#ffd257' },

  /* WHO YOU ARE, WHAT YOU CARRY, WHERE IT GOES */
  you: { skin: 'olive', hair: 'long', hairColor: 'black', hat: 'straw', outfit: 'overalls', top: 'pink', bottom: 'dark' },
  carry: 'wateringcan',
  carryCall: 'can',
  spot: 'garden',
  signs: ['tulip', 'sun', 'drop'],
  first: 'drop',

  /* WHAT'S IN THE WAY */
  way: 'veggies',
  waySays: 'Carrots don’t move.',
  walker: { thing: 'chicken', from: 1 },

  /* THE FLOOR, FROM ABOVE */
  floor: [
    '............',
    '............',
    '............',
    'U..........H',
    '..........w.',
    '............',
    '...====.....',
    '..........k.',
    '.S..........',
    '............',
    '.......E....',
    'C..P.......S',
    '............',
  ],
  where: { U: 'sunflower', H: 'hose', k: 'rock', C: 'crates' },

  /* HOW MANY, AND WHAT THE PLANTS SAY */
  people: [
    { before: 'Water... please...', after: 'Ahh, that’s better!' },
    { before: 'I’m basically a raisin.', after: 'Hello, sunshine!' },
    { before: 'Is it raining yet?', after: 'Look at us now!' },
  ],
  others: [
    { empty: 'We’re good!', wrong: 'We just drank!' },
    { empty: 'Lovely day!', wrong: 'I’m a cactus!' },
  ],
  words: { again: 'Grab the can again' },

  /* WHEN THEY WIN */
  win: 'Full bloom!',
  count: 'gardens',
  button: 'Plan my garden',
  link: '',
};
