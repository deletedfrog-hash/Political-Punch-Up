# Run with Blender 4.3.2 -b Ronald.blend -P handy.py
import bpy as b, numpy as np, math, os
from mathutils import Vector
s=b.context.scene
O=b.data.objects
def material(name,c,r=.42):
 m=b.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
 return m
def assign(o,m):
 o.data.materials.clear();o.data.materials.append(m)
for o in list(O):
 if o.name.startswith('Honey'):
  i=int(o.name[-1]);o.name='Chestnut sweep '+str(i)
  assign(o,material(o.name,np.array([.032,.016,.010])*[.35,.6,1,1.5,2][i]))
  o.scale=(.94,.97,.88);o.location.z=.214
 if o.name.startswith('Patch'):b.data.objects.remove(o,do_unlink=True)
for n in ['Ear.L','Ear.R']:
 O[n].location.z=.026;O[n].scale.x=.97
head=O['Head'];me=head.data
a=np.array([v.co[:] for v in me.vertices])
x,y,z=a.T
def sat(t):return np.clip(t,0,1)
def g(t):return np.exp(-t*t)
v=113+(1.806-z)/.00143
u=x/.00152
q=abs(u)
def bump(cx,cy,w,h):return g((q-cx)/w)*g((v-cy)/h)
# Rebuild the front surface in portrait space
w=sat((z-1.666)/.035)*sat((1.887-z)/.03)
x-=.002*w
x*=1-.055*w-.06*g((v-164)/24)
d=.133-.000009*q*q+.006*bump(26,101,22,7)-.010*bump(26,114,17,9)+.009*bump(32,133,16,14)
d+=.021*bump(0,124,7,23)+.028*bump(0,139,9,7)+.013*bump(11,142,5,4)
d+=.012*bump(0,161,24,16)+.005*bump(0,162,21,2)+.006*bump(0,168,19,3)-.004*bump(0,165,21,1.5)
d+=.017*bump(0,188,18,10)-.004*g((q-17-.42*(v-145))/2)*g((v-155)/15)
f=w*sat((-y-.034)/.055)
y[:]=y*(1-f)-d*f
me.vertices.foreach_set('co',a.astype('f').ravel());me.update()
m=material('Handy • portrait',(.47,.22,.126),.54);assign(head,m)
nt=m.node_tree;n=nt.nodes;link=nt.links.new
p=n.get('Principled BSDF')
uv=me.uv_layers.new(name='Portrait')
idx=np.array([l.vertex_index for l in me.loops])
U=(x/.00146+117+.06*(v-113))/250
V=1-(v-.052*u)/333
uv.data.foreach_set('uv',np.stack([U,V],1)[idx].astype('f').ravel())
mask=me.attributes.new('Projection', 'FLOAT','POINT')
mask.data.foreach_set('value',(sat((-y-.042)/.05)*sat((59-q)/10)*sat((207-v)/12)*sat((v-45)/10)).astype('f'))
t=n.new('ShaderNodeTexImage');t.image=b.data.images.load(os.path.abspath('ref.jpg'));t.image.pack()
coord=n.new('ShaderNodeUVMap');coord.uv_map='Portrait';link(coord.outputs[0],t.inputs[0])
attr=n.new('ShaderNodeAttribute');attr.attribute_name='Projection'
mix=n.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.54,.25,.135,1)
link(attr.outputs['Fac'],mix.inputs[0]);link(t.outputs[0],mix.inputs[2])
mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.inputs[2].default_value=(.83,.69,.57,1)
link(mix.outputs[0],mul.inputs[1]);link(mul.outputs[0],p.inputs[0])
noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=195
bn=n.new('ShaderNodeBump');bn.inputs['Distance'].default_value=.00032;bn.inputs['Strength'].default_value=.28
link(noise.outputs[0],bn.inputs['Height']);link(bn.outputs[0],p.inputs['Normal'])
# KIT
cam=s.camera
s.cycles.samples=int(os.getenv('SPP','3'));s.cycles.use_denoising=False
s.render.resolution_percentage=100
for angle in os.getenv('VIEWS','0').split(','):
 full=angle.startswith('F');r=math.radians(int(angle.strip('F')))
 target=Vector((0,0,.97 if full else 1.773))
 cam.location=target+Vector((4*math.sin(r),-4*math.cos(r),.04))
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 O['Studio sweep'].rotation_euler.z=r
 cam.data.ortho_scale=2.06 if full else .405
 s.render.resolution_x=int(os.getenv('WIDTH','420'));s.render.resolution_y=s.render.resolution_x*(2 if full else 1)
 s.render.filepath='//'+os.getenv('LABEL','a')+angle+'.png'
 if os.getenv('SAVE') and full:
  b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Handy.blend'),compress=True)
 b.ops.render.render(write_still=True)
