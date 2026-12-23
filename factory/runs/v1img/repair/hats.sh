#!/bin/bash
# hats: the wide brims at every height with a dense sweep of her gaze, the others at 1.5 and 1.67 m
D="$(dirname "$0")"
for h in 1.92 1.8 1.67 1.5; do python3 -B "$D/wardrobe.py" "$1" "$2/brim_$h.json" $h hat --fine --only=sou_wester,sun_hat,straw_hat,fedora,boater | tail -1; done
for h in 1.67 1.5; do python3 -B "$D/wardrobe.py" "$1" "$2/hats_$h.json" $h hat | tail -1; done
