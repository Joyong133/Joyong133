"""Raw arrays plus an index, read by dev/bake_world.gd"""
import json
import numpy as np


class Pack:
    """raw arrays plus an index, read by dev/bake_world.gd"""
    def __init__(self, work):
        self.b, self.m, self.o, self.work = [], [], 0, work

    def arr(self, a, t):
        a = np.ascontiguousarray(np.asarray(a, t))
        o = self.o
        self.b.append(a.tobytes())
        self.o += a.nbytes
        return [o, a.nbytes]

    def mesh(self, name, d, **kw):
        if len(d['f']) == 0:
            return
        self.m.append(dict(name=name, v=self.arr(d['v'], 'f4'), n=self.arr(d['n'], 'f4'), uv=self.arr(d['uv'], 'f4'), uv2=self.arr(d['uv2'], 'f4'), c=self.arr(d['c'], 'f4'), f=self.arr(d['f'][:, ::-1], 'i4'), nv=len(d['v']), nf=len(d['f']), **kw))

    def save(self, name):
        open(f'{self.work}/{name}.bin', 'wb').write(b''.join(self.b))
        json.dump(self.m, open(f'{self.work}/{name}.json', 'w'))
