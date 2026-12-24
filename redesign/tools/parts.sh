C(){ echo "lab_P1_n = 4"; echo "lab_P1_tilt = -1"; echo "lab_P1_x = 0.05"; echo "lab_P1_r = 0.05"; echo "lab_P1_cn = 2.5"; echo "lab_P1_when = 3"; echo "lab_P1_area = $1"; echo "lab_can_m = $2"; echo "lab_fin_ctrl = $3"; echo "lab_fin_cn_mc = 0.15"; }
P(){ echo "lab_P2_n = 4"; echo "lab_P2_when = 1"; echo "lab_P2_x = $2"; echo "lab_P2_r = 0.075"; echo "lab_P2_tilt = $3"; echo "lab_P2_area = $1"; echo "lab_X1_m = $4"; echo "lab_X1_x = $2"; }
D(){ echo "lab_drop = 1"; echo "leg_release_speed = $1"; }
mka(){ n=$1; shift; cp $S/cfg/${BASE:-R}.cfg $S/cfg/$n.cfg; cat >> $S/cfg/$n.cfg; }
