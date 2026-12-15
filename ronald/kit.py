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
        V[:] = np.clip(y, 303, 413)
        T[:] = np.clip(y, 308, 412)
        if kind == "Thumb":
            U[:] = (367 if right else 78) + u * 6
            W[:] = (772 if right else 1082) - u * 6
            h += 2.5 * np.sin(np.pi * (y - 356) / 41)
            return
        U[:] = np.interp(V, rows, front) + u * np.interp(
            V, rows, [17, 18, 19, 19, 18, 16, 17, 19, 21, 22, 21, 19, 12, 6]
        )
        W[:] = np.interp(T, rows, rear) - u * np.interp(
            T, rows, [16, 16, 16, 16, 16, 15, 16, 18, 21, 22, 19, 15, 10, 5]
        )
        if kind == "Cuff":
            # Tip the cuff into the wrist and round the binding at each end.
            Y -= sign * u * 4.8
            lip = np.exp(-(((y - 303) / 2) ** 2)) + np.exp(-(((y - 337) / 2) ** 2))
            X += u * lip
            h += f * lip
        else:
            swell = 2.2 * np.exp(-(((y - 387) / 17) ** 2))
            X += u * swell
            h += f * swell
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
