"""Notation, chords and the mixing desk."""
import itertools
import re
import numpy as np
from synth import *

QUAL = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "maj7": (0, 4, 7, 11), "m7": (0, 3, 7, 10), "sus4": (0, 5, 7), "sus2": (0, 2, 7), "add9": (0, 4, 7, 14), "madd9": (0, 3, 7, 14), "6": (0, 4, 7, 9), "m9": (0, 3, 7, 10, 14), "7sus4": (0, 5, 7, 10), "5": (0, 7), "maj9": (0, 4, 7, 11, 14), "dim": (0, 3, 6), "m6": (0, 3, 7, 9)}


def pc(s):
    return midi(s + "4") % 12


def mel(text, at=0.0, v=0.75, up=0, lift=0.012):
    """'A4:1.5 B4:.5 -:1 | ...' -> [(beat, length, midi, velocity)].  * accent, ' soft"""
    out = []
    t = at
    for w in text.replace("|", " ").split():
        p, d = w.split(":")
        acc = 1.0
        if d.endswith("*"):
            d = d[:-1]
            acc = 1.18
        if d.endswith("'"):
            d = d[:-1]
            acc = 0.8
        d = float(d)
        if p != "-":
            out.append([t, d, midi(p) + up, v * acc])
        t += d
    m = np.mean([n[2] for n in out])
    return [(a, d, p, float(np.clip(q * (1 + lift * (p - m)), 0.05, 1.0))) for a, d, p, q in out]


def prog(text, at=0.0):
    """'D:3 A/C#:3' -> [(beat, length, tones, bass)]"""
    out = []
    t = at
    for w in text.replace("|", " ").split():
        c, d = w.split(":")
        d = float(d)
        b = None
        if "/" in c:
            c, b = c.split("/")
        m = re.match(r"([A-G][#b]*)(.*)", c)
        r = pc(m[1])
        out.append((t, d, [(r + i) for i in QUAL[m[2]]], pc(b) if b else r))
        t += d
    return out


def length(text):
    return sum(float(w.split(":")[1].strip("*'")) for w in text.replace("|", " ").split())


def shift(notes, b):
    return [(n[0] + b,) + tuple(n[1:]) for n in notes]


def clash(name, notes, chords, beat=1.0):
    """melody notes that rub against the harmony on a strong place"""
    for t, d, p, _ in notes:
        for a, L, tones, _b in chords:
            if a - 1e-6 <= t < a + L - 1e-6:
                bad = [q for q in tones if (p - q) % 12 in (1,)]
                if bad and d >= beat:
                    print("   rub in %s at beat %.1f: note %d over %s" % (name, t, p % 12, [q % 12 for q in tones]))


def voicing(chords, k=4, lo=50, hi=70):
    """smooth inner voices: every chord takes the notes nearest to the last one"""
    out = []
    prev = None
    for t, d, tones, b in chords:
        pcs = sorted({q % 12 for q in tones})
        cand = [p for p in range(lo, hi + 1) if p % 12 in pcs]
        best = None
        for c in itertools.combinations(cand, k):
            miss = len(set(pcs[:]) - {p % 12 for p in c})
            s = miss * 6.0
            g = np.diff(c)
            s += sum(3.0 for x, y in zip(c, g) if y < 3 and x < 57) + sum(1.2 for y in g if y > 9) + sum(1.0 for y in g if y == 1)
            s += abs(np.mean(c) - (lo + hi) / 2) * 0.25
            if prev is not None:
                s += sum(abs(x - y) for x, y in zip(c, prev)) * 0.5
            if best is None or s < best[0]:
                best = (s, c)
        prev = best[1]
        out.append((t, d, prev))
    return out


