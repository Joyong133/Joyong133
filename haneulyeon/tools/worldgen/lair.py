"""The lair of the goblins (dokkaebi): huts of hide on bent ribs, a great mask over the door, clubs, drums, a pot that never cools, a ring for wrestling, a heap of gold out of thin air."""
from kit import *
from arch import rock, jar, pot

HIDE = ['#c79a68', '#b5824f', '#d6b07c', '#a87247', '#c08c58']
RAG = ['#b8402f', '#3b5fa6', '#3d8f7c', '#d9a23a']
IVORY, RED, INK, BONE = '#f4e9cc', '#d8402c', '#2c2230', '#e6d6ae'


def rope(K, P, r=.022, c='#cfae74', seg=4, **k):
    K.add(tube(np.asarray(P, float), r, seg, up=(.13, 1, .07)), THATCH, c, 60, coll=False, scale=.5, **k)


def coil(K, p, r, n=3, w=.03, c='#cfae74', up_=(0, 1, 0)):
    """rope wound round a pole"""
    a = np.linspace(0, 2 * np.pi * n, 6 * n + 1)
    u = nz(np.asarray(up_, float))
    x = nz(np.cross(u, [.3, .1, 1.]))
    z = np.cross(u, x)
    rope(K, np.asarray(p, float) + np.cos(a)[:, None] * x * r + np.sin(a)[:, None] * z * r + (a / (2 * np.pi) - n / 2)[:, None] * u * w * 1.9, w * 1.1, c, 3)


def strip(K, p, d, L, w, c, seed=0, n=5, wind=.5, fray=True):
    """a hanging rag, seen from both sides"""
    r = np.random.default_rng(seed + 40)
    d = nz(np.asarray(d, float))
    f = np.cross(d, [0, 1., 0])
    ph = r.random() * 6
    P = np.array([[np.asarray(p, float) + d * (s - .5) * w * (1 - .15 * t) + [0, -t * L * (1 + (.16 * r.random() if t == 1 and fray else 0)), 0] + f * (.05 * np.sin(t * 4 + ph + s) * L) for s in (0, .5, 1)] for t in np.linspace(0, 1, n)])
    W = np.repeat(np.linspace(0, 1, n) * wind, 3)
    sh = np.repeat(np.linspace(1, .80, n), 3)
    m = sheet(P)
    for q in (m, flip(m)):
        K.add(q, CLOTH, c, 60, wind=W, coll=False, uv='st', scale=(w * 2.5, L * 2.5), shade=sh)


def horn(K, p, d, L, bend, r=.07, c=IVORY, tip='#8a6a4a', seg=5, n=5, xf=None):
    """a horn or a tusk: root p, direction d, bends towards bend"""
    p, d, bend = (np.asarray(a, float) for a in (p, d, bend))
    t = np.linspace(0, 1, n)
    P = p + d * (t * L)[:, None] + bend * (t ** 2 * L)[:, None]
    m = tube(P, r * (1 - t) ** .75 + .004, seg, up=(.2, .3, 1), cap=False)
    k = np.clip((np.linalg.norm(m.v - p, axis=1) / max(np.linalg.norm(P[-1] - p), 1e-6) - .45) / .55, 0, 1)[:, None]
    K.add(m, WHITE, hexc(c) * (1 - k) + hexc(tip) * k, 60, coll=False, xf=xf)


