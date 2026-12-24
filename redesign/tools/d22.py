from sw import *
from v16 import N,B
import sys
fc=lambda f:dict(lab_P1_area=f,lab_can_m=round(.0405+(f-.0068)*3.8,5))
A={'m66c15':dict(N,**fc(.0066),lab_gd_climb=15),'m70c15':dict(N,**fc(.0070),lab_gd_climb=15),'m68c12':dict(N,**fc(.0068),lab_gd_climb=12),'m68c17':dict(N,**fc(.0068),lab_gd_climb=17)}
if __name__=='__main__': sweep('P1',A,350,50000)
