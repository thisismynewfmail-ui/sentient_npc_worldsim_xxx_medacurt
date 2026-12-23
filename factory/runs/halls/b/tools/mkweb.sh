#!/bin/bash
# mkweb.sh : a web folder for MY pictures only (never in the patch): the worktree's files by link, world.js and bmat.js with a stand-in for A's mood
# (one colour for the whole picture, window.__mood, set by the shot's hall), so a hall can be judged in its own light before A's part is merged
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h2; O=$F/out/halls-b/mix
rm -rf $O; mkdir -p $O/web/js/hollow $O/tools
for f in $W/web/*; do [ "$(basename $f)" = js ] || ln -s $f $O/web/; done
for f in $W/web/js/*; do b=$(basename $f); [ $b = hollow ] || [ $b = world.js ] || ln -s $f $O/web/js/; done
for f in $W/web/js/hollow/*; do b=$(basename $f); [ $b = bmat.js ] || ln -s $f $O/web/js/hollow/; done
python3 - $W $O <<'P'
import sys
W,O=sys.argv[1:3]
s=open(W+'/web/js/world.js').read()
n=s.count('uniform vec3 uHivePw;'); assert n>=1
s=s.replace('uniform vec3 uHivePw;','uniform vec3 uHivePw;\nuniform vec4 uMoodB;',1)
a='  col = col / (1.0 + 0.22 * max(col - 0.62, 0.0)) ;'
assert a in s, 'world tone line'
s=s.replace(a,'  if (hiveOn > 0.0 && uMoodB.w > 0.0) { float lg = dot(col, vec3(0.3, 0.59, 0.11)), gr = smoothstep(0.0, 0.06, col.g - max(col.r, col.b)); col = mix(col * mix(vec3(1.0), uMoodB.rgb * 1.25, 0.75), lg * uMoodB.rgb * 1.5, gr); }\n'+a)
b='    uHiveBox: { value: new THREE.Vector4(0, 0, 0, 0) }'
assert b in s
s=s.replace(b,'    uMoodB: (globalThis.__mood = globalThis.__mood || { value: new THREE.Vector4(0, 0, 0, 0) }),\n'+b,1)
open(O+'/web/js/world.js','w').write(s)
s=open(W+'/web/js/hollow/bmat.js').read()
a='  vec3 hive = vec3(0.62, 0.95, 0.72) * (0.45 + 0.55 * ll.z);'
assert a in s
s=s.replace(a,'  vec3 hive = mix(vec3(0.62, 0.95, 0.72), uMoodB.rgb, uMoodB.w) * (0.45 + 0.55 * ll.z);')
s=s.replace('float fogAmt(float d)','uniform vec4 uMoodB;\nfloat fogAmt(float d)',1)
a='  return { uTime: { value: 0 }, uDaylight'
assert a in s
s=s.replace(a,'  return { uMoodB: (globalThis.__mood = globalThis.__mood || { value: new THREE.Vector4(0, 0, 0, 0) }), uTime: { value: 0 }, uDaylight',1)
open(O+'/web/js/hollow/bmat.js','w').write(s)
P
