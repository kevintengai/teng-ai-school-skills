/* WILLOW BAKERY. Somebody's waiting for something good.
   Good for bakeries, cafes, restaurants, ice cream shops, pharmacies and front desks. Use spot: 'table' if they sit down. */
const GAME = {

  /* THE SIGN */
  name: 'WILLOW',
  under: 'BAKERY',
  start: ['You’re on the early shift.', 'Get the cake to the right person.'],

  /* THE LOOK */
  look: 'golden',
  place: 'shop',
  colors: { main: '#a8452c', dark: '#3f2519', pop: '#f4b942' },

  /* WHO YOU ARE, WHAT YOU CARRY, WHERE IT GOES */
  you: { skin: 'brown', hair: 'bun', hairColor: 'black', outfit: 'apron', top: 'cream', apron: 'main', hat: 'bandana', hatColor: 'pop' },
  carry: 'cake',
  spot: 'counter',
  signs: ['cherry', 'lemon', 'heart'],
  first: 'heart',

  /* WHAT'S IN THE WAY */
  way: 'display',
  waySays: 'Mind the cupcakes!',

  /* THE FLOOR, FROM ABOVE */
  floor: [
    '............',
    '.......c....',
    'F...........',
    '...........K',
    '............',
    '...====.....',
    '..........P.',
    '............',
    'B........S..',
    '............',
    '..S.....~...',
    '...........R',
    '.....E......',
  ],
  where: { c: 'crates', F: 'fridge', K: 'bookshelf', B: 'barrel', '~': 'mat', R: 'radio' },

  /* WHO NEEDS YOU, ONE AFTER ANOTHER */
  people: [
    { who: { skin: 'light', hair: 'pigtails', hairColor: 'red', top: 'pink', hat: 'party', hatColor: 'teal' }, before: 'I’m turning six!', after: 'Best cake ever!' },
    { who: { skin: 'tan', hair: 'wild', hairColor: 'brown', outfit: 'suit', tie: 'blue' }, before: 'I forgot our anniversary.', after: 'You saved me!' },
    { who: { skin: 'dark', hair: 'afro', hairColor: 'grey', glasses: true, top: 'purple' }, before: 'It’s not even a party.', after: 'Worth every crumb!' },
  ],
  others: [
    { who: { skin: 'olive', hair: 'long', hairColor: 'black', top: 'teal' }, empty: 'It smells so good!', wrong: 'I said croissant!' },
    { who: { skin: 'fair', hair: 'balding', hairColor: 'white', beard: 'full', top: '#5b7f5a' }, empty: 'I’ll just stand here.', wrong: 'Only coffee for me!' },
  ],
  words: { again: 'Grab the next cake' },

  /* WHEN THEY WIN */
  win: 'Sweet work!',
  count: 'cakes',
  button: 'Order a cake',
  link: '',
};
