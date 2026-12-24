import csv,math,json,bisect
O='/private/tmp/claude-501/s/789459579476/scratchpad/'
def qm(a,b): w,x,y,z=a;W,X,Y,Z=b; return (w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W)
def rot(q,v): return qm(qm(q,(0,*v)),(q[0],-q[1],-q[2],-q[3]))[1:]
s=math.sqrt(.5)
QW=(s,-s,0,0)              # sim world (z up) -> page world (y up): -90 deg about x
QB=(0,s,s,0)               # page rocket axes -> sim body: half turn about (1,1,0): x<->y, z->-z
assert all(abs(a-b)<1e-9 for a,b in zip(rot(QB,(0,1,0)),(1,0,0))) and all(abs(a-b)<1e-9 for a,b in zip(rot(QB,(1,0,0)),(0,1,0)))
assert all(abs(a-b)<1e-9 for a,b in zip(rot(QW,(0,0,1)),(0,1,0)))
def petal(q,v,w,i):       # same balance of light spring against the air as the sim
    qi=(q[0],-q[1],-q[2],-q[3]); u=rot(qi,tuple(a-b for a,b in zip(v,w))); L=.12;A=.00744
    az=math.pi/4+i*math.pi/2; er=(0,math.cos(az),math.sin(az)); sp=math.sqrt(sum(c*c for c in u))
    def m(d): st,ct=math.sin(math.radians(d)),math.cos(math.radians(d)); return .002-.6*1.22*A*L/2*sp*(u[0]*st+(u[1]*er[1]+u[2]*er[2])*ct)
    if m(50)>0: return 50
    if m(0)<=0: return 0
    lo,hi=0,50
    for _ in range(12):
        c=(lo+hi)/2
        if m(c)>0: lo=c
        else: hi=c
    return lo
import subprocess,os
def rows(n): return {int(float(x['run'])):{k:float(v) for k,v in x.items()} for x in csv.DictReader(open(O+'res/'+n+'.csv'))}
def replay(run,cf):
    d=O+f'tr/{cf}_{run}'; os.makedirs(d,exist_ok=True)
    for l in('vehicle','motors'):
        if not os.path.lexists(f'{d}/{l}'): os.symlink(O+'tr/'+l,f'{d}/{l}')
    subprocess.run([O+'lab/lab_sim',O+f'cfg/{cf}.cfg','replay',str(run)],cwd=d,capture_output=True)
def make(run,cf,name,R):
    replay(run,cf)
    d=O+f'tr/{cf}_{run}/'; L=[{k:(v if k=='state' else float(v)) for k,v in r.items()} for r in csv.DictReader(open(d+'flight.csv'))]
    T=[r['time'] for r in L]; c=R[run]; mc=max(r['altitude'] for r in L)
    slope=[float(x) for x in open(d+'terrain.csv').read().split('\n')[1].split(',')][2:]
    lift=next(r['time'] for r in L if r['altitude']>.03); t0=lift-1; fr=[]; q0=None; t=t0; cg0=L[0]['cg']
    td=next((r['time'] for r in L if r['time']>lift+4 and r['altitude']<3 and max(r[f'foot{i}_n'] for i in(1,2,3,4))>1),None)
    end=T[-1]
    while t<=end+1e-6:
        r=L[min(len(L)-1,bisect.bisect_left(T,t))]; q=tuple(r[k] for k in('qw','qx','qy','qz'))
        o=tuple(a-b for a,b in zip((r['x'],r['y'],r['altitude']+cg0),rot(q,(r['cg']-.126,0,0))))   # page rocket origin: landing nozzle
        P=rot(QW,o); Q=qm(qm(QW,q),QB); 
        if q0 and sum(a*b for a,b in zip(Q,q0))<0: Q=tuple(-a for a in Q)
        q0=Q
        cs=rot(QW,(r['case_x'],r['case_y'],r['case_z']))
        pet=[0]*4
        fr.append([round(x,3) for x in P]+[round(x,4) for x in Q]+[round(r['gimbal_target_y_deg'],2),round(r['gimbal_target_z_deg'],2),round(r['thrust'],1),round(r['claw_r_deg'],1)]+[round(180-r[f'leg{i}_deg'],0) for i in(1,2,3,4)]+[round(x) for x in pet]+[int(r['case_out']>0)]+[round(x,2) for x in cs]+[round(r['altitude'],1),round(-r['vz'],1),round(r['tilt_deg']),round(math.hypot(r['wind_x'],r['wind_y']),1),round(math.degrees(math.atan2(-r['wind_y'],r['wind_x'])))])
        t+=1/30
    st=lambda n:next((round(r['time']-t0,2) for r in L if r['state']==n),None)
    dr=next((round(r['time']-t0,2) for r in L if r['case_out']>0),None)
    e=dict(name=name,tipped=int(c['tipped_over']),miss=round(math.hypot(c['landing_x'],c['landing_y'])),run=run,good=int(c['good']),wind=round(c['wind_speed'],1),apogee=round(c['apogee'],1),lean=round(max(c['climb_max_tilt'],c['descent_max_tilt'])),td=round(c['touchdown_speed'],1),coast=st('Coast'),burn=st('LandingBurn'),drop=dr,land=round(td-t0,2) if td else None,slope=[round(x,4) for x in slope],f=fr); 
    print({k:v for k,v in e.items() if k!='f'},len(fr),'log apogee %.1f vs %.1f'%(mc,c['apogee']),'end',fr[-1][:3],fr[-1][11:20],fr[-1][23:])
    return e
if __name__=='__main__':
    F4,F7,O7=rows('FIN2_420'),rows('FIN2_700'),rows('ORIG700')
    json.dump([make(r,'FIN2',n,F4) for r,n in((12007,'Light wind'),(12334,'Medium wind'),(12056,'Strongest wind'),(12072,'Rare: tips right over'))],open(O+'page/fl.json','w'),separators=(',',':'))
    vs=[]
    for r,n in((40254,'Light wind'),(40491,'Medium wind'),(40014,'Strong wind')):
        a,b=make(r,'ORIG',n,O7),make(r,'FIN2',n,F7); m=max(len(a['f']),len(b['f']))
        for e in(a,b): e['f']+=[e['f'][-1]]*(m-len(e['f']))
        vs.append([a,b])
    json.dump(vs,open(O+'page/vs.json','w'),separators=(',',':'))
