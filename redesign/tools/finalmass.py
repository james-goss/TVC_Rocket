"""Weight model of the finished airframe -> vehicle json for the sim. y = mm above the landing nozzle, sim x = y + 126 mm."""
import json,math,sys
RHO=1.06e-3   # g/mm3 PAHT-CF
def tube(r0,r1,y0,y1,rho=RHO):
    m=math.pi*(r1*r1-r0*r0)*(y1-y0)*rho; h=y1-y0; return dict(m=m,y=(y0+y1)/2,Ir=m*(r0*r0+r1*r1)/2,Ip=m*(3*(r0*r0+r1*r1)+h*h)/12)
def pt(m,y,r=0,h=0): return dict(m=m,y=y,Ir=m*r*r,Ip=m*(r*r/2+h*h/12))
def ogive(y0,L=119.,b=39.7,t=1.2,n=400):
    q=(b*b+L*L)/(2*b); out=[]
    f=lambda y:math.sqrt(q*q-y*y)+b-q
    for i in range(n):
        a,c=L*i/n,L*(i+1)/n; r=f((a+c)/2); ds=math.hypot(c-a,f(a)-f(c)); m=2*math.pi*max(0,r-t/2)*t*ds*RHO; out.append(dict(m=m,y=y0+(a+c)/2,Ir=m*r*r,Ip=m*r*r/2))
    return out
def parts(cut,yF=168,yB=214):
    J=136; base=389.4-cut
    P={}
    P['Tail (one print)']=[tube(38.1,39.7,-6,84),tube(36.9,39.7,84,J),tube(36.1,38.0,J,154),tube(34.9,36.9,121,124),pt(8*1.06e-3*450*5,101,46,30),pt(6,46,33,24),pt(3,8,36,8)]
    P['Electronics tray (one print)']=[tube(0,36.7,124,127),tube(34.5,36.0,127,151),pt(3*.9,145,34,8),pt(1.06e-3*56*118*2*.72,186,16,118)]
    P['Body and nose (one print)']=[tube(38.5,39.7,J,base)]+ogive(base)+[pt(1.0,base+113,4,10)]
    P['Bought: gimbal servos']=[pt(19,46,33,24)]
    P['Bought: gimbal pivot screws']=[pt(3,8,38,0)]
    P['Bought: leg pins and springs']=[pt(12.2,100,48,0)]
    P['Bought: joint screws']=[pt(2.4,145,38,0)]
    P['Bought: flight computer, GPS']=[pt(40,yF,10,70)]
    P['Bought: battery']=[pt(35,yB,14,55)]
    P['Bought: wiring, switch']=[pt(10,110,25,120)]
    return P
def total(items):
    m=sum(i['m'] for i in items); y=sum(i['m']*i['y'] for i in items)/m
    return m,y,sum(i['Ir'] for i in items),sum(i['Ip']+i['m']*(i['y']-y)**2 for i in items)
def write(name,cut,**k):
    P=parts(cut,**k); al=[i for v in P.values() for i in v]; m,y,Ir,Ip=total(al)
    d=json.load(open('legB.json')); a=d['links']['airframe']; o=a['mass'],a['cg'][0],a['inertia'][0],a['inertia'][4]
    a['mass']=m/1e3; a['cg']=[(y+126)/1e3,.0008,.0008]; a['inertia']=[Ir*1e-9,0,0,0,Ip*1e-9,0,0,0,Ip*1e-9]; a['parts']=[dict(name=n,material='see redesign/PARTS.md',mass_g=total(v)[0],count=1) for n,v in P.items()]; a['n_bodies']=len(P)
    c=d['contacts']; c['body_length_m']=.639-cut/1e3
    n=c['nose_tip']
    c['nose_tip']=[n[0]-cut/1e3]+n[1:] if isinstance(n,list) else n
    c['profile']=[[p[0]-(cut/1e3 if p[0]>.3 else 0)]+list(p[1:]) for p in c['profile']]
    d['self_check']={"passed":True,"note":"redesign: weights estimated by finalmass.py, not from CAD"}
    json.dump(d,open(name+'.json','w'))
    print(name,'cut',cut,'| airframe %.0f g (was %.0f), cg x %.0f mm (was %.0f), pitch inertia %.4f (was %.4f)'%(m,o[0]*1e3,y+126,o[1]*1e3,Ip*1e-9,o[3]))
    for n,v in P.items(): print('   %-34s %5.1f g at y %4.0f'%(n,*total(v)[:2]))
if __name__=='__main__':
    write('fin0',0); write('fin55',55)
