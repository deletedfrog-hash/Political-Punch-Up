"use strict";
const $=id=>document.getElementById(id);
if(!window.BABYLON){$("message").textContent="3D engine failed to load. Check internet connection.";throw Error("Babylon.js unavailable");}
const B=BABYLON, V=B.Vector3, canvas=$("game"), engine=new B.Engine(canvas,true,{preserveDrawingBuffer:false,stencil:true});
engine.setHardwareScalingLevel(Math.max(1,window.devicePixelRatio/1.5));
const scene=new B.Scene(engine);scene.clearColor=new B.Color4(.025,.035,.055,1);
const camera=new B.FreeCamera("camera",new V(0,3.8,6),scene);camera.minZ=.1;
const ambient=new B.HemisphericLight("ambient",new V(0,1,0),scene);ambient.intensity=.75;
const light=new B.DirectionalLight("key",new V(-.5,-1,-.4),scene);light.position=new V(5,8,5);light.intensity=1.7;
const shadows=new B.ShadowGenerator(1024,light);shadows.usePercentageCloserFiltering=true;
function mat(name,color){const m=new B.StandardMaterial(name,scene);m.diffuseColor=B.Color3.FromHexString(color);m.specularColor=new B.Color3(.15,.15,.15);return m;}
const blue=mat("blue","#285ce0"),red=mat("red","#c82b36"),skin=mat("skin","#b98059"),dark=mat("dark","#171a23"),white=mat("rope","#e5e5e5"),floor=mat("canvas","#365575");
function box(name,x,y,z,w,h,d,m){const o=B.MeshBuilder.CreateBox(name,{width:w,height:h,depth:d},scene);o.position.set(x,y,z);o.material=m;return o;}
function sphere(name,parent,x,y,z,sx,sy,sz,m){const o=B.MeshBuilder.CreateSphere(name,{diameter:1,segments:16},scene);o.parent=parent;o.position.set(x,y,z);o.scaling.set(sx,sy,sz);o.material=m;shadows.addShadowCaster(o);return o;}
box("ring",0,-.3,0,8.6,.6,8.6,floor).receiveShadows=true;box("arena",0,-.7,0,30,.2,30,dark).receiveShadows=true;
for(const x of [-4,4]){for(const z of [-4,4])box("post",x,.9,z,.22,1.8,.22,x*z>0?red:blue);for(const y of [.5,.9,1.3,1.7]){box("rope",x,y,0,.055,.055,8,white);box("rope",0,y,x,8,.055,.055,white);}}
function fighter(name,m,z){const root=new B.TransformNode(name,scene);root.position.z=z;
sphere("torso",root,0,1.34,0,.76,.85,.48,skin);sphere("head",root,0,1.95,0,.43,.49,.43,skin);sphere("shorts",root,0,.91,0,.7,.48,.49,m);
for(const s of [-1,1]){sphere("leg",root,s*.18,.48,0,.27,.83,.29,skin);sphere("boot",root,s*.18,.12,.08,.31,.23,.48,dark);sphere("arm",root,s*.38,1.43,.08,.25,.55,.26,skin);}
const gloves=[sphere("left",root,-.32,1.65,.38,.34,.34,.38,m),sphere("right",root,.32,1.65,.38,.34,.34,.38,m)];
return {root,gloves,hp:100,st:100,block:false,attack:0,duration:0,damage:0,hand:0,hit:false};}
const p=fighter("player",blue,1.4),e=fighter("opponent",red,-1.4),keys=new Set();let ended=false,ai=0;
function punch(f,cross){const cost=cross?18:9;if(f.attack||f.block||f.st<cost||f.hp<=0)return;f.st-=cost;f.attack=f.duration=cross?.62:.38;f.damage=cross?22:12;f.hand=cross?1:0;f.hit=false;}
function tick(f,t,dx,dz,dt){if(f.hp<=0)return;const a=f.root.position,b=t.root.position;f.root.rotation.y=Math.atan2(b.x-a.x,b.z-a.z);const speed=(f.block?1.25:2.8)*(f.attack?.4:1),len=Math.hypot(dx,dz)||1;a.x=Math.max(-3.65,Math.min(3.65,a.x+dx/Math.max(1,len)*speed*dt));a.z=Math.max(-3.65,Math.min(3.65,a.z+dz/Math.max(1,len)*speed*dt));const gap=Math.hypot(a.x-b.x,a.z-b.z);if(gap<.7){const angle=gap>0?Math.atan2(a.x-b.x,a.z-b.z):0;a.x=b.x+Math.sin(angle)*.7;a.z=b.z+Math.cos(angle)*.7;}
for(const g of f.gloves){g.position.z=.38;g.position.y=f.block?1.82:1.65;}
if(f.attack>0){f.attack=Math.max(0,f.attack-dt);const phase=1-f.attack/f.duration,g=f.gloves[f.hand];g.position.z+=Math.sin(phase*Math.PI)*.85;f.root.computeWorldMatrix(true);g.computeWorldMatrix(true);const q=g.getAbsolutePosition();if(!f.hit&&phase>.25&&phase<.8&&Math.hypot(q.x-b.x,q.z-b.z)<.47){let damage=f.damage;if(t.block&&t.st>=8){t.st-=8;damage*=.2;}t.hp=Math.max(0,t.hp-damage);f.hit=true;}}
else f.st=Math.min(100,f.st+dt*(f.block?5:17));}
function down(k){if(!keys.has(k)){if(k==="j")punch(p,false);if(k==="k")punch(p,true);}keys.add(k);}
window.addEventListener("keydown",ev=>{const k=ev.key.toLowerCase();if([" ","arrowup","arrowdown","arrowleft","arrowright"].includes(k))ev.preventDefault();down(k);if(k==="r")reset();});window.addEventListener("keyup",ev=>keys.delete(ev.key.toLowerCase()));window.addEventListener("blur",()=>keys.clear());
for(const b of document.querySelectorAll("[data-key]")){b.addEventListener("pointerdown",ev=>{b.setPointerCapture(ev.pointerId);down(b.dataset.key);});for(const type of ["pointerup","pointercancel","lostpointercapture"])b.addEventListener(type,()=>keys.delete(b.dataset.key));}
function reset(){for(const [f,z] of [[p,1.4],[e,-1.4]]){f.root.position.set(0,0,z);f.root.rotation.set(0,0,0);f.hp=f.st=100;f.attack=0;f.block=false;f.hit=false;}keys.clear();ended=false;ai=0;$("message").textContent="FIGHT!";}
$("restart").onclick=reset;
engine.runRenderLoop(()=>{const dt=Math.min(.05,engine.getDeltaTime()/1000);if(!ended){p.block=keys.has(" ")&&!p.attack;const x=Number(keys.has("d")||keys.has("arrowright"))-Number(keys.has("a")||keys.has("arrowleft")),z=Number(keys.has("s")||keys.has("arrowdown"))-Number(keys.has("w")||keys.has("arrowup"));tick(p,e,x,z,dt);const dx=p.root.position.x-e.root.position.x,dz=p.root.position.z-e.root.position.z,dist=Math.hypot(dx,dz);ai-=dt;if(ai<=0){ai=.45+Math.random()*.5;e.block=!e.attack&&Math.random()<.22;if(dist<1.65)punch(e,Math.random()<.35);}if(e.hp>0)tick(e,p,dist>1.15?dx:0,dist>1.15?dz:0,dt);if(p.hp<=0||e.hp<=0){ended=true;const loser=p.hp<=0?p:e;loser.root.rotation.z=Math.PI/2;$("message").textContent=p.hp<=0?"RED WINS — KO":"BLUE WINS — KO";}}
for(const [id,value] of [["ph",p.hp],["ps",p.st],["eh",e.hp],["es",e.st]])$(id).value=value;
const desired=p.root.position.add(new V(0,3.5,4.8));camera.position=B.Vector3.Lerp(camera.position,desired,Math.min(1,dt*5));camera.setTarget(p.root.position.add(e.root.position).scale(.5).add(new V(0,1.2,0)));scene.render();});window.addEventListener("resize",()=>engine.resize());
