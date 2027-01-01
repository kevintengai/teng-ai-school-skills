# Scenes

Every page is a stack of scenes. Each one shows one thing. Four to eight is plenty.

## How a held scene works

`data-scene="pin"` holds the stage still while the visitor scrolls. `--length` is how long it holds, in screens x 100: `--length: 400` is four screens of scrolling. Use 300 to 480. Longer than that feels stuck.

Inside it, `data-show="a b c d"` times each line against the scroll, from 0 (the scene arrives) to 1 (it lets go):

- `data-show="0 0 .12 .2"` is there from the start and leaves between .12 and .2
- `data-show=".3 .38 .5 .58"` arrives, waits, leaves
- `data-show=".8 .9"` arrives and stays

Leave a gap between lines so only one is on screen at a time. Give each line at least .12 of the scroll to be read. Two to five words read best, eight at most.

Where words sit: `at left`, `at right`, `at bottom`, `at top`, `at middle`, plus `center`. Use the side of the picture that's empty. Two short sentences in one headline? Put a `<br>` between them so they don't break in odd places. With `at right`, write `<div class="shade right"></div>` too.

On phones the words move to the bottom by themselves. If the important part of the picture ends up behind them, add `above` to the media (`<div class="media above" ...>`): on phones the picture keeps the top of the screen and the words get the bottom. `closing` takes `right` and `above` as well.

`style="--focus: 60% 40%"` on `.media` or an image picks what stays in view when a screen crops it. When two photos melt into each other, it goes on `.media` and counts for both.

Everything still works with animation switched off or JavaScript blocked: scenes turn into normal sections. Keep it that way by never putting words inside a picture.

## Openings

**Film**: in the product, service and place templates.

**Photo that fills the screen** (no film)
```html
<section class="hero hero-photo on-photo" id="top">
  <img src="photos/shop.webp" width="2000" height="1333" alt="what the photo shows" style="--focus: 60% 50%">
  <div class="shade"></div>
  <div class="hero-copy wrap">
    <h1>Headline</h1>
    <p class="lead">One or two lines.</p>
    <div class="actions"><a class="button" href="tel:+15550142">Call us</a></div>
  </div>
</section>
```

**Before and after, as the opening** (no film, but two good photos)
```html
<section class="scene on-photo" id="top" data-scene="pin" style="--length: 380">
  <div class="stage">
    <div class="media above" data-dissolve=".3 .72" style="--focus: 50% 50%">
      <img src="photos/before.webp" width="1600" height="900" alt="before">
      <img src="photos/after.webp" width="1600" height="900" alt="after">
    </div>
    <div class="shade"></div>
    <div class="safe">
      <div class="at left" data-show="0 0 .2 .28">
        <h1>The question</h1>
        <p class="lead">The answer, in one or two lines.</p>
        <div class="actions"><a class="button" href="tel:+15550142">Call us</a></div>
      </div>
      <p class="line at left" data-show=".34 .42 .54 .62">Before, in 2 to 5 words</p>
      <p class="line at left" data-show=".72 .82">After, in 2 to 5 words</p>
    </div>
    <div class="cue"><i></i></div>
  </div>
</section>
```

**A person or product beside the words**: `hero hero-side`, in the person template. The photo's background has to be close to the page color, because it fades into it. If it isn't, use a cut-out (`class="cutout"`) or the photo opening above.

**A pattern from their trade** (no photos yet)

