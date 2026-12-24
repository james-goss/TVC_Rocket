from sw import *
import s23,math
a=run(['ORIG'],700,40000)['ORIG']; b=run(['FIN'],700,40000)['FIN']
assert all(abs(x['wind_speed']-y['wind_speed'])<1e-9 and abs(x['ascent_thrust_scale']-y['ascent_thrust_scale'])<1e-9 for x,y in zip(a,b)); print('same days: yes')
for lo,hi in((0,3),(3,5),(5,7)):
    for n,R in(('orig',a),('final',b)): Q=[x for x in R if lo<=x['wind_speed']<hi]; print('wind %d-%d'%(lo,hi),fmt(n,stats(Q)))
bt=sum(y['good']>x['good'] for x,y in zip(a,b)); w=sum(y['good']<x['good'] for x,y in zip(a,b)); print('final landed where original did not:',bt,' the other way:',w)
for n,R in(('orig',a),('final',b)):
    F=[x for x in R if not x['good']]; print(n,'fails',len(F),'tipped',sum(x['tipped_over'] for x in F),'too hard',sum(x['hardest_impact']>=4 and not x['tipped_over'] for x in F),'plunger',sum(x['plunger_failed'] for x in F),'legs not locked',sum(x['legs_latched']<4 for x in F))