class Song:
    def __init__(self, bpm, beats, tail=4.5, seed=1):
        self.spb = 60.0 / bpm
        self.beats = beats
        self.L = int(round(beats * self.spb * SR))
        self.n = self.L + int(tail * SR)
        self.bus = {}
        self.cfg = {}
        self.r = np.random.default_rng(seed)

    def ch(self, name, db=-20.0, wet=0.25, pan=0.5, width=0.0):
        """a channel of the desk: wanted loudness, how much goes to the hall, place on the stage"""
        self.bus[name] = np.zeros((self.n, 2))
        self.cfg[name] = (db, wet, pan)
        return name

    def put(self, name, x, beat, g=1.0, pan=None, loose=0.006):
        i = int((beat * self.spb + (self.r.normal(0, loose) if loose else 0)) * SR)
        i = max(i, 0)
        b = self.bus[name]
        m = min(len(x), self.n - i)
        if m <= 0:
            return
        p = self.cfg[name][2] if pan is None else pan
        if x.ndim == 1:
            b[i:i + m, 0] += x[:m] * g * np.cos(p * np.pi / 2) * 1.414
            b[i:i + m, 1] += x[:m] * g * np.sin(p * np.pi / 2) * 1.414
        else:
            b[i:i + m] += x[:m] * g

    # ---- players
    def notes(self, name, fn, notes, spread=0.0, loose=0.006, **k):
        for t, d, p, v in notes:
            self.put(name, fn(p, d * self.spb, float(np.clip(v * self.r.normal(1, 0.05), 0.05, 1)), **k), t, pan=self.cfg[name][2] + spread * (p - 66) / 24.0, loose=loose)

    def line(self, name, fn, notes, **k):
        """one player for the whole phrase"""
        if not notes:
            return
        s = min(n[0] for n in notes)
        e = max(n[0] + n[1] for n in notes)
        q = [((a - s) * self.spb + 0.05, d * self.spb, p, v) for a, d, p, v in notes]
        self.put(name, fn(q, (e - s) * self.spb + 0.8, **k), s - 0.05 / self.spb, loose=0)

    def arp(self, name, fn, chords, pat, step, lo=50, v=0.6, spread=0.012, accent=None, **k):
        """pat: steps through the chord, 0 = lowest; None rests; pattern restarts with every chord"""
        for t, d, tones, b in chords:
            pcs = [q % 12 for q in tones]
            lad = [p for p in range(lo, lo + 40) if p % 12 in pcs]
            m = int(round(d / step))
            for i in range(m):
                q = pat[i % len(pat)]
                if q is None:
                    continue
                w = v * (1.12 if i == 0 else 0.92 if i % 2 else 1.0) * (accent[i % len(accent)] if accent else 1)
                p = lad[q]
                self.put(name, fn(p, step * self.spb * 1.6, float(np.clip(w * self.r.normal(1, 0.06), 0.05, 1)), **k), t + i * step, pan=self.cfg[name][2] + spread * (p - 62), loose=0.005)

    def pad(self, name, fn, chords, k=4, lo=50, hi=70, v=0.5, over=0.15, **kw):
        for t, d, ps in voicing(chords, k, lo, hi):
            for p in ps:
                self.put(name, fn(p, d * self.spb + over, v, **kw), t, loose=0.012)

    def bass(self, name, fn, chords, pat, oct_=36, v=0.7, line=False, **k):
        """pat: list of (offset, length, interval) inside every chord; offsets beyond the chord are skipped"""
        out = []
        for t, d, tones, b in chords:
            r = oct_ + (b - oct_) % 12
            for o, L, iv in pat:
                if o < d - 1e-6:
                    out.append((t + o, min(L, d - o), r + iv, v))
        if line:
            self.line(name, fn, out, **k)
        else:
            self.notes(name, fn, out, **k)

    def beat(self, name, pats, at, bars, step, loose=0.004, g=1.0):
        """pats: {drum: 'x..o'}; X loud, x normal, o soft, r little roll"""
        lv = {"X": 1.0, "x": 0.72, "o": 0.42, ".": 0}
        for fn, s in pats:
            s = s.replace(" ", "")
            for b in range(bars):
                for i, c in enumerate(s):
                    t = at + (b * len(s) + i) * step
                    if c == "r":
                        for j in range(4):
                            self.put(name, fn((0.30 + 0.11 * j) * g), t + j * step / 4, loose=0.002)
                    elif c == "g":                      # grace stroke before the beat
                        self.put(name, fn(0.34 * g), t - 0.055 / self.spb, loose=0.002)
                        self.put(name, fn(0.74 * g), t, loose=0.002)
                    elif lv.get(c, 0) > 0:
                        self.put(name, fn(float(np.clip(lv[c] * g * self.r.normal(1, 0.06), 0.03, 1.1))), t, loose=loose)

    def swell(self, name, pts):
        """draw the fader: [(beat, gain)]"""
        x = np.arange(self.n) / SR / self.spb
        self.bus[name] *= np.interp(x, [p[0] for p in pts], [p[1] for p in pts])[:, None]

    # ---- desk
    def mix(self, level=-16.5, size=2.3, dark=5200, loop=True, verbose=True):
        dry = np.zeros((self.n, 2))
        send = np.zeros((self.n, 2))
        for k, b in self.bus.items():
            if np.abs(b).max() < 1e-7:
                continue
            db, wet, _ = self.cfg[k]
            q = b * 10 ** ((db - loud(b)) / 20)
            dry += q * (1 - 0.35 * wet)
            send += q * wet
        w = room(send, size, dark)
        y = np.zeros((max(len(w), self.n), 2))
        y[:self.n] += dry
        y[:len(w)] += w[:len(y)]
        if loop:
            z = y[:self.L].copy()
            rest = y[self.L:]
            while len(rest):
                m = min(len(rest), self.L)
                z[:m] += rest[:m]
                rest = rest[m:]
            y = z
        y = hp(np.vstack([y[-SR:], y]), 32, 1)[SR:] if loop else hp(y, 32, 1)
        y *= 10 ** ((level - loud(y)) / 20)
        y = np.tanh(y * 0.9) / 0.9
        if loop:                                   # let the limiter see across the seam
            k = SR // 2
            y = limit(np.vstack([y[-k:], y, y[:k]]))[k:-k]
        else:
            y = limit(y)
        return y
