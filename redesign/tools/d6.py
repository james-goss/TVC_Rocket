from sw import *
from d4 import *
F=lambda T,m=.022:dict(lab_X2_m=m,lab_X2_x=.50,lab_fan_x=.50,lab_att_vz=12,lab_att_tau=.06,lab_att_fade=20,lab_att_kp=60,lab_att_kd=14,lab_att_T=T)
if __name__=='__main__':
    A={'g0_nofan':dict(lab_guide=1),'g_fan5grid':dict(F(.05),**G,lab_guide=1),'g_fan12':dict(F(.12,.03),lab_guide=1),
     'g_f5g_nowest':dict(F(.05),**G,lab_guide=1,lab_gd_west=0),'g_f5g_err0':dict(F(.05),**G,lab_guide=1,lab_wind_err=0),'g_f5g_l18':dict(F(.05),**G,lab_guide=1,lab_gd_land=18)}
    sweep('P1',A,140,50000)
