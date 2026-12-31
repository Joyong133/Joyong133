"""dev: python lib_test.py <out.glb> name=expr ...   bakes single items for a look in the engine"""
import sys, time
import arch, flora
from kit import *
from export import *
env = {**{k: getattr(arch, k) for k in dir(arch)}, **{k: getattr(flora, k) for k in dir(flora)}}
out = {}
for a in sys.argv[2:]:
    n, e = a.split('=', 1)
    t = time.time()
    K = eval(e, env)
    s = K.soup()
    keep = s['c'][:, 0] >= 0
    sc = Scene(np.vstack([s['v'][keep], np.array([(-60, 0, -60), (60, 0, 60), (60, 0, -60), (-60, 0, -60), (-60, 0, 60), (60, 0, 60)], float)]))
    vis, ao = light(s['v'], s['n'], sc)
    out[n] = finish(s, vis, ao)
    print(n, 'tris', len(out[n]['f']), 'verts', len(out[n]['v']), round(time.time() - t, 1), 's')
save(sys.argv[1], out)
