"""Faint interface sounds for the film: pop, tick, key, click, shutter, slide, fall, swish, drift, chime, thump.

usage: python sfx.py <events.json> <duration_s> <out.wav>
events.json is [[time_s, kind, gain], ...], exported by `render.cjs <film> <fmt> <cut> sfx` from the
composition's window.sfxEvents(cut). Everything is synthesised here, so there is nothing to license.
"""
import json, sys, numpy as np, soundfile as sf
SR = 48000
rng = np.random.default_rng(7)
def t(d): return np.arange(int(SR * d)) / SR
def env(d, a, tau):
    x = t(d); return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / tau)
def glide(f0, f1, d):
    x = t(d); f = f0 * (f1 / f0) ** (x / d); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def bp(x, fc, q=2.0):  # time-varying 2-pole band-pass; fc may be an array
    fc = np.broadcast_to(np.asarray(fc, float), x.shape); y = np.zeros_like(x); y1 = y2 = 0.0
    for i in range(len(x)):
        w = 2 * np.pi * fc[i] / SR; r = 1 - w / (2 * q); r = min(max(r, 0.0), 0.9995)
        y0 = (1 - r) * x[i] + 2 * r * np.cos(w) * y1 - r * r * y2; y[i] = y0; y2, y1 = y1, y0
    return y / (np.abs(y).max() + 1e-9)
def noise(d): return rng.standard_normal(int(SR * d))
def pop():
    d = .12; return (glide(1150, 480, d) + .25 * glide(2300, 960, d)) * env(d, .002, .028)
def tick():
    d = .03; return (bp(noise(d), 3200, 6) * .6 + np.sin(2 * np.pi * 2600 * t(d)) * .4) * env(d, .0008, .006)
def key():
    d = .025; return bp(noise(d), rng.uniform(1800, 3200), 5) * env(d, .0005, .004) * rng.uniform(.6, 1)
def click():
    d = .06; return (np.sin(2 * np.pi * 320 * t(d)) * env(d, .001, .012) + bp(noise(d), 2500, 4) * env(d, .0005, .004) * .5)
def shutter():
    a = click(); b = click() * .8; s = np.zeros(int(SR * .2)); s[:len(a)] += a; s[int(SR * .07):int(SR * .07) + len(b)] += b
    n = bp(noise(.2), np.linspace(4000, 1500, int(SR * .2)), 3) * np.sin(np.pi * t(.2) / .2) ** 2 * .25
    return s + n
def slide(d=.42, f0=500, f1=2600):
    n = noise(d); fc = f0 * (f1 / f0) ** (t(d) / d); return bp(n, fc, 1.6) * np.sin(np.pi * t(d) / d) ** 2 * .7
def fall(): return slide(.6, 2400, 400) * .8
def swish(): return slide(.5, 300, 3000) * .8
def drift(): return slide(2.4, 1800, 500) * .45
def chime():
    d = .9; x = t(d); e = env(d, .003, .22)
    return (np.sin(2 * np.pi * 1318.5 * x) + .5 * np.sin(2 * np.pi * 1975.5 * x) + .2 * np.sin(2 * np.pi * 2637 * x)) * e * .45
def thump():
    d = .35; return glide(95, 48, d) * env(d, .004, .09) * 1.1 + bp(noise(d), 180, 2) * env(d, .002, .03) * .3
GEN = dict(pop=pop, tick=tick, key=key, click=click, shutter=shutter, slide=slide, fall=fall, swish=swish, drift=drift, chime=chime, thump=thump)
ev, total, out = json.load(open(sys.argv[1])), float(sys.argv[2]), sys.argv[3]
L = np.zeros(int(SR * (total + 3))); R = np.zeros_like(L)
for at, kind, g in ev:
    x = GEN[kind]() * g * .25; i = int(at * SR); pan = rng.uniform(-.35, .35)
    j = min(len(L), i + len(x)); L[i:j] += x[:j - i] * (1 - pan); R[i:j] += x[:j - i] * (1 + pan)
# a little room so they sit behind the voice
ir = rng.standard_normal(int(SR * .28)) * np.exp(-t(.28) / .07); ir *= .35 / np.sqrt((ir ** 2).sum()); ir[0] = 1
def fconv(x, h):
    n = 1 << int(np.ceil(np.log2(len(x) + len(h))))
    return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[:len(x)]
L = fconv(L, ir); R = fconv(R, ir)
y = np.stack([L, R], 1)[:int(SR * total)]
sf.write(out, y.astype(np.float32), SR)
print(out, len(ev), "events, peak", round(float(np.abs(y).max()), 3))
