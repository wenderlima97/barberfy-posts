#!/usr/bin/env python3
"""Trilha fluida (piano elétrico, pad, baixo suave, shaker) e efeitos leves, tudo sintetizado.
Uso: python3 audio3.py timeline.json saida.wav"""
import json, sys, numpy as np
from scipy import signal
from scipy.io import wavfile
SR = 48000
tl = json.load(open(sys.argv[1])); TOT = tl['total']; N = int((TOT + 1.0) * SR)
rng = np.random.default_rng(5)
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
        fc = f0 * (f1 / f0) ** (i / max(1, n)); lo = max(60, fc * (1 - q)); hi = min(fc * (1 + q), SR / 2 - 200)
        b, a = signal.butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); out[i:i + blk] = signal.lfilter(b, a, x[i:i + blk])
    return out
def verb(st, wet=.35, d=2.8, damp=5500):
    out = np.zeros_like(st)
    for c in range(2):
        n = int(d * SR); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * (5.5 / d)); ir = bf(ir, 'low', damp); ir[:int(.02 * SR)] = 0
        y = signal.fftconvolve(st[c], ir)[:st.shape[1]]; out[c] = y
    out *= (np.max(np.abs(st)) + 1e-9) / (np.max(np.abs(out)) + 1e-9)
    return st * (1 - wet) + out * wet
# ---------- instrumentos
def epiano(f, d, vel=1.0):
    t = T(d); idx = 1.6 * np.exp(-t * 3.5) * vel
    m = np.sin(2 * np.pi * f * 1.0 * t) * idx
    x = np.sin(2 * np.pi * f * t + m) + .3 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 4)
    env = np.minimum(1, t / .004) * np.exp(-t * 1.1); trem = 1 + .12 * np.sin(2 * np.pi * 4.5 * t)
    return x * env * trem * .22 * vel
def pad(fs, d):
    t = T(d); x = np.zeros(len(t))
    for f in fs:
        for det in (.993, 1.0, 1.007): x += 2 * ((t * f * det + rng.random()) % 1) - 1
    x = bf(x, 'low', 1100); e = np.minimum(1, t / 1.2) * np.minimum(1, (d - t) / 1.0)
    return x * e / (len(fs) * 3) * .5
def sub(f, d):
    t = T(d); return np.sin(2 * np.pi * f * t) * np.minimum(1, t / .03) * np.exp(-t * .9) * .5
def shaker():
    t = T(.08); return bf(nz(.08), 'band', [5000, 12000]) * np.exp(-t * 60) * (np.minimum(1, t / .01))
def softkick():
    t = T(.35); return np.sin(2 * np.pi * np.cumsum(48 + 70 * np.exp(-t * 25)) / SR) * np.exp(-t * 9) * .55
def snap():
    t = T(.25); return bf(nz(.25), 'band', [1500, 5000]) * np.exp(-t * 35) * .5 + np.sin(2 * np.pi * 1200 * t) * np.exp(-t * 80) * .15
# ---------- efeitos
def swish(d=.7, up=True):
    x = sweep(nz(d), 500 if up else 5000, 5500 if up else 500, .5); t = np.linspace(0, 1, len(x)); return x * np.sin(np.pi * t) ** 2 * 1.3
def air(d=2.0):
    t = T(d); x = sweep(nz(d), 300, 2500, .6) * np.sin(np.pi * t / d) ** 2; return x * .9
def glass():
    t = T(.6); x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((2093, 9), (3136, 12), (4186, 16))) * .3
    return x + bf(nz(.6), 'high', 6000) * np.exp(-t * 200) * .5 + np.sin(2 * np.pi * 180 * t) * np.exp(-t * 40) * .35
def keyc():
    t = T(.07); return bf(nz(.07), 'band', [2500, 8000]) * np.exp(-t * 160) * .6
SCALE = [523.3, 587.3, 659.3, 784.0, 880.0, 1046.5, 1174.7]
def pluck(n):
    f = SCALE[n % len(SCALE)]; t = T(.9); x = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + .4 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 22)
    return x * .45
def chime():
    t = T(2.4); x = np.zeros(len(t))
    for i, f in enumerate([1046.5, 1318.5, 1568.0, 2093.0]):
        tt = np.clip(t - i * .07, 0, None); x += np.sin(2 * np.pi * f * tt + 2 * np.exp(-tt * 3) * np.sin(2 * np.pi * f * 1.4 * tt)) * np.exp(-tt * 2.2) * (t >= i * .07)
    return x * .18
def shimmer(d=2.0):
    t = T(d); x = np.zeros(len(t)); notes = [1568, 2093, 2349, 2637, 3136, 3520]
    for i, f in enumerate(notes):
        tt = np.clip(t - i * .06, 0, None); x += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 3) * (t >= i * .06)
    return x * .07 * np.minimum(1, t / .02)
def bloom(d=1.4):
    t = T(d); rev = sweep(nz(d), 300, 3000, .5) * (t / d) ** 3 * .6
    s = np.sin(2 * np.pi * 55 * t) * (t / d) ** 2 * .5
    tail = np.zeros(int(1.2 * SR)); tt = np.arange(len(tail)) / SR; tail = np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 2.5) * .5
    return np.concatenate([rev + s, tail])
def rise(d):
    t = T(d); x = sweep(nz(d), 300, 7000, .3) * (t / d) ** 2 * .7
    x += np.sin(2 * np.pi * np.cumsum(220 * 2 ** (2 * t / d)) / SR) * (t / d) ** 2 * .12; return x
def passby(d=.8):
    x = sweep(nz(d), 800, 3000, .5); t = np.linspace(0, 1, len(x)); return x * np.exp(-((t - .55) * 4) ** 2) * 1.4
