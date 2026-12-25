"""Scene container writer (.hsc) plus Blender helpers shared by all scene builders."""
import json, math, os, struct, sys
import numpy as np
from PIL import Image
import astc_encoder as ae

ALPHA, FOLIAGE, BLEND, TERRAIN, LEAF, NOLM, SCREEN, GLASS, NOSHADOW = 1, 2, 4, 8, 16, 32, 64, 128, 256
_ctx = {}

def astc(img, block, srgb):
    """img: HxWx4 uint8, top row first"""
    key = (block, srgb)
    if key not in _ctx:
        prof = ae.ASTCProfile.LDR_SRGB if srgb else ae.ASTCProfile.LDR
        _ctx[key] = ae.ASTCContext(ae.ASTCConfig(prof, block, block, 1, 60))
    h, w = img.shape[:2]
    im = ae.ASTCImage(ae.ASTCType.U8, w, h, 1, img.tobytes())
    return _ctx[key].compress(im, ae.ASTCSwizzle.from_str('RGBA'))

def to_lin(a): return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def to_srgb(a): return np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - .055)

def mip_chain(img, srgb, alpha_cut=None, maxl=99):
    """box-filter mips in linear light; optionally keeps alpha-test coverage constant"""
    f = img.astype(np.float32) / 255
    if srgb: f[..., :3] = to_lin(f[..., :3])
    out = [img]
    cov = (f[..., 3] > alpha_cut).mean() if alpha_cut else 0
    while max(f.shape[:2]) > 1 and len(out) < maxl:
        h, w = f.shape[:2]
        if h > 1: f = (f[0::2][:h // 2] + f[1::2][:h // 2]) / 2
        if w > 1: f = (f[:, 0::2][:, :w // 2] + f[:, 1::2][:, :w // 2]) / 2
        g = f.copy()
        if alpha_cut and cov > 0:
            t = np.quantile(g[..., 3], 1 - cov) if g[..., 3].size > 8 else alpha_cut
            if t > 1e-3: g[..., 3] = np.clip(g[..., 3] * min(alpha_cut / t, 4), 0, 1)
        if srgb: g[..., :3] = to_srgb(g[..., :3])
        out.append((np.clip(g, 0, 1) * 255 + .5).astype(np.uint8))
    return out

def load_rgba(path, size=None):
    im = Image.open(path).convert('RGBA')
    if size and im.size != (size, size): im = im.resize((size, size), Image.LANCZOS)
    return np.array(im)

def dilate_rgb(a, n=24):
    """bleed colour into transparent texels so mips do not darken leaf edges"""
    rgb, al = a[..., :3].astype(np.float32), (a[..., 3] > 40)
    if al.all() or not al.any(): return a
    from scipy import ndimage
    idx = ndimage.distance_transform_edt(~al, return_distances=False, return_indices=True)
    r = a.copy(); r[..., :3] = rgb[idx[0], idx[1]].astype(np.uint8)
    return r

class Hsc:
    def __init__(s):
        s.tex, s.texi, s.mats, s.mati, s.nodes, s.vtx, s.idx, s.inst = [], {}, [], {}, [], [], [], []
        s.nv = s.ni = s.nin = 0; s.white = None
    def texture(s, name, layers, srgb=True, block=6, cut=None, maxl=99):
        """layers: HxWx4 array or list of them"""
        if name in s.texi: return s.texi[name]
        if not isinstance(layers, list): layers = [layers]
        data = b''; mips = 0
        for l in layers:
            ch = mip_chain(l, srgb, cut, maxl); mips = len(ch)
            for m in ch:
                m = np.ascontiguousarray(m)
                data += m.tobytes() if block == 0 else astc(m, block, srgb)
        h, w = layers[0].shape[:2]
        s.tex.append(struct.pack('<48s7I', name.encode()[:47], block, w, h, mips, int(srgb), len(layers), len(data)) + data)
        s.texi[name] = len(s.tex) - 1
        return s.texi[name]
    def flat(s, name, rgba, srgb=False):
        return s.texture(name, np.full((4, 4, 4), rgba, np.uint8), srgb, 0)
    def material(s, name, base=-1, nrm=-1, arm=-1, extra=-1, color=(1, 1, 1, 1), rough=1., metal=0., emissive=0., nscale=1., flags=0):
        if name in s.mati: return s.mati[name]
        if base < 0: base = s.flat('_white', (255, 255, 255, 255), True)
        if nrm < 0: nrm = s.flat('_nrm', (128, 128, 255, 255))
        if arm < 0: arm = s.flat('_arm', (255, 255, 255, 255))
        s.mats.append(struct.pack('<32s4i4f4fI', name.encode()[:31], base, nrm, arm, extra, *color, rough, metal, emissive, nscale, flags))
        s.mati[name] = len(s.mats) - 1
        return s.mati[name]
    def mesh(s, pos, nrm, tan, uv, uv1, col, sway=None):
        """per-corner arrays (3*ntri rows), GL space. returns (firstIndex, count, baseVertex, lo, hi)"""
        n = len(pos)
        r = np.zeros(n, dtype=[('p', '<f4', 3), ('n', 'i1', 4), ('t', 'i1', 4), ('u', '<f4', 2), ('l', '<u2', 2), ('c', 'u1', 4)])
        r['p'] = np.round(pos, 5)
        r['n'][:, :3] = np.clip(np.round(nrm * 127), -127, 127)
        r['n'][:, 3] = 0 if sway is None else np.clip(np.round((sway * 2 - 1) * 127), -127, 127)
        r['t'][:, :3] = np.clip(np.round(tan[:, :3] * 127), -127, 127); r['t'][:, 3] = np.where(tan[:, 3] < 0, -127, 127)
        r['u'] = np.round(uv, 5); r['l'] = np.clip(np.round(uv1 * 65535), 0, 65535)
        r['c'] = np.clip(np.round(col * 255), 0, 255)
        b = r.view((np.void, r.itemsize)).ravel()
        _, first, inv = np.unique(b, return_index=True, return_inverse=True)
        inv = inv.ravel()
        # keep triangle order cache friendly: renumber by first use
        order = np.full(len(first), -1); used = {}
        fu = np.sort(np.unique(inv, return_index=True)[1]); remap = np.empty(len(first), np.uint32); remap[inv[fu]] = np.arange(len(fu))
        verts = r[fu]; ix = remap[inv].astype('<u4')
        res = (s.ni, len(ix), s.nv, pos.min(0), pos.max(0))
        s.vtx.append(verts.tobytes()); s.idx.append(ix.tobytes()); s.nv += len(verts); s.ni += len(ix)
        return res
    def node(s, name, mat, m=None, lo=None, hi=None, inst=None, xf=None):
        fi, ic, bv = (m[0], m[1], m[2]) if m else (0, 0, 0)
        lo = m[3] if lo is None else lo; hi = m[4] if hi is None else hi
        f0 = n = 0
        if inst is not None:
            inst = np.asarray(inst, '<f4').reshape(-1, 8); f0, n = s.nin, len(inst); s.inst.append(inst.tobytes()); s.nin += n
            R = float(max(np.abs(np.array(m[3])).max(), np.abs(np.array(m[4])).max()) * 1.5)
            lo = (inst[:, :3] - R * inst[:, 3:4]).min(0); hi = (inst[:, :3] + R * inst[:, 3:4]).max(0)
        xf = np.eye(4) if xf is None else xf
        s.nodes.append(struct.pack('<48si5I16f3f3f', name.encode()[:47], mat, fi, ic, bv, f0, n, *np.asarray(xf).T.ravel(), *map(float, lo), *map(float, hi)))
    def write(s, path):
        v = b''.join(s.vtx)
        with open(path, 'wb') as f:
            f.write(b'HSC1' + struct.pack('<6I', len(s.tex), len(s.mats), len(s.nodes), len(v), s.ni, s.nin))
            for part in (s.tex, s.mats, s.nodes): f.write(b''.join(part))
            f.write(v); f.write(b''.join(s.idx)); f.write(b''.join(s.inst))
        print(f'{path}: {os.path.getsize(path)/1e6:.1f} MB, {s.ni//3} tris, {len(s.nodes)} nodes, {len(s.tex)} tex')

# ---------------------------------------------------------------- Poly Haven sources
class Src:
    """material description independent of Blender"""
    def __init__(s, name, base=None, nrm=None, arm=None, color=(1, 1, 1, 1), rough=1., metal=0., emissive=0., nscale=1., flags=0, size=512, block=6, tile=1.0):
        s.__dict__.update(locals()); del s.__dict__['s']
    def add(s, h):
        b = n = a = -1
        cut = .45 if s.flags & (ALPHA | FOLIAGE) else None
        if s.base is not None:
            im = load_rgba(s.base, s.size) if isinstance(s.base, str) else s.base
            if cut: im = dilate_rgb(im)
            b = h.texture('b_' + s.name, im, True, s.block if not cut else 5, cut)
        if s.nrm is not None: n = h.texture('n_' + s.name, load_rgba(s.nrm, s.size) if isinstance(s.nrm, str) else s.nrm, False, s.block)
        if s.arm is not None: a = h.texture('a_' + s.name, s.arm if not isinstance(s.arm, str) else load_rgba(s.arm, max(s.size // 2, 4)), False, 8)
        return h.material(s.name, b, n, a, -1, s.color, s.rough, s.metal, s.emissive, s.nscale, s.flags)

def normalised(path, out, mean, sat=1., contrast=1.):
    """re-tint a photo texture so its average equals `mean` (linear rgb): lets one scan serve many colours"""
    if not os.path.exists(out):
        a = to_lin(np.array(Image.open(path).convert('RGB'), np.float32) / 255); g = a.mean(2, keepdims=True); a = g + (a - g) * sat
        a = a / a.mean((0, 1)); a = 1 + (a - 1) * contrast; a = np.clip(a * np.array(mean), 0, 1)
        os.makedirs(os.path.dirname(out), exist_ok=True); Image.fromarray((to_srgb(a) * 255 + .5).astype(np.uint8)).save(out)
    return out
def tex_src(cache, name, tid, tile, **k):
    d = f'{cache}/textures/{tid}/'
    mean = k.pop('mean', None); sat = k.pop('sat', 1.); con = k.pop('contrast', 1.)
    if mean:
        k.setdefault('size', 1024); tag = '%s_%s_%s' % (tid, '_'.join('%03d' % int(v * 255) for v in mean), int(sat * 100 + con))
        return Src(name, normalised(d + 'Diffuse.jpg', f'{cache}/tinted/{tag}.png', mean, sat, con), d + 'nor_gl.jpg', d + 'arm.jpg' if os.path.exists(d + 'arm.jpg') else None, tile=tile, metal=k.pop('metal', 0.), **k)
    k.setdefault('size', 1024)
    return Src(name, d + 'Diffuse.jpg', d + 'nor_gl.jpg', d + 'arm.jpg' if os.path.exists(d + 'arm.jpg') else None, tile=tile, metal=k.pop('metal', 0.), **k)

def gltf_srcs(cache, asset, size=512):
    """read material -> image files straight from the glTF json"""
    d = f'{cache}/models/{asset}/'
    j = json.load(open(d + asset + '.gltf'))
    img = lambda t: d + j['images'][j['textures'][t['index']]['source']]['uri']
    out = {}
    for m in j['materials']:
        p = m.get('pbrMetallicRoughness', {})
        b = img(p['baseColorTexture']) if 'baseColorTexture' in p else None
        n = img(m['normalTexture']) if 'normalTexture' in m else None
        a = img(p['metallicRoughnessTexture']) if 'metallicRoughnessTexture' in p else None
        metal = p.get('metallicFactor', 1.)
        if a and '_arm' not in a:
            r = load_rgba(a, size // 2); q = np.full_like(r, 255); q[..., 1] = r[..., 1]; q[..., 2] = r[..., 2] if 'metal' in a else 0; a = q
        elif a: pass
        al = m.get('alphaMode', 'OPAQUE') != 'OPAQUE'
        if al and b and os.path.exists(b[:-4] + '_rgba.png'): b = b[:-4] + '_rgba.png'
        elif al and b and b.endswith('.jpg'): al = False
        out[m['name']] = Src(asset[:12] + '_' + m['name'][-14:], b, n, a, metal=metal if a is not None else 0., rough=p.get('roughnessFactor', 1.), flags=FOLIAGE if al else 0, size=size)
    return out
