"""Original LOTUSWILD soundtrack, synthesised from nothing but numpy: no samples, no third-party audio.
synth.py <part>   part = forest | pond | stream | waterfall | music | mix"""
import numpy as np, sys, os, wave
SR = 48000; ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TMP = os.path.join(ROOT, '.cache', 'aud'); DUR = 82.0
def save(p, x, pk=None):
    x = np.asarray(x, np.float32); x = x if pk is None else x / (np.abs(x).max() + 1e-9) * pk; y = (np.clip(x, -1, 1) * 32767).astype('<i2').T
    with wave.open(p, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())
def load(n):
    with wave.open(os.path.join(TMP, n + '.wav')) as w: return np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).T.astype(np.float32) / 32767
def noise(n, shape, rng):
    """Spectrally shaped periodic noise: gapless by construction."""
    f = np.fft.rfftfreq(n, 1 / SR); X = (rng.normal(size=len(f)) + 1j * rng.normal(size=len(f))) * shape(np.maximum(f, 1)); X[0] = 0; x = np.fft.irfft(X, n); return (x / x.std()).astype(np.float32)
def slow(n, period, rng, lo=0., hi=1.):
    k = max(2, int(n / SR / period)); p = rng.random(k); t = np.arange(n) / n * k; i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f); return (lo + (hi - lo) * (p[i % k] * (1 - f) + p[(i + 1) % k] * f)).astype(np.float32)
bp = lambda a, b, s=1.: lambda f: f ** -s * 1 / (1 + (a / f) ** 4) * 1 / (1 + (f / b) ** 4)
def ir(sec, rng, bright=5000, pre=.02):
    n = int(sec * SR); t = np.arange(n) / SR; o = []
    for _ in range(2): x = noise(n, lambda f: 1 / (1 + (f / bright) ** 2) / (1 + (120 / f) ** 2), rng) * np.exp(-t * 6.2 / sec) * np.clip((t - pre) / .02, 0, 1); o.append(x / np.sqrt((x ** 2).sum()))
    return np.array(o)
def conv(x, h, wrap=False):
    n = x.shape[-1]; N = n if wrap else 1 << int(np.ceil(np.log2(n + h.shape[-1]))); return np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(h, N), N)[..., :n].astype(np.float32)
def add(buf, i, x, pan, wrap=True):
    n = buf.shape[1]; g = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)])[:, None]; ix = (np.arange(len(x)) + int(i)); 
    if wrap: buf[:, ix % n] += g * x
    else: k = ix < n; buf[:, ix[k]] += g * x[k]
def bird(kind, rng):
    """FM syllables: 0 thrush phrase, 1 tit two-note, 2 warbler trill, 3 distant dove, 4 wren run."""
    def syl(f0, f1, d, bend=0., vib=0., h=.18):
        n = int(d * SR); u = np.linspace(0, 1, n); f = f0 + (f1 - f0) * u + bend * np.sin(np.pi * u) + vib * np.sin(2 * np.pi * 28 * u * d); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + h * np.sin(2 * p)) * np.sin(np.pi * u) ** .8
    S = []; gap = lambda s: S.append(np.zeros(int(s * SR)))
    if kind == 0:
        for _ in range(rng.integers(3, 6)): b = rng.uniform(1900, 3400); S.append(syl(b, b * rng.uniform(.8, 1.3), rng.uniform(.09, .26), rng.uniform(-400, 500), rng.choice([0, 90, 180]))); gap(rng.uniform(.04, .14))
    elif kind == 1:
        b = rng.uniform(3600, 4300)
        for _ in range(rng.integers(3, 6)): S.append(syl(b * 1.22, b * 1.2, .11)); gap(.03); S.append(syl(b, b * .97, .14)); gap(.07)
    elif kind == 2:
        b = rng.uniform(3200, 4800)
        for k in range(rng.integers(9, 18)): S.append(syl(b * (1.1 - .012 * k), b * (.92 - .012 * k), .042) * (.4 + .6 * np.sin((k + 1) / 19 * np.pi))); gap(.026)
    elif kind == 3:
        for d, f in ((.32, 520), (.5, 560), (.36, 500)): S.append(syl(f, f * .95, d, 30, 0, .06)); gap(.14)
    else:
        for k in range(rng.integers(7, 13)): b = rng.uniform(3600, 6200); S.append(syl(b, b * rng.uniform(.75, 1.2), rng.uniform(.03, .07))); gap(rng.uniform(.012, .035))
    return np.concatenate(S)
