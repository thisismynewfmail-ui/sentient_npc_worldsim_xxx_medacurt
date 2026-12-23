#!/bin/bash
# shots.sh <out name> [shots.json] [size]
R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic
python3 -B $R/sync.py; cp $R/_shots.mjs $R/tree/tools/_shots.mjs; cd $R/tree
SHOTS=${2:-$R/shots.json} timeout 580 $R/../../plan/bin/hrun d1-galvanic browser 560 node tools/_shots.mjs --kinds galvanic --sheets device --size ${3:-720x520} --port 8847 --out $R/sheets/$1 | tail -3
rm -f $R/tree/tools/_shots.mjs
