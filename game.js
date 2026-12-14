"use strict";
const $=id=>document.getElementById(id);
if(!window.BABYLON){$("message").textContent="3D engine failed to load. Check internet connection.";throw Error("Babylon.js unavailable");}
const B=BABYLON, V=B.Vector3, canvas=$("game"), engine=new B.Engine(canvas,true,{preserveDrawingBuffer:false,stencil:true});
engine.setHardwareScalingLevel(1/Math.min(2,window.devicePixelRatio));
const scene=new B.Scene(engine);scene.clearColor=new B.Color4(.025,.035,.055,1);
const camera=new B.FreeCamera("camera",new V(0,3.8,6),scene);camera.minZ=.1;
const ambient=new B.HemisphericLight("ambient",new V(0,1,0),scene);ambient.intensity=.76;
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
const canvasTexture=new B.DynamicTexture("ring branding",{width:1024,height:1024},scene,false);const ctx=canvasTexture.getContext();ctx.fillStyle="#354e70";ctx.fillRect(0,0,1024,1024);ctx.strokeStyle="#aabbd0";ctx.lineWidth=5;ctx.strokeRect(45,45,934,934);ctx.beginPath();ctx.arc(512,512,245,0,Math.PI*2);ctx.stroke();ctx.textAlign="center";ctx.fillStyle="#e5eaf0";ctx.font="bold 76px sans-serif";ctx.fillText("POLITICAL",512,490);ctx.fillText("PUNCH-UP",512,580);canvasTexture.update();const canvasMat=mat("printed canvas","#ffffff");canvasMat.diffuseTexture=canvasTexture;canvasMat.specularColor=new B.Color3(.02,.02,.02);const canvasTop=B.MeshBuilder.CreateGround("printed canvas",{width:8.55,height:8.55},scene);canvasTop.position.y=.012;canvasTop.material=canvasMat;canvasTop.receiveShadows=true;
const crowdMat=mat("crowd","#6b7280");const crowd=B.MeshBuilder.CreateSphere("spectator",{diameter:1,segments:5},scene);crowd.material=crowdMat;crowd.isVisible=false;for(let row=0;row<3;row++)for(let i=0;i<18;i++)for(const side of [-1,1]){const o=crowd.createInstance("spectator");o.isVisible=true;o.position.set((i-8.5)*.62,.5+row*.8,side*(6.2+row*2));o.scaling.set(.35,.65,.35);}
const bruise=mat("bruise","#503449"),blood=mat("cut","#8e202a"),lip=mat("lip","#81503e"),eyeWhite=mat("eye white","#e2d9cb");
function fighter(name,m,z){const root=new B.TransformNode(name,scene);root.position.z=z;





const gloves=[0,1].map(i=>{const g=new B.TransformNode("hit"+i,scene);g.parent=root;return g});const arms=[],legs=[],injuries=[];

return {root,gloves,arms,legs,injuries,step:0,recoil:0,hp:100,st:100,block:false,attack:0,duration:0,damage:0,hand:0,hit:false};}
const p=fighter("player",blue,1.4),e=fighter("opponent",red,-1.4),keys=new Set();


let intro=true,focus=1,ready=false,ended=false,ai=0;
async function loadBoxer(f,file){
 const data=await B.SceneLoader.ImportMeshAsync("","assets/",file+"?v=10",scene);
 const model=data.meshes[0];model.parent=f.root;model.scaling.scaleInPlace(1.16);
 for(const m of data.meshes)if(m.getTotalVertices()){m.alwaysSelectAsActiveMesh=true;shadows.addShadowCaster(m)}
 f.surfaces=data.meshes.filter(m=>m.getTotalVertices()>0);
 f.clips={};
 for(const clip of data.animationGroups){clip.stop();f.clips[clip.name]=clip}
 pose(f);
}
function pose(f){
 const key=f.attack?(f.upper?"Uppercut":f.hand?"Cross":"Jab"):f.recoil>.02?"Recoil":f.block?"Block":f.moving?"Step":"Guard";
 const clip=f.clips[key];
 if(f.clip!==clip){f.clip?.stop();f.clip=clip;clip.start(true);clip.pause();f.blockTime=performance.now()}
 const t=f.attack?1-f.attack/f.duration:key==="Block"?Math.min(1,(performance.now()-f.blockTime)/320):key==="Recoil"?1-f.recoil:(f.step/(key==="Step"?6.4:4.8))%1;
 clip.goToFrame(clip.to*t)
}
Promise.all([loadBoxer(p,"blue-boxer.glb"),loadBoxer(e,"red-boxer.glb")]).then(()=>{ready=true;$("start").disabled=false;$("start").textContent="Start fight"}).catch(err=>{console.error(err);$("message").textContent="Fighter load failed"});



