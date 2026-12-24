"""The kit: furnishings, shop fittings, street furniture, machines and the carved pieces of buildings (docs/kit.md).

    python tests/test_kit.py          (needs Node.js for the models; about 15 seconds)

* the table (sentient/world/kit.py): every kind is a block, its variants have names, a pair turns into its other half and back,
  the boxes turned to a facing are the boxes; there are furnishings enough for every people and every class of house;
* the models (web/js/kit/): every kind has one, in every variant, joined in every way it joins, running and still - none throws,
  none has a face inside out or without area, none reaches out of its place, and every texture it asks for has a painter;
* what stands on a table is drawn on it: the browser's sink agrees with the height of the server's boxes.
"""
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
FAILS = []


def check(ok, what):
    print(("  ok   " if ok else "  FAIL ") + what)
    if not ok:
        FAILS.append(what)


def table():
    from sentient.world import blocks as B, kit as K
    here = [d for d in K.DEFS if not d.get("gone")]
    check(len(here) == len({d["kind"] for d in here}) == len(B.KIT_ID), "%d kinds, each one block" % len(here))
    ids = [B.BY_NAME["k_" + d["kind"]]["id"] for d in K.DEFS]
    first = list(range(ids[0], ids[0] + K.FIRST))
    second = list(range(B.INNER_WALL + 1, B.INNER_WALL + 1 + K.SECOND - K.FIRST))
    third = list(range(ids[K.SECOND], ids[K.SECOND] + K.THIRD - K.SECOND))
    rest = list(range(len(B.BLOCKS) - (len(ids) - K.THIRD), len(B.BLOCKS)))
    check(ids == first + second + third + rest and B.INNER_WALL == first[-1] + 1, "their ids run on in the table's order, the inner wall and the steps of paving between")
    check(all(K.BY_KIND[d["pair"]]["pair"] == d["kind"] for d in K.DEFS if d["pair"]), "a pair's halves name each other")
    check(all(B.PAIR[B.PAIR[i]] == i for i in ids if B.PAIR[i]), "and so do their blocks")
    gone(K, B)
    check(all(K.kit_boxes(d, 0) == d["boxes"] for d in here), "facing north the boxes are the table's")
    ok = True
    for d in here:
        for f in range(4):
            for b in K.kit_boxes(d, K.meta(f, 3)):
                ok &= 0 <= b[0] < b[3] <= 1 and 0 <= b[2] < b[5] <= 1 and 0 <= b[1] < b[4] <= 2
        ok &= not d["boxes"] or max(b[4] for b in d["boxes"]) <= (2 if d["tall"] else 1.126)
    check(ok, "every box lies in the piece's own cell - two high where it is tall")
    check(all(0 < K.VARIANTS[v] <= 64 for v in K.VARIANTS), "every variant fits its six bits")
    check(all(K.label_of(d["kind"], v) for d in here for v in range(K.VARIANTS[d["vt"]])), "every variant has a name")
    seen = {K.style_of(K.variant(s, c)) for s in K.STYLES for c in range(5)}
    check(len(seen) == 60 and K.style_of(0) == (None, 1), "twelve peoples by five classes, and the plain one")
    # the owner's measure: a hundred furnishings and more for each people and each class
    furn = [d["kind"] for d in here if not d["kind"].endswith("_off") and "build" not in d["tags"] and "trim" not in d["tags"]]
    own = [k for k in furn if K.BY_KIND[k]["vt"] == "style"]
    check(len(own) >= 100, "%d furnishings made in every people's and every class's own way (%d with what they hold and show)" % (len(own), len(furn)))
    idle = [k for k in furn if not K.BY_KIND[k]["use"] and not K.BY_KIND[k]["container"] and not K.BY_KIND[k]["seat"]]
    print("       without a use of their own: " + ", ".join(idle))
    return K, B


