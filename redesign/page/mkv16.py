# v15 -> v16: one-piece feet, GPS chip on the board, no straps, one screw size. Side fans and fold-out fins were shown and turned down (commit 400a970)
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
open('index_v16_final.html','w').write(s);print(len(s))