def mask(skin=RED, q=1, mane='#2b2430', seed=0):
    """goblin face, 2 units high, looks to +Z: heavy brows, round eyes that glow, tusks, two horns"""
    K = Kit()
    nx, ny = (19, 23) if q else (13, 16)
    y = np.linspace(-1, 1, ny)
    hw = np.interp(y, [-1, -.88, -.62, -.2, .2, .6, .86, 1], [.06, .44, .74, .92, .90, .78, .52, .06])
    u = np.linspace(-1, 1, nx)
    X = u[None] * hw[:, None]
    Y = np.repeat(y[:, None], nx, 1)
    g = lambda cx, cy, sx, sy: np.exp(-((np.abs(X) - cx) / sx) ** 2 - ((Y - cy) / sy) ** 2)
    Z = .50 * np.sqrt(np.clip(1 - (u[None] * .985) ** 2, 0, 1)) * (1 - .45 * np.abs(Y) ** 3)
    by = .36 + .30 * np.abs(X) - .18 * X ** 2
    brow = np.exp(-((Y - by) / .085) ** 2) * (np.abs(X) < .80)
    sock = g(.38, .12, .17, .14)
    nose = g(0, -.06, .15, .24) * .34 + g(.17, -.16, .10, .09) * .17
    chk = g(.56, -.22, .20, .17)
    my = -.52 + .20 * X ** 2
    ins = np.exp(-((Y - my) / .085) ** 4) * (np.abs(X) < .60)
    lip = (np.exp(-((Y - my - .15) / .05) ** 2) + np.exp(-((Y - my + .15) / .05) ** 2)) * (np.abs(X) < .66)
    fur = np.exp(-((Y - .62) / .03) ** 2) * (np.abs(X) < .34) + np.exp(-((Y - .74) / .03) ** 2) * (np.abs(X) < .24)
    Z = Z + brow * .17 - sock * .15 + nose + chk * .15 - ins * .17 + lip * .07 + g(0, -.84, .2, .1) * .08 - fur * .035
    s0, dark, gold, mouth = hexc(skin), hexc(skin) * [.42, .36, .46], hexc('#e8b23c'), hexc('#25101a')
    mx = lambda a, b, k: a * (1 - k[..., None]) + b * k[..., None]
    C = np.broadcast_to(s0, (*X.shape, 3)).copy()
    C = mx(C, s0 * 1.22, np.clip(chk * .7 + nose * 1.4, 0, 1))
    C = mx(C, dark, np.clip(sock * 1.15 + fur * .55 + (1 - np.sqrt(np.clip(1 - u[None] ** 2, 0, 1))) * .55, 0, 1))
    C = mx(C, hexc(INK), np.clip(brow * 1.5, 0, 1))
    C = mx(C, gold, np.clip(lip * 1.1, 0, 1))
    C = mx(C, mouth, np.clip(ins * 1.6, 0, 1))
    m = sheet(np.stack([X, Y, Z], -1))
    n = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    if n[:, 2].sum() < 0:
        m.f = m.f[:, ::-1]
    K.add(m, WHITE, C.reshape(-1, 3), 48, coll=False)
    a = np.linspace(0, 2 * np.pi, 15)[:-1]                                     # wooden back
    b = np.stack([np.interp(np.sin(a), y, hw) * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .5, np.sin(a), np.full(14, .02)], 1)
    K.add((np.vstack([b, [[0, 0, -.06]]]), np.array([(14, (i + 1) % 14, i) for i in range(14)])), PILLAR, '#6b4a34', 0, coll=False)
    for s in (-1, 1):
        K.add(sphere((s * .38, .12, .36), .155, 9 if q else 7, 6 if q else 4), WHITE, '#ffd75a', 70, coll=False, glow=True)
        K.add(sphere((s * .365, .10, .485), .058, 6, 4), WHITE, '#1c1016', 70, coll=False)
        horn(K, (s * .50, .78, .12), (s * .30, .74, .0), .78, (s * -.22, .34, .10), .135, seg=7 if q else 5, n=6)
        horn(K, (s * .47, -.56, .30), (s * .26, .30, .42), .42, (s * -.18, .62, -.12), .070, n=4)
        K.add(tube(np.array([(s * .90, .10, .04), (s * 1.10, .22, -.02), (s * 1.24, .46, -.06)]), [.12, .10, .01], 4, up=(0, .2, 1), cap=False), WHITE, skin, 60, coll=False)         # ears
        K.add(sphere((s * 1.02, -.06, .05), .07, 5, 4), WHITE, '#f2c23c', 60, coll=False)
    for i in range(6):                                                         # teeth
        x = (i - 2.5) * .155
        K.add(bx(.12, .13, .07, x, -.52 + .20 * x * x - .02, .34 + .10 * (1 - (x / .5) ** 2)), WHITE, BONE, 20, coll=False)
    r = np.random.default_rng(seed)
    for i in range(13 if q else 8):                                            # a mane that stands up
        t = np.radians(np.interp(i, [0, 12 if q else 7], [-118, 118]))
        o = np.array([np.sin(t) * .84, np.cos(t) * .92 + .02, -.04])
        d = np.array([np.sin(t) * 1.0, np.cos(t) * 1.0 + .18, -.22])
        L = .62 + .30 * r.random() - .18 * abs(np.sin(t))
        e = o + d * L + [0, -.10 * abs(np.sin(t)), 0]
        K.add(tube(np.array([o, o * .5 + e * .5 + [0, .07, 0], e]), [.17, .12, .004], 4, up=(0, 0, 1), flat=.5, cap=False), THATCH, mane if i % 3 else skin, 50, coll=False, scale=.6, wind=0.)
    return K


def club(L=1.25, seed=0, c='#a9744a', stud='#f2c23c'):
    """dokkaebi bangmangi, stands on its handle"""
    K = Kit()
    P = [(.0, L), (.090, L - .02), (.125, L - .12), (.118, L * .60), (.050, L * .36), (.036, .08), (.055, .0)]
    K.add(lath(P, 7), PILLAR, c, 50, coll=False, scale=.8)
    for k, y in enumerate((L * .88, L * .73, L * .60)):
        rr = float(np.interp(y, [L * .42, L * .62, L - .12], [.075, .120, .125]))
        for i in range(4):
            a = i * 1.5708 + k * .785
            K.add(cyl(.036, .0, .075, 4, cap=False), WHITE, stud, 0, xf=T(np.sin(a) * rr * .96, y, np.cos(a) * rr * .96, np.degrees(a), 1, 90), coll=False)
    K.add(cyl(.050, .050, L * .15, 7, 0, L * .12, 0, cap=False), THATCH, '#b8402f', 50, coll=False, scale=.3)
    return K