def forest():
    rng = np.random.default_rng(1); n = 48 * SR; o = np.zeros((2, n), np.float32)
    for c in range(2): r = np.random.default_rng(10 + c); g = slow(n, 5, np.random.default_rng(5), .3, 1.); o[c] += .020 * noise(n, bp(90, 420, .8), r) * g + .0085 * noise(n, bp(1800, 6200, .5), r) * g ** 2.4 + .0022 * noise(n, bp(4800, 7600, .2), r) * slow(n, 1.2, rng, .4, 1)
    B = np.zeros((2, n), np.float32); homes = [(0, -.6, .8), (1, .7, .6), (2, .2, .5), (4, -.3, .45), (3, .9, .55), (0, .5, .45), (1, -.8, .4)]
    for k, p, a in homes:
        t = rng.uniform(0, 5)
        while t < 47: x = bird(k, rng); add(B, t * SR, x * a * rng.uniform(.5, 1) * .10, p); t += len(x) / SR + rng.uniform(3.2, 9)
    return o + B * .45 + conv(B, ir(2.2, rng, 4200, .03), True) * .9
def plop(rng, f0=None, d=None):
    f0 = f0 or rng.uniform(500, 1500); d = d or rng.uniform(.03, .10); n = int(d * 6 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (f0 * t + f0 * rng.uniform(.5, 2.5) * t * t)) * np.exp(-t / d) * np.clip(t / .002, 0, 1)
def pond():
    rng = np.random.default_rng(2); n = 24 * SR; o = np.stack([.008 * noise(n, bp(180, 900, 1.), np.random.default_rng(20 + c)) * slow(n, 1.6, rng, .2, 1) for c in range(2)])
    for _ in range(46): add(o, rng.uniform(0, n), plop(rng, rng.uniform(380, 1100)) * rng.uniform(.01, .05), rng.uniform(-.8, .8))
    for _ in range(5):   # small frogs, far bank
        t0 = rng.uniform(0, n); f = rng.uniform(620, 900); p = rng.uniform(-.9, .9)
        for k in range(rng.integers(3, 6)): m = int(.13 * SR); t = np.arange(m) / SR; add(o, t0 + k * .24 * SR, np.sin(2 * np.pi * f * t) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 62 * t))) * np.sin(np.pi * t / .13) * .014, p)
    for _ in range(4):   # dragonfly wing passes
        m = int(2.4 * SR); u = np.linspace(0, 1, m); f = 58 + 8 * np.sin(u * 5); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .3 + np.sin(4 * np.pi * np.cumsum(f) / SR); add(o, rng.uniform(0, n), x * np.exp(-((u - .5) / .16) ** 2) * .007, rng.uniform(-.7, .7))
    return o + conv(o, ir(1.6, rng, 3500), True) * .5
def stream():
    rng = np.random.default_rng(3); n = 24 * SR; o = np.stack([(.030 * noise(n, bp(350, 1700, .7), np.random.default_rng(30 + c)) + .010 * noise(n, bp(2200, 7000, .5), np.random.default_rng(40 + c))) * slow(n, .35, rng, .55, 1) for c in range(2)])
    for _ in range(3600): add(o, rng.uniform(0, n), plop(rng, 300 * 7 ** rng.random(), rng.uniform(.008, .035)) * rng.exponential(.016), rng.uniform(-.9, .9))
    return o
def waterfall():
    n = 24 * SR; o = []
    for c in range(2): r = np.random.default_rng(50 + c); o.append(.07 * noise(n, bp(45, 260, .9), r) + .075 * noise(n, bp(250, 2600, .65), r) * slow(n, .13, r, .8, 1) + .032 * noise(n, bp(2500, 9000, .4), r) * slow(n, .07, r, .7, 1))
    return np.array(o)
