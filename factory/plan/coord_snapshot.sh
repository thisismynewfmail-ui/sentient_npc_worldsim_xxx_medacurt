#!/bin/bash
# coord_snapshot.sh <out_dir> - the coordinator's scratchpad state worth keeping (reports, verdicts, journal results, scripts,
# probes), without logs, images or staged copies of the tree. Pushed to claude/bold-tesla-5qkxg2-wip/coord at a pause.
set -eu
S=${HRUN_S:-/tmp/claude-0/s/700943689241/scratchpad}; F=$S/factory; OUT=$1
WJ=/root/.claude/projects/-home-user-sentient-npc-worldsim-xxx-medacurt/eba8d5bd-8fd0-59b8-a1fc-407a4e7c172f/subagents/workflows
rm -rf "$OUT"; mkdir -p "$OUT/factory"
EXT='.*\.(md|json|jsonl|txt|patch|diff|py|mjs|js|sh|csv|cc)$|^runs/devkit/(scratch/[a-z]+/[^/]+\.log|pictures/[^/]+\.jpg)$|^runs/([^/]+|agents/[^/]+)/named/'
cd "$F"
{
  find runs -maxdepth 1 -type f || true
  find runs -mindepth 2 -maxdepth 2 -type f || true
  find runs -mindepth 3 -maxdepth 3 -type f -regextype posix-extended \
       -regex 'runs/[^/]+/(verify|repair|tools|director|explore_a|explore_b|mutations?)/[^/]+' || true
  find runs -mindepth 3 -maxdepth 3 -type f -path 'runs/*/other_trees/*.patch' || true      # unsaved edits of trial trees and of the hall agents' trees (tools/save_edits.sh)
  find runs -mindepth 4 -type f -path 'runs/*/named/*' || true                              # what the notes name outside the report folders (tools/named.py)
  find runs/PAUSE -type f || true
  if [ -d runs/PAUSE2 ]; then find runs/PAUSE2 -type f || true; fi
  if [ -d runs/PAUSE3 ]; then find runs/PAUSE3 -type f || true; fi
  if [ -d runs/launch ]; then find runs/launch -type f || true; fi
  find runs/devkit -type f ! -path '*/scratch/*' || true
  find runs/devkit/scratch -mindepth 2 -maxdepth 2 -type f -size -200k || true      # the small proofs the handbook and LESSONS.md name (no staged trees)
  find runs -mindepth 3 -maxdepth 7 -type f -path 'runs/d[1-7]-*/draft/*' || true
  for d in runs/agents runs/halls; do if [ -d $d ]; then find $d -type f ! -name '*.png' ! -name '*.jpg' || true; fi; done      # the main machine's direct agents (tools/agents_state.py) and the halls team's notes and tools
  find plan -type f ! -path 'plan/plan_gen/*' || true
  find . -maxdepth 1 -type f \( -name 'architecture_brief.md' -o -name 'map_*.md' \) -printf '%P\n' || true
  find design -type f || true      # the design documents too: the build farm's machines have no other copy at this path (Dec 23)
} | sort -u | grep -E "$EXT|/hrun$|/TOOL_READY$|/STATUS.md$|backup.log$|/FIXTURE_READY$|/prio.txt$" | grep -v '__pycache__' | while read -r f; do
  z=$(stat -c %s "$f" 2>/dev/null) || continue
  [ "$z" -le 1048576 ] || case "$f" in runs/*/other_trees/*.patch) [ "$z" -le 4000000 ] || continue;; *) continue;; esac
  mkdir -p "$OUT/factory/$(dirname "$f")"; cp "$f" "$OUT/factory/$f" 2>/dev/null || true      # (a file that has just gone is no reason to lose all that follow)
done
mkdir -p "$OUT/factory/runs/PAUSE/journals"
for r in wf_2a4c52be-d5a wf_1c731085-0c2 wf_295b6c0e-a6a wf_06155184-2e5 wf_74aa1c33-68c wf_17a3e4c9-2d9 wf_351969b6-2b9 wf_66dea553-cab wf_f265e4cc-5ed wf_1ad35858-5d6 wf_70137e6c-c7d wf_5664eab4-f96 wf_7b7ae77d-48b wf_c99c542a-73d wf_6a4bfa0c-6ac wf_22e8f99c-456 wf_d8d08d35-029; do
  [ -f "$WJ/$r/journal.jsonl" ] && cp "$WJ/$r/journal.jsonl" "$OUT/factory/runs/PAUSE/journals/$r.jsonl"
done
[ -d "$S/coord" ] && { mkdir -p "$OUT/probes"; cp "$S"/coord/*.py "$S"/coord/*.mjs "$OUT/probes/" 2>/dev/null || true; }
# a snapshot without these is no snapshot: say so and fail (push_coord.sh then pushes nothing)
for f in plan/cloud/bootstrap.sh plan/cloud/REMOTE.md plan/cloud/pause.sh plan/cloud/recover.sh plan/fp_packages.js plan/bin/hrun plan/tools/stage.py design/plan.md design/decisions.md design/transport.md runs/STATUS.md runs/devkit/LESSONS.md; do
  [ -f "$OUT/factory/$f" ] || { echo "SNAPSHOT INCOMPLETE: $f is missing"; exit 4; }
done
cat > "$OUT/README.md" <<'TXT'
# The factory build's coordinator state (snapshot)

Restore with: copy factory/ over the scratchpad's factory/ folder (/tmp/claude-0/s/700943689241/scratchpad/factory/, or
whatever the session's scratchpad is, symlinked to that path), after docs/factory-build/README.md's steps 1-3. It holds
every package's reports, verdicts and doc deltas (runs/<id>/), the finished stages of the workflows stopped at the pause
(runs/<id>/journal_<stage>.json, runs/PAUSE/), the scripts (plan/), and the design tools. Logs, pictures and staged copies
of the tree are left out.
TXT
echo "snapshot: $(find "$OUT" -type f | wc -l) files, $(du -sh "$OUT" | cut -f1)"
