"""Enemies: dokkaebi, stone general, boar, eoduksini, mask flame, imugi. Humanoids share the bone names of the heroes."""
import json
import os
import sys
import time
import numpy as np
import paint
from paint import (painter, C, cloth, over, band, gold, shade_ao, strokes, pat_flower, pat_star, pat_cloud, pat_fret, pat_flame, vnoise, fbm, ridge, aa, lerp, smooth, GOLD)
from mesh import *
from garment import Rig, chain_w
from sdf import *
from characters.common import rope, tassel, fur, ember_gem, jade_gem, lamellar, fur_ring
from glbio import Writer
from weapons import bake_ao


class FakeBase:
    def __init__(self, bones):
        self.bones, self.parent, self.head = [], [], []
        for n, p, h in bones:
            self.bones.append(n)
            self.parent.append(self.bones.index(p) if p else -1)
            self.head.append(np.asarray(h, float))


def humanoid(hip, chest, neck, head, sh, el, ha, hj, kn, ft, z=0.):
    """simple humanoid. sh/el/ha = (x,y) of the arm joints, hj/kn/ft = (x,y) of the leg joints"""
    b = [('Hips', None, (0, hip, z)), ('Spine', 'Hips', (0, lerp(hip, chest, .35), z)), ('Chest', 'Spine', (0, lerp(hip, chest, .7), z)), ('UpperChest', 'Chest', (0, chest, z)),
         ('Neck', 'UpperChest', (0, neck, z)), ('Head', 'Neck', (0, head, z))]
    for S, s in (('Left', -1), ('Right', 1)):
        b += [(S + 'Shoulder', 'UpperChest', (s * sh[0] * .45, sh[1], z)), (S + 'UpperArm', S + 'Shoulder', (s * sh[0], sh[1], z)), (S + 'LowerArm', S + 'UpperArm', (s * el[0], el[1], z)),
              (S + 'Hand', S + 'LowerArm', (s * ha[0], ha[1], z))]
    for S, s in (('Left', -1), ('Right', 1)):
        b += [(S + 'UpperLeg', 'Hips', (s * hj[0], hj[1], z)), (S + 'LowerLeg', S + 'UpperLeg', (s * kn[0], kn[1], z)), (S + 'Foot', S + 'LowerLeg', (s * ft[0], ft[1], z)),
              (S + 'Toes', S + 'Foot', (s * ft[0], ft[1] * .4, z - ft[1] * 1.0))]
    return FakeBase(b)


class Critter:
    def __init__(self, name, base):
        self.name, self.rig, self.parts, self.t0, self.extra = name, Rig(base), [], time.time(), {}

    def add(self, m, bone=None, seg=None, **kw):
        if isinstance(m, (list, tuple)):
            for q in m:
                self.add(q, bone, seg, **kw)
            return m
        if bone:
            m.W = np.zeros((len(m.v), len(self.rig.names)))
            m.W[:, self.rig.id(bone)] = 1
        elif seg:
            m.W = seg_weights(self.rig, m.v, seg, **kw)
        if m.n is None:
            m.normals()
        self.parts.append(m)
        return m

    def segs(self, extra=None):
        """default bone segments of a humanoid with radii"""
        r = self.rig
        h = {n: r.head[i] for i, n in enumerate(r.names)}
        out = {'Hips': (h['Hips'], h['Spine'], 1.), 'Spine': (h['Spine'], h['Chest'], 1.), 'Chest': (h['Chest'], h['UpperChest'], 1.), 'UpperChest': (h['UpperChest'], h['Neck'], 1.),
               'Head': (h['Head'], h['Head'] + [0, .3, 0], 1.)}
        for S in ('Left', 'Right'):
            out[S + 'UpperArm'] = (h[S + 'UpperArm'], h[S + 'LowerArm'], .7)
            out[S + 'LowerArm'] = (h[S + 'LowerArm'], h[S + 'Hand'], .7)
            out[S + 'Hand'] = (h[S + 'Hand'], h[S + 'Hand'] + (h[S + 'Hand'] - h[S + 'LowerArm']) * .6, .7)
            out[S + 'UpperLeg'] = (h[S + 'UpperLeg'], h[S + 'LowerLeg'], .8)
            out[S + 'LowerLeg'] = (h[S + 'LowerLeg'], h[S + 'Foot'], .8)
            out[S + 'Foot'] = (h[S + 'Foot'], h[S + 'Toes'] + [0, 0, -.05], .8)
        out.update(extra or {})
        return out

    def finish(self, out, atlas=1024, density=700, outline=1., grain=0., ao=.3):
        """grain: metres covered by one tile of the stone grain (second UV set), 0 = none"""
        rig = self.rig
        for m in self.parts:
            m.W = rig.pad(m.W)
        bake_ao(self.parts, 18, ao)
        ps = []
        for m in self.parts:
            if m.unwrap:
                m = paint.unwrap(m)
                m.dim = (1., 1.)
            else:
                m.dim = paint.mesh_dim(m)
            ps.append(m)
        k = paint.pack(ps, atlas, atlas, density)
        img, _ = paint.render(ps, atlas, atlas)
        paint.save_rgba(img, f'{out}/{self.name}_body.png')
        w, idx = Writer(), {}
        for i, (n, p, h) in enumerate(zip(rig.names, rig.parent, rig.head)):
            idx[i] = w.node(name=n, translation=[float(x) for x in h - (rig.head[p] if p >= 0 else 0)])
        for i, p in enumerate(rig.parent):
            if p >= 0:
                w.j['nodes'][idx[p]].setdefault('children', []).append(idx[i])
        ib = np.tile(np.eye(4, dtype=np.float32), (len(rig.names), 1, 1))
        ib[:, 3, :3] = -np.array(rig.head)
        w.j['skins'].append(dict(joints=[idx[i] for i in range(len(rig.names))], skeleton=idx[0], inverseBindMatrices=w.acc(ib.reshape(-1, 16), np.float32)))
        b = concat(ps)
        W = np.vstack([p.W for p in ps])
        o = np.argsort(-W, 1)[:, :4]
        ww = np.take_along_axis(W, o, 1)
        if o.shape[1] < 4:
            o = np.pad(o, ((0, 0), (0, 4 - o.shape[1])))
            ww = np.pad(ww, ((0, 0), (0, 4 - ww.shape[1])))
        ww = np.where(ww < .01, 0, ww)
        ww /= ww.sum(1, keepdims=True)
        ao = np.concatenate([p.ao for p in ps])
        d = dict(v=b.v, n=np.vstack([p.n for p in ps]), uv=np.vstack([p.uv for p in ps]), f=b.f, j=o, w=ww,
                 c=np.stack([ao, np.clip(b.outline * outline, 0, 1), np.zeros(len(ao)), b.outline > -.5], 1))
        if grain:
            i = np.abs(d['n']).argmax(1)
            d['uv2'] = np.stack([np.where(i == 0, b.v[:, 2], b.v[:, 0]), np.where(i == 1, b.v[:, 2], b.v[:, 1])], 1) / grain
        n = w.node(name='Body', mesh=w.mesh('Body', [w.primitive(d, w.material('body'))], None), skin=0)
        w.j['scenes'][0]['nodes'] = [w.node(name=self.name, children=[idx[i] for i, p in enumerate(rig.parent) if p < 0] + [n])]
        w.save(f'{out}/{self.name}.glb')
        json.dump(dict(name=self.name, springs=rig.springs, **self.extra), open(f'{out}/{self.name}.json', 'w'), indent=0)
        print(f'{self.name}: tris {len(b.f)}, bones {len(rig.names)}, atlas {k:.2f}, {time.time() - self.t0:.1f}s')


