"""Small software orchestra: every instrument, drum and room used by the music and the sound effects.

Everything here is computed from scratch with numpy; no samples are used.
Instruments return mono float arrays at SR; lines (flute, fiddle, brass, voice) are drawn as one breath
so that notes slide into each other the way a player would do it.
"""
import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
TAU = 2 * np.pi
_NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(s):
    """'F#4' -> 66"""
    k = _NOTE[s[0]]
    i = 1
    while s[i] in "#b":
        k += 1 if s[i] == "#" else -1
        i += 1
    return k + 12 * (int(s[i:]) + 1)


def hz(p):
    return 440.0 * 2.0 ** ((np.asarray(p, dtype=np.float64) - 69.0) / 12.0)


def secs(n):
    return np.arange(n) / SR


def noise(n, seed=None):
    return (np.random.default_rng(seed) if seed is not None else RNG).standard_normal(n)


RNG = np.random.default_rng(20)


# ------------------------------------------------------------------ filters
def lp(x, f, q=2):
    return sosfilt(butter(q, min(f, SR * 0.45), "low", fs=SR, output="sos"), x, axis=0)


def hp(x, f, q=2):
    return sosfilt(butter(q, f, "high", fs=SR, output="sos"), x, axis=0)


def bp(x, lo, hi, q=2):
    return sosfilt(butter(q, [lo, min(hi, SR * 0.45)], "band", fs=SR, output="sos"), x, axis=0)


def peak(x, f, gain_db, q=1.0):
    """one bell of an equaliser"""
    a = 10 ** (gain_db / 40)
    w = TAU * f / SR
    al = np.sin(w) / (2 * q)
    b = np.array([1 + al * a, -2 * np.cos(w), 1 - al * a])
    c = np.array([1 + al / a, -2 * np.cos(w), 1 - al / a])
    return lfilter(b / c[0], c / c[0], x, axis=0)


def reson(x, f, bw):
    """two-pole resonator, unity at the peak"""
    r = np.exp(-np.pi * bw / SR)
    w = TAU * f / SR
    g = (1 - r) * np.sqrt(1 - 2 * r * np.cos(2 * w) + r * r)
    return lfilter([g], [1, -2 * r * np.cos(w), r * r], x, axis=0)


def sweep_lp(x, f):
    """one-pole low pass whose corner follows the array f (two passes)"""
    a = 1 - np.exp(-TAU * np.minimum(f, SR * 0.4) / SR)
    y = np.empty_like(x)
    s = 0.0
    u = 0.0
    for i in range(len(x)):          # only used for short effects
        s += a[i] * (x[i] - s)
        u += a[i] * (s - u)
        y[i] = u
    return y


def sweep_bp(x, f, q=2.0):
    """state variable band pass with a moving centre"""
    g = 2 * np.sin(np.pi * np.minimum(f, SR * 0.16) / SR)
    y = np.empty_like(x)
    l = b = 0.0
    d = 1.0 / q
    for i in range(len(x)):
        l += g[i] * b
        h = x[i] - l - d * b
        b += g[i] * h
        y[i] = b
    return y


# ------------------------------------------------------------------ envelopes
def adsr(dur, a=0.01, d=0.2, s=0.6, r=0.2):
    n = int((dur + r) * SR)
    t = secs(n)
    e = np.minimum(t / max(a, 1e-4), 1.0)
    e = np.where(t > a, s + (1 - s) * np.exp(-(t - a) / max(d, 1e-3)), e)
    e = np.where(t > dur, e * np.exp(-(t - dur) * 5.0 / max(r, 1e-3)), e)
    k = min(300, n)
    e[-k:] *= np.linspace(1, 0, k)
    return e


def decay(n, t60):
    return np.exp(-6.9 * secs(n) / t60)


def fade(x, a=0.002, b=0.01):
    k = max(int(a * SR), 1)
    m = max(int(b * SR), 1)
    x = x.copy()
    x[:k] *= np.linspace(0, 1, k).reshape((-1,) + (1,) * (x.ndim - 1))
    x[-m:] *= np.linspace(1, 0, m).reshape((-1,) + (1,) * (x.ndim - 1))
    return x


# ------------------------------------------------------------------ oscillators
def saw(f, ph=0.0):
    """band-limited sawtooth from an array of frequencies"""
    d = f / SR
    p = (ph + np.cumsum(d)) % 1.0
    y = 2 * p - 1
    a = p < d
    u = p / d
    y = np.where(a, y - (2 * u - u * u - 1), y)
    b = p > 1 - d
    u = (p - 1) / d
    return np.where(b, y - (u * u + 2 * u + 1), y)


def sine(f, ph=0.0):
    return np.sin(TAU * (ph + np.cumsum(f) / SR))


# ------------------------------------------------------------------ plucked strings
_cache = {}


