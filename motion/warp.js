// Desacelera a composição: segs = [[c0, c1, fator]] em tempo de composição; fator = segundos de vídeo por segundo de composição.
// Fora dos trechos usa "base". Reescreve render(t), TIMELINE.total e os tempos dos eventos de som.
function installWarp(segs, base) {
  const rate = c => { for (const s of segs) if (c >= s[0] && c < s[1]) return s[2]; return base; };
  const dt = 1 / 1200, CT = window.TIMELINE.total, C = [0], O = [0]; let c = 0, o = 0;
  while (c < CT - 1e-9) { o += rate(c + dt / 2) * dt; c += dt; C.push(c); O.push(o); }
  const outOf = cc => O[Math.min(O.length - 1, Math.max(0, Math.round(cc / dt)))];
  const compOf = t => { let lo = 0, hi = O.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (O[m] < t) lo = m + 1; else hi = m; } return C[lo]; };
  window.__outOf = outOf; window.__compOf = compOf;
  const R = window.render; const TOT = O[O.length - 1];
  window.render = t => { window.__T = t; R(compOf(t)); const b = document.querySelector('.bar'); if (b) b.style.width = (t / TOT * 1080) + 'px'; };
  window.TIMELINE.events.forEach(e => { const t0 = e.t; e.t = +outOf(t0).toFixed(3); if (e.d) e.d = +(outOf(t0 + e.d) - outOf(t0)).toFixed(3); });
  window.TIMELINE.total = Math.round(TOT * 10) / 10; window.TIMELINE.warp = { segs, base };
}
