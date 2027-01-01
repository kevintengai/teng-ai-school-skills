/* LOU'S BARBER SHOP. Somebody sits down, and you do something for them.
   Good for barbers, salons, dentists, tattoo shops, nail bars and spas. */
const GAME = {

  /* THE SIGN */
  name: 'LOU’S',
  under: 'BARBER SHOP',
  start: ['You’re Lou. Grab the clippers,', 'then find the right chair.'],

  /* THE LOOK */
  look: 'oldschool',
  place: 'shop',
  colors: { main: '#b3202a', dark: '#0f2147', pop: '#ffd23f' },
  between: 'pole',

  /* WHO YOU ARE, WHAT YOU CARRY, WHERE IT GOES */
  you: { skin: 'fair', hair: 'neat', hairColor: 'grey', glasses: true, beard: 'moustache', beardColor: '#3c3340', outfit: 'jacket', top: 'main', tie: 'dark', bottom: 'navy' },
  carry: 'clippers',
  spot: 'chair',
  signs: ['scissors', 'comb', 'moustache'],
  first: 'moustache',

  /* WHAT'S IN THE WAY */
  way: 'sleeper',
  waySays: 'Five more minutes...',

  /* THE FLOOR, FROM ABOVE */
  floor: [
    '...o........',
    '............',
    'c...........',
    '............',
    'H..L====L..G',
    '............',
    '............',
    '..~......S..',
    '..E..r......',
    '........P...',
    'M....S.....T',
    '............',
    '............',
  ],
  where: { o: 'cart', c: 'dog', H: 'magazines', L: 'plant', G: 'gumballs', '~': 'hair', r: 'rug', M: 'radio', T: 'coatrack' },

  /* WHO NEEDS YOU, ONE AFTER ANOTHER */
  people: [
    { who: { skin: 'tan', hair: 'wild', hairColor: 'black', cape: '#22283c' }, then: { hair: 'neat', outfit: 'suit', tie: 'red' }, before: 'I’ve got a wedding!', after: 'Wedding ready!' },
    { who: { skin: 'light', hair: 'wild', hairColor: 'red', cape: '#2c5a4a' }, then: { hair: 'neat', outfit: 'suit', top: '#59647a', tie: 'blue' }, before: 'I’ve got an interview!', after: 'I’m so hired!' },
    { who: { skin: 'brown', hair: 'wild', hairColor: '#33211a', cape: '#5b2a5e' }, then: { hair: 'neat', outfit: 'suit', top: '#2f7350', tie: 'yellow' }, before: 'It’s picture day!', after: 'Say cheese!' },
  ],
  others: [
    { who: { skin: 'fair', hair: 'curly', hairColor: 'red', glasses: true, cape: '#eef3f6' }, empty: 'Take your time!', wrong: 'Just a trim!' },
    { who: { skin: 'fair', hair: 'bald', beard: 'full', hairColor: 'grey', cape: '#dff0e6' }, empty: 'No rush here.', wrong: 'I’m growing it out!' },
  ],
  words: { again: 'Grab them again', go: 'Go to the', spot: 'chair' },

  /* WHEN THEY WIN */
  win: 'Looking sharp!',
  count: 'haircuts',
  button: 'Book your next haircut',
  link: '',
};
