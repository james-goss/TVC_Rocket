import json
from sw import *
from finalmass import tube
t=tube(36.9,39.7,-6,3)
d=json.load(open('V_final.json')); a=d['links']['airframe']; m=a['mass']; g=a['cg'][0]; dm=t['m']/1e3; x=(t['y']+126)/1e3
g2=(m*g-dm*x)/(m-dm); inn=a['inertia']; ip=inn[4]+m*(g-g2)**2-t['Ip']*1e-9-dm*(x-g2)**2; ir=inn[0]-t['Ir']*1e-9
print('mass %.1f -> %.1f g, cg %.1f -> %.1f, I %.5f -> %.5f, roll %.6f -> %.6f'%(m*1e3,(m-dm)*1e3,g*1e3,g2*1e3,inn[4],ip,inn[0],ir))
a['mass']=m-dm; a['cg'][0]=g2; a['inertia']=[ir,0,0,0,ip,0,0,0,ip]
json.dump(d,open('V_final2.json','w')); mk('FIN','FIN2','vehicle_file = '+S+'/V_final2.json\n')
if __name__=='__main__': run(['FIN2'],700,40000)
