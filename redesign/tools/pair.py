import csv,sys,math
S='/private/tmp/claude-501/s/789459579476/scratchpad/res/'
L=lambda n:[{k:float(v) for k,v in r.items()} for r in csv.DictReader(open(S+n+'.csv'))]
b=L(sys.argv[1])
for n in sys.argv[2:]:
    r=L(n); assert len(r)==len(b) and all(abs(x['wind_speed']-y['wind_speed'])<1e-6 for x,y in zip(r,b)),(n,len(r))
    w=sum(y['good']>x['good'] for x,y in zip(b,r)); l=sum(y['good']<x['good'] for x,y in zip(b,r)); N=len(b)
    print(f"{n}: {100*sum(y['good'] for y in r)/N:.1f}% good, change {100*(w-l)/N:+.1f} +/- {196*math.sqrt(w+l)/N:.1f} points against {sys.argv[1]} (same winds)")
