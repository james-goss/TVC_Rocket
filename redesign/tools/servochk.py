import csv,math,sys,statistics as st
# Real new linkage, same geometry as the 3D page: 10 mm horn, rods to the motor holder, ring gimbal 8 mm above the nozzle
YS,ZS,XB,L,YL,ZB,PV=53,31,18,10,23,21,8; RL=YS-YL
def horn(ax,az,k):
    x,y,z=XB,YL-PV,k*ZB; c,s=math.cos(az),math.sin(az); x,y=x*c-y*s,x*s+y*c
    c,s=math.cos(ax),math.sin(ax); y,z=y*c-z*s,y*s+z*c; y+=PV
    lo,hi=-1.2,1.2
    for _ in range(40):
        b=(lo+hi)/2; d=math.dist((XB,YS+L*math.sin(b),k*(ZS-L*math.cos(b))),(x,y,z))
        if d>RL: hi=b
        else: lo=b
    return math.degrees((lo+hi)/2)
if __name__=='__main__':
    D=math.pi/180
    print('horn deg for 1 deg of tilt:',[round(abs(horn(D,0,k)-horn(0,0,k)),2) for k in(1,-1)],[round(abs(horn(0,-D,k)-horn(0,0,k)),2) for k in(1,-1)])
    for f in sys.argv[1:]:
        X=[{k:(v if k=='state' else float(v)) for k,v in x.items()} for x in csv.DictReader(open(f))]; dt=X[1]['time']-X[0]['time']
        td=next(x['time'] for x in X if x['time']>8 and max(x[f'foot{k}_n'] for k in(1,2,3,4))>1)
        G=[(x['gimbal_target_y_deg']*D,-x['gimbal_target_z_deg']*D) for x in X]; H=[[horn(a,b,k) for k in(1,-1)] for a,b in G]
        A=[(x['gimbal_y_deg']*D,x['gimbal_z_deg']*D) for x in X]
        print(f)
        for n,c in (('climb',lambda x:x['state']=='Boost'),('coast',lambda x:x['state']=='Coast'),('landing burn',lambda x:x['state']=='LandingBurn' and x['time']<td),('after landing',lambda x:x['time']>=td)):
            I=[i for i in range(2,len(X)-2) if c(X[i])]
            sp=sorted(max(abs(H[i+1][k]-H[i][k])/dt for k in(0,1)) for i in I); al=sorted(max(abs(A[i+1][j]-2*A[i][j]+A[i-1][j])/dt/dt for j in(0,1)) for i in I); gs=sorted(max(abs(A[i+1][j]-A[i][j])/dt/D for j in(0,1)) for i in I)
            q=lambda v,p:v[min(len(v)-1,int(p*len(v)))]
            print('  %-13s real servo speed typical %3.0f p95 %3.0f peak %4.0f deg/s | gimbal swing speed typical %3.0f p95 %3.0f | swing accel p95 %5.0f peak %5.0f rad/s2'%(n,q(sp,.5),q(sp,.95),sp[-1],q(gs,.5),q(gs,.95),q(al,.95),al[-1]))
