"""Anatomical corrections in turnaround units. Retain the existing mesh topology."""

import numpy as np


def falloff(distance, width):
    return np.exp(-np.square(distance / width))


def refine(name, X, Y, h, U, V, W, T, u, f, y):
    if not name.startswith(("Neck", "Body", "Arm.", "Leg.")):
        return
    g = falloff
    front = np.maximum(f, 0)
    back = np.maximum(-f, 0)
    side = 1 if name.endswith(".R") else -1
    outer = u * side
    if name == "Neck":
        # Broaden the neck below the jaw, then tuck its base into the traps.
        X += u * (4.2 * g(y - 106, 13) - 4 * g(y - 130, 9))
        w = abs(X - 226)
        tendon = g(w - 11 - (122 - y) * 0.47, 5)
        h += front * (
            5.0 * g(y - 104, 13)
            + 2.6 * tendon * g(y - 111, 18)
            + 1.8 * g(w, 5) * g(y - 114, 6)
            - 0.9 * g(y - 111 + w * 0.19, 1.6)
        )
        h += back * 3 * g(y - 133, 12)
        # Keep the neck above the chest from sampling the portrait's chin.
        V[:] = np.maximum(V, 106)
    elif name == "Body":
        q = X - 226
        w = abs(q)
        X += u * (3 * g(y - 150, 25) + 2.8 * g(y - 218, 14))
        # Flatter shoulder sweep, rounded pectorals, a shallow clavicle ridge.
        Y -= 2.2 * g(y - 141, 21) * np.minimum(w / 57, 1)
        clavicle = y - 139 + 0.085 * w
        h += front * (
            2.8 * g(clavicle, 3.8) * g(w - 36, 27)
            - 1.6 * g(clavicle - 7, 5) * g(w - 36, 26)
            - 2.1 * g(y - 134, 5) * g(w, 7)
            + 3.7 * g(w - 43, 24) * g(y - 183, 15)
            + 2.4 * g(w - 59, 19) * g(y - 165, 23)
            + 1.8 * g(w - 9, 36) * g(y - 250, 18)
            - 2.3 * g(y - 238 - 0.35 * w, 4.5) * g(w - 50, 18)
            - 1.3 * g(y - 268, 2.4) * g(q - 7, 7)
        )
        # Groove on the spine, flank volume around the lower back.
        h += back * (
            3.4 * g(w, 6) * g(y - 180, 53) - 3.6 * g(w - 53, 16) * g(y - 193, 25)
        )
    elif name.startswith("Arm."):
        # Blend the deltoid toward the chest. Avoid the pinched ball joint.
        X -= side * 5 * g(y - 144, 16)
        X += u * (4.3 * g(y - 162, 21) + 2.6 * g(y - 187, 14))
        h += f * (4.1 * g(y - 155, 20) + 4.5 * g(y - 186, 16))
        h += front * (
            1.9 * g(outer + 0.21, 0.50) * g(y - 209, 14)
            - 1.8 * g(y - 240 + 4 * outer, 3.2)
            + 2.2 * g(outer - 0.4 + (y - 257) * 0.014, 0.33) * g(y - 267, 20)
        )
        h -= back * 2.6 * g(y - 236, 6)
        # Map the upper arm nearer the torso, clear of the background.
        U -= side * 3.5 * g(y - 160, 23)
    else:
        # Load the outer quad and offset the two calf heads around the tibia.
        X += u * (2.7 * g(y - 477, 15) - 2 * g(y - 528, 11))
        X -= side * 2.1 * g(y - 549, 13)
        h += front * (
            3.6 * g(outer + 0.22, 0.45) * g(y - 498, 10)
            - 2.0 * g(y - 511 + outer * 4, 4)
            + 2.0 * g(outer - 0.12, 0.18) * g(y - 551, 40)
            - 2.4 * g(outer + 0.48, 0.39) * g(y - 561, 25)
        )
        h += back * (3.2 * g(y - 514, 6) - 2.8 * g(y - 555 - outer * 6, 14))