# =================================================================== dokkaebi
@painter
def dk_skin(c, col='#d9543f', deep='#7e1f2b', light='#f39a70'):
    x, y, z = c.p.T
    n = c.n
    r = np.tile(C(col), (len(x), 1))
    r = lerp(r, C(light), (smooth(.1, -.9, n[:, 2]) * smooth(.95, .5, np.abs(x) * 2.2) * .45)[:, None])   # paler belly and face
    r = lerp(r, C(deep), (smooth(.35, .8, n[:, 2]) * .35)[:, None])
    q = ridge(x * 9 + 3, y * 9 + z * 6, 3, 5)
    r = r * (1 - .18 * smooth(.82, .97, q))[:, None]
    sp = vnoise(x * 34 + 9, y * 34 + z * 20, 6)
    r = over(r, deep, smooth(.80, .88, sp) * .5 * (n[:, 2] > -.3))
    ax = np.abs(x)
    # face paint: eyes, brows, nose shade, mouth with teeth (head centre about y 1.13)
    f = (z < -.10) & (y > .93)
    ex, ey = ax - .115, y - 1.150
    sock = aa(np.hypot(ex / 1.25, ey) - .060, .006)
    r = np.where((f & (sock > 0))[:, None], lerp(r, C('#2a1016'), sock[:, None] * .9), r)
    eye = aa(np.hypot(ex / 1.15, ey) - .046, .003) * f
    r = over(r, '#fff3b8', eye)
    r = over(r, '#ffb52e', aa(np.hypot(ex + .006, ey) - .030, .003) * f)
    r = over(r, '#1a0a0e', aa(np.hypot((ex + .006) / .55, ey) - .020, .003) * f)
    r = over(r, '#ffffff', aa(np.hypot(ex + .018, ey - .016) - .0075, .002) * f)
    glow = np.maximum(eye, 0)
    # mouth
    my = 1.000 - .030 * smooth(.0, .19, ax) ** 0 + .055 * (ax / .19) ** 2
    m = aa(np.abs(y - my) - .038 * np.sqrt(np.clip(1 - (ax / .185) ** 2, 0, 1)), .003) * f * (ax < .185)
    r = over(r, '#4a0f1c', m)
    tq = np.abs(((x / .036) % 1) - .5)
    tt = m * aa((.5 - tq) * .036 * -1 + .001, .002) * aa(-(np.abs(y - my) - .004), .003)
    r = over(r, '#fff8e6', tt * (np.abs(y - my) > .005))
    # cheeks
    r = over(r, light, aa(np.hypot(ax - .20, y - 1.06) - .035, .02) * f * .6)
    return shade_ao(c, r, .5), np.where(glow > .5, .7, .33)


@painter
def dk_horn(c, tip='#fff2cf'):
    t = c.t
    r = lerp(np.tile(C('#5a3a2c'), (len(t), 1)), C(tip), smooth(.15, .8, t)[:, None])
    q = np.abs(((t * 9) % 1) - .5) * 2
    r = r * (1 - .35 * smooth(.75, .97, q))[:, None]
    return shade_ao(c, r, .4), .25


@painter
def tiger(c):
    r = cloth(c, '#f0a63a', grad=('#fbe3b0', .7, 1.2), folds=0, ao=.5)
    w = c.s * 9 + .35 * np.sin(c.t * 9 + np.floor(c.s * 9) * 2)
    a = np.abs((w % 1) - .5) * 2
    k = smooth(.62, .70, a - .25 * vnoise(c.s * 30, c.t * 6, 3)) * smooth(.02, .1, c.t)
    r = over(r, '#3a1f16', k)
    e = c.dim[1] - c.y
    j = vnoise(c.s * 60, c.t * 2, 4)
    return over(r, '#fff3dc', smooth(.018, .010, e - .008 * j) * .8), 0.


@painter
def hairtuft(c, col='#2a1a2e', tip='#7a3c5a'):
    r = lerp(np.tile(C(col), (len(c.t), 1)), C(tip), smooth(.35, 1., c.t)[:, None])
    q = ridge(c.s * 16, c.t * 1.5, 3, 4)
    return r * (1 - .35 * smooth(.7, .97, q))[:, None], .5


