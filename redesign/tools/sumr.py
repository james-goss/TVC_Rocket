import csv,sys,statistics as s
for n in sys.argv[1:]:
    r=[{k:float(v) for k,v in x.items()} for x in csv.DictReader(open(f'res/{n}.csv'))]
    f=lambda k:sorted(x[k] for x in r); n9=int(.9*len(r)); c=f('climb_max_tilt'); print(n,'climb lean mean %.1f med %.1f p90 %.1f >90 %d | descent med %.0f >90 %d | apogee %.0f | tipped %d hard %d'%(s.mean(c),s.median(c),c[n9],sum(v>90 for v in c),s.median(f('descent_max_tilt')),sum(v>90 for v in f('descent_max_tilt')),s.median(f('apogee')),sum(x['good']<1 and x['hardest_impact']<4 for x in r),sum(x['good']<1 and x['hardest_impact']>=4 for x in r)))
