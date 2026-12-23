#!/bin/bash
# batch.sh: reads lines "<web dir name>|<out subdir>|<place hvm|hvs|hvl|cap|v1|town>|<shoot.mjs args>" from the file $1 and runs them one after another (one hrun slot)
# a file whose first line is @work: the lines of out/halls-a/work.txt instead, shared by every such job (each line is claimed once; none is begun after 560 s)
F=/tmp/claude-0/s/700943689241/scratchpad/factory; T=$F/runs/halls/a/tools; O=$F/out/halls-a; L=$1; SHARED=
[ "$(head -1 "$1")" = @work ] && { L=$O/work.txt; SHARED=1; mkdir -p $O/claims; }
one() {
  local web=$1 out=$2 place=$3 args=$4 P D
  case $place in hv2) P=$O/hv2/world.bin; D=$O/hv2/data.json;; cap) P=$O/cap/hive2.bin; D=$O/cap/data.json;; v1) P=$O/cap/hive1.bin; D=$O/cap/data1.json;; town) P=$O/cap/town.bin; D=$O/cap/data1.json;; hvm|hvs|hvl) P=$O/$place/world.bin; D=$O/$place/data.json;; esac
  echo "== $web $out $place $args"; mkdir -p $O/$out
  local tool=shoot.mjs; case "$args" in device:*) tool=device.mjs; args="--people $O/people.json --out $O/$out ${args#device:}";; shimmer:*) tool=shimmer.mjs; args="--out $O/$out ${args#shimmer:}";; fcost:*) tool=fcost.mjs; args=${args#fcost:};; *) args="--out $O/$out $args";; esac
  WEB=$O/web_$web/web eval "node --max-old-space-size=1100 --import $T/gl/three_hook.mjs $T/$tool --place $P --data $D $args"
}
while IFS='|' read -r web out place args <&3; do
  [ -z "$web" ] && continue; case "$web" in \#*|@*) continue;; esac
  if [ -n "$SHARED" ]; then
    [ $SECONDS -gt 560 ] && break
    k=$(printf '%s' "$web|$out|$place|$args" | md5sum | cut -c1-12); mkdir $O/claims/$k 2>/dev/null || continue
  fi
  one "$web" "$out" "$place" "$args" </dev/null; echo "-- done rc=$?"
done 3< "$L"
