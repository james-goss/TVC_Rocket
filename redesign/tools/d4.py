from sw import *
import sys,json
mk('FIN2','P1',dict(lab_rail=1.1,lab_boost_kp=60,lab_boost_kd=15,lab_land_kp=80,lab_land_kd=18))
def veh(name,dcg=0,legdeg=None,dm=0):
    d=json.load(open('V_final2.json')); a=d['links']['airframe']; a['cg'][0]+=dcg; a['mass']+=dm; json.dump(d,open(name+'.json','w')); return S+'/'+name+'.json'
G=dict(lab_gf_A=.0113,lab_gf_x=.47,lab_gf_cds=.004)
if __name__=='__main__':
    A={'rel+4':dict(leg_release_speed=4),'rel-3':dict(leg_release_speed=-3),'rel-6':dict(leg_release_speed=-6),
     'cg-20':dict(vehicle_file=veh('Vm20',-.02)),'cg+20':dict(vehicle_file=veh('Vp20',.02)),'cg+40':dict(vehicle_file=veh('Vp40',.04)),
     'grid_cg+30':dict(G,vehicle_file=veh('Vp30',.03)),'thin10':dict(lab_foot_r=.012,cd_leg=.79)}
    sweep('P1',A,140,50000)
