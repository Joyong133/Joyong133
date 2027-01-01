"""Every sound effect, jingle and ambience of the game, made from noise, sines and the instruments in synth.py.
usage: python sfx.py OUT_DIR [names...]        writes OUT_DIR/sfx/*.ogg and OUT_DIR/amb/*.ogg"""
import os
import sys
import time
from score import *
from music import save

FX = {}


def fx(name, n=1, level=-20.0, q=4):
    def deco(f):
        FX[name] = (f, n, level, q)
        return f
    return deco


def Z(sec):
    return np.zeros(int(sec * SR))


def add(x, y, at=0.0, g=1.0):
    """mix y into x, growing x when needed"""
    i = int(at * SR)
    if len(x) < i + len(y):
        x = np.concatenate([x, np.zeros((i + len(y) - len(x),) + x.shape[1:])])
    if x.ndim == 2 and y.ndim == 1:
        y = np.stack([y, y], 1)
    x[i:i + len(y)] += y * g
    return x


def curve(pts, n):
    """smooth path through [(sec, value)] on a log scale"""
    t = secs(n)
    return np.exp(np.interp(t, [p[0] for p in pts], np.log([p[1] for p in pts])))


def ev(n, pts):
    return np.interp(secs(n), [p[0] for p in pts], [p[1] for p in pts])


def gust(sec, path, q=1.6, seed=1, shape=None):
    """air moving past: noise through a travelling band"""
    n = int(sec * SR)
    x = sweep_bp(noise(n, seed), curve(path, n), q)
    e = np.sin(np.pi * np.linspace(0, 1, n) ** 0.7) ** 1.5 if shape is None else ev(n, shape)
    return fade(x * e, 0.004, 0.02)


def thump(f0, f1, sec, k=0.03, drive=1.4):
    n = int(sec * SR)
    t = secs(n)
    return fade(np.tanh(drive * np.sin(TAU * np.cumsum(f1 + (f0 - f1) * np.exp(-t / k)) / SR) * np.exp(-6.0 * t / sec)), 0.001, 0.02)


def burst(sec, lo, hi, k, seed=1):
    n = int(sec * SR)
    return fade(bp(noise(n, seed), lo, hi) * np.exp(-secs(n) / k), 0.0006, 0.01)


