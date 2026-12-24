"""sweep(base, {name: {opt: val}}, N, off): fly each config on the same N random days and print one line each"""
import subprocess,os,csv,sys
from concurrent.futures import ThreadPoolExecutor as T
S='/private/tmp/claude-501/s/789459579476/scratchpad'; FW='/Users/gossy/Desktop/projects/TVC_Rocket/firmware'
def q(v,p): v=sorted(v); return v[min(len(v)-1,int(p*len(v)))]
def _go(a):
    n,lo,hi,tot=a; d=f'{S}/w/{n}/{lo}'; os.makedirs(d,exist_ok=True)
    for l in('vehicle','motors'):
        if not os.path.lexists(f'{d}/{l}'): os.symlink(f'{FW}/{l}',f'{d}/{l}')
    subprocess.run([f'{S}/lab/lab_sim',f'{S}/cfg/{n}.cfg','montecarlo',str(tot),str(lo),str(hi)],cwd=d,capture_output=True)
    return list(csv.DictReader(open(d+'/montecarlo.csv')))
def mk(base,name,opts):
    s=open(f'{S}/cfg/{base}.cfg').read()+'\n'+(opts if isinstance(opts,str) else ''.join(f'{k} = {v}\n' for k,v in opts.items())); open(f'{S}/cfg/{name}.cfg','w').write(s)
def stats(R):
    N=len(R); d=[(x['landing_x']**2+x['landing_y']**2)**.5 for x in R]; t=[max(x['descent_max_tilt'],x['climb_max_tilt']) for x in R]; h=[x['touchdown_speed'] for x in R]
    g=lambda k,p=.5:q([x[k] for x in R],p) if k in R[0] else 0
    return dict(mean=g('mean_lean'),climb5=g('climb_max_tilt'),late=g('late_lean'),late9=g('late_lean',.9),s1=g('sv_boost'),s2=g('sv_coast'),s3=g('sv_land'),rev=g('sv_rev'),pk=g('sv_peak'),bl=g('bl_trav'),blr=g('bl_rev'),n=N,land=100*sum(x['good'] for x in R)/N,tilt=q(t,.5),tilt90=q(t,.9),flip=sum(x>90 for x in t),climb=q([x['climb_max_tilt'] for x in R],.9),desc=q([x['descent_max_tilt'] for x in R],.5),fire=q([x['fire_tilt'] for x in R],.5),miss=q(d,.5),miss90=q(d,.9),hit=q(h,.5),hit90=q(h,.9),soft=100*sum(x<1 for x in h)/N,tip=sum(x['tipped_over'] for x in R),top=q([x['apogee'] for x in R],.5),dry=sum(x['burn_left']<=.02 for x in R),left=q([x['burn_left'] for x in R],.5))
def fmt0(n,s): return '%-26s %4d land %5.1f | lean %3.0f p90 %3.0f flip %2d (climb p90 %3.0f, at light %3.0f) | miss %4.1f p90 %4.1f | hit %.2f p90 %.2f under1 %3.0f%% | tip %d dry %d left %.2f | top %.0f'%(n,s['n'],s['land'],s['tilt'],s['tilt90'],s['flip'],s['climb'],s['fire'],s['miss'],s['miss90'],s['hit'],s['hit90'],s['soft'],s['tip'],s['dry'],s['left'],s['top'])
def fmt(n,s): return '%-24s %4d land %5.1f | lean %3.0f/%3.0f mean %4.1f flip %2d climb %2.0f/%2.0f light %2.0f late %2.0f/%2.0f | miss %4.1f/%4.1f | hit %.2f/%.2f <1 %3.0f%% | servo %4.0f+%3.0f+%4.0f rev %3.0f pk %3.0f claw %3.0f rev %2.0f | dry %d top %.0f'%(n,s['n'],s['land'],s['tilt'],s['tilt90'],s['mean'],s['flip'],s['climb5'],s['climb'],s['fire'],s['late'],s['late9'],s['miss'],s['miss90'],s['hit'],s['hit90'],s['soft'],s['s1'],s['s2'],s['s3'],s['rev'],s['pk'],s['bl'],s['blr'],s['dry'],s['top'])
def run(names,N=140,off=7000,show=True,chunk=20):
    jobs=[(n,off+a,min(off+a+chunk,off+N),off+N) for n in names for a in range(0,N,chunk)]
    with T(7) as p: out=list(p.map(_go,jobs))
    res={}
    for n in names:
        R=[{k:float(v) for k,v in x.items()} for j,o in zip(jobs,out) if j[0]==n for x in o]; res[n]=R
        with open(f'{S}/res/{n}.csv','w') as f: w=csv.DictWriter(f,R[0]); w.writeheader(); w.writerows(R)
        if show: print(fmt(n,stats(R)),flush=True)
    return res
def sweep(base,cfgs,N=140,off=7000,**k):
    for n,o in cfgs.items(): mk(base,n,o)
    return run(list(cfgs),N,off,**k)
