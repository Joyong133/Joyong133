#!/usr/bin/env python3
"""Turns multi-million-triangle Poly Haven trees into (a) impostor images and (b) light card trees.
usage: trees.py CACHE OUT_DIR imp|card NAME..."""
import json, os, sys, math, time
import numpy as np
CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
# name: asset, node prefix, foliage material hint
TREES = {'fir_b': ('fir_tree_01', 'fir_tree_01_b', 'twig'), 'fir_c': ('fir_tree_01', 'fir_tree_01_c', 'twig'), 'sap_a': ('fir_sapling_medium', 'fir_sapling_medium_a', 'twigs'), 'sap_b': ('fir_sapling_medium', 'fir_sapling_medium_b', 'twigs'),
         'pine_b': ('pine_tree_01', 'pine_tree_01_b', 'twig'), 'pine_c': ('pine_tree_01', 'pine_tree_01_c', 'twig'), 'jac': ('jacaranda_tree', 'jacaranda', 'leaves'), 'small': ('tree_small_02', 'tree_small', 'leaves'), 'isl1': ('island_tree_01', 'island', 'leaves'), 'isl2': ('island_tree_02', 'island', 'leaves')}
LAYERS = ['fir_b', 'fir_c', 'sap_a', 'sap_b', 'pine_b', 'pine_c', 'jac', 'small', 'isl1', 'isl2']