def dokkaebi(out):
    b = humanoid(.52, .78, .92, .96, (.20, .80), (.40, .80), (.60, .80), (.115, .50), (.125, .30), (.13, .10))
    k = Critter('dokkaebi', b)

    def body(p):
        q = np.abs(p[:, 0:1]) * [1, 0, 0] + p * [0, 1, 1]
        d = sph(p, (0, .62, 0), .205, (1.02, 1., .88))                       # round belly
        d = su(d, sph(p, (0, .82, .005), .165, (1.12, .85, .9)), .06)
        d = su(d, sph(p, (0, .52, .01), .17, (1.05, .8, .95)), .05)
        d = su(d, cap(q, (.15, .82, 0), (.40, .80, 0), .080, .062), .05)
        d = su(d, cap(q, (.40, .80, 0), (.585, .80, 0), .062, .075), .03)
        d = su(d, sph(q, (.655, .80, -.005), .078, (1, .8, 1.05)), .03)
        for a, z in ((-28, -.045), (-4, -.012), (18, .028)):
            u = np.array([np.cos(np.radians(a)), -.10, np.sin(np.radians(a)) - .0])
            s0 = np.array([.695, .795, z])
            d = su(d, cap(q, s0, s0 + nz(u) * .070, .028, .022), .012)
        d = su(d, cap(q, (.665, .785, -.06), (.690, .765, -.125), .028, .022), .014)
        d = su(d, cap(q, (.115, .50, 0), (.128, .30, -.01), .108, .078), .05)
        d = su(d, cap(q, (.128, .30, -.01), (.130, .11, .01), .080, .062), .03)
        d = su(d, box(q, (.135, .055, -.045), (.070, .055, .125), .050), .035)
        for tx in (-.045, 0, .045):
            d = su(d, sph(q, (.135 + tx, .035, -.170), .032), .012)
        # neck + head
        d = su(d, cap(p, (0, .85, 0), (0, .98, 0), .10), .05)
        h = sph(p, (0, 1.12, .0), .250, (1.02, .90, .92))
        h = su(h, sph(p, (0, 1.00, -.05), .190, (1.12, .62, .95)), .06)      # jaw
        h = su(h, sph(q, (.115, 1.225, -.190), .050, (1.7, .62, .9)), .035)   # brow
        h = ss(h, sph(q, (.115, 1.150, -.262), .050, (1.2, 1., .8)), .02)
        h = su(h, sph(p, (0, 1.095, -.245), .044, (1.25, .85, 1.)), .025)
        h = su(h, sph(q, (.040, 1.083, -.232), .026), .015)
        e = np.minimum(cap(q, (.235, 1.13, .01), (.325, 1.20, .045), .055, .020), 9)
        e = su(e, cap(q, (.325, 1.20, .045), (.375, 1.255, .065), .022, .006), .02)
        e = ss(e, sph(q, (.285, 1.165, -.030), .034, (1.5, .9, .8)), .015)
        h = su(h, e, .03)
        d = su(d, h, .045)
        d = ss(d, sph(p, (0, .600, -.205), .012), .015)
        return d
    m = mesh_sdf(body, (-.86, -.03, -.36), (.86, 1.46, .30), .0125, 8600, 'dk_skin')
    k.add(m, seg=k.segs({'Head': ((0, 1.02, 0), (0, 1.25, 0), 1.6), 'UpperChest': ((0, .78, 0), (0, .86, 0), 1.1)}))
    for sg in (-1, 1):
        q = spline([(sg * .100, 1.325, -.060), (sg * .130, 1.425, -.085), (sg * .125, 1.510, -.065), (sg * .095, 1.575, -.030)], 12)
        k.add(tube(q, np.interp(np.linspace(0, 1, 12), [0, .5, 1], [.044, .030, .002]), 9, paint='dk_horn'), 'Head')
        t = tube(spline([(sg * .125, 1.015, -.215), (sg * .135, 1.050, -.240), (sg * .128, 1.092, -.236)], 6), np.linspace(.0165, .001, 6), 7, paint='plain', col='#fff6de')
        k.add(t, 'Head')
    # wild tuft
    rng = np.random.RandomState(2)
    for i in range(17):
        a = i * 2.4
        r0 = .15 * np.sqrt((i + .5) / 17)
        p0 = np.array([np.cos(a) * r0 * 1.1, 1.335 - r0 * .25, np.sin(a) * r0 + .045])
        u = nz(np.array([np.cos(a) * .55, 1.15, np.sin(a) * .55 + .35]))
        L = rng.uniform(.13, .22)
        q = spline([p0, p0 + u * L * .5, p0 + u * L + [0, -.02, .05]], 6)
        k.add(tube(q, np.interp(np.linspace(0, 1, 6), [0, .3, 1], [.030, .036, .001]), 6, flat=.6, paint='hairtuft', share='tuft'), 'Head')
    # tiger skirt with ragged hem, rope belt, bead necklace
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    R = []
    for i, (y, rx, rz) in enumerate(((.585, .222, .200), (.52, .232, .212), (.44, .252, .228), (.36, .272, .245), (.315, .280, .252))):
        w = .014 * np.sin(a * 7) * i / 4
        yy = y - (.035 * np.abs(((a / (2 * np.pi) * 9) % 1) - .5) * 2 * (i == 4))
        R.append(np.stack([np.sin(a) * (rx + w), np.broadcast_to(yy, a.shape), np.cos(a) * (rz + w)], 1))
    sk = orient_out(loft(np.array(R), True, 'tiger'), np.array([[0, y, 0] for y in np.linspace(.3, .6, 9)]))
    seg = {'Hips': ((0, .60, 0), (0, .50, 0), 1.), 'LeftUpperLeg': ((-.13, .42, 0), (-.14, .28, 0), .8), 'RightUpperLeg': ((.13, .42, 0), (.14, .28, 0), .8)}
    k.add(sk, seg=seg, power=3.)
    ln = sk.copy()
    ln.v = ln.v - sk.n * .006
    ln.f, ln.n, ln.outline = ln.f[:, ::-1], -sk.n, ln.outline * 0 - 1
    ln.paint, ln.kw, ln.size = 'plain', dict(col='#8a5226'), (64, 64)
    ln.W = sk.W
    k.add(ln)
    P = np.stack([np.sin(a) * .222, np.full(40, .583), np.cos(a) * .202], 1)
    k.add(tube(np.vstack([P, P[:1]]), .0165, 8, paint='rope', turns=40, cap=False, col='#e6c98a', dark='#8a5a2c'), 'Hips')
    k.add(sphere((0, .583, -.215), .030, 12, 8, 'ember_gem', (1, 1, .7)), 'Hips')
    for i in range(16):
        t = i / 16 * 2 * np.pi
        k.add(sphere((np.sin(t) * .148, .895 - .055 * (np.cos(t) < 0) * abs(np.cos(t)) - .012, np.cos(t) * .128 - .02 - .035 * max(-np.cos(t), 0)), .021 if i % 2 else .015, 8, 6, 'jade_gem', share='bead' + str(i % 2), **(dict(col='#f3e2b0', dark='#9a6a34') if i % 2 else {})), 'UpperChest')
    for S, sg in (('Left', -1), ('Right', 1)):
        for x, r in ((.545, .078),):
            k.add(orient_out(loft(np.array([[(sg * (x + dx), .80 + np.cos(t) * rr, np.sin(t) * rr) for t in np.linspace(0, 2 * np.pi, 16, endpoint=False)] for dx, rr in ((-.022, r * .9), (-.018, r), (.018, r * 1.02), (.022, r * .92))]), True, 'metal', lines=2), np.array([[sg * x, .80, 0]])), S + 'LowerArm')
    k.finish(out, 1024, 900)
    # his club
    pr = [(0, .66), (.050, .655), (.078, .62), (.086, .54), (.078, .40), (.058, .24), (.036, .10), (.026, .02), (.024, -.10), (.034, -.13), (.030, -.16), (0, -.165)]
    club = [orient_out(lathe(pr, 14, 'club'), np.array([[0, y, 0] for y in np.linspace(-.15, .65, 24)]))]
    for i in range(22):
        t, y = i * 2.4, .26 + .36 * (i / 22)
        r = np.interp(y, [.24, .40, .54, .62], [.058, .078, .086, .078])
        d = np.array([np.cos(t), .1, np.sin(t)])
        club.append(tube([d * [r - .012, 0, r - .012] + [0, y, 0], d * [r + .036, .5, r + .036] + [0, y, 0]], np.array([.0135, .0008]), 6, up=(0, 1, 0), paint='metal', share='spk'))
    club.append(tube(np.array([[np.sin(t) * .031, -.10 + .0125 * j, np.cos(t) * .031] for j in range(9) for t in np.linspace(0, 2 * np.pi, 13)[:-1]]), .0065, 5, paint='rope', turns=50, cap=False, col='#e0586a', dark='#8f2340'))
    write_prop(out, 'club', club, 512)


@painter
def club(c):
    t = c.t
    r = lerp(np.tile(C('#6a3f28'), (len(t), 1)), C('#9a6238'), smooth(.7, .1, t)[:, None])
    q = ridge(c.s * 9, c.t * 4, 3, 4)
    r = r * (1 - .35 * smooth(.72, .97, q))[:, None]
    g = band(t, .10, .125, .003) + band(t, .52, .545, .003)
    return lerp(shade_ao(c, r, .5), np.tile(GOLD, (len(t), 1)), g[:, None]), np.maximum(g, .1)


