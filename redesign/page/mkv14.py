# v13 (short) -> v14: back to the long body, bigger drop-off fins, two ideas to approve (interlocking claws, grid fins)
s=open('index_v13_final.html').read()
def R(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# long body: joint at 205, nose base at 389.4, wall 1.0 above the joint
R("[39.7,84],[39.7,135.8],[38,135.8],[38,154],[36.1,154],[36.1,124],","[39.7,84],[39.7,204.8],[38.1,204.8],[38.1,124],")
R("const J=136,NB=334.4,","const J=205,NB=389.4,"); R("f(y)-1.2),NB+y]","f(y)-1),NB+y]")
R("lathe([[38.5,J+.2],[39.7,J+.2]].concat(o,n,[[38.5,J+.2]]),skin,noseG);}","lathe([[36.4,J-18],[37.9,J-18],[37.9,J+.2],[39.7,J+.2]].concat(o,n,[[38.7,J+6],[36.4,J+2],[36.4,J-18]]),skin,noseG);}")
# tray: lower and simpler, battery behind, flight computer in front
i=s.index("lathe([[0,124],[36.7,124]");j=s.index("// Arming pin")
s=s[:i]+'''lathe([[0,124],[36.7,124],[36.7,127],[0,127],[0,124]],trayM,trayG);lathe([[0,123.9],[34.6,123.9],[34.6,123.7],[0,123.7]],steel,trayG);
{const t=box(-28,127,28,240,5);[[186,202],[212,228]].forEach(([a,b])=>{const h=new THREE.Path();h.moveTo(-6,a);h.lineTo(6,a);h.lineTo(6,b);h.lineTo(-6,b);h.closePath();t.holes.push(h);});add(trayG,ex(t,-1,1,.3),trayM);
 [1,-1].forEach(k=>{const g=new THREE.Shape();g.moveTo(1,127);g.lineTo(26,127);g.lineTo(26,187);g.lineTo(23,187);g.lineTo(1,150);g.closePath();[1,-1].forEach(e=>{const m=add(trayG,ex(g,-1,1,.2),trayM);m.rotation.y=-e*PI/2;m.position.x=k*24;});});
 add(trayG,ex(box(-18,162,18,238,2),4,5.6,.2),pcbM);[[-13,168],[13,168],[-13,232],[13,232]].forEach(p=>{cz(trayG,2.2,1,4,trayM,p[0],p[1]);cz(trayG,1.9,5.6,7,pinM,p[0],p[1]);});
 [[-8,186,8,202,1.6],[-12,214,-2,224,1.2],[4,212,12,222,2]].forEach(c=>add(trayG,ex(box(c[0],c[1],c[2],c[3],.6),5.6,5.6+c[4],.1),chipM));
 add(trayG,ex(box(-14,168,14,176,1),5.6,13,.3),connM);
 add(trayG,ex(box(-11,204,11,226,1.5),-8,-2,.3),gpsM);
 add(trayG,ex(box(-15,129,15,184,3),-18,-3,1),batM);[140,173].forEach(y=>add(trayG,ex(box(-16,y-4,16,y+4,1),-19,1.6,.4),strapM));}
[30,150,270].forEach(a=>{const p=new THREE.Group();p.rotation.y=a*D;screwG.add(p);cxl(p,2.8,39.6,41.2,pinM,196,0);cxl(p,1.5,33,39.6,pinM,196,0);});
'''+s[j:]
R("cxl(flagG,1.2,20,46,pinM,196,0);add(flagG,ex(box(44,166,45.2,198,.4),-6,6,.2),tagM);","cxl(flagG,1.2,20,46,pinM,226,0);add(flagG,ex(box(44,194,45.2,228,.4),-6,6,.2),tagM);")
# drop-off fins, 68 cm2 each
R("f.moveTo(15.5,-46);f.quadraticCurveTo(42,-62,82,-116);f.quadraticCurveTo(84,-141,81,-166);f.quadraticCurveTo(46,-134,15.5,-126);","f.moveTo(15.5,-36);f.quadraticCurveTo(52,-54,100,-112);f.quadraticCurveTo(102,-144,98,-178);f.quadraticCurveTo(54,-138,15.5,-126);")
# claws: plain or interlocking, same function, both claws always identical
R("function clawGeo(){","function clawGeo(SEAM,ZC,KE){")
R("const sc=3,end=len-u0,edge=()=>.3,","const sc=SEAM+3,end=len-u0,edge=z=>.3-SEAM*Math.max(-1,Math.min(1,z/ZC)),")
R("e=(u-s0)*1;","e=(u-s0)*(z<ZC?KE:1);")
R("shell=clawGeo(),claws=","shells=[clawGeo(0,1,1),clawGeo(12,5,.38)],clawM=[],claws=")
R("add(c,shell,steel);","clawM.push(add(c,shells[0],steel));")
# grid fins: hang flat while climbing, the air swings them out on the way down
R("const ground=add(S,",'''const gridOn=new THREE.Group(),grids=[45,135,225,315].map(a=>{const q=new THREE.Group();q.rotation.y=a*D;gridOn.add(q);[1,-1].forEach(k=>add(q,ex(box(38.6,354,45,362.6,2),k>0?23:-25.6,k>0?25.6:-23,.4),skin));cz(q,1.5,-26,26,pinM,42.2,358.4);
 const v=new THREE.Group();v.position.set(42.2,358.4,0);q.add(v);const bar=(x0,z0,x1,z1,t)=>{const L=Math.hypot(x1-x0,z1-z0),m=add(v,new THREE.BoxGeometry(L+t*.6,11,t),legM,(x0+x1)/2,4.6,(z0+z1)/2);m.rotation.y=-Math.atan2(z1-z0,x1-x0);};
 const x0=3,x1=49,h=22;bar(x0,-h,x1,-h,1.6);bar(x0,h,x1,h,1.6);bar(x0,-h,x0,h,1.6);bar(x1,-h,x1,h,1.6);cz(v,3,-21,21,legM,0,0);
 [1,-1].forEach(sg=>{for(let c=-90;c<=90;c+=15.5){const P=[];const xm=(x0+x1)/2;[[x0-xm,sg*(x0-xm)+c],[x1-xm,sg*(x1-xm)+c],[sg*(-h-c),-h],[sg*(h-c),h]].forEach(p=>{if(Math.abs(p[0])<=x1-xm+.01&&Math.abs(p[1])<=h+.01&&!P.some(o=>Math.hypot(o[0]-p[0],o[1]-p[1])<.5))P.push(p);});if(P.length>1)bar(P[0][0]+xm,P[0][1],P[1][0]+xm,P[1][1],.9);}});
 return v;});S.add(gridOn);gridOn.visible=false;
const ground=add(S,''')
R("let th=.6,ph=1.42,","let lock=false,gridWant=false,th=.6,ph=1.42,")
# parts viewer: positions for the longer body, wider claw opening for the interlocking look
R("claws.forEach(c=>c.rotation.z=(p<.05?20.6:p<.5?24.8:p<.8?24.8-20.8*(p-.5)/.3:4)*D);","const O0=lock?31:20.6,O1=lock?36:24.8;clawM.forEach(m=>m.geometry=shells[lock?1:0]);claws.forEach(c=>c.rotation.z=(p<.05?O0:p<.5?O1:p<.8?O1-(O1-4)*(p-.5)/.3:4)*D);\n gridOn.visible=gridWant;gridOn.position.y=235*x;grids.forEach(v=>v.rotation.z=(-90+90*ease((p-.1)/.35))*D);")
R("dist=Math.max(1420,1420/Math.min(n,1.0));tx=tzv=0;ty=165;","dist=Math.max(1560,1560/Math.min(n,1.0));tx=tzv=0;ty=145;")
R("dist=Math.max(760,560/Math.min(1,w.clientWidth/w.clientHeight));ty=265;","dist=Math.max(760,560/Math.min(1,w.clientWidth/w.clientHeight));ty=245;")
R("dist=Math.max(1700,1500/Math.min(1,w.clientWidth/w.clientHeight));ty=270;","dist=Math.max(1850,1720/Math.min(1,w.clientWidth/w.clientHeight));ty=290;")
R("dist=1250;ty=200;","dist=1350;ty=210;")
R('<div class="ctl one">','<h2>Two ideas for you to approve</h2>\n<p>Neither is in the design yet. Tap to see each one.</p>\n<div class="btn"><button id="opL" aria-pressed="false">Interlocking claws</button><button id="opG" aria-pressed="false">Grid fins</button></div>\n<p id="opT"></p>\n<h2>Look around</h2>\n<div class="ctl one">')
R("$('rs12').onclick=",'''let seenL=false;const show=()=>w.scrollIntoView({block:'start',behavior:calm?'auto':'smooth'});const opText=()=>{$('opT').textContent=gridWant?'Grid fins: when the landing motor lights it leans about 11° instead of 38°. Adds 4 fins and 4 pins and costs about 3 m of height. It does not land more often.':lock?'Interlocking claws: still two identical steel parts. With a careful build they land the same as the plain ones (99.8% of 420 test flights each). With loose linkages they land 99.3%, against 95.5% for plain.':seenL?'Plain claws: this is what the design has now.':'';press('opL',lock);press('opG',gridWant);};
$('opL').onclick=()=>{play=0;lock=!lock;seenL=true;gridWant=false;show();opText();if(tg)apart(0);sl.value=100;th=1.0;ph=2.45;dist=250;ty=-14;tx=tzv=0;draw();};
$('opG').onclick=()=>{play=0;gridWant=!gridWant;lock=seenL=false;show();opText();if(tg)apart(0);sl.value=100;if(gridWant){home();ph=1.2;dist*=.62;ty=330;}else home();draw();};
$('rs12').onclick=''')
R(".key{display","h2{font:800 24px/1.1 \"Sofia Sans Condensed\",\"Arial Narrow\",sans-serif;margin:26px 0 4px}#opT{margin:12px 0 0}#uiP h2:first-child{margin-top:14px}#uiP h2+p{margin-bottom:8px}\n.key{display")
open('index_v14_final.html','w').write(s);print(len(s))
