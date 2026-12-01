// Motion v6: cortinas em lâminas, ondas de toque, peças que saltam da tela, câmera que acompanha, quadrados da marca.
// cortina: n lâminas verticais que cobrem a tela de baixo para cima e depois saem pelo topo
function slices(parent, n = 6, color = '#E6E6E6', edge = '#0A0A0A') {
  const w = $('div', 'slw', parent); css(w, { position: 'absolute', inset: 0, zIndex: 44, pointerEvents: 'none' }); const a = [];
  for (let i = 0; i < n; i++) { const b = $('div', '', w); css(b, { position: 'absolute', top: 0, bottom: 0, left: (i * 1080 / n - 1) + 'px', width: (1080 / n + 2) + 'px', background: color, borderTop: `6px solid ${edge}`, borderBottom: `6px solid ${edge}`, boxSizing: 'border-box' }); a.push(b); }
  return { w, a, n };
}
function animSlices(S, t, t0, cover = .32, hold = .06, st = .045) {
  const end = t0 + cover + hold + cover + st * S.n; S.w.style.display = t >= t0 && t < end + .02 ? '' : 'none'; if (t < t0 || t >= end + .02) return;
  S.a.forEach((b, i) => { const a = t0 + i * st; const g = tw(t, a, a + cover, E.inOut3); const r = tw(t, a + cover + hold, a + 2 * cover + hold, E.inOut3);
    if (r > 0) css(b, { transformOrigin: 'center top', transform: `scaleY(${1 - r})` }); else css(b, { transformOrigin: 'center bottom', transform: `scaleY(${g})` }); });
}
// onda de toque: contornos arredondados que crescem a partir do alvo
function ripple(parent, color = '#0A0A0A') { const a = [0, 1].map(() => { const e = $('div', '', parent); css(e, { position: 'absolute', border: `3px solid ${color}`, borderRadius: '22px', pointerEvents: 'none', zIndex: 27, opacity: 0 }); return e; }); return a; }
function animRipple(R, t, t0, x, y, w, h) { R.forEach((e, i) => { const a = t0 + i * .09; const p = tw(t, a, a + .7, E.out5); const g = 10 + p * 70;
  css(e, { opacity: p > 0 && p < 1 ? (1 - p) * .8 : 0, left: (x - g) + 'px', top: (y - g) + 'px', width: (w + 2 * g) + 'px', height: (h + 2 * g) + 'px', borderRadius: (22 + g * .4) + 'px' }); }); }
// peça que salta da tela: recorte real do elemento sobe em 3D, flutua e volta
function popout(parent, src) { const e = $('div', 'pop', parent); const im = $('img', '', e); im.src = src; css(e, { position: 'absolute', zIndex: 28, borderRadius: '16px', overflow: 'hidden', opacity: 0, transformStyle: 'preserve-3d' }); css(im, { display: 'block', width: '100%', height: '100%' }); return e; }
function animPop(P, t, t0, x, y, w, h, dur = 1.1) {
  const up = sp4(t, t0, .8), dn = tw(t, t0 + dur, t0 + dur + .35, E.inOut3); const k = up * (1 - dn);
  css(P, { left: x + 'px', top: y + 'px', width: w + 'px', height: h + 'px', opacity: t >= t0 && t < t0 + dur + .35 ? 1 : 0,
    transform: `perspective(1400px) translateY(${-k * 46}px) rotateX(${(1 - up) * 18 * (1 - dn)}deg) scale(${1 + k * .32})`,
    boxShadow: `0 ${8 + k * 50}px ${16 + k * 90}px rgba(0,0,0,${.12 + k * .28}), 0 0 0 ${k * 4}px #0A0A0A` });
}
// quadrados da marca: contornos que giram e se expandem a partir de um ponto
function squares(parent, color = '#EFEFEF', n = 3) { return [...Array(n)].map(() => { const e = $('div', '', parent); css(e, { position: 'absolute', border: `2px solid ${color}`, pointerEvents: 'none', opacity: 0 }); return e; }); }
function animSquares(Q, t, t0, cx, cy, base = 220) { Q.forEach((e, i) => { const a = t0 + i * .14; const p = tw(t, a, a + 1.4, E.out5); const s = base * (1 + p * (1.2 + i * .5));
  css(e, { opacity: p > 0 && p < 1 ? Math.sin(p * Math.PI) * .55 : 0, left: (cx - s / 2) + 'px', top: (cy - s / 2) + 'px', width: s + 'px', height: s + 'px', transform: `rotate(${45 + p * (40 + i * 25) * (i % 2 ? -1 : 1)}deg)` }); }); }
// barra de progresso em segmentos (etapas)
function segbar(parent, n, x, y, w, dark = true) { const e = $('div', '', parent); css(e, { position: 'absolute', left: x + 'px', top: y + 'px', width: w + 'px', height: '8px', display: 'flex', gap: '12px' });
  const a = [...Array(n)].map(() => { const s = $('div', '', e); css(s, { flex: 1, borderRadius: '4px', background: dark ? 'rgba(10,10,10,.14)' : 'rgba(239,239,239,.2)', overflow: 'hidden', position: 'relative' }); const f = $('div', '', s); css(f, { position: 'absolute', inset: 0, background: dark ? '#0A0A0A' : '#EFEFEF', transformOrigin: 'left center', transform: 'scaleX(0)' }); return f; }); return { e, a }; }
// digitando: três pontos num balão
function typing(parent, cls) { const b = $('div', 'bub ' + cls, parent, '<span class="dt"></span><span class="dt"></span><span class="dt"></span>'); return b; }
function animTyping(b, t, t0, t1, y) { const on = t >= t0 && t < t1; const a = sp4(t, t0, .6); css(b, { top: y + 'px', opacity: on ? clamp((t - t0) / .12) : 0, transform: `scale(${.6 + .4 * a})` });
  [...b.children].forEach((d, i) => { d.style.transform = `translateY(${-Math.max(0, Math.sin((t - t0) * 9 - i * .9)) * 12}px)`; d.style.opacity = .45 + .55 * Math.max(0, Math.sin((t - t0) * 9 - i * .9)); }); }
