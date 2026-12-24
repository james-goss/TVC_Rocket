import csv,subprocess,os,sys,statistics as st
from concurrent.futures import ThreadPoolExecutor as T
S=os.getcwd(); R=range(4001,4009)
def one(a):
    n,r=a; d=f'{S}/tr/act/{n}_{r}'; os.makedirs(d,exist_ok=True)
    for l in('vehicle','motors'):
        if not os.path.lexists(f'{d}/{l}'): os.symlink(f'{S}/tr/{l}',f'{d}/{l}')
    subprocess.run([f'{S}/lab/lab_sim',f'{S}/cfg/{n}.cfg','replay',str(r)],cwd=d,capture_output=True)
    X=[{k:(v if k=='state' else float(v)) for k,v in x.items()} for x in csv.DictReader(open(d+'/flight.csv'))]; os.remove(d+'/flight.csv')
    td=next((x['time'] for x in X if x['time']>8 and max(x[f'foot{k}_n'] for k in(1,2,3,4))>1),99); o=[]
    for c in (lambda x:x['state']=='Boost',lambda x:x['state']=='Coast' and x['vz']>8,lambda x:x['state']=='Coast' and x['vz']<=8,lambda x:x['state']=='LandingBurn' and x['time']<td):
        P=[(a,b) for a,b in zip(X,X[1:]) if c(a)]; o.append(sum(max(abs(b[k]-a[k]) for k in('tvc_yaw_servo','tvc_pitch_servo')) for a,b in P)/(len(P)*(X[1]['time']-X[0]['time'])))
    return o
with T(7) as p:
    for n in sys.argv[1:]:
        q=list(p.map(one,[(n,r) for r in R])); print(n,'servo travel deg/s: climb %.0f early coast %.0f near top %.0f landing burn %.0f'%tuple(st.mean(x[i] for x in q) for i in(0,1,2,3)))
