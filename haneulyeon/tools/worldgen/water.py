"""Water of a land: sheets, streams, falls. Every function returns one mesh as a dict of arrays."""
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from mapbase import *
from kit import *


def ribbon(C, wid, y, uv2=None, col=None, across=5):
    """strip along points C (n,2) with heights y; UV = across, metres along"""
    C = np.asarray(C, float)
    t = nz(np.gradient(C, axis=0))
    s = np.stack([-t[:, 1], t[:, 0]], 1)
    u = np.linspace(-1, 1, across)
    n = len(C)
    v = np.zeros((n, across, 3))
    v[..., [0, 2]] = C[:, None] + s[:, None] * u[None, :, None] * np.broadcast_to(wid, (n,))[:, None, None]
    v[..., 1] = np.asarray(y).reshape(n, -1)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.c_[C, np.asarray(y).reshape(n, -1).mean(1)], axis=0), axis=1))]
    uv = np.stack([np.broadcast_to(u * .5 + .5, (n, across)), np.broadcast_to(d[:, None], (n, across))], -1)
    f = grid_faces(n, across)
    w = v.reshape(-1, 3)
    if np.cross(w[f[:, 1]] - w[f[:, 0]], w[f[:, 2]] - w[f[:, 0]])[:, 1].sum() < 0:
        f = f[:, ::-1]
    nn = np.tile([0., 1, 0], (n * across, 1))
    return dict(v=w, n=nn, uv=uv.reshape(-1, 2), uv2=np.zeros((n * across, 2)) if uv2 is None else np.repeat(uv2, across, 0), c=np.ones((n * across, 4)) if col is None else np.repeat(col, across, 0), f=f)


def sheet(box, level, inside, g=2.5):
    """still water at one level inside x0, x1, z0, z1 where inside(X, Z)"""
    x, z = np.arange(box[0], box[1] + g, g), np.arange(box[2], box[3] + g, g)
    X, Z = np.meshgrid(x, z)
    ok = inside(X, Z)
    q = ok[:-1, :-1] | ok[1:, 1:] | ok[:-1, 1:] | ok[1:, :-1]
    i = np.arange(X.size).reshape(X.shape)
    a, b, c, d = i[:-1, :-1][q], i[:-1, 1:][q], i[1:, :-1][q], i[1:, 1:][q]
    f = np.concatenate([np.stack([a, c, d], 1), np.stack([a, d, b], 1)])
    v = np.stack([X, np.full(X.shape, float(level)), Z], -1).reshape(-1, 3)
    if np.cross(v[f[0, 1]] - v[f[0, 0]], v[f[0, 2]] - v[f[0, 0]])[1] < 0:
        f = f[:, ::-1]
    k, inv = np.unique(f, return_inverse=True)
    return dict(v=v[k], n=np.tile([0., 1, 0], (len(k), 1)), uv=v[k][:, [0, 2]], uv2=np.zeros((len(k), 2)), c=np.ones((len(k), 4)), f=inv.reshape(-1, 3))


def stream(p, keep):
    """running water along spline points p (x, z, level, half width). returns the mesh and its last point with direction"""
    p = p[keep]
    t = nz(np.gradient(p[:, :2], axis=0))
    return ribbon(p[:, :2], p[:, 3] + 2.6, p[:, 2] + .012, uv2=t * np.clip(np.linspace(0, 1.4, len(p)) * 8, 0, 1.4)[:, None]), p[-1], t[-1]


def off_rim(e, d, drop=150., out=9.):
    """over the edge of the island into the clouds. e = x, z, level, half width; d = direction"""
    s = np.linspace(0, 1, 26)
    C = e[:2] + d[None] * (2.2 + out * s ** .55)[:, None] - d[None] * 2.4
    y = e[2] + .02 - drop * s ** 1.55
    return ribbon(C, lerp(e[3] + 1.0, e[3] + 5, s), y, col=np.stack([np.clip((1 - s) * 2.2, 0, 1), s, s * 0, s * 0 + 1], 1), across=7)