Use this whenever there are no photos, like a page for a business that hasn't said yes. A shape on the first screen keeps moving by itself. As they scroll, it grows until the brand color fills the whole screen, and the answer shows up on it.
```html
<section class="scene patterned" id="top" data-scene="pin" style="--length: 340">
  <div class="stage">
    <div class="media"><div class="pattern stripes pole" aria-hidden="true"></div></div>
    <div class="safe">
      <div class="at left" data-show="0 0 .1 .2">
        <h1>No appointment?<br>Walk in.</h1>
        <p class="lead">Who they are and where.</p>
        <div class="actions"><a class="button" href="#">...</a></div>
      </div>
      <div class="at left filled" data-show=".52 .6 .71 .77"><p class="lead">Do I need an appointment?</p><p class="line huge">No.</p></div>
      <div class="at left filled" data-show=".79 .87"><p class="lead">Men’s cut</p><p class="line huge">$25.</p></div>
    </div>
    <div class="cue"><i></i></div>
  </div>
</section>
```
Swap `stripes pole` for the one people already connect with that trade:

| Class | Good for |
|---|---|
| `stripes pole` | Barbers |
| `stripes` | Gyms, movers, candy, sports |
| `awning` | Bakeries, cafes, butchers, ice cream, flowers, corner shops |
| `waves` | Pools, ponds, plumbers, car washes, cleaners |
| `checks` | Garages, diners, pizza, tile and bathrooms |
| `dots` | Pets, kids, donuts, toys |
| `rays` | Solar, farms, breakfast spots, yoga |

Nothing fits, like a lawyer or an accountant? Use `class="hero hero-type brand-color"` from "Words only" below, so the first screen is one big block of their color.

- **Colors.** The accent is the one that fills the screen. `--pattern-2` is the color next to it, usually white or cream. `--pattern-3` is a third one, only for stripes. Put them in the brand block. With the other patterns, a second brand color goes on the words and the hours section (`--ink`, `--flip-page`).
- **The color screen is the plan's second part,** so don't build that part again underneath. In `place.html`, that's the `answer` section. Keep each line to two to four words, from `facts.txt`. `huge` fits four characters, like "No." or "$25." Leave it off for anything longer. Only one fact? Use one `filled` block with `data-show=".52 .62"`.
- **The headline** breaks after about 12 letters on a phone. If that looks odd, make it smaller in the brand block, like `@media (max-aspect-ratio: 4/5) { .live .patterned[data-scene="pin"] .at.left h1 { font-size: 11.2vw } }`.
- **They asked for calm, and nothing since about it moving?** Add `calm` after `patterned`, set `--length: 100`, use `data-show="0 0"` and leave out the `filled` lines. The pattern drifts and nothing grows.
- It's a decoration, so don't call it their pole or their awning. Swap in real photos as soon as they have some.

**Words only**
```html
<section class="hero hero-type" id="top">
  <div class="hero-copy wrap">
    <h1>Three to six words</h1>
    <p class="lead">One or two lines.</p>
    <div class="actions"><a class="button" href="#">...</a></div>
  </div>
</section>
```

**Giant words behind a product**: in the product template. The film or photo needs a see-through background, or the words will be hidden. Four to nine letters per word. The product should only cover the bottom of the letters. If it hides too much, move it: set `--room` (space above, sides, space below) in the brand block, for example `.media.fits { --room: 26svh 0 20svh; --room-phone: 20svh 0 26svh }`.

## In the middle

**One photo turns into another.** Before and after, closed and open, empty and full. Both photos should be the same size. The same spot is best, because it looks like one place changing, but a close-up and a wide shot work too. This is the best effect you can make without a video.
```html
<section class="scene on-photo" data-scene="pin" style="--length: 320">
  <div class="stage">
    <div class="media" data-dissolve=".16 .74">
      <img src="photos/before.webp" width="1600" height="900" alt="before">
      <img src="photos/after.webp" width="1600" height="900" alt="after">
    </div>
    <div class="shade"></div>
    <div class="safe">
      <p class="line at left" data-show="0 0 .3 .42">Monday.</p>
      <p class="line at left" data-show=".6 .74">Friday.</p>
    </div>
  </div>
</section>
```

