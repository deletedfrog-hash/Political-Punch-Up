import bpy as b, numpy as np, os, math, sys
from mathutils import Vector

b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
cache = {}


def mat(mode, face=False):
    key = mode + (" portrait" if face else "")
    if key in cache:
        return cache[key]
    m = b.data.materials.new(key)
    m.use_nodes = True
    cache[key] = m
    n = m.node_tree.nodes
    link = m.node_tree.links.new
    p = n.get("Principled BSDF")
    tex = n.new("ShaderNodeTexImage")
    tex.image = b.data.images.load(
        os.path.abspath("portrait.png" if face else "study.png"), check_existing=True
    )
    tex.location = (-850, 300)
    link(tex.outputs[0], p.inputs["Base Color"])
    r = dict(
        glove=0.28,
        leather=0.32,
        waist=0.34,
        satin=0.35,
        shoe=0.37,
        cloth=0.62,
        skin=0.49,
        face=0.46,
    )[mode]
    p.inputs["Roughness"].default_value = r
    if mode in ("leather", "glove", "shoe"):
        p.inputs["Coat Weight"].default_value = 0.15
    if mode in ("satin", "waist"):
        p.inputs["Sheen Weight"].default_value = 0.22
    noise = n.new("ShaderNodeTexNoise")
    noise.location = (-800, -350)
    noise.inputs["Scale"].default_value = 660
    noise.inputs["Detail"].default_value = 2
    co = n.new("ShaderNodeTexCoord")
    co.location = (-1100, -400)
    link(co.outputs["Object"], noise.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.location = (-330, -380)
    bump.inputs["Distance"].default_value = 0.00038
    bump.inputs["Strength"].default_value = 0.25
    link(noise.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], p.inputs["Normal"])
    ran = n.new("ShaderNodeMapRange")
    ran.location = (-550, -50)
    ran.inputs[3].default_value = r - 0.14
    ran.inputs[4].default_value = r + 0.14
    link(noise.outputs[0], ran.inputs[0])
    link(ran.outputs[0], p.inputs["Roughness"])
    return m


