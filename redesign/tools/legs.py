import json,math,sys
V='/Users/gossy/Desktop/projects/TVC_Rocket/firmware/vehicle/vehicle.json'
S='/private/tmp/claude-501/s/789459579476/scratchpad/'
def make(name,Yh,theta,footY,rh=48.,keeper_out=True,extra=0.0):
    """hinge height Yh and foot centre height footY above/below the landing nozzle (mm), theta = opening from straight down"""
    d=json.load(open(V)); L=(Yh-footY)/math.cos(math.radians(theta)); xh=(126+Yh)/1e3
    g=d['legs']; L0=.2875; k=L/1e3/L0; g['latch_deg']=180-theta; g['ramp_start_deg']=180-theta-28; g['tube_length_m']=.26*k
    for l in g['legs']:
        a=math.radians(l['azimuth_deg']);c,s=math.cos(a),math.sin(a); old=l['hinge_origin'][:]
        l['hinge_origin']=[xh,rh*c/1e3,rh*s/1e3]; l['limits_deg']=[0,180-theta]; l['foot_centre_stowed']=[xh+L/1e3,rh*c/1e3,rh*s/1e3]
        n=d['links'][l['link']]; o=n['origin']; n['origin']=[o[0]+xh-old[0],o[1]+l['hinge_origin'][1]-old[1],o[2]+l['hinge_origin'][2]-old[2]]
        m0=n['mass']; m=m0-.003*0-.0165+.0165*k+extra/1e3; q=m/m0; n['mass']=m; n['cg'][0]*=k; I=n['inertia']; n['inertia']=[I[0]*q]+[v*q*k*k if i in(3,7) else v*q for i,v in enumerate(I[1:],0)] if len(I)==9 else I
    if keeper_out:
        a=d['links']['airframe']; a['mass']-=.0095
        for n in('keeper_ring','keeper_horn'): d['links'][n]['mass']=2e-4; d['links'][n]['inertia']=[v*.02 for v in d['links'][n]['inertia']]
    json.dump(d,open(S+name+'.json','w')); R=rh+L*math.sin(math.radians(theta)); print('%s: leg %.0f mm, feet at radius %.0f, folded foot centre %.0f mm below the first motor, leg mass %.1f g'%(name,L,R,-(Yh-L)-126,m*1e3))
if __name__=='__main__':
    make('legA',100,50,-75); make('legB',100,55,-75)