def write_prop(out, name, ps, atlas, density=1500):
    for m in ps:
        if m.n is None:
            m.normals()
    bake_ao(ps, 18, .2)
    q = []
    for m in ps:
        if m.unwrap:
            m = paint.unwrap(m)
            m.dim = (1., 1.)
        else:
            m.dim = paint.mesh_dim(m)
        q.append(m)
    ps = q
    paint.pack(ps, atlas, atlas, density)
    img, _ = paint.render(ps, atlas, atlas)
    paint.save_rgba(img, f'{out}/{name}.png')
    m = concat(ps)
    ao = np.concatenate([p.ao for p in ps])
    w = Writer()
    d = dict(v=m.v, n=np.vstack([p.n for p in ps]), uv=np.vstack([p.uv for p in ps]), f=m.f, c=np.stack([ao, np.clip(m.outline * .8, 0, 1), np.zeros(len(ao)), m.outline > -.5], 1))
    w.j['scenes'][0]['nodes'] = [w.node(name=name, mesh=w.mesh(name, [w.primitive(d, w.material(name))], None))]
    w.save(f'{out}/{name}.glb')
    print(name, 'tris', len(m.f))


# =================================================================== stone general
@painter
def stone(c, col='#9a9c98', deep='#4f5560', moss='#6f8a4a', runes=True):
    x, y, z = c.p.T
    n = c.n
    f = fbm(x * 7 + z * 5 + 3, y * 7 + 1, 4, 4)
    r = lerp(np.tile(C(deep), (len(x), 1)), C(col), smooth(.25, .75, f)[:, None])
    cr = ridge(x * 3.1 + z * 2.3 + 7, y * 3.1 + 4, 4, 8)
    crack = smooth(.945, .985, cr)
    r = r * (1 - .55 * crack)[:, None]
    r = over(r, '#d9d6c9', smooth(.75, .92, vnoise(x * 60, y * 60 + z * 40, 2)) * .30)
    mo = smooth(.35, .85, n[:, 1] + .5 * (fbm(x * 9, z * 9 + y * 3, 3, 6) - .5))
    r = lerp(r, C(moss) * (.7 + .6 * vnoise(x * 70, z * 70 + y * 50, 3))[:, None], (mo * .85)[:, None])
    r = shade_ao(c, r, .6)
    g = crack * smooth(.5, .62, fbm(x * 2 + 9, y * 2, 3, 3)) if runes else 0 * crack
    r = lerp(r, C('#ffcf6a'), (g * .95)[:, None])
    return r, np.where(g > .35, .75, .05)


@painter
def stoneface(c):
    """carved guardian face"""
    r, m = stone(c, runes=False)
    x, y, z = c.p.T
    f = (z < -.15) * (c.n[:, 2] < .2)
    ax = np.abs(x)
    ex, ey = ax - .125, y - 2.185
    r = over(r, '#2c2f38', aa(np.hypot(ex / 1.5, ey) - .070, .008) * f * .85)
    e = aa(np.hypot(ex / 1.35, ey) - .046, .006) * f
    r = over(r, '#ffcf6a', e)
    r = over(r, '#6a2c10', aa(np.hypot(ex, ey) - .018, .004) * f)
    mth = aa(np.maximum(np.abs(y - 1.955 - .10 * ax) - .040, ax - .165), .006) * f
    r = over(r, '#2c2f38', mth * .9)
    tq = np.abs(((x / .055) % 1) - .5)
    r = over(r, '#d9d6c9', mth * (tq < .43) * (np.abs(y - 1.955 - .10 * ax) > .006) * .85)
    return r, np.maximum(m, np.where(e > .5, .75, 0))


def rock(p, c, h, seed, r=.05, amp=.05, R=None):
    q = p @ np.eye(3)
    n = fbm(q[:, 0] * 4 + seed * 3.1 + q[:, 2] * 2.2, q[:, 1] * 4 + seed + q[:, 2] * 1.7, 3, seed) - .5
    # faceted: box intersected with a few planes
    d = box(p, c, h, r, R)
    rng = np.random.RandomState(seed)
    u = nz(rng.normal(size=(7, 3)))
    k = np.max((p - np.asarray(c, float)) @ u.T - np.abs(u) @ np.asarray(h, float) * .80, axis=1)
    return np.maximum(d, k) + n * amp


def general(out):
    b = humanoid(1.05, 1.55, 1.86, 1.92, (.52, 1.66), (.86, 1.60), (1.22, 1.55), (.24, .98), (.26, .58), (.27, .20))
    k = Critter('general', b)
    st = .024
    def part(fn, lo, hi, n, bone, pt='stone', **kw):
        k.add(mesh_sdf(fn, lo, hi, st, n, pt, **kw), bone)
    part(lambda p: su(rock(p, (0, 1.48, 0), (.46, .34, .30), 3, .10, .07), rock(p, (0, 1.72, .02), (.36, .16, .24), 4, .08, .05), .06), (-.62, 1.0, -.46), (.62, 2.0, .46), 1500, 'UpperChest')
    part(lambda p: rock(p, (0, 1.05, 0), (.33, .20, .24), 5, .07, .05), (-.5, .75, -.4), (.5, 1.35, .4), 600, 'Hips')
    # helmet head
    part(lambda p: su(su(rock(p, (0, 2.08, -.02), (.25, .25, .23), 6, .09, .025), sph(p, (0, 2.055, -.265), .055, (.9, 1.5, 1.)), .03), box(p, (0, 2.262, -.225), (.23, .028, .05), .02), .03), (-.4, 1.72, -.42), (.4, 2.45, .36), 1500, 'Head', 'stoneface')
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    hel = [(.36, 2.235), (.345, 2.265), (.30, 2.33), (.25, 2.42), (.16, 2.50), (.075, 2.545), (.055, 2.60), (.075, 2.64), (.0, 2.70)]
    R = np.array([[(np.sin(t) * r * (1 + .02 * np.sin(5 * t + i)), y, np.cos(t) * r * (1 + .02 * np.cos(4 * t + i))) for t in a] for i, (r, y) in enumerate(hel)])
    h = orient_out(loft(R, True, 'stone', col='#7f858c', unwrap=True), np.array([[0, y, 0] for y in np.linspace(2.24, 2.68, 12)]))
    k.add(h, 'Head')
    ln = h.copy(); ln.f = ln.f[:, ::-1]; ln.n = -h.n; ln.v = ln.v - h.n * .02; ln.outline = ln.outline * 0 - 1; ln.unwrap = True
    k.add(ln, 'Head')
    for S, sg in (('Left', -1), ('Right', 1)):
        mir = np.array([sg, 1, 1.])
        part(lambda p: rock(p * mir, (.58, 1.72, 0), (.23, .19, .23), 7, .08, .05), (min(sg * .28, sg * .90), 1.42, -.36), (max(sg * .28, sg * .90), 2.02, .36), 700, S + 'UpperArm')
        part(lambda p: rock(p * mir, (.76, 1.61, 0), (.17, .12, .13), 8, .05, .03), (min(sg * .5, sg * 1.02), 1.4, -.22), (max(sg * .5, sg * 1.02), 1.82, .22), 300, S + 'UpperArm')
        part(lambda p: rock(p * mir, (1.08, 1.56, 0), (.24, .19, .19), 9, .07, .05), (min(sg * .74, sg * 1.42), 1.26, -.32), (max(sg * .74, sg * 1.42), 1.86, .32), 700, S + 'LowerArm')
        part(lambda p: su(rock(p * mir, (1.44, 1.52, 0), (.17, .15, .17), 10, .06, .03), cap(p * mir, (1.42, 1.50, -.16), (1.55, 1.46, -.22), .055), .03), (min(sg * 1.2, sg * 1.72), 1.24, -.36), (max(sg * 1.2, sg * 1.72), 1.80, .28), 600, S + 'Hand')
        part(lambda p: rock(p * mir, (.25, .78, 0), (.17, .25, .18), 11, .06, .04), (min(0, sg * .5), .46, -.28), (max(0, sg * .5), 1.10, .28), 500, S + 'UpperLeg')
        part(lambda p: rock(p * mir, (.265, .38, 0), (.19, .24, .20), 12, .06, .04), (min(0, sg * .54), .08, -.30), (max(0, sg * .54), .70, .30), 500, S + 'LowerLeg')
        part(lambda p: rock(p * mir, (.275, .10, -.06), (.20, .10, .28), 13, .05, .03), (min(0, sg * .56), -.06, -.44), (max(0, sg * .56), .28, .30), 400, S + 'Foot')
    # carved breastplate boss and rope with paper charms
    k.add(disc((0, 1.52, -.345), (0, 0, -1), .150, 24, .05, 'dhface', dome=.4), 'UpperChest')
    P = np.stack([np.sin(a) * .40, 1.21 + .03 * np.sin(a * 3), np.cos(a) * .33], 1)
    k.add(tube(np.vstack([P, P[:1]]), .034, 8, paint='rope', turns=34, cap=False, col='#e6d3a0', dark='#8f7440'), 'Hips')
    for i, t in enumerate((np.pi - .75, np.pi - .25, np.pi + .25, np.pi + .75, .4, -.4)):
        q = np.array([np.sin(t) * .435, 1.19, np.cos(t) * .365])
        o_ = nz(q * [1, 0, 1])
        k.add(ribbon(spline([q, q + o_ * .02 + [0, -.14, 0], q + o_ * .01 + [0, -.30, 0]], 6), o_, .085, .004, 'charm', share='charm'), 'Hips')
    k.finish(out, 1024, 420)


