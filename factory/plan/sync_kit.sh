#!/bin/bash
# sync_kit.sh - refresh docs/factory-build (the factory build's resume kit) in the trunk worktree from the
# coordinator's scratchpad. Run before each push; then commit docs/factory-build on the trunk (signed) and merge.
#   sync_kit.sh [trunk_worktree]
set -eu
S=${HRUN_S:-/tmp/claude-0/s/700943689241/scratchpad}; F=$S/factory
R=/home/user/sentient_npc_worldsim_xxx_medacurt
T=${1:-$R/.claude/worktrees/factory-trunk}
K=$T/docs/factory-build
mkdir -p "$K/kit/bin" "$K/kit/plan" "$K/kit/design_tools" "$K/runs"
cp "$F/plan/RESUME.md" "$K/README.md"
cp "$F/runs/STATUS.md" "$K/STATUS.md"
cp "$F/plan/"*.js "$F/plan/"*.sh "$K/kit/"
cp "$F/plan/bin/hrun" "$F/plan/bin/owncheck.py" "$K/kit/bin/"
mkdir -p "$K/kit/cloud"; cp "$F/plan/cloud/"*.sh "$F/plan/cloud/"*.py "$F/plan/cloud/"*.json "$F/plan/cloud/REMOTE.md" "$F/plan/cloud/continue_message.txt" "$K/kit/cloud/"      # the machines: pause, recover, keep in step
for d in audit tools proto_amended; do
  rm -rf "$K/kit/plan/$d"; mkdir -p "$K/kit/plan/$d"
  (cd "$F/plan/$d" && find . -type f ! -name '*.pyc' ! -path '*__pycache__*' -size -400k -print0 | xargs -0 -I{} cp --parents {} "$K/kit/plan/$d/")
done
for f in kinds_all.json verbs.json table22.md integ_notes.md; do [ -f "$F/plan/$f" ] && cp "$F/plan/$f" "$K/kit/plan/"; done
cp "$F/design/tools/"*.py "$K/kit/design_tools/"
# the reports of every package merged into the trunk (fp/<id> branches, and factory-gen for WP-02)
ids=$(git -C "$T" log --first-parent --merges --format=%s HEAD | sed -n 's#^Merge fp/\([A-Za-z0-9_-]*\) into factory.*#\1#p' | sort -u | tr '\n' ' ')
if git -C "$T" log --first-parent --merges --format=%s HEAD | grep -q '^Merge factory-gen into factory'; then ids="$ids wp02"; fi
for id in $ids; do
  [ -d "$F/runs/$id" ] || continue
  mkdir -p "$K/runs/$id"
  for f in "$F/runs/$id/"*.md "$F/runs/$id/"*.json "$F/runs/$id/allow.txt" "$F/runs/$id/"mutations*; do
    [ -f "$f" ] || continue
    [ "$(stat -c %s "$f")" -le 400000 ] && cp "$f" "$K/runs/$id/"
  done
done
# (the records of the pauses of Dec 18 to 20 are history: README.md says how to go on now)
git -C "$T" rm -rq --cached --ignore-unmatch docs/factory-build/PAUSE2.md docs/factory-build/PAUSE3.md docs/factory-build/pause2 docs/factory-build/pause3 docs/factory-build/kit/recover.sh 2>/dev/null; rm -rf "$K/PAUSE2.md" "$K/PAUSE3.md" "$K/pause2" "$K/pause3" "$K/kit/recover.sh"
# the launch notes of the next packages
if [ -d "$F/runs/launch" ]; then
  mkdir -p "$K/kit/launch"; cp "$F/runs/launch/"*.py "$F/runs/launch/"*.json "$K/kit/launch/" 2>/dev/null || true
fi
find "$K" -name '*.pyc' -delete; find "$K" -name __pycache__ -type d -empty -delete
echo "kit synced into $K: $(find "$K" -type f | wc -l) files, $(du -sh "$K" | cut -f1); packages: $ids"
