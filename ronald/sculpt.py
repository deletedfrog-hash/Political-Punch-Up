import footwear
import face, body, kit

# Coordinates in the embedded turnaround's 1152 x 768 design space.
import numpy as np
from scipy.interpolate import PchipInterpolator
from math import pi

parts = []


def g(v, w):
    return np.exp(-((v / w) ** 2))


def loft(name, rows, mode="skin", N=96, step=1.6, shrink=0.91):
    t = np.linspace(
        rows[0][0], rows[-1][0], max(10, int((rows[-1][0] - rows[0][0]) / step) + 1)
    )
    l, r, z, d = PchipInterpolator(np.array(rows)[:, 0], np.array(rows)[:, 1:])(t).T[
        :, :, None
    ]
    y = t[:, None]
    a = np.arange(N)[None, :] * 2 * pi / N
    u = -np.cos(a)
    f = np.sin(a)
    x = (l + r) / 2 + (r - l) / 2 * u
    h = z + d * f
    F = f.clip(0)
    B = (-f).clip(0)
    X = x.copy()
    Y = np.broadcast_to(y, x.shape).copy()
    side = 1 if ".R" in name else -1
    if name == "Head":
        q = (x - 184) * 0.25
        v = y * 0.25

        def b(cx, cy, w, k):
            return g(q - cx, w) * g(v - cy, k)

        h += F**0.6 * (
            14 * b(2, 57, 5, 10)
            + 9 * b(2, 63, 6, 4)
            + 5 * b(2, 78, 14, 6)
            + 10 * b(2, 91, 12, 7)
            - 3 * b(2, 82, 9, 2)
            + 7 * b(1, 22, 25, 8)
        )
        for i in [-1, 1]:
            h += F * (
                6 * b(2 + i * 14, 44, 12, 4)
                - 5 * b(2 + i * 14, 51, 10, 5)
                + 3 * b(2 + i * 14, 51, 6, 2)
                + 5 * b(2 + i * 20, 63, 9, 7)
                + 3 * b(2 + i * 5, 66, 3, 2)
            )
        h += B * 5 * g(v - 42, 32)
        X = 227 + q
        Y = v + 6 + 0 * x
    if name == "Body":
        q = x - 226
        w = abs(q)
        h += F * (
            13 * g(w - 34, 28) * g(y - 178, 24)
            - 5 * g(y - 193 - 0.29 * w, 3.7) * g(w - 36, 35)
            - 3 * g(q, 4) * g(y - 170, 23)
            + 8 * g(y - 257, 29) * g(w, 56)
            - 5 * g(q - 7, 3) * g(y - 267, 2)
            + 4 * g(w - 16, 14) * g(y - 223, 22)
            + 4 * g(w - 54, 11) * g(y - 219, 16)
        )
        h += B * (7 * g(w - 32, 25) * g(y - 171, 35) - 4 * g(w, 5) * g(y - 193, 55))
    if name.startswith("Arm"):
        h += F * (
            6 * g(y - 209, 19) + 4 * g(y - 165, 17) + 3 * g(y - 269, 14)
        ) - B * 5 * g(y - 210, 24)
        h += 3 * f * g(y - 165, 18)
    if name.startswith("Leg"):
        h += f * (5 * g(y - 493, 17) + 4 * g(y - 552, 24)) - B * 6 * g(y - 559, 24)
    if mode == "satin":
        ripple = (
            1.3 * np.sin(11 * a + y * 0.024)
            + 0.8 * np.cos(16 * a - y * 0.05)
            + 0.6 * np.sin(23 * a + y * 0.07)
        ) * g(y - 370, 90)
        h += f * ripple
        X += u * ripple * 0.55
        Y -= g(y - 457, 30) * (side * u * 5 + 2 * u * u)
    if mode == "waist":
        h += f * (1.4 * np.cos((y - 287) * 0.49) + 0.48 * np.sin(48 * a))
        Y -= 6 * u * u
    if mode == "glove":
        h -= F * 5 * g(u + side * 0.4, 0.16) * g(y - 381, 12)
    if mode == "shoe":
        h += F * 4 * g(y - 712, 6)
    if name.startswith(("Arm", "Glove", "Thumb", "Cuff")):
        X -= side * np.maximum(y - 175, 0) * 0.174
        h += np.maximum(y - 186, 0) * 0.24
    U = (l + r) / 2 + u * (r - l) * 0.5 * shrink
    V = y + np.zeros_like(x)
    if name.endswith(".R"):
        U -= np.interp(
            V,
            [130, 175, 220, 250, 310, 345, 390, 420, 470, 510, 550, 600, 650, 705, 735],
            [0, 1, 1, 0, -2, 1, 3, 1, 1, 3, 4, 1, -1, -4, -7],
        )
    if name.startswith("Leg"):
        U = (
            225
            + side
            * np.interp(
                V,
                [441, 470, 502, 522, 550, 575, 607, 622],
                [49, 50, 55, 62, 68, 69, 74, 74],
            )
            + u * (r - l) * 0.39
        )
    if name.startswith("Arm"):
        U = (
            225
            + side
            * np.interp(
                V,
                [132, 153, 180, 202, 226, 250, 270, 300, 320],
                [66, 81, 88, 96, 106, 123, 132, 150, 157],
            )
            + u * (r - l) * 0.36
        )
    if name == "Head":
        U = 184 + (U - 184) * 0.975
    W = 927 - (U - 225)
    T = V.copy()
    if name == "Head":
        W = 927 - (U - 184) * 0.248
        T = Y
    if name.startswith("Leg"):
        W = (
            927
            - side
            * np.interp(V, [441, 470, 500, 530, 560, 605], [46, 50, 53, 62, 67, 74])
            - u * 19
        )
    if name.startswith("Arm"):
        W = (
            927
            - side
            * np.interp(
                V,
                [132, 167, 200, 234, 250, 274, 308, 320],
                [64, 81, 94, 110, 122, 135, 151, 154],
            )
            - u * 14
        )
    if name.startswith(("Glove", "Thumb")):
        W = 927 - side * 166 - u * 15
    if name.startswith("Cuff"):
        W = 927 - side * 155 - u * 12
    if name.startswith("Sock"):
        W = 927 - side * 75 - u * 12
    if mode == "shoe":
        W = 927 - side * 78 - u * 15
        T = np.minimum(V, 727)
    if mode == "satin":
        W = 927 - side * (50 + u * side * 39)
        T = np.clip(V, 330, 452)
    if name == "Body":
        W = 927 - u * (r - l) * 0.43
    if name == "Neck":
        W = 927 - u * 22
        T = np.maximum(V, 108)
    if mode == "waist":
        T = np.clip(V, 281, 318)
    if name.startswith("Ear"):
        W = 927 - side * 28 - u * 4
        T = Y
    if name.startswith(("Arm", "Cuff", "Thumb", "Glove")):
        X -= side * np.maximum(y - 190, 0) * 0.065
        h += np.maximum(y - 230, 0) * (0.14 if side < 0 else 0.08)
    if name.startswith(("Boot", "Leg", "Sock")):
        h -= side * np.clip((y - 445) / 230, 0, 1) * 28
        if name.startswith("Boot"):
            X += side * (h + side * 28) * 0.30
    if name == "Body":
        X += u * 5 * g(y - 252, 34)
        h += F * 6 * g(y - 253, 33)
    if name == "Head":
        h += 4 * g(v - 90, 10) * F
        Y -= F * 3
    if name.startswith("Ear"):
        # Outer helix, concha and soft lobe. Use portrait skin for ear colour.
        ear = np.sqrt(np.clip(1 - ((y - 77.5) / 11.51) ** 2, 0, 1))
        X[:] = 227 + side * 36.4 + u * 5.6 * ear + side * (76 - y) * 0.24
        Y[:] = y - 1.8
        h[:] = 8 + ear * (
            f * 6 + 2 * f * g(u - side * 0.53, 0.21) - 2 * f * g(y - 77, 4)
        )
        U[:] = 181 + side * 137 + u * 14 * ear
        V[:] = np.clip(280 + (y - 76) * 3.65, 241, 319)
        mode = "face"
    W, T = W + 0 * V, T + 0 * V
    for part in (face, body, kit):
        part.refine(name, X, Y, h, U, V, W, T, u, f, y)
    if name.startswith("Boot"):
        footwear.last(name, X, Y, h, u, f, y)
    if name.startswith("Sock"):
        X[:] = 225 + side * 76 + u * (22.6 - 0.22 * (y - 607))
        h[:] = -28 * side - 4 + f * (23 - 0.24 * (y - 607))
    if name.startswith("Leg"):
        mix = np.clip((y - 591) / 18, 0, 1)
        X[:] = X * (1 - mix) + mix * (225 + side * 76 + u * 18)
        h[:] = h * (1 - mix) + mix * (-28 * side - 4 + f * 18)
        V[:] = np.minimum(V, 601)
        T[:] = np.minimum(T, 605)
    if name == "Head":
        # Save the rings before forming the lower jaw. The neck continuation
        # uses the same longitudinal vertex lines, with no overlapping caps.
        global skull
        skull = (X, Y, h, U, V, W, T)
        return
    if name == "Neck":
        name, mode = "Head", "face"
        import neck

        X, Y, h, U, V, W, T = neck.join(skull, (X, Y, h, U, V, W, T), u, f)
        t = np.arange(len(X))
    uv = np.stack(
        [
            U / (768 if name == "Head" else 1152),
            1 - V / (512 if name == "Head" else 768),
        ],
        -1,
    )
    back = np.stack([(W + 0 * V) / 1152, 1 - T / 768], -1)
    xyz = np.stack([X - 225, -h, 734 - Y], -1) * 0.00265
    I = np.arange((len(t) - 1) * N)
    J = I - I % N + (I + 1) % N
    faces = np.stack([I, I + N, J + N, J], 1)
    rear = I % N >= N // 2
    coords = np.where(
        rear[:, None, None], back.reshape(-1, 2)[faces], uv.reshape(-1, 2)[faces]
    )
    parts.append((name, mode, xyz.reshape(-1, 3), faces, coords, rear, N))


