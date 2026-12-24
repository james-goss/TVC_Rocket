# v7 (nose petals) -> v8: petals removed, four small fixed fins printed as part of the nose cone, bottom fins resized
import re
s=open('index_v7_smallfins.html').read()
def R(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
i=s.index("// Nose petals: four curved");j=s.index("// Landing legs: fold DOWN")
s=s[:i]+'''// Plain body tube, then the nose cone printed as one piece
const SEAM=341;
lathe([[36.9,136.4],[39.7,136.4],[39.7,SEAM-.4],[36.9,SEAM-.4],[36.9,136.4]],skin,topG);
const noseG=new THREE.Group(),nfG=new THREE.Group();S.add(noseG);noseG.add(nfG);
lathe([[36.9,SEAM],[39.7,SEAM],[39.7,389.4]].concat([...Array(41)].map((_,i)=>{const L=119,b=39.7,q=(b*b+L*L)/(2*b),y=L*i/40;return [Math.max(0,Math.sqrt(q*q-y*y)+b-q),389.4+y];})),skin,noseG);
lathe([[35.4,SEAM-14],[36.7,SEAM-14],[36.7,SEAM+4],[35.4,SEAM+4],[35.4,SEAM-14]],skin,noseG);
'''+s[j:]
i=s.index("const pa=PO*ease(");j=s.index("\n",i);s=s[:i]+"noseG.position.y=70*x;"+s[j:]
R("petG.visible=!hide;","")
R("$('zc12').onclick=()=>{play=0;th=.62;ph=2.35;dist=1150;ty=230;","$('zc12').onclick=()=>{play=0;th=.62;ph=2.35;dist=1250;ty=200;")
R("th=1.1;ph=1.5;dist=520;ty=375;","th=.62;ph=1.5;dist=760;ty=400;")
R("dist=560;ty=375;","dist=640;ty=390;")
for a,b in [("Zoom to the petals","Zoom to the nose"),("Pull petals apart","Lift the nose off")]: R(a,b)
i=s.index('<div class="key">');j=s.index("</main>")
s=s[:i]+'<div class="key">\n'+"\n".join(f'<span><i style="background:{c};outline:1px solid var(--line)"></i>{t}</span>' for c,t in [("#d3cec6","Body tube and nose cone"),("#e0dcd5","Fins, drop off with the first motor"),("#2b2e32","Folding legs (4)")])+'\n</div>\n'+s[j:]
s=re.sub(r'aria-label="3D model[^"]*"','aria-label="3D model of the landing rocket with folding legs"',s)
s=re.sub(r'<h1>.*?</h1>','<h1>Landing rocket</h1>',s)
s=s.replace('<button id="bd12" aria-pressed="false">Hide the petals</button>\n','')
R("$('bd12').onclick=()=>{hide=!hide;press('bd12',hide);draw();};\n","");s=s.replace("press('bd12',false);","")
assert 'petal' not in s.split('</head>')[1].lower(),[m.start() for m in re.finditer('petal',s)]
open('index_v9_plain.html','w').write(s);print(len(s))
