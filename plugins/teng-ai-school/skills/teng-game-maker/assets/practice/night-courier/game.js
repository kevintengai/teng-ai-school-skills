/* NIGHT COURIER. Everything that's yours is in this file. Change it, then make the game again. */
const GAME = {
  name: ['NIGHT', 'COURIER'],
  start: ['Pick up the letter.', 'Find the right door.'],

  look: 'sketch',          // pencil first. Then try night, sunny, golden or oldschool
  place: 'street',
  colors: { main: '#2d63e8', dark: '#1b2457', pop: '#ffd257' },

  you: { skin: 'fair', hair: 'short', hairColor: '#3a2a35', hat: 'helmet', hatColor: '#ffc21a', outfit: 'vest', bag: true, shoes: 'white' },
  carry: 'letter',
  spot: 'door',
  signs: ['star', 'sun', 'moon'],
  first: 'moon',
  way: 'bench',
  waySays: 'Ow! Go around!',

  floor: [
    '...o........',
    '............',
    'c...........',
    '............',
    'H..L====L..H',
    '............',
    '............',
    '........~...',
    '............',
    '..E.........',
    '........P...',
    'M..........T',
    '............',
  ],
  where: { o: 'pot', c: 'cat', H: 'hedge', L: 'lamp', '~': 'puddle', M: 'mailbox', T: 'bin' },

  people: [
    { who: { skin: 'light', hair: 'bun', hairColor: 'white', outfit: 'dress', top: '#b57be0' }, before: 'Where’s my letter?', after: 'My letter!' },
  ],
  others: [
    { empty: 'It’s midnight!', wrong: 'I was asleep!' },
    { empty: 'Did I order a pizza?', wrong: 'Not mine!' },
  ],
  words: { grab: 'Find the letter' },

  win: 'Delivered!',
  next: 'Street 2 is on its way',
};