def hut(seed=0, H=2.55, R=1.75, big=True):
    """hide stretched over bent ribs: it hangs in between them, is patched, and ends in a ragged hem"""
    K = Kit()
    r = np.random.default_rng(seed + 50)
    G, sub, nr = 9, 3, 7
    a0 = .46 if big else .42
    rib = np.linspace(a0, 2 * np.pi - a0, G)
    top = np.array([.10, H, -.16])
    t = np.linspace(0, 1, nr)
    prof = (1 - t) ** .62 * .97 + .03 + .05 * np.sin(t * np.pi)
    wob = 1 + .05 * np.sin(rib * 3 + seed) + .03 * r.normal(size=G)

    def pos(a, tt, k=1., w=1.):
        q = np.interp(tt, t, prof) * w * k
        return np.array([np.sin(a) * R * q, tt ** .94 * H, np.cos(a) * R * q * 1.06]) + top * [1, 0, 1] * tt
    pal = HIDE + [RAG[seed % 4], RAG[(seed + 1) % 4]]
    for g in range(G - 1):
        P = np.zeros((nr, sub + 1, 3))
        for i in range(nr):
            for j in range(sub + 1):
                s = j / sub
                a = lerp(rib[g], rib[g + 1], s)
                w = lerp(wob[g], wob[g + 1], s)
                P[i, j] = pos(a, t[i], 1 - .085 * np.sin(s * np.pi) * np.sin(min(t[i] * 1.25 + .1, 1) * np.pi), w)
            if i == 0:
                P[i, :, 1] = .05 + .09 * r.random(sub + 1) * [0, 1, 1, 0]
        m = sheet(P)
        if (np.cross(m.v[m.f[0, 1]] - m.v[m.f[0, 0]], m.v[m.f[0, 2]] - m.v[m.f[0, 0]]) * m.v[m.f[0, 0]] * [1, 0, 1]).sum() < 0:
            m.f = m.f[:, ::-1]
        c = hexc(pal[int(r.integers(0, len(pal)))] if g not in (3, 4) else pal[(seed + g) % 5])
        sh = np.repeat(np.interp(t, [0, .12, .55, 1], [.70, .92, 1.04, .84]), sub + 1)
        K.add(m, CLOTH if g % 3 else WEAVE, c, 55, uv='st', scale=(2.2, 4.4), shade=sh)
        K.add(flip(m), WEAVE, '#5d4232', 55, coll=False, uv='st', scale=(3, 6))
        if g % 2 == 1:                                                         # a patch sewn on
            a, y = lerp(rib[g], rib[g + 1], .5), .25 + .25 * r.random()
            Q = np.array([[pos(a + (s - .5) * .36, y + (v - .5) * .20, 1.0 - .085 * .9 + .030) for s in np.linspace(0, 1, 3)] for v in np.linspace(0, 1, 3)])
            p = sheet(Q)
            if (np.cross(p.v[p.f[0, 1]] - p.v[p.f[0, 0]], p.v[p.f[0, 2]] - p.v[p.f[0, 0]]) * p.v[p.f[0, 0]] * [1, 0, 1]).sum() < 0:
                p.f = p.f[:, ::-1]
            K.add(p, CLOTH, RAG[(seed + g) % 4], 50, coll=False, uv='st', scale=(1, 1))
            for v, s0 in ((0, 0), (2, 0), (0, 2), (2, 2), (1, 0), (1, 2)):                     # big stitches at its rim
                e = Q[v, s0] * 1.0
                d = nz(e * [1, 0, 1]) * .02
                K.add(tube(np.array([e + d + [0, .05, 0], e + d * 1.2 - [0, .05, 0]]), .013, 3, up=(1, 0, .2), cap=False), WHITE, BONE, 0, coll=False)
    for g in range(G):                                                         # the ribs, crossing above the roof
        P = np.array([pos(rib[g], s, 1.022, wob[g]) for s in (0, .22, .48, .76, 1)])
        P[0, 1] = -.12
        e = P[-1] - P[-3]
        P = np.vstack([P, P[-1] + nz(e + [0, .9, 0]) * (.34 + .20 * r.random())])
        K.add(tube(P, [.052, .049, .045, .040, .035, .016], 4, up=(.2, .1, 1), cap=False), PILLAR, '#8f6747', 50, coll=False)
        if g % 3 == 1:
            strip(K, P[-1] - [0, .10, 0], (np.cos(rib[g]), 0, -np.sin(rib[g])), .42, .10, RAG[(g + seed) % 4], g + seed, 4, .7)
    coil(K, top + [0, .02, 0], .15, 3, .030)
    d = [pos(a, .60, 1.03) for a in (rib[0], rib[-1])]
    if big:                                                                     # door: two great tusks, curtain, mask
        for s, q in ((1, rib[0]), (-1, rib[-1])):
            b = pos(q, 0, 1.10)
            K.add(rock(70 + s + seed, .24, .8), ROCK, '#b9afa2', 25, xf=T(b[0], .02, b[2], 0), coll=False)
            horn(K, b + [0, .05, .05], (s * .16, 1., .18), 2.05, (s * -.42, .02, -.30), .135, n=8, seg=7)
            coil(K, b + [s * .05, .52, .10], .125, 3, .026, '#b8402f', (s * .1, 1, .1))
            f = pos(q, .34, 1.0)
            Q = np.array([[(s * (.10 + .66 * k * np.interp(v, [0, .5, 1], [1, .62, 1.02])), 1.66 - v * 1.5, f[2] + .30 - .10 * k + .05 * np.sin(k * 9 + v * 2)) for k in np.linspace(1, .52, 5)] for v in np.linspace(0, 1, 6)])
            m = sheet(Q)
            for z in (m, flip(m)):
                K.add(z, CLOTH, '#8f2f2a' if seed % 2 else '#33508c', 60, coll=False, uv='st', scale=(1.2, 2.4), wind=np.repeat(np.linspace(0, .22, 6), 5), shade=np.repeat(np.linspace(1., .82, 6), 5))
            rope(K, [(s * .30, .92, f[2] + .36), (s * .56, .90, f[2] + .40), (s * .76, .96, f[2] + .18)], .022, '#f2c23c')
        K.merge(mask([RED, '#3f74b8', '#3d9a72', '#d9962f'][seed % 4], 0, seed=seed), T(0, 2.06, 1.16, 0, .36, -14))
    else:
        for s in (-1, 1):
            b = pos(rib[0] * s, .5, 1.04)
            strip(K, b, (1, 0, -.4 * s), .95, .22, RAG[(seed + 2) % 4], seed + s, 6, .3)
        K.add(sphere((0, 1.74, 1.04), .19, 9, 6, scale=(1.05, .85, .8)), WHITE, BONE, 60, coll=False)                                                                          # a skull of some old ox
        K.add(tube(np.array([(0, 1.70, 1.10), (0, 1.52, 1.20), (0, 1.36, 1.27)]), [.155, .105, .085], 8, up=(1, 0, 0)), WHITE, BONE, 60, coll=False)
        for s in (-1, 1):
            K.add(sphere((s * .118, 1.70, 1.175), .046, 6, 4, scale=(.8, 1.1, 1)), WHITE, '#2a1a1e', 60, coll=False)
            K.add(sphere((s * .035, 1.38, 1.345), .020, 5, 4), WHITE, '#2a1a1e', 60, coll=False)
            horn(K, (s * .15, 1.80, 1.03), (s * .95, .22, .10), .62, (s * -.25, .55, .05), .070, n=6, seg=6)
    a = np.linspace(0, 2 * np.pi, 13)
    K.add(up(sheet(np.array([[(np.sin(q) * r_, .05, np.cos(q) * r_ - .05) for q in a] for r_ in (.0, R * .98)]))), WEAVE, '#8a6a4c', 60, coll=False)          # straw on the floor, a mat before the door
    Q = np.array([[((k - .5) * 1.25 + .02 * np.sin(v * 9), .045 + .02 * np.sin(k * 5 + v * 4), R * .78 + v * 1.25) for k in np.linspace(0, 1, 4)] for v in np.linspace(0, 1, 5)])
    K.add(up(sheet(Q)), WEAVE, '#e2c48e', 60, coll=False, uv='st', scale=(3, 3))
    return K


