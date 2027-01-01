"""Water that runs down a mountain and carves it: gullies, ribs, fans of debris. Needs numba."""
import numpy as np
from numba import njit


@njit(cache=True)
def _run(h, mask, n, life, seed, inertia, capacity, least, erode, deposit, dry, gravity, R):
    np.random.seed(seed)
    N, M = h.shape
    off, w = [], []
    for j in range(-R, R + 1):
        for i in range(-R, R + 1):
            d = np.sqrt(float(i * i + j * j))
            if d < R:
                off.append((j, i))
                w.append(1. - d / R)
    s = 0.
    for q in w:
        s += q
    w = [q / s for q in w]
    for _ in range(n):
        x, y = np.random.random() * (M - 2 * R - 4) + R + 1, np.random.random() * (N - 2 * R - 4) + R + 1
        if np.random.random() > mask[int(y), int(x)]:
            continue
        dx = dy = 0.
        v, water, load = 1., 1., 0.
        for _ in range(life):
            i, j = int(x), int(y)
            u, t = x - i, y - j
            a, b, c, d = h[j, i], h[j, i + 1], h[j + 1, i], h[j + 1, i + 1]
            gx, gy = (b - a) * (1 - t) + (d - c) * t, (c - a) * (1 - u) + (d - b) * u
            hh = a * (1 - u) * (1 - t) + b * u * (1 - t) + c * (1 - u) * t + d * u * t
            dx, dy = dx * inertia - gx * (1 - inertia), dy * inertia - gy * (1 - inertia)
            L = np.sqrt(dx * dx + dy * dy)
            if L < 1e-9:
                break
            dx /= L
            dy /= L
            x += dx
            y += dy
            if x < R + 1 or y < R + 1 or x > M - R - 3 or y > N - R - 3:
                break
            i2, j2 = int(x), int(y)
            u2, t2 = x - i2, y - j2
            h2 = h[j2, i2] * (1 - u2) * (1 - t2) + h[j2, i2 + 1] * u2 * (1 - t2) + h[j2 + 1, i2] * (1 - u2) * t2 + h[j2 + 1, i2 + 1] * u2 * t2
            dh = h2 - hh
            cap = max(-dh * v * water * capacity, least)
            if load > cap or dh > 0:
                q = min(dh, load) if dh > 0 else (load - cap) * deposit
                load -= q
                h[j, i] += q * (1 - u) * (1 - t)
                h[j, i + 1] += q * u * (1 - t)
                h[j + 1, i] += q * (1 - u) * t
                h[j + 1, i + 1] += q * u * t
            else:
                q = min((cap - load) * erode, -dh)
                for k in range(len(w)):
                    oj, oi = off[k]
                    h[j + oj, i + oi] -= q * w[k] * mask[j + oj, i + oi]
                load += q
            v = np.sqrt(max(v * v - dh * gravity, 0.))
            water *= 1 - dry
    return h


def erode(h, mask, cell, drops, life=48, seed=1, radius=3, inertia=.06, capacity=4., strength=.30, deposit=.28, dry=.012):
    """h in metres on a grid of cell metres; mask 0..1 where the rain falls and bites"""
    g = (h / cell).astype(np.float64).copy()
    return _run(g, mask.astype(np.float64), int(drops), life, seed, inertia, capacity, .01, strength, deposit, dry, 4., radius) * cell
