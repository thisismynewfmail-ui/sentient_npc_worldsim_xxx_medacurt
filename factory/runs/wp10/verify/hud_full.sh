#!/bin/bash
# test_hud.py with its browser part, in the tree given (the base or the package), log to the file given
cd "$1" || exit 2
PYTHONDONTWRITEBYTECODE=1 timeout 900 python3 -B tests/test_hud.py > "$2" 2>&1; echo "test_hud ($1) rc=$? $(grep -c '^ok' $2) ok, $(grep -c '^FAIL' $2) FAIL"
