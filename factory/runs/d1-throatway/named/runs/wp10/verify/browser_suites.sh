#!/bin/bash
# the browser parts of the suites WP-10's files reach (textures.js: test_hud; the people's page: test_hollow_people)
cd "$1" || exit 2
PYTHONDONTWRITEBYTECODE=1 timeout 900 python3 -B tests/test_hud.py > "$2/hud_browser.log" 2>&1; echo "test_hud rc=$? $(grep -c '^ok' $2/hud_browser.log) ok, $(grep -c '^FAIL' $2/hud_browser.log) FAIL"
PYTHONDONTWRITEBYTECODE=1 timeout 900 python3 -B tests/test_hollow_people.py > "$2/people_browser.log" 2>&1; echo "test_hollow_people rc=$? $(grep -c '^ok' $2/people_browser.log) ok, $(grep -c '^FAIL' $2/people_browser.log) FAIL"