@painter
def dhface(c):
    from characters.danhwi import dh_buckle
    r, m = dh_buckle(c)
    return lerp(r, C('#a9a79c'), .55), .2


@painter
def charm(c):
    r = cloth(c, '#f6e6b0', folds=0, ao=.4)
    x, t = c.s - .5, c.t
    k = aa(np.abs(x) - .03, .01) * band(t, .15, .85, .01)
    for q, w in ((.25, .26), (.42, .20), (.58, .28), (.74, .18)):
        k = np.maximum(k, aa(np.maximum(np.abs(t - q - .04 * np.abs(x)) - .014, np.abs(x) - w), .008))
    return over(r, '#c2302a', k), 0.


# =================================================================== boar
@painter
def boar_fur(c):
    x, y, z = c.p.T
    r = lerp(np.tile(C('#6b4a3c'), (len(x), 1)), C('#c79a72'), smooth(.2, -.8, c.n[:, 1])[:, None])
    r = lerp(r, C('#3a2630'), (smooth(.35, .9, c.n[:, 1]) * .75)[:, None])
    q = ridge(x * 14 + y * 5, z * 5 + y * 12, 3, 5)
    r = r * (1 - .30 * smooth(.70, .97, q))[:, None]
    ax = np.abs(x)
    ex, ez, ey = ax - .165, z + .74, y - .735
    e = aa(np.hypot(ez, ey) - .040, .004) * (ax > .10) * (z < -.6)
    r = over(r, '#2a1218', aa(np.hypot(ez, ey) - .055, .006) * (ax > .10) * (z < -.6))
    r = over(r, '#ff6a3a', e)
    r = over(r, '#fff0c0', aa(np.hypot(ez + .008, ey) - .015, .003) * (ax > .10) * (z < -.6))
    sn = smooth(-1.035, -1.055, z)
    r = lerp(r, C('#d98f86'), sn[:, None])
    r = over(r, '#5a2a30', aa(np.hypot(ax - .040, (y - .575) * .8) - .020, .004) * sn)
    r = over(r, '#2f2028', smooth(.085, .070, y))
    # lightning-like metal markings
    k = smooth(.90, .97, ridge(z * 2.2 + 3, y * 3.5 + ax * 2, 3, 9)) * (np.abs(z) < .55) * (ax > .12)
    r = over(r, '#e8edf5', k * .75)
    return shade_ao(c, r, .5), np.where(e > .5, .75, .12)


def boar(out):
    bones = [('Hips', None, (0, .62, .32)), ('Chest', 'Hips', (0, .66, -.16)), ('Head', 'Chest', (0, .70, -.52)), ('Tail', 'Hips', (0, .70, .56))]
    for S, s in (('Left', -1), ('Right', 1)):
        bones += [(S + 'FrontUp', 'Chest', (s * .17, .50, -.30)), (S + 'FrontLow', S + 'FrontUp', (s * .17, .26, -.30)), (S + 'BackUp', 'Hips', (s * .16, .52, .38)), (S + 'BackLow', S + 'BackUp', (s * .16, .28, .42))]
    k = Critter('boar', FakeBase(bones))

    def body(p):
        q = np.abs(p[:, 0:1]) * [1, 0, 0] + p * [0, 1, 1]
        d = sph(p, (0, .68, -.16), .30, (.88, 1.02, 1.10))
        d = su(d, sph(p, (0, .60, .28), .25, (.90, .95, 1.15)), .10)
        d = su(d, sph(p, (0, .72, -.50), .21, (.90, 1., 1.1)), .08)
        d = su(d, cap(p, (0, .69, -.62), (0, .59, -.98), .155, .085), .06)
        d = su(d, box(p, (0, .580, -1.035), (.085, .070, .030), .025), .02)
        d = su(d, cap(p, (0, .565, -.70), (0, .515, -.94), .085, .050), .04)
        d = su(d, sph(q, (.10, .80, -.70), .06, (1.2, .7, 1.2)), .04)
        d = su(d, cap(q, (.13, .86, -.56), (.20, .99, -.53), .055, .012), .03)
        d = su(d, cap(q, (.16, .54, -.30), (.17, .28, -.30), .100, .058), .06)
        d = su(d, cap(q, (.17, .28, -.30), (.17, .07, -.32), .056, .050), .03)
        d = su(d, cap(q, (.155, .54, .36), (.16, .30, .42), .115, .060), .06)
        d = su(d, cap(q, (.16, .30, .42), (.16, .07, .38), .056, .050), .03)
        d = su(d, box(q, (.17, .035, -.335), (.055, .035, .065), .025), .02)
        d = su(d, box(q, (.16, .035, .365), (.055, .035, .065), .025), .02)
        return d
    m = mesh_sdf(body, (-.44, -.02, -1.12), (.44, 1.08, .66), .017, 5200, 'boar_fur')
    h = {n: k.rig.head[i] for i, n in enumerate(k.rig.names)}
    seg = {'Hips': (h['Hips'], h['Hips'] + [0, 0, -.2], 1.4), 'Chest': (h['Chest'], h['Chest'] + [0, 0, -.18], 1.5), 'Head': (h['Head'] + [0, 0, -.08], (0, .60, -1.0), 1.1)}
    for S in ('Left', 'Right'):
        for q in ('Front', 'Back'):
            u, l = h[S + q + 'Up'], h[S + q + 'Low']
            seg[S + q + 'Up'] = (u, l, .55)
            seg[S + q + 'Low'] = (l, l * [1, 0, 1] + [0, .05, 0], .5)
    k.add(m, seg=seg, power=5.)
    rng = np.random.RandomState(3)
    for i in range(20):      # mane
        z = lerp(-.70, .30, i / 19)
        y = np.interp(z, [-.70, -.5, -.16, .1, .3], [.835, .925, .985, .92, .84])
        for x in (-.035, .035):
            p0 = np.array([x, y - .03, z])
            L = .16 * np.interp(z, [-.7, -.3, .3], [.7, 1.15, .6]) * rng.uniform(.85, 1.15)
            q = spline([p0, p0 + [x * .6, L * .62, .03], p0 + [x, L * .9, .10]], 5)
            k.add(tube(q, np.array([.030, .034, .026, .014, .001]), 5, up=(1, 0, 0), flat=1., paint='hairtuft', col='#3a2630', tip='#8a5a4a', share='mane'), 'Head' if z < -.55 else ('Chest' if z < .1 else 'Hips'))
    for sg in (-1, 1):
        q = spline([(sg * .085, .545, -.90), (sg * .150, .560, -.955), (sg * .178, .640, -.965), (sg * .165, .725, -.930)], 9)
        k.add(tube(q, np.linspace(.026, .002, 9), 8, paint='dk_horn', tip='#fffaf0'), 'Head')
    k.add(tube(spline([(0, .69, .55), (0, .68, .63), (.02, .60, .67), (0, .52, .66)], 8), np.array([.022, .018, .015, .013, .012, .020, .022, .002]), 6, paint='hairtuft', col='#6b4a3c', tip='#3a2630'), 'Tail')
    k.finish(out, 1024, 700)


