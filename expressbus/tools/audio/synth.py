"""usage: synth.py <app/audio> [babble.wav]   physically inspired cabin sounds; loops are circular (built in the frequency domain)"""
import sys, os, numpy as np, soundfile as sf
from numpy.fft import rfft, irfft, rfftfreq
O = sys.argv[1]; R = 32000; rg = np.random.default_rng(7)
def save(n, x, pk=.8, q=.55):
    x = np.asarray(x, np.float32); x = x / np.abs(x).max() * pk; sf.write(f'{O}/{n}.ogg', x, R, format='OGG', subtype='VORBIS', compression_level=1 - q); print(n, x.shape, '%.0f KB' % (os.path.getsize(f'{O}/{n}.ogg') / 1024))
def noise(sec, shape, ch=2):
    n = int(sec * R); f = rfftfreq(n, 1 / R); g = shape(np.maximum(f, 1)); o = []
    for c in range(ch): o.append(irfft(g * np.exp(2j * np.pi * rg.random(len(f))) * rg.rayleigh(1, len(f)), n))
    o = np.stack(o, 1); o[:, 1:] = o[:, :1] * .35 + o[:, 1:] * .94 if ch > 1 else o[:, 1:]; return o / o.std()
bp = lambda f, a, b, s=2: 1 / (1 + (a / f) ** (2 * s)) / (1 + (f / b) ** (2 * s)); pk = lambda f, c, w: np.exp(-((np.log2(f / c)) / w) ** 2)
def slow(sec, rate, lo, hi):  # circular slow modulation
    n = int(sec * R); f = rfftfreq(n, 1 / R); x = irfft(np.exp(-(f / rate) ** 2) * np.exp(2j * np.pi * rg.random(len(f))) * (f > 0), n); x = (x - x.min()) / (x.max() - x.min()); return (lo + (hi - lo) * x)[:, None]
def engine(sec, rpm, rough, top):  # six-cylinder diesel heard through floor and bulkhead
    n = int(sec * R); cyc = round(sec * rpm / 120); T = np.arange(n) / R; x = np.zeros(n); ph = 2 * np.pi * cyc * T / sec  # one engine cycle = 6 firings
    for h in range(1, 90):
        fz = h * cyc / sec; a = (1. if h % 6 == 0 else (.30 if h % 3 == 0 else .10 * rough)) * (1 / (1 + (fz / top) ** 2.2)) * (1 / (1 + (28 / fz) ** 3)) * (1 + 1.3 * np.exp(-((fz - 88) / 26) ** 2) + .8 * np.exp(-((fz - 165) / 40) ** 2)); x += a * np.sin(h * ph + rg.random() * 6.28)
    w = x[:, None] / x.std(); fir = (.5 + .5 * np.cos(6 * ph)) ** 3; k = noise(sec, lambda f: bp(f, 250, 1500) + .5 * pk(f, 900, .5)); w = np.repeat(w, 2, 1); w[:, 1] = np.roll(w[:, 1], 23) * .92; return w + k * fir[:, None] * .11 * rough + noise(sec, lambda f: bp(f, 20, 90) * f ** -.5) * .16
save('engine_idle', engine(6, 580, 1.3, 90)); save('engine_run', engine(6, 1200, .8, 170))
save('road', noise(11, lambda f: f ** -.75 * bp(f, 35, 1400) * (1 + 2.2 * pk(f, 210, .45) + 1.1 * pk(f, 95, .3) + .5 * pk(f, 620, .4))) * slow(11, 1.2, .8, 1.15))
save('wind', noise(13, lambda f: f ** -.55 * bp(f, 180, 3600) * (1 + .8 * pk(f, 900, .6))) * slow(13, .9, .55, 1.25)); save('hvac', noise(7, lambda f: f ** -.6 * bp(f, 120, 2600) * (1 + 1.6 * pk(f, 420, .2) + .8 * pk(f, 1150, .25))))
save('tunnel', noise(12, lambda f: f ** -.7 * bp(f, 60, 2200) * (1 + 1.8 * pk(f, 320, .5) + 1.2 * pk(f, 140, .3))) * slow(12, .7, .8, 1.2)); save('passby', noise(5, lambda f: f ** -.45 * bp(f, 160, 3800) * (1 + 1.4 * pk(f, 950, .5)), 1))
n = 10 * R; d = np.zeros((n, 2))
for k in range(5200):
    i = rg.integers(n); L = int(R * rg.uniform(.004, .02)); f = rg.uniform(500, 3600); a = rg.exponential(1) * (.5 + 700 / f); w = np.sin(2 * np.pi * f * np.arange(L) / R) * np.exp(-np.arange(L) / (L * .2)); p = rg.random(); j = (i + np.arange(L)) % n; d[j, 0] += w * a * np.sqrt(p); d[j, 1] += w * a * np.sqrt(1 - p)
