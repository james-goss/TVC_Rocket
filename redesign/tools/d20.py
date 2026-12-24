from sw import *
from d14 import SW,GR
from d6 import F
X=lambda f,c:dict(SW,lab_P1_area=f,lab_gd_climb=c,lab_can_m=round(.0405+(f-.0068)*3.8,5))
W=dict(lab_X1_m=.014,lab_X1_x=.47)
GH=dict(lab_gf_A=.007,lab_gf_x=.47,lab_gf_cds=.005)
A={'rn':X(.0064,15),'rg':dict(X(.0064,15),**GR,**W),'rf':dict(X(.0064,17),**F(.05,.024)),'rb':dict(X(.0064,17),**GR,**W,**F(.05,.024)),'rb_light':dict(X(.0060,17),**GR,lab_X1_m=.012,lab_X1_x=.47,**F(.04,.018)),'rb_half':dict(X(.0064,17),**GH,**W,**F(.025,.024))}
if __name__=='__main__': sweep('P1',A,140,50000)