function punch(f,cross){const upper=cross==="upper";const cost=upper?24:cross?18:9;if(f.attack||f.block||f.st<cost||f.hp<=0)return;f.st-=cost;f.attack=f.duration=upper?.72:cross?.62:.38;f.damage=upper?30:cross?22:12;f.upper=upper;f.hand=cross?1:0;f.hit=false;}
function tick(f,t,dx,dz,dt){if(f.hp<=0)return;const a=f.root.position,b=t.root.position;f.root.rotation.y=Math.atan2(b.x-a.x,b.z-a.z);const speed=(f.block?1.25:2.8)*(f.attack?.4:1),len=Math.hypot(dx,dz)||1;a.x=Math.max(-3.65,Math.min(3.65,a.x+dx/Math.max(1,len)*speed*dt));a.z=Math.max(-3.65,Math.min(3.65,a.z+dz/Math.max(1,len)*speed*dt));f.step+=dt*(Math.hypot(dx,dz)>.05?10:3);for(const [i,leg] of f.legs.entries())leg.rotation.x=Math.sin(f.step+i*Math.PI)*(Math.hypot(dx,dz)>.05?.22:.035);f.recoil=Math.max(0,f.recoil-dt*4);f.root.rotation.x=-f.recoil*.16;const gap=Math.hypot(a.x-b.x,a.z-b.z);if(gap<.7){const angle=gap>0?Math.atan2(a.x-b.x,a.z-b.z):0;a.x=b.x+Math.sin(angle)*.7;a.z=b.z+Math.cos(angle)*.7;}
for(const [i,g] of f.gloves.entries()){g.position.x=(i===0?-1:1)*(f.block?.16:.32);g.position.z=f.block?.31:.38;g.position.y=f.block?1.94:1.65;}
if(f.attack>0){f.attack=Math.max(0,f.attack-dt);const phase=1-f.attack/f.duration,g=f.gloves[f.hand];const swing=Math.sin(phase*Math.PI);g.position.z+=swing*(f.upper?.65:.85);if(f.upper)g.position.y+=swing*.43-Math.sin(phase*2*Math.PI)*.22;f.root.computeWorldMatrix(true);g.computeWorldMatrix(true);const q=g.getAbsolutePosition();if(!f.hit&&phase>.25&&phase<.8&&Math.hypot(q.x-b.x,q.z-b.z)<.47){let damage=f.damage;if(t.block&&t.st>=8){t.st-=8;damage*=.2;}t.hp=Math.max(0,t.hp-damage);for(const [i,mark] of t.injuries.entries())mark.isVisible=t.hp<[80,60,45,25][i];t.recoil=t.block?.3:1;f.hit=true;$("message").textContent=t.block?"BLOCKED":f.upper?"UPPERCUT!":f.damage>15?"CROSS!":"JAB!";}}
else f.st=Math.min(100,f.st+dt*(f.block?5:17));
f.moving=Math.hypot(dx,dz)>.05;pose(f);
}
function down(k){if(intro){if(k==="Enter"||k===" ")startFight();return}if(!keys.has(k)){if(k==="j")punch(p,false);if(k==="k")punch(p,true);if(k==="u")punch(p,"upper");}keys.add(k);}
window.addEventListener("keydown",ev=>{const k=ev.key.toLowerCase();if([" ","arrowup","arrowdown","arrowleft","arrowright"].includes(k))ev.preventDefault();down(k);if(k==="r")reset();});window.addEventListener("keyup",ev=>keys.delete(ev.key.toLowerCase()));window.addEventListener("blur",()=>keys.clear());
for(const b of document.querySelectorAll("[data-key]")){b.addEventListener("pointerdown",ev=>{b.setPointerCapture(ev.pointerId);down(b.dataset.key);});for(const type of ["pointerup","pointercancel","lostpointercapture"])b.addEventListener(type,()=>keys.delete(b.dataset.key));}
let fall=null;
function beginFall(f){
 f.attack=0;f.moving=false;f.recoil=0;f.block=false;f.step=0;
 pose(f);
 f.root.rotation.x=0;
 fall={f,elapsed:0,start:f.root.position.clone(),parts:null,center:null};
}
// The clip is paused. Cache its deformed vertices once, then move the whole
// fighter as a rigid body. Bind-pose bounds include the outstretched gloves.
function settleKO(dt){
 if(!fall || fall.elapsed>=.78)return;
 const {f,start}=fall,root=f.root;
 if(!fall.parts){
  for(const skeleton of new Set(f.surfaces.map(m=>m.skeleton)))skeleton?.prepare(true);
  fall.parts=f.surfaces.map(mesh=>({mesh,xyz:mesh.getPositionData(true,true)}));
 }
 fall.elapsed=Math.min(.78,fall.elapsed+dt);
 const t=fall.elapsed/.78;
 root.rotation.x=-Math.PI*.5*t*t;
 root.position.set(0,0,0);
 root.computeWorldMatrix(true);
 let bottom=Infinity,left=Infinity,right=-Infinity,near=Infinity,far=-Infinity;
 for(const {mesh,xyz} of fall.parts){
  const a=mesh.computeWorldMatrix(true).m;
  for(let i=0;i<xyz.length;i+=3){
   const x=xyz[i],y=xyz[i+1],z=xyz[i+2];
   const X=x*a[0]+y*a[4]+z*a[8]+a[12];
   const Y=x*a[1]+y*a[5]+z*a[9]+a[13];
   const Z=x*a[2]+y*a[6]+z*a[10]+a[14];
   bottom=Math.min(bottom,Y);
   left=Math.min(left,X);right=Math.max(right,X);
   near=Math.min(near,Z);far=Math.max(far,Z);
  }
 }
 const limit=3.94;
 root.position.set(B.Scalar.Clamp(start.x,-limit-left,limit-right),
  canvasTop.position.y+.002-bottom,B.Scalar.Clamp(start.z,-limit-near,limit-far));
 root.computeWorldMatrix(true);
 fall.center=new V(root.position.x+(left+right)/2,0,root.position.z+(near+far)/2);
 if(t===1)fall.parts=null;
}

