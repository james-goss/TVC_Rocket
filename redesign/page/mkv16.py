# v15 -> v16: one-piece feet, GPS chip on the board, no straps, one screw size. Two add-ons shown for approval: side fans and fold-out fins
s=open('index_v15_final.html').read()
def R(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# feet: ball and socket are one soft print
R("add(f,new THREE.SphereGeometry(20,40,28),foam,0,-LL,0);","add(f,new THREE.SphereGeometry(20,40,28),foam,0,-LL,0);add(f,new THREE.CylinderGeometry(8.6,10.5,26,36),foam,0,-LL+27,0);")
# electronics: board in slots with one screw, GPS chip on the board, battery in a printed pocket
R("[[-13,168],[13,168],[-13,232],[13,232]].forEach(p=>{cz(trayG,2.2,1,4,trayM,p[0],p[1]);cz(trayG,1.9,5.6,7,pinM,p[0],p[1]);});","cz(trayG,2.2,1,4,trayM,13,232);cz(trayG,1.9,5.6,7,pinM,13,232);[1,-1].forEach(k=>add(trayG,ex(box(k>0?16.5:-20.5,164,k>0?20.5:-16.5,224,.8),.8,7.2,.3),trayM));")
R("[4,212,12,222,2]","[8,190,14,196,1.4],[8,204,14,210,1.4]")
R("add(trayG,ex(box(-11,204,11,226,1.5),-8,-2,.3),gpsM);","add(trayG,ex(box(-7.75,217,7.75,232.5,.8),5.6,11.9,.3),gpsM);")
R("[140,173].forEach(y=>add(trayG,ex(box(-16,y-4,16,y+4,1),-19,1.6,.4),strapM));","[1,-1].forEach(k=>add(trayG,ex(box(k>0?15.2:-17.2,127,k>0?17.2:-15.2,178,.6),-19.6,-1,.3),trayM));add(trayG,ex(box(-17.2,140,17.2,160,.8),-20.8,-18.6,.3),trayM);")
R("[-12,214,-2,224,1.2]","[-14,204,-6,212,1.2]")
R("cxl(p,2.8,39.6,41.2,pinM,196,0);cxl(p,1.5,33,39.6,pinM,196,0);","cxl(p,1.9,39.6,40.9,pinM,196,0);cxl(p,1,34,39.6,pinM,196,0);")
# add-ons
old=open('index_v14_final.html').read();i=old.index("const gridOn=new THREE.Group()");j=old.index("const ground=add(S,",i);grid=old[i:j].replace("S.add(gridOn);","noseG.add(gridOn);")
fans=r'''// Side fans: two small motors with propellers in cross tunnels, so the rocket can push its top sideways when no motor is burning
const FY=[288,330],FR=19,uFan={value:0},cut=(m,tun)=>{m.onBeforeCompile=h=>{h.uniforms.uFan=uFan;h.vertexShader=h.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vQ;').replace('#include <begin_vertex>','#include <begin_vertex>\nvQ=position;');h.fragmentShader=h.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vQ;uniform float uFan;').replace('void main() {',tun?'void main() {\nif(length(vec2(vQ.y,vQ.x))>39.5)discard;':'void main() {\nif(uFan>.5&&(length(vec2(vQ.z,vQ.y-288.))<19.||length(vec2(vQ.x,vQ.y-330.))<19.))discard;');};return m;};
const fanG=new THREE.Group(),props=[];noseG.add(fanG);fanG.visible=false;cut(noseSkin,0);
FY.forEach((y,n)=>{const q=new THREE.Group();q.position.y=y;q.rotation.y=n?0:PI/2;fanG.add(q);const tm=cut(M(0x565c61,1),1),g=new THREE.CylinderGeometry(FR,FR,80,64,60,true);g.rotateX(PI/2);const p=g.attributes.position,a=new Float32Array(p.array);add(q,g,tm);
 cz(q,4.3,-10,10,pinM,0,0);[0,120,240].forEach(d=>{const b=add(q,new THREE.BoxGeometry(15,2,3),trayM,0,0,-7);b.position.set(11.6*Math.cos(d*D),11.6*Math.sin(d*D),-7);b.rotation.z=d*D;});
 const r=new THREE.Group();r.position.z=12;q.add(r);cz(r,3.2,-2,2.5,finRed,0,0);[0,1,2].forEach(k=>{const h=new THREE.Group();h.rotation.z=k*120*D;r.add(h);const b=add(h,new THREE.BoxGeometry(14.6,6,.9),finRed,10,0,0);b.rotation.x=.45;});props.push(r);});
const setAdd=(f,g)=>{uFan.value=f?1:0;fanG.visible=!!f;gridOn.visible=!!g;};
'''
R("const ground=add(S,",grid+fans+"const ground=add(S,")
R("const skin=M(0xd3cec6,1),","const skin=M(0xd3cec6,1),noseSkin=M(0xd3cec6,1),finRed=M(0xe2562b,1),")
R("[38.7,J+6],[36.4,J+2],[36.4,J-18]]),skin,noseG);}","[38.7,J+6],[36.4,J+2],[36.4,J-18]]),noseSkin,noseG);}")
R("let th=.6,","let wantF=false,wantG=false,th=.6,")
R("legs.forEach(q=>{q.v.rotation.z=legA*D;});","legs.forEach(q=>{q.v.rotation.z=legA*D;});setAdd(wantF,wantG);grids.forEach(v=>v.rotation.z=(-90+90*ease((p-.1)/.35))*D);")
R("$('px12').onclick=","""const seeTop=()=>{play=0;if(tg)apart(0);sl.value=100;th=.35;ph=1.3;dist=Math.max(620,430/Math.min(1,w.clientWidth/w.clientHeight));ty=345;tx=tzv=0;draw();};
$('aF').onclick=()=>{wantF=!wantF;press('aF',wantF);$('aF').textContent=wantF?'Take the fans off':'Show the side fans';wantF?seeTop():draw();};
$('aG').onclick=()=>{wantG=!wantG;press('aG',wantG);$('aG').textContent=wantG?'Take the fins off':'Show the fold-out fins';wantG?seeTop():draw();};
$('px12').onclick=""")
R('<div class="key">\n','''<h2>Two add-ons for you to approve</h2>
<p>Neither is in the design yet.</p>
<div class="btn"><button id="aF" aria-pressed="false">Show the side fans</button><button id="aG" aria-pressed="false">Show the fold-out fins</button></div>
<p><b>Side fans:</b> two small motors with propellers inside the body, blowing sideways through round holes. They hold it upright near the top, where no rocket motor is burning. 4 pieces, plus two driver chips on the flight controller.</p>
<p><b>Fold-out fins:</b> four identical printed fins near the nose. The air holds them shut going up and opens them coming down. They stop it falling at an angle. 4 pieces, no springs or servos.</p>
<table><thead><tr><th></th><th scope="col">Now</th><th scope="col">Fans</th><th scope="col">Fins</th><th scope="col">Both</th></tr></thead><tbody>__ADD__</tbody></table>
<p>420 simulated flights each, on the same days, wind 0 to 7 m/s. The fans need about 17 g of push each. That still has to be measured on a bench. With both add-ons at half strength it landed all 140 test flights and leaned 25°.</p>
<div class="key">
''')
rows=[('Lands well','98.8%','99.8%','99.0%','99.5%'),('Most it leans','42°','39°','32°','21°'),('Leans past 45°','36%','15%','29%','9%'),('Miss, typical','4.3 m','2.6 m','4.1 m','2.6 m'),('Height','60 m','56 m','58 m','54 m')]
R("__ADD__",''.join('<tr><th scope="row">%s</th>%s</tr>'%(r[0],''.join('<td>%s</td>'%c for c in r[1:])) for r in rows))
open('index_v16_final.html','w').write(s);print(len(s))
