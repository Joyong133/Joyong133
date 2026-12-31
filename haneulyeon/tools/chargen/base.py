"""Loads the CC0 VRoid 'HairSample' body (topology + skeleton + expression morphs) into plain numpy."""
import json
import os
import numpy as np
from glbio import Glb

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get('CHARBASE', os.path.join(HERE, 'base'))

_side = {'L': 'Left', 'R': 'Right'}
BONES = {'J_Bip_C_Hips': 'Hips', 'J_Bip_C_Spine': 'Spine', 'J_Bip_C_Chest': 'Chest', 'J_Bip_C_UpperChest': 'UpperChest',
         'J_Bip_C_Neck': 'Neck', 'J_Bip_C_Head': 'Head'}
for s, S in _side.items():
    BONES.update({f'J_Bip_{s}_Shoulder': S + 'Shoulder', f'J_Bip_{s}_UpperArm': S + 'UpperArm', f'J_Bip_{s}_LowerArm': S + 'LowerArm',
                  f'J_Bip_{s}_Hand': S + 'Hand', f'J_Bip_{s}_UpperLeg': S + 'UpperLeg', f'J_Bip_{s}_LowerLeg': S + 'LowerLeg',
                  f'J_Bip_{s}_Foot': S + 'Foot', f'J_Bip_{s}_ToeBase': S + 'Toes'})
    for f in ('Index', 'Middle', 'Ring', 'Little'):
        for i, seg in enumerate(('Proximal', 'Intermediate', 'Distal'), 1):
            BONES[f'J_Bip_{s}_{f}{i}'] = f'{S}{f}{seg}'
    for i, seg in enumerate(('Metacarpal', 'Proximal', 'Distal'), 1):
        BONES[f'J_Bip_{s}_Thumb{i}'] = f'{S}Thumb{seg}'

MORPHS = {'a': 'MTH_A', 'i': 'MTH_I', 'u': 'MTH_U', 'e': 'MTH_E', 'o': 'MTH_O', 'blink': 'EYE_Close', 'joy': 'ALL_Joy', 'fun': 'ALL_Fun',
          'angry': 'ALL_Angry', 'sorrow': 'ALL_Sorrow', 'surprised': 'ALL_Surprised', 'smile': 'MTH_Fun', 'eyejoy': 'EYE_Joy'}


class Base:
    pass


def _flat(b):
    d = dict(bones=np.array(b.bones), parent=np.array(b.parent), head=b.head)
    for g in ('face', 'body'):
        for k, p in getattr(b, g).items():
            for a, v in p.items():
                if a == 'morph':
                    for m, dv in v.items():
                        d[f'{g}/{k}/morph.{m}'] = dv.astype(np.float32)
                elif a == 'W':
                    d[f'{g}/{k}/W'] = v.astype(np.float32)
                else:
                    d[f'{g}/{k}/{a}'] = v.astype(np.int32 if a == 'f' else np.float32)
    return d


def load(sex):
    """prefers the slim numpy copy; falls back to the original VRM"""
    p = os.path.join(SRC, f'body_{sex}.npz')
    if not os.path.exists(p):
        return load_vrm(sex)
    z = np.load(p)
    b = Base()
    b.sex, b.bones, b.parent, b.head = sex, [str(x) for x in z['bones']], [int(x) for x in z['parent']], z['head'].astype(float)
    b.idx = {n: i for i, n in enumerate(b.bones)}
    b.face, b.body = {}, {}
    for key in z.files:
        if '/' not in key:
            continue
        g, k, a = key.split('/')
        q = getattr(b, g).setdefault(k, {})
        v = z[key]
        if a.startswith('morph.'):
            q.setdefault('morph', {})[a[6:]] = v.astype(float)
        else:
            q[a] = v.astype(int if a == 'f' else float)
    for q in b.face.values():
        q.setdefault('morph', {})
    return b