def grains(sec, rate, lo, hi, seed=1, k=0.004, env_=None):
    """crackle: a rain of tiny ticks"""
    r = np.random.default_rng(seed)
    n = int(sec * SR)
    x = np.zeros(n + SR // 10)
    for _ in range(r.poisson(rate * sec)):
        t = r.random() * sec
        if env_ is not None and r.random() > np.interp(t, [p[0] for p in env_], [p[1] for p in env_]):
            continue
        m = int(k * 6 * SR)
        f = np.exp(r.uniform(np.log(lo), np.log(hi)))
        g = np.sin(TAU * f * secs(m) + r.random() * 6) * np.exp(-secs(m) / (k * r.uniform(0.4, 1.6))) * r.random() ** 2
        i = int(t * SR)
        x[i:i + m] += g
    return x[:n]


def bubbles(sec, rate, lo=300, hi=1400, seed=1, env_=None):
    r = np.random.default_rng(seed)
    n = int(sec * SR)
    x = np.zeros(n + SR // 2)
    for _ in range(r.poisson(rate * sec)):
        t = r.random() * sec
        w = 1.0 if env_ is None else np.interp(t, [p[0] for p in env_], [p[1] for p in env_])
        L = r.uniform(0.02, 0.09)
        m = int(L * 3 * SR)
        f = np.exp(r.uniform(np.log(lo), np.log(hi)))
        u = secs(m)
        g = np.sin(TAU * np.cumsum(f * (1 + r.uniform(0.2, 1.6) * u / L * 0.4)) / SR) * np.exp(-u / L) * np.minimum(u / 0.002, 1)
        i = int(t * SR)
        x[i:i + m] += g * r.uniform(0.2, 1) * w
    return x[:n]


def flame(sec, seed=1, shape=None, low=1.0):
    n = int(sec * SR)
    w = noise(n, seed)
    fl = 1 + 0.5 * lp(noise(n, seed + 1), 14, 1) * 12
    x = lp(w, 420) * 2.4 * low * fl + 0.5 * bp(w, 600, 2600) * fl + 0.18 * hp(w, 3000)
    e = ev(n, shape) if shape else np.sin(np.pi * np.linspace(0, 1, n) ** 0.5)
    return fade((x + 1.6 * grains(sec, 60, 900, 6000, seed + 2, 0.003)) * e, 0.004, 0.05)


def tone(p, sec, k, v=1.0, parts=((1, 1),)):
    n = int(sec * SR)
    t = secs(n)
    f = float(hz(p))
    return fade(sum(a * np.sin(TAU * f * r * t) for r, a in parts) * np.exp(-t / k), 0.001, 0.03) * v


def metal(f, sec, v=1.0, seed=1, k=1.0):
    r = np.random.default_rng(seed)
    n = int(sec * SR)
    t = secs(n)
    x = sum(a * np.sin(TAU * f * m * t + r.random() * 6) * np.exp(-t * (3.0 + 2.2 * i) / (sec * k)) for i, (m, a) in enumerate([(1, 1), (2.32, .8), (3.86, .6), (5.12, .5), (6.9, .36), (8.7, .25), (11.1, .15)]) if f * m < 18000)
    return fade(x, 0.0006, 0.04) * v * 0.4


def shards(sec, rate, lo, hi, seed=1, env_=None, k=0.05):
    r = np.random.default_rng(seed)
    x = Z(sec + 0.4)
    for _ in range(r.poisson(rate * sec)):
        t = r.random() ** 1.7 * sec
        f = np.exp(r.uniform(np.log(lo), np.log(hi)))
        n = int(0.3 * SR)
        u = secs(n)
        g = (np.sin(TAU * f * u) + 0.4 * np.sin(TAU * f * 2.7 * u)) * np.exp(-u / (k * r.uniform(0.4, 1.7)))
        x = add(x, g, t, r.uniform(0.1, 0.6) * (1 - 0.6 * t / sec))
    return x


def throat(path, sec, vow="a", rough=0.3, breath=0.2, seed=1, shape=None, to=None, growl=34.0, size=1.0):
    """a creature's voice: buzzing source through a moving mouth. size > 1 makes a bigger body"""
    n = int(sec * SR)
    t = secs(n)
    f = curve(path, n)
    j = lp(noise(n, seed), 60, 1) * 3
    x = saw(f * (1 + 0.03 * rough * j)) + 0.5 * saw(f * 0.5 * (1 + 0.02 * j), 0.3) * rough
    x = np.tanh(x * (1 + 2 * rough))
    x *= 1 - rough * 0.6 * (0.5 + 0.5 * np.sin(TAU * np.cumsum(growl * (1 + 0.2 * j)) / SR))
    x = x + breath * 2.2 * noise(n, seed + 1)
    def mouth(v): return sum(g * reson(x, fr / size, bw / size * 1.4) for fr, bw, g in _V[v]) * 2.2
    y = mouth(vow)
    if to:
        k = np.linspace(0, 1, n) ** 0.8
        y = y * (1 - k) + mouth(to) * k
    y += 0.10 * hp(x, 3000)
    e = ev(n, shape) if shape else np.sin(np.pi * np.linspace(0, 1, n) ** 0.6)
    return fade(y * e, 0.006, 0.03)


import synth
_V = synth._VOW


def wet(x, size=1.0, k=0.25, dark=5500):
    """with a little room around it (mono stays mono)"""
    w = room(x, size, dark)
    if x.ndim == 1:
        w = w.mean(1)
    y = np.zeros((len(w),) + x.shape[1:])
    y[:len(x)] += x
    g = np.sqrt((x ** 2).sum() / max((w ** 2).sum(), 1e-9))
    return y + w * g * k


# ------------------------------------------------------------------ body and movement
@fx("step", 4, -27)
def _(s): return add(add(Z(.16), burst(.12, 140, 700, .022, s), 0, 1.0), grains(.09, 260, 1200, 5200, s + 9, .0025), 0.004, .35) + add(Z(.16), thump(120, 70, .08), 0, .25)


@fx("splash", 2, -19)
def _(s): return add(add(add(Z(1.2), burst(.9, 350, 4200, .13, s), 0, 1.0), burst(.7, 1200, 7000, .2, s + 3), .06, .4), bubbles(1.0, 70, 260, 1500, s, [(0, .2), (.15, 1), (1, 0)]), .05, .5)


@fx("splash_s", 3, -22)
def _(s): return add(add(Z(.4), burst(.3, 700, 5200, .05, s), 0, .8), bubbles(.35, 40, 500, 1900, s, [(0, 1), (.35, 0)]), .02, .6)


@fx("jump", 2, -23)
def _(s): return add(gust(.24, [(0, 420), (.12, 1300), (.24, 800)], 1.3, s), grains(.16, 160, 900, 3200, s), 0, .3)


@fx("land", 2, -21)
def _(s): return add(add(thump(140, 62, .22), burst(.2, 150, 1200, .04, s), 0, .9), grains(.2, 200, 900, 4200, s, .003, [(0, 1), (.2, 0)]), .01, .4)


@fx("slam", 3, -15.5)
def _(s): return wet(add(add(add(thump(150, 36, .95, .05, 2.2), burst(.6, 90, 1500, .09, s), 0, 1.3), grains(.9, 160, 400, 3600, s, .006, [(0, 1), (.9, 0)]), .03, .9), burst(.5, 1500, 6000, .03, s + 2), 0, .35), 1.2, .3)


@fx("whoosh", 3, -21)
def _(s): return gust(.42, [(0, 320), (.18, 1700 + 200 * s), (.42, 420)], 1.4, s)


@fx("dash", 2, -20)
def _(s): return add(gust(.34, [(0, 700), (.06, 3000), (.34, 600)], 1.2, s, [(0, 0), (.03, 1), (.12, .55), (.34, 0)]), thump(210, 80, .16), 0, .35)


@fx("kite", 2, -18)
def _(s):
    x = add(gust(.8, [(0, 500), (.12, 1900), (.8, 700)], 1.1, s, [(0, 0), (.05, 1), (.3, .5), (.8, 0)]), burst(.2, 200, 2600, .03, s), 0, 1.4)
    for i in range(5): x = add(x, burst(.09, 260, 1900 - 200 * i, .018, s + i), .05 + i * .052, .8 * .72 ** i)
    return add(x, gayageum(62, .4, .5, vib=0), .02, .25)


@fx("grab", 2, -23)
def _(s): return add(thump(230, 120, .1), grains(.14, 300, 700, 3600, s, .003, [(0, 1), (.14, 0)]), 0, .8)


@fx("swing", 4, -21)
def _(s): return add(gust(.21, [(0, 900 + 90 * s), (.08, 3600 + 260 * s), (.21, 1100)], 1.9, s, [(0, 0), (.05, 1), (.1, .7), (.21, 0)]), metal(3100 + 170 * s, .3, 1, s, .6), .03, .05)


@fx("swing_big", 3, -19)
def _(s): return add(gust(.40, [(0, 260), (.17, 1500 + 160 * s), (.40, 340)], 1.6, s, [(0, 0), (.12, 1), (.22, .7), (.4, 0)]), gust(.3, [(0, 1400), (.12, 4200), (.3, 1500)], 1.6, s + 5), .05, .4)


@fx("eat", 1, -21)
def _(s):
    x = Z(1.0)
    for i in range(3): x = add(add(x, grains(.10, 420, 700, 4600, i + 3, .004, [(0, 1), (.1, 0)]), i * .21, 1.0), burst(.06, 300, 1500, .015, i), i * .21, .6)
    for i, p in enumerate((74, 78, 81)): x = add(x, bell(p, 1, .5, "music"), .62 + i * .06, .5)
    return x


@fx("break", 2, -17.5)
def _(s): return add(add(add(thump(200, 80, .2), burst(.25, 400, 5000, .035, s), 0, 1.2), shards(.7, 46, 1100, 6200, s, k=.03), .01, .9), grains(.6, 120, 600, 3000, s + 4, .006, [(0, 1), (.6, 0)]), .02, .8)


@fx("guard", 2, -18)
def _(s): return add(add(metal(520 + 30 * s, 1.0, 1.0, s, .8), burst(.1, 900, 6000, .01, s), 0, .9), thump(180, 100, .14), 0, .5)


@fx("hurt", 3, -19)
def _(s): return add(add(thump(220, 78, .24, .03, 2), burst(.16, 300, 2400, .026, s), 0, 1.0), tone(50 - s, .3, .07, 1, ((1, 1), (2.02, .5), (3.1, .3))), 0, .35)


@fx("dodge", 1, -18.5)
def _(s):
    x = add(Z(1.2), gust(.5, [(0, 500), (.1, 3800), (.5, 500)], 1.5, 3), 0, .8)
    for i, p in enumerate((86, 90, 93, 98)): x = add(x, bell(p, 1, .5, "glass"), .03 + i * .035, .35)
    return wet(x, 1.6, .5)


@fx("down", 1, -18)
def _(s):
    x = add(thump(140, 48, .5), burst(.3, 150, 1000, .06, 2), 0, .7)
    for i, p in enumerate((69, 65, 62, 57)): x = add(x, gayageum(p, .7, .6), .12 + i * .16, .8)
    return wet(x, 1.8, .4)


@fx("swap", 1, -19)
def _(s):
    x = gust(.32, [(0, 600), (.12, 2600), (.32, 900)], 1.4, 5)
    for i, p in enumerate((74, 81)): x = add(x, bell(p, 1, .6), .02 + i * .05, .55)
    return x


# ------------------------------------------------------------------ blows
@fx("hit", 4, -17.5)
def _(s): return add(add(burst(.18, 900, 6500, .016 + .002 * s, s), thump(260 + 20 * s, 96, .14, .02, 2), 0, .85), metal(2100 + 260 * s, .35, 1, s, .5), .002, .16)


@fx("hit_big", 3, -15)
def _(s): return wet(add(add(add(burst(.35, 500, 5200, .035, s), thump(210, 52, .42, .035, 2.4), 0, 1.2), metal(900 + 120 * s, .7, 1, s, .6), .002, .22), grains(.35, 150, 700, 4000, s, .004, [(0, 1), (.35, 0)]), .02, .5), .8, .2)


@fx("glint", 1, -21)
def _(s): return wet(add(metal(2637, .8, 1, 3, .9), tone(100, .5, .12, .5), 0, .5), 1.0, .3)


@fx("bow", 3, -20)
def _(s): return add(add(pizz(52 + s, .2, .9), burst(.05, 1500, 7000, .006, s), 0, .5), gust(.3, [(0, 1200), (.05, 4600), (.3, 1600)], 2.0, s, [(0, 0), (.02, 1), (.3, 0)]), .015, .55)


@fx("bow_big", 1, -17.5)
def _(s):
    x = add(add(pizz(45, .3, 1), pizz(57, .3, .8), 0, .6), gust(.7, [(0, 900), (.06, 5200), (.7, 900)], 1.6, 4, [(0, 0), (.03, 1), (.7, 0)]), .015, .8)
    for i, p in enumerate((81, 88, 93)): x = add(x, bell(p, 1, .6, "glass"), .03 + i * .03, .35)
    return wet(x, 1.6, .4)


# ------------------------------------------------------------------ five energies
def leaf(sec, seed, shape): return hp(noise(int(sec * SR), seed), 2600) * ev(int(sec * SR), shape) * (1 + .6 * np.sin(TAU * 23 * secs(int(sec * SR))))


def dragon(sec, seed, f=1.0): return throat([(0, 95 * f), (sec * .35, 190 * f), (sec, 80 * f)], sec, "o", .55, .5, seed, to="a", growl=27, size=1.5)


@fx("skill_wood", 1, -17)
def _(s):
    x = add(gust(.75, [(0, 380), (.2, 2400), (.75, 500)], 1.2, 2, [(0, 0), (.1, 1), (.4, .6), (.75, 0)]), leaf(.7, 3, [(0, 0), (.15, .4), (.7, 0)]), 0, .5)
    return wet(add(x, daegeum([(.02, .10, 74, .7), (.12, .10, 78, .8), (.22, .34, 81, .9)], .8, buzz=.8), 0, .55), 1.2, .3)


@fx("skill_fire", 1, -16.5)
def _(s): return wet(add(add(flame(1.0, 2, [(0, 0), (.06, 1), (.35, .7), (1.0, 0)]), gust(.6, [(0, 300), (.2, 1600), (.6, 300)], 1.2, 7), 0, 1.0), thump(130, 50, .4), 0, .7), 1.0, .2)


@fx("skill_earth", 1, -16)
def _(s): return wet(add(add(add(gust(.35, [(0, 700), (.15, 2300), (.35, 900)], 1.5, 3), thump(110, 38, .9, .06, 2), .18, 1.2), grains(1.0, 200, 200, 2400, 4, .008, [(0, .2), (.2, 1), (1, 0)]), .15, 1.1), burst(.8, 70, 500, .25, 5), .16, 1.0), 1.4, .3)


@fx("skill_metal", 1, -16.5)
def _(s): return wet(add(add(add(metal(660, 1.3, 1, 5, 1.0), metal(990, 1.1, .6, 6), .01), thump(170, 60, .4), 0, 1.0), bell(88, 1, .7, "glass"), .06, .5), 1.6, .35)


@fx("skill_water", 1, -17)
def _(s):
    x = add(add(burst(.9, 500, 5200, .16, 3), bubbles(1.0, 90, 350, 1900, 3, [(0, .3), (.2, 1), (1, 0)]), 0, .7), gust(.6, [(0, 700), (.2, 2800), (.6, 900)], 1.4, 2), 0, .7)
    for i, p in enumerate((71, 74, 76, 79, 83, 86)): x = add(x, harp(p, .4, .7), i * .045, .5)
    return wet(x, 1.5, .35)


@fx("burst", 1, -17)
def _(s):
    n = int(.55 * SR); r = np.sin(TAU * np.cumsum(curve([(0, 180), (.55, 1300)], n)) / SR) * np.linspace(0, 1, n) ** 2 * .35
    x = add(add(r, gust(.6, [(0, 300), (.55, 4200), (.6, 4000)], 1.2, 4, [(0, 0), (.5, 1), (.6, 0)]), 0, .8), daego(.9), .5, 1.0)
    return wet(add(x, gong(50, 2.6, .8, .2), .5, .9), 1.8, .35)


@fx("burst_wood", 1, -14.5)
def _(s): return wet(add(add(add(dragon(1.5, 3, 1.1), gust(1.4, [(0, 300), (.4, 2600), (1.4, 400)], 1.0, 5), 0, 1.6), leaf(1.4, 6, [(0, 0), (.4, .6), (1.4, 0)]), 0, .7), daegeum([(.1, .25, 74, .8), (.35, .2, 81, .9), (.55, .7, 86, 1)], 1.5, buzz=1), 0, .5), 1.8, .35)


@fx("burst_fire", 1, -13.5)
def _(s): return wet(add(add(add(thump(140, 32, 1.4, .08, 2.6), flame(2.0, 5, [(0, 0), (.04, 1), (.6, .8), (2.0, 0)], 1.4), 0, 1.3), burst(.7, 200, 4000, .12, 5), 0, 1.4), grains(1.8, 90, 700, 5000, 8, .005, [(0, 1), (1.8, 0)]), .1, 1.0), 1.8, .3)


@fx("burst_earth", 1, -13.5)
def _(s):
    x = add(add(gust(.6, [(0, 400), (.3, 1900), (.6, 500)], 1.3, 6), thump(120, 28, 1.7, .1, 2.6), .42, 1.6), burst(1.4, 60, 700, .35, 7), .42, 1.8)
    return wet(add(add(x, grains(1.6, 240, 180, 2600, 9, .010, [(0, 1), (1.6, 0)]), .42, 1.3), gong(38, 3, .7, .2), .42, .5), 2.0, .35)


@fx("burst_metal", 1, -14)
def _(s): return wet(add(add(add(gong(45, 3.4, 1, .1, 1.05), metal(523, 2.2, 1, 7, 1.2), 0, .8), thump(150, 36, 1.0, .06, 2.4), 0, 1.4), burst(.5, 600, 5000, .06, 4), 0, 1.0), 2.2, .35)


@fx("burst_water", 1, -14.5)
def _(s):
    x = add(add(burst(1.8, 300, 5200, .4, 8), bubbles(1.8, 120, 260, 1700, 8, [(0, 1), (1.8, 0)]), 0, .8), thump(130, 40, .9), 0, .9)
    for i, p in enumerate((64, 67, 71, 74, 76, 79, 83, 86, 88, 91)): x = add(x, harp(p, .6, .8), i * .05, .55)
    return wet(add(x, choir(76, .8, .7, "a", .1, .8).mean(1), .1, 1.2), 2.2, .4)


@fx("react_wildfire", 1, -16)
def _(s): return wet(add(flame(1.1, 9, [(0, 0), (.05, 1), (.5, .7), (1.1, 0)]), gust(.7, [(0, 500), (.2, 2600), (.7, 500)], 1.2, 8), 0, .9), 1, .2)


@fx("react_glaze", 1, -17)
def _(s):
    x = burst(.2, 800, 5000, .03, 2)
    for i, p in enumerate((69, 76, 81, 85)): x = add(x, metal(float(hz(p)) * 2, 1.0, .6, i, .9), i * .025, .5)
    return wet(x, 1.5, .4)


@fx("react_vein", 1, -16.5)
def _(s): return wet(add(add(metal(740, 1.2, 1, 9, 1), metal(1108, 1.0, .7, 4), .03), grains(.5, 220, 300, 3000, 5, .007, [(0, 1), (.5, 0)]), 0, 1.0), 1.3, .3)


@fx("react_frost", 1, -17)
def _(s): return wet(add(add(shards(.9, 60, 2000, 7600, 6, k=.06), burst(.3, 2500, 9000, .05, 6), 0, .8), bell(95, 1, .6, "glass"), .02, .5), 1.6, .4)


@fx("react_sprout", 1, -17.5)
def _(s):
    x = add(leaf(.7, 9, [(0, 0), (.1, .5), (.7, 0)]) * .6, grains(.4, 120, 250, 1200, 3, .012), 0, .7)
    for i, p in enumerate((67, 71, 74, 79, 83)): x = add(add(x, wood(p, .8), i * .05, .8), bell(p + 12, 1, .4, "music"), i * .05, .35)
    return wet(x, 1.1, .3)


@fx("react_split", 1, -15.5)
def _(s): return wet(add(add(burst(.25, 500, 5200, .02, 11), thump(190, 52, .5, .04, 2.4), 0, 1.1), grains(.7, 260, 250, 2600, 12, .009, [(0, 1), (.7, 0)]), 0, 1.3), 1.1, .25)


@fx("react_mire", 1, -17)
def _(s): return add(add(bubbles(.9, 60, 90, 420, 5, [(0, 1), (.9, 0)]), burst(.5, 100, 800, .1, 8), 0, 1.1), thump(120, 55, .3), 0, .7)


@fx("react_steam", 1, -14.5)
def _(s): return wet(add(add(thump(150, 40, .7, .05, 2.4), burst(1.4, 2200, 9000, .35, 4), 0, 1.0), burst(.5, 250, 3000, .07, 4), 0, 1.4), 1.3, .25)


@fx("react_molten", 1, -16)
def _(s): return wet(add(add(add(metal(392, 1.2, 1, 8, .9), bubbles(1.0, 40, 110, 520, 9, [(0, 1), (1, 0)]), 0, .9), burst(.9, 2600, 8000, .2, 9), .04, .5), thump(130, 48, .5), 0, .8), 1.2, .25)


def bolt(sec, seed):
    n = int(sec * SR)
    x = noise(n, seed) * (np.sign(np.sin(TAU * np.cumsum(90 + 70 * lp(noise(n, seed + 1), 30, 1) * 8) / SR)) > 0.2)
    return fade(hp(x, 1500) * np.exp(-secs(n) / (sec * .3)), .0005, .02)


@fx("react_thunder", 1, -14.5)
def _(s): return wet(add(add(bolt(.5, 3), burst(.4, 300, 6000, .035, 3), 0, 1.6), thump(170, 40, .8, .04, 2.4), .01, 1.2), 1.6, .35)


@fx("thunder", 2, -14)
def _(s):
    n = int(2.6 * SR); r = lp(noise(n, s + 20), 240) * (1 + 1.2 * lp(noise(n, s + 21), 5, 1) * 25) * np.exp(-secs(n) / .8)
    return wet(add(add(r * 3.0, bolt(.4, s + 5), 0, .9), burst(.5, 200, 5200, .05, s), 0, 1.6), 2.4, .35)


@fx("rock", 2, -17)
def _(s): return wet(add(add(grains(.8, 260, 160, 2200, s + 2, .010, [(0, .4), (.1, 1), (.8, 0)]), burst(.7, 60, 520, .2, s), 0, 1.6), thump(100, 40, .5), .05, 1.0), 1.0, .2)


@fx("pulse", 1, -20)
def _(s): return wet(add(thump(160, 60, .6, .08, 1.2), tone(57, .7, .2, .5, ((1, 1), (2, .4), (3, .15))), 0, .6), 1.4, .35)


@fx("freeze", 1, -18)
def _(s): return add(add(grains(.6, 320, 1800, 7800, 5, .005, [(0, .3), (.2, 1), (.6, 0)]), burst(.3, 1500, 7000, .05, 5), .18, .7), bell(91, 1, .6, "glass"), .2, .5)


@fx("fireball", 2, -18)
def _(s): return flame(.6, s + 3, [(0, 0), (.05, 1), (.6, 0)]) + gust(.6, [(0, 400), (.12, 1700), (.6, 380)], 1.3, s)


@fx("ignite", 2, -17.5)
def _(s): return add(flame(1.2, s + 6, [(0, 0), (.07, 1), (.25, .55), (1.2, 0)]), thump(120, 60, .2), .02, .5)


@fx("charge", 1, -18)
def _(s):
    n = int(1.7 * SR); f = curve([(0, 110), (1.7, 660)], n); e = np.linspace(0, 1, n) ** 1.6
    x = (np.sin(TAU * np.cumsum(f) / SR) + .5 * np.sin(TAU * np.cumsum(f * 1.5) / SR) + .3 * np.sin(TAU * np.cumsum(f * 2.01) / SR)) * e * .4
    return fade(x + .8 * sweep_bp(noise(n, 4), curve([(0, 300), (1.7, 4200)], n), 1.6) * e, .01, .08)


# ------------------------------------------------------------------ monsters
@fx("notice_goblin", 2, -19)
def _(s): return throat([(0, 210 + 20 * s), (.08, 380), (.16, 300), (.26, 470), (.42, 240)], .42, "e", .45, .15, s, [(0, 0), (.03, 1), (.13, .3), (.18, 1), (.42, 0)], "a", 46, .82)


@fx("wind_goblin", 2, -20)
def _(s): return throat([(0, 190), (.25, 330 + 20 * s)], .30, "o", .5, .2, s + 3, [(0, 0), (.05, .7), (.25, 1), (.3, 0)], "e", 50, .85)


@fx("die_goblin", 2, -18.5)
def _(s): return add(throat([(0, 520), (.12, 430), (.6, 120)], .6, "e", .5, .25, s + 6, None, "u", 40, .85), wood(74, .8), 0, .4)


@fx("notice_brute", 1, -16.5)
def _(s): return wet(throat([(0, 70), (.25, 128), (.9, 62)], .95, "o", .75, .25, 4, None, "a", 28, 1.45), 1, .15)


@fx("wind_brute", 1, -18)
def _(s): return throat([(0, 64), (.5, 118)], .55, "u", .75, .3, 5, [(0, 0), (.1, .6), (.48, 1), (.55, 0)], "o", 26, 1.45)


@fx("die_brute", 1, -16)
def _(s): return wet(add(throat([(0, 140), (.3, 105), (1.2, 42)], 1.3, "a", .8, .3, 6, None, "u", 24, 1.5), thump(110, 36, .7), .85, 1.0), 1, .2)


@fx("notice_mask", 1, -19)
def _(s):
    n = int(.8 * SR); f = curve([(0, 480), (.3, 900), (.8, 560)], n) * (1 + .03 * np.sin(TAU * 7 * secs(n)))
    return wet(fade((np.sin(TAU * np.cumsum(f) / SR) * .5 + .4 * sweep_bp(noise(n, 3), f * 2, 5)) * np.sin(np.pi * np.linspace(0, 1, n)), .01, .05), 1.6, .5)


@fx("wind_mask", 1, -20)
def _(s): return add(gust(.6, [(0, 300), (.55, 1500), (.6, 1500)], 3, 4, [(0, 0), (.5, 1), (.6, 0)]), wood(79, .7), 0, .4)


@fx("die_mask", 1, -18)
def _(s):
    n = int(1.0 * SR); f = curve([(0, 1000), (1.0, 220)], n) * (1 + .05 * np.sin(TAU * 9 * secs(n)))
    return wet(add(fade(np.sin(TAU * np.cumsum(f) / SR) * np.exp(-secs(n) / .4), .005, .05) * .6, burst(.2, 500, 4000, .03, 2), 0, .9), 1.6, .4)


@fx("notice_general", 1, -17)
def _(s): return wet(add(add(grains(1.0, 280, 120, 1200, 3, .014, [(0, .3), (.3, 1), (1, 0)]), burst(1.0, 60, 380, .4, 3), 0, 2), throat([(0, 48), (.4, 74), (1.0, 44)], 1.0, "u", .8, .2, 3, None, "o", 20, 1.8), 0, .6), 1.4, .25)


@fx("wind_general", 1, -18)
def _(s): return add(grains(.7, 300, 140, 1400, 7, .012, [(0, .3), (.6, 1), (.7, 0)]), burst(.7, 60, 420, .4, 7), 0, 1.8)


@fx("die_general", 1, -14.5)
def _(s): return wet(add(add(thump(110, 30, 1.2, .08, 2.4), grains(1.6, 260, 140, 2600, 8, .012, [(0, 1), (.5, .6), (1.6, 0)]), 0, 1.7), burst(1.2, 70, 800, .25, 8), 0, 1.6), 1.4, .25)


@fx("notice_boar", 2, -18)
def _(s): return throat([(0, 150), (.1, 105), (.18, 170), (.36, 95)], .4, "u", .9, .7, s + 2, [(0, 0), (.02, 1), (.11, .15), (.16, 1), (.4, 0)], "o", 33, 1.2)


@fx("wind_boar", 1, -18.5)
def _(s): return throat([(0, 120), (.3, 88), (.55, 160)], .6, "u", .9, .9, 8, [(0, 0), (.05, 1), (.25, .3), (.5, 1), (.6, 0)], "e", 31, 1.2)


@fx("die_boar", 1, -17.5)
def _(s): return throat([(0, 420), (.15, 610), (.7, 150)], .75, "e", .7, .35, 9, None, "u", 37, 1.0)


@fx("notice_shade", 1, -19)
def _(s): return wet(gust(1.1, [(0, 900), (.4, 2600), (1.1, 700)], 5, 5) + .6 * gust(1.1, [(0, 420), (.5, 760), (1.1, 300)], 9, 6), 2.2, .6)


@fx("wind_shade", 1, -20)
def _(s): return wet(gust(.6, [(0, 500), (.55, 2200), (.6, 2200)], 6, 7, [(0, 0), (.5, 1), (.6, 0)]), 1.6, .5)


@fx("die_shade", 1, -17.5)
def _(s): return wet(gust(1.3, [(0, 2600), (1.3, 240)], 4, 8, [(0, 0), (.05, 1), (1.3, 0)]) + .5 * throat([(0, 300), (1.3, 90)], 1.3, "u", .3, 1.0, 3, [(0, 0), (.1, 1), (1.3, 0)], "o", 30, 1.3), 2.4, .6)


@fx("roar", 3, -11.5)
def _(s):
    a = throat([(0, 62), (.5, 128 + 10 * s), (1.2, 104), (2.4, 48)], 2.4, "o", .8, .45, s, [(0, 0), (.15, .8), (.6, 1), (1.5, .8), (2.4, 0)], "a", 27, 1.8)
    b = throat([(0, 93), (.5, 205), (1.2, 160), (2.4, 70)], 2.4, "a", .7, .6, s + 4, [(0, 0), (.2, .7), (.6, 1), (2.4, 0)], "o", 35, 1.4)
    return wet(a + .6 * b + .5 * burst(2.4, 50, 260, .9, s) * 2, 2.6, .4)


@fx("hiss", 2, -18)
def _(s): n = int(1.1 * SR); return fade(bp(noise(n, s), 2800, 9500) * ev(n, [(0, 0), (.08, 1), (.5, .5), (1.1, 0)]) * (1 + .5 * lp(noise(n, s + 1), 30, 1) * 8), .005, .05)


@fx("breath", 1, -14.5)
def _(s): return wet(flame(2.6, 14, [(0, 0), (.2, 1), (1.9, .9), (2.6, 0)], 1.3) + 1.2 * gust(2.6, [(0, 400), (.6, 1300), (2.6, 500)], 1.0, 14, [(0, 0), (.2, 1), (1.9, .9), (2.6, 0)]), 1.8, .25)


# ------------------------------------------------------------------ the second land
def clack(seed, f=1.0, n=5, gap=.055):
    """shell on shell"""
    x = Z(.1 + n * gap)
    for i in range(n): x = add(add(x, wood(86 + 3 * ((i + seed) % 2) + 12 * np.log2(f), .9), i * gap, .8), burst(.03, 900 * f, 5200 * f, .005, seed + i), i * gap, .8)
    return x


@fx("notice_crab", 2, -18.5)
def _(s): return add(add(clack(s, .8, 6, .05), bubbles(.5, 50, 260, 900, s, [(0, 1), (.5, 0)]), .05, .6), throat([(0, 120), (.2, 210), (.4, 110)], .42, "u", .95, .7, s, None, "e", 52, 1.0), .04, .35)


@fx("wind_crab", 2, -19.5)
def _(s): return add(clack(s + 3, .62, 4, .085), bubbles(.5, 36, 200, 700, s + 2), .0, .5)


@fx("die_crab", 1, -17)
def _(s): return wet(add(add(add(clack(4, .6, 7, .07), shards(.6, 40, 700, 3200, 5, k=.02), .05, .9), thump(150, 60, .3), .32, 1.0), bubbles(.9, 60, 200, 900, 7, [(0, 0), (.3, 1), (.9, 0)]), .2, .7), .8, .2)


@fx("clank", 3, -18)
def _(s): return add(add(add(metal(410 + 37 * s, .7, 1, s, .7), wood(74 + s, 1.0), 0, 1.0), burst(.07, 1200, 7000, .008, s), 0, .8), thump(210, 110, .12), 0, .6)


@fx("shell_break", 1, -14.5)
def _(s): return wet(add(add(add(thump(180, 44, .5, .04, 2.4), shards(.8, 70, 900, 5200, 4, k=.03), 0, 1.2), metal(330, 1.0, 1, 5, .8), 0, .8), burst(.3, 400, 5000, .04, 4), 0, 1.3), 1.2, .25)


@fx("notice_straw", 1, -19)
def _(s):
    n = int(1.2 * SR); f = curve([(0, 300), (.4, 520), (1.2, 250)], n) * (1 + .05 * np.sin(TAU * 5.5 * secs(n)))
    return wet(add(.5 * fade(np.sin(TAU * np.cumsum(f) / SR) * np.sin(np.pi * np.linspace(0, 1, n)), .02, .1) + .5 * gust(1.2, [(0, 500), (.4, 1500), (1.2, 400)], 6, 4), leaf(1.0, 4, [(0, 0), (.3, .6), (1.0, 0)]), 0, .9), 2.0, .5)


@fx("wind_straw", 2, -20)
def _(s): return add(leaf(.6, s + 2, [(0, 0), (.45, 1), (.6, 0)]) * .8, gust(.6, [(0, 400), (.5, 1800 + 200 * s), (.6, 1700)], 4, s, [(0, 0), (.5, 1), (.6, 0)]), 0, .7)


@fx("die_straw", 1, -17.5)
def _(s):
    n = int(1.3 * SR); f = curve([(0, 620), (1.3, 150)], n) * (1 + .07 * np.sin(TAU * 7 * secs(n)))
    return wet(add(fade(np.sin(TAU * np.cumsum(f) / SR) * np.exp(-secs(n) / .5), .01, .1) * .5 + .5 * gust(1.3, [(0, 1700), (1.3, 260)], 4, 6, [(0, 0), (.05, 1), (1.3, 0)]), leaf(1.2, 8, [(0, 1), (1.2, 0)]), .05, .9), 2.0, .5)


@fx("notice_buldol", 2, -18.5)
def _(s): return add(add(throat([(0, 300 + 30 * s), (.08, 470), (.2, 360), (.3, 240)], .32, "e", .6, .3, s + 2, [(0, 0), (.03, 1), (.2, .8), (.32, 0)], "a", 44, .7), grains(.3, 150, 700, 3800, s, .004), 0, .6), thump(190, 100, .12), 0, .6)


@fx("wind_buldol", 1, -18)
def _(s): return add(add(grains(.8, 170, 200, 1600, 5, .009, [(0, .3), (.3, 1), (.8, 0)]), burst(.8, 70, 520, .4, 6), 0, 1.4), flame(.8, 7, [(0, 0), (.2, .6), (.8, 0)]), 0, .4)


@fx("die_buldol", 1, -17.5)
def _(s): return add(add(thump(170, 60, .3), shards(.5, 50, 500, 2600, 8, k=.02), 0, 1.0), grains(.6, 200, 300, 2600, 8, .008, [(0, 1), (.6, 0)]), 0, 1.0)


@fx("cool", 2, -17)
def _(s):
    n = int(1.3 * SR)
    return wet(fade(bp(noise(n, s + 4), 2400, 10000) * ev(n, [(0, 0), (.03, 1), (.35, .55), (1.3, 0)]), .002, .1) + .5 * bubbles(1.3, 70, 400, 2200, s, [(0, 1), (1.3, 0)])[:n], 1.0, .2)


@fx("geyser", 2, -15.5)
def _(s):
    n = int(1.9 * SR)
    return wet(add(fade(bp(noise(n, s + 9), 700, 8500) * ev(n, [(0, 0), (.06, 1), (1.2, .7), (1.9, 0)]), .002, .15) + .9 * bp(noise(n, s + 3), 90, 420) * ev(n, [(0, 0), (.06, 1), (1.0, .6), (1.9, 0)]), thump(120, 46, .5), 0, .9), 1.4, .2)


@fx("grandpa", 3, -11.5)
def _(s):
    """the voice of a mountain"""
    a = throat([(0, 40), (.6, 74 + 6 * s), (1.5, 62), (2.8, 31)], 2.8, "u", .7, .35, s + 1, [(0, 0), (.25, .8), (.7, 1), (1.8, .8), (2.8, 0)], "a", 17, 2.3)
    b = throat([(0, 60), (.6, 112 + 8 * s), (1.5, 92), (2.8, 46)], 2.8, "o", .6, .4, s + 6, [(0, 0), (.3, .7), (.7, 1), (2.8, 0)], "a", 21, 1.9)
    return wet(a + .55 * b + 1.2 * grains(2.8, 190, 90, 900, s, .016, [(0, .2), (.6, 1), (2.8, 0)]) + 1.3 * burst(2.8, 40, 240, 1.0, s), 2.8, .4)


@fx("hum", 2, -17)
def _(s): return wet(throat([(0, 54), (.3, 66 + 5 * s), (.9, 48)], 1.0, "u", .5, .3, s + 3, None, "o", 15, 2.2) + .6 * grains(1.0, 150, 90, 700, s, .016, [(0, .4), (.3, 1), (1, 0)]), 1.8, .35)


@fx("quake", 2, -13)
def _(s): return wet(add(add(thump(120, 26, 1.6, .09, 2.6), burst(1.5, 45, 620, .32, s + 1), 0, 1.9), grains(1.5, 300, 120, 2400, s + 2, .011, [(0, 1), (1.5, 0)]), .02, 1.5), 1.9, .3)


@fx("lava", 2, -17.5)
def _(s): return add(add(bubbles(1.1, 34, 70, 300, s, [(0, 1), (1.1, 0)]), flame(1.0, s + 3, [(0, 0), (.1, .7), (1.0, 0)], 1.3), 0, .8), burst(.6, 60, 400, .14, s), 0, 1.0)


@fx("dive", 1, -18)
def _(s): return add(add(burst(.8, 260, 2600, .12, 4), bubbles(1.5, 80, 220, 1200, 5, [(0, .5), (.2, 1), (1.5, 0)]), .03, 1.0), thump(160, 70, .2), 0, .5)


@fx("pearl_shell", 1, -18)
def _(s):
    x = bubbles(.5, 40, 500, 1600, 2, [(0, 1), (.5, 0)]) * .5
    for i, p in enumerate((74, 79, 83, 88, 91)): x = add(add(x, bell(p + 12, 1, .5, "glass"), .08 + i * .07, .5), harp(p, .8, .8), .08 + i * .07, .6)
    return wet(x, 2.0, .5)


@fx("sumbi", 2, -18.5)
def _(s):
    """the whistle a diver lets out when she comes up"""
    n = int(1.1 * SR); f = curve([(0, 1250 + 120 * s), (.12, 1900 + 150 * s), (.5, 1760), (1.1, 1180)], n)
    return wet(fade(np.sin(TAU * np.cumsum(f) / SR) * ev(n, [(0, 0), (.08, 1), (.5, .7), (1.1, 0)]) * .6 + .5 * sweep_bp(noise(n, s), f, 9) * ev(n, [(0, 0), (.08, 1), (.6, .5), (1.1, 0)]), .01, .1), 2.2, .5)


@fx("steam", 1, -18.5)
def _(s):
    n = int(2.4 * SR)
    return wet(fade(bp(noise(n, 31), 1400, 9000) * ev(n, [(0, 0), (.3, 1), (1.6, .8), (2.4, 0)]) * (1 + .4 * lp(noise(n, 32), 12, 1) * 10), .01, .2), 1.4, .25)


# ------------------------------------------------------------------ things in the world
@fx("voice", 4, -20)
def _(s):
    v = ["a", "o", "e", "a"][(s - 1) % 4]; f = [235, 220, 250, 262][(s - 1) % 4]
    return lp(throat([(0, f * .94), (.03, f * 1.05), (.085, f * .92)], .088, v, .05, .05, s, [(0, 0), (.014, 1), (.05, .8), (.088, 0)], ["a", "u", "i", "o"][(s - 1) % 4], 30, .86), 5200)


@fx("rest", 1, -18)
def _(s):
    x = flame(1.4, 21, [(0, 0), (.2, .5), (1.4, 0)]) * .5
    for i, p in enumerate((50, 57, 62, 66, 69, 74, 78)): x = add(x, harp(p, 1.2, .7), i * .07, .8)
    return wet(x, 2.4, .5)


@fx("chest", 1, -18)
def _(s):
    n = int(.6 * SR); f = curve([(0, 210), (.2, 330), (.6, 260)], n); c = saw(f * (1 + .12 * lp(noise(n, 2), 40, 1) * 9)); c = bp(c, 500, 2400) * ev(n, [(0, 0), (.08, .7), (.3, .4), (.6, 0)]) * (np.sin(TAU * np.cumsum(f * .19) / SR) > .1)
    x = add(add(metal(1300, .25, 1, 3, .4), c, .10, .35), thump(170, 90, .2), .62, .9)
    return add(x, burst(.1, 300, 2000, .02, 3), .62, .7)


@fx("treasure", 1, -17.5)
def _(s):
    x = Z(2.0)
    for i, p in enumerate((62, 66, 69, 74, 78, 81, 86)): x = add(add(x, gayageum(p, .6, .8, vib=0), i * .055, .8), bell(p + 12, 1, .5), i * .055, .45)
    for p in (74, 78, 81, 86): x = add(x, bell(p, 1, .7, "music"), .48, .5)
    return wet(x, 2.0, .45)


@fx("seed", 1, -18)
def _(s):
    x = Z(1.4)
    for i, p in enumerate((86, 90, 93, 98, 102)): x = add(x, bell(p, 1, .7), i * .06, .7)
    return wet(add(x, gust(.5, [(0, 2000), (.4, 6000), (.5, 6000)], 3, 2), 0, .25), 2.0, .5)


@fx("pick", 2, -20)
def _(s): return add(add(leaf(.18, s, [(0, 0), (.02, 1), (.18, 0)]) * .5, pizz(67 + 2 * s, .15, .8), .02, .9), grains(.15, 200, 800, 3000, s, .004), 0, .4)


@fx("coin", 2, -19.5)
def _(s):
    x = Z(.8)
    for i in range(5): x = add(x, metal(2300 + 310 * ((i * 7 + s) % 5), .32, 1, i, .6), [0, .05, .11, .15, .24][i], [1, .8, .7, .8, .6][i])
    return x


@fx("forge", 1, -17)
def _(s):
    x = Z(2.0)
    for i, t in enumerate((0, .42, .84)): x = add(add(add(x, metal(830 + 14 * i, 1.0, 1, 2, .9), t, 1.0 if i < 2 else 1.3), thump(200, 90, .15), t, .8), burst(.06, 1500, 8000, .008, i), t, .8)
    return wet(x, 1.2, .3)


@fx("ring", 1, -17.5)
def _(s):
    x = gust(.5, [(0, 900), (.12, 3600), (.5, 900)], 1.5, 2) * .7
    for i, p in enumerate((78, 85, 90)): x = add(x, bell(p, 1, .8, "music"), i * .03, .7)
    return wet(x, 1.4, .4)


@fx("warp", 1, -17)
def _(s):
    x = gust(1.4, [(0, 400), (.9, 4800), (1.4, 1500)], 1.6, 3, [(0, 0), (.9, 1), (1.4, 0)])
    for i, p in enumerate((62, 66, 69, 74, 78, 81, 86, 90, 93)): x = add(x, bell(p, 1, .6, "glass"), i * .08, .45)
    return wet(x, 2.6, .6)


# ------------------------------------------------------------------ jingles (stereo)
def band(bpm, beats, f, level=-17.0, size=2.4):
    s = Song(bpm, beats, 3.0)
    for k, d, w, p in [("gay", -20, .34, .38), ("bell", -23, .45, .6), ("flute", -20, .36, .5), ("str", -23, .42, .5), ("drum", -23, .3, .5), ("harp", -23, .4, .64), ("gong", -27, .4, .5), ("brass", -22, .34, .45), ("choir", -24, .45, .5)]: s.ch(k, d, w, p)
    f(s)
    y = s.mix(level, size, loop=False, verbose=False)
    e = np.abs(y).max(1); k = np.nonzero(e > 0.004)[0]
    return fade(y[:k[-1] + 1], .002, .3)


@fx("light", 1, None)
def _(s):
    def f(s):
        s.put("gong", gong(38, 5, 1), 0, loose=0); s.put("drum", daego(.8), 0, loose=0); s.arp("harp", harp, prog("D:1 G/D:1 D:4"), [0, 1, 2, 3, 4, 5, 6, 7], .125, 50, .6)
        s.notes("gay", gayageum, mel("A4:.75 B4:.25 D5:.5 E5:.5 F#5:2.5", 0, .85)); s.notes("bell", bell, mel("A5:.75 B5:.25 D6:.5 E6:.5 F#6:2.5", 0, .6)); s.pad("str", strings, prog("D:1 G/D:1 D:3"), 5, 50, 78, .6, a=.12, r=1.6); s.pad("choir", choir, prog("D:1 G/D:1 D:3"), 3, 62, 78, .5, a=.2, r=1.6)
    return band(76, 5, f, -16.5, 3.0)


@fx("clear", 1, None)
def _(s):
    def f(s):
        s.notes("gay", gayageum, mel("D5:.5 E5:.5 F#5:.5 A5:.5 B5:.5 A5:.25 B5:.25 D6:2", 0, .9)); s.line("flute", daegeum, mel("-:2 B5:.5 A5:.25 B5:.25 D6:1.6", 0, .8), seed=2); s.beat("drum", [(kung, "x.x.x.xxX......."), (deok, "..x.x.xxX.......")], 0, 1, .25); s.put("drum", buk(.9), 3, loose=0)
        s.pad("str", strings, prog("G:2 A:1 D:2"), 4, 54, 76, .6, a=.08, r=1.0); s.notes("bell", bell, mel("-:3 D6:.1 F#6:.1 A6:1.5", 0, .6))
    return band(126, 5, f, -16.5, 2.0)


@fx("quest", 1, None)
def _(s):
    def f(s): s.notes("gay", gayageum, mel("A4:.5 D5:.5 E5:1.5", 0, .85)); s.notes("bell", bell, mel("-:.5 D6:.5 E6:1.5", 0, .5)); s.put("drum", wood(76, .7), 0, loose=0); s.pad("str", strings, prog("Asus4:2.4"), 3, 57, 72, .4, a=.2, r=.9)
    return band(120, 3, f, -18.5, 2.0)


@fx("join", 1, None)
def _(s):
    def f(s):
        s.line("flute", daegeum, mel("F#5:1 A5:.5 B5:.5 A5:1 D6:2.5", 0, .85), seed=5); s.pad("str", strings, prog("Bm7:1 G:1 A:1 D:2.5"), 5, 50, 76, .65, a=.15, r=1.3); s.line("brass", horn, mel("D4:1 G4:1 A4:1 A4:2.5", 0, .7), seed=3); s.arp("harp", harp, prog("Bm7:1 G:1 A:1 D:2"), [0, 1, 2, 3], .25, 57, .6); s.put("drum", daego(.8), 3, loose=0); s.beat("drum", [(kung, "x..xx.xx")], 0, 1, .375); s.notes("bell", bell, mel("-:3 F#6:.12 A6:.12 D7:1.5", 0, .55))
    return band(104, 5.5, f, -16.5, 2.6)


@fx("levelup", 1, None)
def _(s):
    def f(s): s.arp("harp", harp, prog("D:2"), list(range(9)), .2, 57, .8); s.notes("bell", bell, mel("D6:.2 F#6:.2 A6:.2 D7:1.6", .8, .7)); s.pad("str", strings, prog("G:1 D:2"), 4, 57, 78, .6, a=.1, r=1.0); s.notes("gay", gayageum, mel("-:1 A5:.33 B5:.33 D6:1.4", 0, .85)); s.put("drum", buk(.8), 1, loose=0)
    return band(112, 3.2, f, -17, 2.2)


@fx("pearl", 1, None)
def _(s):
    def f(s):
        s.pad("choir", choir, prog("Bm7:3 Gmaj7:3 D:5"), 5, 57, 81, .75, vow="a", a=1.2, r=2.0); s.pad("str", strings, prog("Bm7:3 Gmaj7:3 D:5"), 5, 50, 81, .6, a=1.4, r=2.0); s.arp("harp", harp, prog("Bm7:3 Gmaj7:3 D:4"), [0, 1, 2, 3, 4, 5, 6, 7, 8, 7, 6, 5], .25, 57, .6); s.notes("bell", bell, mel("F#6:1.5 A6:.5 B6:1 | D7:2 B6:1 | A6:1 F#6:1 A6:3", 0, .6)); s.put("gong", gong(38, 6, 1, .8), 6, loose=0); s.put("drum", daego(.9), 6, loose=0)
    return band(72, 11, f, -16, 3.4)


@fx("start", 1, None)
def _(s):
    def f(s):
        for i, p in enumerate((50, 54, 57, 62, 64, 66, 69, 74, 76, 78, 81, 86)): s.put("gay", gayageum(p, .8, .7, vib=0), i * .11, loose=0)
        s.put("gong", gong(45, 5, 1), 1.4, loose=0); s.put("drum", daego(.8), 1.4, loose=0); s.notes("bell", bell, mel("-:1.4 A6:.2 D7:1.5", 0, .55)); s.pad("str", strings, prog("D:3.5"), 4, 50, 74, .45, a=.5, r=1.5)
    return band(90, 4, f, -17, 3.0)


# ------------------------------------------------------------------ interface
@fx("ui_open", 1, -21)
def _(s): return add(add(gust(.18, [(0, 900), (.1, 2600), (.18, 1800)], 1.6, 3) * .6, gayageum(69, .3, .6, vib=0), .01, .8), gayageum(76, .3, .6, vib=0), .07, .8)


@fx("ui_close", 1, -22)
def _(s): return add(add(gust(.18, [(0, 2600), (.18, 900)], 1.6, 4) * .5, gayageum(76, .25, .5, vib=0), 0, .7), gayageum(69, .25, .5, vib=0), .06, .7)


@fx("ui_move", 2, -27)
def _(s): return wood(88 + s, .5)


@fx("ui_next", 1, -22)
def _(s): return add(wood(81, .6), bell(86, 1, .4, "music")[:int(.4 * SR)] * np.linspace(1, 0, int(.4 * SR)), .004, .6)


@fx("ui_no", 1, -22)
def _(s): return add(pizz(52, .15, .7), pizz(51, .15, .7), .09, .9)


@fx("ui_hint", 1, -21)
def _(s): return wet(add(bell(81, 1, .5, "music"), bell(88, 1, .5, "music"), .09, .8), 1.2, .3)


@fx("ui_count", 1, -18)
def _(s): return wet(add(buk(.7, 110), kkwaenggwari(.7), 0, .8), 1.0, .2)


@fx("gull", 3, -25)
def _(s):
    r = np.random.default_rng(s + 70)
    def cry(f0, L, k):
        n = int(L * SR); u = np.linspace(0, 1, n); f = f0 * (1 + .42 * np.sin(np.pi * np.minimum(u * 1.5, 1)) ** 1.3 - .16 * u); ph = TAU * np.cumsum(f * (1 + .012 * np.sin(TAU * 38 * secs(n)))) / SR
        x = sum(np.sin(ph * h + h) * g for h, g in ((1, .55), (2, 1.), (3, .75), (4, .35), (5, .22), (6, .12))); return fade(x * (1 - .30 * np.sin(TAU * 62 * secs(n)) ** 2) * np.sin(np.pi * u ** .6) ** .7 * k, .006, .03)
    f = r.uniform(620, 760); x = Z(.2); t = 0.0
    x = add(x, cry(f, .46, 1.), 0); t = .56
    for i in range(int(r.integers(2, 5))): x = add(x, cry(f * r.uniform(.96, 1.08), r.uniform(.17, .25), .8 - .12 * i), t); t += r.uniform(.24, .30)
    return wet(x, 1.8, .45)


@fx("oar", 2, -24)
def _(s):
    x = add(Z(.1), bubbles(.9, 60, 260, 900, s + 90, [(0, 0), (.15, 1), (.9, .1)]), .10, .9); x = add(x, gust(.8, [(0, 300), (.3, 900), (.8, 350)], .9, s + 5), .05, .9)
    n = int(.5 * SR); u = np.linspace(0, 1, n); f = 92 + 60 * u + 6 * np.sin(TAU * 5 * u); saw = 2 * ((np.cumsum(f) / SR) % 1) - 1          # the strap of the oar creaks
    return add(x, fade(bp(saw, 350, 1500, 1) * np.sin(np.pi * u) ** 2, .01, .05), .0, .28)


@fx("grind", 2, -19)
def _(s):
    """heavy stone turning on stone"""
    n = int(1.15 * SR); w = noise(n, s + 20); e = ev(n, [(0, 0), (.08, 1), (.85, .9), (1.0, .2), (1.15, 0)]); k = .55 + .45 * np.sign(np.sin(TAU * (17 + 3 * s) * secs(n) + 2 * slow_(n, 9, s))) * .6
    x = (lp(w, 240, 2) * 5.5 + .9 * bp(w, 300, 1100, 1) + .16 * hp(w, 2500, 1)) * k * e + 1.2 * grains(1.15, 90, 300, 2600, s + 3, .006)[:n] * e
    return wet(add(x, thump(105, 46, .5, .05), .98, 1.1), 1.1, .22)


def slow_(n, f, s): return np.interp(np.arange(n), np.linspace(0, n, max(int(n / SR * f) + 3, 4)), np.random.default_rng(s).uniform(0, 1, max(int(n / SR * f) + 3, 4)))


# ------------------------------------------------------------------ ambience (stereo loops)
def loop(x, k=2.0):
    """fold the end over the beginning so that the seam cannot be heard"""
    m = int(k * SR)
    w = np.linspace(0, 1, m)[:, None]
    y = x[:-m].copy()
    y[:m] = y[:m] * np.sqrt(w) + x[-m:] * np.sqrt(1 - w)
    return y


def two(f): return np.stack([f(1), f(2)], 1)


def slow(n, hz_, seed, lo=0.0, hi=1.0):
    x = np.interp(np.arange(n), np.linspace(0, n, max(int(n / SR * hz_) + 3, 4)), np.random.default_rng(seed).uniform(lo, hi, max(int(n / SR * hz_) + 3, 4)))
    return x


AMB = {}


def amb(name, level):
    def deco(f): AMB[name] = (f, level); return f
    return deco


@amb("wind", -27)
def _():
    n = int(22 * SR)
    def one(s): w = noise(n, s); a = slow(n, .35, s + 5); return bp(w, 180, 700, 1) * (.35 + a) + .5 * bp(w, 500, 1500, 1) * slow(n, .4, s + 7) ** 2 + .12 * hp(w, 3000, 1) * a ** 2
    return loop(two(one))


@amb("birds", -30)
def _():
    n = int(24 * SR); x = np.zeros((n, 2)); r = np.random.default_rng(12)
    def chirp(kind):
        L = r.uniform(.05, .12); m = int(L * SR); u = np.linspace(0, 1, m); f0 = r.uniform(2600, 4400)
        f = f0 * (1 + {0: .35 * np.sin(np.pi * u), 1: -.35 * u, 2: .28 * np.sin(TAU * 3 * u), 3: .4 * u}[kind]); return (np.sin(TAU * np.cumsum(f) / SR) + .15 * np.sin(TAU * np.cumsum(2 * f) / SR)) * np.sin(np.pi * u) ** .8
    t = .3
    while t < 22.5:
        k = int(r.integers(0, 4)); c = chirp(k); p = r.uniform(.1, .9); v = r.uniform(.2, 1) ** 1.5; g = r.uniform(.07, .16)
        for j in range(int(r.integers(2, 8))):
            i = int((t + j * g) * SR)
            if i + len(c) < n: x[i:i + len(c)] += c[:, None] * v * r.uniform(.7, 1) * np.array([np.cos(p * np.pi / 2), np.sin(p * np.pi / 2)])
        t += r.exponential(.9) + .25
    y = np.zeros((n, 2)); w = room(x, 1.8, 6000)[:n]; y += .5 * x + w * .8
    return loop(y + .02 * two(lambda s: bp(noise(n, s), 300, 2500, 1)))


@amb("night", -31)
def _():
    n = int(24 * SR); t = secs(n); x = np.zeros((n, 2)); r = np.random.default_rng(5)
    for i, (f, rate, p) in enumerate([(4350, 31, .2), (4720, 27, .8), (3900, 36, .55), (5150, 24, .35)]):
        on = slow(n, .7, i + 3) > .38; on = lp(on.astype(float), 6, 1).clip(0, 1); c = np.sin(TAU * f * t) * np.clip(np.sin(TAU * rate * t), 0, 1) ** 2 * on * (.5 + .5 * np.sin(TAU * (1.1 + .3 * i) * t) > .35)
        x += (lp(c, 9000, 1) * .5)[:, None] * np.array([np.cos(p * np.pi / 2), np.sin(p * np.pi / 2)])
    for k in range(7):                                     # frogs
        a = r.uniform(.5, 21); p = r.uniform(.1, .9)
        for j in range(int(r.integers(3, 7))):
            g = throat([(0, 120), (.05, 175), (.11, 130)], .12, "o", .6, .1, k + j, None, "e", 60, .7); i = int((a + j * .21) * SR); x[i:i + len(g)] += g[:, None] * .35 * np.array([np.cos(p * np.pi / 2), np.sin(p * np.pi / 2)])
    for a in (5.5, 15.8):                                  # owl
        for d, L in ((0, .32), (.55, .5)): m = int(L * SR); u = np.linspace(0, 1, m); g = np.sin(TAU * np.cumsum(330 * (1 + .06 * np.sin(np.pi * u))) / SR) * np.sin(np.pi * u) ** .6; i = int((a + d) * SR); x[i:i + m] += g[:, None] * .22 * np.array([.5, .9])
    return loop(.7 * x + .6 * room(x, 2.0, 5000)[:n] + .02 * two(lambda s: bp(noise(n, s + 8), 200, 900, 1)))


@amb("water", -26)
def _():
    n = int(18 * SR)
    def one(s): w = noise(n, s + 30); return .5 * bp(w, 350, 1600, 1) * (.7 + .3 * slow(n, 2.0, s)) + .22 * hp(w, 2500, 1) * (.6 + .4 * slow(n, 3.0, s + 2)) + .8 * bubbles(18, 55, 320, 1500, s + 6)
    return loop(two(one))


@amb("bamboo", -28)
def _():
    n = int(24 * SR); r = np.random.default_rng(9)
    def one(s): a = slow(n, .3, 40) ** 1.5; w = noise(n, s + 50); return hp(w, 2400, 1) * (.12 + a) * (.7 + .5 * slow(n, 7, s + 3)) + .4 * bp(w, 500, 1600, 1) * a
    x = two(one)
    for k in range(9): a = r.uniform(.5, 21); g = wood(r.uniform(60, 74), .9); i = int(a * SR); p = r.uniform(.1, .9); x[i:i + len(g)] += g[:, None] * r.uniform(.3, 1.0) * np.array([np.cos(p * np.pi / 2), np.sin(p * np.pi / 2)]) * 1.4
    return loop(.8 * x + .3 * room(x, 1.6, 5000)[:n])


@amb("surf", -27)
def _():
    """long slow waves that run up the sand and sink into it"""
    T = 30; n = int(T * SR); r = np.random.default_rng(21); t = secs(n); x = np.zeros((n, 2)); at_ = 0.4; waves = []
    while at_ < T - 1: waves.append((at_, r.uniform(.65, 1.), r.uniform(.15, .85), r.uniform(5.2, 7.5))); at_ += r.uniform(3.6, 5.6)
    for c in (0, 1):
        w, h = noise(n, 60 + c), noise(n, 64 + c); low, mid, top = lp(w, 260, 2) * 3.2, bp(w, 300, 1500, 1), hp(h, 2200, 1)
        for a, v, p, L in waves:
            u = (t - a) / L; e1 = np.where((u > 0) & (u < 1), np.sin(np.pi * np.clip(u, 0, 1) ** .55) ** 2.2, 0); e2 = np.where((u > .16) & (u < 1.25), np.exp(-np.clip(u - .30, 0, 9) * 3.6) * np.clip((u - .16) / .14, 0, 1), 0); g = v * (np.cos(p * np.pi / 2) if c == 0 else np.sin(p * np.pi / 2)) * 1.25
            x[:, c] += g * (e1 * (low * .8 + mid * .55) + e2 * (top * .55 + mid * .3))
        x[:, c] += .10 * mid + .05 * top
    x += (.20 * grains(T, 130, 2600, 9000, 8, .002)[:n] * np.interp(t, [a + q for a, v, p, L in waves for q in (0, .30 * L, .75 * L)], [q for a, v, p, L in waves for q in (.1, 1., .15)]))[:, None]
    return loop(x, 3.0)


@amb("rumble", -25)
def _():
    """the belly of a mountain of fire"""
    T = 24; n = int(T * SR); r = np.random.default_rng(33)
    def one(s): w = noise(n, s + 80); return lp(w, 95, 2) * 9 * (.45 + .55 * slow(n, .5, s + 1)) + lp(w, 260, 1) * 1.2 * slow(n, .8, s + 2) + .16 * bp(w, 500, 1800, 1) * slow(n, 1.5, s + 3) ** 2
    x = two(one); b = .9 * bubbles(T, 9, 70, 210, 3)[:n] + .22 * grains(T, 26, 500, 3500, 4, .005)[:n]; x += b[:, None]
    for k in range(6): a = r.uniform(.5, T - 3); g = thump(62, 30, 1.1, .12, 1.2); i = int(a * SR); p = r.uniform(.2, .8); x[i:i + len(g)] += g[:, None] * r.uniform(.3, .8) * np.array([np.cos(p * np.pi / 2), np.sin(p * np.pi / 2)])
    return loop(x + .25 * room(x, 2.4, 1200)[:n], 2.5)


if __name__ == "__main__":
    out = sys.argv[1]
    want = sys.argv[2:]
    os.makedirs(out + "/sfx", exist_ok=True); os.makedirs(out + "/amb", exist_ok=True)
    t0 = time.time()
    for k, (f, n, level, q) in FX.items():
        if want and k not in want:
            continue
        info = []
        for i in range(n):
            y = f(i + 1)
            if y.ndim == 1:
                y = hp(y, 45, 1)
            if level is not None:                          # same loudness for every variant, loudest 80 ms decide
                p = (y if y.ndim == 1 else y.mean(1)); w = peak(hp(p, 60, 1), 3000, 4, .6); m = int(.08 * SR)
                e = 10 * np.log10(uniform_filter1d(w ** 2, m).max() + 1e-12)
                y = y * 10 ** ((level + 6 - e) / 20)
            y = np.tanh(y * .95) / .95
            pk = np.abs(y).max()
            if pk > .95: y *= .95 / pk
            a = np.abs(y) if y.ndim == 1 else np.abs(y).max(1); y = y[:np.nonzero(a > (.0045 if level is not None else .002))[0][-1] + 1]; tail = min(.12, len(y) / SR * .3)       # drop the inaudible end
            save(fade(y, .0005, tail), "%s/sfx/%s%s.ogg" % (out, k, "" if n == 1 else "_%d" % i if i else ""), q)
            info.append("%.2fs pk%.2f" % (len(y) / SR, np.abs(y).max()))
        print("%-16s %s" % (k, "  ".join(info)), flush=True)
    for k, (f, level) in AMB.items():
        if want and k not in want:
            continue
        y = f(); y = y * 10 ** ((level + 6 - loud(y)) / 20); save(y, "%s/amb/%s.ogg" % (out, k), 3); print("amb %-12s %.1fs pk%.2f" % (k, len(y) / SR, np.abs(y).max()), flush=True)
    print("done in %.0f s" % (time.time() - t0))
