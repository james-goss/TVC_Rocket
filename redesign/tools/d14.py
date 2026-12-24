from sw import *
from d6 import F
SW=dict(lab_guide=1,lab_ki=200,lab_ki_max=40,lab_felt=1,lab_turn=30,lab_gd_ff=.5,lab_feel_wind=1,lab_fw_k1=.01995,lab_fw_k2=.0245,lab_gd_climb=17,lab_gd_land=15,lab_gd_h0=4,lab_gd_tau=1.2)
GR=dict(lab_gf_A=.014,lab_gf_x=.47,lab_gf_cds=.005)
A={'opt_none':SW,'opt_grid':dict(SW,**GR),'opt_fan':dict(SW,**F(.08,.026)),'opt_both':dict(SW,**GR,**F(.05)),'opt_grid18':dict(SW,**dict(GR,lab_gf_A=.018,lab_gf_cds=.0065)),'opt_none_c12':dict(SW,lab_gd_climb=12)}
if __name__=='__main__': sweep('P1',A,140,50000)
