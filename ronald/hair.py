"""Swept forelock, broken crest and feathered sideburns on the sculpted head."""


def groom():
    shell = data["0v"].reshape(-1, 160, 3).copy()
    # Reshape the underlying crown so it rises above the part and falls to the
    # right, carrying the portrait UVs and all strand roots with it.
    r, c = np.indices(shell.shape[:2])
    x = shell[..., 0] / 0.105
    # Smooth the old pinched central summit. Keep a nearly horizontal
    # tangent on the crown and asymmetric soft ridges along the parting.
    theta = c * (np.pi / 80.0)
    front = np.maximum(0, np.sin(theta))
    crown = np.exp(-((r / 17.0) ** 2))
    shell[..., 2] -= 0.00795 * front * crown
    shell[..., 2] += (0.0015 - 0.005 * x - 0.0045 * x * x) * np.exp(-((r / 22.0) ** 2))
    quiff = np.exp(-(((r - 21) / 11.0) ** 2)) * front**2
    shell[..., 2] += quiff * (
        0.0045 * np.cos(4 * x - 0.6) + 0.0016 * np.sin(8 * x + 0.25)
    )
    shell[..., 0] -= 0.005 * crown
    shell[..., 1] += 0.010 * quiff
    # Tuck the bulky outside corner and carry the temple into the ear.
    temples = np.exp(-(((r - 43) / 23.0) ** 2)) * np.cos(theta) ** 6
    shell[..., 0] += x * temples * (0.003 + 0.0018 * np.cos(0.45 * r + theta))
    shell[..., 0] -= x * 0.004 * np.exp(-(((r - 26) / 10.0) ** 2))
    # Relax the side profile without losing face landmarks or the part.
    mask = np.clip((65.0 - r) / 28.0, 0.0, 1.0)[..., None]
    for _ in range(7):
        smooth = 0.25 * (shell[:-2] + shell[2:] - 2 * shell[1:-1])
        shell[1:-1] += smooth * mask[1:-1]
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
    for i in range(24):
        f = i / 23.0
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
            13,
            2.6 - f,
        )
    for i in range(10):
        col = 34 + i * 1.6 + 32 * t
        row = 4 + i * 1.45 + 13 * t - 3 * arch
        bundle(row, col, 0.9, 0.004, 9, 2.7)
    # Scalloped fringe. Vary the end of each lock to feather the root
    # boundary and avoid a continuous horizontal band above the brow.
    for i in range(15):
        f = i / 14.0
        col = 6 + 35 * f + t * (24 + 7 * np.cos(7 * f))
        row = (
            31
            - 9 * f
            + 6 * np.sin(f * 6 + 1.25)
            - 6 * arch
            + (1 + 5 * f) * t
            + rng.uniform(-2, 2)
        )
        bundle(
            row, col, 1.45, rng.uniform(0.002, 0.0045), 8, 2.05 + 0.6 * np.sin(f * 7)
        )
    for side, sign in [(0, 1), (80, -1)]:
        for i in range(9):
            # Short waves behind the edge of the forehead.
            f = i / 8.0
            col = side + sign * (rng.uniform(9, 15) - 20 * t - 4 * f)
            row = 29 + 26 * f + 10 * t - 2.5 * np.sin(6 * t + 2 * f)
            bundle(row, col, 1.8, rng.uniform(0.0015, 0.0045), 7, 2.3)
        for i in range(17):
            col = side + sign * (rng.uniform(6, 10) - rng.uniform(14, 23) * t)
            row = 7 + 2.65 * i + 23 * t + 4 * np.sin(5 * t + i * 0.4)
            bundle(row, col, 1.55, rng.uniform(0.001, 0.0038), 12, 2.15)
        for i in range(8):
            col = side - sign * (rng.uniform(4, 22) + 10 * t + 4 * arch)
            row = 37 + 4 * i + 30 * t
            bundle(row, col, 2, 0.0022, 8, 2.35)


groom()