mt = lambda m: 440 * 2 ** ((m - 69) / 12)
def music():
    rng = np.random.default_rng(7); n = int(DUR * SR); T = np.arange(n) / SR; dry = np.zeros((2, n), np.float32); wet = np.zeros((2, n), np.float32)
    lev = lambda pts: np.interp(T, *zip(*pts)).astype(np.float32); BAR = 4.1
    C = [[50, 57, 64, 66], [47, 54, 62, 69], [43, 55, 62, 66], [45, 57, 61, 64]] ; P2 = [[43, 55, 59, 66], [45, 57, 62, 64], [47, 54, 62, 66], [42, 57, 62, 69]]; P3 = [[43, 55, 62, 71], [45, 57, 64, 73], [47, 59, 66, 74], [50, 57, 66, 74]]; seq = C + [C[0], C[2]] + P2 + [C[0], C[3]] + P3[:4] + [[43, 55, 62, 66], [45, 57, 62, 64], [50, 57, 62, 66], [50, 57, 64, 66]]
    # warm string-like pad: detuned additive partials, slow bow swell
    for b in range(20):
        t0 = b * BAR; m = int((BAR + 3.2) * SR); t = np.arange(m) / SR; e = np.clip(t / 1.9, 0, 1) ** 1.5 * np.clip((BAR + 3.2 - t) / 3.0, 0, 1) ** 1.4
        for j, note in enumerate(seq[b]):
            for d, pan in ((-.05, -.6), (.05, .6), (.0, .1)):
                f = mt(note + d * rng.uniform(.6, 1.3)); vib = 1 + .0022 * np.sin(2 * np.pi * 4.6 * t + rng.uniform(0, 6)) * np.clip(t - 1, 0, 1); ph = 2 * np.pi * np.cumsum(f * vib) / SR; x = sum(np.sin(h * ph + rng.uniform(0, 6)) / h ** 1.75 for h in range(1, 8)); add(wet, t0 * SR, (x * e * (.030 if j else .042)).astype(np.float32), pan, False)
    pad = lev([(0, 0), (4, .28), (20, .5), (25, .85), (43, .62), (53, .72), (58, 1.0), (69, .92), (74, 1.15), (78, .9), (82, 0)]); wet *= pad
    # felt-piano / harp melody, sparse at first
    def note(t0, m_, v, pan=0., d=3.4):
        k = int(d * SR); t = np.arange(k) / SR; f = mt(m_); x = sum(np.sin(2 * np.pi * f * h * (1 + .00035 * h * h) * t) * np.exp(-t * (1.1 + .55 * h) * (f / 330) ** .4) / h ** (1.35 + .5 * (1 - v)) for h in range(1, 9)) + .06 * np.exp(-t * 90) * rng.normal(size=k); x *= np.clip(t / .004, 0, 1) * np.clip((d - t) / .3, 0, 1); add(dry, t0 * SR, (x * v * .11).astype(np.float32), pan, False)
    M = {1: [(1.6, 69)], 2: [(0, 74), (2.4, 73)], 3: [(.8, 71), (2.9, 69)], 4: [(0, 66), (2, 69), (3, 74)], 5: [(0, 78), (1.6, 76), (2.9, 74)], 6: [(.0, 71), (1, 74), (2, 78), (3.2, 81)], 7: [(0, 78), (1.5, 76), (2.6, 74)], 8: [(0, 73), (1, 74), (2.2, 78)], 9: [(0, 76), (1.8, 74)], 10: [(.5, 69), (1.6, 74), (2.8, 76)], 11: [(0, 78), (2, 73)], 12: [(1, 69), (2.6, 71)], 13: [(0, 74), (1, 78), (2, 81), (3, 83)], 14: [(0, 85), (1.4, 83), (2.4, 81)], 15: [(0, 78), (1.2, 81), (2.6, 83)], 16: [(0, 81), (1.6, 78), (2.8, 74)], 17: [(0, 83), (1, 81), (2, 78), (3, 76)], 18: [(0, 74), (2, 78)], 19: [(0, 74)]}
    for b, L_ in M.items():
        for dt, m_ in L_: note(b * BAR + dt * BAR / 4 + rng.normal() * .012, m_, rng.uniform(.55, .8) * (1.0 if b > 4 else .8), rng.uniform(-.25, .25), 3.8)
    for b in range(5, 19):   # broken-chord harp under the reveals
        a = .22 if b < 13 else .32
        for k in range(8): ch = seq[b]; note(b * BAR + k * BAR / 8 + rng.normal() * .01, ch[[0, 1, 2, 3, 2, 3, 1, 2][k]] + (12 if k % 2 else 0), a * rng.uniform(.8, 1.1), -.5 + k / 8, 2.6)
    # breathy flute answering at the lotus and the panorama
    for t0, d, m_ in [(25.2, 2.9, 78), (28.4, 1.8, 76), (30.4, 3.2, 74), (36.9, 2.6, 81), (39.8, 3.0, 78), (57.6, 3.4, 83), (61.4, 3.0, 81), (70.0, 3.8, 81), (74.2, 2.2, 83), (76.4, 3.8, 78)]:
        k = int((d + .4) * SR); t = np.arange(k) / SR; e = np.clip(t / .45, 0, 1) ** 1.3 * np.clip((d + .4 - t) / .8, 0, 1); ph = 2 * np.pi * np.cumsum(mt(m_) * (1 + .0045 * np.sin(2 * np.pi * 5.1 * t) * np.clip(t - .7, 0, 1))) / SR; x = np.sin(ph) + .22 * np.sin(2 * ph) + .06 * np.sin(3 * ph) + .035 * noise(k, bp(900, 5000, .5), rng); add(dry, t0 * SR, (x * e * .040).astype(np.float32), .2, False); 
    h = ir(4.6, rng, 3600, .035); return dry * .75 + wet * .55 + conv(dry + wet, h) * .95
