/* SOGGY DOG. The customer has four legs.
   Good for groomers, vets, pet shops, dog walkers and boarding. */
const GAME = {

  /* THE SIGN */
  name: 'SOGGY DOG',
  under: 'GROOMING',
  start: ['You’re Jen. Grab the soap,', 'then find the muddy one.'],

  /* THE LOOK */
  look: 'sunny',
  place: 'shop',
  colors: { main: '#16929a', dark: '#1d3b53', pop: '#ffc93c' },
  floorKind: 'tiles',

  /* WHO YOU ARE, WHAT YOU CARRY, WHERE IT GOES */
  you: { skin: 'light', hair: 'ponytail', hairColor: 'red', outfit: 'apron', top: 'pink', apron: 'dark' },
  carry: 'soap',
  spot: 'pet',
  signs: ['paw', 'bone', 'heart'],
  first: 'bone',

  /* WHAT'S IN THE WAY */
  way: 'bigdog',
  waySays: 'Zzz. Not it.',
  walker: { thing: 'puppy', from: 2 },

  /* THE FLOOR, FROM ABOVE */
  floor: [
    '............',
    '........o...',
    '............',
    'C..........A',
    '.w..........',
    '............',
    '....====....',
    'V...........',
    '............',
    '.S........E.',
    '............',
    'T....P.....B',
    '........S...',
  ],
  where: { o: 'cart', C: 'cat', A: 'fishtank', V: 'plant', T: 'toys', B: 'bucket' },

  /* WHO NEEDS YOU, ONE AFTER ANOTHER */
  people: [
    { who: { pet: 'dog', color: '#d99a58', muddy: true, bow: 'pink' }, before: 'I found a puddle!', after: 'So fluffy!' },
    { who: { pet: 'dog', color: '#f2ece2', patch: true, ears: 'pointy', muddy: true }, before: 'It was the cat.', after: 'I smell amazing!' },
    { who: { pet: 'dog', color: '#6b4a38', muddy: true, bow: 'pop' }, before: 'I regret nothing.', after: 'Who’s a good boy?' },
  ],
  others: [
    { who: { pet: 'cat', color: '#8a8d98' }, empty: 'No.', wrong: 'I’m a cat!' },
    { who: { pet: 'bunny', color: '#f2ece2' }, empty: 'Just visiting!', wrong: 'I did mine!' },
  ],

  /* WHEN THEY WIN */
  win: 'Squeaky clean!',
  count: 'dogs',
  button: 'Book a bath',
  link: '',
};
