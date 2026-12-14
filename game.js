"use strict";
const $=id=>document.getElementById(id);
if(!window.BABYLON){$("message").textContent="3D engine failed to load. Check internet connection.";throw Error("Babylon.js unavailable");}
const B=BABYLON, V=B.Vector3, canvas=$("game"), engine=new B.Engine(canvas,true,{preserveDrawingBuffer:false,stencil:true});
engine.setHardwareScalingLevel(Math.max(1,window.devicePixelRatio/1.5));
const scene=new B.Scene(engine);scene.clearColor=new B.Color4(.025,.035,.055,1);
const camera=new B.FreeCamera("camera",new V(0,3.8,6),scene);camera.minZ=.1;
const ambient=new B.HemisphericLight("ambient",new V(0,1,0),scene);ambient.intensity=.48;
const light=new B.DirectionalLight("key",new V(-.5,-1,-.4),scene);light.position=new V(5,8,5);light.intensity=1.45;
const rim=new B.DirectionalLight("rim",new V(.6,-.7,.8),scene);rim.intensity=.85;rim.diffuse=new B.Color3(.65,.78,1);const shadows=new B.ShadowGenerator(1024,light);shadows.usePercentageCloserFiltering=true;
function mat(name,color){const m=new B.StandardMaterial(name,scene);m.diffuseColor=B.Color3.FromHexString(color);m.specularColor=new B.Color3(.15,.15,.15);return m;}
const blue=mat("blue","#285ce0"),red=mat("red","#c82b36"),skin=mat("skin","#b98059"),dark=mat("dark","#171a23"),white=mat("rope","#e5e5e5"),floor=mat("canvas","#365575");
function box(name,x,y,z,w,h,d,m){const o=B.MeshBuilder.CreateBox(name,{width:w,height:h,depth:d},scene);o.position.set(x,y,z);o.material=m;return o;}
function sphere(name,parent,x,y,z,sx,sy,sz,m){const o=B.MeshBuilder.CreateSphere(name,{diameter:1,segments:16},scene);o.parent=parent;o.position.set(x,y,z);o.scaling.set(sx,sy,sz);o.material=m;shadows.addShadowCaster(o);return o;}
box("ring",0,-.3,0,8.6,.6,8.6,floor).receiveShadows=true;box("arena",0,-.7,0,30,.2,30,dark).receiveShadows=true;
for(const x of [-4,4]){for(const z of [-4,4])box("post",x,.9,z,.22,1.8,.22,x*z>0?red:blue);for(const y of [.5,.9,1.3,1.7]){box("rope",x,y,0,.055,.055,8,white);box("rope",0,y,x,8,.055,.055,white);}}
const gold=mat("gold","#d7b36a"), apron=mat("apron","#111d32"), hair=mat("hair","#30231e");
box("apron",0,-.48,0,8.7,.35,8.7,apron);
for(const x of [-4,4])for(const z of [-4,4]){box("corner cushion",x*.96,1.1,z*.96,.35,1.25,.35,x*z>0?red:blue);box("post cap",x,1.83,z,.25,.08,.25,gold);}
for(let i=0;i<3;i++){const size=13+i*4;for(const side of [-1,1]){box("stands",side*size/2,-.3+i*.4,0,2,.8+i*.8,size,apron);box("stands",0,-.3+i*.4,side*size/2,size,.8+i*.8,2,apron);}}
for(const x of [-3,3])for(const z of [-3,3]){box("overhead lamp",x,5.5,z,1.1,.15,.5,white);}
function limb(name,parent,a,b,width,m){const d=b.subtract(a),o=B.MeshBuilder.CreateCapsule(name,{height:Math.max(width,d.length()+width*.5),radius:width/2,tessellation:12},scene);o.parent=parent;o.position=a.add(b).scale(.5);const axis=V.Cross(V.Up(),d.normalize());o.rotationQuaternion=axis.lengthSquared()<.00001?B.Quaternion.Identity():B.Quaternion.RotationAxis(axis.normalize(),Math.acos(Math.max(-1,Math.min(1,V.Dot(V.Up(),d.normalize())))));o.material=m;shadows.addShadowCaster(o);return o;}
function fighter(name,m,z){const root=new B.TransformNode(name,scene);root.position.z=z;
sphere("torso",root,0,1.36,0,.68,.79,.43,skin);sphere("neck",root,0,1.72,0,.24,.32,.24,skin);sphere("head",root,0,1.95,0,.39,.46,.38,skin);sphere("hair",root,0,2.09,-.035,.39,.19,.37,hair);sphere("nose",root,0,1.95,.19,.095,.12,.1,skin);for(const side of [-1,1]){sphere("ear",root,side*.195,1.95,0,.09,.14,.09,skin);sphere("eye",root,side*.085,1.99,.174,.052,.025,.025,dark);sphere("pectoral",root,side*.16,1.52,.14,.34,.25,.19,skin);}
sphere("shorts",root,0,.91,0,.66,.46,.49,m);sphere("waistband",root,0,1.08,0,.67,.13,.49,white);
for(const s of [-1,1]){sphere("leg",root,s*.18,.48,0,.27,.83,.29,skin);sphere("boot",root,s*.18,.12,.08,.31,.23,.48,dark);sphere("shoulder",root,s*.34,1.56,.02,.29,.31,.29,skin);}
const gloves=[sphere("left",root,-.32,1.65,.38,.34,.34,.38,m),sphere("right",root,.32,1.65,.38,.34,.34,.38,m)];
const arms=gloves.map((g,i)=>{const side=i===0?-1:1;const upper=limb("upper arm",root,new V(side*.34,1.56,0),new V(side*.39,1.29,.15),.22,skin);const fore=limb("forearm",root,new V(side*.39,1.29,.15),g.position,.19,skin);sphere("glove cuff",g,0,-.36,-.22,.75,.55,.75,white);return {upper,fore,side};});
return {root,gloves,arms,hp:100,st:100,block:false,attack:0,duration:0,damage:0,hand:0,hit:false};}
const p=fighter("player",blue,1.4),e=fighter("opponent",red,-1.4),keys=new Set();let ended=false,ai=0;
function punch(f,cross){const upper=cross==="upper";const cost=upper?24:cross?18:9;if(f.attack||f.block||f.st<cost||f.hp<=0)return;f.st-=cost;f.attack=f.duration=upper?.72:cross?.62:.38;f.damage=upper?30:cross?22:12;f.upper=upper;f.hand=cross?1:0;f.hit=false;}
function tick(f,t,dx,dz,dt){if(f.hp<=0)return;const a=f.root.position,b=t.root.position;f.root.rotation.y=Math.atan2(b.x-a.x,b.z-a.z);const speed=(f.block?1.25:2.8)*(f.attack?.4:1),len=Math.hypot(dx,dz)||1;a.x=Math.max(-3.65,Math.min(3.65,a.x+dx/Math.max(1,len)*speed*dt));a.z=Math.max(-3.65,Math.min(3.65,a.z+dz/Math.max(1,len)*speed*dt));const gap=Math.hypot(a.x-b.x,a.z-b.z);if(gap<.7){const angle=gap>0?Math.atan2(a.x-b.x,a.z-b.z):0;a.x=b.x+Math.sin(angle)*.7;a.z=b.z+Math.cos(angle)*.7;}
for(const [i,g] of f.gloves.entries()){g.position.x=(i===0?-1:1)*(f.block?.16:.32);g.position.z=f.block?.31:.38;g.position.y=f.block?1.94:1.65;}
if(f.attack>0){f.attack=Math.max(0,f.attack-dt);const phase=1-f.attack/f.duration,g=f.gloves[f.hand];const swing=Math.sin(phase*Math.PI);g.position.z+=swing*(f.upper?.65:.85);if(f.upper)g.position.y+=swing*.43-Math.sin(phase*2*Math.PI)*.22;f.root.computeWorldMatrix(true);g.computeWorldMatrix(true);const q=g.getAbsolutePosition();if(!f.hit&&phase>.25&&phase<.8&&Math.hypot(q.x-b.x,q.z-b.z)<.47){let damage=f.damage;if(t.block&&t.st>=8){t.st-=8;damage*=.2;}t.hp=Math.max(0,t.hp-damage);f.hit=true;$("message").textContent=t.block?"BLOCKED":f.upper?"UPPERCUT!":f.damage>15?"CROSS!":"JAB!";}}
else f.st=Math.min(100,f.st+dt*(f.block?5:17));
for(const [i,a] of f.arms.entries()){const shoulder=new V(a.side*.34,1.56,0),hand=f.gloves[i].position,elbow=new V(a.side*.38,1.29+Math.max(0,hand.y-1.65)*.35,hand.z*.48);for(const [mesh,start,end,base] of [[a.upper,shoulder,elbow,.22],[a.fore,elbow,hand,.19]]){const d=end.subtract(start),n=d.normalizeToNew(),axis=V.Cross(V.Up(),n);mesh.position=start.add(end).scale(.5);mesh.rotationQuaternion=axis.lengthSquared()<.00001?B.Quaternion.Identity():B.Quaternion.RotationAxis(axis.normalize(),Math.acos(Math.max(-1,Math.min(1,V.Dot(V.Up(),n)))));mesh.scaling.y=(d.length()+base*.5)/mesh.getBoundingInfo().boundingBox.extendSize.y/2;}}
}
function down(k){if(!keys.has(k)){if(k==="j")punch(p,false);if(k==="k")punch(p,true);if(k==="u")punch(p,"upper");}keys.add(k);}
window.addEventListener("keydown",ev=>{const k=ev.key.toLowerCase();if([" ","arrowup","arrowdown","arrowleft","arrowright"].includes(k))ev.preventDefault();down(k);if(k==="r")reset();});window.addEventListener("keyup",ev=>keys.delete(ev.key.toLowerCase()));window.addEventListener("blur",()=>keys.clear());
for(const b of document.querySelectorAll("[data-key]")){b.addEventListener("pointerdown",ev=>{b.setPointerCapture(ev.pointerId);down(b.dataset.key);});for(const type of ["pointerup","pointercancel","lostpointercapture"])b.addEventListener(type,()=>keys.delete(b.dataset.key));}
function reset(){for(const [f,z] of [[p,1.4],[e,-1.4]]){f.root.position.set(0,0,z);f.root.rotation.set(0,0,0);f.hp=f.st=100;f.attack=0;f.block=false;f.hit=false;}keys.clear();ended=false;ai=0;$("message").textContent="FIGHT!";}
$("restart").onclick=reset;
engine.runRenderLoop(()=>{const dt=Math.min(.05,engine.getDeltaTime()/1000);if(!ended){p.block=keys.has(" ")&&!p.attack;const x=Number(keys.has("d")||keys.has("arrowright"))-Number(keys.has("a")||keys.has("arrowleft")),z=Number(keys.has("s")||keys.has("arrowdown"))-Number(keys.has("w")||keys.has("arrowup"));tick(p,e,x,z,dt);const dx=p.root.position.x-e.root.position.x,dz=p.root.position.z-e.root.position.z,dist=Math.hypot(dx,dz);ai-=dt;if(ai<=0){ai=.45+Math.random()*.5;e.block=!e.attack&&Math.random()<.22;if(dist<1.65)punch(e,Math.random()<.2?"upper":Math.random()<.35);}if(e.hp>0)tick(e,p,dist>1.15?dx:0,dist>1.15?dz:0,dt);if(p.hp<=0||e.hp<=0){ended=true;const loser=p.hp<=0?p:e;loser.root.rotation.z=Math.PI/2;$("message").textContent=p.hp<=0?"RED WINS — KO":"BLUE WINS — KO";}}
for(const [id,value] of [["ph",p.hp],["ps",p.st],["eh",e.hp],["es",e.st]])$(id).value=value;
const desired=p.root.position.add(new V(2.7,2.9,4.5));camera.position=B.Vector3.Lerp(camera.position,desired,Math.min(1,dt*5));camera.setTarget(p.root.position.add(e.root.position).scale(.5).add(new V(0,1.2,0)));scene.render();});window.addEventListener("resize",()=>engine.resize());
