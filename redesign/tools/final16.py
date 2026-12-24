from sw import *
from v16 import N,B
from d22 import fc
import sys
FN=dict(N,**fc(.0068),lab_gd_climb=14,lab_gd_land=18); FB=dict(B,**fc(.0068),lab_gd_climb=17,lab_gd_land=18)
if __name__=='__main__':
    if sys.argv[1]=='a': sweep('FIN2',{'e_v15':dict(lab_rail=1.1)},420,74000); sweep('P1',{'E16N':FN,'E16B':FB},420,74000)
    if sys.argv[1]=='b': sweep('P1',{'E16N_700':FN,'E16B_700':FB},700,40000)
    if sys.argv[1]=='c': sweep('P1',{'e_n_heavy':dict(FN,lab_X4_m=.05,lab_X4_x=.25),'e_b_heavy':dict(FB,lab_X4_m=.05,lab_X4_x=.25),'e_n_slop':dict(FN,backlash_scale=2),'e_b_slop':dict(FB,backlash_scale=2),'e_n_weak':dict(FN,blocker_effectiveness=.85),'e_b_weak':dict(FB,blocker_effectiveness=.85),'e_b_half':dict(FB,lab_gf_A=.007,lab_att_T=.018),'e_b_nofan':dict(FB,lab_att_T=0)},140,75000)
