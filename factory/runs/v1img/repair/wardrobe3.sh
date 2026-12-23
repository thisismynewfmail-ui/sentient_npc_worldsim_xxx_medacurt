#!/bin/bash
# every top, bottom and jacket on three builds at three heights (hems, coat tails, cloaks)
for h in 1.92 1.67 1.5; do python3 -B "$(dirname "$0")/wardrobe.py" "$1" "$2/wardb_$h.json" $h jacket outer_top outer_bottom --builds | tail -1; done
