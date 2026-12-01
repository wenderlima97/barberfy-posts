#!/usr/bin/env python3
"""Trilha e sound design originais (tudo sintetizado), sincronizados com a timeline do vídeo.
Uso: python3 audio2.py timeline.json saida.wav
timeline: {total, music:{start,bpm,drop}, events:[{type,t,(d)}]}"""
import json, sys, numpy as np
from scipy import signal
from scipy.io import wavfile
SR = 48000
tl = json.load(open(sys.argv[1])); TOT = tl['total']; N = int((TOT + .8) * SR)
rng = np.random.default_rng(11)
def T(d): return np.arange(int(d * SR)) / SR
def filt(x, kind, f, o=2):
    f = np.atleast_1d(f) / (SR / 2); b, a = signal.butter(o, f if len(f) > 1 else f[0], kind); return signal.lfilter(b, a, x)
def noise(d): return rng.standard_normal(int(d * SR))
def put(buf, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= buf.shape[1] or i + len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    x = x[:buf.shape[1] - i]; l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    buf[0, i:i + len(x)] += x * g * l * 1.41; buf[1, i:i + len(x)] += x * g * r * 1.41
def sweep_bp(x, f0, f1, q=0.35):
    out = np.zeros_like(x); n = len(x); blk = 256
    for i in range(0, n, blk):
        fc = f0 * (f1 / f0) ** (i / n); lo = max(40, fc * (1 - q)); hi = min(fc * (1 + q), SR / 2 - 100)
        b, a = signal.butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); out[i:i + blk] = signal.lfilter(b, a, x[i:i + blk])
    return out
def sat(x, k=3): return np.tanh(x * k) / np.tanh(k)
# ---------- instrumentos
def kick(punch=1.0):
    t = T(.5); f = 42 + 160 * np.exp(-t * 32); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 6) + .5 * filt(noise(.5), 'high', 2500) * np.exp(-t * 90) * punch
    return sat(x, 2.2)
def b808(freq, d, glide=None):
    t = T(d); f = np.full(len(t), freq)
    if glide: f = freq * (glide / freq) ** np.clip(t / (d * .6), 0, 1)
    ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(ph) + .25 * np.sin(2 * ph)
    e = np.minimum(1, t / .005) * np.exp(-t * 1.6); return sat(x * e, 2.6) * .9
def snare():
    t = T(.45); body = np.sin(2 * np.pi * np.cumsum(190 + 60 * np.exp(-t * 40)) / SR) * np.exp(-t * 22)
    nz = filt(noise(.45), 'band', [1200, 9000]) * np.exp(-t * 13)
    return sat(body * .7 + nz * 1.1, 1.8)
def clap():
    t = T(.35); x = filt(noise(.35), 'band', [900, 4500]); e = np.exp(-t * 18)
    for k in (0, .011, .022): e += .7 * np.exp(-((t - k) * 300) ** 2)
    return x * e
def hat(op=False):
    d = .25 if op else .05; t = T(d); return filt(noise(d), 'high', 8000) * np.exp(-t * (12 if op else 70))
def pad_chord(fs, d):
    t = T(d); x = np.zeros(len(t))
    for f in fs:
        for det in (.995, 1.0, 1.005): x += 2 * ((t * f * det) % 1) - 1
    x = filt(x, 'low', 900); e = np.minimum(1, t / .6) * np.minimum(1, (d - t) / .6); return x * e / (len(fs) * 3)
# ---------- efeitos
def impact():
    d = 2.6; t = T(d)
    sub = np.sin(2 * np.pi * np.cumsum(30 + 110 * np.exp(-t * 7)) / SR) * np.exp(-t * 1.8)
    crack = filt(noise(d), 'band', [1500, 12000]) * np.exp(-t * 30)
    body = filt(noise(d), 'low', 600) * np.exp(-t * 4) * .9
    metal = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (3 + i)) for i, f in enumerate([97, 143, 211, 389])) * .12
    x = sat(sub * 1.3 + crack * .9 + body + metal, 2.0)
    return reverb(x, .35, 2.2)
def braam():
    d = 3.2; t = T(d); x = np.zeros(len(t))
    for f in (55, 55 * 1.5, 110, 65.4):
        for det in (.99, 1.01): x += 2 * ((t * f * det) % 1) - 1
    x = filt(x, 'low', 700) * np.minimum(1, t / .04) * np.exp(-t * .9)
    im = np.zeros(len(t)); ii = impact(); im[:len(ii)] = ii[:len(t)]
    return reverb(sat(x * .5, 3) * .8 + im * .6, .3, 2.5)
def whoosh(d=.55, up=True):
    x = noise(d); x = sweep_bp(x, 300 if up else 6000, 6000 if up else 250); t = np.linspace(0, 1, len(x))
    return x * np.sin(np.pi * t) ** 1.4 * 1.6
def swell(d=1.1):  # prato reverso
    t = T(d); x = filt(noise(d), 'high', 3000) * (t / d) ** 3; x += filt(noise(d), 'band', [400, 3000]) * (t / d) ** 4 * .5
    return x * 1.2
def riser(d):
    t = T(d); x = sweep_bp(noise(d), 200, 9000, .25) * (t / d) ** 2 * 1.5
    tone = np.sin(2 * np.pi * np.cumsum(110 * 2 ** (3 * t / d)) / SR) * (t / d) ** 2 * .25
    return x + tone