def hearth():
    """the fire everybody sits around: blackened stones, logs, seats cut from a trunk"""
    K = Kit()
    for i in range(11):
        a = i / 11 * 2 * np.pi
        s = .19 + .05 * ((i * 7) % 3) / 2
        K.add(rock(60 + i % 7, s, .8), ROCK, '#8d857f' if i % 3 else '#b9afa2', 25, xf=T(np.cos(a) * .70, .03, np.sin(a) * .70, i * 50), coll=False)
    a = np.linspace(0, 2 * np.pi, 15)[:-1]
    K.add(up(sheet(np.array([[(np.cos(q) * r_ * (1 + .08 * np.sin(q * 5)), y, np.sin(q) * r_ * (1 + .08 * np.sin(q * 5))) for q in np.r_[a, a[0]]] for r_, y in ((.0, .07), (.35, .06), (.72, .045), (1.05, .02))]))), CINDER, '#5d5552', 50, coll=False, scale=1.2)
    for i in range(6):
        a = i / 6 * 2 * np.pi + .2
        K.add(tube(np.array([(np.cos(a) * .58, .05, np.sin(a) * .58), (np.cos(a) * .05, .52, np.sin(a) * .05), (np.cos(a + 2.9) * .10, .66, np.sin(a + 2.9) * .10)]), [.080, .062, .045], 5, up=(0, .2, 1)), BARK, '#6f4a34' if i % 2 else '#8a5a3c', 50, coll=False)
    K.add(cyl(.40, .30, .08, 9), WHITE, '#ff7a2a', 40, glow=True, coll=False)
    K.fires.append((0, .52, 0, 1.15))
    return K


