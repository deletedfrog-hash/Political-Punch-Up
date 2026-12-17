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
  assign(o,material(o.name,np.array([.032,.016,.010])*[.25,.6,1.4,3.4,6][i]))
  o.scale=(.995,1.005,1.0);o.location.z=.001;o.data.bevel_depth*=1.85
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
rows=a.reshape(-1,160,3)
for step in range(40):
 rows[126:-1]+=.24*(rows[125:-2]+rows[127:]-2*rows[126:-1])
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
# Hair base and temple fade
line=1.868-.067*(q/63)**4-.005*np.sin(u*.09)
line=np.maximum(1.789,line)
line=line*sat((.02-y)/.085)+1.726*(1-sat((.02-y)/.085))
hair=sat((z-line)/.009)
def attribute(name,values):
 layer=me.attributes.new(name,'FLOAT','POINT');layer.data.foreach_set('value',values.astype('f'))
 node=n.new('ShaderNodeAttribute');node.attribute_name=name;return node.outputs['Fac']
cap=n.new('ShaderNodeMixRGB');link(attribute('Crown',hair),cap.inputs[0]);link(mul.outputs[0],cap.inputs[1]);cap.inputs[2].default_value=(.024,.012,.009,1)
link(cap.outputs[0],p.inputs[0])
# Eyewear
ink=material('Acetate',(.012,.006,.005),.23)
gold=material('Champagne',(.91,.49,.075),.31)
def tube(name,pts,radius,mat,closed=False):
 cu=b.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=radius;cu.bevel_resolution=3
 l=cu.splines.new('POLY');l.points.add(len(pts)-1);l.use_cyclic_u=closed
 for point,xyz in zip(l.points,pts):point.co=(*xyz,1)
 o=b.data.objects.new(name,cu);s.collection.objects.link(o);assign(o,mat)
def power(t):return np.sign(t)*abs(t)**.65
for j in [-1,1]:
 def rim(t):
  X=j*(.040+.032*power(np.cos(t)))
  return X,-.149+1.9*X**2,1.796+.022*power(np.sin(t))
 tube('Acetate rim',[rim(t) for t in np.linspace(0,2*math.pi,96,endpoint=False)],.00155,ink,True)
 tube('Brow',[rim(t) for t in np.linspace(.54,2.57,40)],.0032,ink)
 tube('Temple',[(j*x1,y1,z1) for x1,y1,z1 in [(.071,-.140,1.811),(.087,-.135,1.811),(.101,-.061,1.811),(.103,-.021,1.812),(.101,.002,1.793)]],.0034,ink)
tube('Bridge',[(t,-.156,1.807-.005*(t/.011)**2) for t in np.linspace(-.011,.011,30)],.003,ink)
black=material('Graphite satin',(.014,.016,.023),.34)
for o in list(O):
 if o.name.startswith(('Shorts','Waist')):assign(o,black)
for i,(word,h,size) in enumerate([('HANDY',1.145,.05),('BURNTHAM',1.099,.048)]):
 b.ops.object.text_add(location=(0,-.177,h),rotation=(math.pi/2,0,0))
 ob=b.context.object;ob.data.body=word;ob.data.align_x='CENTER';ob.data.align_y='CENTER';ob.data.size=size;ob.data.extrude=.001;ob.data.bevel_depth=.0005;assign(ob,gold)
