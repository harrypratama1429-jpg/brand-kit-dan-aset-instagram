import sys, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR = 44100; DUR = 30.0; N = int(SR * DUR); BEAT = 0.5
rng = np.random.default_rng(11)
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
# HOOK 0-3: impact + chug
add(impact(), 0, 0.9); add(crash(), 0, 0.8, 0.3)
for b in range(6):
    t = b * BEAT; add(kick(), t, 0.9)
    if b % 2 == 1: add(snare(), t, 0.55)
    for e8 in (0, 0.25): add(hat(), t + e8, 0.8, -0.3); add(chord(E, 0.22, mute=True), t + e8, 1.0)
# CONTEXT 3-8: lighter chug, riser into drop
add(crash(), 3, 0.5, -0.3)
for b in range(10):
    t = 3 + b * BEAT
    if b % 2 == 0: add(kick(), t, 0.8)
    add(hat(), t, 0.6, -0.3)
    root = E if b < 6 else (C if b < 8 else D)
    for e8 in (0, 0.25): add(chord(root, 0.2, mute=True), t + e8, 0.9)
add(riser(2.0), 6.0, 1.1)
# STORY 8-17: full
add(impact(), 8, 1.0); add(crash(), 8, 1.0, 0.3)
full(8, 17, [(8, E, 2), (10, C, 1), (11, D, 1), (12, E, 2), (14, C, 1), (15, D, 1), (16, G, 1)])
add(riser(1.0), 16.0, 0.9)
# SLOW-MO 17-20: half-time, dark
add(impact(), 17, 1.0); add(crash(), 17, 0.7, -0.3)
add(lp(chord(C, 1.5), 1400), 17, 1.1, -0.2); add(lp(chord(C, 1.5), 1400), 17.012, 1.0, 0.2)
add(lp(chord(D, 1.5), 1400), 18.5, 1.1, -0.2); add(lp(chord(D, 1.5), 1400), 18.512, 1.0, 0.2)
for b in range(6):
    t = 17 + b * BEAT
    if b % 4 == 0: add(kick(), t, 1.0)
    if b % 4 == 2: add(snare(), t, 0.9)
    add(hat(), t, 0.5, -0.3)
add(riser(1.0), 19.0, 1.0)
# 20-25: full, 16th hats
add(impact(), 20, 1.0); add(crash(), 20, 1.0, 0.3)
full(20, 25, [(20, E, 1.5), (21.5, G, 0.5), (22, D, 1), (23, E, 1.5), (24.5, G, 0.5)], hats16=True)
# CTA 25-28: keep groove, lighter
add(crash(), 25, 0.6, -0.3)
add(chord(C, 1.5), 25, 0.8, -0.15); add(chord(D, 1.5), 26.5, 0.8, 0.15)
for b in range(6):
    t = 25 + b * BEAT
    if b % 2 == 0: add(kick(), t, 0.85)
    else: add(snare(), t, 0.6)
    add(hat(), t, 0.6, -0.3)
# END 28-30
add(impact(), 28, 1.0); add(crash(), 28, 1.0); add(kick(), 28, 1.0)
add(chord(E, 2.0), 28, 1.1, -0.15); add(chord(E, 2.0), 28.012, 1.0, 0.15)
mix = np.stack([L, R], 1)
# simple room: two short delays
for d, g in ((0.031, 0.18), (0.047, 0.12)):
    k = int(d * SR); mix[k:] += mix[:-k][:, ::-1] * g
t = np.arange(N) / SR; mix *= np.minimum(1, (DUR - t) / 1.2)[:, None] ** 1.5
mix = np.tanh(mix / np.abs(mix).max() * 1.4) * 0.9
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
