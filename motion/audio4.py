#!/usr/bin/env python3
"""v4: som sóbrio e premium. Sem notas melódicas nos efeitos, sem trap.
Trilha: drone escuro em quintas, ar filtrado, pulso grave abafado e textura de cliques secos.
Efeitos: ar, cliques secos, graves macios, texturas.
Uso: python3 audio4.py timeline.json com_trilha.wav so_efeitos.wav"""
import json, sys, numpy as np
from scipy import signal
from scipy.io import wavfile
SR = 48000
tl = json.load(open(sys.argv[1])); TOT = tl['total']; N = int((TOT + 1.0) * SR)
rng = np.random.default_rng(11)
def T(d): return np.arange(int(d * SR)) / SR
def bf(x, kind, f, o=2):
    f = np.atleast_1d(f) / (SR / 2); b, a = signal.butter(o, f if len(f) > 1 else f[0], kind); return signal.lfilter(b, a, x)
def nz(d): return rng.standard_normal(int(d * SR))
def put(buf, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= buf.shape[1]: return
    if i < 0: x = x[-i:]; i = 0
    x = x[:buf.shape[1] - i]
    if np.ndim(pan) == 0: l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    else: p = pan[:len(x)]; l = np.cos((p + 1) * np.pi / 4); r = np.sin((p + 1) * np.pi / 4)
    buf[0, i:i + len(x)] += x * g * l * 1.41; buf[1, i:i + len(x)] += x * g * r * 1.41
def sweep(x, f0, f1, q=.4):
    out = np.zeros_like(x); n = len(x); blk = 256
    for i in range(0, n, blk):
        fc = f0 * (f1 / f0) ** (i / max(1, n)); lo = max(40, fc * (1 - q)); hi = min(fc * (1 + q), SR / 2 - 200)
        b, a = signal.butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); out[i:i + blk] = signal.lfilter(b, a, x[i:i + blk])
    return out
def verb(st, wet=.35, d=2.8, damp=5500):
    out = np.zeros_like(st)
    for c in range(2):
        n = int(d * SR); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * (5.5 / d)); ir = bf(ir, 'low', damp); ir[:int(.02 * SR)] = 0
        out[c] = signal.fftconvolve(st[c], ir)[:st.shape[1]]
    out *= (np.max(np.abs(st)) + 1e-9) / (np.max(np.abs(out)) + 1e-9)
    return st * (1 - wet) + out * wet
def lp_sweep(x, f0, f1):  # passa-baixa que abre/fecha ao longo do trecho
    out = np.zeros_like(x); n = len(x); blk = 512; zi = None
    for i in range(0, n, blk):
        fc = f0 * (f1 / f0) ** (i / max(1, n)); b, a = signal.butter(2, min(fc, SR / 2 - 300) / (SR / 2), 'low')
        out[i:i + blk] = signal.lfilter(b, a, x[i:i + blk])
    return out

# ================= efeitos
def mark():  # passada curta de ar, tipo marcador deslizando no papel
    d = .16; t = T(d); x = sweep(nz(d), 2200, 6500, .5) * np.sin(np.pi * t / d) ** 1.5; return x * .6
def data(d=1.0):  # textura granular digital, discreta (grãos de ruído, sem tom)
    out = np.zeros(int(d * SR)); k = 0; tt = 0.0
    while tt < d - .03:
        g = bf(nz(.012), 'band', [3000 + rng.random() * 5000, 12000]) * np.hanning(int(.012 * SR)); i = int(tt * SR)
        out[i:i + len(g)] += g * (.4 + .6 * rng.random()); tt += .018 + rng.random() * .03; k += 1
    env = np.minimum(1, np.arange(len(out)) / SR / .1) * np.minimum(1, (d - np.arange(len(out)) / SR) / .3)
    return out * env * .5
def thud():  # grave macio de cinema, sem estalo
    d = 1.2; t = T(d); f = 38 + 22 * np.exp(-t * 6)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2) * np.minimum(1, t / .012)
    body = bf(nz(d), 'low', 180) * np.exp(-t * 14) * .5
    return (x + body) * .8
def rev_air(d=.7):  # ar em reverso que puxa para o corte
    t = T(d); x = sweep(nz(d), 400, 4000, .7) * (t / d) ** 3; return x * 1.1
def zoom():
    return rev_air(.75)
def whoosh(d=.6):  # passagem de ar grave, filtrada
    t = T(d); x = sweep(nz(d), 180, 1400, .9) * np.sin(np.pi * t / d) ** 2
    return bf(x, 'low', 2500) * 1.6
def focus():  # servo de lente: zumbido curto e baixo de motor + cliques
    d = .22; t = T(d); m = np.sign(np.sin(2 * np.pi * (180 + 60 * t / d) * t)) * .25
    x = bf(m + nz(d) * .3, 'band', [900, 4000]) * np.sin(np.pi * t / d) ** .8
    return x * .22
def tick():  # clique seco de interface
    d = .03; t = T(d); x = bf(nz(d), 'band', [2500, 9000]) * np.exp(-t * 400)
    return x * .9 + np.sin(2 * np.pi * 90 * t) * np.exp(-t * 120) * .25
def keyc():  # tecla seca, macia
    d = .06; t = T(d); x = bf(nz(d), 'band', [1500, 6000]) * np.exp(-t * 180) + bf(nz(d), 'low', 300) * np.exp(-t * 90) * .5
    return x * .7
