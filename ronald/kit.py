"""Tailor equipment shells to the silhouette and inset both texture islands."""

import numpy as np


def refine(name, X, Y, h, U, V, W, T, u, f, y):
    kind, _, side = name.partition(".")
    right = side == "R"
    sign = 1 if right else -1
    if kind in ("Glove", "Thumb", "Cuff"):
        # Map the front and back independently as the photographed wrists lean.
        rows = [298, 304, 310, 320, 330, 338, 345, 354, 365, 378, 395, 403, 410, 414]
        front = [77, 73, 69, 67, 63, 61, 59, 58, 57, 57, 58, 60, 60, 61]
        rear = [782, 778, 774, 771, 767, 763, 760, 759, 759, 759, 758, 759, 760, 760]
        if right:
            front = [
                366,
                371,
                376,
                378,
                381,
                383,
                387,
                389,
                389,
                389,
                386,
                385,
                385,
                384,
            ]
        else:
            rear = [
                1072,
                1077,
                1081,
                1084,
                1089,
                1092,
                1095,
                1095,
                1094,
                1093,
                1096,
                1095,
                1094,
                1094,
            ]
        from scipy.interpolate import PchipInterpolator

        def profile(rows):
            keys, values = zip(*rows)
            return PchipInterpolator(keys, values)(y)

        def bell(x, width):
            return np.exp(-np.square(x / width))

        # Shared wrist line. Neutralise the old forward pitch at the knuckles.
        depth = 6 + (y - 186) * 0.24 + (y - 230) * (0.08 if right else 0.14)
        depth += 5 * np.tanh((y - 330) / 24) - 0.28 * np.maximum(y - 368, 0)
        centre = 225 + sign * (124 - 0.12 * (y - 338) - 6 * bell(y - 298, 22))
        outer = sign * u
        if kind == "Thumb":
            # The thumb root sits under the padding, curls over the palm and
            # tapers back into the fist. Keep the piping recess on its inner rim.
            arc = profile(
                [(356, 11), (365, 17), (375, 20), (384, 19), (391, 16), (397, 10)]
            )
            radius = profile(
                [(356, 2), (364, 9), (373, 12), (383, 12.6), (392, 9.5), (397, 2)]
            )
            bulge = profile([(356, 11), (363, 18), (375, 22), (386, 23), (397, 19)])
            X[:] = centre - sign * arc + u * radius
            h[:] = depth + bulge + f * radius * 1.05
            Y[:] = y + outer * radius * 0.2
            h -= np.maximum(f, 0) * 0.9 * bell(y - 379 - outer * 2, 1.3)
            U[:] = (367 if right else 78) + u * radius * 0.51
            W[:] = (772 if right else 1082) - u * radius * 0.5
            V[:] = 376 + (y - 376) * 0.8
            T[:] = 375 + (y - 376) * 0.72
            return
        if kind == "Cuff":
            # A cylindrical cuff, rolled top and bottom and close wrist fit.
            radius = profile(
                [
                    (298, 16),
                    (301, 20),
                    (304, 21),
                    (315, 21.5),
                    (330, 22),
                    (337, 22.6),
                    (341, 18.5),
                ]
            )
            lip = bell(y - 303, 1.7) + bell(y - 337, 1.7)
            X[:] = centre + sign * 1.3 * bell(y - 308, 14) + u * (radius + lip)
            Y[:] = y - 3.9 * outer
            h[:] = depth + f * (radius + lip - 0.4)
            V[:] = np.clip(321 + (y - 320) * 0.83 - outer * 4.5, 302, 339)
            T[:] = np.clip(325 + (y - 320) * 0.66 - outer * 3, 311, 338)
        else:
            # Rounded boxer's fist with a broad knuckle pad and an inset
            # channel following the attached thumb around the palm.
            radius = profile(
                [
                    (331, 16),
                    (338, 21),
                    (350, 24.6),
                    (368, 29),
                    (387, 30.8),
                    (397, 29.8),
                    (406, 25),
                    (412, 17),
                    (416, 4),
                ]
            )
            pad = profile(
                [
                    (331, 16),
                    (338, 21),
                    (353, 26),
                    (375, 32),
                    (390, 34),
                    (401, 31),
                    (410, 23),
                    (414, 14),
                    (416, 4),
                ]
            )
            tuck = bell(y - 378, 21) * bell(outer + 0.58, 0.23)
            knuckle = bell(y - 393, 15)
            X[:] = centre + u * radius * (1 + 0.11 * f * f * knuckle)
            h[:] = depth + f * pad * (1 + 0.15 * u * u * knuckle)
            h -= np.maximum(f, 0) * (4.1 * tuck + 1.15 * bell(y - 387 + outer * 4, 2.4))
            Y[:] = y - 3.8 * outer * bell(y - 335, 21) + 2.5 * outer * bell(y - 400, 17)
            V[:] = np.clip(338 + (y - 338) * 0.94, 337, 411)
            T[:] = np.clip(342 + (y - 338) * 0.87, 340, 409)
        U[:] = np.interp(V, rows, front) + u * np.interp(
            V, rows, [16, 17, 18, 18, 17, 16, 16, 18, 21, 22, 20, 18, 12, 6]
        )
        W[:] = np.interp(T, rows, rear) - u * np.interp(
            T, rows, [16, 16, 16, 16, 16, 15, 16, 18, 21, 22, 19, 15, 10, 5]
        )
    elif kind == "Boot":
        rows = [630, 641, 670, 689, 701, 714, 724, 730]
        fronts = (
            [299, 300, 301, 304, 307, 311, 313, 317]
            if right
            else [147, 147, 147, 143, 142, 140, 138, 136]
        )
        backs = (
            [852, 851, 850, 849, 847, 843, 843, 845]
            if right
            else [1004, 1004, 1006, 1006, 1008, 1011, 1012, 1011]
        )
        V[:] = np.minimum(y, 730)
        T[:] = np.minimum(y, 730)
        U[:] = np.interp(V, rows, fronts) + u * np.interp(
            V, rows, [16, 17, 16, 14, 18, 22, 24, 20]
        )
        W[:] = np.interp(T, rows, backs) - u * np.interp(
            T, rows, [16, 16, 14, 14, 16, 19, 22, 20]
        )
        rib = 1.3 * np.exp(-(((y - 726) / 2.2) ** 2))
        X += u * rib
        h += f * rib
    elif kind == "Shorts":
        # Keep the inner hem on the gold edge instead of sampling the other leg.
        inner = np.maximum(-sign * u, 0)
        V[:] -= np.clip((y - 443) / 21, 0, 1) * (4 * sign * u + 2 * u * u)
        U[:] += sign * inner**3 * 4 * np.clip((y - 407) / 41, 0, 1)
        Y += np.exp(-(((y - 458) / 14) ** 2)) * np.sin(7 * u) * 0.65
