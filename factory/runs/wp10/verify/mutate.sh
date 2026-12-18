#!/bin/bash
# Verifier mutation runner: copy the exported tree, apply one perl substitution to one file, run one suite, report its FAIL lines.
# mutate.sh <name> <file> <perl -0pe expression> <suite args...>
M=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp10-v/mut
name=$1; file=$2; expr=$3; shift 3
rm -rf $M/$name; cp -r $M/base $M/$name
before=$(md5sum $M/$name/$file | cut -d' ' -f1)
perl -0pi -e "$expr" $M/$name/$file
after=$(md5sum $M/$name/$file | cut -d' ' -f1)
if [ "$before" = "$after" ]; then echo "MUTATION $name: NOT APPLIED"; exit 2; fi
cd $M/$name && PYTHONDONTWRITEBYTECODE=1 timeout 300 python3 -B "$@" > $M/$name.log 2>&1
rc=$?
echo "MUTATION $name: rc=$rc fails=$(grep -c '^FAIL' $M/$name.log)"; grep '^FAIL' $M/$name.log | cut -c1-220 | head -4