def _string(p, dur, bright, pick, t60, soft, seed):
    key = ("ks", round(float(p), 2), round(dur, 1), bright, pick, t60, soft, seed)
    if key in _cache:
        return _cache[key]
    f = float(hz(p))
    n0 = int(SR / f - soft)
    f0 = SR / (n0 + soft)
    n = int(dur * SR * max(f / f0, 1.0) * 1.02) + 64
    r = np.random.default_rng(seed + int(p * 10))
    e = np.zeros(n)
    b = r.uniform(-1, 1, n0)
    b = lp(np.tile(b, 3), 600 + 9000 * bright, 1)[n0:2 * n0]
    k = max(int(n0 * pick), 1)
    b = b - 0.92 * np.roll(b, k)
    e[:n0] = (b - b.mean()) * (0.5 - 0.5 * np.cos(np.linspace(0, TAU, n0))) ** 0.25
    g = 10 ** (-3.0 * n0 / (SR * t60))
    a = np.zeros(n0 + 2)
    a[0] = 1
    a[n0] = -g * (1 - soft)
    a[n0 + 1] = -g * soft
    y = lfilter([1.0], a, e)
    y /= np.abs(y).max() + 1e-9
    _cache[key] = (y, f / f0)
    return _cache[key]


def _bend(y, ratio, n, cents):
    """play y back along a path of pitch offsets"""
    pos = np.cumsum(ratio * 2.0 ** (cents[:n] / 1200.0))
    return np.interp(pos, np.arange(len(y)), y, right=0.0)


def gayageum(p, dur, v=0.8, vib=None, slide=0.0, ring=1.0):
    """silk zither: soft finger, wooden body, the left hand rocks the string afterwards"""
    t60 = (4.6 - (p - 48) * 0.055) * ring
    L = max(min(dur + 0.9, 3.6), 0.6)
    y, r = _string(p, L + 0.5, 0.18 + 0.22 * round(v, 1), 0.17, max(t60, 1.1), 0.42, 3)
    n = int(L * SR)
    t = secs(n)
    c = np.zeros(n)
    if vib is None:
        vib = 34.0 if dur > 0.55 else 0.0
    if vib:
        c += vib * np.sin(TAU * 5.3 * (t - 0.16)) * np.clip((t - 0.16) / 0.25, 0, 1) * np.exp(-np.maximum(t - 0.9, 0) * 1.2)
    if slide:
        c += slide * (1 - np.clip(t / 0.09, 0, 1)) ** 2
    c += 9 * np.exp(-t / 0.02)
    x = _bend(y, r, n, c)
    x = x + 0.55 * reson(x, 215, 60) + 0.45 * reson(x, 430, 110) + 0.25 * reson(x, 980, 260)
    x = peak(x, 2600, -3.5, 0.8)
    x += 0.05 * v * bp(noise(n, 5), 900, 3600) * np.exp(-t / 0.006)
    e = np.exp(-np.maximum(t - dur, 0) * 2.4)
    e[-1500:] *= np.linspace(1, 0, 1500)
    return x * e * v * 0.55


def harp(p, dur, v=0.7):
    y, r = _string(p, 4.0, 0.10 + 0.12 * round(v, 1), 0.31, max(5.0 - (p - 48) * 0.05, 1.4), 0.5, 11)
    n = int(min(dur + 1.8, 3.8) * SR)
    x = _bend(y, r, n, np.zeros(n))
    x = x + 0.5 * reson(x, 180, 70) + 0.3 * reson(x, 360, 120)
    return fade(x * np.exp(-np.maximum(secs(n) - dur, 0) * 1.4), 0.001, 0.1) * v * 0.6


def pizz(p, dur, v=0.8):
    y, r = _string(p, 1.4, 0.16, 0.22, 0.75, 0.5, 17)
    n = int(1.1 * SR)
    x = _bend(y, r, n, 14 * np.exp(-secs(n) / 0.03))
    x = x + 0.8 * reson(x, 260, 90) + 0.5 * reson(x, 520, 160)
    return fade(lp(x, 3200), 0.001, 0.15) * v * 0.7


def geomungo(p, dur, v=0.9):
    """low zither struck with a bamboo stick"""
    y, r = _string(p, min(dur, 2.4) + 1.0, 0.34, 0.09, 2.6, 0.38, 23)
    n = int((min(dur, 2.4) + 0.7) * SR)
    t = secs(n)
    x = _bend(y, r, n, 26 * np.exp(-t / 0.05))
    x = x + 0.7 * reson(x, 120, 40) + 0.5 * reson(x, 320, 90)
    x += 0.16 * v * bp(noise(n, 9), 500, 2200) * np.exp(-t / 0.010)
    return fade(x * np.exp(-np.maximum(t - dur, 0) * 4), 0.001, 0.1) * v * 0.6