def seat(K, a, r=2.05, L=1.45, w=.19):
    """half a trunk to sit on, with a cloth thrown over it"""
    X = T(np.sin(a) * r, .0, np.cos(a) * r, np.degrees(a))
    K.add(tube(np.array([(-L / 2, w * .86, 0), (0, w * .90, .02), (L / 2, w * .84, 0)]), [w, w * 1.04, w * .96], 9, up=(0, 1, 0)), BARK, '#b0825c', 50, xf=X)
    for s in (-1, 1):
        K.add(cyl(w * .90, w * .90, .015, 9), PLANK, '#f0d2a2', 20, xf=X @ T(s * (L / 2 + .004), w * .85, 0, 0, 1, 0, -90 * s), coll=False, scale=.5)
    return X


def pot_fire(seed=0):
    """the kitchen: an iron pot as wide as a goblin, jars of rice wine, a block with its cleaver"""
    K = Kit()
    K.add(lath([(.50, .92), (.545, .90), (.54, .84), (.50, .80), (.56, .60), (.53, .40), (.36, .24), (.0, .18)], 16), WHITE, '#4a4a55', 50)
    K.add(lath([(.0, .80), (.30, .815), (.50, .79)], 12), WHITE, '#d9a75c', 60, coll=False)
    for i in range(4):                                                          # dumplings afloat
        a = i * 1.35 + seed
        K.add(sphere((np.sin(a) * .24, .82, np.cos(a) * .24), .085, 6, 4, scale=(1, .6, 1)), WHITE, '#f7ecd2', 60, coll=False)
    for s in (-1, 1):
        K.add(tube(np.array([(s * .53, .76, -.10), (s * .64, .78, 0), (s * .53, .76, .10)]), .025, 5, up=(0, 1, 0)), WHITE, '#33333d', 50, coll=False)
    for i in range(5):
        a = i * 1.2566 + .3
        K.add(rock(90 + i, .25, .95), ROCK, '#8d857f', 25, xf=T(np.cos(a) * .52, .12, np.sin(a) * .52, i * 70))
    K.add(cyl(.34, .26, .10, 9, 0, .02, 0), WHITE, '#ff7a2a', 40, glow=True, coll=False)
    K.add(tube(np.array([(.10, .80, .12), (.30, 1.10, .22), (.62, 1.42, .34)]), [.028, .022, .026], 5, up=(0, 0, 1)), PILLAR, '#a8744c', 50, coll=False)
    for i, (x, z, s) in enumerate(((1.15, -.35, 1.05), (1.55, .28, .86), (1.02, .42, .66))):
        K.add(lath([(.19, .84), (.20, .72), (.31, .54), (.33, .38), (.27, .14), (.18, 0)], 10, x, 0, z), WHITE, ['#7d4a2e', '#5a3224', '#8a5636'][i], 50, xf=T(x, 0, z, 0, s) @ T(-x, 0, -z))
        K.add(lath([(0, .94), (.17, .93), (.235, .87), (.27, .76), (.225, .80)], 10, x, 0, z), CLOTH, RAG[i], 40, xf=T(x, 0, z, 0, s) @ T(-x, 0, -z), coll=False)
        K.add(cyl(.222, .222, .03, 8, x, .815, z, cap=False), THATCH, '#e6c98c', 40, xf=T(x, 0, z, 0, s) @ T(-x, 0, -z), coll=False, scale=.3)
    K.add(cyl(.27, .25, .46, 9, -1.15, 0, .15), BARK, '#a87a58', 30)
    K.add(cyl(.255, .255, .012, 9, -1.15, .46, .15), PLANK, '#f0d2a2', 30, coll=False, scale=.6)
    K.add(extrude_poly([(-.17, 0), (.17, 0), (.15, .15), (-.15, .17)], .02, .1), WHITE, '#c9d2dc', 0, xf=T(-1.13, .44, .15, 30, 1, -8), coll=False)
    K.add(tube(np.array([(-1.0, .54, .24), (-.80, .62, .40)]), .020, 5, up=(0, 1, 0)), PILLAR, '#6b4a34', 50, coll=False)
    return K


