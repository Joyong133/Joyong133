"""Minimal GLB reader / writer working on numpy arrays."""
import json
import struct
import numpy as np

_CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
_NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


class Glb:
    def __init__(self, path):
        b = open(path, 'rb').read()
        n = struct.unpack('<I', b[12:16])[0]
        self.j = json.loads(b[20:20 + n])
        self.bin = b[20 + n + 8:]

    def acc(self, i):
        a = self.j['accessors'][i]
        dt, nc = np.dtype(_CT[a['componentType']]), _NC[a['type']]
        cnt = a['count']
        if 'bufferView' in a:
            bv = self.j['bufferViews'][a['bufferView']]
            off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
            st = bv.get('byteStride') or dt.itemsize * nc
            if st == dt.itemsize * nc:
                out = np.frombuffer(self.bin, dt, cnt * nc, off).reshape(cnt, nc).copy()
            else:
                raw = np.frombuffer(self.bin, np.uint8, st * (cnt - 1) + dt.itemsize * nc, off)
                idx = (np.arange(cnt)[:, None] * st + np.arange(dt.itemsize * nc)[None]).ravel()
                out = raw[idx].tobytes()
                out = np.frombuffer(out, dt).reshape(cnt, nc).copy()
        else:
            out = np.zeros((cnt, nc), dt)
        if 'sparse' in a:
            s = a['sparse']
            ib, vb = s['indices'], s['values']
            bv = self.j['bufferViews'][ib['bufferView']]
            ii = np.frombuffer(self.bin, _CT[ib['componentType']], s['count'], bv.get('byteOffset', 0) + ib.get('byteOffset', 0))
            bv = self.j['bufferViews'][vb['bufferView']]
            vv = np.frombuffer(self.bin, dt, s['count'] * nc, bv.get('byteOffset', 0) + vb.get('byteOffset', 0)).reshape(-1, nc)
            out[ii] = vv
        if a.get('normalized'):
            out = out.astype(np.float32) / np.iinfo(dt).max
        return out[:, 0] if nc == 1 else out


class Writer:
    def __init__(self):
        self.bin = bytearray()
        self.j = dict(asset=dict(version='2.0', generator='haneulyeon chargen'), scene=0, scenes=[dict(nodes=[])],
                      nodes=[], meshes=[], accessors=[], bufferViews=[], buffers=[], skins=[], materials=[], animations=[])

    def acc(self, arr, ct=None, typ=None, minmax=False, target=None, normalized=False):
        arr = np.asarray(arr)
        if ct:
            arr = arr.astype(ct)
        while len(self.bin) % 4:
            self.bin += b'\0'
        off = len(self.bin)
        self.bin += arr.tobytes()
        bv = dict(buffer=0, byteOffset=off, byteLength=arr.nbytes)
        if target:
            bv['target'] = target
        self.j['bufferViews'].append(bv)
        ctn = {v: k for k, v in _CT.items()}[arr.dtype.type]
        typ = typ or {1: 'SCALAR'}.get(arr.ndim) or {2: 'VEC2', 3: 'VEC3', 4: 'VEC4', 16: 'MAT4'}[arr.shape[1]]
        a = dict(bufferView=len(self.j['bufferViews']) - 1, componentType=ctn, count=len(arr), type=typ)
        if normalized:
            a['normalized'] = True
        if minmax:
            a['min'] = np.atleast_1d(arr.min(0)).astype(float).tolist()
            a['max'] = np.atleast_1d(arr.max(0)).astype(float).tolist()
        self.j['accessors'].append(a)
        return len(self.j['accessors']) - 1

    def material(self, name, **kw):
        self.j['materials'].append(dict(name=name, **kw))
        return len(self.j['materials']) - 1

    def primitive(self, m, material):
        """m: dict(v,n,uv,f, optional c, uv2, t, j, w, morphs{name:(dv,dn)})"""
        at = dict(POSITION=self.acc(m['v'], np.float32, minmax=True, target=34962),
                  NORMAL=self.acc(m['n'], np.float32, target=34962))
        if m.get('uv') is not None:
            at['TEXCOORD_0'] = self.acc(m['uv'], np.float32, target=34962)
        if m.get('uv2') is not None:
            at['TEXCOORD_1'] = self.acc(m['uv2'], np.float32, target=34962)
        if m.get('c') is not None:
            at['COLOR_0'] = self.acc(np.clip(m['c'] * 255 + .5, 0, 255), np.uint8, target=34962, normalized=True)
        if m.get('j') is not None:
            at['JOINTS_0'] = self.acc(m['j'], np.uint16, target=34962)
            at['WEIGHTS_0'] = self.acc(m['w'], np.float32, target=34962)
        p = dict(attributes=at, indices=self.acc(np.asarray(m['f']).ravel(), np.uint32, target=34963), material=material, mode=4)
        if m.get('morphs'):
            p['targets'] = [dict(POSITION=self.acc(dv, np.float32, minmax=True), NORMAL=self.acc(dn, np.float32)) for dv, dn in m['morphs'].values()]
        return p

    def mesh(self, name, prims, morph_names=None):
        me = dict(name=name, primitives=prims)
        if morph_names:
            me['weights'] = [0.0] * len(morph_names)
            me['extras'] = dict(targetNames=list(morph_names))
        self.j['meshes'].append(me)
        return len(self.j['meshes']) - 1

    def node(self, **kw):
        self.j['nodes'].append(kw)
        return len(self.j['nodes']) - 1

    def save(self, path):
        for k in ('skins', 'materials', 'animations', 'meshes'):
            if not self.j[k]:
                del self.j[k]
        while len(self.bin) % 4:
            self.bin += b'\0'
        self.j['buffers'] = [dict(byteLength=len(self.bin))]
        js = json.dumps(self.j, separators=(',', ':'), ensure_ascii=False).encode()
        js += b' ' * (-len(js) % 4)
        with open(path, 'wb') as f:
            f.write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(js) + 8 + len(self.bin)))
            f.write(struct.pack('<I4s', len(js), b'JSON') + js)
            f.write(struct.pack('<I4s', len(self.bin), b'BIN\0') + bytes(self.bin))