# ------------------------------------------------------------------ struck things with pitch
def piano(p, dur, v=0.6):
    key = ("pf", round(float(p), 2), round(dur, 1), round(v, 1))
    if key in _cache:
        return _cache[key]
    f = float(hz(p))
    L = min(dur + 1.1, 6.0)
    n = int(L * SR)
    t = secs(n)
    x = np.zeros(n)
    B = 0.00032 * 2 ** ((p - 60) / 14)
    m = int(min(9000 / f, 26))
    base = 5.5 * 2 ** (-(p - 60) / 17)
    for k in range(1, m + 1):
        fk = f * k * np.sqrt(1 + B * k * k)
        a = abs(np.sin(np.pi * k / 7.3)) / k ** (1.55 - 0.65 * v) * np.exp(-k * (0.17 - 0.12 * v) * (f / 262) ** 0.4)
        T = base / (1 + 0.32 * k)
        e = 0.72 * np.exp(-3.2 * t / T) + 0.28 * np.exp(-0.9 * t / T)
        for d in (-0.35, 0.4):
            x += 0.5 * a * e * np.sin(TAU * fk * (1 + d * 0.00028) * t + k * 1.7 * d)
    x += 0.035 * v * lp(noise(n, 2), 900) * np.exp(-t / 0.018)
    x *= np.minimum(t / 0.0025, 1)
    x *= np.exp(-np.maximum(t - dur, 0) * 5.5)
    x = fade(x, 0.0005, 0.06) * (0.35 + 0.65 * v) * 0.9
    _cache[key] = x
    return x


def bell(p, dur=2.0, v=0.6, kind="celesta"):
    f = float(hz(p))
    n = int(2.6 * SR)
    t = secs(n)
    q = {"celesta": [(1, 1, 1.9), (4.0, 0.35, 0.55), (10.2, 0.10, 0.16), (2.0, 0.10, 1.2)], "glass": [(1, 1, 2.4), (2.76, 0.30, 1.2), (5.4, 0.16, 0.6), (8.9, 0.06, 0.3)],
         "music": [(1, 1, 1.5), (3.0, 0.22, 0.7), (6.3, 0.20, 0.28), (9.5, 0.06, 0.12)]}[kind]
    x = sum(a * np.sin(TAU * f * r * t) * np.exp(-3.4 * t / T) for r, a, T in q if f * r < 16000)
    return fade(x * np.minimum(t / 0.0015, 1), 0.0005, 0.2) * v * 0.5


def stone(p, dur=2.0, v=0.6):
    """pyeongyeong: a hanging slab of stone struck with a horn mallet - clear, dry, a little cold"""
    f = float(hz(p))
    n = int(2.4 * SR)
    t = secs(n)
    x = sum(a * np.sin(TAU * f * r * t + k) * np.exp(-6.9 * t / T) for k, (r, a, T) in enumerate([(1, 1, 2.0), (1.006, 0.35, 1.5), (1.52, 0.20, 0.50), (2.71, 0.34, 0.42), (4.18, 0.16, 0.20), (6.3, 0.08, 0.10)]) if f * r < 15000)
    k = int(0.02 * SR)
    x[:k] += bp(noise(k, int(p)), 1800, 6500) * np.exp(-np.arange(k) / SR * 260) * 0.35
    return fade(x * np.minimum(t / 0.0012, 1), 0.0005, 0.25) * v * 0.46


def marimba(p, dur=1.0, v=0.7):
    """a wooden bar over a tube: round knock, the tube sings on"""
    f = float(hz(p))
    L = float(np.clip(1.5 - (p - 48) * 0.022, 0.5, 1.6))
    n = int(L * SR)
    t = secs(n)
    x = np.sin(TAU * f * t) * np.exp(-6.9 * t / L) + (0.16 + 0.22 * v) * np.sin(TAU * f * 3.93 * t) * np.exp(-6.9 * t / (L * 0.24)) + 0.10 * v * np.sin(TAU * f * 9.6 * t) * np.exp(-6.9 * t / 0.07)
    k = int(0.012 * SR)
    x[:k] += bp(noise(k, int(p) + 3), 300, 2200) * np.exp(-np.arange(k) / SR * 420) * (0.25 + 0.3 * v)
    return fade(x * np.minimum(t / 0.0015, 1), 0.0006, 0.06) * v * 0.56


def bipa(p, dur=1.0, v=0.7):
    """pear shaped lute with silk strings: warm, short, picked with the nails"""
    t60 = 2.3 - (p - 48) * 0.026
    L = float(np.clip(dur + 0.5, 0.5, 2.2))
    y, r = _string(p, L + 0.3, 0.30 + 0.25 * round(v, 1), 0.23, max(t60, 0.7), 0.30, 7)
    n = int(L * SR)
    y = _bend(y, r, n, 7 * np.exp(-secs(n) / 0.02))
    y = peak(peak(y, 230, 4.5, 1.1), 1150, 3.0, 1.2)
    return fade(lp(y, 5200, 1), 0.001, 0.08) * v * 0.9