**A photo grows until it fills the screen.** For the one great shot.
```html
<section class="scene grow" data-scene="pin" style="--length: 260">
  <div class="stage">
    <div class="media"><img src="photos/hero.webp" width="2000" height="1125" alt="..."></div>
    <div class="shade" data-show=".56 .74"></div>
    <div class="safe on-photo"><p class="line at bottom" data-show=".66 .8">One line.</p></div>
  </div>
</section>
```

**A paragraph that lights up word by word**: `section say`. For a story or a problem, 20 to 45 words. Use it once.

**Photos sliding sideways**: `scene reel`, in the place template. Four to eight photos, all upright or all square.

**What they sell, in big words.** For a menu or a list when there aren't four good photos. Three to five things, no boxes.
```html
<section class="section flip sheet" id="menu">
  <div class="wrap">
    <h2 data-rise>Sourdough.<br>Cinnamon buns.<br>Chocolate cakes.</h2>
    <p class="lead" data-rise>One line from facts.txt, or leave this out.</p>
  </div>
</section>
```

**A picture beside a point**: `rows` and `row`. The sides swap by themselves. Add `bare` to `row-photo` for a cut-out with no frame.

**Steps that light up**: `ol.steps`, or `ol.steps.across` for exactly three side by side.

**The question, answered on the page**: `section answer`. The button says what they'll find out ("Check the fit"), and `data-answer` names the block that appears. If the first screen already gives the answer away, leave the button out and show the answer, like the place template does.

**The price, as big as it gets.** On their color, with the facts beside it. Use it whenever there's a price, because a small number in a gray box looks like nobody cared.
```html
<section class="section money brand-color sheet" id="price">
  <div class="wrap">
    <div data-rise>
      <p class="lead">A visit is</p>
      <p class="price giant">$120</p>
      <p class="lead">What they get for that, in one line.</p>
    </div>
    <dl class="facts" data-rise>
      <div><dt>Hours</dt><dd>Monday to Saturday, 8 to 6</dd></div>
      <div><dt>Phone</dt><dd><a href="tel:+15550142">555-0142</a></dd></div>
    </dl>
  </div>
</section>
```
Don't know what the price covers? Leave that line out. Never guess it. If the page already opens on a pattern and the price is on the color screen, don't say it twice.

**Facts**: `dl.facts`, big enough to read across the room. Two to four of them, said the way people talk: "Experience, nine years" and not "Years, 9".

**Big numbers**: `dl.numbers`. Only real ones. Skip it if there aren't at least two.

**Two to four things side by side**: `cards` and `card`. With photos, or words only when they have one job's photos and three services:
```html
<div class="cards">
  <div class="card"><div class="card-text"><h3>Leaky taps</h3><p>One line, from facts.txt.</p></div></div>
  <div class="card"><div class="card-text"><h3>Clogged drains</h3><p>One line, from facts.txt.</p></div></div>
</div>
```

**A customer's words**
```html
<section class="section quote"><div class="wrap"><figure data-rise>
  <blockquote>“Word for word.”</blockquote>
  <figcaption>First name, what they bought</figcaption>
</figure></div></section>
```

**Hours, address, phone**: `section visit`. **Questions**: `section faq`.

## Changing the surface

Add one class to a section:

- `flip`: dark pages turn light, light pages turn dark. Use it once or twice to break up the page.
- `flip sheet`: the same, with rounded corners that slide up over the section before it.
- `brand-color`: the whole section in the accent color. Save it for what counts, like the price and the ending, and never use it twice in a row. After a pattern that fills the screen with that color, use `flip` for the next section.
- `on-photo`: white words for photos and films.

The top bar changes color by itself, and that includes the moment a pattern fills the screen.

## Ending

`closing`: the opening line, answered, with the same button. **Never leave it plain.** Put a photo behind it with `on-photo`, an `img` and a `shade`. The opening photo again is perfect, because it feels like coming back. No photos? Use `closing brand-color`, or `closing flip` if the section before it is already that color.

## Small movement

Add `data-rise` to a heading or a block and it rises in as it arrives. Don't put it on everything. Photos in rows drift by themselves.
