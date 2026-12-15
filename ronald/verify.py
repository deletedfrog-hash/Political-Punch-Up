import bpy as b
from mathutils import Vector
from math import radians, sin, cos

s = b.context.scene
meshes = [o for o in s.objects if o.type == "MESH" and o.name != "Studio sweep"]
assert len([o for o in meshes if not o.name.startswith("Patch ")]) == 21
for o in meshes:
    if o.name.startswith(("Boot", "Cuff", "Thumb", "Glove", "Sock")):
        assert all(
            n.type != "TEX_IMAGE" for m in o.data.materials for n in m.node_tree.nodes
        )

assert all(not o.data.validate(verbose=True) for o in meshes)
packed = [i for i in b.data.images if i.packed_file]
assert len(packed) == 2
print("Checked", len(meshes), "meshes and", len(packed), "packed images", flush=True)
import os

if os.getenv("KIT_ONLY"):
    s.render.resolution_y = 1024
a = radians(29)
s.camera.location = (4 * sin(a), -4 * cos(a), 1.02)
s.camera.rotation_euler = (
    (Vector((0, 0, 0.95)) - s.camera.location).to_track_quat("-Z", "Y").to_euler()
)
s.objects["Studio sweep"].rotation_euler.z = a
s.render.resolution_percentage = 38
s.cycles.samples = 20
s.render.filepath = "//angle.png"
if not os.getenv("KIT_ONLY"):
    b.ops.render.render(write_still=True)

# Frame the eye openings and hairline independently of the full-body view.
a = radians(-12)
s.camera.location = (4 * sin(a), -4 * cos(a), 1.72)
s.camera.rotation_euler = (
    (Vector((0, 0, 1.785)) - s.camera.location).to_track_quat("-Z", "Y").to_euler()
)
s.objects["Studio sweep"].rotation_euler.z = a
s.camera.data.ortho_scale = 0.455
s.render.resolution_y = 1024
s.render.resolution_percentage = 49
s.cycles.samples = 28
s.render.filepath = "//portrait-render.png"
if not os.getenv("KIT_ONLY"):
    b.ops.render.render(write_still=True)

# Separate lens positions expose the fist, ankle patch and sole profile.
for label, target, yaw, width, lift in [
    ("glove", (-0.32, -0.17, 1.0), -9, 0.39, 0.36),
    ("palm", (-0.32, -0.17, 0.96), 128, 0.36, 0.14),
]:
    if label == "palm":
        # Isolate the inside of the left glove so the torso cannot obscure it.
        for o in meshes:
            o.hide_render = o.name not in ("Arm.L","Thumb.L","Glove.L","Cuff.L")
    target = Vector(target)
    a = radians(yaw)
    s.camera.location = target + Vector((4 * sin(a), -4 * cos(a), lift))
    s.camera.rotation_euler = (
        (target - s.camera.location).to_track_quat("-Z", "Y").to_euler()
    )
    s.camera.data.ortho_scale = width
    s.objects["Studio sweep"].rotation_euler.z = a
    s.render.resolution_percentage = 40
    s.cycles.samples = 18
    s.render.filepath = "//" + label + ".png"
    b.ops.render.render(write_still=True)
