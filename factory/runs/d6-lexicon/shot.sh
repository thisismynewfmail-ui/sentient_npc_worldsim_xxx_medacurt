#!/bin/bash
# shot.sh <outname> [gallery args]: the device sheets of the scratch tree
F=/tmp/claude-0/s/700943689241/scratchpad/factory; T=$F/out/d6-lexicon/tree; o=$1; shift
cd $T && $F/plan/bin/hrun d6-lexicon browser 900 node $T/tools/hollow_devices_gallery.mjs --kinds lexicon --port 8894 --out $F/out/d6-lexicon/$o "$@"