# =================================================================== eoduksini: a hooded shade
@painter
def shade(c):
    x, y, z = c.p.T
    q = fbm(x * 5 + z * 3 + 2, y * 3.5, 4, 3)
    r = lerp(np.tile(C('#120d20'), (len(x), 1)), C('#3a2a68'), (smooth(.35, .85, q) * smooth(.0, 1.6, y))[:, None])
    r = over(r, '#6d4fc0', smooth(.88, .97, ridge(x * 4 + 1, y * 3 + z * 2, 3, 6)) * .5)
    f = (z < -.05) & (y > 1.35)
    ax = np.abs(x)
    ex, ey = ax - .062, y - 1.545 + (ax - .062) * .35
    e = aa(np.hypot(ex / 1.5, ey / .72) - .026, .003) * f
    r = over(r, '#d8c2ff', e)
    r = over(r, '#ffffff', aa(np.hypot(ex / 1.2, ey / .8) - .011, .003) * f)
    mth = aa(np.abs(y - 1.430 - .5 * ax * ax * 9 - .012 * np.sin(x * 160)) - .010 * smooth(.13, .02, ax), .003) * f * (ax < .12)
    r = over(r, '#b79cff', mth)
    return shade_ao(c, r, .4), np.where((e > .4) | (mth > .4), .75, 0.)


def shade_ghost(out):
    b = humanoid(.86, 1.16, 1.34, 1.40, (.20, 1.24), (.46, 1.22), (.76, 1.20), (.10, .80), (.11, .45), (.11, .12))
    k = Critter('eoduk', b)

    def body(p):
        q = np.abs(p[:, 0:1]) * [1, 0, 0] + p * [0, 1, 1]
        n = .030 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 7 + p[:, 1] * 5) * smooth(.95, .1, p[:, 1])
        d = cap(p, (0, .16, .03), (0, 1.12, .0), .27, .165) + n
        d = np.maximum(d, -(p[:, 1] - .10 - .07 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 9)))
        d = su(d, sph(p, (0, 1.18, .02), .17, (1.35, .75, .95)), .08)
        d = su(d, sph(p, (0, 1.50, .0), .165, (1., 1.12, 1.02)), .07)
        d = su(d, curve(p, [(0, 1.60, .02), (0, 1.74, .08), (0, 1.80, .20), (0, 1.76, .30)], (.12, .075, .040, .008)), .06)
        d = ss(d, sph(p, (0, 1.505, -.150), .092, (1.05, 1.15, .8)), .03)
        d = np.minimum(d, sph(p, (0, 1.50, -.045), .105, (1., 1.15, .9)))
        d = su(d, cap(q, (.18, 1.23, 0), (.46, 1.22, 0), .080, .055), .06)
        d = su(d, cap(q, (.46, 1.22, 0), (.76, 1.20, 0), .055, .070), .04)
        d = su(d, cap(q, (.58, 1.18, 0), (.70, .98, .02), .055, .010), .06)
        for a in (-38, -12, 14, 38):
            u = np.array([np.cos(np.radians(a)), -.12, np.sin(np.radians(a))])
            s0 = np.array([.80, 1.195, u[2] * .035])
            d = su(d, cap(q, s0, s0 + nz(u) * .20, .022, .004), .02)
        return d
    m = mesh_sdf(body, (-1.08, .0, -.36), (1.08, 1.90, .42), .0165, 5600, 'shade')
    seg = k.segs({'Head': ((0, 1.45, 0), (0, 1.65, 0), 1.5), 'Hips': ((0, .86, 0), (0, .60, 0), 1.6), 'LeftUpperLeg': ((-.12, .55, 0), (-.13, .40, 0), 1.), 'RightUpperLeg': ((.12, .55, 0), (.13, .40, 0), 1.),
                  'LeftLowerLeg': ((-.13, .35, 0), (-.14, .10, 0), 1.), 'RightLowerLeg': ((.13, .35, 0), (.14, .10, 0), 1.)})
    for n in ('LeftFoot', 'RightFoot'):
        seg.pop(n)
    k.add(m, seg=seg, power=4.)
    k.finish(out, 1024, 650, outline=.8)


# =================================================================== mask flame
@painter
def talmask(c):
    """lacquered festival mask with one raised brow, laughing"""
    x, y, z = c.p.T
    r = np.tile(C('#e8a24a'), (len(x), 1))
    r = r * (.90 + .16 * fbm(x * 12, y * 12, 3, 3))[:, None]
    fr = smooth(.25, -.25, c.n[:, 2])
    r = lerp(np.tile(C('#6b3a22'), (len(x), 1)), r, fr[:, None])
    ax = np.abs(x)
    r = over(r, '#c23a2c', aa(np.hypot(ax - .125, y + .055) - .038, .004) * fr)
    for w in (.02, .038, .056):
        r = over(r, '#7a3a1a', aa(np.abs(np.hypot((ax - .125) / 1.0, (y + .040) / 1.0) - w - .035) - .0028, .002) * (ax > .06) * (y > .02 - ax * .1) * fr * .7)
    ey = y - .055 - .20 * (ax - .085) ** 2 * -8 - .03
    e = aa(np.abs(ey) - .013 * smooth(.075, .02, np.abs(ax - .085)), .002) * (np.abs(ax - .085) < .062) * fr
    r = over(r, '#1a0c10', e)
    br = aa(np.abs(y - .135 + 2.2 * (ax - .09) ** 2 - .02 * (x > 0)) - .012, .003) * (np.abs(ax - .09) < .075) * fr
    r = over(r, '#2a1410', br)
    my = -.120 + 1.35 * x ** 2 * 2
    m = aa(np.abs(y - my) - .036 * smooth(.145, .05, ax), .003) * fr * (ax < .14)
    r = over(r, '#4a0f14', m)
    r = over(r, '#fff3dc', m * aa(np.abs(y - my - .012) - .010, .003) * (np.abs(((x / .03) % 1) - .5) < .43))
    r = over(r, '#c23a2c', aa(np.hypot(x, y - .175) - .018, .003) * fr)
    g = e * .9
    r = lerp(r, C('#ffdf7a'), (aa(np.abs(ey) - .006, .002) * (np.abs(ax - .085) < .040) * fr)[:, None])
    return shade_ao(c, r, .45), np.where(g > .5, .75, .28)


