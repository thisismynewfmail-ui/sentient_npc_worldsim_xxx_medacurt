#!/bin/bash
MU=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp10/verify/mutate.sh
$MU novic web/js/hollow/bmat.js 's/  vCol = instanceColor;\n  vIC = 1\.0;/  vCol = instanceColor;\n  vIC = 0.0;/' tests/test_hollow_shaders.py
$MU sides web/js/hollow/bmat.js 's/side: THREE\.DoubleSide, fixed: \{\n      uBase/side: (name === "metal" ? THREE.FrontSide : name === "throat" ? THREE.BackSide : THREE.DoubleSide), fixed: {\n      uBase/' tests/test_hollow_shaders.py
$MU levelcut web/js/hollow/bmat.js 's/if \(uMode < 0\.5 && T > uLevel \+ 0\.012\) discard;//' tests/test_hollow_shaders.py
