import json
from concurrent.futures import ThreadPoolExecutor as P
from flight import make,rows,O
N,B,O7,N7=rows('E16N'),rows('E16B'),rows('ORIG700'),rows('E16N_700')
J=[(74136,'E16N','Light wind',N),(74355,'E16N','Medium wind',N),(74259,'E16N','Strong wind',N),(74031,'E16N','Rare: tips right over',N),(74136,'E16B','Light wind, with add-ons',B),(74355,'E16B','Medium wind, with add-ons',B),(74259,'E16B','Strong wind, with add-ons',B)]
with P(4) as p: fl=list(p.map(lambda a:make(*a),J))
for a,e in zip(J,fl): e['up']=int(a[1]=='E16B')
json.dump(fl,open(O+'page/fl.json','w'),separators=(',',':'))
vs=[]
for r,n in((40254,'Light wind'),(40491,'Medium wind'),(40014,'Strong wind')):
    a,b=make(r,'ORIG',n,O7),make(r,'E16N_700',n,N7); m=max(len(a['f']),len(b['f']))
    for e in(a,b): e['f']+=[e['f'][-1]]*(m-len(e['f']))
    vs.append([a,b])
json.dump(vs,open(O+'page/vs.json','w'),separators=(',',':'))