def load_vrm(sex):
    g = Glb(os.path.join(SRC, f'HairSample_{sex}.vrm'))
    j = g.j
    nodes = j['nodes']
    par = {c: i for i, n in enumerate(nodes) for c in n.get('children', [])}

    def gpos(i):
        p = np.zeros(3)
        while i is not None:
            p += np.array(nodes[i].get('translation', [0, 0, 0]), float)
            i = par.get(i)
        return p

    b = Base()
    b.sex = sex
    b.bones, b.parent, b.head = [], [], []
    n2b = {}
    order = []

    def walk(i):
        nm = nodes[i].get('name')
        if nm in BONES:
            order.append(i)
        for c in nodes[i].get('children', []):
            walk(c)
    for r in j['scenes'][0]['nodes']:
        walk(r)
    for i in order:
        p = par.get(i)
        while p is not None and p not in n2b:
            p = par.get(p)
        n2b[i] = len(b.bones)
        b.bones.append(BONES[nodes[i]['name']])
        b.parent.append(n2b[p] if p is not None else -1)
        b.head.append(gpos(i))
    b.head = np.array(b.head)
    b.idx = {n: i for i, n in enumerate(b.bones)}

    def nearest_kept(i):
        while i is not None and i not in n2b:
            i = par.get(i)
        return n2b.get(i, 0)

    def readmesh(mname):
        ni = next(i for i, n in enumerate(nodes) if 'mesh' in n and j['meshes'][n['mesh']]['name'] == mname)
        me = j['meshes'][nodes[ni]['mesh']]
        sk = j['skins'][nodes[ni]['skin']]['joints'] if 'skin' in nodes[ni] else None
        jm = np.array([nearest_kept(k) for k in sk]) if sk else None
        cache, parts = {}, {}
        for p in me['primitives']:
            at = p['attributes']
            key = at['POSITION']
            if key not in cache:
                v = g.acc(key).astype(float)
                d = dict(v=v, n=g.acc(at['NORMAL']).astype(float), uv=g.acc(at['TEXCOORD_0']).astype(float))
                W = np.zeros((len(v), len(b.bones)))
                jo, we = g.acc(at['JOINTS_0']).astype(int), g.acc(at['WEIGHTS_0']).astype(float)
                for k in range(4):
                    np.add.at(W, (np.arange(len(v)), jm[jo[:, k]]), we[:, k])
                d['W'] = W / np.maximum(W.sum(1, keepdims=True), 1e-9)
                if p.get('targets'):
                    ex = p.get('extras') or me.get('extras')
                    names = ex['targetNames']
                    d['morph'] = {}
                    for k, suf in MORPHS.items():
                        ti = next((i for i, n in enumerate(names) if n.endswith('Fcl_' + suf)), None)
                        if ti is not None:
                            d['morph'][k] = g.acc(p['targets'][ti]['POSITION']).astype(float)
                cache[key] = d
            d = cache[key]
            f = g.acc(p['indices']).astype(int).reshape(-1, 3)
            used, inv = np.unique(f, return_inverse=True)
            part = {k: (d[k][used] if k != 'morph' else {m: a[used] for m, a in d['morph'].items()}) for k in d}
            part['f'] = inv.reshape(-1, 3)
            name = j['materials'][p['material']]['name']
            for cut in ('F00_', 'M00_'):
                if name.startswith(cut):
                    name = name[4:]
            name = '_'.join(w for w in name.split('_') if not w.isdigit() and w not in ('Instance',))
            name = name.replace('(Instance)', '').strip()
            k, base_name = 2, name
            while name in parts:
                name = f'{base_name}{k}'
                k += 1
            parts[name] = part
        return parts

    b.face = readmesh('Face.baked')
    b.body = readmesh('Body.baked')
    return b


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'slim':     # one-off: VRM -> npz
        for s in ('Female', 'Male'):
            np.savez_compressed(os.path.join(SRC, f'body_{s}.npz'), **_flat(load_vrm(s)))
        sys.exit()
    for s in ('Female', 'Male'):
        b = load(s)
        print(s, len(b.bones), {k: (len(p['v']), len(p['f']), len(p.get('morph', {}))) for k, p in {**b.face, **b.body}.items()})
        for n in ('Hips', 'Spine', 'Chest', 'UpperChest', 'Neck', 'Head', 'LeftUpperArm', 'LeftLowerArm', 'LeftHand', 'LeftUpperLeg', 'LeftLowerLeg', 'LeftFoot', 'LeftToes'):
            print('  ', n, b.head[b.idx[n]].round(3))