def rack(seed=0):
    """clubs and shields"""
    K = Kit()
    for s in (-1, 1):
        for z in (-.34, .34):
            K.add(tube(np.array([(s * .95, -.05, z), (s * .95, 1.34, -z * .12)]), .048, 5, up=(1, 0, .1)), PILLAR, '#8f6747', 50, coll=False)
        coil(K, (s * .95, 1.14, 0), .07, 3, .022)
    K.add(tube(np.array([(-1.18, 1.14, 0), (1.18, 1.17, 0)]), .050, 6, up=(0, 1, 0)), PILLAR, '#8f6747', 50)
    for i in range(4):
        K.merge(club(1.18 + .12 * (i % 2), i, ['#a9744a', '#8f5a3c', '#b98a5c', '#7a5240'][i]), T(-.66 + i * .44, .04, .44, i * 40, 1, -20, 4 * (i % 2) - 2))
    for i, s in enumerate((-.52, .46)):                                         # round shields with a laughing face
        X = T(s, .40, .80, 0, 1, 66)
        K.add(lath([(0, .12), (.14, .115), (.36, .045), (.39, .02), (0, 0)], 12), WHITE, RAG[(seed + i) % 4], 40, xf=X, coll=False)
        K.add(lath([(.380, .045), (.425, .02), (.395, -.01)], 12), WHITE, '#e8b23c', 40, xf=X, coll=False)
        K.add(sphere((0, .10, 0), .085, 7, 4), WHITE, '#e8b23c', 60, xf=X, coll=False)
        for e in (-1, 1):
            K.add(sphere((e * .15, .075, -.12), .05, 6, 4), WHITE, '#fff3cf', 60, xf=X, coll=False)
        K.add(tube(np.array([(-.17, .07, .13), (0, .055, .22), (.17, .07, .13)]), .018, 4, up=(0, 1, 0)), WHITE, INK, 40, xf=X, coll=False)
    return K


def drums(seed=0):
    """two drums of hollow trunks, laced with rope, and their sticks"""
    K = Kit()
    for x, z, R, H in ((0, 0, .46, .92), (.86, .24, .32, .62)):
        K.add(lath([(R * .88, H), (R * 1.04, H * .74), (R * 1.07, H * .5), (R * 1.0, H * .2), (R * .84, 0)], 12, x, 0, z), PLANK, RAG[seed % 4] if R > .4 else '#c58a5a', 50, uv='st', scale=(5, 1))
        K.add(lath([(0, H + .035), (R * .80, H + .03), (R * .92, H), (R * .95, H - .07)], 12, x, 0, z), WHITE, '#f3e2bc', 50, coll=False)
        n = 9
        rope(K, [(x + np.sin(i * np.pi / n) * R * 1.07, H - .07 if i % 2 else .16, z + np.cos(i * np.pi / n) * R * 1.07) for i in range(2 * n + 1)], .014, '#efe0b8', 3)
        K.add(cyl(R * .30, R * .30, .008, 12, x, H + .032, z), WHITE, '#c9402f', 20, coll=False)
    for s in (0, 1):
        a, b = np.array([-.30 + s * .22, .98, .10 - s * .12]), np.array([.34 - s * .10, 1.0, -.14 + s * .30])
        K.add(tube(np.array([a, b]), .018, 5, up=(0, 1, 0)), PILLAR, '#a8744c', 50, coll=False)
        K.add(sphere(b, .050, 7, 5), WHITE, '#b8402f', 60, coll=False)
    return K


def straw_bag(K, X, s=1.):
    """a bag of rice, woven from straw"""
    K.add(lath([(0, .98), (.20, .95), (.27, .80), (.29, .5), (.27, .2), (.20, .05), (0, .02)], 9), WEAVE, '#f0d9a4', 50, xf=X @ T(0, .27 * s, -.5 * s, 0, s, 90), uv='st', scale=(5, 3))
    for t in (.28, .72):
        a = np.linspace(0, 2 * np.pi, 9)
        K.add(tube(np.stack([np.cos(a) * .296, np.full(9, t), np.sin(a) * .296], 1), .020, 3, up=(0, 1, 0), cap=False), THATCH, '#c79a58', 50, xf=X @ T(0, .27 * s, -.5 * s, 0, s, 90), coll=False, scale=.4)


def hoard(seed=0):
    """gold that was beaten out of nothing, with the boxes it will never fit into"""
    K = Kit()
    r = np.random.default_rng(seed + 9)
    from extra import crate
    K.merge(crate(.82), T(-.92, 0, -.35, 12)), K.merge(crate(.60), T(-.84, .82, -.32, 38)), K.merge(crate(.66), T(.18, 0, -.72, -8))
    straw_bag(K, T(1.10, 0, -.50, 84)), straw_bag(K, T(1.16, 0, .12, 96)), straw_bag(K, T(1.12, .46, -.18, 90), .96)
    K.add(lath([(0, .36), (.16, .31), (.40, .17), (.66, .04), (.72, 0)], 13, -.05, 0, .28), GOLD, '#ffd25a', 50, scale=.5)
    for i in range(13):
        a, q = r.random() * 6.28, .25 + .75 * r.random()
        y = float(np.interp(q, [0, .16, .40, .66, .72], [.36, .31, .17, .04, 0])) + .015
        K.add(cyl(.060, .060, .016, 6), WHITE, '#ffd968' if i % 3 else '#fff0b0', 0, xf=T(-.05 + np.sin(a) * q, y, .28 + np.cos(a) * q, r.random() * 90, 1, r.normal() * 22, r.normal() * 22), coll=False)
    pot(K, .44, .05, .62, .9, 1, '#8fc9b4')
    K.merge(club(1.1, seed, '#8f5a3c'), T(-.42, .10, .30, 30, 1, 72))
    return K