def load(cache, asset, node):
    """one glTF node as numpy, z up: [(material, base image, pos, nrm, uv (v up), tris)]"""
    d = f'{cache}/models/{asset}/'; g = json.load(open(d + asset + '.gltf')); bufs = {}
    def acc(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; b = v['buffer']
        if b not in bufs: bufs[b] = np.memmap(d + g['buffers'][b]['uri'], np.uint8, 'r')
        n = NC[a['type']]; dt = np.dtype(CT[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride') or dt.itemsize * n
        r = np.ascontiguousarray(np.lib.stride_tricks.as_strided(bufs[b][o:], (a['count'], st), (st, 1))[:, :dt.itemsize * n]).view(dt).reshape(a['count'], n)
        return r.astype(np.float32) / np.iinfo(dt).max if a.get('normalized') else r
    out = []
    for nd in g['nodes']:
        if nd.get('name', '').startswith(node) and 'mesh' in nd:
            for p in g['meshes'][nd['mesh']]['primitives']:
                A = p['attributes']; m = g['materials'][p['material']]; t = m['pbrMetallicRoughness'].get('baseColorTexture', {}); P = acc(A['POSITION']).astype(np.float32); N = acc(A['NORMAL']).astype(np.float32)
                x = t.get('extensions', {}).get('KHR_texture_transform', {}); k = 'TEXCOORD_%d' % x.get('texCoord', t.get('texCoord', 0))
                uv = acc(A[k]).astype(np.float32) if k in A else np.zeros((len(P), 2), np.float32)
                uv = uv * np.array(x.get('scale', (1, 1)), np.float32); c, s = math.cos(x.get('rotation', 0)), math.sin(x.get('rotation', 0)); uv = np.stack([uv[:, 0] * c + uv[:, 1] * s, -uv[:, 0] * s + uv[:, 1] * c], 1) + np.array(x.get('offset', (0, 0)), np.float32); uv[:, 1] = 1 - uv[:, 1]
                img = d + g['images'][g['textures'][t['index']]['source']]['uri'] if t else None
                if img and os.path.exists(img[:-4] + '_rgba.png') and m.get('alphaMode', 'OPAQUE') != 'OPAQUE': img = img[:-4] + '_rgba.png'
                z = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1)
                out.append((m['name'], img, z(P), z(N), uv, acc(p['indices']).ravel().astype(np.int64).reshape(-1, 3)))
            break
    return out

def impostor(cache, out, name, W=512, H=1024):
    import bpy
    parts = load(cache, *TREES[name][:2]); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    lo = np.min([p[2].min(0) for p in parts], 0); hi = np.max([p[2].max(0) for p in parts], 0); base = lo[2]
    for m, img, P, N, uv, ix in parts:
        me = bpy.data.meshes.new(m); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel()); me.loops.add(ix.size); me.loops.foreach_set('vertex_index', ix.ravel().astype(np.int32))
        me.polygons.add(len(ix)); me.polygons.foreach_set('loop_start', np.arange(0, ix.size, 3, dtype=np.int32)); u = me.uv_layers.new(name='UVMap'); u.uv.foreach_set('vector', uv[ix.ravel()].ravel()); me.update()
        me.normals_split_custom_set_from_vertices(N.astype(np.float32)) if len(ix) < 6e5 else None
        mt = bpy.data.materials.new(m); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if img.endswith('_rgba.png'): nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
        me.materials.append(mt); o = bpy.data.objects.new(m, me); sc.collection.objects.link(o)
    r = max(abs(lo[0]), abs(hi[0])) * 1.01; h = (hi[2] - base) * 1.01
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(2 * r, h); cam.location = (0, lo[1] - 5, base + h / 2); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.clip_end = 200
    R = sc.render; S = 1024; R.resolution_x = R.resolution_y = S; R.film_transparent = True; R.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.cycles.transparent_max_bounces = 64; sc.cycles.max_bounces = 1; sc.cycles.use_adaptive_sampling = False
    R.threads_mode = 'FIXED'; R.threads = int(os.environ.get('THREADS', '2'))
    sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = h * .10; vl = sc.view_layers[0]; vl.use_pass_diffuse_color = vl.use_pass_normal = vl.use_pass_ambient_occlusion = True
    ng = bpy.data.node_groups.new('g', 'CompositorNodeTree'); sc.compositing_node_group = ng; rl = ng.nodes.new('CompositorNodeRLayers'); f = f'{out}/imp_{name}'
    R.image_settings.media_type = 'MULTI_LAYER_IMAGE'; R.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; R.image_settings.color_depth = '32'; R.use_compositing = False; R.filepath = f + '.exr'
    t0 = time.time(); bpy.ops.render.render(write_still=True); print(name, 'render', round(time.time() - t0, 1), 's  size', 2 * r, h, flush=True)
    import subprocess
    np.savez(f + '_dim.npz', w=2 * r, h=h, scale=cam.data.ortho_scale)

def cards(cache, out, name, keep=3600, seed=1):
    """foliage pieces -> one textured quad each; a random subset is enlarged so total leaf area is preserved"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    asset, node, hint = TREES[name]; parts = load(cache, asset, node); rng = np.random.default_rng(seed)
    m, img, P, N, uv, ix = [p for p in parts if hint in p[0]][0]
    _, w = np.unique(np.round(P * 4000).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); I = w[ix]
    nc, lab = connected_components(coo_matrix((np.ones(len(I) * 2), (np.r_[I[:, 0], I[:, 1]], np.r_[I[:, 1], I[:, 2]])), (w.max() + 1,) * 2), False)
    cl = lab[I[:, 0]]; v = P[ix]; ar = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1) / 2; ca = np.bincount(cl, ar, nc)
    from PIL import Image
    al = np.array(Image.open(img))[..., 3] / 255.; hh, ww = al.shape; uc = uv[ix].mean(1); a = al[np.clip(((1 - uc[:, 1] % 1) * hh).astype(int), 0, hh - 1), np.clip((uc[:, 0] % 1 * ww).astype(int), 0, ww - 1)]
    if hint != 'leaves':     # conifers: whole sprigs from the texture, one card for many tiny pieces
        from scipy import ndimage
        g = al > .4; g[:, :int(ww * .16)] = 0; L, k_ = ndimage.label(ndimage.binary_dilation(g, iterations=4)); isl = []
        for sl in ndimage.find_objects(L):
            hy, hx = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start; f = al[sl].mean()
            if hy > hh * .12 and hx > ww * .10 and .12 < f < .8 and hy * hx < hh * ww * .2 and sl[0].stop < hh * .86: isl.append((sl[1].start / ww, 1 - sl[0].stop / hh, sl[1].stop / ww, 1 - sl[0].start / hh, hx / hy))
        print(name, 'sprigs', [tuple(np.round(i, 2)) for i in isl]); cc = np.stack([np.bincount(cl, ar * P[ix].mean(1)[:, i], nc) for i in range(3)], 1) / np.maximum(ca, 1e-12)[:, None]
        top = P[:, 2].max(); pick = rng.choice(nc, keep, replace=False, p=ca / ca.sum()); pos, tex = [], []
        for c in pick:
            p = cc[c]; i = isl[rng.integers(len(isl))]; d = np.array([p[0], p[1], 0.]); d /= np.linalg.norm(d) + 1e-6; d = d + rng.normal(0, .45, 3) + np.array([0, 0, .18 + .9 * (p[2] / top) ** 6]); d /= np.linalg.norm(d)
            u = np.cross(d, np.array([0, 0, 1.]) + rng.normal(0, .5, 3)); u /= np.linalg.norm(u) + 1e-6; H_ = .62 * rng.uniform(.7, 1.25) * (1 - .45 * p[2] / top) * (top / 8.7) ** .5; W_ = H_ * i[4]; a = p - d * H_ * .45
            pos.append([a - u * W_ / 2, a + u * W_ / 2, a + u * W_ / 2 + d * H_, a - u * W_ / 2 + d * H_]); tex.append([[i[0], i[1]], [i[2], i[1]], [i[2], i[3]], [i[0], i[3]]])
        bark = [p for p in parts if hint not in p[0] and 'dead' not in p[0]]
        np.savez(f'{out}/card_{name}.npz', pos=np.array(pos), uv=np.array(tex), img=img, center=P.mean(0), **{f'b{i}_{k}': x for i, b in enumerate(bark) for k, x in zip(('img', 'P', 'N', 'uv', 'ix'), (b[1], *b[2:]))}); return
    order = np.argsort(cl, kind='stable'); st = np.searchsorted(cl[order], np.arange(nc + 1))
    pick = rng.choice(nc, min(nc, keep * 14), replace=False, p=ca / ca.sum()) if hint == 'leaves' else rng.permutation(nc); Q = []
    for c in pick:
        f = order[st[c]:st[c + 1]]; vi = np.unique(ix[f]); p, t = P[vi], uv[vi]
        if len(vi) < 3 or np.ptp(t[:, 0]) * ww < 12 or np.ptp(t[:, 1]) * hh < 12: continue        # stems
        y0, y1 = sorted((int((1 - t[:, 1].min()) * hh), int((1 - t[:, 1].max()) * hh))); x0, x1 = int(t[:, 0].min() * ww), int(t[:, 0].max() * ww); sub = al[np.ix_(np.arange(y0, y1 + 1, 4) % hh, np.arange(x0, x1 + 1, 4) % ww)]
        if not .06 < sub.mean() < .86: continue        # solid strips are twigs, not needles
        X = np.c_[np.ones(len(vi)), t]; M, res, rk, _ = np.linalg.lstsq(X, p, rcond=None)
        if rk < 3: continue
        l, u = t.min(0), t.max(0); q = np.array([[1, l[0], l[1]], [1, u[0], l[1]], [1, u[0], u[1]], [1, l[0], u[1]]]) @ M; Q.append((q, np.array([[l[0], l[1]], [u[0], l[1]], [u[0], u[1]], [l[0], u[1]]]), p, ca[c]))
        if len(Q) >= keep: break
    tot = ca.sum(); s = min(math.sqrt(tot / sum(q[3] for q in Q)) * .92, 6.)
    pos, tex = [], []; mid = np.median(P[:, :2], 0)
    for q, t, p, _ in Q:
        k = np.argmin(np.linalg.norm(p[:, :2] - mid, axis=1) + p[:, 2] * .3); pv = p[k]; pos.append(pv + (q - pv) * s); tex.append(t)
    pos = np.array(pos); bark = [p for p in parts if hint not in p[0] and 'dead' not in p[0]]
    print(name, 'pieces', nc, 'kept', len(Q), 'scale %.2f' % s, 'bark', [(b[0], len(b[5])) for b in bark], 'h', P[:, 2].max(), flush=True)
    np.savez(f'{out}/card_{name}.npz', pos=pos, uv=np.array(tex), img=img, center=P.mean(0), **{f'b{i}_{k}': x for i, b in enumerate(bark) for k, x in zip(('img', 'P', 'N', 'uv', 'ix'), (b[1], *b[2:]))})
if __name__ == '__main__':
    for n in sys.argv[4:]: (impostor if sys.argv[3] == 'imp' else cards)(sys.argv[1], sys.argv[2], n)
