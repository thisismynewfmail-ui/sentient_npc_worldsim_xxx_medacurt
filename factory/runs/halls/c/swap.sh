#!/bin/bash
# swap.sh <out name>: my newest code into the web folder of a picture run that still waits in the queue
F=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$F/out/halls-c/web_$1
[ -d $O ] || { echo "no such run waits"; exit 1; }; [ -d $F/out/halls-c/$1 ] && { echo "it has begun"; exit 1; }
OUT=${O}_new $F/runs/halls/c/mix.sh; [ -d $F/out/halls-c/$1 ] && { rm -rf ${O}_new; echo "it has begun"; exit 1; }
mv $O ${O}_old && mv ${O}_new $O && rm -rf ${O}_old && echo swapped
