from sw import *
from d20 import A as Z
FN=lambda T:dict(lab_X2_m=.018,lab_X2_x=.44,lab_fan_x=.44,lab_att_vz=12,lab_att_tau=.06,lab_att_fade=20,lab_att_kp=60,lab_att_kd=14,lab_att_T=T)
GX=dict(lab_gf_A=.014,lab_gf_x=.488,lab_gf_cds=.005,lab_X1_m=.012,lab_X1_x=.488)
B16=dict(Z['rb_light'],**{**GX,**FN(.036)}); FO=dict(Z['rf'],lab_P1_area=.0060,lab_can_m=.0375,**FN(.036)) if 0 else {**Z['rf'],'lab_P1_area':.0060,'lab_can_m':.0375,**FN(.036)}
G16={**Z['rn'],**GX}
if __name__=='__main__':
    sweep('P1',{'y_b':B16},420,72000); sweep('P1',{'y_f':FO,'y_g':G16,'y_n':Z['rn']},280,72000)
