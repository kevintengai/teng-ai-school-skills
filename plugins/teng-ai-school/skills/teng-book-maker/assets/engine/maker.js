/* TENG AI SCHOOL book maker.
   Turns a folder of plain text chapters and photos into an Amazon paperback, its cover and a Kindle book.
   It runs inside a hidden Chrome or Edge window. Claude uses it and never rewrites it. */
(async () => {
'use strict';
const ask = new URLSearchParams(location.search), mode = ask.get('mode') || 'pages', base = (ask.get('book') || '').replace(/\/?$/, '/');
const IN = 96, root = document.body, problems = [], look = [], pages = [];
const make = html => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild; };
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const address = name => base + name.replace(/\\/g, '/').split('/').map(encodeURIComponent).join('/');
const open = (img, src) => new Promise((ok, no) => { img.onload = ok; img.onerror = no; img.src = src; }); // decode() runs out of time in a hidden window
const once = (list, line) => { if (!list.includes(line)) list.push(line); };

function read(name) {
  try { const x = new XMLHttpRequest(); x.open('GET', address(name), false); x.overrideMimeType('text/plain; charset=utf-8'); x.send(); return (x.responseText || '').replace(/^\uFEFF/, '').replace(/\r/g, '') || null; } catch { return null; }
}

/* ---------- the settings in book.txt ---------- */
const S = { title: '', subtitle: '', author: '', look: 'poster', ink: 'black and white', paper: 'white', size: '6 x 9', year: String(new Date().getFullYear()) };
const files = [];
{
  let list = false;
  for (const raw of (read('book.txt') || '').split('\n')) {
    const line = raw.trim();
    if (!line || line.startsWith('//')) continue;
    if (/^chapters\s*:?$/i.test(line)) { list = true; continue; }
    if (list) { files.push(line); continue; }
    const m = line.match(/^([A-Za-z ]+?)\s*:\s*(.*)$/);
    if (m && m[2]) S[m[1].toLowerCase()] = m[2].trim();
  }
  if (!S.title) problems.push('book.txt is missing, or it has no TITLE.');
}
if (ask.get('look')) S.look = ask.get('look');
const LOOK = /field/i.test(S.look) ? 'field' : /kitchen/i.test(S.look) ? 'kitchen' : 'poster';
const COLOR = /colou?r/i.test(S.ink), CREAM = /cream/i.test(S.paper) && !COLOR;
const [TW, TH] = (S.size.match(/[\d.]+/g) || [6, 9]).map(Number), BLEED = 0.125;
const LABELS = {
  poster: { need: 'What you need', watch: 'What goes wrong', check: 'How you know it worked', try: 'Try it now', tip: 'One more thing', story: 'True story', note: 'Good to know' },
  field: { need: 'What you need', watch: 'What goes wrong', check: 'How you know it worked', try: 'Try it now', tip: 'Field note', story: 'True story', note: 'Good to know' },
  kitchen: { need: 'You’ll need', watch: 'Uh oh', check: 'It worked if', try: 'Your turn', tip: 'Psst', story: 'True story', note: 'Good to know' },
}[LOOK];
const FONTS = {
  poster: ['Archivo+Black', 'Barlow:ital,wght@0,400;0,600;0,700;1,400', 'Barlow+Condensed:wght@600;700'],
  field: ['DM+Serif+Display', 'Spectral:ital,wght@0,400;0,600;0,700;1,400', 'Barlow+Condensed:wght@600;700', 'Archivo+Black'],
  kitchen: ['Paytone+One', 'Zilla+Slab:ital,wght@0,400;0,600;0,700;1,400', 'Patrick+Hand'],
}[LOOK];

/* ---------- plain text to pieces ---------- */
const smart = s => s
  .replace(/\.\.\./g, '…').replace(/(\d)\s?x\s?(\d)/g, '$1 × $2').replace(/\s+--\s+/g, ', ')
  .replace(/(^|[\s(\[{>*_“‘])"/g, '$1“').replace(/"/g, '”')
  .replace(/(^|[\s(\[{>*_“])'(?=(?:\d0s|em\b|til\b|cause\b|bout\b))/gi, '$1’').replace(/(^|[\s(\[{>*_“])'/g, '$1‘').replace(/'/g, '’');
function inline(text, kindle) {
  return esc(smart(text)).replace(/&quot;/g, '”')
    .replace(/\[([^\]]+)\]\((https?:[^)\s]+)\)/g, (_, words, url) => kindle ? `<a href="${url}">${words}</a>` : words === url ? url.replace(/^https?:\/\/(www\.)?/, '') : `${words} (${url.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '')})`)
    .replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/(^|[^*\w])\*([^*\s](?:.*?[^*\s])?)\*(?!\*)/g, '$1<i>$2</i>');
}
const NAMED = '(?:[^()"]|\\([^()]*\\))+?', SHOT = `!\\[([^\\]]*)\\]\\(\\s*(${NAMED})(?:\\s+"([^"]*)")?\\s*\\)`, PIC = new RegExp(SHOT, 'g'), ALONE = new RegExp(`^(?:${SHOT}\\s*)+$`); // names can have spaces and brackets, like "photo (2).jpg"
function pieces(lines) {
  const out = []; let i = 0;
  const blank = () => i >= lines.length || !lines[i].trim();
  while (i < lines.length) {
    const line = lines[i], t = line.trim();
    if (!t) { i++; continue; }
    let m;
    if ((m = t.match(/^:::\s*([a-z]+)(!?)\s*(.*)$/i))) {
      const inside = []; i++;
      while (i < lines.length && lines[i].trim() !== ':::') inside.push(lines[i++]);
      if (i >= lines.length) problems.push(`A box that starts with "${t}" never ends. Add a line with ::: after it.`);
      i++;
      const kind = m[1].toLowerCase();
      out.push({ k: 'box', kind: LABELS[kind] ? kind : 'note', whole: !!m[2], label: m[3] || LABELS[kind] || m[1], kids: pieces(inside) });
    } else if ((m = t.match(/^(#{1,3})\s+(.+)$/))) { out.push({ k: 'h', n: m[1].length, t: m[2] }); i++; }
    else if (t.startsWith('> ')) { const q = []; while (i < lines.length && lines[i].trim().startsWith('>')) q.push(lines[i++].trim().replace(/^>\s?/, '')); out.push({ k: 'promise', t: q.join(' ') }); }
    else if (/^(-{3,}|\*{3,})$/.test(t)) { out.push({ k: 'hr' }); i++; }
    else if (/^\+{3,}$/.test(t)) { out.push({ k: 'break' }); i++; }
    else if (ALONE.test(t)) { out.push({ k: 'fig', pics: [...t.matchAll(PIC)].map(p => ({ cap: p[1], src: p[2].trim(), opt: (p[3] || '').toLowerCase() })) }); i++; }
    else if (t.startsWith('|')) {
      const rows = [];
      while (i < lines.length && lines[i].trim().startsWith('|')) { const r = lines[i++].trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim()); if (!r.every(c => /^:?-+:?$/.test(c))) rows.push(r); }
      out.push({ k: 'table', rows });
    } else if (/^(\d{1,2}[.)]|[-*•])\s+/.test(t)) {
      const ordered = /^\d/.test(t), from = ordered ? Math.max(1, parseInt(t, 10)) : 1, items = [], mark = ordered ? /^\d{1,2}[.)]\s+/ : /^[-*•]\s+/; // a list goes on from the number that's typed, so a picture between steps doesn't start it over
      while (i < lines.length) {
        const s = lines[i].trim();
        if (mark.test(s) && !/^\s{3,}/.test(lines[i])) { items.push([s.replace(mark, '')]); i++; }
        else if (!s) { if (/^\s{2,}\S/.test(lines[i + 1] || '') || mark.test((lines[i + 1] || '').trim())) { if (/^\s{2,}\S/.test(lines[i + 1] || '') && items.length) items[items.length - 1].push(''); i++; } else break; }
        else if (/^\s{2,}/.test(lines[i]) && items.length) { items[items.length - 1].push(s); i++; }
        else break;
      }
      out.push({ k: ordered ? 'ol' : 'ul', from, items: items.map(pieces) });
    } else { const p = []; while (!blank() && !/^\s*(#{1,3}\s|:::|>\s|\||!\[|(\d{1,2}[.)]|[-*•])\s+)/.test(p.length ? lines[i] : 'x')) p.push(lines[i++].trim()); if (!p.length) p.push(lines[i++].trim()); out.push({ k: 'p', t: p.join(' ') }); }
  }
  return out;
}
const chapters = [];
for (const file of files) {
  const text = read('chapters/' + file);
  if (!text) { problems.push(`chapters/${file} is in book.txt, but I can't find it or it's empty.`); continue; }
  const list = pieces(text.split('\n')), first = list[0];
  const c = { file, text, plain: /^(00|99|intro|start)/i.test(file), title: first && first.k === 'h' && first.n === 1 ? list.shift().t : file.replace(/^\d+-|\.md$/g, '').replace(/-/g, ' ') };
  if (!(first && first.k === 'h' && first.n === 1)) problems.push(`chapters/${file} has to start with its title, like "# Clean out the fridge".`);
  if (list[0] && list[0].k === 'promise') c.promise = list.shift().t;
  const at = list.findIndex(b => b.k === 'fig' && b.pics[0].opt === 'opener');
  if (at > -1) c.opener = list.splice(at, 1)[0].pics[0];
  c.list = list; chapters.push(c);
}
let skipped = '';
{
  const real = chapters.filter(c => !c.plain), given = real.map(c => Number((c.file.match(/^\d+/) || [0])[0])), ok = given.every((x, i) => x > 0 && x < 100 && (!i || x > given[i - 1]));
  chapters.forEach(c => c.n = 0); real.forEach((c, i) => c.n = ok ? given[i] : i + 1);
  const gone = ok && given.length ? Array.from({ length: given[given.length - 1] }, (_, i) => i + 1).filter(x => !given.includes(x)) : []; if (gone.length) skipped = gone.length > 1 ? `Chapters ${gone.slice(0, -1).join(', ')} and ${gone[gone.length - 1]} aren't written yet, so the numbers skip.` : `Chapter ${gone[0]} isn't written yet, so the numbers skip.`;
}
const NUMBER = ['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen', 'Seventeen', 'Eighteen', 'Nineteen', 'Twenty'];

/* ---------- photos, drawings and patterns ---------- */
const pics = {};
async function picture(src) {
  if (pics[src]) return pics[src];
  const p = pics[src] = { src };
  if (/\.svg$/i.test(src)) {
    const text = read(src);
    if (!text || !/<svg/i.test(text)) p.missing = true;
    else { p.svg = text.slice(text.search(/<svg/i)); const box = (p.svg.match(/viewBox="([^"]+)"/i) || [])[1]; const v = box ? box.trim().split(/[\s,]+/).map(Number) : [0, 0, 4, 3]; p.w = v[2]; p.h = v[3]; if (!box) once(problems, `${src} needs a viewBox.`); }
  } else {
    const img = new Image();
    try { await open(img, address(src)); p.img = img; p.w = img.naturalWidth; p.h = img.naturalHeight; } catch { p.missing = true; }
  }
  if (p.missing) once(problems, `I can't open ${src}. Check the name, and that it's a JPG or PNG. iPhone HEIC photos have to be saved as JPG first.`);
  return p;
}
const wobble = seed => { let x = seed * 9301 + 49297; return () => (x = (x * 9301 + 49297) % 233280) / 233280; };
function pattern(kind, w, h, line, fill, seed = 3, mid = .62) {
  const r = wobble(seed), put = [], wide = Math.max(w, h);
  if (kind === 'waves') for (let y = -30, k = 0; y < h + 60; y += wide * .045, k++) { const a = wide * (.010 + .008 * r()), step = wide * (.16 + .05 * r()); let d = `M${-step * r()} ${y}`; for (let x = -step; x < w + step; x += step) d += `q${step / 4} ${-a} ${step / 2} 0t${step / 2} 0`; put.push(`<path d="${d}" fill="none" stroke="${line}" stroke-width="${wide * .0032}"/>`); }
  else if (kind === 'dots') for (let y = 0, k = 0; y < h + 30; y += wide * .035, k++) for (let x = k % 2 ? wide * .0175 : 0; x < w + 30; x += wide * .035) put.push(`<circle cx="${x}" cy="${y}" r="${wide * .0062}" fill="${line}"/>`);
  else if (kind === 'stripes') for (let x = -h; x < w + h; x += wide * .11) put.push(`<path d="M${x} ${h}L${x + h} 0h${wide * .055}L${x + wide * .055} ${h}Z" fill="${line}"/>`);
  else if (kind === 'rays') for (let a = 0; a < 48; a += 2) { const t = a * Math.PI / 24, u = (a + 1) * Math.PI / 24, R = wide * 1.6, cx = w / 2, cy = h * mid; put.push(`<path d="M${cx} ${cy}L${cx + R * Math.cos(t)} ${cy + R * Math.sin(t)}L${cx + R * Math.cos(u)} ${cy + R * Math.sin(u)}Z" fill="${line}"/>`); }
  else for (const [cx, cy, far] of [[w * (.24 + .15 * r()), h * (.26 + .15 * r()), 33], [w * (.84 - .1 * r()), h * (.82 - .1 * r()), 12]]) { // contours, like a map
    const a = r() * 6, b = r() * 6, c = r() * 6;
    for (let k = far; k > 0; k--) { const R = k * wide * .028; let d = ''; for (let i = 0; i <= 72; i++) { const t = i * Math.PI / 36, q = R * (1 + .16 * Math.sin(2 * t + a) + .10 * Math.sin(3 * t + b + k * .05) + .05 * Math.sin(5 * t + c)); d += (i ? 'L' : 'M') + (cx + q * Math.cos(t)).toFixed(1) + ' ' + (cy + q * Math.sin(t) * .82).toFixed(1); } put.push(`<path d="${d}Z" fill="${k === far ? fill : 'none'}" stroke="${line}" stroke-width="${Math.max(1.05, wide * (k % 5 ? .0017 : .0034)).toFixed(2)}"/>`); }
  }
  return `<svg class="pattern" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" preserveAspectRatio="none"><rect width="${w}" height="${h}" fill="${fill}"/>${put.join('')}</svg>`;
}
const PATTERNS = /^(waves|dots|stripes|rays|contours)$/i, MAP = PATTERNS.test(S.pattern || '') ? S.pattern.toLowerCase() : 'contours';

/* ---------- pieces to printed blocks ---------- */
let figure = 0;
const textWidth = () => (TW - SIDE_IN - SIDE_OUT) * IN, SIDE_IN = TW >= 7 ? .95 : .8, SIDE_OUT = TW >= 7 ? .82 : LOOK === 'field' ? .75 : .64, TOP = .82, BOTTOM = .82;
function pic(p, w, h, crop) {
  const q = pics[p.src];
  if (!q || q.missing) return `<div class="lost" style="width:${w}px;height:${h}px">Photo missing<br>${esc(p.src)}</div>`;
  if (q.svg) return `<div class="drawing" style="width:${w}px;height:${h}px">${crop && LOOK === 'field' ? q.svg.replace(/\spreserveAspectRatio="[^"]*"/i, '').replace(/<svg/i, '<svg preserveAspectRatio="xMidYMid slice"') : q.svg}</div>`;
  return `<img class="photo" data-src="${esc(p.src)}" data-focus="${esc((p.opt.match(/\d+% \d+%/) || [''])[0])}" ${crop ? 'data-crop="1"' : ''} style="width:${w}px;height:${h}px">`;
}
function size(p, maxW) {
  const q = pics[p.src] || {}, ratio = q.h ? q.h / q.w : .66, tall = ratio > 1.05;
  let w = /small/.test(p.opt) ? maxW * .58 : maxW, h = w * ratio; const cap = (/small/.test(p.opt) ? 2.6 : tall ? 4.5 : 3.6) * IN * squeeze;
  if (h > cap) { h = cap; w = h / ratio; }
  return [Math.round(w), Math.round(h)];
}
function build(b, width) {
  if (b.k === 'p' && /_{4,}$/.test(b.t)) return make(`<p class="fill">${b.t.split(/_{4,}/).slice(0, -1).map(x => `<span>${inline(x.trim())}</span><i></i>`).join('')}</p>`); // "Doctor ____" turns into a real line to write on
  if (b.k === 'p') { const e = make(`<p>${inline(b.t)}</p>`); if (/:$/.test(b.t)) e.classList.add('keep'); return e; }
  if (b.k === 'h') return make(`<h${b.n === 3 ? 3 : 2} class="keep"><span>${inline(b.t)}</span></h${b.n === 3 ? 3 : 2}>`);
  if (b.k === 'promise') return make(`<p class="aside">${inline(b.t)}</p>`);
  if (b.k === 'hr') return make('<div class="rest"><i></i><i></i><i></i></div>');
  if (b.k === 'break') return make('<div class="newpage"></div>');
  if (b.k === 'table') {
    const [head, ...rows] = b.rows; let short = head.map((_, i) => Math.max(...b.rows.map(r => (r[i] || '').replace(/\*/g, '').length)) <= 11); if (short.filter(Boolean).length > 3) short = [];
    const cell = (tag, c, i) => `<${tag}${short[i] ? ' class="short"' : ''}>${inline(c)}</${tag}>`;
    return make(`<table><thead><tr>${head.map((c, i) => cell('th', c, i)).join('')}</tr></thead><tbody>${rows.map(r => `<tr>${r.map((c, i) => cell('td', c, i)).join('')}</tr>`).join('')}</tbody></table>`);
  }
  if (b.k === 'fig') {
    const full = b.pics.length > 1 ? 0 : 1, gap = .16 * IN;
    const e = make(`<figure class="${full ? '' : 'pair'}"></figure>`);
    if (full) { const p = b.pics[0], [w, h] = size(p, width); e.append(make(`<div class="frame">${pic(p, w, h)}</div>`)); if (p.cap) e.append(make(`<figcaption class="${w < width * .8 ? 'mid' : ''}" style="max-width:${Math.max(w, width * .8)}px"><b>Fig. ${++figure}</b> <span>${inline(p.cap)}</span></figcaption>`)); }
    else { const each = Math.round((width - gap * (b.pics.length - 1)) / b.pics.length), h = Math.round(Math.min(3 * IN, each * 1.05) * squeeze); for (const p of b.pics) e.append(make(`<div class="half" style="width:${each}px"><div class="frame">${pic(p, each, h, true)}</div>${p.cap ? `<figcaption><b>Fig. ${++figure}</b> <span>${inline(p.cap)}</span></figcaption>` : ''}</div>`)); }
    return e;
  }
  if (b.k === 'ol' || b.k === 'ul') {
    const e = make(`<${b.k} class="${b.k === 'ol' ? 'steps' : 'dots'}"></${b.k}>`);
    b.items.forEach((kids, i) => { const li = make(`<li>${b.k === 'ol' ? `<b class="num"><i>${b.from + i}</i></b>` : '<b class="dot"></b>'}<div class="say"></div></li>`); for (const k of kids) li.lastElementChild.append(build(k, width - (b.k === 'ol' ? 52 : 20))); e.append(li); });
    return e;
  }
  const e = make(`<div class="box ${b.kind}${b.whole ? ' whole' : ''}"><div class="label"><span>${inline(b.label)}</span></div><div class="in"></div></div>`);
  for (const k of b.kids) { const d = build(k, width - 44); if (b.kind === 'need' && k.k === 'ul') { d.className = 'ticks'; if (k.items.length > 4) d.classList.add('two'); } e.lastElementChild.append(d); }
  return e;
}

/* ---------- pages ---------- */
function page(kind = '', body = true) {
  const n = pages.length + 1, side = n % 2 ? 'right' : 'left';
  const el = make(`<section class="page ${side} ${kind}"><div class="trim">${body ? '<div class="head"></div><div class="body"></div><div class="foot"></div>' : ''}</div></section>`);
  root.append(el);
  const p = { el, n, side, kind, trim: el.firstElementChild, body: el.querySelector('.body') };
  pages.push(p); return p;
}
function dress(p, c) { // the title up top, the number at the bottom, and a tab on the edge
  p.el.style.setProperty('--gap', squeeze); p.el.querySelector('.head').textContent = smart(p.side === 'left' ? S.title : c.title);
  p.el.querySelector('.foot').innerHTML = `<span>${p.n}</span>`;
  if (LOOK === 'field' && c.n) { const t = make(`<div class="tab">${c.n}</div>`), count = Math.max(8, chapters.filter(x => x.n).length); t.style.top = `${.9 + (c.n - 1) % count * ((TH - 2) / count)}in`; p.trim.append(t); }
}
const bottom = b => b.lastElementChild ? b.lastElementChild.getBoundingClientRect().bottom : b.getBoundingClientRect().top;
function linesOf(p) {
  const r = document.createRange(); r.selectNodeContents(p); const rows = [];
  for (const q of r.getClientRects()) { if (q.width < .5) continue; const mid = (q.top + q.bottom) / 2, row = rows.find(x => mid > x.top && mid < x.bottom); if (row) { row.top = Math.min(row.top, q.top); row.bottom = Math.max(row.bottom, q.bottom); } else rows.push({ top: q.top, bottom: q.bottom }); }
  return rows.sort((a, b) => a.top - b.top);
}
function breakWords(p, limit) { // split a paragraph between two lines, never leaving one line alone
  const rows = linesOf(p); let keep = rows.filter(r => r.bottom <= limit + 1).length;
  if (rows.length - keep === 1) keep--;
  if (keep < 2 || keep >= rows.length) return null;
  const walk = document.createTreeWalker(p, NodeFilter.SHOW_TEXT), spots = []; let node;
  while ((node = walk.nextNode())) for (let i = 0; i < node.length; i++) spots.push([node, i]);
  const r = document.createRange(), y = ([t, i]) => { r.setStart(t, i); r.setEnd(t, i + 1); const q = r.getClientRects(); return q.length ? (q[q.length - 1].top + q[q.length - 1].bottom) / 2 : -1; };
  let lo = 0, hi = spots.length - 1; const line = rows[keep].top;
  while (lo < hi) { let mid = (lo + hi) >> 1, v = y(spots[mid]), m = mid; while (v < 0 && m > lo) v = y(spots[--m]); if (v > line) hi = mid; else lo = mid + 1; }
  r.setStart(spots[lo][0], spots[lo][1]); r.setEndAfter(p.lastChild);
  const rest = p.cloneNode(false); rest.append(r.extractContents()); rest.classList.add('cont'); return rest;
}
function breakList(list, limit) {
  const items = [...list.children], i = items.findIndex(x => x.getBoundingClientRect().bottom > limit + .5);
  if (i < 0) return null;
  const rest = list.cloneNode(false); rest.classList.add('cont');
  const long = items[i].getBoundingClientRect().height > 2 * IN;
  if (long) { // only a long step is allowed to run onto the next page
    const say = items[i].querySelector('.say'), kids = [...say.children], j = kids.findIndex(x => x.getBoundingClientRect().bottom > limit + .5), tail = [];
    const piece = kids[j] && kids[j].matches('p') ? breakWords(kids[j], limit) : null;
    if (piece || j > 0) { if (piece) tail.push(piece); tail.push(...kids.slice(piece ? j + 1 : j)); const li = items[i].cloneNode(false); li.classList.add('more'); li.append(make('<b class="num none"></b>'), make('<div class="say"></div>')); li.lastElementChild.append(...tail); rest.append(li, ...items.slice(i + 1)); return rest; }
  }
  if (i === 0) return null;
  let from = i; if (items.length - i === 1 && i > 2 && items[i].getBoundingClientRect().height < 40) from = i - 1;
  rest.append(...items.slice(from)); return rest;
}
function breakBox(box, limit) {
  const tall = box.getBoundingClientRect().height; if (tall < 3 * IN || (box.matches('.whole') && tall < (TH - TOP - BOTTOM) * IN)) return null; // ::: note! stays on one page, as long as it fits on one
  if (box.matches('.whole')) { once(problems, `The "${(box.querySelector('.label') || box).textContent.trim().slice(0, 60)}" box is too tall for one page, so it split in two. Cut a few lines from it, or take out the !.`); box.classList.remove('whole'); }
  const pad = 16, inside = box.querySelector('.in'), kids = [...inside.children], i = kids.findIndex(x => x.getBoundingClientRect().bottom > limit - pad);
  if (i < 0) return null;
  const part = kids[i].matches('p') ? breakWords(kids[i], limit - pad) : kids[i].matches('ol,ul') ? breakList(kids[i], limit - pad) : null;
  if (!part && i === 0) return null;
  const rest = box.cloneNode(false); rest.classList.add('cont'); rest.append(make('<div class="in"></div>'));
  rest.lastElementChild.append(...(part ? [part, ...kids.slice(i + 1)] : kids.slice(i))); return rest;
}
function breakTable(t, limit) {
  const rows = [...t.tBodies[0].rows], i = rows.findIndex(r => r.getBoundingClientRect().bottom > limit + .5);
  if (i < 2) return null;
  const rest = t.cloneNode(false); rest.append(t.tHead.cloneNode(true), document.createElement('tbody')); rest.tBodies[0].append(...rows.slice(i)); return rest;
}
const breakAt = (b, limit) => b.matches('p') ? breakWords(b, limit) : b.matches('ol,ul') ? breakList(b, limit) : b.matches('.box') ? breakBox(b, limit) : b.matches('table') ? breakTable(b, limit) : null;
function shrink(f, limit) { // a picture may give up a third of its size to stay with its words
  const shots = [...f.querySelectorAll('.photo,.drawing,.lost')], over = f.getBoundingClientRect().bottom - limit, h = shots[0].offsetHeight, to = h - over - 1;
  if (to < h * .66 || to < 1.3 * IN) return false;
  for (const s of shots) { const k = f.matches('.pair') ? 1 : to / h; s.style.width = Math.round(s.offsetWidth * k) + 'px'; s.style.height = Math.floor(to) + 'px'; if (f.matches('.pair')) s.dataset.crop = 1; }
  return f.getBoundingClientRect().bottom <= limit + .5;
}
let squeeze = 1;
function flow(c) { // when only a few lines spill onto a last page, or onto the page before a +++, pull them back with slightly smaller pictures and gaps
  const from = pages.length, fig = figure, seen = look.length, bad = problems.length; let first = 0, few = [];
  const again = k => { squeeze = k; while (pages.length > from) pages.pop().el.remove(); figure = fig; look.length = seen; problems.length = bad; few = run(c); return pages.length - from; };
  for (const k of [1, .9, .8]) { const n = again(k); first = first || n; if (!few.length || (k < 1 && n < first)) { first = 0; break; } }
  if (first) again(1);
  squeeze = 1; for (const n of few) look.push(`Page ${n} only has a few lines on it. Add a picture to that chapter, or cut a line or two.`);
}
function run(c) { // gives back the pages that came out nearly empty
  let p = page(), start = pages.length; dress(p, c); const few = [];
  const done = asked => { const used = bottom(p.body) - p.body.getBoundingClientRect().top; if (p.n > start ? used <= 2.2 * IN : asked && used < 1.2 * IN) few.push(p.n); start = p.n + 1; };
  const q = c.list.map(b => build(b, textWidth())); let held = [];
  const limit = () => p.body.getBoundingClientRect().bottom;
  const turn = asked => {
    const back = []; while (p.body.children.length > 1 && p.body.lastElementChild.matches('.keep')) { back.unshift(p.body.lastElementChild); p.body.lastElementChild.remove(); }
    q.unshift(...held, ...back); held = [];
    const gap = (limit() - bottom(p.body)) / IN; if (asked) done(true); else if (gap > 2.6) look.push(`Page ${p.n} has a big empty space at the bottom (${gap.toFixed(1)} inches). Move a picture, or add a line.`);
    p = page(); dress(p, c);
  };
  while (q.length || held.length) {
    if (!q.length || (held.length && q[0].matches('h2'))) { turn(); continue; }
    const b = q.shift(); if (b.matches('.newpage')) { if (p.body.children.length && (q.length || held.length)) turn(true); continue; }
    p.body.append(b);
    if (bottom(p.body) <= limit() + .5) continue;
    if (b.matches('figure') && shrink(b, limit())) continue;
    const rest = b.matches('figure') ? null : breakAt(b, limit());
    if (rest) { b.classList.add('goes-on'); q.unshift(rest); turn(); continue; }
    if (p.body.children.length === 1) { problems.push(`Something on page ${p.n} is taller than a page. Break it into smaller parts.`); turn(); continue; }
    b.remove();
    if (b.matches('figure') && q[0] && q[0].matches('p,ol,ul') && limit() - bottom(p.body) > 1.2 * IN) { held.push(b); continue; }
    q.unshift(b); turn();
  }
  done(); return few;
}
function opener(c) {
  if (pages.length % 2 && (LOOK === 'poster' || spare < 2)) filler(c); // chapters like to start on the right, but more than two spare pages feels like padding
  const p = page('opener', false); c.page = p.n;
  const word = c.n ? (LOOK === 'poster' ? String(c.n) : LOOK === 'field' ? 'Chapter ' + (NUMBER[c.n] || c.n) : String(c.n)) : '';
  const w = TW * IN + BLEED * IN, h = Math.round(4.55 * IN);
  let art = '';
  if (LOOK === 'field') art = `<div class="art">${c.opener && !(pics[c.opener.src] || {}).missing ? pic({ ...c.opener }, Math.ceil(w), h + 12, true) : pattern(MAP, Math.ceil(w), h + 12, 'var(--ink)', 'var(--paper)', c.n + 2)}</div>`;
  if (LOOK === 'kitchen' && c.opener) { const [pw, ph] = size({ ...c.opener, opt: '' }, 3.9 * IN); art = `<div class="art">${pic(c.opener, pw, Math.min(ph, 3.1 * IN))}</div>`; }
  p.trim.innerHTML = `${LOOK === 'poster' && c.n ? `<div class="huge">${c.n}</div>` : ''}${art}<div class="words">${word && LOOK !== 'poster' ? `<div class="count"><span>${word}</span></div>` : ''}<h1>${inline(c.title)}</h1><div class="bar"></div>${c.promise ? `<p>${inline(c.promise)}</p>` : ''}</div>`;
  const h1 = p.trim.querySelector('h1'), words = p.trim.querySelector('.words'); let fs = parseFloat(getComputedStyle(h1).fontSize);
  while (fs > 26 && (h1.scrollWidth > h1.clientWidth + 1 || h1.getBoundingClientRect().height > fs * 3.3)) h1.style.fontSize = (fs -= 1.5) + 'px';
  if (words.getBoundingClientRect().bottom > p.trim.getBoundingClientRect().bottom - .5 * IN) problems.push(`The title page of "${c.title}" is too full. Shorten the title or the line under it.`);
}
let spare = 0;
function filler(next) { // the left page before a chapter, when it would have been blank
  const p = page('filler', false), W = Math.ceil((TW + BLEED) * IN), H = Math.ceil((TH + 2 * BLEED) * IN);
  if (LOOK === 'poster') { let d = ''; for (let a = 1; a < 30; a++) { const t = Math.PI / 2 + a * Math.PI / 30, x = Math.cos(t), y = Math.sin(t); d += `M${(W + 70 * x).toFixed(1)} ${(H * .33 + 70 * y).toFixed(1)}L${(W + 3 * H * x).toFixed(1)} ${(H * .33 + 3 * H * y).toFixed(1)}`; } if (next && next.n) p.trim.innerHTML = `<div class="cover"><svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}"><path d="${d}" fill="none" stroke="#fff" stroke-width="2.4"/></svg></div>`; }
  else if (LOOK === 'field' && spare % 2) p.trim.innerHTML = `<div class="cover">${pattern(MAP, W, H, 'var(--mid)', 'var(--paper)', p.n)}</div>`;
  else if (LOOK === 'field') p.trim.innerHTML = `<div class="notes"><h3>Field notes</h3>${'<hr>'.repeat(Math.floor((TH - 2.9) / .36))}</div>`;
  else p.trim.innerHTML = `<div class="notes"><h3>Notes to self</h3>${'<hr>'.repeat(Math.floor((TH - 2.9) / .36))}</div>`;
  spare++;
}

async function inside() {
  // title page, small print, contents
  let p = page('titlepage', false);
  p.trim.innerHTML = `<div class="words"><h1>${inline(S.title)}</h1><div class="bar"></div>${S.subtitle ? `<p>${inline(S.subtitle)}</p>` : ''}</div><div class="by">${inline(S.author)}</div>`;
  const t = p.trim.querySelector('h1'); let fs = parseFloat(getComputedStyle(t).fontSize); while (fs > 26 && (t.scrollWidth > t.clientWidth + 1 || t.getBoundingClientRect().height > fs * 4.4)) t.style.fontSize = (fs -= 1.5) + 'px';
  p = page('small', false);
  const print = read('small-print.txt');
  p.trim.innerHTML = `<div class="words"><p><b>${inline(S.title)}</b></p><p>© ${esc(S.year)} ${inline(S.author)}. All rights reserved.</p>${(print || 'You can quote a few lines from this book if you say where they came from. Please don’t copy or sell the rest.').trim().split(/\n\s*\n/).map(x => `<p>${inline(x.replace(/\n/g, ' '))}</p>`).join('')}<p>First edition, ${esc(S.year)}</p></div>`;
  const toc = []; const list = chapters.map(c => make(`<div class="row ${c.n ? '' : 'plain'}"><b>${c.n || ''}</b><div><h3>${inline(c.title)}</h3>${c.promise && chapters.length < 11 ? `<p>${inline(c.promise)}</p>` : ''}</div><span>000</span></div>`));
  const extra = read('about.md') ? make('<div class="row plain"><b></b><div><h3>About the author</h3></div><span>000</span></div>') : null; if (extra) list.push(extra);
  const start = () => { const q = page('contents'); q.el.querySelector('.head').remove(); if (!toc.length) q.body.append(make('<h1>What’s inside</h1>')); q.el.querySelector('.foot').innerHTML = `<span>${q.n}</span>`; toc.push(q); return q; };
  p = start(); const edge = () => p.body.getBoundingClientRect().bottom;
  p.body.append(...list); if (bottom(p.body) > edge()) for (const row of list) { const line = row.querySelector('p'); if (line) line.remove(); } // drop the lines under the titles before spilling onto a second page
  if (bottom(p.body) > edge()) { list.forEach(r => r.remove()); for (const row of list) { p.body.append(row); if (bottom(p.body) > edge()) { row.remove(); p = start(); p.body.append(row); } } }
  const quick = read('find-it-fast.md'); // one page that sends people straight to their problem
  if (quick && quick.trim()) { const list = pieces(quick.split('\n')), first = list[0] && list[0].k === 'h' ? list.shift().t : 'Find it fast', from = pages.length; list.unshift({ k: 'h', n: 2, t: first }); flow({ title: first, n: 0, list }); if (pages.length - from > 1) look.push('find-it-fast.md runs onto a second page. It works best as one page, so cut a line or two.'); pages[from].el.classList.add('quick'); }
  for (const c of chapters) { opener(c); if (c.list.length) flow(c); }
  let about = 0;
  const me = read('about.md');
  if (me) { about = pages.length + 1; const c = { title: 'About the author', n: 0, list: pieces(me.split('\n')) }; if (c.list[0] && c.list[0].k === 'h') c.list.shift(); c.list.unshift({ k: 'h', n: 2, t: 'About the author' }); flow(c); pages[about - 1].el.classList.add('about'); }
  if (pages.length % 2) { const q = page('last', false); q.trim.innerHTML = `<div class="notes"><h3>Notes</h3>${'<hr>'.repeat(Math.floor((TH - 2.9) / .36))}</div>`; }
  chapters.forEach((c, i) => list[i].lastElementChild.textContent = c.page); if (extra) extra.lastElementChild.textContent = about;
}

function lettering() { // words inside a drawing have to be big enough to read on paper, and lines thick enough to print
  for (const d of document.querySelectorAll('.page .drawing')) { const thin = [...d.querySelectorAll('path,line,rect,circle,ellipse,polyline,polygon')].filter(x => !x.closest('defs,clipPath,mask,pattern,symbol')).map(x => { const s = getComputedStyle(x), m = x.getScreenCTM(), w = parseFloat(s.strokeWidth); return s.stroke === 'none' || s.visibility === 'hidden' || !w || !m ? 9 : w * (/non-scaling/.test(s.vectorEffect) ? 1 : Math.sqrt(Math.abs(m.a * m.d - m.b * m.c))) * .75; }); if (Math.min(9, ...thin) < .74) once(problems, `A line in the drawing on page ${pages.findIndex(x => x.el === d.closest('.page')) + 1} prints at ${Math.min(...thin).toFixed(2)} points, and Amazon needs 0.75. Make it at least ${Math.ceil(.8 / Math.max(.02, Math.min(...thin)))} times thicker.`); }
  for (const d of document.querySelectorAll('.page .drawing')) { const g = d.querySelector('svg'), box = g.viewBox.baseVal, k = Math.min(d.offsetWidth / box.width, d.offsetHeight / box.height), sizes = [...d.querySelectorAll('text')].map(x => parseFloat(getComputedStyle(x).fontSize) * k * .75); if (sizes.length && Math.min(...sizes) < 8.9) { const n = pages.findIndex(x => x.el === d.closest('.page')) + 1, want = Math.ceil(9.5 / .75 / k); once(problems, `The words in the drawing on page ${n} print at ${Math.min(...sizes).toFixed(1)} points, which is hard to read. Set font-size to ${want} or more in the drawing.`); } }
}
async function develop() { // photos at print size, in gray for black ink, with the sharpness checked
  for (const im of [...document.querySelectorAll('img.photo')]) {
    const q = pics[im.dataset.src], w = im.offsetWidth / IN, h = im.offsetHeight / IN, want = w / h, have = q.w / q.h;
    let sw = q.w, sh = q.h, sx = 0, sy = 0; const [fx, fy] = (im.dataset.focus.match(/\d+/g) || [50, 50]).map(Number);
    if (Math.abs(want - have) > .01) { if (have > want) { sw = q.h * want; sx = (q.w - sw) * fx / 100; } else { sh = q.w / want; sy = (q.h - sh) * fy / 100; } }
    if (!w || !h) continue;
    const dpi = sw / w, scale = Math.min(1, (mode === 'sheet' ? 120 : 330) / dpi), sheet = im.closest('.page'), n = sheet ? pages.findIndex(x => x.el === sheet) + 1 : 0, spot = n ? 'on page ' + n : 'on the cover';
    if (dpi < 200) once(problems, `${im.dataset.src} is too small to look sharp ${spot}. It has ${Math.round(dpi)} dots per inch, and Amazon asks for 300. Use a bigger photo${!n ? '' : sheet.classList.contains('opener') ? ', or take out "opener" so it goes inside the chapter' : ', or add "small" to it'}.`);
    else if (dpi < 295) once(look, `${im.dataset.src} is a little soft ${spot} (${Math.round(dpi)} dots per inch, and Amazon asks for 300).`);
    const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(sw * scale)); c.height = Math.max(1, Math.round(sh * scale));
    const x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingQuality = 'high'; x.drawImage(q.img, sx, sy, sw, sh, 0, 0, c.width, c.height);
    if (!COLOR && document.body.classList.contains('inside')) {
      const d = x.getImageData(0, 0, c.width, c.height), a = d.data, count = new Uint32Array(256);
      for (let i = 0; i < a.length; i += 4) { const g = Math.round(.3 * a[i] + .59 * a[i + 1] + .11 * a[i + 2]); a[i] = g; count[g]++; }
      const total = a.length / 4; let lo = 0, hi = 255, sum = 0; while ((sum += count[lo]) < total * .004 && lo < 90) lo++; sum = 0; while ((sum += count[hi]) < total * .004 && hi > 150) hi--;
      const map = Uint8ClampedArray.from({ length: 256 }, (_, g) => 255 * Math.pow(Math.min(1, Math.max(0, (g - lo) / (hi - lo))), .82)); // paper soaks up ink, so open the shadows
      for (let i = 0; i < a.length; i += 4) a[i] = a[i + 1] = a[i + 2] = map[a[i]];
      x.putImageData(d, 0, 0);
    }
    await open(im, c.toDataURL('image/jpeg', .92)).catch(() => {});
  }
}

/* ---------- the cover ---------- */
const spine = () => { const n = Number(ask.get('pages')) || 60; return n * (COLOR && /premium/i.test(S.ink) ? .002347 : CREAM ? .0025 : .002252); };
const lum = c => { const v = c.match(/\w\w/g).map(x => parseInt(x, 16) / 255).map(x => x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
const contrast = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + .05) / (y + .05); };
const hex = (c, d) => /^#[0-9a-f]{6}$/i.test(c || '') ? c : d;
const mix = (a, b, t) => '#' + [1, 3, 5].map(i => Math.round(parseInt(a.slice(i, i + 2), 16) * (1 - t) + parseInt(b.slice(i, i + 2), 16) * t).toString(16).padStart(2, '0')).join('');
const MAIN = hex(S['cover color'], { poster: '#f6b31c', field: '#14493a', kitchen: '#15254f' }[LOOK]), POP = hex(S['second color'], { poster: '#0f2747', field: '#d9e36b', kitchen: '#ffd23f' }[LOOK]);
function stack(title) { // break a title into lines of about the same length
  const words = title.split(/\s+/).filter(Boolean), k = Math.max(1, Math.min(4, words.length, Math.round(title.length / 10))); let best = null;
  const go = (at, lines) => { if (lines.length === k - 1) { const all = [...lines, words.slice(at).join(' ')], n = all.map(x => x.length), cost = Math.max(...n) * 3 - Math.min(...n); if (!best || cost < best.cost) best = { cost, all }; return; } for (let e = at + 1; e <= words.length - (k - 1 - lines.length); e++) go(e, [...lines, words.slice(at, e).join(' ')]); };
  go(0, []); return best.all;
}
async function front(w, h, bleed) { // w and h are the finished size in pixels. bleed is the extra that gets trimmed off
  const el = make(`<div class="front ${LOOK}" style="width:${w}px;height:${h}px"><div class="art"></div><div class="type"></div></div>`), art = el.firstElementChild, type = el.lastElementChild; root.append(el);
  const want = S['cover picture'] || '', dark = lum(MAIN) < .3, opt = S['cover picture spot'] || '', W = w + bleed, H = h + 2 * bleed, u = w / 100;
  const p = want && !PATTERNS.test(want) ? await picture(want) : null, ok = p && !p.missing, pat = (PATTERNS.test(want) ? want : { poster: 'rays', field: 'contours', kitchen: 'dots' }[LOOK]).toLowerCase();
  const fill = (ww, hh, q) => q.svg ? `<div class="drawing" style="width:${ww}px;height:${hh}px">${q.svg.replace(/<svg/i, '<svg preserveAspectRatio="xMidYMax slice"')}</div>` : `<img class="photo" data-src="${esc(q.src)}" data-focus="${esc(opt)}" style="width:${ww}px;height:${hh}px">`;
  const ink = dark ? '#ffffff' : '#111111', head = S['cover title'] ? S['cover title'].split('/').map(x => x.trim()).filter(Boolean) : stack(S.title);
  const title = make(`<h1>${head.map(l => `<span><i>${esc(smart(l)).replace(/\*([^*]+)\*/g, '<b>$1</b>').replace(/\*/g, '')}</i></span>`).join('')}</h1>`);
  const sub = S['cover line'] || S.subtitle || '', bar = S['bar color'] && hex(S['bar color'], '') || (LOOK === 'field' ? MAIN : dark ? mix(MAIN, '#000000', .42) : lum(POP) < .2 ? POP : mix(MAIN, '#000000', .72)), onbar = lum(bar) < .35 ? '#ffffff' : '#111111';
  Object.entries({ '--u': u + 'px', '--main': MAIN, '--pop': POP, '--ink': ink, '--bar': bar, '--onbar': onbar, '--poponbar': contrast(POP, bar) > 3.2 ? POP : contrast(MAIN, bar) > 3.2 ? MAIN : onbar, '--popon': contrast(POP, MAIN) > 2 ? POP : ink, '--popfloor': contrast(POP, '#07120d') > 4 ? POP : '#ffffff', '--bleed': bleed + 'px' }).forEach(([k, v]) => el.style.setProperty(k, v));
  type.append(title, make(`<div class="sub">${esc(smart(sub))}</div>`), make(`<div class="by">${esc(smart(S.author))}</div>`));
  const box = [LOOK === 'poster' ? 6.5 * u : 5.6 * u, LOOK === 'field' ? .2 * h : .17 * h]; let top = 0;
  for (const span of title.children) { // every line is stretched to the same width, so short words turn huge
    const i = span.firstElementChild; i.style.fontSize = '100px'; const ww = i.getBoundingClientRect().width, size = Math.min(100 * (w - 2 * box[0]) / ww, box[1]); i.style.fontSize = size + 'px'; span.style.height = size * .80 + 'px'; top += size * .80 + (span.nextSibling ? 2.2 * u : 0);
  }
  const whole = ok && !p.svg && /whole/i.test(opt), across = LOOK === 'kitchen' ? w - 11.2 * u : W, tall = whole ? Math.ceil(across * p.h / p.w) : 0; // the height of the photo when nothing gets cropped off the sides
  const floor = h * (LOOK === 'field' ? .84 : .848), room = whole ? Math.max(0, floor - top - 8 * u - tall) : 0, start = Math.max(.3 * IN * w / (TW * IN), 5.4 * u, ok ? room * .4 : (floor - top) * .44), end = start + top, mid = (bleed + start + top / 2) / (h * .845 + bleed); title.style.top = start + 'px'; // with no picture, the title takes the middle
  const from = Math.round(dark ? Math.min(.24 * h, end * .62) : end * .94);
  if (whole && LOOK === 'field' && tall < H - end) art.innerHTML = `<div class="under" style="background:${MAIN}"></div><div class="pic soft" style="top:${Math.round(end + Math.min(4 * u, Math.max(0, floor - end - tall) * .5))}px">${fill(Math.ceil(W), tall, p)}</div><div class="floor"></div>`;
  else if (whole && LOOK === 'poster' && tall < h * .845 - end) art.innerHTML = `<div class="under" style="background:${MAIN}"></div><div class="pic" style="top:${Math.round(h * .845 - tall)}px">${fill(Math.ceil(W), tall, p)}</div><div class="band"></div>`;
  else if (LOOK === 'field') art.innerHTML = ok ? `<div class="under" style="background:${MAIN}"></div><div class="pic fade" style="top:${from}px">${fill(Math.ceil(W), Math.ceil(H - from), p)}</div><div class="floor"></div>` : `${pattern(pat, Math.ceil(W), Math.ceil(H), mix(MAIN, POP, .34), MAIN, 5)}<div class="floor"></div>`;
  else if (ok && !p.svg && /fill/i.test(opt)) { const hh = Math.ceil(h * (LOOK === 'poster' ? .845 : .852) + bleed); art.innerHTML = `<div class="under" style="background:${MAIN}"></div><div class="pic" style="top:${Math.round(-bleed)}px;z-index:0">${fill(Math.ceil(W), hh, p)}</div><div class="band"></div>`; } // a tall picture behind the title, edge to edge
  else if (LOOK === 'poster') { const y = Math.round(end + 2.6 * u), ph = Math.ceil(h * .845 - y); art.innerHTML = `<div class="under" style="background:${MAIN}"></div>` + (ok ? `<div class="pic ${/\.png$/i.test(want) ? 'cut' : ''}" style="top:${y}px">${fill(Math.ceil(W), ph, p)}</div>` : `<div class="pic" style="top:${Math.round(-bleed)}px;z-index:0">${pattern(pat, Math.ceil(W), Math.ceil(h * .845 + bleed), mix(MAIN, dark ? '#ffffff' : '#000000', .09), MAIN, 4, mid)}</div>`) + '<div class="band"></div>'; }
  else if (ok && !p.svg) { const side = Math.round(5.6 * u), space = Math.round(h * .852 - end - 7 * u), high = whole ? Math.min(space, tall) : space, y = Math.round(end + 3 * u + (space - high) * .5); art.innerHTML = `<div class="under" style="background:${MAIN}"></div><div class="pic window" style="top:${y}px;left:${side}px;border-radius:${3.4 * u}px">${fill(w - 2 * side, high, p)}</div><div class="band"></div>`; } // a photo sits in a frame under the title
  else art.innerHTML = `<div class="under" style="background:${MAIN}"></div><div class="pic" style="top:${Math.round(-bleed)}px">${ok ? fill(Math.ceil(W), Math.ceil(h * .852 + bleed), p) : pattern(pat, Math.ceil(W), Math.ceil(h * .852 + bleed), mix(MAIN, dark ? '#ffffff' : '#000000', .1), MAIN, 4, mid)}</div><div class="band"></div>`; // a drawing fills the cover
  const s = el.querySelector('.sub'), b = el.querySelector('.by');
  for (const [e, least, room] of [[s, 3.1, b.offsetTop - s.offsetTop - .5 * u], [b, 2.7, h - b.offsetTop - 2.4 * u]]) { // one line if it fits, or two smaller ones
    let fs = parseFloat(getComputedStyle(e).fontSize); const words = document.createRange(); words.selectNodeContents(e); const wide = () => words.getBoundingClientRect().width > e.clientWidth - .6 * u;
    while (wide() && fs > least * u) e.style.fontSize = (fs -= .1 * u) + 'px';
    if (wide()) { e.classList.add('two'); fs = least * 1.3 * u; do e.style.fontSize = (fs -= .1 * u) + 'px'; while ((e.offsetHeight > room || wide()) && fs > 1.7 * u); }
  }
  return el;
}
async function wrap(what) { // back, spine and front in one piece
  const sp = spine(), B = BLEED * IN, W = (TW * 2 + sp) * IN + 2 * B, H = TH * IN + 2 * B, w = TW * IN, h = TH * IN;
  const all = make(`<div class="wrap ${LOOK} ${what}" style="width:${W}px;height:${H}px"><div class="back" style="left:0;top:0;width:${w + B}px;height:${H}px"></div><div class="spine" style="left:${w + B}px;top:0;width:${sp * IN}px;height:${H}px"></div></div>`);
  root.append(all); const f = await front(w, h, B); f.style.left = (w + B + sp * IN) + 'px'; f.style.top = B + 'px'; all.append(f);
  const vars = f.getAttribute('style').match(/--[a-z]+:[^;]+/g) || []; for (const v of vars) { const [k, x] = v.split(/:(.*)/); all.style.setProperty(k, x.trim()); }
  const copy = (read('back-cover.txt') || '').trim(), back = all.querySelector('.back'); if (!copy) once(look, "There's no back-cover.txt yet, so the back of the book is empty.");
  const list = pieces(copy.split('\n'));
  back.innerHTML = `<div class="art">${LOOK === 'field' ? pattern('contours', Math.ceil(w + B), Math.ceil(H), mix(MAIN, '#ffffff', .10), MAIN, 8) : ''}</div><div class="type" style="left:${B}px;top:${B}px;width:${w}px;height:${h}px"></div>`;
  const t = back.querySelector('.type'); let hook = true;
  for (const q of list) { if (hook && (q.k === 'p' || q.k === 'h')) { t.append(make(`<h2>${inline(q.t)}</h2>`)); hook = false; } else if (q.k === 'ul') t.append(make(`<ul>${q.items.map(i => `<li>${inline(i.map(x => x.t || '').join(' '))}</li>`).join('')}</ul>`)); else if (q.t) t.append(make(`<p>${inline(q.t)}</p>`)); }
  const code = { l: w - .25 * IN - 2 * IN, t: h - .25 * IN - 1.2 * IN };
  for (let k = 1.34; k >= 1; k -= .04) { t.style.setProperty('--bk', k); const r = t.getBoundingClientRect(), last = t.lastElementChild; if (!last || last.getBoundingClientRect().bottom < r.top + code.t - .35 * IN) break; } // bigger words when there's room
  if (what === 'see') t.append(make(`<div class="barcode" style="left:${code.l}px;top:${code.t}px">Amazon puts<br>the barcode here</div>`));
  const r0 = t.getBoundingClientRect(); for (const e of t.querySelectorAll('h2,p,li')) { const r = e.getBoundingClientRect(); if (r.bottom > r0.top + h - .3 * IN) { once(problems, 'The words on the back cover run off the bottom. Cut a few lines from back-cover.txt.'); break; } if (r.bottom > r0.top + code.t - 6 && r.right > r0.left + code.l - 6) { const over = document.createRange(); over.selectNodeContents(e); if ([...over.getClientRects()].some(q => q.bottom > r0.top + code.t - 4 && q.right > r0.left + code.l - 4)) { once(problems, 'The words on the back cover run into the spot where Amazon puts the barcode. Cut a line or two from back-cover.txt.'); break; } } }
  const size = (sp - .125) * 72 / .74; // the tallest letters that leave Amazon's 1/16 inch on both sides
  if (size >= 7.5 && (Number(ask.get('pages')) || 0) >= 80) all.querySelector('.spine').append(make(`<div class="line" style="font-size:${Math.min(size, 15)}pt;width:${h - .8 * IN}px"><b>${esc(smart(S.title))}</b><span>${esc(smart(S.author))}</span></div>`));
  else all.dataset.thin = 1;
  return all;
}

/* ---------- Kindle ---------- */
const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return b => { let c = 0xFFFFFFFF; for (let i = 0; i < b.length; i++) c = t[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; }; })();
function zip(list) {
  const parts = [], dir = []; let at = 0; const enc = new TextEncoder(), now = ((new Date().getFullYear() - 1980) << 9 | (new Date().getMonth() + 1) << 5 | new Date().getDate());
  for (const [name, data] of list) {
    const n = enc.encode(name), d = typeof data === 'string' ? enc.encode(data) : data, c = CRC(d);
    const h = new DataView(new ArrayBuffer(30)); [[0, 0x04034b50, 4], [4, 20, 2], [6, 0x0800, 2], [8, 0, 2], [10, 0, 2], [12, now, 2], [14, c, 4], [18, d.length, 4], [22, d.length, 4], [26, n.length, 2], [28, 0, 2]].forEach(([o, v, s]) => s === 4 ? h.setUint32(o, v, true) : h.setUint16(o, v, true));
    const e = new DataView(new ArrayBuffer(46)); [[0, 0x02014b50, 4], [4, 20, 2], [6, 20, 2], [8, 0x0800, 2], [10, 0, 2], [12, 0, 2], [14, now, 2], [16, c, 4], [20, d.length, 4], [24, d.length, 4], [28, n.length, 2], [42, at, 4]].forEach(([o, v, s]) => s === 4 ? e.setUint32(o, v, true) : e.setUint16(o, v, true));
    parts.push(new Uint8Array(h.buffer), n, d); dir.push(new Uint8Array(e.buffer), n); at += 30 + n.length + d.length;
  }
  const size = dir.reduce((a, b) => a + b.length, 0), end = new DataView(new ArrayBuffer(22)); [[0, 0x06054b50, 4], [8, list.length, 2], [10, list.length, 2], [12, size, 4], [16, at, 4]].forEach(([o, v, s]) => s === 4 ? end.setUint32(o, v, true) : end.setUint16(o, v, true));
  const all = [...parts, ...dir, new Uint8Array(end.buffer)], out = new Uint8Array(all.reduce((a, b) => a + b.length, 0)); let o = 0; for (const b of all) { out.set(b, o); o += b.length; } return out;
}
const bytes = url => Uint8Array.from(atob(url.split(',')[1]), c => c.charCodeAt(0));
let letters = null;
async function lettersFor() { // the font goes inside the drawing, because a picture can't borrow one from the page
  if (letters !== null) return letters; letters = '';
  try {
    const data = await new Promise((ok, no) => { const x = new XMLHttpRequest(); x.open('GET', `../fonts/${LOOK === 'kitchen' ? 'patrick-hand-400' : 'barlow-condensed-700'}.woff2`); x.responseType = 'arraybuffer'; x.onerror = no; x.onload = () => x.response && x.response.byteLength ? ok(new Uint8Array(x.response)) : no(); x.send(); }); let s = ''; for (let i = 0; i < data.length; i += 8192) s += String.fromCharCode(...data.subarray(i, i + 8192));
    letters = `@font-face{font-family:Letters;src:url(data:font/woff2;base64,${btoa(s)}) format('woff2');font-weight:100 900}`;
  } catch {}
  return letters;
}
async function kindle() {
  const shots = new Map();
  const shot = async src => {
    if (shots.has(src)) return shots.get(src);
    const q = await picture(src); if (q.missing) { shots.set(src, null); return null; }
    const wide = Math.min(1600, q.svg ? 1600 : q.w), c = document.createElement('canvas'); c.width = wide; c.height = Math.round(wide * q.h / q.w); const x = c.getContext('2d');
    if (q.svg) { const s = q.svg.replace(/var\(--ink\)/g, '#111111').replace(/var\(--tint\)/g, '#e6e6e6').replace(/var\(--mid\)/g, '#bdbdbd').replace(/var\(--paper\)/g, '#ffffff').replace(/var\(--accent\)/g, '#333333').replace(/<svg([^>]*)>/i, `<svg width="${c.width}" height="${c.height}"$1><style>${await lettersFor()}text{font-variant-ligatures:none;font-family:Letters,'Arial Narrow',Arial,sans-serif;font-weight:700}</style>`); const im = new Image(); await open(im, 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(/xmlns=/.test(s) ? s : s.replace(/<svg/i, '<svg xmlns="http://www.w3.org/2000/svg"'))); await new Promise(go => setTimeout(go, 120)); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0, c.width, c.height); }
    else { x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(q.img, 0, 0, c.width, c.height); }
    const r = { name: `images/p${String(shots.size + 1).padStart(2, '0')}.jpg`, data: bytes(c.toDataURL('image/jpeg', .82)) }; shots.set(src, r); return r;
  };
  const html = async (b, inBox) => {
    if (b.k === 'p') return `<p>${inline(b.t, true)}</p>`;
    if (b.k === 'h') return `<h${inBox ? 4 : b.n === 3 ? 3 : 2}>${inline(b.t, true)}</h${inBox ? 4 : b.n === 3 ? 3 : 2}>`;
    if (b.k === 'promise') return `<p><i>${inline(b.t, true)}</i></p>`;
    if (b.k === 'hr') return '<p class="c">* * *</p>';
    if (b.k === 'break') return '';
    if (b.k === 'table') { const [h, ...r] = b.rows; return `<table><tr>${h.map(c => `<th>${inline(c, true)}</th>`).join('')}</tr>${r.map(x => `<tr>${x.map(c => `<td>${inline(c, true)}</td>`).join('')}</tr>`).join('')}</table>`; }
    if (b.k === 'fig') return (await Promise.all(b.pics.map(async p => { const s = await shot(p.src); return s ? `<div class="pic"><img src="${s.name}" alt="${esc(smart(p.cap || 'Picture'))}"/>${p.cap ? `<p class="cap">${inline(p.cap, true)}</p>` : ''}</div>` : ''; }))).join('');
    if (b.k === 'ol' || b.k === 'ul') { let out = ''; for (const kids of b.items) { let li = ''; for (const k of kids) li += await html(k, inBox); out += `<li>${li.replace(/^<p>([\s\S]*?)<\/p>$/, '$1')}</li>`; } return `<${b.k}${b.from > 1 ? ` start="${b.from}"` : ''}>${out}</${b.k}>`; }
    let kids = ''; for (const k of b.kids) kids += await html(k, true); return `<div class="box"><p class="label"><b>${inline(b.label, true)}</b></p>${kids}</div>`;
  };
  const doc = (title, body, more = '') => `<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en"><head><meta charset="UTF-8"/><title>${esc(smart(title))}</title><link rel="stylesheet" type="text/css" href="book.css"/></head><body${more}>${body}</body></html>`;
  const parts = [], clean = s => s.replace(/&nbsp;/g, '&#160;').replace(/<br>/g, '<br/>');
  parts.push({ id: 'title', name: 'title.xhtml', text: doc(S.title, `<div class="c top"><h1>${inline(S.title, true)}</h1><p>${inline(S.subtitle, true)}</p><p class="gap">${inline(S.author, true)}</p></div>`) });
  const quick = read('find-it-fast.md'); if (quick && quick.trim()) { const l = pieces(quick.split('\n')), t = l[0] && l[0].k === 'h' ? l.shift().t : 'Find it fast'; let b = ''; for (const x of l) b += await html(x); parts.push({ id: 'quick', name: 'quick.xhtml', title: t, text: doc(t, `<h1>${inline(t, true)}</h1>${b}`) }); }
  for (const [i, c] of chapters.entries()) { let b = `<h1>${c.n ? `<span class="n">Chapter ${c.n}</span><br/>` : ''}${inline(c.title, true)}</h1>${c.promise ? `<p class="promise"><i>${inline(c.promise, true)}</i></p>` : ''}`; if (c.opener) b += await html({ k: 'fig', pics: [c.opener] }); for (const x of c.list) b += await html(x); parts.push({ id: 'c' + i, name: `c${String(i + 1).padStart(2, '0')}.xhtml`, title: (c.n ? c.n + '. ' : '') + c.title, text: doc(c.title, b) }); }
  const me = read('about.md'); if (me) { let b = ''; const l = pieces(me.split('\n')); if (l[0] && l[0].k === 'h') l.shift(); for (const x of l) b += await html(x); parts.push({ id: 'about', name: 'about.xhtml', title: 'About the author', text: doc('About the author', `<h1>About the author</h1>${b}`) }); }
  parts.push({ id: 'rights', name: 'rights.xhtml', text: doc('Copyright', `<p>© ${esc(S.year)} ${inline(S.author, true)}. All rights reserved.</p>${(read('small-print.txt') || '').trim().split(/\n\s*\n/).filter(Boolean).map(x => `<p>${inline(x, true)}</p>`).join('')}`) });
  const list = parts.filter(p => p.title), id = 'urn:uuid:' + [...S.title + S.author].reduce((h, ch) => { for (let i = 0; i < 4; i++) h[i] = Math.imul(h[i] ^ ch.charCodeAt(0) + i, 16777619) >>> 0; return h; }, [1, 2, 3, 4].map(x => 2166136261 ^ x)).map(x => x.toString(16).padStart(8, '0')).join('').replace(/^(.{8})(.{4}).(.{3}).(.{3})(.{12}).*/, '$1-$2-4$3-a$4-$5');
  const nav = doc('What’s inside', `<nav epub:type="toc" id="toc"><h1>What’s inside</h1><ol>${list.map(p => `<li><a href="${p.name}">${esc(smart(p.title))}</a></li>`).join('')}</ol></nav>`);
  const ncx = `<?xml version="1.0" encoding="UTF-8"?>\n<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1"><head><meta name="dtb:uid" content="${id}"/></head><docTitle><text>${esc(smart(S.title))}</text></docTitle><navMap>${list.map((p, i) => `<navPoint id="n${i}" playOrder="${i + 1}"><navLabel><text>${esc(smart(p.title))}</text></navLabel><content src="${p.name}"/></navPoint>`).join('')}</navMap></ncx>`;
  const css = 'h1,h2,h3{text-align:left;line-height:1.25}h1{margin:0 0 .6em}h2{margin:1.6em 0 .4em}.n{font-size:.6em;font-weight:normal}p{margin:0 0 .8em}.promise{margin-bottom:1.4em}.c,.c h1,.c h2{text-align:center}.top{margin-top:20%}.gap{margin-top:3em}li{margin-bottom:.6em}.box{border:1px solid;padding:.7em .9em .2em;margin:1.3em 0}.label{margin-bottom:.4em}.pic{margin:1.3em 0;text-align:center}.pic img{max-width:100%}.cap{font-size:.85em;margin-top:.3em}table{border-collapse:collapse;margin:1.2em 0;width:100%}th,td{border:1px solid;padding:.4em .5em;text-align:left;vertical-align:top}';
  const got = [...shots.values()].filter(Boolean);
  const opf = `<?xml version="1.0" encoding="UTF-8"?>\n<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="id" xml:lang="en"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="id">${id}</dc:identifier><dc:title>${esc(smart(S.title))}</dc:title><dc:creator>${esc(smart(S.author))}</dc:creator><dc:language>en</dc:language><meta property="dcterms:modified">${new Date().toISOString().slice(0, 19)}Z</meta></metadata><manifest><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/><item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/><item id="css" href="book.css" media-type="text/css"/>${parts.map(p => `<item id="${p.id}" href="${p.name}" media-type="application/xhtml+xml"/>`).join('')}${got.map((s, i) => `<item id="i${i}" href="${s.name}" media-type="image/jpeg"/>`).join('')}</manifest><spine toc="ncx"><itemref idref="title"/><itemref idref="nav"/>${parts.slice(1).map(p => `<itemref idref="${p.id}"/>`).join('')}</spine></package>`;
  for (const p of [...parts, { name: 'nav.xhtml', text: nav }]) { const bad = new DOMParser().parseFromString(clean(p.text), 'application/xhtml+xml').querySelector('parsererror'); if (bad) problems.push(`The Kindle page ${p.name} has a mistake in it: ${bad.textContent.slice(0, 140)}`); }
  return zip([['mimetype', 'application/epub+zip'], ['META-INF/container.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>'], ['OEBPS/content.opf', opf], ['OEBPS/nav.xhtml', clean(nav)], ['OEBPS/toc.ncx', ncx], ['OEBPS/book.css', css], ...parts.map(p => ['OEBPS/' + p.name, clean(p.text)]), ...got.map(s => ['OEBPS/' + s.name, s.data])]);
}

/* ---------- the checks a person would forget ---------- */
function wordsCheck() {
  const facts = ((read('answers.txt') || '') + '\n' + (read('research.txt') || '') + '\n' + (read('my-note.txt') || '')).toLowerCase().replace(/[’]/g, "'"), nums = new Set((facts.match(/\d[\d,.]*/g) || []).map(x => x.replace(/[,.]+$/, '').replace(/,/g, '')));
  const WORD = { two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, eleven: 11, twelve: 12, fifteen: 15, twenty: 20, thirty: 30, forty: 40, fifty: 50, sixty: 60, seventy: 70, eighty: 80, ninety: 90, hundred: 100 }, ones = Object.keys(WORD).join('|');
  const UNIT = '(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?|inch(?:es)?|feet|foot|yards?|miles?|cups?|spoons?|tablespoons?|teaspoons?|ounces?|pounds?|gallons?|litres?|liters?|degrees?|percent|dollars?|times)', spoken = new RegExp(`\\b(${ones})\\b(?= (?:or \\w+ |to \\w+ )?${UNIT}\\b)`, 'gi');
  for (const w of facts.match(new RegExp(`\\b(?:${ones})\\b`, 'g')) || []) nums.add(String(WORD[w]));
  const all = chapters.map(c => [c.file, c.text]).concat(['find-it-fast.md', 'back-cover.txt', 'about.md', 'small-print.txt', 'upload to amazon/listing.txt'].map(f => [f.split('/').pop(), read(f) || ''])).concat([['book.txt', read('book.txt') || '']]);
  const chatter = /\bcertainly!|\b(as an ai|as a language model|i hope this helps|here(?:'|’)s (?:a|the|your) (?:chapter|draft|revised)|in this chapter,? (?:we|you)(?:'|’)ll explore|delve|unlock(?:ing)? (?:the|your)|game.changer|in today(?:'|’)s (?:fast|digital)|it(?:'|’)s important to note|whether you(?:'|’)re a (?:beginner|seasoned)|tapestry|navigate the (?:world|complex)|elevate your|seamless(?:ly)?)\b/i;
  const big = /\b(guaranteed?|proven|the best|best in|number one|experts? (?:say|agree)|studies show|research shows|(?:scientists|doctors) (?:say|agree|recommend|swear)|always works|never fails|cure[sd]?|100 ?%|everyone knows|in (?:just )?\d+ (?:days|minutes))\b|#1/i, odd = new Map(), stray = (file, i, x) => { if (!odd.has(file)) odd.set(file, []); odd.get(file).push(`"${x}" on line ${i + 1}`); };
  const vague = /\b(good light(?:ing)?|as needed|if necessary|properly|appropriate(?:ly)?|make sure (?:it|everything) (?:is|looks) (?:good|right)|a suitable|to taste|until done|when ready|carefully|the right amount)\b/i;
  for (const [file, text] of all) text.split('\n').forEach((line, i) => {
    const where = `${file}, line ${i + 1}`, cut = line.trim().slice(0, 90), m = line.match(/\[\[[^\]]*\]\]|\[(?!\^)[A-Z][^\]]{1,40}\](?!\()|\bTK\b|\bTODO\b|\blorem ipsum\b/);
    if (m) problems.push(`Still blank in ${where}: ${m[0]}`);
    if (/!\[[^\]]*\]\(/.test(line) && !ALONE.test(line.trim())) problems.push(`The picture in ${where} has to be on a line of its own.`);
    if (file === 'book.txt') return;
    if (chatter.test(line)) problems.push(`Sounds like AI in ${where}: "${line.match(chatter)[0]}". Say it the way they'd say it.`);
    if (/—|–/.test(line)) problems.push(`A long dash in ${where}. Use a period or a comma: "${cut}"`);
    if (big.test(line)) look.push(`A big claim in ${where}: "${line.match(big)[0]}". Is it in their answers? "${cut}"`);
    if (/^\s*\d+[.)]\s/.test(line) && vague.test(line)) look.push(`A vague step in ${where}: "${line.match(vague)[0]}". Would a beginner know what to do? "${cut}"`);
    if (/^chapters|^\d\d-/.test(file) || /back|about|find-it/.test(file)) for (const x of (line.replace(/^\s*\d+[.)]\s/, '').replace(PIC, '$1').replace(/https?:\S+/g, '').replace(/\b(?:chapters?|steps?|pages?|fig\.?|parts?) \d+(?:(?:,| and| or| to) \d+)*/gi, '').match(/\$?\d[\d,.]*\s?(?:%|percent|years?|hours?|dollars?|degrees|gallons?|litres?|liters?)?/gi) || [])) { const n = (x.match(/\d[\d,.]*/) || [''])[0].replace(/[,.]+$/, '').replace(/,/g, ''); if (n && !nums.has(n)) stray(file, i, x.trim().replace(/[.,]+$/, '')); }
    if (/^\d\d-|back|about/.test(file)) for (const m of line.matchAll(spoken)) if (!nums.has(String(WORD[m[1].toLowerCase()]))) stray(file, i, (line.slice(m.index).match(/^\S+(?: (?:or|to) \S+)? [A-Za-z]+/) || [m[0]])[0]);
  });
  const typed = all.filter(([file]) => /^\d\d-|find-it|about/.test(file)).flatMap(([file, text]) => [...text.matchAll(/\bpages? (\d+)/gi)].map(m => `"${m[0]}" in ${file}`));
  if (typed.length) look.push(`Page numbers typed by hand: ${typed.slice(0, 6).join(', ')}${typed.length > 6 ? `, and ${typed.length - 6} more` : ''}. They go wrong as soon as a chapter grows, and a Kindle has no pages. Say the chapter instead, or check every one at the end.`);
  if (LOOK !== 'field') for (const c of chapters) for (const b of c.list) if (b.kind === 'try' && /_{4}/.test(JSON.stringify(b.kids))) look.push(`The "${b.label}" box in ${c.file} has lines to write on, and ::: try prints black. Use ::: note.`);
  for (const [file, list] of odd) { const all = [...new Set(list)]; look.push(`Numbers in ${file} that aren't in answers.txt or research.txt: ${all.slice(0, 8).join(', ')}${all.length > 8 ? `, and ${all.length - 8} more` : ''}.`); }
  if (skipped) look.push(skipped);
  if (!(read('research.txt') || '').trim()) look.push("There's no research.txt. If a mistake in this book could hurt somebody, like with kids, animals, food, health, tools, electricity or money, look those facts up first.");
  for (const c of chapters) { if (c.plain) continue; const kinds = JSON.stringify(c.list), count = c.text.split(/\s+/).length; if (count < 130) look.push(`"${c.title}" is only ${count} words. That's fine if it's all there. If it isn't, ask for one more mistake or story.`); if (!/"kind":"check"/.test(kinds)) look.push(`"${c.title}" has no "How you know it worked" box.`); if (!/"k":"ol"/.test(kinds)) look.push(`"${c.title}" has no numbered steps.`); if (!/"kind":"watch"/.test(kinds)) look.push(`"${c.title}" doesn't say what goes wrong.`); }
  if (/free|best.?sell/i.test(S.title + ' ' + (S.subtitle || ''))) problems.push('Amazon doesn’t allow words like "free" or "bestselling" in the title or subtitle.');
  if ((S.title + (S.subtitle || '')).length >= 200) problems.push('The title and subtitle have to be under 200 letters together.');
}
const KEEP = { read: 'January 1, 2027', from: 'kdp.amazon.com/en_US/help/topic/G201834340 and G201834330' };
const big = TW > 6.12 || TH > 9, cost = { 'black and white': n => n <= 110 ? (big ? 2.84 : 2.30) : 1 + n * (big ? .017 : .012), 'standard color': n => n < 72 || n > 600 ? null : 1 + n * (big ? .0402 : .0255), 'premium color': n => n <= 40 ? (big ? 4.20 : 3.60) : 1 + n * (big ? .08 : .065) };
function money(n) { // Amazon.com only
  const dollars = v => '$' + (Math.floor(v * 100 + 1e-6) / 100).toFixed(2), out = [`WHAT YOU KEEP FROM EACH PAPERBACK (Amazon.com, ${n} pages, rates read ${KEEP.read})`, '  Amazon gives you 50 percent under $9.99 and 60 percent from $9.99 up, then takes out the printing.'];
  if (n < 24) return [];
  for (const [name, f] of Object.entries(cost)) { const c = f(n); if (c === null) { out.push(`  ${name}: needs at least 72 pages`); continue; } const low = Math.ceil((c / .6 >= 9.99 ? c / .6 : c / .5) * 100 - 1e-6) / 100; out.push(`  ${name}: printing is $${c.toFixed(2)}. ` + [9.98, 9.99, 12.99, 14.99].map(p => p < low ? `At $${p}, Amazon won't take it` : `At $${p}, you keep ${dollars(p * (p >= 9.99 ? .6 : .5) - c)}`).join('. ') + '.'); }
  return out;
}

/* ---------- the plan on one page ---------- */
function readPlan() { // somebody typed plan.txt, so take it the way it comes
  const out = { head: {}, chapters: [] }; let part = 'head', last = null;
  for (const raw of (read('plan.txt') || '').split('\n')) {
    const line = raw.trim().replace(/^#+\s*/, '').replace(/\*\*/g, ''); if (!line) continue;
    if (/^(the )?(chapters|jobs)\b[^a-z]*$/i.test(line)) { part = 'chapters'; continue; }
    const n = part === 'chapters' && line.match(/^(?:chapter\s*)?(\d+)\s*[.):-]\s*(.+)$/i);
    if (!n && /[A-Z]{3}/.test(line) && !/[a-z]/.test(line.replace(/\(.*?\)|\(.*$/g, ''))) { part = 'other'; continue; } // another heading, like PHOTOS TO TAKE
    if (part === 'head') { const m = line.match(/^([^:"]{2,44}):\s*(.*)$/); if (m) out.head[last = m[1].toLowerCase().replace(/[^a-z ]/g, '').trim()] = m[2]; else if (last) out.head[last] += ' ' + line; }
    else if (n) out.chapters.push({ n: Number(n[1]), t: n[2] }); else if (part === 'chapters' && out.chapters.length) out.chapters[out.chapters.length - 1].t += '  ' + line.replace(/^[-*]\s*/, '');
  }
  const field = (...want) => { const k = Object.keys(out.head).find(k => want.some(w => k.startsWith(w))); return k ? out.head[k].trim() : ''; };
  for (const c of out.chapters) {
    const t = c.t, bit = re => { const m = t.match(re); return m ? m[1].trim().replace(/[\s.;,(-]+$/, '') : ''; };
    c.name = t.replace(/\s*(?:\(|,|-)?\s*(?:they finish|finish(?:es)? with|asked by)\b[\s\S]*$/i, '').replace(/[\s.:;,-]+$/, '');
    c.end = bit(/(?:they finish(?: it)?(?: with)?|finish(?:es)? with)\s*:?\s*([\s\S]*?)(?=\s*\(?asked by\b|$)/i); c.who = bit(/asked by\s*:?\s*([^(]*?)\)?(?:\s*\([\s\S]*)?$/i); c.guess = !c.who || /\bguess/i.test(c.who);
    c.done = files.some(f => Number((f.match(/^\d+/) || [])[0]) === c.n && (read('chapters/' + f) || '').trim());
  }
  return { ...out, who: field('for', 'reader'), can: field('when', 'after', 'by the end') };
}
async function planPage() {
  const P = readPlan(), all = P.chapters.length, asked = P.chapters.filter(c => !c.guess).length, done = P.chapters.filter(c => c.done).length, cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  if (!read('plan.txt')) problems.push("There's no plan.txt yet."); else if (!all) problems.push('plan.txt has no numbered chapters under CHAPTERS.');
  const q = P.who.match(/["“]([^"”]+)["”]/), tidy = s => s.trim().replace(/^[\s.,:;()-]+|[\s.,:;()-]+$/g, '').replace(/\s*(,?\s*(who|that))?\s+(always |keeps? )?(ask(s|ed|ing)?|said)( me)?( this| about it)?$/i, '');
  const first = tidy(q ? P.who.slice(0, q.index) : P.who.split(/(?<=[.!?])\s/)[0] || ''), after = q ? tidy(P.who.slice(q.index + q[0].length).split(/(?<=[.!?])\s/)[0] || '') : '', person = first || (after.length < 60 ? after : ''), line = q ? '“' + cap(q[1].trim()) + '”' : '';
  const k = .7, w = TW * IN * k, h = TH * IN * k, f = await front(TW * IN, TH * IN, 0); await develop(); const dark = lum(MAIN) < .3, side = dark && /\.(jpe?g|png|webp)$/i.test(S['cover picture'] || '') ? MAIN : contrast(POP, MAIN) > 2.5 ? POP : mix(MAIN, dark ? '#ffffff' : '#000000', .3); // the book has to stand out from the wall behind it
  f.style.transform = `scale(${k})`; f.style.transformOrigin = '0 0';
  const el = make(`<div class="onepage"><div class="side">${pattern({ poster: 'rays', field: 'contours', kitchen: 'dots' }[LOOK], 560, 1000, mix(side, lum(side) < .3 ? '#ffffff' : '#000000', .07), side, 4, .5)}<div class="stand" style="width:${w}px;height:${h}px"><div class="face"></div><div class="pages3"></div><div class="floor3"></div></div></div>
  <div class="paper"><div class="ask">${person ? `<p class="who">${esc(smart(line ? cap(person) + (/^(people|customers|clients|everybody|everyone)$/i.test(person) ? ` keep${/^every/i.test(person) ? 's' : ''} asking` : (person.includes(',') ? ',' : '') + ' asked') : 'Who it’s for'))}</p>` : ''}<h1>${esc(smart(line || cap(person) || S.title))}</h1>${P.can ? `<p class="can"><b>When they finish, they can</b> ${esc(smart(P.can.charAt(0).toLowerCase() + P.can.slice(1)))}</p>` : ''}</div>
  <div class="list"><div class="row top"><i></i><span>${all} chapters</span><span>Who asked for it</span></div>${P.chapters.map(c => `<div class="row${c.done ? ' done' : ''}"><i>${c.done ? '✓' : c.n}</i><div><h2>${esc(smart(c.name))}</h2>${c.end ? `<p>${esc(smart(cap(c.end)))}</p>` : ''}</div><span class="by ${c.guess ? 'guess' : 'real'}">${c.guess ? 'Nobody yet' : esc(smart(cap(c.who)))}</span></div>`).join('')}</div>
  <div class="score"><b>${asked}</b><span>of ${all} ${all === 1 ? 'chapter' : 'chapters'} came from a real question${asked < all ? ' so far' : ''}</span><em>${done === all && all ? 'Every chapter’s written' : done ? `${done} written, ${all - done} to go` : `About ${Math.max(5, Math.round(all * 3 / 5) * 5)} minutes of talking to go`}</em></div></div></div>`);
  root.append(el); el.querySelector('.face').append(f);
  for (const [key, v] of Object.entries({ '--side': side, '--strong': BOLD, '--onstrong': lum(BOLD) < .35 ? '#ffffff' : '#111111' })) el.style.setProperty(key, v);
  const paper = el.querySelector('.paper'), list = el.querySelector('.list'), score = el.querySelector('.score');
  for (let s = 1.5; s >= .5; s -= .02) { paper.style.setProperty('--s', s); if (list.getBoundingClientRect().bottom <= score.getBoundingClientRect().top - 14) break; } // bigger words when there are fewer chapters
}

/* ---------- run it ---------- */
const sheet = href => new Promise(done => { const link = document.createElement('link'); link.rel = 'stylesheet'; link.onload = () => done(true); link.onerror = () => done(false); link.href = href; document.head.append(link); });
const near = await sheet(`../fonts/${LOOK}.css`), far = /[\u0370-\u1cff\u1f00-\u1fff\u2c00-\ud7ff]/.test([S.title, S.subtitle, S.author, ...chapters.map(c => c.text)].join(' ')); // the fonts are in the skill, so nothing waits for the internet. Other alphabets, like Cyrillic, still come from Google
if ((!near || far) && !await sheet('https://fonts.googleapis.com/css2?' + FONTS.map(f => 'family=' + f).join('&') + '&display=block') && !near) problems.push('The fonts didn’t load. Check the internet connection and run it again.');
await Promise.all([...document.fonts].map(f => f.load().catch(() => {}))); await document.fonts.ready;
const faces = { poster: ['Archivo Black', 'Barlow', 'Barlow Condensed'], field: ['DM Serif Display', 'Spectral', 'Barlow Condensed', 'Archivo Black'], kitchen: ['Paytone One', 'Zilla Slab', 'Patrick Hand'] }[LOOK]; for (const f of faces) if (![...document.fonts].some(x => x.family.replace(/"/g, '') === f && x.status === 'loaded')) once(problems, `The font ${f} didn't load. Run it again.`);
document.documentElement.className = `${LOOK} ${COLOR ? 'color' : 'gray'} ${CREAM ? 'cream' : ''}`;
const BOLD = contrast(MAIN, '#ffffff') > 3 ? MAIN : contrast(POP, '#ffffff') > 3 ? POP : mix(MAIN, '#000000', .45);
document.documentElement.style.cssText = `--tw:${TW}in;--th:${TH}in;--side-in:${SIDE_IN}in;--side-out:${SIDE_OUT}in;--top:${TOP}in;--bottom:${BOTTOM}in;` + (COLOR ? `--accent:${BOLD};--tint:${mix(BOLD, '#ffffff', .87)};--mid:${mix(BOLD, '#ffffff', .6)};` : '');
const style = css => { const s = document.createElement('style'); s.textContent = css; document.head.append(s); };
const say = text => { root.innerHTML = ''; const p = document.createElement('pre'); p.id = 'out'; p.textContent = '\n=====BEGIN=====\n' + text.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^\x00-\x7F]/g, c => ({ '’': "'", '‘': "'", '“': '"', '”': '"', '…': '...', '×': 'x', '©': '(c)', '—': '-', '–': '-' })[c] || '?') + '\n=====END=====\n'; root.append(p); };
const b64 = data => { let s = ''; for (let i = 0; i < data.length; i += 57) s += btoa(String.fromCharCode(...data.subarray(i, i + 57))) + '\n'; return s; };
async function gather() { const want = new Set(); const dig = list => { for (const b of list) { if (b.k === 'fig') b.pics.forEach(p => want.add(p.src)); if (b.kids) dig(b.kids); if (b.items) b.items.forEach(dig); } }; for (const c of chapters) { dig(c.list); if (c.opener) want.add(c.opener.src); } for (const f of ['about.md', 'find-it-fast.md']) { const t = read(f); if (t) dig(pieces(t.split('\n'))); } for (const s of want) await picture(s); }

if (['inside', 'sheet', 'report'].includes(mode)) {
  root.className = 'inside'; await gather(); await inside(); lettering(); const proof = mode === 'report' ? await wrap('proof') : null; await develop(); if (proof) proof.remove(); // the cover gets checked too
  const W = TW + BLEED, H = TH + 2 * BLEED;
  if (mode === 'inside') style(`@page{size:${Math.round(W * 300) / 300}in ${H}in;margin:0}html,body{width:${W}in}`);
  if (mode === 'sheet') {
    const from = Number(ask.get('from')) || 1, k = Math.min(1446 / (4 * TW * IN), 1072 / (2 * TH * IN)), w = TW * IN * k, h = TH * IN * k, show = pages.slice(from - 1, from + 7); root.classList.add('sheet');
    const grid = make('<div class="grid"></div>'); if (from % 2) show.unshift(null); // keep left and right pages side by side, like an open book
    for (const p of show.slice(0, 8)) { const cell = make(`<div class="cell" style="width:${w}px;height:${h}px"></div>`); if (p) { p.el.style.cssText += `;transform:scale(${k});transform-origin:0 0;position:absolute;top:${-BLEED * IN * k}px;left:${p.side === 'left' ? -BLEED * IN * k : 0}px`; cell.append(p.el); } else cell.classList.add('none'); grid.append(cell); }
    for (const p of pages) if (!p.el.closest('.grid')) p.el.remove(); root.append(grid);
  }
  if (mode === 'report') {
    wordsCheck(); const n = pages.length, words = chapters.reduce((a, c) => a + c.text.split(/\s+/).length, 0);
    const justKindle = /^y/i.test(S['kindle only'] || '');
    if (n < 24 && !justKindle) { const each = Math.max(2, (n - 4) / Math.max(1, chapters.length)), more = Math.max(1, Math.ceil((24 - n) / each)); problems.push(`It's ${n} pages so far, and Amazon won't print fewer than 24. ${more === 1 ? 'One more chapter' : `About ${more} more chapters`} like these would get there.`); }
    for (const p of pages) { const b = p.body && p.body.getBoundingClientRect(); if (b && [...p.body.querySelectorAll('p,td,th,h2,h3,.drawing,.photo')].some(x => x.getBoundingClientRect().right > b.right + 3)) problems.push(`Something on page ${p.n} runs off the side. Shorten the words, or split the table.`); } if (COLOR && !/premium/i.test(S.ink) && n < 72 && !justKindle) look.push(`Standard color needs at least 72 pages. At ${n}, use black and white or premium color.`);
    const sp = spine.call(null, 0) && n * (COLOR && /premium/i.test(S.ink) ? .002347 : CREAM ? .0025 : .002252);
    say([`PAGES: ${n}`, `WORDS: ${words}`, `SIZE: ${TW} x ${TH} inches, ${S.ink}, ${S.paper} paper, with bleed`, `SPINE: ${sp.toFixed(3)} inches${(sp - .125) * 72 / .74 >= 7.5 && n >= 80 ? '' : '. Too thin for words, which is normal for a short book'}`, 'CHAPTERS: ' + chapters.map(c => `${c.title} (page ${c.page})`).join(' | '), '', ...(justKindle ? ['KINDLE ONLY: the 24-page minimum is for paperbacks, so it does not count here', ''] : n < 24 ? [] : [...money(n), '']), problems.length ? 'FIX THESE' : 'NOTHING TO FIX', ...problems.map(x => '  - ' + x), ...(look.length ? ['', 'LOOK AT THESE'] : []), ...[...new Set(look)].map(x => '  - ' + x)].join('\n'));
  }
} else if (mode === 'cover-check') { const keep = problems.filter(x => /font|book\.txt is missing/.test(x)); problems.length = 0; problems.push(...keep); root.className = 'covers'; await wrap('proof'); await develop(); say([...(problems.length ? ['FIX THESE', ...problems.map(x => '  - ' + x)] : []), ...look.filter(x => !/back-cover\.txt yet/.test(x)).map(x => '  - ' + x)].join('\n') || 'Nothing wrong with the cover.');
} else if (['cover-art', 'cover', 'cover-see'].includes(mode)) {
  root.className = 'covers'; const what = mode === 'cover-art' ? 'art-only' : mode === 'cover' ? 'type-only' : 'see', all = await wrap(what); await develop();
  const W = all.offsetWidth, H = TH * IN + 2 * BLEED * IN, wide = (TW * 2 + spine() + 2 * BLEED);
  if (mode === 'cover') { // the art goes in as one flat picture, and the words stay sharp on top
    const im = new Image(); await open(im, address('checks/cover-art.png')).catch(() => problems.push('checks/cover-art.png is missing.')); const k = im.naturalWidth / (Number(ask.get('window')) || 1900), c = document.createElement('canvas'); c.width = Math.round(wide * IN * k); c.height = Math.round((TH + 2 * BLEED) * IN * k); c.getContext('2d').drawImage(im, 0, 0);
    const flat = new Image(); await open(flat, c.toDataURL('image/jpeg', .94)); flat.className = 'flat'; flat.style.cssText = `width:${wide}in;height:${TH + 2 * BLEED}in`; all.prepend(flat); all.style.width = wide + 'in'; style(`@page{size:${Math.round(wide * 300) / 300}in ${TH + 2 * BLEED}in;margin:0}`);
  }
  if (mode === 'cover-see') { root.classList.add('see'); const k = Math.min(1360 / W, 900 / H); all.style.transform = `scale(${k})`; all.style.transformOrigin = '0 0'; all.style.left = 20 + (1360 - W * k) / 2 + 'px'; all.style.top = 20 + (900 - H * k) / 2 + 'px'; }
} else if (mode === 'kindle-cover') { root.className = 'covers'; await front(1600, 2560, 0); await develop(); }
else if (mode === 'my-book') { // what it'll look like on a table
  root.className = 'covers table'; const k = .78, w = TW * IN * k, h = TH * IN * k, f = await front(TW * IN, TH * IN, 0); await develop();
  const scene = make(`<div class="scene"><div class="stand" style="width:${w}px;height:${h}px"><div class="face"></div><div class="pages3"></div><div class="floor3"></div></div><div class="stamp"><div class="shop"><div class="tiny"></div><p>How it looks<br>in a search</p></div></div></div>`); root.append(scene); f.style.transform = `scale(${k})`; f.style.transformOrigin = '0 0'; const copy = f.cloneNode(true); scene.querySelector('.face').append(f); copy.style.transform = `scale(${150 / (TH * IN)})`; scene.querySelector('.tiny').style.width = 150 * TW / TH + 'px'; scene.querySelector('.tiny').append(copy);
} else if (mode === 'plan' || mode === 'plan-check') { // everything about the book on one page, before it's written
  root.className = 'covers plan'; const keep = problems.filter(x => /font|book\.txt is missing/.test(x)); problems.length = 0; problems.push(...keep); await planPage();
  if (mode === 'plan-check') say(problems.length ? 'FIX THESE\n' + problems.map(x => '  - ' + x).join('\n') : 'The plan is on one page.');
} else if (mode === 'kindle') { await gather(); const file = await kindle(); if (problems.length) say('PROBLEMS\n' + problems.join('\n')); else say(b64(file)); }
document.documentElement.dataset.done = '1';
})().catch(e => { document.body.innerHTML = ''; const p = document.createElement('pre'); p.textContent = '\n=====BEGIN=====\nSTOPPED: ' + (e && e.stack || e) + '\n=====END=====\n'; document.body.append(p); });