save('rain', d / d.std() * .8 + noise(10, lambda f: f ** -.3 * bp(f, 500, 6000)) * .55)
def env(L, a, r): t = np.arange(int(L * R)) / R; return np.minimum(1, t / a) * np.exp(-t / r), t
e, t = env(.45, .004, .06); x = np.sin(2 * np.pi * (62 * t + 9 * np.exp(-t * 30))) * e + .4 * np.sin(2 * np.pi * 118 * t) * e ** 1.6; nn = noise(.45, lambda f: bp(f, 60, 420))[:, 0]; save('thump', np.stack([x + nn * e * .4, np.roll(x, 30) + nn * e * .3], 1))
def hiss(L, a, r, lo, hi): e, t = env(L, a, r); return noise(L, lambda f: bp(f, lo, hi))[:, :] * e[:, None]
x = hiss(1.6, .02, .42, 900, 9000) * .8; save('airbrake', x)
D = np.zeros((int(3.2 * R), 2)); a = hiss(1.1, .03, .30, 700, 7000); D[:len(a)] += a * .6; b = hiss(1.6, .3, .5, 120, 900) * .35; D[int(.5 * R):int(.5 * R) + len(b)] += b; e, t = env(.5, .002, .07); th = (np.sin(2 * np.pi * 74 * t) + .5 * np.sin(2 * np.pi * 183 * t)) * e; nn = noise(.5, lambda f: bp(f, 90, 1800)) * e[:, None] ** 1.5; D[int(2.2 * R):int(2.2 * R) + len(t)] += th[:, None] * 1.6 + nn * .8; save('door', D)
def bell(f, L, r): e, t = env(L, .004, r); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * 2.01 * f * t) * np.exp(-t * 4) + .12 * np.sin(2 * np.pi * 3.9 * f * t) * np.exp(-t * 9)) * e
C = np.zeros(int(2.6 * R)); 
for f, o in ((659.3, 0), (523.3, .42), (587.3, .84), (784., 1.26)): b = bell(f, 1.3, .45); C[int(o * R):int(o * R) + len(b)] += b
save('chime', np.stack([C, C], 1), .55); e, t = env(.07, .001, .009); save('click', np.stack([np.sin(2 * np.pi * 1900 * t) * e] * 2, 1), .5); e, t = env(.05, .0005, .005); save('blink', np.stack([(np.sin(2 * np.pi * 2600 * t) + rg.normal(0, .5, len(t))) * e] * 2, 1), .5)
if len(sys.argv) > 2:  # crowd in a hall: many overlapping voices + long reverberation, wrapped into a loop
    v, r = sf.read(sys.argv[2]); v = v if v.ndim == 1 else v.mean(1); m = 16 * R; v = np.interp(np.arange(int(len(v) * R / r)) * r / R, np.arange(len(v)), v); o = np.zeros((m, 2))
    for k in range(34): i = rg.integers(0, max(1, len(v) - 5 * R)); s = v[i:i + int(rg.uniform(2, 5) * R)]; s = np.interp(np.arange(0, len(s), rg.uniform(.86, 1.18)), np.arange(len(s)), s) * np.hanning(1)[0] * rg.uniform(.15, 1); j = (rg.integers(m) + np.arange(len(s))) % m; p = rg.random(); o[j, 0] += s * p; o[j, 1] += s * (1 - p)
    tl = int(1.7 * R); ir = np.zeros((m, 2)); ir[:tl] = rg.normal(0, 1, (tl, 2)) * np.exp(-np.arange(tl) / (.42 * R))[:, None]; f = rfftfreq(m, 1 / R); w = irfft(rfft(o, axis=0) * rfft(ir, axis=0) * bp(np.maximum(f, 1), 180, 2600)[:, None], m, axis=0); save('crowd', w / w.std() + noise(16, lambda f: f ** -.8 * bp(f, 60, 1500)) * .5)
