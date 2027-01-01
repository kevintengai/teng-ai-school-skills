// Paste into the page (a browser tool that runs JavaScript, or the console). Run it once at phone size and once at computer size.
(() => {
  const found = [];
  const name = e => `${e.tagName.toLowerCase()} “${(e.innerText || e.getAttribute('aria-label') || e.alt || e.className || '').toString().trim().replace(/\s+/g, ' ').slice(0, 40)}”`;
  const seen = e => { if (e.closest('details:not([open]) > :not(summary)')) return false; const s = getComputedStyle(e); return s.display !== 'none' && s.visibility !== 'hidden' && e.getClientRects().length > 0; };
  if (document.documentElement.scrollWidth > innerWidth + 1) {
    const wide = [...document.querySelectorAll('main *')].filter(e => seen(e) && e.getBoundingClientRect().right > innerWidth + 1 && !e.closest('.reel, .stage'));
    found.push(`The page scrolls sideways. Look at: ${wide.slice(0, 4).map(name).join(', ') || 'the sections'}`);
  }
  for (const img of document.images) if (img.complete && !img.naturalWidth) found.push(`A picture didn't load: ${img.getAttribute('src')}`);
  for (const e of document.querySelectorAll('h1, h2, h3, .giant, .line, .button, .price')) if (seen(e) && e.scrollWidth > e.clientWidth + 3 && getComputedStyle(e).display !== 'inline') found.push(`Cut off or too wide: ${name(e)}`);
  for (const e of document.querySelectorAll('h1, h2, h3, .giant, .line, .button')) {
    if (!seen(e)) continue;
    const texts = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
    for (let text; (text = texts.nextNode());) for (const word of text.data.matchAll(/[^\s\-–—/]+/g)) {
      const range = document.createRange();
      range.setStart(text, word.index); range.setEnd(text, word.index + word[0].length);
      const rows = new Set([...range.getClientRects()].filter(box => box.width > 1).map(box => Math.round(box.top)));
      if (rows.size > 1) found.push(`The word “${word[0]}” breaks in the middle, in ${name(e)}. Make that line smaller at this size in the brand block, like @media (max-width: 734px) { .hero-type h1 { font-size: 12vw } }`);
    }
  }
  for (const e of document.querySelectorAll('a.button, button, summary, .bar a, .footer a')) { const h = e.getBoundingClientRect().height; if (seen(e) && h && h < (e.closest('.footer') ? 20 : 40)) found.push(`Hard to tap (${Math.round(h)}px tall): ${name(e)}`); }
  const menu = document.querySelector('.menu');
  if (menu && seen(menu)) {
    const was = menu.open;
    menu.open = true;
    const links = [...menu.querySelectorAll('nav a')];
    if (!links.length) found.push('The phone menu is empty.');
    for (const a of links) {
      const b = a.getBoundingClientRect();
      if (b.top > innerHeight) continue;
      const hit = document.elementFromPoint(b.left + Math.min(b.width, innerWidth - b.left) / 2, b.top + b.height / 2);
      if (b.right > innerWidth + 1 || b.height < 40 || !a.contains(hit)) found.push(`Can't be tapped in the phone menu: ${name(a)}`);
    }
    menu.open = was;
  }
  if (document.body.innerText.includes('[[')) found.push('There are blanks left on the page.');
  const font = getComputedStyle(document.querySelector('h1, h2')).fontFamily.split(',')[0].replace(/["']/g, '');
  if (![...document.fonts].some(f => f.family.replace(/["']/g, '') === font && f.status === 'loaded')) found.push(`The headline font (${font}) didn't load. Check the fonts link.`);
  return { size: `${innerWidth} x ${innerHeight}`, screensTall: +(document.documentElement.scrollHeight / innerHeight).toFixed(1), problems: found.length ? found : 'none' };
})();
