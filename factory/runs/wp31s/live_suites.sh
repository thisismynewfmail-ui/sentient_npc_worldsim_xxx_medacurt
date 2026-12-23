#!/bin/bash
# my own suites on the export with the builders' real rows (42 kinds live)
S=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp31s; export PYTHONDONTWRITEBYTECODE=1
cd $S/snap/live
for w in "test_hollow_registry.py" "test_hollow_devices.py" "test_hollow_words.py" "test_hollow_factory_client.py" "test_hive_gen2.py --quick"; do
  n=$(echo $w | tr ' ' '_'); python3 -B tests/$w > $S/live_$n.log 2>&1; echo "== $w on live: rc=$?"; grep "^FAIL\|Traceback" $S/live_$n.log | cut -c1-500 | head -12
done
# the two patches as they are handed over, on stubs (b) and on the real rows (live)
for t in b live; do
  cd $S/snap/$t
  python3 -B $S/../../runs/wp31s/some_sections.py test_hollow_safety sec_verbs sec_acts > $S/last_safety_$t.log 2>&1; echo "== safety sec_verbs, sec_acts on $t: rc=$?"; grep "^FAIL\|Traceback\|Error" $S/last_safety_$t.log | cut -c1-400 | head
  python3 -B $S/../../runs/wp31s/u_units.py u4_broken u5_regrow u6_plan u7_queue > $S/last_growth_$t.log 2>&1; echo "== growth U4-U7 on $t: rc=$?"; grep "^FAIL\|Traceback\|failure(s)" $S/last_growth_$t.log | cut -c1-400 | head
done
# the page's tables from the real rows
cd $S/snap/live; python3 -B tools/hollow_docs.py --check > $S/live_docs_check.log 2>&1; echo "== hollow_docs --check on live: rc=$? (1 = the page is behind the rows, as it must say)"; tail -4 $S/live_docs_check.log | cut -c1-300
rm -rf $S/live_docs2; mkdir -p $S/live_docs2; python3 -B tools/hollow_docs.py --out $S/live_docs2 > $S/live_docs_out.log 2>&1; echo "== hollow_docs --out on live: rc=$?"; ls $S/live_docs2
# fp/docz's newest page joined with mine, then my helper once and once more
rm -rf $S/snap/docz; cp -r $S/snap/a $S/snap/docz; cp $S/docz_try/merged.md $S/snap/docz/docs/hollow.md
cd $S/snap/docz; for i in 1 2; do python3 -B $S/../../runs/wp31s/after_docz.py $S/snap/docz > $S/after_docz_$i.log 2>&1; echo "== after_docz.py, time $i: rc=$?"; cut -c1-200 $S/after_docz_$i.log; done
python3 -B tools/hollow_docs.py --check > $S/after_docz_check.log 2>&1; echo "== hollow_docs --check on the joined page: rc=$?"
