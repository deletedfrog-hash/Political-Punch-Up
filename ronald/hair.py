"""Swept forelock, broken crest and feathered sideburns on the sculpted head."""


def groom():
    shell = data["0v"].reshape(-1, 160, 3).copy()
    # Reshape the underlying crown so it rises above the part and falls to the
    # right, carrying the portrait UVs and all strand roots with it.
    r, c = np.indices(shell.shape[:2])
    x = shell[..., 0] / 0.105
    falloff = np.exp(-((r / 26.0) ** 2))
    tuft = np.exp(-(((r - 17.0) / 11.0) ** 2) - ((c - 61.0) / 18.0) ** 2)
    shell[..., 2] += (
        falloff * (-0.007 - 0.005 * x + 0.003 * np.sin(4 * x + 0.4) + 0.005 * x * x)
        + 0.005 * tuft
    )
    shell[..., 0] += 0.006 * tuft - 0.004 * falloff
    shell[..., 1] -= 0.005 * tuft
    head = b.data.objects["Head"].data
    head.vertices.foreach_set("co", shell.astype("f").ravel())
    head.update()

    def surface(row, col):
        i = np.floor(row).astype(int)
        j = np.floor(col).astype(int) % 160
        u = (row % 1)[:, None]
        v = (col % 1)[:, None]
        k = (j + 1) % 160
        return (1 - u) * ((1 - v) * shell[i, j] + v * shell[i, k]) + u * (
            (1 - v) * shell[i + 1, j] + v * shell[i + 1, k]
        )

    colors = [
        (0.23, 0.094, 0.032),
        (0.38, 0.171, 0.055),
        (0.57, 0.303, 0.115),
        (0.72, 0.48, 0.237),
        (0.84, 0.65, 0.413),
    ]
    fibres = [
        trim("Honey blond • %02d" % i, color, 0.00018) for i, color in enumerate(colors)
    ]
    t = np.linspace(0, 1, 28)
    arch = np.sin(np.pi * t)

    def bundle(row, col, width, depth, count, shade):
        for _ in range(count):
            wisp = rng.random() < 0.125
            index = int(np.clip(round(shade + rng.normal(0, 0.74)), 0, 4))
            rows = row + rng.uniform(-width, width) + rng.normal(0, 0.5) * np.sin(8 * t)
            cols = col + rng.uniform(-1.6, 1.6) + t * rng.normal(0, 1.5)
            rows = np.clip(rows, 0.01, len(shell) - 1.01)
            pts = surface(rows, cols)
            # Follow the local normal even when a guide passes over the part.
            dr = surface(rows + 0.005, cols) - surface(rows - 0.005, cols)
            dc = surface(rows, cols + 0.1) - surface(rows, cols - 0.1)
            normal = np.cross(dr, dc)
            normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
            lift = arch * (depth + rng.uniform(-0.0006, 0.0012)) - 0.00023
            if wisp:
                lift += t * t * rng.uniform(0.004, 0.012)
            path(fibres[index], pts + lift[:, None] * normal)

    # A broken part at the left temple and soft S-shaped overlapping locks.
    for i in range(28):
        f = i / 27.0
        col = rng.uniform(3, 17) + (55 + rng.uniform(-6, 8)) * t
        row = (
            5
            + 20 * f
            + (14 - 5 * f) * (1 - t) ** 3
            + 4 * t * t
            - 5 * arch
            + 2 * np.sin(7 * t + f * 3)
        )
        bundle(
            row,
            col,
            1.35,
            0.002 + (0.005 if i % 4 == 0 else 0.002) * rng.random(),
            15,
            2.6 - f,
        )
    for i in range(10):
        col = 34 + i * 1.6 + 32 * t
        row = 4 + i * 1.45 + 13 * t - 3 * arch
        bundle(row, col, 0.9, 0.004, 9, 2.7)
    for side, sign in [(0, 1), (80, -1)]:
        for i in range(17):
            col = side + sign * (rng.uniform(6, 10) - rng.uniform(14, 23) * t)
            row = 7 + 2.65 * i + 23 * t + 4 * np.sin(5 * t + i * 0.4)
            bundle(row, col, 1.55, rng.uniform(0.001, 0.0038), 12, 2.15)
        for i in range(8):
            col = side - sign * (rng.uniform(4, 22) + 10 * t + 4 * arch)
            row = 37 + 4 * i + 30 * t
            bundle(row, col, 2, 0.0022, 8, 2.35)


groom()