def swirl(d=.8):
    t = T(d); x = sweep(nz(d), 1200, 6000, .3) * np.sin(np.pi * t / d) ** 2
    x += np.sin(2 * np.pi * np.cumsum(600 + 900 * t / d) / SR) * np.sin(np.pi * t / d) ** 2 * .08; return x
def bell():
    t = T(3.5); x = np.zeros(len(t))
    for f, a in ((261.6, 1), (392.0, .7), (523.3, .6), (659.3, .4)):
        x += np.sin(2 * np.pi * f * t + 3 * np.exp(-t * 2) * np.sin(2 * np.pi * f * 3.5 * t)) * np.exp(-t * 1.2) * a
    return x * .16 + np.sin(2 * np.pi * 65.4 * t) * np.exp(-t * 1.5) * .35
def sparkle():
    out = np.zeros(int(1.2 * SR))
    for k in range(9):
        f = rng.choice([2637, 3136, 3520, 4186, 4699]); t0 = int(rng.uniform(0, .6) * SR); t = T(.4)
        s = np.sin(2 * np.pi * f * t) * np.exp(-t * 14) * .12; out[t0:t0 + len(s)] += s[:len(out) - t0]
    return out
def bubble():
    t = T(.18); return np.sin(2 * np.pi * np.cumsum(400 + 900 * t / .18) / SR) * np.exp(-t * 18) * .5
# ---------- música
M = tl.get('music', {}); m0 = M.get('start', 0); bpm = M.get('bpm', 96); beat = 60 / bpm; bar = 4 * beat
prog = [([174.6, 220.0, 261.6, 329.6], 43.65), ([164.8, 196.0, 246.9, 293.7], 41.2), ([146.8, 174.6, 220.0, 261.6, 329.6], 36.7), ([130.8, 164.8, 196.0, 246.9], 32.7)]
mus = np.zeros((2, N)); perc = np.zeros((2, N))
nb = int((TOT - m0) / bar) + 2
for b in range(nb):
    t0 = m0 + b * bar; ch, root = prog[b % 4]
    put(mus, pad(ch, bar + 1.2), t0, .8)
    put(mus, sub(root * 2, bar * .95), t0, .9); put(mus, sub(root * 2, beat * 1.5), t0 + beat * 2.5, .5)
    for k, (off, v) in enumerate(((0, 1), (1.5, .7), (2.5, .8), (3.25, .6))):  # acordes sincopados
        for j, f in enumerate(ch): put(mus, epiano(f * 2, beat * 2, v), t0 + off * beat + j * .012, .55, (j - 1.5) * .25)
    mel = [ch[-1] * 2, ch[-2] * 2, ch[-1] * 2.25 if b % 2 else ch[-3] * 2]
    for k, f in enumerate(mel): put(mus, epiano(f * 2, beat * 1.5, .7), t0 + (k * 1.25 + .5) * beat, .35, .3)
t = m0 + bar  # percussão entra no 2º compasso
while t < TOT:
    for s16 in range(4):
        sw = .02 if s16 % 2 else 0; put(perc, shaker(), t + s16 * beat / 4 + sw, .22 if s16 % 2 else .14, .35)
    i = int(round((t - m0) / beat))
    if i % 4 in (1, 3): put(perc, snap(), t, .55, -.15)
    if i % 4 == 0: put(perc, softkick(), t, .7)
    t += beat
music = verb(mus, .3, 3.2) + verb(perc, .18, 1.2)
music *= np.clip((np.arange(N) / SR - m0) / 1.2, 0, 1)
# ---------- efeitos
fx = np.zeros((2, N))
for e in tl['events']:
    ty, t = e['type'], e['t']; pan = e.get('pan', 0.0)
    if ty == 'swish':
        x = swish(e.get('d', .7), e.get('up', True)); pp = np.linspace(-.7, .7, len(x)) * (1 if pan >= 0 else -1) if pan == 0 else pan
        put(fx, x, t - len(x) / SR * .5, .55, pp)
    elif ty == 'air': put(fx, air(), t, .35)
    elif ty == 'glass': put(fx, glass(), t, .6, pan)
    elif ty == 'key': put(fx, keyc(), t, .5, pan)
    elif ty == 'pluck': put(fx, pluck(e.get('n', 0)), t, .55, ((e.get('n', 0) % 3) - 1) * .4)
    elif ty == 'chime': put(fx, chime(), t, .7)
    elif ty == 'shimmer': put(fx, shimmer(), t, .8)
    elif ty == 'bloom': b = bloom(); put(fx, b, t - 1.4, .6)
    elif ty == 'rise': put(fx, rise(e['d']), t, .45)
    elif ty == 'pass': x = passby(); put(fx, x, t - .45, .6, np.linspace(-.9, .9, len(x)))
    elif ty == 'swirl': x = swirl(e.get('d', .8)); put(fx, x, t, .45, np.sin(np.linspace(0, 6 * np.pi, len(x))) * .8)
    elif ty == 'bell': put(fx, bell(), t, .8)
    elif ty == 'sparkle': x = sparkle(); put(fx, x, t, .7, np.sin(np.linspace(0, 9, len(x))) * .6)
    elif ty == 'bubble': put(fx, bubble(), t, .6, pan)
fx = verb(fx, .3, 2.2, 7000)
mix = music * .55 + fx
end = int((TOT + .2) * SR); fo = int(1.4 * SR); mix[:, end - fo:end] *= np.linspace(1, 0, fo) ** 1.5; mix = mix[:, :end]
mix = np.tanh(mix * 1.1) / np.tanh(1.1); mix /= np.max(np.abs(mix)) + 1e-9; mix *= .9
wavfile.write(sys.argv[2], SR, (mix.T * 32767).astype(np.int16)); print('audio ok', round(mix.shape[1] / SR, 1), 's')
