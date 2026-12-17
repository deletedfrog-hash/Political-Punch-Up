import bpy as b
s=b.context.scene
images=[i for i in b.data.images if i.source=='FILE' and i.users]
print('Packed',[(i.name,i.packed_file is not None) for i in images])
assert all(i.packed_file for i in images)
print('Meshes',sum(o.type=='MESH' for o in s.objects))
assert 'Cuff embroidery' not in s.objects and 'Head' in s.objects
assert all(not o.data.validate() for o in s.objects if o.type=='MESH')
print('Checks passed')
