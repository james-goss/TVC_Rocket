import csv,math,sys
S='/private/tmp/claude-501/s/789459579476/scratchpad'
def where(n):
    R=[{k:float(v) for k,v in x.items()} for x in csv.DictReader(open(f'{S}/res/{n}.csv'))]
    for lo,hi in((0,2),(2,4),(4,5.5),(5.5,7.1)):
        r=[x for x in R if lo<=x['wind_speed']<hi]; q=lambda f,p=.5:sorted(map(f,r))[int(p*(len(r)-1))]
        al=lambda x:x['landing_x']*math.cos(math.radians(x['wind_dir']))+x['landing_y']*math.sin(math.radians(x['wind_dir'])); ac=lambda x:abs(-x['landing_x']*math.sin(math.radians(x['wind_dir']))+x['landing_y']*math.cos(math.radians(x['wind_dir'])))
        print('%-10s wind %.1f-%.1f n %3d downwind miss 10/50/90%%: %6.1f %6.1f %6.1f  across %4.1f/%4.1f  lean max %2.0f climb %2.0f late %2.0f mean %.1f side speed %.1f hit %.2f good %.1f'%(n,lo,hi,len(r),q(al,.1),q(al),q(al,.9),q(ac),q(ac,.9),q(lambda x:max(x['climb_max_tilt'],x['descent_max_tilt'])),q(lambda x:x['climb_max_tilt']),q(lambda x:x['late_lean']),q(lambda x:x['mean_lean']),q(lambda x:x['sideways_speed']),q(lambda x:x['touchdown_speed']),100*sum(x['good'] for x in r)/len(r)))
if __name__=='__main__': [where(n) for n in sys.argv[1:]]
