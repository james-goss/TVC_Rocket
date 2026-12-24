# original design (its own settings + its own flight software, corrected physics) against the final design, same days
import sw,sys
from sw import *
mk('R','ORIG','mc_max_wind = 7\nlab_lowfix = 1\nlab_blk_bias_sd = 0.15\n'); mk('L2','FIN',dict(lab_blk_range=11))
import os,subprocess
def go(bin,name,N,off):
    old=sw._go
    def g(a):
        n,lo,hi,tot=a; d=f'{S}/w/{n}_{os.path.basename(os.path.dirname(bin))}/{lo}'; os.makedirs(d,exist_ok=True)
        for l in('vehicle','motors'):
            if not os.path.lexists(f'{d}/{l}'): os.symlink(f'{FW}/{l}',f'{d}/{l}')
        subprocess.run([bin,f'{S}/cfg/{n}.cfg','montecarlo',str(tot),str(lo),str(hi)],cwd=d,capture_output=True); return list(csv.DictReader(open(d+'/montecarlo.csv')))
    sw._go=g
    try: return run([name],N,off)[name]
    finally: sw._go=old
if __name__=='__main__':
    a=go(f'{S}/mix/lab_sim','ORIG',140,20000); b=go(f'{S}/lab/lab_sim','ORIG',140,20000)
    print('same landings, original flight code against lab code with nothing switched on:',sum(x['good']==y['good'] and abs(x['touchdown_speed']-y['touchdown_speed'])<1e-6 for x,y in zip(a,b)),'of',len(a))
