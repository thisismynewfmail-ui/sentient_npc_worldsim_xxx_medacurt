#!/bin/bash
# every hall of the medium hive on the merged tree, with the real racks on ways1's rails
export PYTHONDONTWRITEBYTECODE=1; cd /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/merged_tree
node tools/hollow_halls_gallery.mjs --size medium --doctrine harvest --seed 1234 --halls all --ways --native /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/t/gl --cache /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/cache_m --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/merged_all 2>&1 | cut -c1-900; echo "== rc ${PIPESTATUS[0]}"
