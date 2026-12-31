"""What all lands share: size of the map, resolution, direction of the sun. x east, z south, y up, metres."""
import numpy as np

SIZE = 640.
N = 1024
SUN = np.array([-0.50, 0.70, 0.51]) / np.linalg.norm([-0.50, 0.70, 0.51])      # from the south west


def spline(p, n=40):
    p = np.asarray(p, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(q) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (-a + 3 * b - 3 * c + d) * t ** 3))
    return np.vstack(out + [p[-1:]])
