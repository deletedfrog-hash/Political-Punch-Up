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
# The eye line is 389 px down. Fit the jaw, cheek and temples independently.
v=389+(1.806-z)/.00033
x-=.002*sat((z-1.66)/.04)
x*=1-.12*g((v-535)/223)-.045*g((v-690)/60)
u=x/.000365
q=abs(u)
def B(cx,cy,w,h):return g((q-cx)/w)*g((v-cy)/h)
# Orbital rim, infraorbital hollow, maxilla and paired nasolabial folds
d=.136-.00000058*q*q+.008*B(100,342,89,26)-.006*B(98,390,72,34)
d+=.005*B(101,389,42,16)+.003*B(102,373,50,6)-.0025*B(100,411,58,7)
d+=.010*B(132,471,80,59)-.005*B(181,581,52,69)
d+=.022*B(0,437,33,92)+.023*B(0,492,37,28)+.015*B(42,502,20,23)-.005*B(33,515,12,6)
d+=.010*B(0,595,104,68)+.005*B(0,601,75,9)+.006*B(0,619,61,10)-.003*B(0,608,87,4)
d-=.004*g((q-68-.4*(v-531))/9)*g((v-564)/59)
d+=.014*B(0,703,78,46)-.004*B(0,650,48,14)
f=sat((-y-.035)/.063)*sat((z-1.671)/.035)*sat((1.886-z)/.04)
y[:]=y*(1-f)-d*f
rows=a.reshape(-1,160,3)
for step in range(40):
 rows[126:-1]+=.24*(rows[125:-2]+rows[127:]-2*rows[126:-1])
me.vertices.foreach_set('co',a.astype('f').ravel());me.update()
m=material('Handy • portrait',(.47,.22,.126),.44);assign(head,m)
nt=m.node_tree;n=nt.nodes;link=nt.links.new
p=n.get('Principled BSDF')
# Dual cameras feather into one another at the temporal ridge.
idx=np.array([l.vertex_index for l in me.loops])
image=b.data.images.load(os.path.abspath('skin.jpg'));image.pack()
def projection(name,horizontal,vertical):
 layer=me.uv_layers.new(name=name)
 layer.data.foreach_set('uv',np.stack([horizontal/1536,1-vertical/1024],1)[idx].astype('f').ravel())
 node=n.new('ShaderNodeTexImage');node.image=image
 coord=n.new('ShaderNodeUVMap');coord.uv_map=name;link(coord.outputs[0],node.inputs[0]);return node.outputs[0]
front=projection('Front',365+np.clip(u,-221,221),np.clip(v,14,986))
profile=projection('Side',np.clip(1260+(y+.020)*3010,837,1470),np.clip(v,42,968))
def attribute(name,values):
 layer=me.attributes.new(name,'FLOAT','POINT');layer.data.foreach_set('value',values.astype('f'))
 node=n.new('ShaderNodeAttribute');node.attribute_name=name;return node.outputs['Fac']
def mix(a,b,factor):
 k=n.new('ShaderNodeMixRGB');link(factor,k.inputs[0]);link(a,k.inputs[1]);link(b,k.inputs[2]);return k.outputs[0]
skin=mix(front,profile,attribute('Side fade',sat((y+.103)/.060)))
mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.inputs[2].default_value=(.92,.625,.425,1)
link(skin,mul.inputs[1]);link(mul.outputs[0],p.inputs[0])
noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=200
bn=n.new('ShaderNodeBump');bn.inputs['Distance'].default_value=.00022;bn.inputs['Strength'].default_value=.25
link(noise.outputs[0],bn.inputs['Height']);link(bn.outputs[0],p.inputs['Normal'])
for ear in ['Ear.L','Ear.R']:
 ob=O[ear];em=material('Pinna',(.5,.2,.098))
 assign(ob,em)
 nodes=em.node_tree.nodes;wire=em.node_tree.links.new
 tex=nodes.new('ShaderNodeTexImage');tex.image=image
 pigment=nodes.new('ShaderNodeMixRGB');pigment.blend_type='MULTIPLY';pigment.inputs[0].default_value=1; pigment.inputs[2].default_value=(.85,.61,.42,1)
 wire(tex.outputs[0],pigment.inputs[1]);wire(pigment.outputs[0],nodes['Principled BSDF'].inputs[0])
 for l in ob.data.loops:
  ex,ey,ez=ob.data.vertices[l.vertex_index].co
  ob.data.uv_layers.active.data[l.index].uv=((1280+np.clip((ey+.027)*2500,-51,53))/1536,1-(476-(ez-1.755)*2680)/1024)
b.data.images.remove(b.data.images['portrait.png'],do_unlink=True)
gold=material('Champagne',(.91,.49,.075),.31)
black=material('Graphite satin',(.014,.016,.023),.34)
for o in list(O):
 if o.name.startswith(('Shorts','Waist')):assign(o,black)
for i,(word,h,size) in enumerate([('HANDY',1.145,.05),('BURNTHAM',1.099,.048)]):
 b.ops.object.text_add(location=(0,-.177,h),rotation=(math.pi/2,0,0))
 ob=b.context.object;ob.data.body=word;ob.data.align_x='CENTER';ob.data.align_y='CENTER';ob.data.size=size;ob.data.extrude=.001;ob.data.bevel_depth=.0005;assign(ob,gold)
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
 target=Vector((0,0,.97 if full else 1.692))
 cam.location=target+Vector((4*math.sin(r),-4*math.cos(r),.04))
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 O['Studio sweep'].rotation_euler.z=r
 cam.data.ortho_scale=2.06 if full else .565
 s.render.resolution_x=int(os.getenv('WIDTH','420'));s.render.resolution_y=s.render.resolution_x*(2 if full else 1)
 s.render.filepath='//'+os.getenv('LABEL','a')+angle+'.png'
 if os.getenv('SAVE') and full and angle=="F0":
  b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Handy.blend'),compress=True)
 if not os.getenv("SAVE_ONLY"): b.ops.render.render(write_still=True)
