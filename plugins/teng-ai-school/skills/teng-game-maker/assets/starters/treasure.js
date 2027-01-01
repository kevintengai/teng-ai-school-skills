/* CAPTAIN CRUMBS. A game somebody's kid might make up, with a second level on a ghost ship.
   Good for a game from your head, a kid's game, and anything at the beach: surf shops, boat tours, seafood. */
const GAME = {

  /* THE SIGN */
  name: ['CAPTAIN', 'CRUMBS'],
  start: ['You’re Captain Crumbs. Grab it,', 'then find the right mermaid.'],

  /* THE LOOK */
  look: 'sunny',
  place: 'beach',
  colors: { main: '#e2483d', dark: '#173f5c', pop: '#ffd23f' },

  /* WHO YOU ARE, WHAT YOU CARRY, WHERE IT GOES. The extra part is the crumbs in the beard */
  you: {
    skin: 'brown', hair: 'long', hairColor: 'black', beard: 'full', hat: 'bandana', hatColor: 'red', outfit: 'stripes', top: 'navy', bottom: 'dark', shoes: ['black', 'lime'],
    extra(d) {
      if (d.facing === 'back') return;
      const side = d.facing === 'side' ? 3.5 : 0;
      for (const [x, y] of [[-4, -33], [1, -31.5], [4.5, -33.5], [-1, -35]]) d.circle(x + side, y, 1, '#f3c987');
    },
  },
  carry: 'chest',
  carryCall: 'treasure',
  spot: 'mermaid',
  signs: ['wave', 'anchor', 'star'],
  first: 'anchor',

  /* WHAT'S IN THE WAY, AND WHO'S COMING AFTER YOU */
  way: 'boat',
  waySays: 'Creeeak! Ouch.',
  walker: { thing: 'kraken', from: 2, chases: true, says: 'I SMELL COOKIES!' },

  /* THE FLOOR, FROM ABOVE */
  floor: [
    '............',
    '............',
    '............',
    '............',
    'T...........',
    '.....====...',
    '............',
    '...w.......u',
    '............',
    '.........E..',
    'c...........',
    '..P......h..',
    'S...........',
  ],
  where: { T: 'palm', u: 'surfboard', c: 'sandcastle', h: 'shells' },

  /* WHO NEEDS YOU, ONE AFTER ANOTHER */
  people: [
    { who: { skin: 'dark', hair: 'curly', hairColor: '#57d65c', top: 'purple', tail: '#8b5cc7' }, before: 'Is that... a cookie?', after: 'Oh. Gold. Fine.' },
    { who: { skin: 'fair', hair: 'pigtails', hairColor: '#ff6fb5', top: 'teal', tail: '#2fb3a3' }, before: 'Is it SHINY?', after: 'SHINY!! Mine now.' },
    { who: { skin: 'olive', hair: 'long', hairColor: 'white', top: 'pink', tail: '#f0a23a' }, before: 'You’re 300 years late.', after: 'Worth the wait.' },
  ],
  others: [
    { who: { skin: 'tan', hair: 'bun', hairColor: 'black', top: 'yellow', tail: '#4f9fd8' }, empty: 'Nice boots. Both of them.', wrong: 'Not shiny enough!' },
    { who: { skin: 'light', hair: 'wild', hairColor: 'red', top: 'green', tail: '#57a67c' }, empty: 'Hi! I’m a fish!', wrong: 'I asked for snacks!' },
  ],
  words: { again: 'Grab more treasure' },

  /* LEVEL 2. Only what's different goes in here. floorKind: 'wood' turns the beach into a deck */
  levels: [
    {},
    {
      call: 'The ghost ship',
      look: 'night',
      colors: { main: '#3fbf8f', dark: '#101a3c', pop: '#9dffb0' },
      floorKind: 'wood',
      spot: 'door',
      signs: ['moon', 'key', 'bell'],
      first: 'key',
      way: 'crates',
      waySays: 'Something in here said boo.',
      walker: { thing: 'ghost', from: 1 },
      floor: [
        '............',
        '............',
        'b..........b',
        '............',
        '............',
        '....====....',
        '............',
        '......w.....',
        'l..........l',
        '..E.........',
        '............',
        '.........P..',
        'b..S.......b',
      ],
      where: { b: 'barrel', l: 'lamp' },
      people: [
        { who: { skin: '#bfeeda', hair: 'bun', hairColor: 'white', outfit: 'dress', top: '#7fd6b0' }, before: 'I lost my key in 1702.', after: 'This isn’t my key.' },
        { who: { skin: '#bfeeda', hair: 'wild', hairColor: 'white', top: '#5fae95' }, before: 'Did somebody say snacks?', after: 'I can’t even chew.' },
        { who: { skin: '#bfeeda', hair: 'balding', hairColor: 'white', beard: 'full', top: '#7fd6b0' }, before: 'Who goes THERE?', after: 'Oh, hi, Crumbs.' },
      ],
      others: [
        { who: { skin: '#bfeeda', hair: 'long', hairColor: 'white', top: '#5fae95' }, empty: 'Boo. Sorry. Habit.', wrong: 'Boo! Wrong ghost!' },
        { who: { skin: '#bfeeda', hair: 'short', hairColor: 'white', hat: 'cap', hatColor: '#5fae95', top: '#7fd6b0' }, empty: 'You can see me?!', wrong: 'Right through me!' },
      ],
    },
  ],

  /* WHEN THEY WIN. No button, so it ends on a big Play again */
  win: 'Yo ho, Crumbs!',
  count: 'treasures',
};
