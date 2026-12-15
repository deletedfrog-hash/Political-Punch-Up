"""Contour the portrait using the front and profile study landmarks."""

import numpy as np


def refine(name, X, Y, h, U, V, W, T, u, f, y):
    if name.startswith("Ear"):
        # The ear sits behind the cheekbone with a rolled rim and a soft,
        # slightly detached lobe. Tilt the pinna so its bowl faces outward.
        side = -1 if name.endswith(".L") else 1
        t = (y - 77.5) / 11.5
        radial = np.sqrt(np.maximum(0.0005, 1 - t * t))
        lateral = side * u * radial
        forward = f * radial
        lobe = np.exp(-(((t - 0.68) / 0.23) ** 2))
        rim = np.exp(-(((lateral - 0.55) / 0.23) ** 2) - ((t + 0.18) / 0.75) ** 2)
        bowl = np.exp(-(((lateral - 0.02) / 0.35) ** 2) - (t / 0.49) ** 2)
        ridge = np.exp(-(((lateral + 0.34) / 0.22) ** 2) - ((t - 0.18) / 0.28) ** 2)
        relief = np.maximum(0, forward) * (1.6 * rim - 2.4 * bowl + 1.3 * ridge)
        X[:] = 225 + side * (
            36.8 - 3.9 * t + 4.3 * lateral + 2.15 * forward + 0.7 * lobe + 0.5 * relief
        )
        Y[:] = 72 + 12.7 * t + 0.75 * lateral
        h[:] = 10 + 2.7 * t + 6.2 * forward - 4.7 * lateral + relief
        # The caller normalizes all non-head UVs against 1152 x 768.
        # Convert the portrait's coordinates before that normalization.
        U[:] = 1.5 * (180 + side * (136 + 12 * lateral - 5 * t))
        V[:] = 1.5 * (282 + 40 * t)
        W[:] = 927 - side * (30 + 3 * lateral)
        T[:] = 76 + 9 * t
        return
    if name != "Head":
        return

    # Work in the front texture's coordinates so the sculpt follows the eyes
    # and nose even where the contour of the head tapers.
    x = (U - 190.0) / 4
    v = V / 4
    q = X - 227
    front = np.maximum(0, f)

    def bell(a, radius):
        return np.exp(-((a / radius) ** 2))

    def blob(cx, cy, w, height):
        return bell(x - cx, w) * bell(v - cy, height)

    # Remove the initial blockout's radial features, retaining the cranium.
    def base(cx, cy, w, height):
        return bell(q - cx, w) * bell(v - cy, height)

    h -= front**0.6 * (
        14 * base(2, 57, 5, 10)
        + 9 * base(2, 63, 6, 4)
        + 5 * base(2, 78, 14, 6)
        + 10 * base(2, 91, 12, 7)
        - 3 * base(2, 82, 9, 2)
    )
    h -= front * 4 * bell(v - 90, 10)
    for side in (-1, 1):
        h -= front * (
            6 * base(2 + side * 14, 44, 12, 4)
            - 5 * base(2 + side * 14, 51, 10, 5)
            + 3 * base(2 + side * 14, 51, 6, 2)
            + 5 * base(2 + side * 20, 63, 9, 7)
            + 3 * base(2 + side * 5, 66, 3, 2)
        )

    # Reduce the cylinder-like falloff towards the temples and mass the jaw.
    h += front * (
        7.0 * u**2 * bell(v - 58, 28)
        + 3.5 * blob(0, 80, 25, 16)
        + 5.0 * blob(0, 91, 14, 8)
        + 3.5 * blob(0, 76, 14, 6)
        + 1.3 * blob(0, 79, 9, 1.8)
        - 1.0 * blob(0, 82, 10, 2)
    )
    X += u * (3.2 * bell(v - 85, 13) + 1.6 * bell(v - 67, 14))
    for side in (-1, 1):
        dx = x - 14 * side
        lid = v - 50.8 - 0.018 * dx**2
        h += front * (
            3.4 * bell(dx, 11) * bell(v - 44 + 0.16 * side * dx, 5.2)
            - 1.8 * blob(side * 14, 51, 10, 5)
            + 1.9 * bell(dx, 6.5) * bell(lid, 3)
            + 1.2 * bell(dx, 7) * bell(lid - 3.1, 1.8)
            + 4.5 * blob(side * 21, 62, 11, 9)
            + 2.8 * blob(side * 16, 76, 9, 13)
            - 0.9 * bell(x - side * (9 + 0.54 * (v - 67)), 2.1) * bell(v - 73, 8)
            + 4.5 * blob(side * 5, 65, 3.4, 3.0)
        )
        Y += 0.28 * lid * bell(lid, 3.3) * bell(dx, 7.5) * front

    h += front * (
        3.5 * blob(0, 46, 5.8, 7)
        + 9.0 * blob(0.45, 56, 5.1, 9)
        + 10.0 * blob(0.75, 61.7, 5.4, 5.0)
        + 2.5 * blob(0.5, 66, 2.1, 3)
        - 1.5 * blob(0.5, 69, 6, 2.1)
    )
    # Slight extension under the jaw brings the chin forward and up.
    lift = front * bell(v - 85, 28)
    Y -= 2.5 * lift
    h += 3.5 * lift
    # Carry the temporal plane into the jaw without a notch at the ear.
    # Blend towards a continuous temple and ramus contour, leaving the
    # central facial landmarks and crown untouched.
    profile = np.interp(
        v,
        [25, 39, 48, 58, 65, 75, 84, 91, 96, 101, 104],
        [38, 39, 38.7, 38, 37.3, 35.4, 32.6, 29, 23, 14, 3],
    )
    sigma = np.arange(-11, 12)
    kernel = bell(sigma, 5.6)
    radius = np.convolve(
        np.pad(profile[:, 0], 11, mode="edge"), kernel / kernel.sum(), mode="valid"
    )[:, None]
    mix = np.clip((v - 32) / 10, 0, 1) * np.clip((101 - v) / 8, 0, 1) * u**2
    X += mix * (225.6 + radius * u - X)
    # Raise the jaw angle near the ear while keeping chin fullness.
    Y -= 2.6 * u**2 * bell(v - 89, 10)
    h += front * 2.2 * bell(v - 85, 9) * bell(abs(x) - 17, 10)
    h -= front * 1.4 * bell(v - 64, 7) * bell(abs(x) - 22, 9)
    # Preserve the eye opening across the oblique camera angle.
    for side in (-1, 1):
        Y += 0.38 * (v - 50.5) * blob(side * 14, 50.5, 6, 3.8)
