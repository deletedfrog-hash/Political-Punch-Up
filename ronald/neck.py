"""One continuous mesh from the forehead through the underside of the jaw."""

import numpy as np
from scipy.interpolate import PchipInterpolator


def join(head, neck, u, f):
    x, y, z, a, b, c, d = head
    nx, ny, nz, na, nb, nc, nd = neck
    # Preserve more chin than nape. Ease the two profiles together at
    # different heights around the jaw to avoid a ring around the throat.
    height = np.vstack([y[:125], y[124] + np.arange(1, 79)[:, None] * 0.71])

    def by_height(coords, src):
        return np.stack(
            [
                PchipInterpolator(src[:, j], coords[:, j])(
                    height[:, j].clip(src[0, j], src[-1, j])
                )
                for j in range(160)
            ],
            axis=1,
        )

    def ease(t):
        t = t.clip(0, 1)
        return t * t * (3 - 2 * t)

    front = f.clip(0, 1)
    start = 78 + 15 * front**3
    factor = ease((height - start) / (20 - 7 * front**4))

    def merge(h, n):
        return by_height(h, y) * (1 - factor) + by_height(n, ny) * factor

    X = merge(x, nx)
    Z = merge(z, nz)
    # Portrait contains the entire throat. Keep its folds through the chin.
    w = ease((height - 82) / 24)
    A = (
        by_height(a, y) * (1 - w)
        + (181 + u * (109 + np.maximum(height - 110, 0) * 2.1)) * w
    )
    B = by_height(b, y) * (1 - w) + np.minimum(478, 396 + (height - 98) * 3.2) * w
    C = merge(c, nc)
    D = merge(d, nd)
    for k in range(5):
        for field in (X, Z):
            field[108:-1] += 0.22 * (field[107:-2] + field[109:] - 2 * field[108:-1])
    return X, height, Z, A, B, C, D