def conch(notes, total, seed=1):
    """nagak: a great sea shell blown like a horn; one wide, hollow, breathing tone"""
    p, a = contour(notes, total, glide=0.10, vib=9, rate=4.2, late=0.5, scoop=190, orn=False, seed=seed, gap=0.94)
    f = hz(p)
    n = len(f)
    k = np.exp(-1 / (0.11 * SR))
    a = lfilter([1 - k], [1, -k], a)
    b = np.clip(a, 0, 1)
    ph = TAU * np.cumsum(f) / SR
    x = np.sin(ph) + (0.30 + 0.35 * b) * np.sin(2 * ph + 0.4) + (0.12 + 0.30 * b) * np.sin(3 * ph) + 0.16 * b * np.sin(4 * ph + 1) + 0.10 * b * np.sin(5 * ph) + 0.05 * b * np.sin(7 * ph)
    w = noise(n, seed + 17)
    return (peak(peak(x, 420, 4, 1.3), 980, 2.5, 1.4) * 0.34 + 0.07 * bp(w, 350, 2400)) * a


def wash(L=4.0, v=0.5, seed=3):
    """a drum full of beads tilted from side to side: the sound of a wave, in stereo"""
    n = int(L * SR)
    t = secs(n) / L
    e = np.sin(np.pi * np.clip(t, 0, 1)) ** 1.6
    out = np.zeros((n, 2))
    for c in (0, 1):
        w = noise(n, seed + c)
        out[:, c] = (bp(w, 900, 5200) * (0.35 + 0.65 * t) + 0.5 * bp(w, 260, 900) * (1 - t)) * e * (0.8 + 0.2 * np.sin(TAU * (0.7 * t + 0.25 * c)))
    return out * v * 0.30


def gong(p, L=5.0, v=0.8, rise=0.35, bright=1.0, seed=4):
    """jing: a wide bronze gong whose note swells and wavers"""
    f = float(hz(p))
    n = int(L * SR)
    t = secs(n)
    r = np.random.default_rng(seed)
    x = np.zeros(n)
    for k, (m, a) in enumerate([(1, 1.0), (1.51, 0.35), (2.02, 0.55), (2.62, 0.3), (3.07, 0.32), (3.9, 0.2), (4.7, 0.2), (5.8, 0.14), (7.1, 0.1), (9.2, 0.07), (11.7, 0.05)]):
        T = L * 0.9 / (1 + 0.55 * k)
        w = 1 + 0.004 * np.sin(TAU * (2.2 + 0.5 * r.random()) * t + r.random() * 6) * np.exp(-t / 2)
        e = np.exp(-4.2 * t / T) * (1 - 0.65 * np.exp(-t / (0.02 + rise * 0.3 * (1 if k > 2 else 0.4))))
        x += a * (bright ** k) * e * np.sin(TAU * np.cumsum(f * m * w) / SR + r.random() * 6)
    x += 0.10 * bp(noise(n, 8), 300, 3000) * np.exp(-t / 0.03)
    return fade(x, 0.002, 0.3) * v * 0.42


def kkwaenggwari(v=0.8, L=0.5, damp=False):
    """small bright gong of the farmers' band"""
    n = int((0.10 if damp else L) * SR)
    t = secs(n)
    x = np.zeros(n)
    for k, (f, a) in enumerate([(612, .8), (1180, 1), (1690, .9), (2310, .8), (2960, .6), (3720, .5), (4610, .4), (5900, .3), (7400, .2)]):
        x += a * np.sin(TAU * f * (1 + 0.01 * np.exp(-t / 0.02)) * t + k) * np.exp(-t * (7 + 2.6 * k) / (L * 2.4))
    x += 0.6 * hp(noise(n, 14), 3000) * np.exp(-t / 0.008)
    return fade(x, 0.0008, 0.03) * v * 0.22


# ------------------------------------------------------------------ lines: one breath, many notes
def contour(notes, total, glide=0.045, vib=28.0, rate=5.2, late=0.22, scoop=60.0, orn=True, seed=1, gap=0.88):
    """notes: (start sec, length sec, midi, velocity).  returns pitch (midi) and loudness over time"""
    n = int(total * SR)
    pit = np.zeros(n)
    amp = np.zeros(n)
    t = secs(n)
    r = np.random.default_rng(seed)
    prev_end = -9.0
    first = True
    for i, (s, d, p, v) in enumerate(notes):
        a = int(s * SR)
        b = min(int((s + d) * SR), n)
        nxt = notes[i + 1][0] if i + 1 < len(notes) else 1e9
        tied = s - prev_end < 0.03
        legato = nxt - (s + d) < 0.03
        u = t[a:b] - s
        c = np.zeros(b - a)
        if not tied:
            c -= scoop / 100 * np.exp(-u / 0.035)
        elif orn and d > 0.42 and r.random() < 0.34:        # a quick turn from the neighbour above
            c += 2.0 * (u < 0.07) * (u > 0.0)
        if d > late + 0.12:
            k = np.clip((u - late) / 0.35, 0, 1)
            c += vib / 100 * k * np.sin(TAU * (rate + 0.25 * r.standard_normal()) * u)
        if orn and d > 1.3 and r.random() < 0.3:            # falls away at the end
            c -= 1.0 * np.clip((u - d + 0.22) / 0.22, 0, 1) ** 2
        pit[a:b] = p + c
        m = b
        q = int(min(nxt, s + d + 0.5) * SR)
        pit[m:min(q, n)] = p
        at = 0.055 if not tied else 0.028
        e = np.minimum(u / at, 1.0)
        if tied:
            e = 0.62 + 0.38 * e
        e = e * (1 - 0.18 * np.exp(-((u - d * 0.3) / (d * 0.5 + 0.05)) ** 2) * 0)
        swell = 0.86 + 0.14 * np.sin(np.pi * np.clip(u / max(d, 0.05), 0, 1)) if d > 0.5 else 1.0
        L = d if legato else d * gap
        rel = np.where(u > L, np.exp(-(u - L) / 0.05), 1.0)
        amp[a:b] = np.maximum(amp[a:b], e * v * swell * rel)
        if not legato:
            k = np.arange(min(int(0.25 * SR), n - b)) / SR
            amp[b:b + len(k)] = np.maximum(amp[b:b + len(k)], amp[b - 1] * np.exp(-k / 0.05))
        prev_end = s + d
    first_p = notes[0][2]
    pit = np.where(pit == 0, first_p, pit)
    k = np.exp(-1 / (glide * 0.35 * SR))
    pit = lfilter([1 - k], [1, -k], pit, zi=[pit[0] * k])[0]
    pit = lfilter([1 - k], [1, -k], pit, zi=[pit[0] * k])[0]
    k = np.exp(-1 / (0.008 * SR))
    amp = lfilter([1 - k], [1, -k], amp)
    return pit, amp


