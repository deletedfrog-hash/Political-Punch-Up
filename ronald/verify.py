import bpy as b
from mathutils import Vector
from math import radians, sin, cos

s = b.context.scene
meshes = [o for o in s.objects if o.type == "MESH" and o.name != "Studio sweep"]
assert len(meshes) == 22
assert all(not o.data.validate(verbose=True) for o in meshes)
packed = [i for i in b.data.images if i.packed_file]
assert len(packed) == 2
print("Checked", len(meshes), "meshes and", len(packed), "packed images", flush=True)
a = radians(37)
s.camera.location = (4 * sin(a), -4 * cos(a), 1.02)
s.camera.rotation_euler = (
    (Vector((0, 0, 0.95)) - s.camera.location).to_track_quat("-Z", "Y").to_euler()
)
s.objects["Studio sweep"].rotation_euler.z = a
s.render.resolution_percentage = 42
s.cycles.samples = 24
s.render.filepath = "//angle.png"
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
s.render.resolution_percentage = 52
s.cycles.samples = 32
s.render.filepath = "//portrait-render.png"
b.ops.render.render(write_still=True)
