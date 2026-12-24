import re
s=open('index_v14_final.html').read()
def R(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
# rocket pieces go in their own group so a flight can move them
i=s.index("const M=(c,o)");j=s.index("let lock=false") if "let lock=false" in s else s.index("let th=.6,")
s=s[:i]+"const RK=new THREE.Group();S.add(RK);\n"+s[i:j].replace("S.add(","RK.add(").replace("const ground=add(S,","const ground=add(RK,")+s[j:]
R("function draw(){const W0","function drawParts(){const W0")
i=s.index(" drives.forEach(q=>{const r=solve(0,0,q.k);");j=s.index("\n",i)
s=s[:i]+" setGimbal(0,0);FLY.visible=false;S.fog=null;RK.scale.setScalar(1);RK.position.set(0,0,0);RK.quaternion.set(0,0,0,1);C.near=5;C.far=5000;C.updateProjectionMatrix();spinDrop.position.set(0,0,0);spinDrop.scale.set(1,1,1);spinDrop.quaternion.set(0,0,0,1);bjet.visible=ljet.visible=false;"+s[j:]
R("jet.visible=p>.9;","jet.scale.set(1,1,1);jet.position.y=-11;jet.visible=p>.9;")
R("sl.oninput=()=>{play=0;draw();};","sl.oninput=()=>{play=0;draw();};\n/*FLY*/")
fly=r'''
// ---- Flight replay: every frame below is logged data from the flight simulation ----
const FL=__DATA__;
const setGimbal=(ax,az)=>{ringG.position.y=PV;ringG.rotation.x=ax;holdG.rotation.z=az;drives.forEach(q=>{const r=solve(ax,az,q.k);q.a.rotation.x=q.k*r[0];q.rod.position.copy(r[1]).add(r[2]).multiplyScalar(.5);q.rod.quaternion.setFromUnitVectors(V3(0,1,0),r[1].clone().sub(r[2]).normalize());});};
const FLY=new THREE.Group();S.add(FLY);
const SKY=0xcfe3ee,fog=new THREE.Fog(SKY,60,330);
const grassT=(()=>{const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.fillStyle='#8fae72';g.fillRect(0,0,256,256);g.fillStyle='#86a56a';g.fillRect(0,0,128,128);g.fillRect(128,128,128,128);for(let i=0;i<900;i++){g.fillStyle=i%2?'rgba(60,90,40,.12)':'rgba(220,235,190,.13)';g.fillRect(Math.random()*256,Math.random()*256,2,4);}const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(100,100);t.anisotropy=8;return t;})();
const field=add(FLY,new THREE.PlaneGeometry(1000,1000),new THREE.MeshLambertMaterial({map:grassT}));
const pad=add(FLY,new THREE.CylinderGeometry(.45,.45,.012,48),M(0x6b6f73,1),0,.004,0);
const rail=add(FLY,new THREE.CylinderGeometry(.006,.006,1.5,12),M(0x9aa0a5,1),.056,.75,.024);
const label=t=>{const c=document.createElement('canvas');c.width=256;c.height=96;const g=c.getContext('2d');g.font='700 60px sans-serif';g.fillStyle='#22303a';g.textAlign='center';g.fillText(t,128,70);const p=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(c),transparent:true}));p.scale.set(4.4,1.65,1);return p;};
const POLE=[-12,-5];for(let i=0;i<7;i++){add(FLY,new THREE.CylinderGeometry(.07,.07,10,16),M(i%2?0xffffff:0xe2562b,1),POLE[0],i*10+5,POLE[1]);const q=label((i+1)*10+' m');q.position.set(POLE[0]-2.6,(i+1)*10,POLE[1]);FLY.add(q);}
const flag=add(FLY,(()=>{const g=new THREE.ConeGeometry(.3,2,20,1,true);g.rotateZ(-PI/2);g.translate(1,0,0);return g;})(),M(0xe2562b,1),0,2.4,0);const flagP=add(FLY,new THREE.CylinderGeometry(.02,.02,2.5,10),M(0x777777,1),0,1.2,0);[flag,flagP].forEach(o=>{o.position.x=-1.6;o.position.z=-1.1;});
const shade=add(FLY,new THREE.CircleGeometry(1,40),new THREE.MeshBasicMaterial({color:0x203018,transparent:true,opacity:.3,depthWrite:false}));
const puffT=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),r=g.createRadialGradient(32,32,2,32,32,31);r.addColorStop(0,'rgba(255,255,255,.75)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,64,64);return new THREE.CanvasTexture(c);})();
const NP=230,puffs=[...Array(NP)].map(()=>{const p=new THREE.Sprite(new THREE.SpriteMaterial({map:puffT,transparent:true,depthWrite:false}));FLY.add(p);return p;});
const pathG=new THREE.BufferGeometry();pathG.setAttribute('position',new THREE.Float32BufferAttribute(new Float32Array(3*600),3));const path=new THREE.Line(pathG,new THREE.LineBasicMaterial({color:0xe2562b,transparent:true,opacity:.75}));path.frustumCulled=false;FLY.add(path);
// the first motor and its fins: rides on the gimbal, then falls on its own
const spinDrop=new THREE.Group();RK.add(spinDrop);RK.remove(drop);spinDrop.add(drop);
const flameM=new THREE.MeshBasicMaterial({color:0xff9a1f,transparent:true,opacity:.85,depthWrite:false}),bjet=add(drop,(()=>{const g=new THREE.ConeGeometry(11,1,28,1,true);g.rotateX(PI);g.translate(0,-.5,0);return g;})(),flameM,0,-126,0);
const ljet=add(clawG,bjet.geometry,flameM,0,-20,0),coreM=new THREE.MeshBasicMaterial({color:0xfff3c8,transparent:true,opacity:.95,depthWrite:false});[bjet,ljet].forEach(b=>{const c=add(b,b.geometry,coreM);c.scale.set(.5,.6,.5);});
let mode='fly',fi=0,ft=0,run=false,speed=1,cam='follow',lastT=0,fth=.75,fph=1.42,fdist=3.2,wth=.6,wph=1.5,wz=1;
const F=()=>FL[fi],dur=()=>(F().f.length-1)/30,num=(v,d)=>v.toFixed(d||0);
const mix=(a,b,k)=>a+(b-a)*k,qa=new THREE.Quaternion(),qb=new THREE.Quaternion();
function prep(){const f=F();f.box=f.box||f.f.reduce((b,r)=>[Math.min(b[0],r[0]),Math.max(b[1],r[0]),Math.min(b[2],r[2]),Math.max(b[3],r[2])],[0,0,0,0]);const a=pathG.attributes.position;f.f.forEach((r,i)=>a.setXYZ(i,r[0],r[1],r[2]));a.needsUpdate=true;
 const n=V3(-f.slope[0],1,f.slope[1]).normalize();field.quaternion.setFromUnitVectors(V3(0,0,1),n);
 const pl=(X,Z)=>f.slope[0]*X-f.slope[1]*Z,e=f.f[f.f.length-1],eq=new THREE.Quaternion(e[4],e[5],e[6],e[3]);
 f.off=[45,135,225,315].map(a=>{const p=V3(.298*Math.cos(a*D),-.075,-.298*Math.sin(a*D)).applyQuaternion(eq);return e[1]+p.y-.02-pl(e[0]+p.x,e[2]+p.z);}).reduce((a,b)=>a+b)/4;   // the sim's grass has small bumps: match its height where this flight lands
 f.gh=(X,Z)=>pl(X,Z)+(ft>f.coast?f.off:0);
 f.rel=null;const k=f.f.findIndex(r=>r[19]);if(k>=0){const r=f.f[k];f.rel={k,c:[r[20],r[21],r[22]],p:V3(r[0],r[1],r[2]),q:new THREE.Quaternion(r[3],r[4],r[5],r[6])};f.rel.q=new THREE.Quaternion(r[4],r[5],r[6],r[3]);}}
function phase(t){const f=F();return t<1?'On the pad':t<f.coast?'Climbing, motor burning':t<f.drop?'Coasting to the top':t<f.burn+.25?'Falling, legs out':t<f.land?'Landing motor burning':f.good?'Landed safely':'Hit the ground too hard';}
function drawFly(){const W0=w.clientWidth,h=w.clientHeight;if(!W0)return;R.setSize(W0,h,false);C.aspect=W0/h;C.near=.05;C.far=900;C.updateProjectionMatrix();S.fog=fog;FLY.visible=true;
 const f=F(),u=Math.min(ft,dur())*30,i=Math.min(f.f.length-2,Math.floor(u)),k=u-i,a=f.f[i],b=f.f[i+1],g=n=>mix(a[n],b[n],k);
 const lift=.115*Math.max(0,1-Math.max(0,g(1)-.126)/6);   // the launch stand holds the hanging feet clear of the grass
 const rs=cam==='follow'?.001:.0045;RK.scale.setScalar(rs);RK.position.set(g(0),g(1)+(ft<f.coast?lift:0)+(rs-.001)*95,g(2));qa.set(a[4],a[5],a[6],a[3]);qb.set(b[4],b[5],b[6],b[3]);RK.quaternion.copy(qa).slerp(qb,k);
 const ax=g(7)*D,az=-g(8)*D;setGimbal(ax,az);
 const burnt=!!a[19],th1=g(9),since=ft-f.drop;
 claws.forEach(c=>c.rotation.z=(burnt?mix(24.8,4.5*Math.min(1,Math.abs(g(10))/55),ease(since/.8)):mix(20.6,24.8,ease((since+.12)/.12)))*D);
 legs.forEach((q,n)=>q.v.rotation.z=g(11+n)*D);noseG.position.y=trayG.position.y=0;flagG.visible=false;screwG.children.forEach(o=>o.position.set(0,0,0));
 body.visible=true;ground.visible=spot.visible=false;gridOn.visible=false;clawM.forEach(m=>m.geometry=shells[0]);
 // first motor
 const fl=1+.12*Math.sin(ft*91)+.08*Math.sin(ft*57);
 bjet.visible=!burnt&&th1>1;bjet.scale.set(1,Math.max(1,th1*17*fl),1);
 jet.visible=false;ljet.visible=burnt&&th1>1;ljet.scale.set(.9,Math.max(1,th1*16*fl),.9);
 drop.visible=true;drop.position.set(0,0,0);
 if(!burnt){spinDrop.position.set(0,PV,0);spinDrop.rotation.set(ax,0,az);drop.position.y=-PV;}
 else if(f.rel){const m=new THREE.Matrix4(),W=new THREE.Matrix4(),p=f.rel.p.clone().add(V3(g(20)-f.rel.c[0],g(21)-f.rel.c[1],g(22)-f.rel.c[2]));p.y=Math.max(p.y,f.gh(p.x,p.z)+.05);W.compose(p,f.rel.q,V3(rs,rs,rs));RK.updateMatrixWorld(true);m.copy(RK.matrixWorld).invert().multiply(W);m.decompose(spinDrop.position,spinDrop.quaternion,V3(1,1,1));}
 // smoke, path, shadow, wind sock
 field.position.y=ft>f.coast?f.off:0;
 const X=RK.position.x,Y=RK.position.y,Z=RK.position.z,gh=f.gh(X,Z);
 let n=0;for(let j=i;j>=0&&n<NP;j--){const r=f.f[j],age=ft-j/30;if(r[9]>1&&age<6){const p=puffs[n++],wa=r[27]*D,q=new THREE.Quaternion(r[4],r[5],r[6],r[3]),o=V3(0,r[19]?-.12:-.25,0).applyQuaternion(q);const G=f.gh(r[0],r[2]);p.visible=true;p.position.set(r[0]+o.x+Math.cos(wa)*r[26]*age*.8,Math.max(G+.1,r[1]+o.y-Math.min(age,.5)*1.2),r[2]+o.z+Math.sin(wa)*r[26]*age*.8);const z=.2+age*.6;p.scale.set(z,z,1);p.material.opacity=.7*(1-age/6);}}
 for(;n<NP;n++)puffs[n].visible=false;
 pathG.setDrawRange(0,i+1);
 shade.position.set(X,gh+.02,Z);shade.quaternion.copy(field.quaternion);const sr=.12+Math.max(0,Y-gh)*.02;shade.scale.set(sr,sr,1);shade.material.opacity=.4/(1+Math.max(0,Y-gh)*.05);
 flag.rotation.y=-g(27)*D;
 C.up.set(0,1,0);
 if(cam==='follow'){const cy=Y+.18;C.position.set(X+fdist*Math.sin(fph)*Math.sin(fth),Math.max(f.gh(X,Z)+.12,cy+fdist*Math.cos(fph)),Z+fdist*Math.sin(fph)*Math.cos(fth));C.lookAt(X,cy,Z);}
 else{const B=f.box,mx=(B[0]+B[1])/2,mz=(B[2]+B[3])/2,sp=Math.hypot(B[1]-B[0],B[3]-B[2])+14,d=wz*Math.max(86/(2*Math.tan(15*D)),sp/(2*Math.tan(15*D)*C.aspect));C.position.set(mx+d*Math.sin(wph)*Math.sin(wth),Math.max(1.6,35+d*Math.cos(wph)),mz+d*Math.sin(wph)*Math.cos(wth));C.lookAt(mx,35,mz);}
 fog.near=cam==='follow'?60:300;fog.far=cam==='follow'?330:800;
 R.render(S,C);
 const done=ft>=f.land;$('hud1').textContent=phase(ft);$('hud2').innerHTML='<b>'+num(Math.max(0,ft>=f.land?0:g(23)),0)+' m</b> up &nbsp; <b>'+num(Math.abs(g(24)),1)+' m/s</b> '+(g(24)>.3?'down':g(24)<-.3?'up':'')+'<br><b>'+num(g(25),0)+'°</b> lean &nbsp; <b>'+num(g(26),0)+' m/s</b> wind'+(cam==='follow'?'':'<br>Rocket drawn bigger here');
 $('ft').value=1000*ft/dur();$('ftv').textContent=num(ft,1)+' s';}
const draw=()=>mode==='fly'?drawFly():drawParts();
function tick(t){if(!run)return;const dt=lastT?Math.min(.1,(t-lastT)/1000):0;lastT=t;ft=Math.min(dur(),ft+dt*speed);if(ft>=dur())setRun(false);draw();if(run)requestAnimationFrame(tick);}
function setRun(v){run=v;lastT=0;$('fplay').textContent=v?'Pause':ft>=dur()?'Play again':'Play';if(v)requestAnimationFrame(tick);}
FL.forEach((f,i)=>{const o=document.createElement('option');o.value=i;o.textContent=f.name+' ('+Math.round(f.wind)+' m/s)';$('fsel').append(o);});
const facts=()=>{const f=F();$('ffact').textContent='Reached '+Math.round(f.apogee)+' m, leaned '+f.lean+'° at most, touched down at '+f.td.toFixed(1)+' m/s, '+f.miss+' m from the pad. '+(f.good?'Good landing.':'Too hard: the limit is 4 m/s.');};
$('fsel').onchange=()=>{fi=+$('fsel').value;ft=0;prep();facts();setRun(true);};
$('fplay').onclick=()=>{if(!run&&ft>=dur())ft=0;setRun(!run);};
$('ft').oninput=()=>{setRun(false);ft=$('ft').value/1000*dur();setRun(false);draw();};
$('fspd').onclick=()=>{speed=speed===1?.5:speed===.5?.25:1;$('fspd').textContent='Speed: '+(speed===1?'real time':speed===.5?'half':'quarter');};
$('fcam').onclick=()=>{cam=cam==='follow'?'whole':'follow';$('fcam').textContent=cam==='follow'?'See whole flight':'Follow the rocket';draw();};
const setMode=m=>{mode=m;setRun(false);$('uiF').hidden=m!=='fly';$('uiP').hidden=m==='fly';$('hud').hidden=m!=='fly';w.classList.toggle('sky',m==='fly');press('mF',m==='fly');press('mP',m!=='fly');draw();};
// tail skin: solid by default, see-through on request
const setTail=clear=>{bodyM.transparent=clear;bodyM.opacity=clear?.16:1;bodyM.depthWrite=!clear;bodyM.color.setHex(clear?0x888780:0xd3cec6);bodyM.needsUpdate=true;['seeF','seeP'].forEach(i=>{press(i,clear);$(i).textContent=clear?'Make the tail solid':'See inside the tail';});};let clearTail=false;setTail(false);
['seeF','seeP'].forEach(i=>$(i).onclick=()=>{clearTail=!clearTail;setTail(clearTail);draw();});
$('mF').onclick=()=>setMode('fly');$('mP').onclick=()=>setMode('parts');
'''
R("/*FLY*/",fly.replace("__DATA__",open('fl.json').read()))
R("new ResizeObserver(draw).observe(w);draw();","prep();facts();setMode('fly');new ResizeObserver(()=>draw()).observe(w);")
R("if(pts.size===1){th-=(n[0]-o[0])*.009;ph=Math.max(.12,Math.min(3.05,ph-(n[1]-o[1])*.009));}",
"if(pts.size===1){const dx=(n[0]-o[0])*.009,dy=(n[1]-o[1])*.009;if(mode!=='fly'){th-=dx;ph=Math.max(.12,Math.min(3.05,ph-dy));}else if(cam==='follow'){fth-=dx;fph=Math.max(.15,Math.min(2.7,fph-dy));}else{wth-=dx;wph=Math.max(.3,Math.min(1.6,wph-dy));}}")
R("if(gap)dist=Math.max(90,Math.min(2600,dist*gap/g));","if(gap){if(mode!=='fly')dist=Math.max(90,Math.min(2600,dist*gap/g));else if(cam==='follow')fdist=Math.max(.7,Math.min(40,fdist*gap/g));else wz=Math.max(.25,Math.min(2,wz*gap/g));}")
R("\n draw();};\nw.onpointerup","\n if(!run)draw();};\nw.onpointerup")
# page
i=s.index('<h2>Two ideas');j=s.index("</main>")
parts=s[i:j]
s=s[:i]+'''<div id="uiF">
<div class="ctl fly"><button id="fplay" class="go">Play</button><input type="range" id="ft" min="0" max="1000" step="1" value="0" aria-label="Flight time"><span id="ftv">0.0 s</span></div>
<label class="sel" for="fsel">Flight</label><select id="fsel"></select>
<div class="btn"><button id="fspd">Speed: real time</button><button id="fcam">See whole flight</button><button id="seeF" class="wide" aria-pressed="false">See inside the tail</button></div>
<p id="ffact"></p>
</div>
<div id="uiP" hidden>
'''+parts+"</div>\n"+s[j:]
R('<div id="wrap12">','<div class="btn tabs"><button id="mF" aria-pressed="true">Watch a flight</button><button id="mP" aria-pressed="false">Look at the parts</button></div>\n<div id="wrap12"><div id="hud"><div id="hud1"></div><div id="hud2"></div></div>')
R("canvas{width","#wrap12{position:relative}#wrap12.sky{background:linear-gradient(#8fbfdd,#cfe3ee 70%)}#hud{position:absolute;left:12px;top:10px;pointer-events:none;color:#14222c;font-size:14px;line-height:1.45;background:rgba(255,255,255,.72);border-radius:8px;padding:6px 10px;font-variant-numeric:tabular-nums}#hud1{font-weight:600;font-size:15px}[hidden]{display:none!important}.tabs{margin:0 0 10px}.fly{grid-template-columns:auto minmax(0,1fr) 3.4em}.go{background:var(--hot);border-color:var(--hot);color:light-dark(#fff,#120d0b);min-width:104px}.sel{font-size:14px;color:var(--soft)}select{width:100%;min-height:44px;margin:2px 0 10px;padding:8px 10px;font:600 16px/1.2 inherit;font-family:inherit;color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:8px}#ffact{margin:12px 0 0}\ncanvas{width")
s=re.sub(r"<title>.*?</title>","<title>Rocket flight replay</title>",s)
s=re.sub(r"<h1>.*?</h1>\n<p>.*?</p>","<h1>Rocket flight replay</h1>\n<p>Press Play. Drag to look around, pinch to zoom.<br>Version 14: long body, softer and closer landings. Two ideas to approve are in Look at the parts.</p>",s)
s=re.sub(r'(<meta name="claude:search" content=").*?"',r'\1Interactive 3D replay of simulated flights of a hobby landing rocket, from launch to touchdown. Choose a flight by wind strength, play, scrub or slow it down, and follow the rocket or see the whole path. A parts viewer shows the legs, fins, claws and gimbal."',s)
R('<button id="rs12">Reset view</button>','<button id="rs12">Reset view</button>\n<button id="seeP" class="wide" aria-pressed="false">See inside the tail</button>')
R("canvas{width",".wide{grid-column:1/-1}#fsel{width:100%;max-width:100%;min-width:0;text-overflow:ellipsis}canvas{width")
open('index.html','w').write(s);print(len(s))