def brink(E, D, level, drop=150., out=9., w=17.):
    """a long curtain over the edge: points E (x, z) along the edge, D = outward directions"""
    E, D = np.asarray(E, float), nz(np.asarray(D, float))
    n, m = len(E), 22
    s = np.r_[0, 0, 0, np.linspace(0, 1, m - 2)[1:]]                     # level with the water up to the edge, then a throw
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]
    o = np.r_[-3.2, -1., .5, .9 + out * s[3:]]
    P = np.zeros((m, n, 3))
    P[..., [0, 2]] = E[None] + D[None] * o[:, None, None]
    y = level + .03 - np.r_[0, 0, .05, drop * s[3:] ** 1.8]
    P[..., 1] = y[:, None]
    down = np.r_[0, np.cumsum(np.hypot(np.diff(o), np.diff(y)))]
    e = np.clip(np.minimum(L, L[-1] - L) / 5., 0, 1)
    c = np.stack([np.broadcast_to((np.clip((1 - s) * 2.2, 0, 1) * np.r_[0, np.ones(m - 1)])[:, None], (m, n)), np.broadcast_to(s[:, None], (m, n)), np.broadcast_to(e[None], (m, n)), np.ones((m, n))], -1)
    f = grid_faces(m, n)
    v = P.reshape(-1, 3)
    nn = np.zeros((m, n, 3))
    nn[..., [0, 2]] = D[None]
    nn[..., 1] = (1 - s[:, None]) * .8
    return dict(v=v, n=nz(nn.reshape(-1, 3)), uv=np.stack([np.broadcast_to(L / w, (m, n)), np.broadcast_to(down[:, None], (m, n))], -1).reshape(-1, 2), uv2=np.zeros((m * n, 2)), c=c.reshape(-1, 4), f=f)


def cliff(W, start, stop, level, drift=(0., 0.), w0=2.2, w1=4.2):
    """a fall that finds its own way down the slope from start until stop(q) is true"""
    gz, gx = np.gradient(gaussian_filter(W.h, 5), SIZE / N)
    q = np.array(start, float)
    path = [q.copy()]
    vel = np.zeros(2)
    for _ in range(400):
        a = np.array([W.at(gx, *q), W.at(gz, *q)]).ravel()
        vel = nz((vel * .75 + nz(-(a + 1e-6)[None])[0] * .25 + np.array(drift))[None])[0]
        q = q + vel * .8
        path.append(q.copy())
        if stop(q):
            break
    path = np.array(path)
    path = np.stack([gaussian_filter1d(path[:, i], 4, mode='nearest') for i in (0, 1)], 1)
    t = nz(np.gradient(path, axis=0))
    sd = np.stack([-t[:, 1], t[:, 0]], 1)
    wd = lerp(w0, w1, np.linspace(0, 1, len(path)))
    y = np.max([W.h_(path[:, 0] + sd[:, 0] * wd * u, path[:, 1] + sd[:, 1] * wd * u) for u in (-.55, -.2, .2, .55)], axis=0) + .22
    y = np.maximum(np.minimum.accumulate(y), level + .02)
    s = np.linspace(0, 1, len(path))
    print('fall', path[0].round(), path[-1].round(), y[0].round(1), y[-1].round(1), 'steepest', np.abs(np.diff(y)).max().round(1))
    return ribbon(path, wd, y, col=np.stack([np.clip(s * 12, 0, 1) * np.clip((1 - s) * 20, 0, 1), s * 0, s * 0, s * 0 + 1], 1), across=5)


def plunge(x, y, z, R, a, drop=46., w=1.1):
    """a thin fall from the edge of a floating islet that turns to mist on its way down"""
    d = np.array([np.cos(a), np.sin(a)])
    s = np.linspace(0, 1, 18)
    C = np.array([x, z]) + d[None] * (R * .97 + 3.4 * s ** .5)[:, None]
    return ribbon(C, lerp(w, w * 3.4, s), y - .03 * R - drop * s ** 1.5, col=np.stack([np.clip((1 - s) * 1.8, 0, 1) * .95, s, s * 0, s * 0 + 1], 1), across=5)


def join(L):
    """several sheets in one mesh"""
    o, n = [], 0
    for d in L:
        o.append(dict(d, f=d['f'] + n))
        n += len(d['v'])
    return {k: np.concatenate([d[k] for d in o]) for k in o[0]}
