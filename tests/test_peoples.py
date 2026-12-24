"""The peoples (life/culture.py, genome.py ANCESTRY, clothing.py FOLK), their genes, and skin files (life/skinfile.py).

    python tests/test_peoples.py          (about 15 s; no browser, no world)

  * every people has a way of its own: a name, an essence, a greeting for a stranger and for a friend, a gesture the browser can make
    (web/js/weapons/poses.js), hair the browser can cut (web/js/folk/hair.js), a bearing (ways.js);
  * the genes: every body form there is occurs, inherited; each people is known by its looks, on average; a child is between its parents,
    never a copy; the genes that came late take nothing from the dice everything else is drawn with, and whoever was saved without them
    has them, always the same;
  * hair is worn as it is worn among them, by most who keep to such things, by fewer of the rebellious; a child wears no mohawk;
  * greetings: a stranger is a stranger, a friend is named;
  * a skin file is taken in if it is one and turned away if not; whoever wears one is of the form it was made for, in their genes, and
    their children have it from them; without it they are who they were.
"""
import base64
import collections
import json
import os
import random
import re
import struct
import sys
import tempfile
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from sentient.life import culture as K                                     # noqa: E402
from sentient.life import genome as G                                      # noqa: E402
from sentient.life import npc as N                                         # noqa: E402
from sentient.life import skinfile as SKIN                                 # noqa: E402

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)


def js(*p):
    return open(os.path.join(ROOT, "web", "js", *p), encoding="utf-8").read()


def png(w, h, px=(200, 150, 120, 255)):
    raw = b"".join(b"\0" + bytes(px) * w for _ in range(h))
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))             # noqa: E731
    return b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b"")


