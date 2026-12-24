# v9 (plain nose) -> v13: finished rocket. Two shells, one joint, electronics tray, 55 mm shorter
import re
s=open('index_v9_plain.html').read()
def R(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
i=s.index("const topG=new THREE.Group();");j=s.index("// Landing legs: fold DOWN")
s=s[:i]+'''const topG=new THREE.Group();S.add(topG);lathe([[36.9,84],[39.7,84],[39.7,135.8],[38,135.8],[38,154],[36.1,154],[36.1,124],[34.9,124],[34.9,122.6],[36.9,120.4],[36.9,84]],skin,topG);
// Body and nose: one print, held by three screws
const J=136,NB=334.4,noseG=new THREE.Group();S.add(noseG);
{const N=40,L=119,b=39.7,q=(b*b+L*L)/(2*b),f=y=>Math.max(0,Math.sqrt(q*q-y*y)+b-q),o=[],n=[];for(let i=0;i<=N;i++){const y=L*i/N;o.push([f(y),NB+y]);if(y<116)n.unshift([Math.max(0,f(y)-1.2),NB+y]);}
lathe([[38.5,J+.2],[39.7,J+.2]].concat(o,n,[[38.5,J+.2]]),skin,noseG);}
// Electronics tray: floor, collar and one upright plate, one print
const trayG=new THREE.Group(),screwG=new THREE.Group();S.add(trayG,screwG);
lathe([[0,124],[36.7,124],[36.0,127],[36.0,151],[34.5,151],[34.5,127],[0,127],[0,124]],trayM,trayG);lathe([[0,123.9],[34.6,123.9],[34.6,123.7],[0,123.7]],steel,trayG);
{const t=box(-28,127,28,290,5);[[150,172],[182,204],[214,236],[246,268]].forEach(([a,b])=>{const h=new THREE.Path();h.moveTo(-6,a);h.lineTo(6,a);h.lineTo(6,b);h.lineTo(-6,b);h.closePath();t.holes.push(h);});add(trayG,ex(t,-1,1,.3),trayM);
 [1,-1].forEach(k=>{const g=new THREE.Shape();g.moveTo(1,127);g.lineTo(22,127);g.lineTo(1,152);g.closePath();const m=add(trayG,ex(g,-1,1,.2),trayM);m.rotation.y=-k*PI/2;m.position.x=k*24;const n=add(trayG,ex(g,-1,1,.2),trayM);n.rotation.y=k*PI/2;n.position.x=k*24;});
 add(trayG,ex(box(-18,162,18,238,2),4,5.6,.2),pcbM);[[-13,168],[13,168],[-13,232],[13,232]].forEach(p=>{cz(trayG,2.2,1,4,trayM,p[0],p[1]);cz(trayG,1.9,5.6,7,pinM,p[0],p[1]);});
 [[-8,186,8,202,1.6],[-12,214,-2,224,1.2],[4,212,12,222,2]].forEach(c=>add(trayG,ex(box(c[0],c[1],c[2],c[3],.6),5.6,5.6+c[4],.1),chipM));
 add(trayG,ex(box(-14,168,14,176,1),5.6,13,.3),connM);
 add(trayG,ex(box(-11,262,11,284,1.5),2,8,.3),gpsM);
 add(trayG,ex(box(-15,226,15,284,3),-18,-3,1),batM);[238,272].forEach(y=>add(trayG,ex(box(-16,y-4,16,y+4,1),-19,1.6,.4),strapM));}
[30,150,270].forEach(a=>{const q=new THREE.Group();q.rotation.y=a*D;trayG.add(q);cxl(q,3.6,31,35.6,trayM,145,0);const p=new THREE.Group();p.rotation.y=a*D;screwG.add(p);cxl(p,2.8,39.6,41.2,pinM,145,0);cxl(p,1.5,31,39.6,pinM,145,0);});
// Arming pin: pull it at the pad
const flagG=new THREE.Group();S.add(flagG);flagG.rotation.y=-90*D;cxl(flagG,1.2,20,46,pinM,196,0);add(flagG,ex(box(44,166,45.2,198,.4),-6,6,.2),tagM);
'''+s[j:]
R("const skin=M(","const trayM=M(0x3f454b,1),pcbM=M(0x1f7a4d,1),chipM=M(0x1c1e20,1),connM=M(0xe9e6df,1),gpsM=M(0xcfc6a8,1),batM=M(0x3c6fb0,1),strapM=M(0x222426,1),tagM=M(0xd43a10,1);\nconst skin=M(")
R("add(q,ex(ck,z[0],z[1],.6),hold)","add(q,ex(ck,z[0],z[1],.6),skin)")
# four gas vents drawn as dark slots between the legs
R("const ground=add(S,","[0,90,180,270].forEach(a=>{const q=new THREE.Group();q.rotation.y=a*D;topG.add(q);const v=add(q,ex(box(-9,-2.6,9,2.6,2.5),39.3,39.9,0),M(0x1a1a1a,1),0,117,0);});\nconst ground=add(S,")
R("noseG.position.y=70*x;","noseG.position.y=235*x;trayG.position.y=62*x;flagG.visible=mode==='parts'&&p<.03;screwG.children.forEach(o=>{const a=o.rotation.y;o.position.set(26*x*Math.cos(a),0,-26*x*Math.sin(a));});")
R("ty=195;};","ty=165;};")
R("$('zh12').onclick=()=>{play=0;th=.62;ph=1.6;dist=640;ty=390;","$('zh12').onclick=()=>{play=0;if(!tg)apart(1);th=.5;ph=1.4;dist=Math.max(760,560/Math.min(1,w.clientWidth/w.clientHeight));ty=265;")
R("th=.62;ph=1.5;dist=760;ty=400;","th=.62;ph=1.42;dist=Math.max(1700,1500/Math.min(1,w.clientWidth/w.clientHeight));ty=270;")
for a,b in [("Zoom to the nose","See the electronics"),("Lift the nose off","Take it apart")]: R(a,b)
i=s.index('<div class="key">');j=s.index("</main>")
s=s[:i]+'<div class="key">\n'+"\n".join(f'<span><i style="background:{c};outline:1px solid var(--line)"></i>{t}</span>' for c,t in [("#d3cec6","Outside: just two prints, the tail and the body with nose"),("#3f454b","Electronics tray, one print"),("#1f7a4d","Flight computer (space held, not chosen)"),("#3c6fb0","Battery"),("#2b2e32","Folding legs (4)"),("#e0dcd5","Fins, drop off with the first motor")])+'\n</div>\n'+s[j:]
open('index_v13_final.html','w').write(s);print(len(s))
