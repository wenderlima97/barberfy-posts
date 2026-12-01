// Motion v4: cinematográfico. Nada de texto cortado na borda: textos entram e saem dentro do quadro.
const sp4 = (t, t0, dur = .9) => { const p = clamp((t - t0) / dur); return p <= 0 ? 0 : p >= 1 ? 1 : 1 - Math.exp(-5 * p) * Math.cos(5.5 * p); };
// texto com caixa marcadora: a caixa cresce, o texto aparece, a caixa recolhe
function marker(parent, lines, o) {
  const box = $('div', 'mk', parent); css(box, { left: o.x + 'px', top: o.y + 'px', fontSize: o.size + 'px' });
  const ls = lines.map(l => { const r = $('div', 'mk-ln', box); const tx = $('span', 'mk-t', r, l); const bx = $('span', 'mk-b', r); css(tx, { color: o.color }); css(bx, { background: o.box }); return { r, tx, bx }; });
  return { box, ls };
}
function animMarker(M, t, t0, st = .14, outAt = null) {
  M.ls.forEach((l, i) => {
    const a = t0 + i * st; const g = tw(t, a, a + .28, E.inOut3), r = tw(t, a + .3, a + .6, E.inOut3);
    l.bx.style.transform = `scaleX(${g - r})`; l.bx.style.transformOrigin = r > 0 ? 'right center' : 'left center';
    if (r > 0) l.bx.style.transform = `scaleX(${1 - r})`;
    let o = t > a + .28 ? 1 : 0, b = 0, y = 0;
    if (outAt != null) { const q = tw(t, outAt + i * .05, outAt + i * .05 + .35, E.in3); o *= 1 - q; b = q * 14; y = -q * 30; }
    css(l.tx, { opacity: o, filter: b > .3 ? `blur(${b}px)` : 'none', transform: `translateY(${y}px)` });
    if (outAt != null && t > outAt) l.bx.style.opacity = 0;
  });
}
// bokeh: quadrados desfocados em profundidade (sempre dentro do quadro com margem)
function bokeh(parent, n, seed, light) {
  const a = []; let s = seed; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  for (let i = 0; i < n; i++) { const e = $('div', 'bk', parent); const z = r(); a.push({ e, x: 80 + r() * 920, y: 120 + r() * 1680, z, sz: 20 + z * 70, ph: r() * 6 });
    css(e, { background: light ? `rgba(10,10,10,${.05 + z * .06})` : `rgba(239,239,239,${.05 + z * .12})`, filter: `blur(${(1 - z) * 2 + z * 12}px)` }); }
  return a;
}
function animBokeh(a, t, camX = 0, camY = 0) { a.forEach(p => { const k = .3 + p.z * 1.4; css(p.e, { width: p.sz + 'px', height: p.sz + 'px', transform: `translate(${p.x + camX * k + Math.sin(t * .4 + p.ph) * 20}px,${p.y + camY * k + Math.cos(t * .3 + p.ph) * 26 - t * 12 * k}px) rotate(${p.ph * 30 + t * 6}deg)` }); }); }
// holofote: escurece tudo menos um retângulo (com morph entre alvos)
function spot(parent) { const h = $('div', 'spot', parent); const lb = $('div', 'spot-lb', parent); return { h, lb }; }
function animSpot(S, t, keys) {
  // keys: [t, x, y, w, h, label, labelX, labelY, align]
  let cur = null, nxt = null; for (let i = 0; i < keys.length; i++) { if (t >= keys[i][0]) { cur = keys[i]; nxt = keys[i + 1]; } }
  if (!cur || cur[5] === null && (!nxt || t < nxt[0])) { css(S.h, { opacity: 0 }); css(S.lb, { opacity: 0 }); if (!cur || cur[5] === null) return; }
  const prev = keys[keys.indexOf(cur) - 1]; const p = prev ? tw(t, cur[0], cur[0] + .55, E.inOut3) : 1;
  const L = (i) => prev && prev[5] !== null ? lerp(prev[i], cur[i], p) : cur[i];
  const on = cur[5] === null ? 1 - tw(t, cur[0], cur[0] + .4) : (prev && prev[5] !== null ? 1 : tw(t, cur[0], cur[0] + .4));
  const src = cur[5] === null ? prev : cur;
  css(S.h, { opacity: on, left: (cur[5] === null ? prev[1] : L(1)) + 'px', top: (cur[5] === null ? prev[2] : L(2)) + 'px', width: (cur[5] === null ? prev[3] : L(3)) + 'px', height: (cur[5] === null ? prev[4] : L(4)) + 'px' });
  if (cur[5] !== null) { const la = tw(t, cur[0] + .25, cur[0] + .6, E.out5); S.lb.textContent = cur[5]; css(S.lb, { opacity: la * on, left: cur[6] + 'px', top: cur[7] + 'px', transform: `translateY(${(1 - la) * 20}px)` + (cur[8] === 'r' ? ' translateX(-100%)' : '') }); }
  else css(S.lb, { opacity: on });
}
// odômetro: colunas de dígitos que rolam
function odometer(parent, text, size) {
  const box = $('div', 'odo', parent); css(box, { fontSize: size + 'px' }); const cols = [];
  [...text].forEach(ch => { if (/\d/.test(ch)) { const w = $('span', 'odo-w', box); const c = $('span', 'odo-c', w); for (let k = 0; k <= 19; k++) $('span', 'odo-d', c, (k % 10)); cols.push({ c, d: +ch }); } else $('span', 'odo-s', box, ch === ' ' ? '&nbsp;' : ch); });
  return { box, cols };
}
function animOdo(O, t, t0, st = .07, dur = 1.3) { O.cols.forEach((c, i) => { const p = tw(t, t0 + i * st, t0 + i * st + dur, E.out5); const target = 10 + c.d; c.c.style.transform = `translateY(${-p * target}em)`; c.c.style.filter = (p > 0 && p < .85) ? `blur(${(1 - p) * 3}px)` : 'none'; }); }
// reflexo que cruza uma superfície
function sheen(el) { const s = $('div', 'sheen', el); return s; }
function animSheen(s, t, t0, dur = 1.1) { const p = tw(t, t0, t0 + dur, E.inOut3); s.style.opacity = p > 0 && p < 1 ? 1 : 0; s.style.transform = `translateX(${lerp(-120, 220, p)}%) skewX(-18deg)`; }
// vazamento de luz
function leak(parent) { return $('div', 'leak', parent); }
function animLeak(l, t, t0, dur = .9) { const p = tw(t, t0, t0 + dur, E.lin); l.style.opacity = Math.sin(p * Math.PI) * .9; l.style.transform = `translate(${lerp(-300, 300, p)}px,${lerp(200, -200, p)}px) scale(${1 + p * .4})`; }
