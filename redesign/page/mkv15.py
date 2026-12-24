# v14 -> v15: interlocking claws are in the design, grid fins and the "ideas" block are gone
import re
s=open('index_v14_final.html').read()
def R(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
i=s.index("const gridOn=new THREE.Group()");j=s.index("const ground=add(S,"); s=s[:i]+s[j:]
R("let lock=false,gridWant=false,th=.6","let th=.6")
R("const O0=lock?31:20.6,O1=lock?36:24.8;clawM.forEach(m=>m.geometry=shells[lock?1:0]);","const O0=CL0,O1=CL1;")
R("\n gridOn.visible=gridWant;gridOn.position.y=235*x;grids.forEach(v=>v.rotation.z=(-90+90*ease((p-.1)/.35))*D);","")
R("shells=[clawGeo(0,1,1),clawGeo(12,5,.38)],clawM=[],claws=","CL0=31,CL1=36,shell=clawGeo(12,5,.38),claws=")
R("clawM.push(add(c,shells[0],steel));","add(c,shell,steel);")
i=s.index("let seenL=false;const show=");j=s.index("$('rs12').onclick="); s=s[:i]+s[j:]
i=s.index("<h2>Two ideas for you to approve</h2>");j=s.index('<div class="ctl one">'); s=s[:i]+s[j:]
R('<button id="zc12">View from below</button>','<button id="zc12">View from below</button>\n<button id="zk12">See the claws</button>')
R("$('px12').onclick=","$('zk12').onclick=()=>{play=0;if(tg)apart(0);sl.value=100;th=1.0;ph=2.45;dist=250;ty=-14;tx=tzv=0;draw();};\n$('px12').onclick=")
# fit: the interlocking tips reach further, so the claws hold at 35.5 and open to 40. Collar and fins sit lower, tail ends higher, ring gets four notches
R("CL0=31,CL1=36","CL0=35.5,CL1=40")
R("[16,-31],[19,-29],[19,-25],[16,-23]","[16,-39.3],[19,-37.3],[19,-33.3],[16,-31.3]")
R("f.moveTo(15.5,-36);f.quadraticCurveTo(52,-54,100,-112);f.quadraticCurveTo(102,-144,98,-178);f.quadraticCurveTo(54,-138,15.5,-126)","f.moveTo(15.5,-46);f.quadraticCurveTo(52,-60,100,-112);f.quadraticCurveTo(102,-144,98,-185);f.quadraticCurveTo(54,-145,15.5,-126)")
R("lathe([[36.9,-6],[39.75,-6],[39.75,84],[36.9,84],[36.9,-6]],bodyM,body)","lathe([[36.9,3],[39.75,3],[39.75,84],[36.9,84],[36.9,3]],bodyM,body)")
R("bodyM","bodyM",s.count("bodyM"));R("M(0x888780,.7),0,-6,0)","M(0x888780,.7),0,3,0)")
R("add(ringIn,up(annulus(30.8,35),-3.5,4.5,.6),ringM);","""add(ringIn,up(annulus(30.8,35),.4,4.5,.5),ringM);{const s=new THREE.Shape();s.absarc(0,0,35,0,2*PI);const h=new THREE.Path(),n=360;for(let i=0;i<=n;i++){const t=-i/n*2*PI,a=Math.abs(Math.atan2(Math.sin(t),Math.abs(Math.cos(t))))/D,r=a>18.5&&a<29.5?34:30.8;i?h.lineTo(r*Math.cos(t),r*Math.sin(t)):h.moveTo(r*Math.cos(t),r*Math.sin(t));}s.holes.push(h);add(ringIn,up(s,-3.5,.5,0),ringM);}""")
open('index_v15_final.html','w').write(s);print(len(s))
