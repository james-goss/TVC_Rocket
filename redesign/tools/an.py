import csv,sys,math
S='/private/tmp/claude-501/s/789459579476/scratchpad/res/'
def load(n): return [{k:float(v) for k,v in r.items()} for r in csv.DictReader(open(S+n+'.csv'))]
def med(v): v=sorted(v); return v[len(v)//2] if v else float('nan')
def line(n,rows):
    N=len(rows); g=sum(r['good'] for r in rows); p=g/N
    sh=sum(r['plunger_failed'] for r in rows); f=[r for r in rows if not r['good']]
    hard=sum(1 for r in f if not r['plunger_failed'] and r['hardest_impact']>=4); tip=len(f)-hard-int(sh)
    return f"{n:26s} N{N:5d} good {100*p:5.1f}% ±{196*math.sqrt(max(p*(1-p),1e-9)/N):3.1f} | shear {int(sh):3d} hard {hard:3d} tip {tip:3d} | fireTilt {med([r['fire_tilt'] for r in rows]):5.1f} apog {med([r['apogee'] for r in rows]):5.1f} vz {med([r['touchdown_speed'] for r in rows]):4.2f} vh {med([r['sideways_speed'] for r in rows]):4.2f} tilt {med([r['tilt_deg'] for r in rows]):4.1f} drift {med([math.hypot(r['landing_x'],r['landing_y']) for r in rows]):5.1f}"
if __name__=='__main__':
    bins=[(0,2),(2,4),(4,6),(6,8),(8,10)]
    for n in sys.argv[1:]:
        if n=='-b': continue
        R=load(n); print(line(n,R))
        if '-b' in sys.argv: print('      by wind: '+'  '.join(f"{a}-{b}: {100*sum(r['good'] for r in q)/len(q):.0f}%({len(q)})" for a,b in bins if (q:=[r for r in R if a<=r['wind_speed']<b])))
    print()
    for n in sys.argv[1:]:
        if n=='-b': continue
        R=load(n)
        if 'climb_max_tilt' in R[0]:
            c=[r['climb_max_tilt'] for r in R]; d=[r['descent_max_tilt'] for r in R]; w=[max(a,b) for a,b in zip(c,d)]; lt5=[x for x,r in zip(w,R) if r['wind_speed']<5]
            print(f"{n:26s} worst tilt: climb med {med(c):5.0f}  descent med {med(d):5.0f} | never past 30 deg {100*sum(x<30 for x in w)/len(w):3.0f}% (wind<5: {100*sum(x<30 for x in lt5)/len(lt5):3.0f}%), flipped >90 {100*sum(x>90 for x in w)/len(w):3.0f}%  burn left {med([r['burn_left'] for r in R]):.1f}s fire alt {med([r['fire_altitude'] for r in R]):.0f}")
