# static turning moment of the falling rocket about its CG, tail first, against lean to the airflow (deg). + = pushes it further over
import math,sys
D=math.pi/180
def moment(a,cg,L=.639,nb=.52,low=.0225,face=1,legs=55,v=14,Lleg=.305,cdl=1.1,foot=.020,cdf=.5,hx=.226,rh=.048,parts=False,extra=()):
    u=-v*math.cos(a*D); w=v*math.sin(a*D); rho=1.22   # u along the nose (falling tail first), w sideways
    out={}
    R=.0795/2; Ln=L-nb; og=(R*R+Ln*Ln)/(2*R); n=200; dx=L/n; m=0; lowm=0
    for i in range(n):
        x=(i+.5)*dx
        r=R
        if x>nb: xt=L-x; r=max(0,math.sqrt(max(og*og-(Ln-xt)**2,0))+R-og)
        f=.5*rho*.7*1.2*2*(low if x<.12 else r)*dx*w*w
        if x<.12: lowm+=f*(cg-x)
        else: m+=f*(cg-x)
    out['body']=m; out['low part']=lowm
    S=math.pi*R*R; lim=min(1,abs(u)*.36/max(1e-6,w)); out['blunt end']=rho*abs(u)*S*face*lim*w*(cg-.12)*1.0
    # legs: crossflow on the tube normal plane; 4 azimuths
    lm=0
    if legs is not None:
        for az in(45,135,225,315):
            e=(-math.cos(legs*D),math.sin(legs*D)*math.cos(az*D),math.sin(legs*D)*math.sin(az*D))
            V=(u,w,0)
            N=12
            for k in range(N):
                s=(k+.5)/N*Lleg; p=(hx+e[0]*s-cg,rh*math.cos(az*D)+e[1]*s)
                vd=sum(a*b for a,b in zip(V,e)); vn=[a-vd*b for a,b in zip(V,e)]; sp=math.sqrt(sum(c*c for c in vn))
                fx,fy=[-.5*rho*cdl*.014*Lleg/N*sp*c for c in vn[:2]]
                lm+=(p[0]*fy-p[1]*fx)
            p=(hx+e[0]*Lleg-cg,rh*math.cos(az*D)+e[1]*Lleg); q=.5*rho*cdf*math.pi*foot**2*v; fx,fy=-q*V[0],-q*V[1]; lm+=(p[0]*fy-p[1]*fx)
    out['legs']=lm
    for nm,A,x in extra: out[nm]=.5*rho*1.2*A*w*w*(cg-x)
    return out if parts else sum(out.values())
def trimang(**k):
    for a in range(1,120):
        if moment(a,**k)<0: return a
    return 120
if __name__=='__main__':
    for a in(10,20,30,45,60): print(a,{k:round(v*1e3,1) for k,v in moment(a,.243,parts=True).items()},'mN m')
    for t,k in(('as simulated, legs out',dict(cg=.243)),('legs folded',dict(cg=.255,legs=4)),('no low part',dict(cg=.243,low=0)),('low part = nozzle and claws only',dict(cg=.243,low=.0055)),('cg 20 mm lower',dict(cg=.223)),('no legs at all',dict(cg=.243,legs=None))): print('%-36s trim lean %d'%(t,trimang(**k)))
