F=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$F/out/d2-yoke-rv2; H="$F/plan/bin/hrun d2-yoke-rv2"
cd $O/tree
$H light 900 $F/runs/devkit/demo/client/run.py --kind yoke --tree $O/tree > $O/c_run.txt 2>&1; echo run $? >> $O/cli.sum
(cd $F/runs/devkit/demo/look; python3 -B check_pose.py $O/tree/web/js/hollow/pose_yoke.js --repo $O/tree) > $O/c_pose.txt 2>&1; echo pose $? >> $O/cli.sum
(cd $F/runs/devkit/demo/look; python3 -B check_fit.py $O/tree/web/js/hollow/kind_yoke.js $O/tree/web/js/hollow/pose_yoke.js --repo $O/tree) > $O/c_fit.txt 2>&1; echo fit $? >> $O/cli.sum
$H browser 900 node tools/hollow_devices_gallery.mjs --kinds yoke --out $O/dev > $O/g_dev.txt 2>&1; echo dev $? >> $O/cli.sum
for i in 1 2 3 4 5; do python3 -B $O/v/patch.py $O/v/c$i.json tools/g_c$i.mjs; $H browser 900 node tools/g_c$i.mjs --kinds yoke --sheets dev --out $O/c$i > $O/g_c$i.txt 2>&1; echo c$i $? >> $O/cli.sum; done
$H browser 900 node tools/hollow_people_gallery.mjs --kinds yoke --out $O/ppl > $O/g_ppl.txt 2>&1; echo ppl $? >> $O/cli.sum
echo DONE >> $O/cli.sum
