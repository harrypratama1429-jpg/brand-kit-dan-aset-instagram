import sys, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR = 44100; DUR = 42.0; N = int(SR * DUR); BEAT = 0.5
rng = np.random.default_rng(21)
L = np.zeros(N); R = np.zeros(N)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def add(sig, t, g=1.0, pan=0.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N: return
    s = sig[:j - i] * g; L[i:j] += s * (1 - max(pan, 0)); R[i:j] += s * (1 + min(pan, 0))
def env(n, d): return np.exp(-np.arange(n) / SR / d)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def pad(notes, dur):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in notes:
        for det in (-0.08, 0.08):
            f = hz(m) * 2 ** (det / 12); s += np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
    a = np.minimum(1, t / 0.35) * np.minimum(1, (dur - t) / 0.4)
    return lp(s, 2500) * a * 0.045
def pluck(m, dur=0.6):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    s = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + 0.2 * np.sin(6 * np.pi * f * t)) * env(n, 0.18)
    return s * 0.12
def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(45 + 70 * np.exp(-t / 0.03)) / SR) * env(n, 0.12) * 0.55
def snap():
    n = int(0.15 * SR); return hp(rng.normal(0, 1, n), 1800) * env(n, 0.04) * 0.25
def hat():
    n = int(0.04 * SR); return hp(rng.normal(0, 1, n), 8000) * env(n, 0.012) * 0.15
def swell(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    return hp(rng.normal(0, 1, n), 3000) * (t / dur) ** 2 * 0.12
# C - G - Am - F (2 s each), MIDI chords
CH = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
ARP = [[72, 76, 79, 76], [71, 74, 79, 74], [72, 76, 81, 76], [69, 72, 77, 72]]
for k, t0 in enumerate(np.arange(0, 40, 2.0)):
    c = k % 4
    add(pad(CH[c], 2.05), t0, 1.0, -0.2 if k % 2 else 0.2)
    add(pad([CH[c][0] - 12], 2.05), t0, 0.8)
    if t0 >= 3.0 or t0 == 2.0:
        for j in range(8):
            if t0 + j * 0.25 >= 1.0: add(pluck(ARP[c][j % 4]), t0 + j * 0.25, 0.9 if j % 2 == 0 else 0.6, 0.3 if j % 2 else -0.3)
# drums: light groove 3-16.5 and 21.5-24.5, sparse during quote photos
def groove(a, b, full=True):
    t = a
    while t < b - 1e-6:
        bi = int(round((t - a) / BEAT))
        if bi % 2 == 0: add(kick(), t, 0.9)
        elif full: add(snap(), t, 0.9)
        add(hat(), t, 0.8, -0.2); add(hat(), t + 0.25, 0.5, -0.2)
        t += BEAT
groove(3.0, 15.0); groove(15.0, 18.0, full=False); groove(18.0, 36.0); groove(36.0, 39.0)
add(swell(1.5), 1.5, 1.0); add(swell(1.0), 14.0, 0.8); add(swell(1.5), 16.5, 0.9); add(swell(1.0), 35.0, 0.8); add(swell(1.0), 38.0, 0.8)
# ending: C chord ring
add(pad([60, 64, 67, 72], 3.5), 39.0, 1.3); add(pad([48], 3.5), 39.0, 1.0)
for j, m in enumerate([72, 76, 79, 84]): add(pluck(m, 1.5), 39.0 + j * 0.12, 1.0)
mix = np.stack([L, R], 1)
for d, g in ((0.09, 0.25), (0.17, 0.15), (0.29, 0.08)):
    k = int(d * SR); mix[k:] += mix[:-k][:, ::-1] * g
t = np.arange(N) / SR; mix *= np.minimum(1, (DUR - t) / 1.5)[:, None] * np.minimum(1, t / 0.3)[:, None]
mix = np.tanh(mix / np.abs(mix).max() * 1.2) * 0.9
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