def ring(R=1.95):
    """ssireum: sand, a thick rope of straw, two sashes"""
    K = Kit()
    a = np.linspace(0, 2 * np.pi, 27)
    K.add(up(sheet(np.array([[(np.sin(q) * r_, y, np.cos(q) * r_) for q in a[::2]] for r_, y in ((0, .07), (R * .6, .075), (R, .06), (R * 1.10, .035))]))), WHITE, '#e8d2a0', 60, coll=False, n=None)
    for k in range(2):                                                          # two strands that wind round each other
        b = np.linspace(0, 2 * np.pi, 41)
        w = b * 10 + k * np.pi
        K.add(tube(np.stack([np.sin(b) * (R + np.cos(w) * .045), .10 + np.sin(w) * .045, np.cos(b) * (R + np.cos(w) * .045)], 1), .064, 4, up=(0, 1, 0), cap=False), THATCH, '#e0bd7e', 60, coll=False, scale=.5)
    for i, c in enumerate(('#c9402f', '#2f57a8')):
        s = 1 - 2 * i
        P = np.array([[(s * (R - .22 + v * .46) + .03 * np.sin(v * 7), .10 + .11 * np.exp(-((v - .48) / .22) ** 2) - .04 * v, .3 * s + (k - .5) * .24 + .10 * np.sin(v * 4 + i)) for k in (0, .5, 1)] for v in np.linspace(0, 1.3, 7)])
        K.add(up(sheet(P)), CLOTH, c, 60, coll=False, uv='st', scale=(1, 3))
    return K


def post(seed=0):
    """the great post of the lair: a painted trunk, the face, two clubs crossed behind it"""
    K = Kit()
    K.add(cyl(.20, .145, 3.1, 10), PILLAR, '#a8744c', 50, scale=1.3)
    for y, c in ((.50, '#b8402f'), (.72, '#f2e6c8'), (.94, '#3b5fa6'), (1.30, '#b8402f')):
        rr = float(np.interp(y, [0, 3.1], [.20, .145])) + .006
        K.add(cyl(rr, rr - .006, .13, 10, 0, y, 0, cap=False), WHITE, c, 50, coll=False)
    for i in range(7):
        a = i * .9
        K.add(rock(30 + i, .24 + .06 * (i % 2), .8), ROCK, '#b9afa2', 25, xf=T(np.cos(a) * .36, .0, np.sin(a) * .36, i * 50), coll=i % 2 == 0)
    for s in (-1, 1):
        K.merge(club(1.9, s + 1, '#8f5a3c'), T(s * .74, 1.62, -.04, 0, 1.0, 0, s * 42))
        strip(K, (s * .44, 1.78, .12), (1, 0, .1 * s), 1.05, .26, RAG[(seed + (s > 0)) % 4], seed + s, 6, .6)
        strip(K, (s * .68, 1.90, .06), (1, 0, .1 * s), .72, .18, RAG[(seed + 2 + (s > 0)) % 4], seed + s + 5, 5, .7)
    K.merge(mask(RED if seed % 2 == 0 else '#3f74b8', 1, seed=seed), T(0, 2.52, .16, 0, .62, -4))
    K.merge(mask('#3f74b8' if seed % 2 == 0 else '#3d9a72', 0, seed=seed + 1), T(0, 2.42, -.24, 180, .54, -4))          # two faces: one for those who come, one for those who sit by the fire
    coil(K, (0, 1.68, 0), .18, 4, .038)
    for i in range(5):                                                          # paper on the straw rope
        a = -1.2 + i * .6
        strip(K, (np.sin(a) * .22, 1.62, np.cos(a) * .22), (np.cos(a), 0, -np.sin(a)), .26, .09, '#fffaf0', i, 4, .5)
    return K


def barricade(seed=0, n=6):
    """stakes laid across a log on two trestles, their tips painted"""
    K = Kit()
    r = np.random.default_rng(seed + 3)
    L = n * .42
    for s in (-1, 1):
        for z in (-1, 1):
            K.add(tube(np.array([(s * L * .42, -.15, z * .50), (s * L * .42, 1.02, z * -.16)]), .060, 5, up=(1, 0, .1)), PILLAR, '#8f6747', 50, coll=False)
        coil(K, (s * L * .42, .72, 0), .10, 3, .028)
    K.add(tube(np.array([(-L * .56, .70, 0), (0, .73, .01), (L * .56, .69, 0)]), [.085, .092, .080], 7, up=(0, 1, 0)), BARK, '#a87a58', 50)
    for i in range(n):
        x, h = (i - n / 2 + .5) * .40, 1.55 + .45 * r.random()
        b, d = np.array([x + .04 * r.normal(), -.12, .50 + .1 * r.random()]), nz(np.array([.10 * r.normal(), 1.45, -1.]))
        K.add(tube(b + d * np.array([0, h * .94])[:, None], [.072, .068], 6, up=(1, 0, .1), cap=False), PILLAR, '#b98a62', 50)
        K.add(tube(b + d * np.array([h * .93, h * 1.02, h * 1.185])[:, None], [.074, .054, .005], 6, up=(1, 0, .1), cap=False), WHITE, '#b8402f' if i % 2 else '#f0e2bc', 50, coll=False)
        if i % 3 == 1:
            strip(K, b + d * h * .86, (1, 0, 0), .46, .13, RAG[(seed + i) % 4], i + seed, 4, .7)
    return K


