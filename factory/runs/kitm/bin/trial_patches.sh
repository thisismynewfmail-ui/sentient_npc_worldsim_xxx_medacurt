# faults of kinds that stop the whole tree, patched in the trial tree only (each reported in runs/<id>/from_kitm.md); cwd = the trial tree
sed -i 's/^    verbs={}, effects={}, harsh={"on": "up", "col": "up", "sep": "up"},/    verbs={"free": "release"}, effects={}, harsh={"on": "up", "col": "up", "sep": "up"},/' sentient/hollow/kspec/bloom.py
sed -i 's/("med.grade.mind", 1.0), ("intellectual", 0.3), ("curious", 0.1)/("med.grade.mind", 1.0),/' sentient/hollow/kspec/lattice.py
