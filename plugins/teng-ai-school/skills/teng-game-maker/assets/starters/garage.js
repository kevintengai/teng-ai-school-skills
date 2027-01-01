/* BIG AL'S. The customer is in the car.
   Good for mechanics, car washes, tire shops, dealers and driving schools. For a wash, carry a sponge and make the cars muddy. */
const GAME = {

  /* THE SIGN */
  name: 'BIG AL’S',
  under: 'AUTO REPAIR',
  start: ['You’re Al. Grab the wrench,', 'then find the smoking car.'],

  /* THE LOOK */
  look: 'oldschool',
  place: 'shop',
  colors: { main: '#d9691e', dark: '#1f2d3d', pop: '#ffd23f' },
  floorKind: 'tiles',

  /* WHO YOU ARE, WHAT YOU CARRY, WHERE IT GOES */
  you: { skin: 'fair', hair: 'bald', beard: 'full', hairColor: 'brown', hat: 'cap', outfit: 'overalls', top: 'sky', bottom: 'dark' },
  carry: 'wrench',
  spot: 'car',
  signs: ['gear', 'bolt', 'key'],
  first: 'gear',

  /* WHAT'S IN THE WAY */
  way: 'sleeper',
  waySays: 'I’m on my break.',

  /* THE FLOOR, FROM ABOVE */
  floor: [
    '............',
    '............',
    'd..........B',
    '............',
    '............',
    '......====..',
    't...........',
    '............',
    '....S......C',
    '............',
    '.........E..',
    'R..P........',
    '......S.....',
  ],
  where: { d: 'dog', B: 'barrel', t: 'tire', C: 'cooler', R: 'radio' },

  /* WHO NEEDS YOU, ONE AFTER ANOTHER */
  people: [
    { who: { skin: 'light', hair: 'bun', hairColor: 'white', glasses: true, top: 'purple' }, before: 'It goes clunk, dear.', after: 'It purrs!' },
    { who: { skin: 'dark', hair: 'buzz', hairColor: 'black', top: 'red' }, before: 'Is smoke normal?', after: 'Good as new!' },
    { who: { skin: 'tan', hair: 'long', hairColor: 'black', top: 'yellow' }, before: 'I just turned up the radio.', after: 'Thanks, Al!' },
  ],
  others: [
    { who: { skin: 'olive', hair: 'short', hairColor: 'black', top: 'teal' }, empty: 'Oil change for me!', wrong: 'Mine runs great!' },
    { who: { skin: 'brown', hair: 'locs', hairColor: 'black', top: 'pink' }, empty: 'Take your time, Al!', wrong: 'Just here for tires!' },
  ],

  /* WHEN THEY WIN */
  win: 'Back on the road!',
  count: 'cars',
  button: 'Book a tune-up',
  link: '',
};