function reset(){fall=null;for(const [f,z] of [[p,1.4],[e,-1.4]]){f.root.position.set(0,0,z);f.root.rotation.set(0,0,0);f.hp=f.st=100;f.attack=0;f.block=false;f.hit=false;f.recoil=0;f.step=0;for(const mark of f.injuries)mark.isVisible=false;}keys.clear();ended=false;ai=0;$("message").textContent="FIGHT!";}
$("restart").onclick=reset;
function startFight(){
 if(!ready)return;
 intro=false;camera.maxZ=100;document.body.classList.remove("intro");reset();
 camera.position.set(3,2,1.1);
}
$("start").onclick=startFight;
$("switch").onclick=()=>focus=1-focus;
$("inspect").onclick=()=>{intro=true;document.body.classList.add("intro");reset()};
function showcase(){
 camera.maxZ=2.8;const single=innerWidth/innerHeight<1.15;
 const time=performance.now()/1000;
 for(const [i,f] of [p,e].entries()){
 f.root.position.set(single?(focus===i?0:4):(i?-.34:.34),i?-.05:0,0);
 f.root.rotation.set(0,headAngle+.12*Math.sin(time*.78)+(single?0:i?.15:-.15),0);
 if(ready){f.step=time*3;pose(f)}
 }
 $("names").textContent=single?(focus?"Ronald Thump":"Kier Starman"):"Kier Starman     /     Ronald Thump";
 $("switch").hidden=!single;
 camera.position.set(0,2.02,single?Math.max(1.02,.51*innerHeight/innerWidth):Math.max(1.1,1.59*innerHeight/innerWidth));
 camera.setTarget(new V(0,1.94,0));scene.render()
}
engine.runRenderLoop(()=>{const dt=Math.min(.05,engine.getDeltaTime()/1000);if(intro){showcase();return}if(ready&&!ended){p.block=keys.has(" ")&&!p.attack;const x=Number(keys.has("d")||keys.has("arrowright"))-Number(keys.has("a")||keys.has("arrowleft")),z=Number(keys.has("s")||keys.has("arrowdown"))-Number(keys.has("w")||keys.has("arrowup"));tick(p,e,x,z,dt);const dx=p.root.position.x-e.root.position.x,dz=p.root.position.z-e.root.position.z,dist=Math.hypot(dx,dz);ai-=dt;if(ai<=0){ai=.45+Math.random()*.5;e.block=!e.attack&&Math.random()<.22;if(dist<1.65)punch(e,Math.random()<.2?"upper":Math.random()<.35);}if(e.hp>0)tick(e,p,dist>1.15?dx:0,dist>1.15?dz:0,dt);if(p.hp<=0||e.hp<=0){ended=true;const loser=p.hp<=0?p:e;beginFall(loser);$("message").textContent=p.hp<=0?"RED WINS — KO":"BLUE WINS — KO";}}
for(const [id,value] of [["ph",p.hp],["ps",p.st],["eh",e.hp],["es",e.st]])$(id).value=value;
settleKO(dt);
const winner=fall?.f===p?e:p;
const midpoint=fall?fall.center.add(winner.root.position).scale(.5):p.root.position.add(e.root.position).scale(.5);
const gap=fall?V.Distance(fall.center,winner.root.position)+1.35:V.Distance(p.root.position,e.root.position),aspect=engine.getAspectRatio(camera);
const distance=Math.max(ended?3.65:2.22,(gap+1.0)*1.23/aspect,gap*.68+1);
const desired=midpoint.add(new V(.944*distance,ended?2.95:2.04,.33*distance));
camera.position=B.Vector3.Lerp(camera.position,desired,Math.min(1,dt*8));
camera.setTarget(midpoint.add(new V(0,ended?.95:1.69,0)));scene.render();});window.addEventListener("resize",()=>engine.resize());
let headAngle=0,dragOrigin=null;
canvas.addEventListener('pointerdown',ev=>{
 if(!intro)return;
 dragOrigin=ev.clientX;
 canvas.setPointerCapture(ev.pointerId);
});
canvas.addEventListener('pointermove',ev=>{
 if(!intro||dragOrigin===null)return;
 headAngle=Math.max(-1.55,Math.min(1.55,headAngle-(ev.clientX-dragOrigin)*.007));
 dragOrigin=ev.clientX
});
canvas.addEventListener('lostpointercapture',()=>dragOrigin=null);
canvas.addEventListener('dblclick',()=>headAngle=0);
