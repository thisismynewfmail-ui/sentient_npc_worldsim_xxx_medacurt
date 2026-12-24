# t.sh pz amp spine0 chest0 turn py
python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-galley/scratch/folkfit.py "pz: -0.345=>pz: $1" "amp: 0.185=>amp: $2" "(-0.18 + 0.2 * e)=>(-$3 + ($3 + 0.02) * e)" "(-0.32 + 0.42 * e)=>(-$4 + ($4 + 0.1) * e)" "0.07 * bank * (1 - e)=>$5 * bank * (1 - e)" "py: 0.325=>py: $6" "${@:7}" 2>&1 | cut -c1-200
