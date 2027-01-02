"""dev: python lib_test.py <out.glb> name=expr ...   bakes single items for a look in the engine"""
import sys, time
import glob, importlib, os
here = os.path.dirname(os.path.abspath(__file__))
sys.path += glob.glob(here + '/lands/*/')
import arch, flora, grove, winter
from kit import *
import extra, harbour, lair, props_north
from export import *
own = [importlib.import_module(os.path.basename(q)[:-3]) for q in glob.glob(here + '/lands/*/*_kit.py')]
env = {**{k: getattr(props_north, k) for k in dir(props_north)}, **{k: getattr(m, k) for m in own + [grove, winter] for k in dir(m)}, **{k: getattr(harbour, k) for k in dir(harbour)}, **{k: getattr(extra, k) for k in dir(extra)}, **{k: getattr(arch, k) for k in dir(arch)}, **{k: getattr(flora, k) for k in dir(flora)}}
env['PN'] = props_north.ITEMS
env['LR'] = lair
env['L'] = lambda K, y: (lambda o: (o.merge(K, T(0, y, 0)), o)[1])(Kit())          # L(piece,height): hang it in the air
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
    vis, ao = flora.soften(s, vis, ao)
    vis, ao = np.where(leafy, .12 + .98 * vis, vis), np.where(leafy, .46 + .54 * ao, ao)
    k = s['l'] >= 100
    out[n] = finish({a: b[~k] for a, b in s.items()}, vis[~k], ao[~k])
    m = 0
    if k.any():
        c = finish_cards({a: b[k] for a, b in s.items()}, vis[k], ao[k])
        out[n + '_c'] = c
        m = len(c['f'])
    print(n, 'tris', len(out[n]['f']), '+ cards', m, round(time.time() - t, 1), 's')
save(sys.argv[1], out)