def mask(out):
    def body(p):
        q = np.abs(p[:, 0:1]) * [1, 0, 0] + p * [0, 1, 1]
        d = sph(p, (0, 0, .0), .225, (.92, 1.15, .62))
        d = ss(d, sph(p, (0, 0, .10), .215, (.92, 1.12, .72)), .012)
        d = np.maximum(d, p[:, 2] - .035)
        d = su(d, sph(p, (0, .000, -.150), .036, (.9, 1.5, 1.1)), .025)
        d = su(d, sph(q, (.030, -.030, -.145), .021), .015)
        d = su(d, sph(q, (.125, -.045, -.105), .050, (1, .85, .8)), .03)
        d = su(d, curve(q, [(.03, .125, -.128), (.09, .155, -.118), (.155, .125, -.085)], (.016, .022, .012)), .018)
        d = su(d, sph(p, (0, -.215, -.085), .045, (1.2, .8, .8)), .035)
        d = ss(d, sph(p, (0, -.100, -.165), .050, (2.2, .55, .8)), .02)
        return d
    m = mesh_sdf(body, (-.28, -.32, -.24), (.28, .32, .10), .0095, 3000, 'talmask')
    ps = [m]
    for sg in (-1, 1):
        ps.append(tas_((sg * .205, -.02, .0), .15))
    write_prop(out, 'talmask', ps, 512, 1200)


def tas_(p, L):
    from weapons import tas
    return tas(p, L, '#cf4250', '#6a1426', .020)


# =================================================================== imugi: head, body segment ring profile, antlers, pearl
@painter
def imugi_scale(c, col='#2f5f7a', deep='#132a44', belly='#e9dcb8'):
    """st: s around (0 = back of the body, .5 = belly), t along"""
    s, t = c.s, c.t
    nx, ny = 22, 44
    v = t * ny
    j = np.floor(v)
    u = s * nx + .5 * (j % 2)
    fu, fv = (u % 1) - .5, v - j
    d = np.hypot(fu * 1.05, np.maximum(fv - .45, 0) * 1.1)
    r = lerp(np.tile(C(deep), (len(s), 1)), C(col), smooth(1.0, .1, fv + np.abs(fu) * .8)[:, None])
    r = over(r, '#8fd0dc', band(d, .36, .44, .03) * .55)
    b = smooth(.155, .125, np.abs(s - .5))
    q = np.abs(((t * ny * .8) % 1) - .5) * 2
    br = lerp(np.tile(C(belly), (len(s), 1)), C('#a8895a'), (smooth(.7, 1., q) * .8)[:, None])
    r = lerp(r, br, b[:, None])
    e = band(np.abs(s - .5), .135, .158, .006)
    r = over(r, '#e7c069', e)
    return r, np.where(e > .5, .8, .12)


@painter
def imugi_head(c):
    x, y, z = c.p.T
    ax = np.abs(x)
    up = smooth(-.25, .25, c.n[:, 1])
    r = lerp(np.tile(C('#e9dcb8'), (len(x), 1)), C('#2f5f7a'), up[:, None])
    q = np.abs((((z + ax * .3) * 13) % 1) - .5) * 2
    w = np.abs((((ax + z * .15) * 15) % 1) - .5) * 2
    r = r * (1 - .28 * np.maximum(smooth(.80, .97, q), smooth(.84, .98, w)) * up)[:, None]
    r = lerp(r, C('#132a44'), (smooth(.5, 1., c.n[:, 1]) * .45)[:, None])
    e_ = np.hypot((z + .235) / 1.25, y - .115) - .044
    f = (ax > .10)
    r = over(r, '#0c1626', aa(e_ - .016, .006) * f)
    e = aa(e_, .004) * f
    r = over(r, '#ffd45a', e)
    r = over(r, '#1a0a0e', aa(np.hypot((z + .235) / .34, y - .115) - .034, .003) * f)
    nn = aa(np.hypot(ax - .045, (z + .605) * .8) - .020, .004) * (y > .0)
    r = over(r, '#0c1626', nn)
    lip = band(np.abs(y + .030 + .06 * np.sin(z * 9)), -.01, .010, .003) * (z < -.05) * (c.n[:, 1] < .6)
    r = over(r, '#e7c069', lip * .8)
    return shade_ao(c, r, .5), np.where(e > .5, .75, .15)


@painter
def antler(c):
    r = lerp(np.tile(C('#a8702c'), (len(c.t), 1)), C('#ffe9b0'), smooth(.0, .8, c.t)[:, None])
    return r, np.where(c.t > .55, .72, .3)


@painter
def mane(c, col='#2a7f8f', tip='#c9f6e0'):
    r = lerp(np.tile(C(col), (len(c.t), 1)), C(tip), smooth(.45, 1., c.t)[:, None])
    q = ridge(c.s * 12, c.t * 1.2, 3, 4)
    return r * (1 - .25 * smooth(.7, .97, q))[:, None], .5