def main():
    rng = random.Random(2024)
    poses, hair, ways, measure, face = js("weapons", "poses.js"), js("folk", "hair.js"), js("folk", "ways.js"), js("folk", "measure.js"), js("folk", "face.js")
    bad = []
    for c, P in K.PEOPLES.items():
        bad += ["%s: no %s" % (c, k) for k in ("name", "essence", "manner", "greet", "again", "bye", "no", "hands", "hair", "beard") if not P.get(k)]
        bad += [] if re.search(r"\n  %s\(t, f, s\)" % P["hands"], poses) else ["%s: no gesture %s" % (c, P["hands"])]
        bad += ["%s: no hair %s" % (c, s) for L in P["hair"].values() for s in L if not re.search(r"\b%s: (\{|null)" % s, hair)]
        bad += [] if re.search(r"\b%s: \{ lean" % c, ways) else ["%s: no bearing" % c]
        bad += [] if c in G.ANCESTRY else ["%s: no ancestors" % c]
    check(not bad and len(K.PEOPLES) == 11, "eleven peoples, each with a way of its own that the browser can show%s" % (": %s" % bad[:5] if bad else ""))
    # ---------------------------------------------------------------- the genes
    forms, mean = collections.Counter(), {}
    for c in G.ANCESTRY:
        acc = collections.defaultdict(list)
        for i in range(260):
            p = G.human_phenotype(G.Genome.random_human(rng, c, "fm"[i % 2]), 28.0)
            forms[p["sex"], p["form"]] += 1
            for k, v in list(p["face"].items()) + [("height", p["height"]), ("fat", p["body_fat"])]:
                acc[k].append(v)
        mean[c] = {k: sum(v) / len(v) for k, v in acc.items()}
    every = set(re.findall(r"^  (\w+): \[", measure, re.M))
    check(every == {f for _, f in forms}, "every form of body there is occurs: %s" % sorted("%s %s %d%%" % (s, f, 100 * n / (130 * 11)) for (s, f), n in forms.items()))
    check(all(re.search(r"G\('%s'" % k, face) for k in ("eye_round", "lash", "brow_arch", "mouth_w")), "the browser draws the genes that came late")
    w = mean
    check(w["stone"]["height"] < w["hearth"]["height"] < w["frost"]["height"] and w["elder"]["ears"] > w["hearth"]["ears"] + 0.3 and w["sun"]["lash"] > w["iron"]["lash"] + 0.15 and w["ashen"]["cheek"] < w["hearth"]["cheek"] - 0.3
          and w["verdant"]["eye_round"] > w["iron"]["eye_round"] + 0.3 and w["aurelian"]["brow_arch"] > w["iron"]["brow_arch"] + 0.3 and w["ashen"]["fat"] < w["hearth"]["fat"] - 0.02, "each people is known by its looks")
    m, f = G.Genome.random_human(rng, "stone", "f"), G.Genome.random_human(rng, "elder", "m")
    kids = [G.human_phenotype(m.cross(f, rng), 28.0) for _ in range(160)]
    pm, pf = G.human_phenotype(m, 28.0), G.human_phenotype(f, 28.0)
    ok = 0
    keys = ("ears", "lash", "eye_round", "brow_arch", "mouth_w", "leg_ratio", "nose_w")
    for k in keys:
        a = [q["face"][k] for q in kids if q["sex"] == "f"]
        lo, hi = sorted((pm["face"][k], pf["face"][k]))
        ok += lo - 0.35 <= sum(a) / len(a) <= hi + 0.6 and len(set(a)) >= 3          # (one locus: four ways it can fall, and a mutation)
    check(ok >= len(keys) - 1, "children are something in between their parents, and no two alike (%d of %d features)" % (ok, len(keys)))
    # the late loci take nothing from anybody's dice
    r1, r2 = random.Random(9), random.Random(9)
    a = G.Genome.random_human(r1, "neo", "f")
    late = {d["name"] for d in G.LATE_LOCI}
    keep, G.Genome.late = G.Genome.late, lambda self, anc=None: self
    b = G.Genome.random_human(r2, "neo", "f")
    G.Genome.late = keep
    check(r1.random() == r2.random() and all(a.loci[k] == b.loci[k] for k in b.loci) and late <= set(a.loci) and not late & set(b.loci), "the genes that came late take nothing from the dice everything else is drawn with")
    old = a.to_json()
    old["loci"] = {k: v for k, v in old["loci"].items() if k not in late}
    x, y = G.Genome.from_json(json.loads(json.dumps(old))), G.Genome.from_json(json.loads(json.dumps(old)))
    check(late <= set(x.loci) and x.to_json() == y.to_json() and G.Genome.from_json(x.to_json()).to_json() == x.to_json(), "whoever was saved without them has them, always the same")
    # ---------------------------------------------------------------- hair and greetings
    own = {}
    for c, P in K.PEOPLES.items():
        for name, tags in (("plain", {}), ("keeps", {"traditional": 0.9}), ("rebel", {"rebellious": 0.9})):
            n = 0
            for i in range(240):
                h = N.choose_hair(random.Random(i), "fm"[i % 2], dict(tags), c, 30.0, {"face": {"a": i * 0.013, "b": rng.random()}, "bald": 0})
                n += h["style"] in P["hair"]["fm"[i % 2]]
            own[c, name] = n / 240.0
    check(all(own[c, "keeps"] > 0.45 for c in K.PEOPLES) and sum(own[c, "rebel"] < own[c, "keeps"] for c in K.PEOPLES) >= 10, "hair is worn as it is worn among them, by most who keep to such things (%s)" % ", ".join("%s %d%%" % (c, 100 * own[c, "keeps"]) for c in K.PEOPLES))
    kids = {N.choose_hair(random.Random(i), "fm"[i % 2], {}, "ashen", 8.0, {"face": {"a": i * 0.01}, "bald": 0})["style"] for i in range(200)}
    check(not kids & {"mohawk", "half_shave", "wired_dreads"} and all(N.choose_hair(random.Random(i), "m", {}, "stone", 9.0, {"face": {"a": i * 0.01}, "bald": 0})["facial"] == "none" for i in range(60)), "a child has a child's hair, and no beard")
    p = N.make_npc(rng, "n1", None, None, culture="frost", age=30.0)
    check(K.greet(rng, p, "Mara") and any("Mara" in K.greet(random.Random(i), p, "Mara") for i in range(9)) and not any("%s" in K.greet(random.Random(i), p) for i in range(30)), "a stranger is a stranger, a friend is named: %s / %s" % (K.greet(random.Random(1), p), K.greet(random.Random(1), p, "Mara")))
    check("the Frosthold" in K.words(p) and "oath" in K.words(p), "and a language model is told whose child it speaks for")
    # ---------------------------------------------------------------- skin files
    d = tempfile.mkdtemp(prefix="peoples_")
    good = base64.b64encode(png(64, 64)).decode()
    k = SKIN.store(d, "data:image/png;base64," + good)
    check(SKIN.read(d, k) == png(64, 64) and SKIN.store(d, good) == k and SKIN.store(d, base64.b64encode(png(64, 32)).decode()) != k, "a skin file is kept, once, by what is in it")
    turned = 0
    for b64 in (None, "", "nonsense!", base64.b64encode(b"GIF89a" + b"0" * 200).decode(), base64.b64encode(png(50, 64)).decode(), base64.b64encode(png(64, 48)).decode(), base64.b64encode(png(64, 64)[:20]).decode()):
        try:
            SKIN.store(d, b64)
        except ValueError:
            turned += 1
    check(turned == 7 and SKIN.read(d, "../../etc/passwd") is None and SKIN.read(d, "0" * 40) is None, "what is none is turned away, and nothing else can be read (%d of 7)" % turned)
    thin = broad = born = 0
    for i in range(24):
        n = N.NPC(N.make_npc(rng, "s%d" % i, None, None, culture=list(K.PEOPLES)[i % 11], age=26.0, sex="fm"[i % 2]))
        SKIN.wear(n, k, True)
        thin += n.phen["form"] == "thin_skin" and n.appearance()["skinfile"] == k
        o = N.NPC(N.make_npc(rng, "t%d" % i, None, None, culture="meridian", age=26.0, sex="mf"[i % 2]))
        SKIN.wear(o, k, True)
        kid = n.genome.cross(o.genome, rng) if n.sex == "f" else o.genome.cross(n.genome, rng)
        born += G.human_phenotype(kid, 25.0)["form"] in ("thin_skin", "slim", "skinny")
        SKIN.wear(n, k, False)
        broad += n.phen["form"] in ("classic", "sturdy")
        SKIN.wear(n, None)
    check(thin == 24 and broad == 24, "whoever wears one is of the form it was made for (%d narrow, %d broad of 24)" % (thin, broad))
    check(born >= 20 and "skinfile" not in n.appearance(), "their children have it from them (%d of 24), and without it they are who they were" % born)
    print("%d failed" % len(FAILS))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