def daegeum(notes, total, seed=1, vib=30.0, air=1.0, buzz=0.5):
    """bamboo flute: round tone, plenty of breath, the reed skin rattles when blown hard"""
    p, a = contour(notes, total, vib=vib, seed=seed, scoop=70)
    f = hz(p)
    n = len(f)
    ph = TAU * np.cumsum(f) / SR
    tr = 1 + 0.10 * np.sin(TAU * 5.1 * secs(n) + 0.8) * np.clip(a, 0, 1)
    a = a * tr
    b = np.clip(a, 0, 1)
    x = np.sin(ph) + (0.30 + 0.35 * b) * np.sin(2 * ph + 0.4) + (0.10 + 0.26 * b) * np.sin(3 * ph + 1.0) + 0.14 * b * np.sin(4 * ph) + 0.08 * b * b * np.sin(5 * ph + 2) + 0.04 * b * b * np.sin(6 * ph)
    sk = hp(np.tanh(3.2 * x * (0.3 + b)), 2400) * b ** 2 * 0.16 * buzz
    w = noise(n, seed + 40)
    br = 0.11 * bp(w, 700, 2600) + 0.05 * hp(w, 3200)
    on = np.clip(np.gradient(uniform_filter1d(a, 600)) * SR * 0.10, 0, 1)
    x = x * a * 0.42 + sk + air * br * (a * 0.55 + on * 0.9)
    return lp(peak(x, 900, 2, 0.8), 9500)


def danso(notes, total, seed=2):
    """small high flute, light"""
    p, a = contour(notes, total, vib=22, rate=5.8, seed=seed, scoop=40)
    f = hz(p)
    ph = TAU * np.cumsum(f) / SR
    x = np.sin(ph) + 0.16 * np.sin(2 * ph) + 0.10 * np.sin(3 * ph)
    w = noise(len(f), seed + 3)
    return x * a * 0.40 + 0.05 * bp(w, 1800, 5200) * a


def haegeum(notes, total, seed=1, vib=38.0):
    """two-string fiddle: nasal, singing, always sliding"""
    p, a = contour(notes, total, glide=0.075, vib=vib, rate=5.6, late=0.14, scoop=130, seed=seed)
    f = hz(p)
    n = len(f)
    j = lfilter([0.002], [1, -0.998], noise(n, seed + 9)) * 0.5
    x = saw(f * (1 + 0.0016 * j))
    x = 0.55 * x + 0.45 * saw(f * 1.0012, 0.3)
    b = np.clip(a, 0, 1)
    lo = lp(x, 1700, 2)
    hi = lp(x, 5200, 2)
    y = lo * (1 - 0.55 * b) + hi * (0.15 + 0.55 * b)
    y = peak(peak(peak(peak(y, 480, 4, 1.4), 1150, 6, 2.0), 2500, 5, 2.2), 3600, 3, 2)
    y = hp(y, 180)
    y += 0.035 * bp(noise(n, seed + 11), 1500, 6000)
    return y * a * 0.30


def horn(notes, total, seed=1, voices=3, bright=1.0):
    """warm brass section"""
    p, a = contour(notes, total, glide=0.02, vib=6, late=0.4, scoop=25, orn=False, seed=seed, gap=0.93)
    f = hz(p)
    n = len(f)
    k = np.exp(-1 / (0.045 * SR))
    a = lfilter([1 - k], [1, -k], a)
    x = sum(saw(f * (1 + d), h) for d, h in zip(np.linspace(-0.0022, 0.0024, voices), np.linspace(0, 0.8, voices))) / voices
    b = np.clip(a, 0, 1)
    d = lp(x, 520, 2)
    m = lp(x, 1500 * bright, 2)
    h = lp(x, 3600 * bright, 2)
    y = d * (1 - b) + m * b * (1 - 0.6 * b) + h * 0.75 * b * b
    return peak(y, 420, 3, 1) * a * 0.62


