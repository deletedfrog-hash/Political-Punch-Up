"""High-top boot last in turnaround units, with heel, instep and toe spring."""

import numpy as np
from scipy.interpolate import PchipInterpolator


def last(name, X, Y, h, u, f, y):
    side = 1 if name.endswith("R") else -1
    rows = np.array(
        [
            [630, 20, -26, 17],
            [633, 21, -27, 18],
            [636, 19, -26, 16],
            [662, 17, -26, 14],
            [678, 16, -26, 16],
            [688, 17, -27, 20],
            [697, 18, -29, 29],
            [703, 19, -30, 45],
            [708, 21, -31, 69],
            [712, 22, -31, 79],
            [719, 22, -31, 84],
            [725, 22, -31, 85],
            [728, 23, -32, 86],
            [733, 23, -32, 86],
            [735, 22, -31, 85],
        ]
    )
    w, rear, front = PchipInterpolator(rows[:, 0], rows[:, 1:])(y[:, 0]).T[:, :, None]

    def power(a, p):
        return np.sign(a) * abs(a) ** p

    sole = np.clip((y - 690) / 25, 0, 1)
    z = (rear + front) / 2 + (front - rear) / 2 * power(f, 1 - 0.33 * sole)
    dx = (
        w
        * power(u, 1 - 0.19 * sole)
        * (1 - 0.15 * sole * np.exp(-(((z - 7) / 18) ** 2)))
    )
    dx += side * 0.45 * np.sin(y * 0.48 + u) * np.exp(-(((y - 678) / 14) ** 2))
    yaw = side * (0.47 if side == 1 else 0.22)
    X[:] = 225 + side * 76 + dx * np.cos(yaw) + z * np.sin(yaw)
    h[:] = z * np.cos(yaw) - dx * np.sin(yaw) - 28 * side
    Y[:] = y - 4 * np.clip((z - 58) / 27, 0, 1) ** 2 * sole