def glitch():
    out = [];
    for k in range(7):
        seg = int(SR * rng.uniform(.012, .035)); f = rng.choice([180, 360, 720, 1440, 2880])
        tt = np.arange(seg) / SR; s = np.sign(np.sin(2 * np.pi * f * tt)) * .5 + filt(rng.standard_normal(seg), 'high', 3000) * .6
        s = np.round(s * 4) / 4; out.append(s * rng.uniform(.4, 1)); out.append(np.zeros(int(SR * rng.uniform(0, .015))))
    return np.concatenate(out) * .8
def tap():
    t = T(.25); click = filt(noise(.25), 'band', [2500, 9000]) * np.exp(-t * 260)
    thump = np.sin(2 * np.pi * np.cumsum(140 * np.exp(-t * 20) + 60) / SR) * np.exp(-t * 28)
    pop = np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 60) * .25
    return click * 1.1 + thump * .9 + pop
def typekey():
    t = T(.09); return filt(noise(.09), 'band', [1800, 7000]) * np.exp(-t * 170) + np.sin(2 * np.pi * 320 * t) * np.exp(-t * 90) * .4
def tick():
    t = T(.06); return np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 120) * .5 + filt(noise(.06), 'high', 5000) * np.exp(-t * 200) * .4
def ding():
    t = T(1.6); x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (2.5 + i)) for i, f in enumerate([880, 1318.5, 1760, 2637]))
    return reverb(x * .35, .35, 1.6)
def reverb(x, wet=.25, d=1.6):
    n = int(d * SR); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * (6 / d)); ir = filt(ir, 'low', 7000)
    y = signal.fftconvolve(x, ir)[:len(x)]; y /= np.max(np.abs(y)) + 1e-9; return x * (1 - wet) + y * wet * np.max(np.abs(x))
# ---------- música
M = tl.get('music', {}); m0 = M.get('start', 0); bpm = M.get('bpm', 140); beat = 60 / bpm; bar = 4 * beat
mus = np.zeros((2, N)); drums = np.zeros((2, N)); bass = np.zeros((2, N)); duck = np.ones(N)
stops = [e['t'] for e in tl['events'] if e['type'] == 'stop']
def in_stop(t): return any(s - .32 <= t < s for s in stops)
roots = [55.0, 55.0, 43.65, 49.0]  # A1 A1 F1 G1
chords = [[220, 261.6, 329.6], [220, 261.6, 329.6], [174.6, 220, 261.6], [196, 246.9, 293.7]]
nb = int((TOT - m0) / bar) + 2
for b in range(nb):
    t0 = m0 + b * bar; put(mus, pad_chord(chords[b % 4], bar + .3), t0, .55, -.2 if b % 2 else .2)
k = 0; t = m0
while t < TOT:
    step = k % 8; barn = k // 8  # colcheias em 4/4 meio-tempo
    if not in_stop(t):
        if step in (0, 3) or (step == 6 and barn % 2):
            put(drums, kick(), t, .95); i0 = int(t * SR); i1 = min(N, i0 + int(.3 * SR)); tt = np.arange(i1 - i0) / SR
            duck[i0:i1] = np.minimum(duck[i0:i1], 1 - .6 * np.exp(-tt / .12))
        if step == 4: put(drums, snare(), t, .7); put(drums, clap(), t + .004, .35, .15)
        roll = (barn % 4 == 3 and step >= 6)
        if roll:
            for r in range(4): put(drums, hat(), t + r * beat / 8, .22, .3)
        else:
            put(drums, hat(), t, .26, .3); put(drums, hat(), t + beat / 4, .12, -.3)
        if step == 7: put(drums, hat(True), t + beat / 4, .13, -.25)
        if step == 0:
            f = roots[barn % 4]; gl = roots[(barn + 1) % 4] if barn % 4 == 3 else None
            put(bass, b808(f, bar * .95, gl), t, .55)
    t += beat / 2; k += 1
for s in stops:  # silêncio dramático antes do impacto
    i0 = int((s - .32) * SR); i1 = int(s * SR); env = np.linspace(1, 0, i1 - i0) ** .5
    for buf in (mus, bass): buf[:, i0:i1] *= env
mi = int(m0 * SR); fade = np.clip((np.arange(N) - mi) / (SR * .4), 0, 1);
music = (mus * duck + bass + drums) * fade
# ---------- efeitos
sfx = np.zeros((2, N))
for e in tl['events']:
    ty, t = e['type'], e['t']; pan = e.get('pan', 0)
    if ty == 'impact': put(sfx, impact(), t, .9)
    elif ty == 'braam': put(sfx, braam(), t, .95)
    elif ty == 'whoosh': w = whoosh(e.get('d', .55), e.get('up', True)); put(sfx, w, t - len(w) / SR * .6, .7, pan)
    elif ty == 'swell': s = swell(e.get('d', 1.1)); put(sfx, s, t - len(s) / SR, .55)
    elif ty == 'riser': put(sfx, riser(e['d']), t, .5)
    elif ty == 'glitch': put(sfx, glitch(), t, .45, pan)
    elif ty == 'tap': put(sfx, tap(), t, .8, pan)
    elif ty == 'type': put(sfx, typekey(), t, .6, pan)
    elif ty == 'tick': put(sfx, tick(), t, .35, pan)
    elif ty == 'ding': put(sfx, ding(), t, .7)
mix = music * .42 + sfx * 1.1
end = int((TOT + .1) * SR); fo = int(1.2 * SR); mix[:, end - fo:end] *= np.linspace(1, 0, fo); mix[:, end:] = 0
mix = np.tanh(mix * 1.05) / np.tanh(1.05); mix /= np.max(np.abs(mix)) + 1e-9; mix *= .89
mix = mix[:, :end]
wavfile.write(sys.argv[2], SR, (mix.T * 32767).astype(np.int16)); print('audio ok', round(mix.shape[1] / SR, 1), 's')