def cello(notes, total, seed=1):
    p, a = contour(notes, total, glide=0.05, vib=22, rate=5.0, late=0.2, scoop=30, orn=False, seed=seed)
    f = hz(p)
    x = 0.5 * saw(f) + 0.5 * saw(f * 1.0015, 0.4)
    b = np.clip(a, 0, 1)
    y = lp(x, 800, 2) * (1 - 0.4 * b) + lp(x, 2600, 2) * 0.5 * b
    y = peak(peak(y, 240, 4, 1.2), 620, 3, 1.4) + 0.02 * bp(noise(len(f), 5), 900, 4000)
    return y * a * 0.42


def taepyeongso(notes, total, seed=1, vib=46.0):
    """the shawm of hunters and soldiers: a reed in a wooden cone, loud, proud, bending into every note"""
    p, a = contour(notes, total, glide=0.055, vib=vib, rate=6.1, late=0.12, scoop=150, seed=seed, gap=0.92)
    f = hz(p)
    n = len(f)
    j = lfilter([0.002], [1, -0.998], noise(n, seed + 21)) * 0.5
    ph = np.cumsum(f * (1 + 0.0022 * j)) / SR
    u = ph % 1.0
    x = np.where(u < 0.24, np.sin(np.pi * u / 0.24), -0.18)                        # the reed opens for a quarter of the time
    x = lp(x, 7800, 2)
    b = np.clip(a, 0, 1)
    y = peak(peak(peak(peak(x, 1250, 7, 1.6), 2300, 4, 2.0), 3300, 6, 2.2), 620, -3, 1.0)
    y = hp(y, 320) * (0.62 + 0.38 * b) + lp(y, 1900, 2) * 0.35 * (1 - b)
    on = np.clip(np.gradient(uniform_filter1d(a, 500)) * SR * 0.06, 0, 1)
    y = np.tanh(1.5 * y * (0.55 + 0.55 * b)) / 1.3 + 0.030 * bp(noise(n, seed + 22), 1800, 7000) * (0.4 + on)
    return y * a * 0.34


def glass(p, dur, v=0.6, a=0.5, r=1.1, seed=3):
    """a wet finger on the rim of a glass, stereo"""
    n = int((dur + r) * SR)
    t = secs(n)
    e = adsr(dur, a, 0.6, 0.95, r)
    f = float(hz(p))
    rr = np.random.default_rng(int(p * 11) + seed)
    out = np.zeros((n, 2))
    for c in (0, 1):
        for m, g in ((1, 1.0), (2.0, 0.10), (2.76, 0.16), (5.4, 0.05)):
            d = 1 + 0.0009 * (rr.random() - 0.5)
            out[:, c] += g * np.sin(TAU * f * m * d * t + rr.random() * 6) * (1 + 0.16 * np.sin(TAU * (2.2 + 1.4 * rr.random()) * t + rr.random() * 6))
    out += 0.018 * bp(np.stack([noise(n, int(p) + 1), noise(n, int(p) + 2)], 1), f * 0.92, f * 1.1 + 200)
    return out * e[:, None] * v * 0.22


def trem(p, dur, v=0.6, bright=1.0, rate=11.0, a=0.2, r=0.4):
    """bows that shiver on one note"""
    x = strings(p, dur, v, bright, a, r)
    n = len(x)
    t = secs(n)
    k = 0.52 + 0.48 * np.abs(np.sin(np.pi * rate * t + 0.5 * np.sin(TAU * 0.7 * t)))
    return x * k[:, None]


# ------------------------------------------------------------------ sections
def strings(p, dur, v=0.6, bright=1.0, a=0.28, r=0.6):
    """a desk of violins or cellos holding one note, returned in stereo"""
    n = int((dur + r) * SR)
    e = adsr(dur, a, 1.0, 0.92, r)
    t = secs(n)
    out = np.zeros((n, 2))
    rr = np.random.default_rng(int(p * 7))
    for k in range(5):
        d = 1 + 0.0011 * (k - 2) + 0.0008 * np.sin(TAU * (0.15 + 0.1 * rr.random()) * t + rr.random() * 6) + 0.0014 * np.sin(TAU * (5.0 + rr.random() * 0.8) * t + rr.random() * 6) * np.clip(t - 0.35, 0, 1)
        x = saw(hz(p) * d, rr.random())
        q = 0.5 + 0.42 * (k - 2) / 2
        out += x[:, None] * np.array([np.cos(q * np.pi / 2), np.sin(q * np.pi / 2)])
    f = (900 + 2100 * v) * bright * (0.8 + 0.2 * 2 ** ((p - 60) / 24))
    out = hp(lp(out, f, 2), 70)
    return peak(out, 300, 1.5, 0.8) * e[:, None] * v * 0.16