def imugi(out):
    def up(p):
        q = np.abs(p[:, 0:1]) * [1, 0, 0] + p * [0, 1, 1]
        d = sph(p, (0, .03, .0), .185, (1., .82, 1.15))
        d = su(d, cap(p, (0, .055, -.12), (0, .015, -.58), .150, .078), .06)
        d = su(d, box(p, (0, .012, -.60), (.088, .050, .055), .040), .04)
        d = su(d, sph(q, (.048, .058, -.605), .034), .02)
        d = su(d, curve(q, [(.075, .150, -.13), (.120, .180, -.22), (.125, .150, -.32)], (.020, .038, .016)), .03)
        d = ss(d, sph(q, (.150, .115, -.235), .048, (.55, 1., 1.2)), .015)
        d = su(d, curve(q, [(.13, .06, .02), (.22, .10, .12), (.30, .16, .24)], (.050, .038, .004)), .04)
        d = su(d, curve(q, [(.13, -.01, .04), (.22, -.02, .15), (.28, .0, .27)], (.045, .032, .004)), .04)
        d = np.maximum(d, -(p[:, 1] + .035 + .03 * np.sin((p[:, 2] + .1) * 8)) - .5 * smooth(-.02, .12, p[:, 2]))
        return d

    def low(p):
        d = cap(p, (0, -.075, .02), (0, -.075, -.50), .118, .066)
        d = su(d, sph(p, (0, -.08, -.52), .068, (1.05, .7, 1.)), .03)
        d = np.maximum(d, p[:, 1] + .062 - .02 * np.sin((p[:, 2] + .1) * 8))
        return d
    b = FakeBase([('Head', None, (0, 0, .06)), ('Jaw', 'Head', (0, -.05, .02))])
    k = Critter('imugi_head', b)
    k.add(mesh_sdf(up, (-.36, -.12, -.74), (.36, .28, .32), .0125, 5200, 'imugi_head'), 'Head')
    k.add(mesh_sdf(low, (-.2, -.24, -.66), (.2, .0, .18), .0125, 1500, 'imugi_head'), 'Jaw')
    k.add(orient_out(loft(np.array([[(x * w, -.058, z) for x in (-1, 0, 1)] for z, w in ((.0, .085), (-.2, .078), (-.4, .062), (-.55, .048))]), False, 'plain', col='#b03a4a'), np.array([[0, -.2, -.2]])), 'Jaw')
    k.add(tube(spline([(0, -.050, -.12), (0, -.036, -.36), (0, -.020, -.58), (0, -.045, -.72)], 9), np.array([.030, .034, .034, .031, .028, .024, .018, .012, .002]), 7, up=(0, 1, 0), flat=.4, paint='plain', col='#e0586a'), 'Jaw')
    for sg in (-1, 1):
        for z, L, r in ((-.575, .085, .0135), (-.50, .050, .010), (-.43, .045, .010), (-.36, .040, .009), (-.29, .036, .009)):
            x = np.interp(z, [-.6, -.3], [.060, .105]) * sg
            k.add(tube([(x, -.015, z), (x * 1.02, -.02 - L * .6, z + .004), (x * .96, -.015 - L, z + .016)], np.array([r, r * .7, .0008]), 6, paint='plain', col='#fff6de', share='fang'), 'Head')
        for z, L in ((-.545, .060), (-.46, .042), (-.38, .038)):
            x = np.interp(z, [-.6, -.3], [.050, .085]) * sg
            k.add(tube([(x, -.066, z), (x, -.066 + L, z - .004)], np.array([.0105, .0008]), 6, paint='plain', col='#fff6de', share='fang'), 'Jaw')
        # whiskers on chains
        P = [(sg * .078, .010, -.60), (sg * .20, .05, -.64), (sg * .34, .02, -.52), (sg * .46, .06, -.30), (sg * .58, .02, -.05)]
        ids = k.rig.chain('whisk' + ('L' if sg < 0 else 'R'), 'Head', spline(P, 5), stiffness=.4, drag=.3, gravity=.15)
        t = tube(spline(P, 14), np.linspace(.0125, .0015, 14), 6, paint='mane', col='#e7c069', tip='#fff3cf', share='whk')
        t.W = chain_w(k.rig, ids, np.repeat(np.concatenate([[0], np.linspace(0, 1, 14), [1]]), 7), 'Head')
        k.add(t)
        # small horn nubs (young serpent)
        k.add(tube(spline([(sg * .080, .165, -.02), (sg * .105, .235, .03), (sg * .110, .275, .09)], 6), np.linspace(.026, .003, 6), 8, paint='dk_horn', share='nub'), 'Head')
    rng = np.random.RandomState(5)
    for i in range(26):
        a = lerp(-1.9, 1.9, (i % 13) / 12)
        row = i // 13
        p0 = np.array([np.sin(a) * .165, .02 + np.cos(a) * .135, .10 + row * .06])
        u = nz(np.array([np.sin(a) * .9, np.cos(a) * .8, .95 + .5 * row]))
        L = rng.uniform(.20, .32)
        k.add(tube(spline([p0, p0 + u * L * .5, p0 + u * L + [0, -.05, .06]], 6), np.array([.030, .038, .034, .024, .013, .001]), 6, flat=.5, paint='mane', share='mane'), 'Head')
    k.finish(out, 1024, 800)

    # antlers for the ascended dragon
    P = []
    for sg in (-1, 1):
        main_ = spline([(sg * .080, .165, -.02), (sg * .150, .300, .06), (sg * .190, .450, .20), (sg * .170, .600, .36), (sg * .200, .74, .44)], 16)
        P.append(tube(main_, np.linspace(.030, .004, 16), 8, paint='antler', share='ant'))
        for i, d, L in ((5, (sg * .4, .9, -.7), .15), (9, (sg * .9, .6, -.2), .17), (12, (sg * -.1, .9, -.6), .13)):
            q = main_[i]
            d = nz(np.array(d))
            P.append(tube(spline([q, q + d * L * .55, q + d * L + [0, .03, 0]], 6), np.linspace(.020, .002, 6), 7, paint='antler', share='ant2'))
    write_prop(out, 'antlers', P, 256, 900)

    # body: straight tube along +Z, skinned to 28 bones; follows a path in the game
    n, L = 28, 11.2
    bones = [('S0', None, (0, 0, 0))] + [(f'S{i}', f'S{i - 1}', (0, 0, L * i / (n - 1))) for i in range(1, n)]
    k = Critter('imugi_body', FakeBase(bones))
    R, seg = 84, 14
    zz = np.linspace(0, L, R)
    t = zz / L
    rad = interp(t, [(0, .150), (.06, .185), (.16, .255), (.42, .300), (.72, .215), (.92, .080), (1., .012)])
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    rings = np.array([np.stack([np.sin(a) * r, np.cos(a) * r * .94, np.full(seg, z)], 1) for r, z in zip(rad, zz)])
    m = orient_out(loft(rings, True, 'imugi_scale', size=(512, 1000)), np.stack([0 * zz, 0 * zz, zz], 1))

    def sw(z):
        x = np.clip(z / L * (n - 1), 0, n - 1)
        i = np.minimum(np.floor(x + .5).astype(int), n - 1)
        # joint i rotates everything past its head; blend across joints
        W = np.zeros((len(z), n))
        lo = np.clip(np.floor(x).astype(int), 0, n - 2)
        fr = smooth(.0, 1., x - lo)
        del i
        W[np.arange(len(z)), lo] = 1 - fr
        W[np.arange(len(z)), lo + 1] = fr
        return W
    m.W = sw(m.v[:, 2])
    k.add(m)
    # dorsal crest
    for i in range(60):
        z = lerp(.1, L * .97, i / 59)
        r = np.interp(z, zz, rad)
        h = .05 + r * .62
        p0 = np.array([0, r * .90, z])
        c = tube(spline([p0, p0 + [0, h * .62, .06], p0 + [0, h * .88, .20 + h * .2]], 5), np.array([.035, .040, .032, .018, .001]) * (.6 + r * 2.0), 5, up=(1, 0, 0), flat=2.2, paint='mane', share='crest')
        c.W = sw(np.full(len(c.v), z))
        k.add(c)
    k.finish(out, 1024, 260)
    write_prop(out, 'pearl', [sphere((0, 0, 0), .22, 24, 16, 'pearl')], 256, 600)


@painter
def pearl(c):
    n = c.n[:, 1] * .5 + .5
    r = lerp(C('#6fb8ff'), C('#fff6e0'), smooth(.1, .9, n)[:, None])
    q = fbm(c.p[:, 0] * 12 + 4, c.p[:, 1] * 12 + c.p[:, 2] * 8, 3, 4)
    r = lerp(r, C('#ffc9e4'), (smooth(.45, .8, q) * .5)[:, None])
    return over(r, '#ffffff', smooth(.80, .92, n)), .72


ALL = dict(dokkaebi=dokkaebi, general=general, boar=boar, eoduk=shade_ghost, mask=mask, imugi=imugi)

if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for n in (sys.argv[2].split(',') if len(sys.argv) > 2 else ALL):
        ALL[n](sys.argv[1])
