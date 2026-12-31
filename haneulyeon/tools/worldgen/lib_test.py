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
    keep &= s['l'] < 100
    sc = Scene(np.vstack([s['v'][keep], np.array([(-60, 0, -60), (60, 0, 60), (60, 0, -60), (-60, 0, -60), (-60, 0, 60), (60, 0, 60)], float)]))
    vis, ao = light(s['v'], s['n'], sc)
    leafy = s['w'] > .05
    vis, ao = np.where(leafy, .18 + .82 * vis, vis), np.where(leafy, .42 + .58 * ao, ao)
    k = s['l'] >= 100
    out[n] = finish({a: b[~k] for a, b in s.items()}, vis[~k], ao[~k])
    m = 0
    if k.any():
        c = finish({a: b[k] for a, b in s.items()}, vis[k], ao[k])
        c['uv2'] = c['uv2'] - [100, 0]
        out[n + '_c'] = c
        m = len(c['f'])
    print(n, 'tris', len(out[n]['f']), '+ cards', m, round(time.time() - t, 1), 's')
save(sys.argv[1], out)
