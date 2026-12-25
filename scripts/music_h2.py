import sys, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR = 44100; DUR = 56.0; N = int(SR * DUR); BEAT = 0.5
rng = np.random.default_rng(37)
L = np.zeros(N); R = np.zeros(N)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N: return
    s = sig[:j - i] * gain
    L[i:j] += s * (1 - max(pan, 0)); R[i:j] += s * (1 + min(pan, 0))
def env(n, dec): t = np.arange(n) / SR; return np.exp(-t / dec)

def kick():
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t / 0.035); ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * env(n, 0.16); s[:200] += rng.normal(0, 0.4, 200) * np.linspace(1, 0, 200)
    return np.tanh(s * 2.2) * 0.9
def snare():
    n = int(0.35 * SR); t = np.arange(n) / SR
    nz = bp(rng.normal(0, 1, n), 1200, 7000) * env(n, 0.11)
    tone = np.sin(2 * np.pi * 190 * t) * env(n, 0.06)
    return np.tanh((nz * 1.6 + tone * 0.8) * 1.5) * 0.7
def hat(open_=False):
    n = int((0.25 if open_ else 0.05) * SR)
    return hp(rng.normal(0, 1, n), 7000) * env(n, 0.09 if open_ else 0.015) * 0.35
def crash():
    n = int(2.2 * SR); return hp(rng.normal(0, 1, n), 4500) * env(n, 0.7) * 0.35
def impact():
    n = int(1.6 * SR); t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * (38 + 40 * np.exp(-t / 0.08)) * t) * env(n, 0.45)
    nz = lp(rng.normal(0, 1, n), 2500) * env(n, 0.12)
    return np.tanh((sub * 1.4 + nz * 0.8) * 1.3) * 0.9
def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    nz = rng.normal(0, 1, n); out = np.zeros(n)
    for k in range(8):  # sweep bandpass upward
        a, b = k * n // 8, (k + 1) * n // 8
        fc = 400 * (2 ** (k * 0.6)); out[a:b] = bp(nz[a:b], fc, fc * 2)
    return out * (t / dur) ** 2 * 0.35
def chord(root, dur, mute=False):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for mult, g in ((1, 1), (1.4983, 0.8), (2, 0.6)):
        for det in (-0.12, 0.12):
            f = root * mult * 2 ** (det / 12)
            s += g * (2 * ((f * t + rng.random()) % 1) - 1)
    s = np.tanh(s * (3.5 if not mute else 2.5))
    s = lp(s, 900 if mute else 3200, 2); s = hp(s, 70)
    e = env(n, 0.09) if mute else np.minimum(1, t / 0.01) * (0.75 + 0.25 * env(n, 0.4))
    tail = np.minimum(1, (dur - t) / 0.03); return s * e * tail * (0.22 if mute else 0.2)

E, C, D, G = 82.41, 65.41, 73.42, 98.0
def full(t0, t1, prog, hats16=False):
    t = t0; i = 0
    for st, root, ln in prog:
        add(chord(root, ln), st, 1.0, -0.15); add(chord(root, ln), st + 0.012, 0.9, 0.15)
    b = 0
    while t0 + b * BEAT < t1 - 1e-6:
        t = t0 + b * BEAT; add(kick(), t, 1.0)
        if b % 2 == 1: add(snare(), t, 0.8)
        else: add(kick(), t + 0.25, 0.55)
        if hats16:
            for k in range(4): add(hat(), t + k * 0.125, 0.6 if k % 2 else 0.85, -0.3)
        else:
            for e8 in (0, 0.25): add(hat(), t + e8, 0.8, -0.3)
        b += 1

A_, F_, Cc, G_ = 110.0, 87.31, 65.41, 98.0
def chug(t0, t1, roots, kick_every=2, gain=0.75):
    b = 0
    while t0 + b * BEAT < t1 - 1e-6:
        t = t0 + b * BEAT
        if b % kick_every == 0: add(kick(), t, 0.8)
        add(hat(), t, 0.5, -0.3)
        r = roots[(b // 4) % len(roots)]
        for e8 in (0, 0.25): add(chord(r, 0.2, mute=True), t + e8, gain)
        b += 1
# hook 0-8: tense, sparse
add(impact(), 0, 0.9); add(crash(), 0, 0.6, 0.3)
for k in range(3): add(lp(chord(A_, 2.7), 1000), k * 2.7, 0.9, -0.2); add(lp(chord(A_, 2.7), 1000), k * 2.7 + 0.012, 0.8, 0.2)
for b in range(16):
    t = b * BEAT
    if b % 4 == 0: add(kick(), t, 0.9)
    add(hat(), t, 0.35, -0.3)
add(impact(), 4.0, 0.7)
add(riser(2.0), 6.0, 1.0)
# quote 8-15: calm
add(crash(), 8, 0.7, 0.3); add(kick(), 8, 0.9)
for k, r in enumerate([A_, F_, Cc]): add(lp(chord(r, 2.4), 1300), 8 + 2.4 * k, 0.85, -0.15); add(lp(chord(r, 2.4), 1300), 8.012 + 2.4 * k, 0.75, 0.15)
for b in range(14): add(hat(), 8 + b * BEAT, 0.3, -0.3)
add(riser(1.5), 13.5, 0.9)
# temen + musuh 15-30: chug
add(impact(), 15, 1.0); add(crash(), 15, 0.9, 0.3)
chug(15, 30, [A_, A_, F_, G_])
add(impact(), 23, 0.8); add(crash(), 23, 0.6, -0.3)
add(riser(1.5), 28.5, 0.9)
# kisah 30-42: full groove
add(impact(), 30, 1.0); add(crash(), 30, 1.0, 0.3)
full(30, 42, [(30 + 2 * k, [A_, F_, Cc, G_][k % 4], 2) for k in range(6)])
for k in (1, 2, 3): add(crash(), 30 + 3 * k, 0.4, 0.3 if k % 2 else -0.3)
add(riser(1.2), 40.8, 0.8)
# intinya 42-49
add(crash(), 42, 0.8, -0.3); add(impact(), 42, 0.8)
for k, r in enumerate([F_, G_, A_]): add(chord(r, 2.33), 42 + 2.33 * k, 0.8, -0.15); add(chord(r, 2.33), 42.012 + 2.33 * k, 0.7, 0.15)
for b in range(14):
    t = 42 + b * BEAT
    if b % 2 == 0: add(kick(), t, 0.85)
    else: add(snare(), t, 0.55)
    add(hat(), t, 0.55, -0.3)
# CTA + end 49-56
add(impact(), 49, 1.0); add(crash(), 49, 0.9); add(kick(), 49, 1.0)
add(chord(A_, 3.5), 49, 1.0, -0.15); add(chord(A_, 3.5), 49.012, 0.9, 0.15)
add(impact(), 54, 0.8); add(chord(A_, 2.0), 54, 0.9, -0.15); add(chord(A_, 2.0), 54.012, 0.8, 0.15)
mix = np.stack([L, R], 1)
# simple room: two short delays
for d, g in ((0.031, 0.18), (0.047, 0.12)):
    k = int(d * SR); mix[k:] += mix[:-k][:, ::-1] * g
t = np.arange(N) / SR; mix *= np.minimum(1, (DUR - t) / 1.2)[:, None] ** 1.5
mix = np.tanh(mix / np.abs(mix).max() * 1.4) * 0.9
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