def riser(d):  # tensão: ar subindo + ronco grave crescente (sem tom)
    t = T(d); a = sweep(nz(d), 300, 6000, .5) * (t / d) ** 2
    r = bf(nz(d), 'low', 120) * (t / d) ** 1.5 * 2
    return (a * .8 + r) * .6
def logo():  # florescer grave + ar reverso + brilho metálico inarmônico bem baixo
    d = 3.2; t = T(d)
    sub = np.sin(2 * np.pi * 41 * t) * np.minimum(1, t / .02) * np.exp(-t * 1.1) * .7
    metal = np.zeros(len(t))
    for f, a in ((1173, 1), (1627, .7), (2311, .5), (3089, .35), (4421, .25)):
        metal += np.sin(2 * np.pi * f * t + rng.random() * 6) * a * np.exp(-t * (1.2 + f / 3000))
    metal = metal * np.minimum(1, t / .08) * .045
    air = bf(nz(d), 'band', [4000, 14000]) * np.exp(-t * 2.2) * .08
    return sub + metal + air
def msg():  # pop abafado, sem tom
    d = .09; t = T(d); x = bf(nz(d), 'low', 900) * np.exp(-t * 70) + np.sin(2 * np.pi * np.cumsum(220 - 120 * t / d) / SR) * np.exp(-t * 60) * .4
    return x * .7

fx = np.zeros((2, N))
for e in tl['events']:
    ty, t = e['type'], e['t']; pan = e.get('pan', 0.0)
    if ty == 'mark': put(fx, mark(), t, .35, rng.uniform(-.3, .3))
    elif ty == 'data': put(fx, data(e.get('d', 1.0)), t, .5, np.sin(np.linspace(0, 7, int(e.get('d', 1.0) * SR))) * .5)
    elif ty == 'zoom': x = zoom(); put(fx, x, t - len(x) / SR, .75)
    elif ty == 'hit': put(fx, thud(), t, .9)
    elif ty == 'whoosh':
        d = e.get('d', .6); x = whoosh(d); pp = np.linspace(pan - .6, pan + .6, len(x)).clip(-1, 1)
        put(fx, x, t - d * .5, .7, pp)
    elif ty == 'focus': put(fx, focus(), t, .55, pan)
    elif ty == 'tick': put(fx, tick(), t, .6, pan)
    elif ty == 'type': put(fx, keyc(), t, .6, .15)
    elif ty == 'riser': put(fx, riser(e['d']), t, .55)
    elif ty == 'logo': put(fx, logo(), t, 1.0); x = rev_air(1.0); put(fx, x, t - 1.0, .5)
    elif ty == 'msg': put(fx, msg(), t, .7, pan)
fx = verb(fx, .22, 1.8, 6000)

# ================= trilha (bed): sem melodia
bed = np.zeros((2, N)); tt = np.arange(N) / SR
root = 73.42  # Ré grave
dr = np.zeros(N)
for f, a in ((root, 1), (root * 1.5, .55), (root * 2, .45), (root * 3, .18), (root * 2.25 * 2, .08)):
    for det in (.996, 1.0, 1.004):
        dr += np.sin(2 * np.pi * f * det * tt + rng.random() * 6) * a
dr = dr / 6 * (1 + .25 * np.sin(2 * np.pi * .11 * tt))
dr = lp_sweep(dr, 900, 1600)
bed[0] += dr * .5; bed[1] += np.roll(dr, int(.011 * SR)) * .5
air_bed = sweep(nz(TOT + 1), 600, 3000, .8) * (.6 + .4 * np.sin(2 * np.pi * .07 * tt[:int((TOT + 1) * SR)]))
put(bed, air_bed * .08, 0, 1, .2); put(bed, sweep(nz(TOT + 1), 700, 2600, .8) * .08, 0, 1, -.2)
# pulso abafado (batida de coração lenta, 90 bpm, grave e redondo) entra aos 3s
beat = 60 / 90; t0 = 3.0
k = 0
while t0 + k * beat < TOT:
    tb = t0 + k * beat; d = .5; x = T(d)
    p = np.sin(2 * np.pi * np.cumsum(46 + 25 * np.exp(-x * 30)) / SR) * np.exp(-x * 7) * np.minimum(1, x / .006)
    put(bed, p, tb, .55 if k % 2 == 0 else .3)
    # textura seca de cliques no contratempo (bem baixa)
    put(bed, tick() * .5, tb + beat / 2, .12, .4 if k % 2 else -.4)
    k += 1
bed = verb(bed, .35, 3.5, 3000)
bed *= np.clip(tt / 1.5, 0, 1)[None, :]

def finish(mix, path):
    end = int((TOT + .2) * SR); fo = int(1.4 * SR); mix = mix[:, :end].copy(); mix[:, end - fo:end] *= np.linspace(1, 0, fo) ** 1.5
    mix = np.tanh(mix * 1.05) / np.tanh(1.05); mix /= np.max(np.abs(mix)) + 1e-9; mix *= .9
    wavfile.write(path, SR, (mix.T * 32767).astype(np.int16))
finish(bed * .5 + fx, sys.argv[2])
finish(fx, sys.argv[3])
print('audio ok', TOT)
