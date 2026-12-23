#!/bin/bash
# watch_all.sh - the three watches (helper machines, packages here, this machine) in one Monitor; every child ends with it.
T=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/tools
P=()
trap 'kill "${P[@]}" 2>/dev/null; exit 0' TERM INT HUP EXIT
for s in watch_farm watch_runs machine_watch; do python3 -u -B $T/$s.py 2>/dev/null & P+=($!); done
wait
