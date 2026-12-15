"""Surface-mounted boot and glove details. Coordinates follow the actual mesh rings."""


def leather(name, color, rough):
    m = b.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    n = m.node_tree.nodes.new("ShaderNodeTexNoise")
    n.location = (-620, -180)
    n.inputs["Scale"].default_value = 150
    bump = m.node_tree.nodes.new("ShaderNodeBump")
    bump.location = (-360, -180)
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.00019
    m.node_tree.links.new(n.outputs[0], bump.inputs["Height"])
    m.node_tree.links.new(bump.outputs[0], p.inputs["Normal"])
    return m


white = (0.83, 0.74, 0.62)
blue = (0.009, 0.035, 0.16)
scarlet = (0.43, 0.008, 0.013)
pal = [
    leather("Boot leather • ivory", white, 0.38),
    leather("Navy applique", blue, 0.32),
    leather("Red welt", scarlet, 0.32),
    leather("Tread", (0.012, 0.009, 0.008), 0.67),
]
ivory = trim("Rolled edge", white, 0.0013)
thread = trim("Waxed thread", (0.52, 0.38, 0.23), 0.00045)
metal = trim("Brass eyelets", (0.36, 0.2, 0.07), 0.001)
sole = trim("Sole piping", scarlet, 0.0023)
stitch = trim("Oxblood seam", (0.105, 0.002, 0.003), 0.00078)
lace = trim("Flat woven lace", (0.93, 0.8, 0.65), 0.0022)


def cord(cu, pts, loop=False):
    path(cu, pts, loop)
    cu.splines[-1].points.foreach_set("radius", np.ones(len(pts), dtype="f"))


def surface(row, col, lift=0.001):
    r, c = np.broadcast_arrays(np.array(row, dtype=float), np.array(col, dtype=float))
    r = np.clip(r, 0, len(rings) - 1.001)

    def pos(r, c):
        r = np.clip(r, 0, len(rings) - 1.001)
        i = r.astype(int)
        j = np.floor(c).astype(int) % 96
        v = (c % 1)[..., None]
        a = (r - i)[..., None]
        k = (j + 1) % 96
        return (1 - a) * ((1 - v) * rings[i, j] + v * rings[i, k]) + a * (
            (1 - v) * rings[i + 1, j] + v * rings[i + 1, k]
        )

    normal = np.cross(
        pos(r + 0.1, c) - pos(r - 0.1, c), pos(r, c + 0.1) - pos(r, c - 0.1)
    )
    return pos(r, c) + np.asarray(lift)[..., None] * normal / np.maximum(
        np.linalg.norm(normal, axis=-1, keepdims=True), 1e-10
    )


# Solid pigments only. There is no photographic lighting in the kit.
oxblood = leather("Punch red", (0.41, 0.005, 0.009), 0.57)
oxblood.node_tree.nodes.get("Principled BSDF").inputs[
    "Specular IOR Level"
].default_value = 0.095
letters = trim("Cuff embroidery", (0.92, 0.84, 0.71), 0.00265)


def applique(name, material, rows, cols):
    pts = surface(rows, cols, 0.00062)
    width = pts.shape[1]
    faces = []
    for a in range(len(pts) - 1):
        for j in range(width - 1):
            k = a * width + j
            faces.append((k, k + width, k + width + 1, k + 1))
    m = b.data.meshes.new(name)
    m.from_pydata(pts.reshape(-1, 3).tolist(), [], faces)
    ob = b.data.objects.new("Patch " + name, m)
    s.collection.objects.link(ob)
    m.materials.append(material)
    m.polygons.foreach_set("use_smooth", np.ones(len(faces), dtype=bool))
    m.update()


def badge(row, col, rx, ry, material):
    a = np.linspace(0, 2 * np.pi, 11)
    r = np.where(np.arange(11) % 2 == 0, 1, 0.43)
    t = np.linspace(0, 10, 101)
    x = np.interp(t, np.arange(11), r * np.sin(a))
    z = np.interp(t, np.arange(11), r * np.cos(a))
    scale = np.linspace(0.0001, 1, 11)[:, None]
    applique("Star", material, row - ry * scale * z, col + rx * scale * x)


