# Looks and colors

Change `look` and `colors`, and everything follows: the light, the letters, the signs, the buttons, the music and the confetti. Nothing else in the file has to move. That's why people can test the pencil version first and turn on the lights later.

| `look` | How it feels | Music | Fits |
|---|---|---|---|
| `sketch` | Pencil on graph paper, no sound, no confetti | None | Trying an idea, and seeing what people miss |
| `night` | Dark street, warm lamps, neon name | Slow late-night jazz | Bars, pizza, gyms, games, anything after dark |
| `sunny` | Blue sky, big sticker letters | Bouncy and light | Kids, pets, dentists, cleaning, ice cream |
| `golden` | Late sun, warm wood, a hanging sign | A guitar on a porch | Food, coffee, crafts, farms, weddings |
| `oldschool` | Light bulbs, stripes, checkered floor | Four voices and finger snaps | Barbers, diners, garages, anything that's been there forever |

Run `looks` to put the picture on their screen, and ask which one feels the most like them. If what they said already answers it, like "cozy, not night," don't ask. Pick it, say which one you picked, and open it. No hint at all and "you pick"? Night for a street, golden for food, sunny for the rest. Don't pick by industry if the place feels different. A goth flower shop is `night`.

Drew something yourself? Look at it again after you change the look. Dark lines disappear at night, and [draw.md](draw.md) says how to fix that.

## Colors

- `main` is the color on their real sign, van or website. It goes on the sign, the button, the chairs and the uniforms. If it's very pale, use the darker color from their logo instead, because white letters have to sit on it.
- `dark` is for words and shadows. Navy, deep green, dark brown or near black. Pick one that leans toward `main`.
- `pop` is the bright one: gold, sun yellow, mint. It's for small things.

Colors can be plain words (red, orange, yellow, green, lime, teal, blue, navy, sky, purple, pink, brown, cream, gold, maroon, mint, peach, black, white, grey) or codes like `#b3202a`. With a logo or a photo, read the code from the picture.

Give the player a shirt that stands out from the floor. White or bright on a dark floor, strong color on wood.

## The pencil version

In `sketch`, nothing glows and nothing is louder than anything else, so a first-time player shows you what they don't see. If they walk right past the thing, add `glow: true`. Small rays go around it. Test again with somebody new, then turn on the lights.

## A new version for a holiday

Same game, new clothes. It's also a good reason to call a client again.

- **Fall:** `look: 'golden'`, `weather: 'leaves'`, a `pumpkin`, a `haybale`, and a red or blue shirt so the player doesn't vanish into the grass
- **December:** `weather: 'snow'`, a `snowman`, `santa` hats, and a `gift` to carry
- **Halloween:** `look: 'night'`, `weather: 'leaves'`, `pumpkin`s, and somebody in a `crown`
- **Spring or Valentine's:** `weather: 'petals'`, a `bouquet` to carry, `heart`, `flower` and `tulip` for the signs
- **Grand opening or a birthday:** `balloons`, `party` hats, a `cake`
