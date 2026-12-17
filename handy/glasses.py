import bpy as b, math, os, numpy as np
from mathutils import Vector
s=b.context.scene
frames=b.data.collections.new('Eyewear')
s.collection.children.link(frames)
def material(name,c,r=.42):
 m=b.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
 return m
def assign(o,m):
 o.data.materials.clear();o.data.materials.append(m)
# Eyewear
ink=material('Acetate',(.012,.006,.005),.23)
gold=material('Champagne',(.91,.49,.075),.31)
def tube(name,pts,radius,mat,closed=False):
 cu=b.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=radius;cu.bevel_resolution=3
 l=cu.splines.new('POLY');l.points.add(len(pts)-1);l.use_cyclic_u=closed
 for point,xyz in zip(l.points,pts):point.co=(*xyz,1)
 o=b.data.objects.new(name,cu);frames.objects.link(o);assign(o,mat)
def power(t):return np.sign(t)*abs(t)**.65
for j in [-1,1]:
 def rim(t):
  X=j*(.040+.032*power(np.cos(t)))
  return X,-.153+2.4*X**2,1.796+.022*power(np.sin(t))
 tube('Acetate rim',[rim(t) for t in np.linspace(0,2*math.pi,96,endpoint=False)],.00155,ink,True)
 tube('Brow',[rim(t) for t in np.linspace(.42,2.72,40)],.0032,ink)
 tube('Temple',[(j*x1,y1,z1) for x1,y1,z1 in [(.068,-.142,1.811),(.087,-.135,1.811),(.101,-.061,1.811),(.103,-.021,1.812),(.101,.002,1.793)]],.0034,ink)
tube('Bridge',[(t,-.153,1.808-.004*(t/.011)**2) for t in np.linspace(-.011,.011,30)],.003,ink)
s.cycles.samples=16
s.render.filepath='//boxing.png'
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Handy.blend'),compress=True)
cam=s.camera
cam.data.ortho_scale=.44
cam.location=(0,-4,1.79)
cam.rotation_euler=(Vector((0,0,1.75))-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.resolution_x=s.render.resolution_y=530
s.render.filepath='//fit.png'
b.ops.render.render(write_still=True)
