/* ROSIE'S FLOWERS. Three places that are really different, each with its name on it.
   Good for florists, caterers, couriers, and any paper drawing where the doors have names. */
const GAME = {

  /* THE SIGN */
  name: 'ROSIE’S FLOWERS',
  start: ['You’re Rosie. Grab the flowers,', 'then find the right door.'],

  /* THE LOOK */
  look: 'sunny',
  place: 'street',
  colors: { main: '#d6447f', dark: '#25503a', pop: '#8fd3a5' },

  /* WHO YOU ARE, WHAT YOU CARRY, WHERE IT GOES */
  you: { skin: 'light', hair: 'curls', hairColor: 'grey', glasses: true, outfit: 'apron', top: 'green', apron: 'main' },
  carry: 'bouquet',
  carryCall: 'flowers',
  spot: 'building',
  buildings: [
    { name: 'Hospital', color: '#f4f7fb', top: '#4f8fd0', roof: 'flat' },
    { name: 'School', color: '#d8704a', top: '#7d3a2c', roof: 'peak' },
    { name: 'Wedding', color: '#fbeedd', top: '#e07ba6', roof: 'steeple' },
  ],
  signs: ['heart', 'star', 'bell'],
  first: 'bell',

  /* WHAT'S IN THE WAY */
  way: 'parked',
  waySays: 'Beep! Go around!',
  walker: { thing: 'goose', from: 2, chases: true },

  /* THE FLOOR, FROM ABOVE */
  floor: [
    '............',
    '............',
    '............',
    'T...........',
    '....====....',
    '...........T',
    '............',
    '........w...',
    '.........E..',
    '............',
    '..P.........',
    '.........S.M',
    'f...........',
  ],
  where: { T: 'tree', M: 'mailbox', f: 'flowers' },

  /* WHO NEEDS YOU. at says which sign they're under, because these places stay put */
  people: [
    { at: 'bell', who: { skin: 'tan', hair: 'wild', hairColor: 'black', outfit: 'suit' }, before: 'The wedding is TODAY?!', after: 'You saved my life!' },
    { at: 'heart', who: { skin: 'brown', hair: 'balding', hairColor: 'white', glasses: true, top: 'sky' }, before: 'The food here is terrible.', after: 'Oh, they’re beautiful!' },
    { at: 'star', who: { skin: 'dark', hair: 'bun', hairColor: 'black', top: 'yellow' }, before: 'It’s my last day...', after: 'I’m not crying!' },
  ],
  others: [
    { at: 'heart', empty: 'Visiting hours are over!', wrong: 'Nobody’s sick here!' },
    { at: 'star', empty: 'Class is in!', wrong: 'We have a test!' },
    { at: 'bell', empty: 'Shh! They’re kissing!', wrong: 'We’ve got plenty!' },
  ],
  words: { again: 'Grab the next ones' },

  /* WHEN THEY WIN */
  win: 'All delivered!',
  count: 'bouquets',
  button: 'Send flowers',
  link: '',
};
