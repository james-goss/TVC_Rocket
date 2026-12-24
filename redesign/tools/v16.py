from sw import *
import json,sys
from d21 import B16 as B0
from d20 import A as Z
def vehicle():
    d=json.load(open(S+'/V_final2.json')); a=d['links']['airframe']; m=a['mass']; dm=-.008; a['cg'][0]=(a['cg'][0]*m+.33*dm)/(m+dm); a['mass']=m+dm
    for i in(1,2,3,4):   # one-piece soft foot, 2.3 g heavier than the ball and socket, at the end of the leg
        l=d['links'][f'leg_{i}']; m=l['mass']; c=l['cg'][0]; f=.305; e=.0023; n=(m*c+e*f)/(m+e); add=m*(n-c)**2+e*(f-n)**2
        l['cg'][0]=n; l['mass']=m+e; I=l['inertia']; I[4]+=add; I[8]+=add
    json.dump(d,open(S+'/V16.json','w')); return S+'/V16.json'
V=vehicle(); T=dict(vehicle_file=V,lab_P1_area=.0062,lab_can_m=.0382)
N=dict(Z['rn'],**T); B=dict(B0,**T)
if __name__=='__main__':
    w=sys.argv[1]
    if w=='a': sweep('FIN2',{'w_v15':dict(lab_rail=1.1)},420,73000); sweep('P1',{'V16N':N,'V16B':B},420,73000)
    if w=='b': sweep('P1',{'V16N_700':N},700,40000)
    if w=='c': sweep('P1',{'V16B_700':B},700,40000)
