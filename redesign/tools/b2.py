import csv,sys,statistics as s
for n in sys.argv[1:]:
    r=[{k:float(v) for k,v in x.items()} for x in csv.DictReader(open(f'res/{n}.csv'))]
    q=lambda k,p:sorted(x[k] for x in r)[int(p*len(r))]
    print(n,len(r),'good %.1f'%(100*s.mean(x['good'] for x in r)),'| hit speed med %.2f p90 %.2f p95 %.2f'%(q('hardest_impact',.5),q('hardest_impact',.9),q('hardest_impact',.95)),'| fast-touch','%d (%d dry)'%(sum(x['touchdown_speed']>4 for x in r),sum(x['touchdown_speed']>4 and x['burn_left']<=.02 for x in r)),'hop-hard',sum(x['touchdown_speed']<=4<x['hardest_impact'] for x in r),'tipped',int(sum(x['tipped_over'] for x in r)),'dry',sum(x['burn_left']<=.02 for x in r),'| lean med %.0f p90 %.0f max %.0f >90 %d'%(q('descent_max_tilt',.5),q('descent_max_tilt',.9),q('descent_max_tilt',.999),sum(max(x['descent_max_tilt'],x['climb_max_tilt'])>90 for x in r)))