def mix():
    n = int(DUR * SR); T = np.arange(n) / SR; tile = lambda x: np.tile(x, (1, int(np.ceil(n / x.shape[1]))))[:, :n]; A = lambda pts: np.interp(T, *zip(*pts)).astype(np.float32); X = {k: load(k) for k in ('forest', 'pond', 'stream', 'waterfall', 'music')}
    for k in X: X[k] = X[k] / np.sqrt((X[k] ** 2).mean())
    o = tile(X['forest']) * .045 * A([(0, .9), (22, 1), (34, .7), (44, .6), (55, .42), (70, .4), (75, .7), (82, .7)]) + tile(X['pond']) * .030 * A([(0, 0), (20, 0), (24, .9), (34, 1.2), (43, 1), (47, 0), (72, 0), (77, .8), (82, .8)]) + tile(X['stream']) * .055 * A([(0, 0), (34, 0), (42.5, .22), (46, .9), (53, 1.1), (57, .4), (62, 0), (71, .35), (75, .22), (82, .1)]) + tile(X['waterfall']) * .105 * A([(0, 0), (47, 0), (53, .16), (56, .5), (61, .78), (64, 1.0), (69.5, 1.0), (72, .4), (76, .17), (82, .10)])
    m = X['music'][:, :n] * .062; o = o * .92 + m; o *= A([(0, 0), (1.8, 1), (79.6, 1), (81.9, 0), (82, 0)]); o = np.tanh(o * 1.25) / 1.25; o *= .89 / np.abs(o).max(); save(os.path.join(TMP, 'film_mix.wav'), o); print('mix rms dB', 20 * np.log10(np.sqrt((o ** 2).mean())), [round(float(20 * np.log10(np.sqrt((o[:, i * SR * 8:(i + 1) * SR * 8] ** 2).mean()) + 1e-9)), 1) for i in range(10)])
if __name__ == '__main__':
    p = sys.argv[1]
    if p == 'mix': mix()
    else: x = globals()[p](); save(os.path.join(TMP, p + '.wav'), x, .8); print(p, x.shape[1] / SR, 's peak-normalised')
