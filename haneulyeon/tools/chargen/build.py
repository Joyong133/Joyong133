"""Assemble a character: weights, occlusion, atlas, GLB + textures + spring metadata."""
import json
import os
import time
import numpy as np
from PIL import Image
import base as basemod
from garment import Body, Rig, rigid
from hair import Head, Hair, hair_texture
from face import Face
from glbio import Writer
from mesh import M, Bvh, layers, clip, compact, weld, weld_w, vnormals, nz, concat, smooth
import paint
from paint import painter, C, lerp


@painter
def skin(c, tex=None, tone='#fde3d3', ao=.35, shadow='#e08a7c'):
    H, W = tex.shape[:2]
    from scipy import ndimage as ndi
    x, y = np.clip(c.s * W - .5, 0, W - 1), np.clip(c.t * H - .5, 0, H - 1)
    rgb = np.stack([ndi.map_coordinates(tex[..., k], [y, x], order=1) for k in range(3)], 1)
    rgb = rgb / np.array([.985, .895, .835]) * C(tone)
    a = smooth(.1, .9, c.ao)
    return lerp(rgb * lerp(np.ones(3), C(shadow), .55), rgb, a[:, None]), 0.33


class Char:
    def __init__(self, name, sex, **cfg):
        self.t0 = time.time()
        self.name, self.sex, self.cfg = name, sex, cfg
        self.base = basemod.load(sex)
        if cfg.get('child'):
            self.childish()
        self.body = Body(self.base)
        self.rig = Rig(self.base)
        self.head = Head(self.base, self.body)
        self.hair = Hair(self.head, self.rig, seed=cfg.get('seed', 1))
        self.parts = []
        self.skin_tex = np.asarray(Image.open(self._bodytex()).convert('RGB'), np.float32) / 255
        self.H = {n: self.base.head[i] for n, i in self.base.idx.items()}

    def childish(self):
        """straight and flat, as children are, before anything is put on"""
        for q in self.base.body.values():
            v = q['v'] = np.array(q['v'], float)
            x, y, z = v.T
            arm = np.abs(x) > .125
            k = np.interp(y, [.50, .78, .90, .98, 1.05, 1.10, 1.16, 1.24, 1.30], [1., .93, .86, .92, 1.03, 1.08, 1.02, .98, 1.])
            fr = np.interp(y, [.80, .95, 1.05, 1.12, 1.20, 1.28, 1.34], [-.086, -.092, -.097, -.096, -.088, -.074, -.058])      # no further forward than this
            bk = np.interp(y, [.72, .82, .90, 1.0, 1.10], [.060, .060, .060, .046, .030])                                         # and no further back
            t = ~arm & (y > .62) & (y < 1.36)
            zz = np.where(z < fr, fr + (z - fr) * .10, z)
            zz = np.where((z > bk) & (y < 1.10), bk + (z - bk) * .25, zz)
            v[:, 2] = np.where(t, zz, z)
            v[:, 0] = np.where(t, x * k, x)

    def _bodytex(self):
        d = os.path.join(basemod.SRC, 'tex_' + self.sex)
        f = [x for x in os.listdir(d) if 'Body_0' in x and not x.endswith('_nml.png')]
        return os.path.join(d, f[0])

    def add(self, m, *skin_parts, bone=None, smooth_w=0):
        """register a garment; weights come from `bone`, from existing m.W or from the nearest body parts"""
        if isinstance(m, (list, tuple)):
            for q in m:
                self.add(q, *skin_parts, bone=bone, smooth_w=smooth_w)
            return m
        if bone:
            rigid(self.rig, m, bone)
        elif m.W is None or skin_parts:
            self.body.skin_to(m, *skin_parts, smooth_it=smooth_w)
        if m.n is None:
            m.normals()
        self.parts.append(m)
        return m

    def skin_area(self, parts, field=None, **kw):
        """exposed skin of the body itself"""
        b = self.body
        if list(parts) == ['torso'] and field is not None:      # shoulders are always dressed: only the neck stays
            inner, lim = field, self.cfg.get('neck', .072 if self.sex == 'Female' else .082)
            field = lambda v: np.minimum(inner(v), lim - np.abs(v[:, 0]))
        k = np.isin(b.part[b.skin.f[:, 0]], parts)
        m = b.skin.copy()
        m.f = b.skin.f[k]
        m = compact(m)
        if field is not None:
            n = m.n
            m = clip(m, field)
            m.n = None
            del n
        m.paint, m.kw = 'skin', dict(tex=self.skin_tex, tone=self.cfg.get('skin', '#fde3d3'))
        m.n = vnormals(m.v, m.f)
        m.unwrap = True
        m.size = kw.get('size')
        m.share = kw.get('share')
        m.group = 'body'
        self.parts.append(m)
        return m

    # ------------------------------------------------------------------
    def occlusion(self, meshes, rays=22, dist=.16):
        v = np.vstack([m.v for m in meshes])
        n = np.vstack([m.n for m in meshes])
        o = np.cumsum([0] + [len(m.v) for m in meshes])
        f = np.vstack([m.f + k for m, k in zip(meshes, o) if not m.loose])
        fv = self.facev
        bv = Bvh(np.vstack([v, fv[0]]), np.vstack([f, fv[1] + len(v)]))
        rng = np.random.RandomState(0)
        from mathutils import Vector
        # cosine distributed directions, stratified per vertex
        k = np.arange(rays)
        phi = k * 2.399963
        ct = np.sqrt(1 - (k + .5) / rays)
        st = np.sqrt(1 - ct**2)
        loc = np.stack([np.cos(phi) * st, np.sin(phi) * st, ct], 1)
        _, first, inv = np.unique(np.round(np.c_[v, n * .2] / 2e-3).astype(int), axis=0, return_index=True, return_inverse=True)
        inv = inv.ravel()
        out = np.zeros(len(first))
        t = bv.t
        for j, i in enumerate(first):
            N = n[i]
            a = np.array([0, 1, 0.]) if abs(N[1]) < .9 else np.array([1., 0, 0])
            B = nz(np.cross(a, N))
            T = np.cross(N, B)
            D = loc @ np.stack([B, T, N])
            p = Vector(v[i] + N * .0035)
            s = 0.
            for d in D:
                h = t.ray_cast(p, Vector(d), dist)
                if h[0] is not None:
                    s += 1 - (h[3] / dist) * .75
            out[j] = 1 - s / rays
        a = out[inv]
        for m, x, y in zip(meshes, o[:-1], o[1:]):
            m.ao = a[x:y]
            if m.tucked is not None:           # no deep shade under the sleeves: a corner that shows must look like cloth
                m.ao = m.ao + np.clip(.9 - m.ao, 0, 1) * m.tucked(m.v)

    def finish(self, out, iris_img, hair_cols, atlas=2048, density=1150, hair_size=(512, 1024), skin_fn=None, sex_face=None, ring=(30., 7.5), gloss=None):
        rig = self.rig
        os.makedirs(out, exist_ok=True)
        fc = Face(self.base, self.cfg.get('face', {}))
        face, fimg = fc.build(rig, iris_img, skin_fn)
        self.facev = (face['v'], face['f'][:0])
        # face skin only as occluder
        ns = len(fc.skin_v)
        self.facev = (face['v'], face['f'][(face['f'] < ns).all(1)])
        hair = self.hair.merged() if self.hair.parts else None
        if hair is not None:
            hair.uv2 = self.hair.ring(*ring)
        for m in self.parts:
            m.W = weld_w(m.v, rig.pad(m.W))
        allm = self.parts + ([hair] if hair is not None else [])
        self.occlusion(allm)
        layers(self.parts)
        parts = []
        for m in self.parts:
            if m.unwrap:
                m = paint.unwrap(m)
                m.dim = (1., 1.)
            else:
                m.dim = paint.mesh_dim(m)
            parts.append(m)
        k = paint.pack(parts, atlas, atlas, density)
        img, _ = paint.render(parts, atlas, atlas)
        paint.save_rgba(img, f'{out}/{self.name}_body.png')
        Image.fromarray((np.clip(fimg, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{out}/{self.name}_face.png')
        if hair is not None:
            paint.save_rgba(hair_texture(*hair_size, **hair_cols), f'{out}/{self.name}_hair.png')
        body = concat(parts)
        body.uv = np.vstack([p.uv for p in parts])
        body.ao = np.concatenate([p.ao for p in parts])
        body.n = np.vstack([p.n for p in parts])
        # legs sit a little deeper on screen so skirts and coats never show them through (thighs only, or down to the ankle under a long robe)
        ix = [rig.names.index(a + b) for b in ('UpperLeg', 'LowerLeg') for a in ('Left', 'Right')]
        for p in parts:
            w = np.zeros((len(p.v), 4)) if p.over else p.W[:, ix]
            leg = smooth(.05, .5, w.sum(1)) * smooth(.06, .14, p.v[:, 1]) if self.cfg.get('long') else .35 * smooth(.05, .5, w[:, :2].sum(1))
            p.push = np.minimum(leg + p.push, 1)
        body.push = np.concatenate([p.push for p in parts])
        self.write(f'{out}/{self.name}.glb', body, hair, face)
        json.dump(dict(name=self.name, shine=gloss or hair_cols['shine'], springs=rig.springs), open(f'{out}/{self.name}.json', 'w'), indent=0)
        tri = [len(body.f), len(hair.f) if hair is not None else 0, len(face['f'])]
        print(f'{self.name}: tris body/hair/face {tri} = {sum(tri)}, bones {len(rig.names)}, atlas scale {k:.2f}, {time.time() - self.t0:.1f}s')

    def grow_down(self, body, hair, face, big, legs):
        """a child: the head larger by big, the legs shorter by legs"""
        rig = self.rig
        c, hy = np.array(rig.head[rig.id('Head')], float), rig.head[rig.id('Hips')][1]
        on = np.zeros(len(rig.names), bool)
        for i, p in enumerate(rig.parent):
            on[i] = i == rig.id('Head') or (p >= 0 and on[p])

        def warp(v, k):
            v = np.array(v, float)
            v = v + (v - c) * (big - 1) * k[:, None]
            v[:, 1] = np.where(v[:, 1] < hy, v[:, 1] * legs, v[:, 1] - (1 - legs) * hy)
            return v
        # shorter arms too
        an = np.zeros(len(rig.names), bool)
        for i, p in enumerate(rig.parent):
            an[i] = rig.names[i] in ('LeftUpperArm', 'RightUpperArm') or (p >= 0 and an[p])
        sx = abs(rig.head[rig.id('LeftUpperArm')][0])

        def arms(v, k):
            v = np.array(v, float)
            v[:, 0] -= np.sign(v[:, 0]) * np.maximum(np.abs(v[:, 0]) - sx, 0) * .10 * k
            return v
        body.v = arms(body.v, np.clip(rig.pad(body.W)[:, an].sum(1), 0, 1))
        rig.head = list(arms(np.array(rig.head), an.astype(float)))
        part = lambda W: np.clip(rig.pad(W)[:, on].sum(1), 0, 1)
        body.v = warp(body.v, part(body.W))
        if hair is not None:
            hair.v = warp(hair.v, part(hair.W))
        face['v'] = warp(face['v'], part(face['W']))
        face['morph'] = {k: np.asarray(d) * big for k, d in face['morph'].items()}
        rig.head = list(warp(np.array(rig.head), on.astype(float)))

    def write(self, path, body, hair, face):
        rig = self.rig
        if self.cfg.get('child'):
            self.grow_down(body, hair, face, *self.cfg['child'])
        w = Writer()
        idx = {}
        for i, (n, p, h) in enumerate(zip(rig.names, rig.parent, rig.head)):
            t = h - (rig.head[p] if p >= 0 else 0)
            idx[i] = w.node(name=n, translation=[float(x) for x in t])
        for i, p in enumerate(rig.parent):
            if p >= 0:
                w.j['nodes'][idx[p]].setdefault('children', []).append(idx[i])
        ib = np.tile(np.eye(4, dtype=np.float32), (len(rig.names), 1, 1))
        ib[:, 3, :3] = -np.array(rig.head)   # column-major storage
        w.j['skins'].append(dict(joints=[idx[i] for i in range(len(rig.names))], skeleton=idx[0],
                                 inverseBindMatrices=w.acc(ib.reshape(-1, 16), np.float32)))

        def jw(W):
            o = np.argsort(-W, 1)[:, :4]
            ww = np.take_along_axis(W, o, 1)
            ww = np.where(ww < .01, 0, ww)
            return o, ww / np.maximum(ww.sum(1, keepdims=True), 1e-9)
        nodes = []

        def put(name, d, morphs=None):
            jo, we = jw(d['W'])
            m = dict(v=d['v'], n=d['n'], uv=d['uv'], uv2=d.get('uv2'), f=d['f'], c=d['c'], j=jo, w=we)
            if morphs:
                m['morphs'] = {k: (dv, np.zeros_like(dv)) for k, dv in morphs.items()}
            me = w.mesh(name, [w.primitive(m, w.material(name))], morphs.keys() if morphs else None)
            nodes.append(w.node(name=name, mesh=me, skin=0))
        col = lambda m: np.stack([m.ao, np.clip(m.outline, 0, 1), m.push if m.push is not None else np.zeros(len(m.v)), m.outline > -.5], 1)
        put('Body', dict(v=body.v, n=body.n, uv=body.uv, f=body.f, W=body.W, c=col(body)))
        if hair is not None:
            put('Hair', dict(v=hair.v, n=hair.n, uv=hair.st, uv2=hair.uv2, f=hair.f, W=hair.W, c=col(hair)))
        put('Face', face, face['morph'])
        root = w.node(name=self.name, children=[idx[0]] + nodes)
        w.j['scenes'][0]['nodes'] = [root]
        w.save(path)
