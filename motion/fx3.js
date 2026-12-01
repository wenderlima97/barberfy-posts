// Recursos de motion v3 (fluido): letras com mola, revelação em círculo, contadores, faixas, fundo líquido
const spring = (p, k = 7, d = 4.2) => p <= 0 ? 0 : p >= 1 ? 1 : 1 - Math.exp(-d * p) * Math.cos(k * p);
const sp = (t, t0, dur = .9, k, d) => spring(clamp((t - t0) / dur), k, d);
// letras: cada caractere é um span; sem máscara (nada de corte)
function letters(parent, lines, style = {}) {
  const box = $('div', 'lt', parent); css(box, style); const chars = [];
  lines.forEach(l => { const ln = $('div', 'lt-ln', box); [...l].forEach(ch => { const s = $('span', 'lt-c', ln, ch === ' ' ? '&nbsp;' : ch); chars.push(s); }); });
  return { box, chars };
}
function animLetters(L, t, t0, st = .025, mode = 'rise', outAt = null) {
  L.chars.forEach((c, i) => {
    const p = sp(t, t0 + i * st, .85); const a = clamp((t - t0 - i * st) / .25);
    let y = (1 - p) * 120, r = (1 - p) * (mode === 'rise' ? 14 : -10), s = .6 + .4 * p, o = a, b = (1 - a) * 12;
    if (outAt != null) { const q = tw(t, outAt + i * .012, outAt + i * .012 + .4, E.in3); y -= q * 90; o *= 1 - q; b += q * 10; s *= 1 - q * .2; }
    c.style.transform = `translateY(${y}px) rotate(${r}deg) scale(${s})`; c.style.opacity = o; c.style.filter = b > .3 ? `blur(${b}px)` : 'none';
  });
}
// revelação circular de uma camada inteira
function reveal(layer, t, t0, t1, cx, cy, e = E.inOut3) { const p = tw(t, t0, t1, e); layer.style.clipPath = p >= 1 ? 'none' : `circle(${p * 2300}px at ${cx}px ${cy}px)`; return p; }
// contador
function counter(el, t, t0, t1, to, fmt = brl) { const p = tw(t, t0, t1, E.out5); el.textContent = fmt(to * p); return p; }
// faixa (fita) com texto repetido
function tape(parent, text, dark) {
  const w = $('div', 'tape ' + (dark ? 'tape-d' : 'tape-l'), parent); const inner = $('div', 'tape-i', w, (text + '&nbsp;&nbsp;').repeat(8)); return { w, inner };
}
function animTape(T, t, y, rot, speed, t0, t1, dirIn = 1) {
  const p = tw(t, t0, t0 + .6, E.out5); const q = t1 ? tw(t, t1, t1 + .5, E.in3) : 0;
  css(T.w, { top: y + 'px', transform: `rotate(${rot}deg) translateX(${(1 - p) * dirIn * 1400 - q * dirIn * 1400}px)` });
  T.inner.style.transform = `translateX(${-((t * speed) % 2000) - 200}px)`;
}
// fundo líquido (manchas suaves)
function blobs(parent, n, dark) { const a = []; for (let i = 0; i < n; i++) a.push($('div', 'blob ' + (dark ? 'blob-d' : 'blob-l'), parent)); return a; }
function animBlobs(a, t, s = 0) { a.forEach((b, i) => { const k = i + 1 + s; css(b, { transform: `translate(${540 + Math.sin(t * .35 * k + k) * 420 - 450}px,${960 + Math.cos(t * .27 * k + 2 * k) * 700 - 450}px) scale(${1 + Math.sin(t * .5 + k) * .25})` }); }); }
// contorno de texto em marquise (fundo)
function outlineRows(parent, word, n, size) { const rows = []; for (let i = 0; i < n; i++) { const r = $('div', 'orow', parent, (word + ' ').repeat(6)); css(r, { fontSize: size + 'px', top: (i * size * .95) + 'px' }); rows.push(r); } return rows; }
function animRows(rows, t, sp = 60) { rows.forEach((r, i) => { r.style.transform = `translateX(${(i % 2 ? -1 : 1) * ((t * sp) % 900) - 700}px)`; }); }
// rastro: desenha cópias de um elemento em tempos anteriores
function trail(el, fn, t, n = 5, dt = .025) { if (!el._ghosts) { el._ghosts = []; for (let i = 0; i < n; i++) { const g = el.cloneNode(true); g.classList.add('ghost'); el.parentNode.insertBefore(g, el); el._ghosts.push(g); } } el._ghosts.forEach((g, i) => { const o = fn(t - (i + 1) * dt); g.style.transform = o.transform; g.style.opacity = (o.opacity ?? 1) * (.28 - i * .05) * (o.trail ?? 1); }); const o = fn(t); el.style.transform = o.transform; el.style.opacity = o.opacity ?? 1; }
// brilho que cruza um elemento
function shine(el, t, t0) { const p = clamp((t - t0) / .7); el.style.backgroundImage = p > 0 && p < 1 ? `linear-gradient(110deg,transparent ${p * 140 - 40}%,rgba(255,255,255,.75) ${p * 140 - 25}%,transparent ${p * 140 - 10}%)` : 'none'; }