def spicc(p, dur=0.12, v=0.8):
    """short bow stroke of the low strings"""
    n = int(0.30 * SR)
    t = secs(n)
    f = np.full(n, float(hz(p)))
    x = saw(f * 1.001) + saw(f * 0.9988, 0.4) + 0.6 * saw(f * 1.0004, 0.7)
    e = np.minimum(t / 0.006, 1) * np.exp(-t / (0.05 + dur * 0.25))
    y = lp(x, 900 + 2400 * v, 2) * e + 0.10 * bp(noise(n, int(p)), 900, 4500) * np.exp(-t / 0.012)
    return fade(peak(y, 260, 3, 1), 0.001, 0.05) * v * 0.34


_VOW = {"a": [(760, 90, 1.0), (1180, 110, 0.55), (2600, 160, 0.22), (3500, 220, 0.12)], "o": [(420, 70, 1.0), (820, 90, 0.40), (2500, 170, 0.06), (3400, 220, 0.04)], "u": [(320, 60, 1.0), (720, 80, 0.16), (2300, 170, 0.03)],
        "e": [(520, 80, 1.0), (1850, 120, 0.40), (2550, 160, 0.25)], "i": [(300, 60, 1.0), (2250, 120, 0.30), (3000, 170, 0.22)]}


def choir(p, dur, v=0.6, vow="a", a=0.35, r=0.8):
    """many throats on one note, stereo"""
    n = int((dur + r) * SR)
    t = secs(n)
    e = adsr(dur, a, 1.2, 0.9, r)
    out = np.zeros((n, 2))
    rr = np.random.default_rng(int(p * 13))
    for k in range(6):
        d = 1 + 0.0024 * (rr.random() - 0.5) * 2 + 0.0035 * np.sin(TAU * (4.6 + rr.random()) * t + rr.random() * 6) * np.clip(t * 1.5, 0, 1)
        x = lp(saw(hz(p) * d, rr.random()), 5000, 1)
        q = 0.5 + 0.44 * (k - 2.5) / 2.5
        out += x[:, None] * np.array([np.cos(q * np.pi / 2), np.sin(q * np.pi / 2)])
    y = sum(g * reson(out, f, bw) for f, bw, g in _VOW[vow]) * 2.0
    y += 0.012 * bp(RNG.standard_normal((n, 2)), 1500, 6000)
    return y * e[:, None] * v * 0.30


# ------------------------------------------------------------------ drums
def _skin(f0, f1, t60, n, k=0.03):
    t = secs(n)
    return np.sin(TAU * np.cumsum(f1 + (f0 - f1) * np.exp(-t / k)) / SR) * np.exp(-6.9 * t / t60)


def kung(v=0.8):
    """janggu, left hand: soft and low"""
    n = int(0.6 * SR)
    t = secs(n)
    x = _skin(170, 92, 0.55, n) + 0.35 * _skin(280, 178, 0.28, n) + 0.20 * lp(noise(n, 31), 700) * np.exp(-t / 0.02)
    return fade(x, 0.001, 0.05) * v * 0.8


def deok(v=0.8, hi=1.0):
    """janggu, right hand: thin bamboo stick"""
    n = int(0.22 * SR)
    t = secs(n)
    x = 0.55 * _skin(520 * hi, 392 * hi, 0.16, n, 0.008) + 0.4 * _skin(900 * hi, 760 * hi, 0.09, n, 0.006) + 0.75 * bp(noise(n, 32), 1300, 6500) * np.exp(-t / 0.011)
    return fade(x, 0.0005, 0.03) * v * 0.62


def buk(v=0.8, f=78):
    """barrel drum"""
    n = int(0.9 * SR)
    t = secs(n)
    x = _skin(f * 1.8, f, 0.8, n, 0.035) + 0.4 * _skin(f * 3.1, f * 2.1, 0.35, n, 0.02) + 0.45 * bp(noise(n, 33), 200, 1800) * np.exp(-t / 0.014)
    return fade(np.tanh(1.3 * x), 0.001, 0.08) * v * 0.85


def rim(v=0.6):
    n = int(0.12 * SR)
    t = secs(n)
    x = np.sin(TAU * 1240 * t) * np.exp(-t / 0.012) + 0.7 * np.sin(TAU * 2140 * t) * np.exp(-t / 0.008) + 0.5 * bp(noise(n, 34), 1500, 7000) * np.exp(-t / 0.005)
    return fade(x, 0.0004, 0.02) * v * 0.5


def daego(v=0.9, f=52):
    """the great drum"""
    n = int(1.9 * SR)
    t = secs(n)
    x = 1.1 * _skin(f * 2.2, f, 1.7, n, 0.05) + 0.5 * _skin(f * 3.6, f * 1.62, 0.8, n, 0.03) + 0.28 * _skin(f * 5, f * 2.6, 0.4, n, 0.02) + 0.5 * lp(noise(n, 35), 1600) * np.exp(-t / 0.016)
    return fade(np.tanh(1.5 * x), 0.001, 0.2) * v


def shaker(v=0.4, L=0.07):
    n = int(L * 2.2 * SR)
    t = secs(n)
    return fade(hp(noise(n), 5200) * np.minimum(t / 0.012, 1) * np.exp(-t / L * 2.6), 0.001, 0.01) * v * 0.16