def gone(K, B):
    """What was taken out stays out: its number is kept, and is air - in the world, in a chunk saved with one, among the items."""
    from sentient.items import items as I
    from sentient.world.chunk import Chunk
    out = [d for d in K.DEFS if d.get("gone")]
    check(len(out) == len(B.GONE) and all(not B.SOLID[g] and B.SHAPE[g] == "none" and "b:" + B.BLOCKS[g]["name"] not in I.ITEMS for g in B.GONE), "%d kind taken out: no piece, no item, its number kept" % len(out))
    car = re.compile(r"\b(motor ?car|car|automobile|truck|lorry|van|taxi|sedan)s?\b", re.I)
    check(not [b["name"] for b in B.BLOCKS if car.search((b["label"] or "") + " " + b["name"].replace("_", " "))], "there is no car among the blocks")
    c = Chunk(0, 0)
    c.set(3, 60, 4, B.BY_NAME["stone"]["id"])
    for g in B.GONE:
        c.set(3, 61, 4, g, 7)
    q = Chunk.from_save(c.to_save())
    check(q.get(3, 60, 4) == B.BY_NAME["stone"]["id"] and q.get(3, 61, 4) == 0 and q.get_meta(3, 61, 4) == 0, "a chunk saved with one in it is read without it")


def benches(B):
    """Blocks older than the kit that have a model: every trade's station, both halves of a bed."""
    return [{"kind": k, "conn": "", "pair": None, "vt": "style", "tall": 1, "mount": "floor"} for k in ["st_" + b["name"] for b in B.BLOCKS if b["station"]] + ["bed_head", "bed_foot"]]


def models(K, B):
    node = shutil.which("node")
    if not node:
        print("  skipped: Node.js is not installed")
        return
    defs = [{k: d[k] for k in ("kind", "vt", "conn", "pair", "mount", "tall")} for d in K.DEFS if not d.get("gone")] + benches(B)
    p = subprocess.run([node, os.path.join(HERE, "kit_check.mjs")], input=json.dumps({"defs": defs, "tables": K.client_tables()}), capture_output=True, text=True)
    if p.returncode:
        print(p.stderr[-2000:])
        check(False, "the models build")
        return
    o = json.loads(p.stdout)
    for kind in ("no model", "throws", "not a number", "empty", "face", "no area", "colour", "reach"):
        bad = [b[1] for b in o["bad"] if b[0] == kind]
        check(not bad, "%s: %s" % ({"no model": "every kind has a model", "throws": "none throws", "not a number": "every number is one", "empty": "none is empty",
                                    "face": "every face looks outward", "no area": "every face has an area", "colour": "colours in range",
                                    "reach": "none reaches out of its place"}[kind], "yes" if not bad else "%d, such as %s" % (len(bad), bad[0][:200])))
    check(not o["unpainted"], "every texture has a painter (%d of them)%s" % (len(o["tex"]), "" if not o["unpainted"] else ": " + ", ".join(o["unpainted"])))
    top = sorted(((v[0], k) for k, v in o["heavy"].items()), reverse=True)[:5]
    check(top[0][0] <= 1600, "the heaviest: " + ", ".join("%s %d" % (k, n) for n, k in top))
    # the heights things are set down on
    src = ("import {setup, sinkInto} from '%s'; import fs from 'node:fs'; const {blocks, ids} = JSON.parse(fs.readFileSync(0, 'utf8')); setup(blocks);"
           "process.stdout.write(JSON.stringify(ids.map((i) => sinkInto(i, 0))));") % ("file://" + os.path.join(ROOT, "web/js/shapes.js"))
    ids = [B.KIT_ID[k] for k in ("table", "low_table", "side_table", "counter", "shop_bar", "desk", "stool", "column")]
    q = subprocess.run([node, "--input-type=module", "-e", src], input=json.dumps({"blocks": B.client_registry(), "ids": ids}), capture_output=True, text=True)
    want = [16 - round(max(b[4] for b in B.collision_boxes(i, 0)) * 16) for i in ids]
    check(q.returncode == 0 and json.loads(q.stdout or "[]") == want, "things stand on the surfaces they are set on: %s" % want)


if __name__ == "__main__":
    K, B = table()
    models(K, B)
    print("FAILED: %d" % len(FAILS) if FAILS else "all ok")
    sys.exit(1 if FAILS else 0)