loft(
    "Head",
    [
        (26, 168, 194, 5, 3),
        (34, 115, 232, 5, 24),
        (54, 62, 270, 4, 37),
        (80, 36, 322, 3, 46),
        (96, 26, 330, 4, 48),
        (125, 22, 314, 2, 45),
        (170, 18, 332, 0, 47),
        (224, 14, 337, 0, 48),
        (251, 38, 311, 1, 45),
        (310, 61, 304, 5, 41),
        (351, 78, 287, 10, 35),
        (383, 102, 262, 15, 28),
        (400, 130, 239, 17, 20),
        (411, 163, 214, 19, 10),
        (415, 178, 199, 20, 2),
    ],
    "face",
    160,
    2.7,
    0.94,
)
loft(
    "Neck",
    [
        (76, 201, 255, 3, 20),
        (108, 197, 256, 1, 30),
        (127, 175, 276, -6, 37),
        (143, 168, 284, -8, 25),
    ],
    N=160,
    step=0.8,
)
loft(
    "Body",
    [
        (110, 209, 244, -7, 24),
        (121, 180, 271, -6, 36),
        (132, 156, 294, -5, 42),
        (148, 143, 307, -4, 49),
        (177, 145, 306, 0, 53),
        (209, 149, 301, 0, 54),
        (233, 155, 296, 1, 52),
        (250, 156, 296, 4, 54),
        (273, 152, 300, 5, 56),
        (290, 160, 294, 4, 51),
    ],
    N=144,
    step=1.1,
)
loft(
    "Waist",
    [
        (284, 155, 297, 4, 55),
        (288, 151, 300, 5, 58),
        (303, 152, 299, 5, 58),
        (328, 148, 303, 3, 59),
        (336, 149, 302, 2, 58),
    ],
    "waist",
    144,
    0.7,
)