def sleigh(v=0.5, seed=5):
    """a strap of little brass bells"""
    r = np.random.default_rng(int(seed + v * 997))
    n = int(0.34 * SR)
    x = np.zeros(n)
    for _ in range(15):
        i = int(abs(r.normal(0, 0.016)) * SR)
        t = secs(n - i)
        f = r.uniform(3300, 7600)
        x[i:] += r.uniform(0.3, 1.0) * (np.sin(TAU * f * t) + 0.45 * np.sin(TAU * f * 1.52 * t + 1)) * np.exp(-t / r.uniform(0.03, 0.085))
    return fade(hp(x, 2600), 0.0006, 0.05) * v * 0.10


def wood(p=84, v=0.6):
    """bamboo clapper"""
    f = float(hz(p))
    n = int(0.25 * SR)
    t = secs(n)
    x = np.sin(TAU * f * t) * np.exp(-t / 0.030) + 0.5 * np.sin(TAU * f * 2.42 * t) * np.exp(-t / 0.014) + 0.25 * np.sin(TAU * f * 0.5 * t) * np.exp(-t / 0.04) + 0.2 * bp(noise(n, 36), 1000, 6000) * np.exp(-t / 0.004)
    return fade(x, 0.0005, 0.03) * v * 0.5


def cymbal(L=2.6, v=0.6, swell=False):
    n = int(L * SR)
    t = secs(n)
    x = np.zeros(n)
    r = np.random.default_rng(6)
    for f in [2050, 2790, 3380, 4120, 5230, 6170, 7410, 8630, 9880, 11200]:
        x += np.sign(np.sin(TAU * f * (1 + 0.02 * r.random()) * t)) * 0.12
    x = hp(x + 0.8 * hp(noise(n, 37), 4000), 2600)
    e = (t / L) ** 2.6 if swell else np.exp(-4.2 * t / L)
    return fade(x * e, 0.001, 0.05) * v * 0.22


# ------------------------------------------------------------------ room and master
_ir = {}


def room(x, size=2.2, dark=5200, wet=1.0, pre=0.018):
    """convolution with a made-up hall; returns only the reflections"""
    key = (size, dark, pre)
    if key not in _ir:
        n = int(size * 1.15 * SR)
        t = secs(n)
        r = np.random.default_rng(77)
        w = r.standard_normal((n, 2))
        lo = lp(w, 900, 1) * np.exp(-6.9 * t / (size * 1.10))[:, None]
        mi = bp(w, 900, 3200, 1) * np.exp(-6.9 * t / size)[:, None]
        hi = hp(lp(w, dark, 1), 3200, 1) * np.exp(-6.9 * t / (size * 0.55))[:, None]
        ir = hp((0.8 * lo + mi + 0.8 * hi) * np.minimum(t / 0.035, 1)[:, None], 120, 1)
        for k in range(9):
            j = int((0.011 + 0.0085 * k + 0.004 * r.random()) * SR)
            ir[j, k % 2] += 5.5 * 0.82 ** k * (1 if r.random() > 0.4 else -1)
        ir /= np.sqrt((ir ** 2).sum(0)).mean()
        _ir[key] = np.vstack([np.zeros((int(pre * SR), 2)), ir])
    ir = _ir[key]
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    return np.stack([fftconvolve(x[:, c], ir[:, c]) for c in range(2)], 1) * wet


def limit(x, top=0.89, look=0.006, rel=0.12):
    """brick-wall with a slow hand"""
    p = np.abs(x).max(1) if x.ndim == 2 else np.abs(x)
    k = int(look * SR)
    g = np.minimum(top / np.maximum(maximum_filter1d(p, 2 * k + 1), 1e-9), 1.0)
    a = np.exp(-1 / (rel * SR))
    d = 1 - g
    s = lfilter([1 - a], [1, -a], d[::-1])[::-1] * 0
    # peak hold with exponential recovery
    out = np.empty_like(d)
    c = 0.0
    step = 32
    dd = np.maximum.reduceat(d, np.arange(0, len(d), step))
    oo = np.empty_like(dd)
    b = a ** step
    for i in range(len(dd)):
        c = max(dd[i], c * b)
        oo[i] = c
    out = np.interp(np.arange(len(d)), np.arange(len(dd)) * step + step / 2, oo)
    g = 1 - uniform_filter1d(np.maximum(out, d), k)
    y = x * (g[:, None] if x.ndim == 2 else g)
    return np.clip(y, -top * 1.04, top * 1.04)


def loud(x):
    """rough loudness in dB (K-like weighting, gated)"""
    y = x if x.ndim == 2 else x[:, None]
    y = peak(hp(y, 60, 1), 3000, 4, 0.6)
    k = int(0.4 * SR)
    p = uniform_filter1d((y ** 2).mean(1), k)[::k // 2]
    p = p[p > p.max() * 1e-3] if len(p) else np.array([1e-12])
    return 10 * np.log10(p.mean() + 1e-12)
