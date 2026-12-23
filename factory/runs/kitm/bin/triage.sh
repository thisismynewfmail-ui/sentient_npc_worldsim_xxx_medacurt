#!/bin/bash
# triage.sh <gate file> [width] - every red of a gate run, its FAIL lines (the ONLY NameError left out)
for l in $(grep -hv "rc=0\|SKIP" $1 | sed 's/.*log=//'); do grep -q "NameError: name 'ONLY'" $l && ! grep -q '^FAIL' $l && continue
echo "## $(head -1 $l | sed 's/.*python3 -B //') $(tail -1 $l | cut -c1-20)"; grep -E '^(FAIL|[A-Za-z]*Error)' $l | cut -c1-${2:-420} | grep -v "^FAILED" | head -${3:-9}; grep -qE '^FAIL|Error' $l || tail -4 $l | cut -c1-300; done