def pair(name, rows, mode="skin", **kw):
    for s in [-1, 1]:
        data = (
            rows if s < 0 else [(y, 450 - r, 450 - l, z, d) for y, l, r, z, d in rows]
        )
        loft(name + (".L" if s < 0 else ".R"), data, mode, **kw)


pair(
    "Ear",
    [
        (66, 190, 194, 4, 1),
        (70, 186, 200, 4, 6),
        (81, 188, 200, 6, 6),
        (89, 193, 198, 6, 2),
    ],
    N=40,
    step=0.8,
)
pair(
    "Arm",
    [
        (132, 153, 161, -5, 4),
        (138, 137, 170, -4, 16),
        (151, 124, 169, 0, 23),
        (168, 118, 159, 0, 26),
        (183, 116, 153, 0, 23),
        (199, 105, 151, -1, 23),
        (221, 96, 143, -5, 22),
        (233, 86, 134, -6, 20),
        (248, 76, 124, -6, 20),
        (265, 68, 117, -3, 21),
        (288, 60, 104, 2, 18),
        (307, 54, 90, 3, 15),
        (320, 55, 84, 4, 12),
    ],
    shrink=0.84,
)
pair(
    "Cuff",
    [
        (298, 61, 68, 5, 9),
        (303, 50, 83, 5, 19),
        (310, 46, 91, 6, 22),
        (330, 41, 82, 8, 22),
        (341, 44, 78, 9, 19),
    ],
    "leather",
    shrink=0.88,
)
pair(
    "Glove",
    [
        (331, 49, 72, 9, 14),
        (343, 39, 80, 11, 23),
        (366, 32, 83, 13, 30),
        (386, 31, 83, 14, 32),
        (403, 36, 82, 15, 26),
        (414, 48, 74, 14, 14),
        (416, 55, 66, 14, 4),
    ],
    "glove",
    step=0.9,
)
pair(
    "Thumb",
    [
        (356, 73, 78, 24, 3),
        (367, 69, 88, 30, 10),
        (384, 69, 92, 32, 13),
        (395, 75, 86, 33, 6),
        (397, 78, 83, 33, 2),
    ],
    "glove",
    N=48,
    step=1,
)
pair(
    "Shorts",
    [
        (326, 151, 226, 2, 52),
        (339, 143, 232, 2, 60),
        (366, 138, 235, 2, 62),
        (397, 133, 230, 1, 59),
        (431, 128, 222, 0, 56),
        (457, 123, 219, 0, 55),
        (464, 124, 218, 0, 54),
    ],
    "satin",
    step=1.3,
)
pair(
    "Leg",
    [
        (441, 143, 209, 0, 33),
        (471, 145, 205, 1, 32),
        (490, 143, 199, 5, 30),
        (508, 142, 194, 6, 27),
        (530, 132, 187, 0, 26),
        (553, 126, 189, -5, 31),
        (577, 126, 185, -7, 30),
        (603, 127, 174, -5, 23),
        (622, 131, 169, -3, 20),
    ],
    step=1.4,
)
pair(
    "Sock",
    [(607, 126, 171, -5, 22), (613, 126, 172, -5, 23), (638, 130, 168, -6, 20)],
    "cloth",
)
pair(
    "Boot",
    [
        (630, 128, 166, -5, 22),
        (641, 128, 167, -5, 23),
        (669, 130, 164, -6, 21),
        (687, 128, 165, -5, 23),
        (700, 122, 166, 4, 31),
        (713, 111, 166, 18, 46),
        (725, 109, 165, 21, 48),
        (732, 111, 155, 24, 43),
        (735, 117, 150, 32, 31),
    ],
    "shoe",
    step=1,
)
np.savez(
    "geometry.npz",
    **{
        str(i) + key: val
        for i, part in enumerate(parts)
        for key, val in zip("nmvfurk", part)
    }
)
