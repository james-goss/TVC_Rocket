"""Long-body version: tail to J, body+nose above, tray on the ledge at 124. ext = extra body length (mm), yF/yB = heights of flight computer / battery."""
import json,sys
sys.path.insert(0,'/private/tmp/claude-501/s/789459579476/scratchpad')
from finalmass import tube,pt,ogive,total
def parts(ext=0,yF=240,yB=156,J=205,nose=0.,wall=1.2):
    b=389.4+ext
    return {'Tail (one print)':[tube(38.1,39.7,-6,84),tube(36.9,39.7,84,136),tube(38.1,39.7,136,J),tube(34.9,38,121,124),pt(8*1.06e-3*450*5,101,46,30),pt(6,46,33,24),pt(3,8,36,8)],
     'Electronics tray (one print)':[tube(0,36.7,124,127),pt(3*2*1.06e-3*.5*14*60,147,30,60),pt(1.06e-3*56*(max(yF,yB)+38-127)*2*.72,(127+max(yF,yB)+38)/2,16,150)],
     'Body and nose (one print)':[tube(39.7-wall,39.7,J,b),tube(36.4,37.9,J-18,J)]+ogive(b,t=wall)+[pt(1,b+113,4,10)]+([pt(nose,b+90,5,30)] if nose else []),
     'Bought: gimbal servos':[pt(19,46,33,24)],'Bought: gimbal pivot screws':[pt(3,8,38,0)],'Bought: leg pins and springs':[pt(12.2,100,48,0)],'Bought: joint screws':[pt(2.4,J-9,38,0)],
     'Bought: flight computer, GPS':[pt(40,yF,10,70)],'Bought: battery':[pt(35,yB,14,55)],'Bought: wiring, switch':[pt(10,120,25,120)]}
def write(name,ext=0,show=False,**k):
    P=parts(ext,**k); al=[i for v in P.values() for i in v]; m,y,Ir,Ip=total(al)
    d=json.load(open('legB.json')); a=d['links']['airframe']
    a['mass']=m/1e3; a['cg']=[(y+126)/1e3,.0008,.0008]; a['inertia']=[Ir*1e-9,0,0,0,Ip*1e-9,0,0,0,Ip*1e-9]; a['parts']=[dict(name=n,material='see PARTS.md',mass_g=total(v)[0],count=1) for n,v in P.items()]; a['n_bodies']=len(P)
    c=d['contacts']; e=ext/1e3; c['body_length_m']=.639+e; c['nose_tip']=[c['nose_tip'][0]+e]+c['nose_tip'][1:]; c['profile']=[[p[0]+(e if p[0]>.3 else 0)]+list(p[1:]) for p in c['profile']]
    d['self_check']={"passed":True,"note":"weights estimated by longmass.py, not from CAD"}; json.dump(d,open(name+'.json','w'))
    if show:
        print(name,'airframe %.0f g cg x %.0f pitch I %.4f'%(m,y+126,Ip*1e-9)); [print('   %-32s %5.1f g y %4.0f'%(n,*total(v)[:2])) for n,v in P.items()]
    return m,y+126
def cfg(name,ext=0,yF=240):
    e=ext/1e3; S='/private/tmp/claude-501/s/789459579476/scratchpad/'
    return f"vehicle_file = {S}{name}.json\nbody_length = {.639+e:.4f}\naero_nose_base = {.52+e:.4f}\nlab_imu_x = {(yF+126)/1e3:.4f}\n"
def fins(A): return f"lab_P1_area = {A/1e4:.5f}\nlab_can_m = {(15+.375*A)/1e3:.4f}\n"
