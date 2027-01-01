/* Scroll motion. One loop drives every scene and rests when nothing moves. No libraries needed.
   The words, photos and settings live in index.html. You shouldn't need to change this file. */
(() => {
  'use strict';
  const root = document.documentElement;
  const all = (selector, el = document) => [...el.querySelectorAll(selector)];
  const clamp = (v, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, v));
  const span = (v, from, to) => (to <= from ? (v >= to ? 1 : 0) : clamp((v - from) / (to - from)));
  const smooth = t => t * t * (3 - 2 * t);
  const numbers = text => (text || '').trim().split(/[\s,]+/).filter(Boolean).map(Number);
  const still = matchMedia('(prefers-reduced-motion: reduce)');

  /* ---------- Things that work with or without motion ---------- */

  // A button with data-answer="some-id" shows that answer right there on the page.
  for (const button of all('[data-answer]')) {
    const answer = document.getElementById(button.dataset.answer);
    if (!answer) continue;
    answer.hidden = true;
    answer.tabIndex = -1;
    button.setAttribute('aria-expanded', 'false');
    button.setAttribute('aria-controls', answer.id);
    button.addEventListener('click', event => {
      event.preventDefault();
      answer.hidden = false;
      for (const other of all(`[data-answer="${answer.id}"]`)) {
        other.setAttribute('aria-expanded', 'true');
        if (other.closest('.reply')) other.hidden = true;
      }
      answer.focus({ preventScroll: true });
      (answer.closest('.section') || answer).scrollIntoView({ behavior: still.matches ? 'auto' : 'smooth', block: 'start' });
    });
  }

  // Giant words always fit: they shrink on narrow screens, and fill upright ones.
  const giants = all('.giant');
  function fitGiants() {
    const upright = innerWidth < innerHeight * 0.8;
    for (const words of giants) {
      words.style.fontSize = '';
      let size = parseFloat(getComputedStyle(words).fontSize);
      const inline = Object.assign(document.createElement('span'), { style: 'display:inline-block' });
      inline.append(...words.childNodes);
      words.append(inline);
      // Some fonts get wider as they get smaller, so measure again after each change.
      for (let turn = 0; turn < 3; turn++) {
        const ratio = words.clientWidth / Math.max(1, inline.offsetWidth);
        if (ratio >= 1 && (turn || !upright)) break;
        size *= Math.min(ratio, 1.6) * 0.995;
        words.style.fontSize = `${size.toFixed(1)}px`;
      }
      words.append(...inline.childNodes);
      inline.remove();
    }
  }
  if (giants.length) {
    fitGiants();
    addEventListener('resize', fitGiants);
    document.fonts?.ready.then(fitGiants);
  }

  // The phone menu closes after a tap, on Escape, or when somebody taps outside it.
  for (const menu of all('.menu')) {
    menu.addEventListener('click', event => { if (event.target.closest('nav a')) menu.open = false; });
    menu.addEventListener('keydown', event => {
      if (event.key !== 'Escape') return;
      menu.open = false;
      menu.querySelector('summary').focus();
    });
  }

  // The top bar takes the colors of whatever section is underneath it.
  const bar = document.querySelector('.bar');
  const tones = ['flip', 'brand-color', 'on-photo'];
  const sections = all('main > *, body > footer');
  function dressBar() {
    if (!bar) return;
    bar.toggleAttribute('data-top', scrollY <= 24);
    const at = bar.offsetHeight / 2;
    const under = sections.filter(el => { const box = el.getBoundingClientRect(); return box.top <= at && box.bottom > at; }).pop();
    const wears = tone => under && (under.classList.contains(tone) || (tone === 'brand-color' && under.hasAttribute('data-filled')));
    for (const tone of tones) bar.classList.toggle(tone, Boolean(wears(tone)));
  }
  dressBar();
  addEventListener('scroll', dressBar, { passive: true });
  addEventListener('resize', dressBar);

  // If somebody changes their motion setting, start over in the right mode.
  still.addEventListener?.('change', () => location.reload());
  if (!root.classList.contains('live')) return;

  /* ---------- The loop ---------- */

  const scenes = new Set();
  let pending = 0;
  let previous = 0;
  const wake = () => { if (!pending) pending = requestAnimationFrame(tick); };

  function tick(now) {
    pending = 0;
    const elapsed = clamp((now - previous) / 1000, 0.001, 0.05);
    previous = now;
    let busy = false;
    for (const scene of scenes) {
      if (!scene.visible) continue;
      const box = scene.el.getBoundingClientRect();
      const target = scene.measure(box, innerHeight);
      const before = scene.value;
      scene.value = scene.started ? before + (target - before) * (1 - Math.exp(-elapsed / 0.1)) : target;
      if (Math.abs(target - scene.value) < 0.0004) scene.value = target; else busy = true;
      if (!scene.started || scene.value !== before || scene.dirty) scene.update(scene.value);
      scene.started = true;
      scene.dirty = false;
    }
    if (busy) wake();
  }

  /** While the stage is held: 0 when it arrives, 1 when it lets go. */
  const held = (box, view) => clamp(-box.top / Math.max(1, box.height - view));
  /** While something crosses the screen: 0 as it enters at the bottom, 1 as it leaves at the top. */
  const passing = (box, view) => clamp((view - box.top) / (view + box.height));

  function addScene(el, measure, update, onVisible) {
    const scene = { el, measure, update, value: 0, started: false, visible: false, dirty: false };
    scenes.add(scene);
    new IntersectionObserver(([entry]) => {
      scene.visible = entry.isIntersecting;
      if (!entry.isIntersecting) scene.started = false; // jump straight there after a fast scroll
      onVisible?.(entry.isIntersecting);
      wake();
    }, { rootMargin: '25% 0px' }).observe(el);
    return scene;
  }
  addEventListener('scroll', wake, { passive: true });
  addEventListener('resize', () => { for (const scene of scenes) scene.dirty = true; wake(); });

  /* ---------- Pictures on a canvas ---------- */

  const focusOf = el => numbers(getComputedStyle(el).getPropertyValue('--focus').replace(/%/g, '')).map(n => n / 100);

  function makeCanvas(box) {
    const canvas = document.createElement('canvas');
    canvas.setAttribute('aria-hidden', 'true');
    box.append(canvas);
    return canvas;
  }

  /** Works out where a w x h picture goes to cover (or fit inside) the canvas. */
  function place(canvas, w, h, focus, fits) {
    const cw = canvas.clientWidth, ch = canvas.clientHeight;
    const scale = fits ? Math.min(cw / w, ch / h) : Math.max(cw / w, ch / h);
    const sharp = Math.min(devicePixelRatio || 1, 2, Math.max(1, 1 / scale));
    const pw = Math.round(cw * sharp), ph = Math.round(ch * sharp);
    if (canvas.width !== pw || canvas.height !== ph) { canvas.width = pw; canvas.height = ph; }
    const dw = w * scale * sharp, dh = h * scale * sharp;
    const [fx = 0.5, fy = 0.5] = focus;
    return [(pw - dw) * fx, (ph - dh) * fy, dw, dh];
  }

  /** Plays numbered pictures (001.webp, 002.webp...) as the scroll moves. */
  function createFilm(box, scene) {
    const upright = matchMedia('(max-width: 760px), (max-aspect-ratio: 4/5)').matches;
    const small = upright && box.dataset.filmSmall;
    const folder = (small ? box.dataset.filmSmall : box.dataset.film).replace(/\/$/, '');
    const count = Number((small && box.dataset.framesSmall) || box.dataset.frames);
    const type = box.dataset.type || 'webp';
    const canvas = makeCanvas(box);
    const context = canvas.getContext('2d');
    const focus = focusOf(box);
    const fits = box.classList.contains('fits');
    const pictures = new Map();
    const sharp = new Map();
    const working = new Set();
    let wanted = 0, shown = -1, heading = 1, keep = 16, begun = false;

    const closest = map => {
      let best = -1;
      for (const i of map.keys()) if (best < 0 || Math.abs(i - wanted) < Math.abs(best - wanted)) best = i;
      return best;
    };
    function paint(force) {
      const ready = window.createImageBitmap ? sharp : pictures;
      const i = closest(ready);
      if (i < 0 || (i === shown && !force) || !canvas.clientWidth) return;
      const picture = ready.get(i);
      const w = picture.naturalWidth || picture.width, h = picture.naturalHeight || picture.height;
      const at = place(canvas, w, h, focus, fits);
      context.clearRect(0, 0, canvas.width, canvas.height);
      context.drawImage(picture, ...at);
      shown = i;
      box.setAttribute('data-ready', '');
    }
    function prepare() {
      if (!window.createImageBitmap) return;
      const near = [closest(pictures), ...[0, 1, 2, -1, 3, 4, 5].map(step => wanted + step * heading)];
      for (const i of near) {
        if (working.size >= 4) break;
        if (!pictures.has(i) || sharp.has(i) || working.has(i)) continue;
        working.add(i);
        createImageBitmap(pictures.get(i)).then(bitmap => {
          sharp.set(i, bitmap);
          keep = clamp(Math.floor(24e7 / (bitmap.width * bitmap.height * 4)), 8, 24);
          while (sharp.size > keep) {
            let far = i;
            for (const j of sharp.keys()) if (Math.abs(j - wanted) > Math.abs(far - wanted)) far = j;
            sharp.get(far).close?.();
            sharp.delete(far);
            if (far === i) break;
          }
          paint();
        }).catch(() => {}).finally(() => { working.delete(i); if (shown !== wanted) prepare(); });
      }
    }
    function load() {
      if (begun) return;
      begun = true;
      // Every 16th picture first, then the gaps, so scrolling works long before the film has finished loading.
      const order = [];
      for (const step of [16, 8, 4, 2, 1]) for (let i = 0; i < count; i += step) if (!order.includes(i)) order.push(i);
      if (!order.includes(count - 1)) order.splice(1, 0, count - 1);
      let next = 0;
      const more = () => {
        if (next >= order.length) return;
        const i = order[next++];
        const picture = new Image();
        picture.decoding = 'async';
        picture.onload = () => {
          pictures.set(i, picture);
          if (Math.abs(i - wanted) <= 16) { prepare(); paint(); }
          more();
        };
        picture.onerror = more;
        picture.src = `${folder}/${String(i + 1).padStart(3, '0')}.${type}`;
      };
      for (let lane = 0; lane < 6; lane++) more();
    }
    // Let the first view finish before fetching the film.
    const whenQuiet = () => (window.requestIdleCallback ? requestIdleCallback(load, { timeout: 1200 }) : setTimeout(load, 200));
    new IntersectionObserver(([entry], watcher) => {
      if (!entry.isIntersecting) return;
      watcher.disconnect();
      if (document.readyState === 'complete') whenQuiet(); else addEventListener('load', whenQuiet, { once: true });
    }, { rootMargin: '150% 0px' }).observe(scene);

    const [from = 0, to = 0.9] = numbers(box.dataset.play);
    return {
      update(p, force) {
        const i = Math.round(span(p, from, to) * (count - 1));
        if (i !== wanted) heading = i > wanted ? 1 : -1;
        wanted = i;
        prepare();
        paint(force);
      },
      rest() { for (const [i, bitmap] of sharp) if (i !== shown) { bitmap.close?.(); sharp.delete(i); } },
    };
  }

  /** One photo breaks apart into the next, with the brand color glowing along the edge. */
  function createDissolve(box) {
    const [before, after] = all('img', box);
    const canvas = makeCanvas(box);
    const context = canvas.getContext('2d');
    const MW = 160, MH = 90;
    const [mask, edge] = [0, 1].map(() => Object.assign(document.createElement('canvas'), { width: MW, height: MH }));
    const layer = document.createElement('canvas');
    const focus = focusOf(box);
    const probe = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
    probe.fillStyle = getComputedStyle(box).getPropertyValue('--accent').trim() || '#fff';
    probe.fillRect(0, 0, 1, 1);
    const [r, g, b] = probe.getImageData(0, 0, 1, 1).data;

    // When each point changes: a sweep from right to left, broken up by soft noise.
    let seed = 7;
    const random = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    const grid = Array.from({ length: 24 * 16 }, random);
    const soft = (x, y) => {
      const ix = Math.floor(x), iy = Math.floor(y), fx = smooth(x - ix), fy = smooth(y - iy);
      const at = (a, c) => grid[(c % 16) * 24 + (a % 24)];
      return (at(ix, iy) * (1 - fx) + at(ix + 1, iy) * fx) * (1 - fy) + (at(ix, iy + 1) * (1 - fx) + at(ix + 1, iy + 1) * fx) * fy;
    };
    const when = new Float32Array(MW * MH);
    for (let y = 0; y < MH; y++) for (let x = 0; x < MW; x++) {
      const noise = soft(x / 20, y / 16) * 0.6 + soft(x / 6 + 5, y / 6 + 3) * 0.33 + random() * 0.07;
      when[y * MW + x] = (1 - x / MW) * 0.66 + noise * 0.34;
    }
    const dust = Array.from({ length: 520 }, () => { const x = random(), y = random(); return { x, y, t: when[Math.floor(y * MH) * MW + Math.floor(x * MW)], s: 1 + random() * 1.8, lift: random() }; });
    const [maskInk, edgeInk] = [mask, edge].map(c => c.getContext('2d'));
    const maskPixels = maskInk.createImageData(MW, MH), edgePixels = edgeInk.createImageData(MW, MH);
    let loaded = false;
    Promise.all([before, after].map(img => { img.loading = 'eager'; return img.decode(); })).then(() => { loaded = true; box.dispatchEvent(new Event('loaded')); }).catch(() => {});

    return function draw(p) {
      if (!loaded || !canvas.clientWidth) return;
      const put = (ink, img) => { const at = place(canvas, img.naturalWidth, img.naturalHeight, focus, false); ink.drawImage(img, ...at); };
      put({ drawImage() {} }, before); // sets the canvas size
      context.globalCompositeOperation = 'source-over';
      put(context, p >= 1 ? after : before);
      box.setAttribute('data-ready', '');
      if (p <= 0 || p >= 1) return;
      const line = p * 1.24 - 0.12;
      for (let i = 0; i < when.length; i++) {
        const d = line - when[i];
        maskPixels.data[i * 4 + 3] = smooth(span(d, -0.012, 0.03)) * 255;
        const glow = smooth(span(d, -0.022, 0.002)) * (1 - smooth(span(d, 0.002, 0.04)));
        edgePixels.data.set([r, g, b, glow * 150], i * 4);
      }
      maskInk.putImageData(maskPixels, 0, 0);
      edgeInk.putImageData(edgePixels, 0, 0);
      layer.width = canvas.width; layer.height = canvas.height;
      const ink = layer.getContext('2d');
      ink.imageSmoothingQuality = 'high';
      ink.drawImage(mask, 0, 0, layer.width, layer.height);
      ink.globalCompositeOperation = 'source-in';
      put(ink, after);
      context.drawImage(layer, 0, 0);
      context.globalCompositeOperation = 'lighter';
      context.imageSmoothingQuality = 'high';
      context.drawImage(edge, 0, 0, canvas.width, canvas.height);
      context.globalCompositeOperation = 'source-over';
      const unit = canvas.width / canvas.clientWidth;
      context.fillStyle = '#fff';
      for (const speck of dust) {
        const d = line - speck.t;
        const alpha = span(d, -0.05, 0) * (1 - span(d, 0.02, 0.13));
        if (alpha <= 0) continue;
        context.globalAlpha = alpha * 0.8;
        const drift = span(d, -0.06, 0.16);
        context.fillRect((speck.x + drift * 0.012) * canvas.width, (speck.y - drift * (0.02 + speck.lift * 0.05)) * canvas.height, speck.s * unit, speck.s * unit);
      }
      context.globalAlpha = 1;
    };
  }

  /* ---------- Scenes ---------- */

  for (const el of all('.scene[data-scene="pin"]')) {
    const stage = el.querySelector('.stage');
    const lines = all('[data-show]', el).map(line => ({ line, times: numbers(line.dataset.show) }));
    const film = el.querySelector('[data-film]');
    const pair = el.querySelector('[data-dissolve]');
    const track = el.querySelector('.reel-track');
    const cue = el.querySelector('.cue');
    const fills = el.matches('.patterned:not(.calm)');
    const player = film && createFilm(film, el);
    const melt = pair && createDissolve(pair);
    const [meltFrom = 0.16, meltTo = 0.74] = numbers(pair?.dataset.dissolve);
    let travel = 0;
    if (track) {
      const measure = () => {
        travel = Math.max(0, track.scrollWidth - stage.clientWidth);
        el.style.setProperty('--length', String(100 + (travel / innerHeight) * 105));
      };
      measure();
      addEventListener('resize', measure);
      addEventListener('load', measure);
    }
    const scene = addScene(el, held, p => {
      el.style.setProperty('--p', p.toFixed(4));
      if (el.classList.contains('grow')) el.querySelector('.media').style.setProperty('--p', smooth(span(p, 0.04, 0.62)).toFixed(4));
      for (const { line, times: [a = 0, b = 0, c = 2, d = 2] } of lines) {
        const arriving = smooth(span(p, a, b)), leaving = smooth(span(p, c, d));
        const amount = arriving * (1 - leaving);
        line.style.opacity = amount.toFixed(3);
        line.style.transform = `translate3d(0, ${((1 - arriving) * 42 - leaving * 42).toFixed(1)}px, 0)`;
        line.style.pointerEvents = amount < 0.5 ? 'none' : '';
      }
      if (cue) cue.style.opacity = (1 - span(p, 0, 0.04)).toFixed(3);
      if (fills && el.hasAttribute('data-filled') !== p > 0.5) { el.toggleAttribute('data-filled', p > 0.5); dressBar(); }
      if (track) track.style.transform = `translate3d(${(-travel * span(p, 0.05, 0.95)).toFixed(1)}px, 0, 0)`;
      player?.update(p, scene?.dirty);
      melt?.(span(p, meltFrom, meltTo));
    }, visible => { if (!visible) player?.rest(); });
    pair?.addEventListener('loaded', () => { scene.dirty = true; wake(); });
    // Keyboard visitors: bring a hidden button on stage when they reach it.
    el.addEventListener('focusin', event => {
      const line = event.target.closest('[data-show]');
      if (!line || Number(line.style.opacity) > 0.6) return;
      const [, b = 0, c = 1] = numbers(line.dataset.show);
      scrollTo({ top: el.getBoundingClientRect().top + scrollY + (el.offsetHeight - innerHeight) * Math.min(1, (b + Math.min(c, 1)) / 2), behavior: 'instant' });
    });
  }

  // Pictures drift a little as they pass. The photo on the last screen settles into place, so nobody's head gets cropped.
  for (const picture of all('.row-photo img, .closing > img, [data-drift]')) {
    const free = picture.matches('.row-photo.bare img, [data-drift]');
    const amount = picture.dataset.drift ? Number(picture.dataset.drift) : free ? 70 : 9;
    const settles = !free && picture.parentElement.matches('.closing');
    addScene(picture.parentElement, passing, p => {
      picture.style.transform = `translate3d(0, ${(settles ? Math.min(0, p - 0.5) * amount : (0.5 - p) * amount).toFixed(2)}${free ? 'px' : '%'}, 0)`;
    });
  }

  // Steps light up one at a time as they reach the middle of the screen.
  for (const list of all('.steps')) {
    const steps = all(':scope > li', list);
    list.setAttribute('data-live', '');
    addScene(list, (box, view) => clamp((view * 0.74 - box.top) / Math.max(1, Math.min(box.height, view * 0.62))), p => {
      list.style.setProperty('--travelled', p.toFixed(4));
      steps.forEach((step, i) => step.toggleAttribute('data-lit', p >= (i / Math.max(1, steps.length - 1)) * 0.92 && p > 0.02));
    });
  }

  // A paragraph lights up word by word.
  for (const text of all('.say p')) {
    const words = [];
    for (const node of [...text.childNodes]) {
      if (node.nodeType !== Node.TEXT_NODE) continue;
      node.replaceWith(...node.textContent.split(/(\s+)/).map(part => {
        if (!part.trim()) return document.createTextNode(part);
        const word = Object.assign(document.createElement('span'), { textContent: part });
        words.push(word);
        return word;
      }));
    }
    addScene(text, (box, view) => clamp((view * 0.86 - box.top) / Math.max(1, box.height + view * 0.34)), p => {
      words.forEach((word, i) => word.style.setProperty('--on', smooth(span(p * (words.length + 4), i, i + 4)).toFixed(3)));
    });
  }

  // Headings and text rise in as they arrive. Nothing already on screen is ever hidden.
  const riser = new IntersectionObserver(entries => {
    for (const { isIntersecting, target } of entries) {
      if (!isIntersecting) continue;
      target.classList.add('has-risen');
      riser.unobserve(target);
    }
  }, { rootMargin: '0px 0px -9% 0px' });
  for (const el of all('[data-rise]')) {
    if (el.getBoundingClientRect().top < innerHeight) continue;
    el.classList.add('will-rise');
    riser.observe(el);
  }
  wake();
})();
