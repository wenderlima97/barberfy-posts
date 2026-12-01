// Biblioteca de motion da Barberfy: tudo é função do tempo t (determinístico, quadro a quadro)
const W = 1080, H = 1920;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, p) => a + (b - a) * p;
const E = {
  lin: p => p,
  out3: p => 1 - Math.pow(1 - p, 3),
  out5: p => 1 - Math.pow(1 - p, 5),
  inOut3: p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2,
  in3: p => p * p * p,
  back: p => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); },
  expo: p => p === 1 ? 1 : 1 - Math.pow(2, -10 * p),
};
const tw = (t, t0, t1, e = E.out3) => e(clamp((t - t0) / (t1 - t0)));
const $ = (tag, cls, parent, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; (parent || document.getElementById('stage')).appendChild(e); return e; };
const css = (e, o) => { for (const k in o) e.style[k] = o[k]; };
const show = (e, v) => { e.style.display = v ? '' : 'none'; };

// ruído de filme determinístico
let grainCtx, grainBuf;
function grainInit(stage) {
  const c = $('canvas', 'grain', stage); c.width = 360; c.height = 640; grainCtx = c.getContext('2d');
  grainBuf = grainCtx.createImageData(360, 640);
}
function grain(t, alpha) {
  let s = Math.floor(t * 30) * 7919 + 13; const d = grainBuf.data;
  for (let i = 0; i < d.length; i += 4) { s = (s * 1103515245 + 12345) & 0x7fffffff; const v = (s >> 16) & 255; d[i] = d[i + 1] = d[i + 2] = v; d[i + 3] = 255; }
  grainCtx.putImageData(grainBuf, 0, 0); grainCtx.canvas.style.opacity = alpha;
}

// título cinético: linhas -> palavras com máscara
function makeTitle(parent, lines, cls = 'ttl') {
  const box = $('div', cls, parent); const words = [];
  lines.forEach(l => { const ln = $('div', 'ln', box); l.split(' ').forEach(w => { const m = $('span', 'm', ln); const s = $('span', 'w', m, w); words.push(s); }); });
  return { box, words };
}
function animTitle(T, t, t0, stagger = .07, dur = .55, outAt = null) {
  T.words.forEach((w, i) => {
    const p = tw(t, t0 + i * stagger, t0 + i * stagger + dur, E.out5);
    let y = (1 - p) * 115, bl = (1 - p) * 10, o = 1;
    if (outAt != null) { const q = tw(t, outAt + i * .03, outAt + i * .03 + .35, E.in3); y -= q * 115; bl += q * 8; }
    w.style.transform = `translateY(${y}%) skewY(${(1 - p) * 6}deg)`; w.style.filter = bl > .2 ? `blur(${bl}px)` : 'none'; w.style.opacity = o;
  });
}
// anel que se desenha
function ring(parent, x, y, w, h, r = 18, color = '#0A0A0A', sw = 6) {
  const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); parent.appendChild(s);
  s.setAttribute('class', 'ring'); css(s, { left: (x - 20) + 'px', top: (y - 20) + 'px', width: (w + 40) + 'px', height: (h + 40) + 'px' });
  const rc = document.createElementNS(s.namespaceURI, 'rect'); s.appendChild(rc);
  Object.entries({ x: 20, y: 20, width: w, height: h, rx: r, fill: 'none', stroke: color, 'stroke-width': sw, 'stroke-linecap': 'round', pathLength: 100 }).forEach(([k, v]) => rc.setAttribute(k, v));
  rc.style.strokeDasharray = '100 100'; return { s, rc };
}
function animRing(R, t, t0, t1, out = null) {
  const p = tw(t, t0, t1, E.inOut3); R.rc.style.strokeDashoffset = 100 - p * 100;
  const pulse = t > t1 ? Math.sin((t - t1) * 6) * .5 + .5 : 0;
  R.s.style.opacity = (p > 0 ? 1 : 0) * (out ? 1 - tw(t, out, out + .3) : 1); R.s.style.filter = `drop-shadow(0 0 ${6 + pulse * 10}px rgba(0,0,0,.25))`;
}
// cursor com toque
function cursor(parent) {
  const c = $('div', 'cur', parent, `<svg viewBox="0 0 40 40" width="74" height="74"><path d="M8 4 L8 32 L15 25 L20 37 L25 35 L20 23 L30 23 Z" fill="#0A0A0A" stroke="#fff" stroke-width="2.5" stroke-linejoin="round"/></svg>`);
  const r1 = $('div', 'rip', parent), r2 = $('div', 'rip', parent); return { c, r1, r2 };
}
function animCursor(C, t, path, taps) {
  // path: [[t,x,y],...]
  let x = path[0][1], y = path[0][2];
  for (let i = 0; i < path.length - 1; i++) { const [ta, xa, ya] = path[i], [tb, xb, yb] = path[i + 1]; if (t >= ta) { const p = tw(t, ta, tb, E.inOut3); x = lerp(xa, xb, p); y = lerp(ya, yb, p); } }
  const vis = t >= path[0][0] - .2 && t <= path[path.length - 1][0] + .6;
  let sc = 1; taps.forEach(tp => { if (t > tp - .08 && t < tp + .25) sc = 1 - .22 * Math.sin(clamp((t - tp + .08) / .33) * Math.PI); });
  css(C.c, { transform: `translate(${x - 14}px,${y - 6}px) scale(${sc})`, opacity: vis ? tw(t, path[0][0] - .2, path[0][0]) * (1 - tw(t, path[path.length - 1][0] + .3, path[path.length - 1][0] + .6)) : 0 });
  [C.r1, C.r2].forEach((r, k) => {
    let o = 0, s = 0; taps.forEach(tp => { const q = (t - tp - k * .1) / .55; if (q > 0 && q < 1) { o = (1 - q) * .55; s = .2 + E.out3(q) * 1.6; } });
    css(r, { transform: `translate(${x - 60}px,${y - 60}px) scale(${s})`, opacity: o });
  });
}
const brl = v => 'R$ ' + v.toFixed(2).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, '.');