def label():
    strokes = [
        [[0, 0, 1, 0], [0.5, 0, 0.5, 1]],
        [[0, 0, 0, 1], [1, 0, 1, 1], [0, 0.5, 1, 0.5]],
        [[0, 0, 0, 0.85, 0.2, 1, 0.8, 1, 1, 0.85, 1, 0]],
        [[0, 1, 0, 0, 0.5, 0.54, 1, 0, 1, 1]],
        [[0, 1, 0, 0, 0.8, 0, 1, 0.15, 1, 0.4, 0.8, 0.55, 0, 0.55]],
    ]
    for i, glyph in enumerate(strokes):
        for line in glyph:
            x, y = np.array(line).reshape(-1, 2).T
            t = np.linspace(0, len(x) - 1, len(x) * 8)
            r = 8 + np.interp(t, np.arange(len(y)), y) * 11
            c = 24 + (i - 2) * 5.85 + 3.75 * (np.interp(t, np.arange(len(x)), x) - 0.5)
            cord(letters, surface(r, c, 0.00095))


for i in range(len(data.files) // 7):
    name = str(data[str(i) + "n"])
    if not name.startswith(("Boot", "Glove", "Cuff", "Thumb", "Sock")):
        continue
    me = b.data.objects[name].data
    me.materials.clear()
    if name.startswith(("Glove", "Cuff", "Thumb")):
        me.materials.append(oxblood)
        if name.startswith("Thumb"):
            continue
    if name.startswith("Sock"):
        for m in pal[:3]:
            me.materials.append(m)
        row = np.arange(len(me.polygons) - 2) // 96
        me.polygons.foreach_set(
            "material_index",
            np.r_[
                np.where(
                    (row >= 4) & (row < 7), 1, np.where((row >= 8) & (row < 11), 2, 0)
                ),
                0,
                0,
            ].astype("i"),
        )
        continue
    rings = data[str(i) + "v"].reshape(-1, 96, 3)
    side = 1 if name.endswith("R") else -1
    if name.startswith("Cuff"):
        label()
        for row in [5, len(rings) - 6]:
            cord(ivory, surface(row, np.arange(96), 0.0005), True)
        continue
    if name.startswith("Glove"):
        for col in [13, 24, 35]:
            badge(23, col, 3.6, 6.4, pal[0])
        for col in [1, 47]:
            cord(stitch, surface(np.arange(13, len(rings) - 4), col, 0.0003))
        continue
    me = b.data.objects[name].data
    me.materials.clear()
    for m in pal:
        me.materials.append(m)
    # Two diagonal inset bands and a five-point ankle badge on both sides.
    r, c = np.indices((len(rings) - 1, 96))
    idx = np.zeros_like(r)
    for edge, sign in [(0, 1), (48, -1)]:
        badge(32, edge, 8.6, 11.7, pal[1])
        a = np.linspace(0, 1, 47)[:, None]
        for offset, material in [(-2.25, pal[1]), (2.25, pal[2])]:
            rows = 64 + 29 * a
            cols = edge + sign * (-6 + 15 * a + offset) + np.linspace(-1.68, 1.68, 9)
            applique("Side stripe", material, rows, cols)
    idx[r >= len(rings) - 10] = 2
    idx[r >= len(rings) - 5] = 3
    me.polygons.foreach_set("material_index", np.r_[idx.ravel(), 0, 3].astype("i"))
    for row, cu in [
        (2, ivory),
        (6, thread),
        (len(rings) - 10, sole),
        (len(rings) - 13, thread),
    ]:
        cord(cu, surface(row, np.arange(96), 0.00085), True)
    levels = np.linspace(7, 78, 11)
    for direction in [-1, 1]:
        for col in (16, 32) if direction == 1 else (62, 82):
            cord(
                ivory if direction == 1 else thread,
                surface(np.arange(4, 82), col, 0.0008),
            )
        for level in levels:
            t = np.linspace(0, 2 * np.pi, 20, endpoint=False)
            cord(
                metal,
                surface(
                    level + 1.6 * np.cos(t),
                    24 + direction * 5.7 + 1.25 * np.sin(t),
                    0.001,
                ),
                True,
            )
        for j, (low, high) in enumerate(zip(levels, levels[1:])):
            t = np.linspace(0, 1, 36)
            cord(
                lace,
                surface(
                    low + (high - low) * t,
                    24 + direction * (t - 0.5) * 11.4,
                    0.001
                    + 0.003 * np.sin(t * np.pi) * (1 + 0.72 * direction * (-1) ** j),
                ),
            )
    cord(
        ivory,
        surface(
            80 + 6 * np.cos(np.linspace(-1.5, 1.5, 72)), np.linspace(11, 37, 72), 0.0008
        ),
    )
