# usage: mc.sh name bin cfg runs   -> $S/res/name.csv (8 parallel slices)
O=${OFF:-0}; S=/private/tmp/claude-501/s/789459579476/scratchpad; name=$1; bin=$2; cfg=$3; N=$4; W=${5:-7}
mkdir -p $S/res; FW=/Users/gossy/Desktop/projects/TVC_Rocket/firmware
for i in $(seq 0 $((W-1))); do ( d=$S/w/$name/$i; mkdir -p $d; cd $d; ln -sfn $FW/vehicle vehicle; ln -sfn $FW/motors motors; cp $cfg run.cfg
 $bin run.cfg montecarlo $((O+N)) $((O+i*N/W)) $((O+(i+1)*N/W)) > out.txt 2>&1 ) & done; wait
head -1 $S/w/$name/0/montecarlo.csv > $S/res/$name.csv; for i in $(seq 0 $((W-1))); do sed 1d $S/w/$name/$i/montecarlo.csv; done >> $S/res/$name.csv
