S=/private/tmp/claude-501/s/789459579476/scratchpad; N=$1; shift; for n in "$@"; do bash $S/mcf.sh $n $S/lab/lab_sim $S/cfg/$n.cfg $N; done; python3 -I $S/an.py -b "$@"
