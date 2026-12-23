# overlay.sh <ref for the base> <outdir>: base tree + every device branch's own files
R=/home/user/sentient_npc_worldsim_xxx_medacurt; O=$2; rm -rf $O; mkdir -p $O; cd $R
git archive $1 sentient tests web/js web/vendor 2>/dev/null | tar x -C $O || git archive $1 sentient tests web/js | tar x -C $O
for b in $(git for-each-ref --format='%(refname:short)' 'refs/heads/fp/d[1-6]-*'); do k=${b#fp/d?-}
 for f in sentient/hollow/dev_$k.py sentient/hollow/klines/$k.py sentient/hollow/kspec/$k.py tests/kinds/$k.py web/js/hollow/kind_$k.js web/js/hollow/pose_$k.js; do
  git show $b:$f > $O/$f.tmp 2>/dev/null && mv $O/$f.tmp $O/$f || rm -f $O/$f.tmp; done; done
