# where in the flight is the worst lean? (median and 90% over flights)
import sys
from tr1 import fly
from concurrent.futures import ThreadPoolExecutor as T
from sw import q
R=range(7000,7042)
for n in sys.argv[1:]:
    with T(6) as p: F=list(p.map(lambda r:fly(n,r),R))
    out={}
    for X in F:
        w={}
        for x in X:
            if x['time']<.3: continue
            v=x['vz']; a=x['altitude']
            k='1 climb' if v>5 and x['state'] in('Boost','Coast') else '2 top (<5 m/s)' if abs(v)<=5 and a>15 else '3 fall 5-12' if x['state']=='Coast' and v>-12 else '4 fall >12' if x['state']=='Coast' else '5 burn >5 m' if x['state']=='LandingBurn' and a>5 else '6 burn <5 m' if x['state']=='LandingBurn' and a>.3 else None
            if k: w[k]=max(w.get(k,0),x['tilt_deg'])
        for k,v in w.items(): out.setdefault(k,[]).append(v)
    print(n,' | '.join('%s %.0f/%.0f'%(k[2:],q(v,.5),q(v,.9)) for k,v in sorted(out.items())),flush=True)