# Blend the original packed throat texture into the new skin below the chin.
throat=n.new('ShaderNodeTexImage');throat.image=b.data.images['portrait.png']
old=n.new('ShaderNodeUVMap');old.uv_map=me.uv_layers[0].name;link(old.outputs[0],throat.inputs[0])
neck=n.new('ShaderNodeMixRGB');neck.blend_type='MULTIPLY';neck.inputs[0].default_value=1;neck.inputs[2].default_value=(.89,.63,.48,1)
link(throat.outputs[0],neck.inputs[1])
fade=n.new('ShaderNodeMixRGB');link(attribute('Collar',sat((1.672-z)/.102)),fade.inputs[0]);link(cap.outputs[0],fade.inputs[1]);link(neck.outputs[0],fade.inputs[2]);link(fade.outputs[0],p.inputs[0])
# Reject dark acetate pixels outside the eyes and eyebrows.
region=sat((q-42)/3)+sat((16-q)/3)+sat((v-119)/4)+g((v-106)/2)
region=sat(region)*sat((v-100)/4)*sat((142-v)/6)
gray=n.new('ShaderNodeRGBToBW');link(t.outputs[0],gray.inputs[0])
low=n.new('ShaderNodeMapRange');low.inputs[1].default_value=.025;low.inputs[2].default_value=.18;low.inputs[3].default_value=1;low.inputs[4].default_value=0;link(gray.outputs[0],low.inputs[0])
weight=n.new('ShaderNodeMath');weight.operation='MULTIPLY';link(low.outputs[0],weight.inputs[0]);link(attribute('Rim exclusion',region),weight.inputs[1])
clean=n.new('ShaderNodeMixRGB');link(weight.outputs[0],clean.inputs[0]);link(t.outputs[0],clean.inputs[1]);clean.inputs[2].default_value=(.53,.235,.13,1);link(clean.outputs[0],mix.inputs[2])
b.data.objects.remove(O['Cuff embroidery'],do_unlink=True)
for o in list(O):
 if o.name.startswith('Chestnut'):o.active_material.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.68
# Place lettering on the waistband surface
for o in list(O):
 if o.type=='FONT':
  b.context.view_layer.objects.active=o;b.ops.object.select_all(action='DESELECT');o.select_set(True)
  b.ops.object.convert(target='MESH')
  for vert in o.data.vertices:
   hit,pt,normal,face=O['Waist'].ray_cast(Vector((vert.co.x,-.4,o.location.z+vert.co.y)),Vector((0,1,0)))
   if hit:vert.co.z+=-.177-pt.y+.005
for i,node in enumerate(n):
 node.location=((i%6)*305-1250,(i//6)*-510)
# Additional crown guides run from the frontal wave to the nape.
shell=a.reshape(-1,160,3)
rng=np.random.default_rng(174)
def surface(row,col):
 i=row.astype(int);j=np.floor(col).astype(int)%160;k=(j+1)%160
 r=(row-i)[:,None];c=(col%1)[:,None]
 return (1-r)*((1-c)*shell[i,j]+c*shell[i,k])+r*((1-c)*shell[i+1,j]+c*shell[i+1,k])
t=np.linspace(0,1,14)
for i in range(1650):
 side=1 if i%2 else -1
 start=rng.uniform(2,48)
 row=start+40*t+3*np.sin(5*t+start*.2)
 col=(0 if side==1 else 80)+side*(rng.uniform(7,22)-57*t+2*np.sin(7*t))
 pts=surface(row,col)
 normal=np.cross(surface(row+.1,col)-pts,surface(row,col+.1)-pts)
 normal/=np.maximum(1.e-10,np.linalg.norm(normal,axis=1)[:,None])
 normal*=np.sign(np.sum(normal*(pts-[0,0,1.796]),axis=1))[:,None]
 pts+=normal*(.001+rng.uniform(.002,.007)*np.sin(t*np.pi))[:,None]
 cu=O['Chestnut sweep '+str(rng.choice(5,p=[.22,.31,.29,.14,.04]))].data
 spline=cu.splines.new('POLY');spline.points.add(len(t)-1)
 spline.points.foreach_set('co',np.column_stack((pts,np.ones(len(t)))).astype('f').ravel())
 spline.points.foreach_set('radius',(.12+.88*np.sin(t*np.pi)**.5).astype('f'))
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
 if os.getenv('SAVE') and full and angle=="F0":
  b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Handy.blend'),compress=True)
 if not os.getenv("SAVE_ONLY"): b.ops.render.render(write_still=True)