def lights(A, B, n=6, sag=.55, c='#86f0d8'):
    """goblin fire caught in gourds"""
    K = Kit()
    A, B = np.asarray(A, float), np.asarray(B, float)
    at = lambda t: A + (B - A) * t - np.array([0, 4 * sag * t * (1 - t), 0])
    rope(K, [at(t) for t in np.linspace(0, 1, 13)], .016, '#a88a5c', 3)
    for i in range(n):
        p = at((i + .5) / n)
        K.add(lath([(.0, -.02), (.030, -.03), (.055, -.10), (.042, -.15), (.095, -.24), (.0, -.35)], 6, *p), WHITE, c, 60, coll=False, glow=True)
        K.add(cyl(.034, .026, .05, 6, p[0], p[1] - .05, p[2]), WHITE, '#6b4a34', 40, coll=False)
    return K


def pole(h=3.0):
    K = Kit()
    K.add(tube(np.array([(0, -.1, 0), (.03, h * .5, .02), (-.02, h, 0)]), [.075, .062, .045], 6, up=(1, 0, .1)), PILLAR, '#8f6747', 50)
    horn(K, (-.02, h - .05, 0), (.55, .5, 0), .42, (-.3, .6, 0), .05), horn(K, (-.02, h - .05, 0), (-.55, .5, 0), .42, (.3, .6, 0), .05)
    return K


def door(seed):
    """the direction from the fire to the great hut"""
    return 2.2 + np.random.default_rng(seed).random() * .4


def chest_at(seed, x, z, ry):
    """before the heap of gold: where the treasure of this lair stands"""
    a = door(seed) - .62 + np.radians(ry)
    return x + np.sin(a) * 5.1, z + np.cos(a) * 5.1


def ring_at(seed, n, x, z, ry):
    """where they wrestle, and whether this lair does"""
    a = door(seed) + 2.15 + np.radians(ry)
    return x + np.sin(a) * 6.2, z + np.cos(a) * 6.2, float((seed + n) % 2)


def lair(seed=0, n=2):
    """all of it around a fire, free between 2.6 and 5 m for the quarrels of its people. radius about 9.5 m"""
    K = Kit()
    at = lambda a, q, turn=0., s=1.: T(np.sin(a) * q, 0, np.cos(a) * q, np.degrees(a) + 180 + turn, s)          # its front towards the fire
    K.merge(hearth())
    a0 = door(seed)
    for i, a in enumerate((a0 - 2.35, a0 + .05, a0 + 2.0)):
        X = seat(K, a, 2.05 + .1 * i)
        if i < 2:
            Q = np.array([[(-.34 + .62 * k, .375 * np.cos(v) - .02 if abs(v) < 1.3 else .10 - .03 * abs(v), .24 * v) for k in (0, .5, 1)] for v in np.linspace(-1.5, 1.5, 7)])
            K.add(up(sheet(Q)), CLOTH, RAG[(seed + i) % 4], 60, coll=False, uv='st', scale=(1.4, 2), xf=X)
    K.merge(hut(seed, big=True), at(a0, 6.1, 0, 1.12))
    if n > 1:
        K.merge(hut(seed + 1, 2.15, 1.5, False), at(a0 + 1.25, 6.3, 0, 1.08))
    K.merge(pot_fire(seed), at(a0 - 1.20, 5.9, 0))
    K.merge(rack(seed), at(a0 + .62, 6.9, 0))
    K.merge(hoard(seed), at(a0 - .62, 6.7, 0))
    e = a0 + 3.3                                                                 # the way in
    K.merge(post(seed), at(e + .42, 7.0, 0))
    if (seed + n) % 2:
        K.merge(ring(), at(a0 + 2.15, 6.2))
    else:
        K.merge(drums(seed), at(a0 + 2.15, 6.4))
    for i, (a, t) in enumerate(((e - .62, 10), (e + 1.05, -12), (a0 - .95, -8))):
        K.merge(barricade(seed + i, 5 + i % 2), T(np.sin(a) * 9.0, 0, np.cos(a) * 9.0, np.degrees(a) + 180 + t))
    u, v = e - .34, e + .42
    p, q = np.array([np.sin(u) * 7.2, 0, np.cos(u) * 7.2]), np.array([np.sin(v) * 7.0, 0, np.cos(v) * 7.0])
    K.merge(pole(3.1), T(*p, 20))
    K.merge(lights(p + [0, 2.95, 0], q + [0, 2.02, 0], 4, .30))
    w = a0 + 2.75
    g = np.array([np.sin(w) * 7.4, 0, np.cos(w) * 7.4])
    K.merge(pole(2.8), T(*g, 70))
    K.merge(lights(q + [0, 2.02, 0], g + [0, 2.65, 0], 4, .35, '#ffd27a'))
    return K
