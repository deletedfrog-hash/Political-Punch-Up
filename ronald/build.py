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
    if mode == "face":
        p.inputs["Specular IOR Level"].default_value = 0.17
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


exec(compile(open("hair.py").read(), "hair.py", "exec"))
gold = trim("Hem cord", (0.76, 0.36, 0.035), 0.0019)
red = trim("Cuff welting", (0.25, 0.004, 0.004), 0.0013)
for i in range(len(data.files) // 7):
    name = str(data[str(i) + "n"])
    if name.startswith(("Shorts", "Cuff")):
        rings = data[str(i) + "v"].reshape(-1, 96, 3)
        for row in ([-2, -6] if name.startswith("Shorts") else [3, -3]):
            path(gold if name.startswith("Shorts") else red, rings[row], True)
# Raised cross-lacing follows the surface after foot rotation.
lace = trim("Ivory cotton laces", (0.82, 0.72, 0.57), 0.00148)
for i in range(len(data.files) // 7):
    if not str(data[str(i) + "n"]).startswith("Boot"):
        continue
    boot = data[str(i) + "v"].reshape(-1, 96, 3)
    levels = np.linspace(5, len(boot) - 23, 10)
    for j, (l, r) in enumerate(zip(levels, levels[1:])):
        for side in [-1, 1]:
            tt = np.linspace(0, 1, 25)
            row = l + (r - l) * tt
            col = 24 + side * (tt - 0.5) * 11
            ix = row.astype(int)
            iy = col.astype(int)
            fy = (col - iy)[:, None]
            fx = (row - ix)[:, None]
            a = boot[ix, iy] * (1 - fy) + boot[ix, iy + 1] * fy
            c = boot[ix + 1, iy] * (1 - fy) + boot[ix + 1, iy + 1] * fy
            pts = a * (1 - fx) + c * fx
            pts[:, 1] -= 0.002 + (0.0016 * side) * np.sin(tt * math.pi)
            pts[:, 2] += 0.001 * tt
            path(lace, pts)
            lace.splines[-1].points.foreach_set("radius", np.ones(len(tt), dtype="f"))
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
# Shaded floor fades into an unlit slate cyclorama.
m.use_nodes = True
nodes = m.node_tree.nodes
link = m.node_tree.links.new


def node(kind, x, y):
    n = nodes.new(kind)
    n.location = (x, y)
    return n


pos = node("ShaderNodeNewGeometry", -1100, 0)
sep = node("ShaderNodeSeparateXYZ", -890, 100)
link(pos.outputs["Position"], sep.inputs[0])
fade = node("ShaderNodeMapRange", -660, 220)
fade.inputs[1].default_value = 0.0
fade.inputs[2].default_value = 0.21
link(sep.outputs["Z"], fade.inputs[0])
em = node("ShaderNodeEmission", -220, 350)
em.inputs[0].default_value = (0.046, 0.046, 0.055, 1)
mix = node("ShaderNodeMixShader", 210, 270)
link(fade.outputs[0], mix.inputs[0])
link(nodes.get("Principled BSDF").outputs[0], mix.inputs[1])
link(em.outputs[0], mix.inputs[2])
link(mix.outputs[0], nodes.get("Material Output").inputs[0])
m.cycles.emission_sampling = "NONE"

for pos, en, size, c in [
    ((-2.5, -2.5, 3.45), 234, 1.5, (1, 0.89, 0.8)),
    ((1.6, -2.4, 2.05), 83, 2.1, (0.8, 0.86, 1)),
    ((1, 1.25, 3), 205, 1.15, (1, 0.9, 0.81)),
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
    if os.getenv("DETAIL"):
        cam.data.ortho_scale = 0.48
        cam.location.z = 1.72
        aim(cam, 1.79)
        s.render.resolution_y = 1024
    s.render.filepath = os.path.abspath(os.getenv("LABEL", "view") + angle + ".png")
    if os.getenv("SAVE") and angle == sys.argv[sys.argv.index("--") + 1]:
        b.ops.file.pack_all()
        b.ops.wm.save_as_mainfile(
            filepath=os.path.abspath("Ronald.blend"), compress=True
        )
    b.ops.render.render(write_still=True)