data = np.load("geometry.npz")
for i in range(len(data.files) // 7):
    name, mode, v, f, uv, rear, k = [data[str(i) + c] for c in "nmvfurk"]
    name = str(name)
    mode = str(mode)
    k = int(k)
    me = b.data.meshes.new(name)
    o = b.data.objects.new(name, me)
    s.collection.objects.link(o)
    me.from_pydata(
        v.tolist(),
        [],
        f.tolist() + [list(range(k)), list(reversed(range(len(v) - k, len(v))))],
    )
    me.materials.append(mat(mode))
    if mode == "face":
        me.materials.append(mat(mode, True))
        me.polygons.foreach_set("material_index", np.r_[~rear, True, True].astype("i"))
    me.polygons.foreach_set("use_smooth", np.ones(len(f) + 2, dtype=bool))
    layer = me.uv_layers.new()
    coords = np.vstack(
        [uv.reshape(-1, 2), np.tile(uv[0, 0], (k, 1)), np.tile(uv[-k, 1], (k, 1))]
    )
    layer.data.foreach_set("uv", coords.astype("f").ravel())
    me.update()


def aim(o, z=0.95):
    o.rotation_euler = (
        (Vector((0, 0, z)) - o.location).to_track_quat("-Z", "Y").to_euler()
    )


# Sweep fine fibres over the shell, following the crown curvature.
rng = np.random.default_rng(51)


def trim(label, color, radius):
    cu = b.data.curves.new(label, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 0
    cu.resolution_u = 2
    ob = b.data.objects.new(label, cu)
    s.collection.objects.link(ob)
    matl = b.data.materials.new(label)
    matl.diffuse_color = (*color, 1)
    cu.materials.append(matl)
    return cu


def path(cu, pts, closed=False):
    line = cu.splines.new("POLY")
    line.points.add(len(pts) - 1)
    line.use_cyclic_u = closed
    line.points.foreach_set(
        "co", np.column_stack([pts, np.ones(len(pts))]).astype("f").ravel()
    )
    if not closed:
        line.points.foreach_set("radius", np.linspace(1, 0.1, len(pts)).astype("f"))


shell = data["0v"].reshape(-1, 160, 3)


def point(row, col):
    i = row.astype(int)
    j = col.astype(int) % 160
    u = (row - i)[:, None]
    v = (col % 1)[:, None]
    return (1 - u) * ((1 - v) * shell[i, j] + v * shell[i, (j + 1) % 160]) + u * (
        (1 - v) * shell[i + 1, j] + v * shell[i + 1, (j + 1) % 160]
    )


t = np.linspace(0, 1, 32)
for col in [
    (0.28, 0.125, 0.045),
    (0.49, 0.27, 0.12),
    (0.75, 0.52, 0.26),
    (0.89, 0.71, 0.43),
]:
    cu = trim("Swept hair", col, 0.00035)
    for j in range(135):
        start = rng.uniform(3, 34)
        end = rng.uniform(43, 79)
        row = rng.uniform(3, 19) + rng.uniform(4, 13) * (1 - t) ** 2 + 3 * np.sin(6 * t)
        pts = point(row, start + (end - start) * t)
        lift = rng.uniform(0.001, 0.006) * np.sin(np.pi * t)
        pts[:, 2] += lift
        pts[:, 1] -= lift
        path(cu, pts)
    for side in [0, 80]:
        for j in range(75):
            pts = point(
                rng.uniform(14, 28) + t * rng.uniform(18, 36),
                side + (1 if side == 0 else -1) * (rng.uniform(2, 10) - t * 16),
            )
            pts[:, 0] += (
                (-1 if side == 0 else 1)
                * rng.uniform(0.001, 0.004)
                * np.sin(t * math.pi)
            )
            path(cu, pts)
gold = trim("Hem cord", (0.76, 0.36, 0.035), 0.0019)
red = trim("Cuff welting", (0.25, 0.004, 0.004), 0.0013)
for i in range(len(data.files) // 7):
    name = str(data[str(i) + "n"])
    if name.startswith(("Shorts", "Cuff")):
        rings = data[str(i) + "v"].reshape(-1, 96, 3)
        for row in ([-2, -6] if name.startswith("Shorts") else [3, -3]):
            path(gold if name.startswith("Shorts") else red, rings[row], True)
s.world = b.data.worlds.new("Charcoal")
s.world.color = (0.062, 0.062, 0.072)
arc = (
    [(-8, -0.004)]
    + [
        (1 + 1.7 * math.sin(a), 1.696 - 1.7 * math.cos(a))
        for a in np.linspace(0, math.pi / 2, 48)
    ]
    + [(2.7, 9)]
)
me = b.data.meshes.new("Sweep")
me.from_pydata(
    [(x, y, z) for y, z in arc for x in (-12, 12)],
    [],
    [(i, i + 1, i + 3, i + 2) for i in range(0, len(arc) * 2 - 2, 2)],
)
floor = b.data.objects.new("Studio sweep", me)
s.collection.objects.link(floor)
for poly in me.polygons:
    poly.use_smooth = True

m = b.data.materials.new("Slate")
m.diffuse_color = (0.037, 0.037, 0.046, 1)
floor.data.materials.append(m)
for pos, en, size, c in [
    ((-2, -3, 3.5), 250, 1.8, (1, 0.89, 0.8)),
    ((2, -2, 2), 75, 2, (0.8, 0.86, 1)),
    ((1, 1.2, 3), 155, 1.5, (1, 0.9, 0.81)),
]:
    b.ops.object.light_add(type="AREA", location=pos)
    o = b.context.object
    o.data.energy = en
    o.data.size = size
    o.data.color = c
    aim(o)
b.ops.object.camera_add()
cam = s.camera = b.context.object
cam.data.type = "ORTHO"
cam.data.ortho_scale = 2.06
s.render.engine = "CYCLES"
s.cycles.use_denoising = False
s.cycles.max_bounces = 1
s.cycles.sample_clamp_indirect = 1.2
s.cycles.adaptive_threshold = 0.06
s.cycles.samples = int(os.getenv("SPP", "4"))
s.render.resolution_x = 1024
s.render.resolution_y = 1536
s.render.resolution_percentage = int(os.getenv("SIZE", "42"))
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
for angle in sys.argv[sys.argv.index("--") + 1 :]:
    a = math.radians(float(angle))
    cam.location = (4 * math.sin(a), -4 * math.cos(a), 0.97)
    aim(cam)
    floor.rotation_euler.z = a
    s.render.filepath = os.path.abspath("view" + angle + ".png")
    if os.getenv("SAVE") and angle == sys.argv[sys.argv.index("--") + 1]:
        b.ops.file.pack_all()
        b.ops.wm.save_as_mainfile(
            filepath=os.path.abspath("Ronald.blend"), compress=True
        )
    b.ops.render.render(write_still=True)
