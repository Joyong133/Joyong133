#!/usr/bin/env python3
"""Poly Haven's glTF files reference opaque JPGs for cut-out materials; fetch the separate alpha maps and
write <diffuse>_rgba.png next to them. usage: fetch_alpha.py CACHE_DIR"""
import sys, os, json, glob, io, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
UA = {'User-Agent': 'quest-home-scene-builder/1.0'}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()
def urls(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'url' and isinstance(v, str): yield v
            else: yield from urls(v)
def one(f):
    asset = os.path.basename(f)[:-5]; g = json.load(open(f)); need = []
    for m in g.get('materials', []):
        t = m.get('pbrMetallicRoughness', {}).get('baseColorTexture')
        if m.get('alphaMode', 'OPAQUE') != 'OPAQUE' and t:
            u = g['images'][g['textures'][t['index']]['source']]['uri']
            if u.endswith('.jpg'): need.append(u)
    if not need: return
    api = json.loads(get('https://api.polyhaven.com/files/' + asset)); al = {os.path.basename(u): u for u in urls(api)}
    for u in need:
        out = os.path.join(os.path.dirname(f), u[:-4] + '_rgba.png')
        if os.path.exists(out): continue
        b = os.path.basename(u); c = [al[n] for s in ('alpha', 'opacity', 'mask') for n in [b.replace('_diff_', f'_{s}_').replace('.jpg', '.png')] if n in al]
        if not c: print('no alpha', asset, b); continue
        a = Image.open(io.BytesIO(get(c[0]))); a = a.convert('L') if a.mode != 'I;16' else a.point(lambda v: v / 256).convert('L')
        d = Image.open(os.path.join(os.path.dirname(f), u)).convert('RGB'); d.putalpha(a.resize(d.size)); d.save(out); print('ok', b, a.getextrema())
with ThreadPoolExecutor(8) as p: list(p.map(one, sorted(glob.glob(sys.argv[1] + '/models/*/*.gltf'))))
