import subprocess,os,csv,sys
S='/private/tmp/claude-501/s/789459579476/scratchpad'; FW='/Users/gossy/Desktop/projects/TVC_Rocket/firmware'
def rep(cfg,run):
    d=f'{S}/tr/{cfg}_{run}'; os.makedirs(d,exist_ok=True)
    for l in('vehicle','motors'):
        if not os.path.lexists(f'{d}/{l}'): os.symlink(f'{FW}/{l}',f'{d}/{l}')
    subprocess.run([f'{S}/lab/lab_sim',f'{S}/cfg/{cfg}.cfg','replay',str(run)],cwd=d,capture_output=True)
    return [{k:(v if k=='state' else float(v)) for k,v in r.items()} for r in csv.DictReader(open(d+'/flight.csv'))]
def show(cfg,run,step=.2,t0=0,t1=99):
    L=rep(cfg,run); nxt=t0; import math
    print(cfg,run); print('   t state     alt    vz   vx    vy   tilt  leanx leany  wx    wy   pitchr   gy    gz  thrust thr  legs case cg mass')
    p=None
    for r in L:
        if r['time']>=nxt-1e-6 and r['time']<=t1:
            nxt+=step; w,x,y,z=r['qw'],r['qx'],r['qy'],r['qz']; nx=2*(x*y+w*z); ux=1-2*(y*y+z*z); uz=2*(x*z-w*y)
            print('%5.2f %-8s %5.1f %6.1f %5.1f %5.1f %5.0f %5.0f %5.0f %5.1f %5.1f %7.0f %5.1f %5.1f %5.1f %5.2f %4.0f %2.0f %.3f %.3f'%(r['time'],r['state'][:8],r['altitude'],r['vz'],r['vx'],r['vy'],r['tilt_deg'],math.degrees(math.asin(max(-1,min(1,ux)))),math.degrees(math.asin(max(-1,min(1,nx)))),r['wind_x'],r['wind_y'],0,r['gimbal_y_deg'],r['gimbal_z_deg'],r['thrust'],r['throttle'],r['leg1_deg'],r['case_out'],r['cg'],r['mass']))
if __name__=='__main__': show(sys.argv[1],int(sys.argv[2]),float(sys.argv[3]) if len(sys.argv)>3 else .2,2)
