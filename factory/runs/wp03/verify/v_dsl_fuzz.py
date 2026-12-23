"""Verifier probe: compile_rule(rule)(ctx) == test(rule, ctx) (and the same rng draws) over every declared path, every op,
attribute-style contexts (Body-like objects), junk values, waivers - 60,000 rules over three fresh seeds."""
import math, random, sys
sys.path.insert(0, ".")
sys.dont_write_bytecode = True
from sentient.hollow import kindspec as K

PREFIX_SAMPLES = ["ah.drawn", "ah.ease", "ah.x", "mind.fear", "mind.joy", "dev.st.on", "dev.st.jam", "dev.st.grow", "dev.st.tray",
                  "dev.proc.stopped", "dev.p.pumps", "dev.tray.haem", "dev.tray.resin", "hive.line.torque", "hive.line.nerve",
                  "hive.line.sap", "hive.stock.haem", "hive.stock.lumen", "hive.stock.crowns", "notes.strike", "ledger.hb",
                  "ledger.g.nerve", "ledger.plasma"]
PATHS = sorted(K.PATHS) + PREFIX_SAMPLES

class Obj:
    def __init__(self, **kw):
        self.__dict__.update(kw)

class BodyObj(Obj):
    def total_bleed(self):
        return self.__dict__.get("_tb", 0.0)

def junk(rng):
    return rng.choice((0.0, 0.3, 0.6, 0.9, 1.0, -1.0, 1e9, float("nan"), float("inf"), None, "x", "", True, False, 0, 1, 2,
                       [], {}, [1], rng.uniform(-1, 2)))

def value(rng, op):
    if op in ("<", "<=", ">", ">="):
        return rng.choice((0, 1, 0.5, 0.12, 0.85, 24, 1e9, -1.0, rng.uniform(-1.0, 2.0)))
    if op == "is":
        return rng.random() < 0.5
    pool = (True, False, None, 0, 1, 0.5, 0.0, 1.0, "labor", "harvest", "x", "", 2, -1)
    if op in ("in", "not in"):
        return [rng.choice(pool) for _ in range(rng.randint(0, 4))]
    return rng.choice(pool)

def rule(rng, depth=0):
    if depth < 3 and rng.random() < 0.12:
        return {"any": [rule(rng, depth + 1) for _ in range(rng.randint(1, 3))]}
    out = []
    for _ in range(rng.randint(0, 5)):
        if depth < 3 and rng.random() < 0.1:
            out.append({"any": [rule(rng, depth + 1) for _ in range(rng.randint(1, 3))]})
        else:
            op = rng.choice(K.OPS)
            out.append([rng.choice(PATHS), op, value(rng, op)])
    return out

def ctx(rng):
    def maybe(p, v):
        return v if rng.random() < p else None
    med = {k: junk(rng) for k in K.MED_DEFAULTS if rng.random() < 0.4}
    if rng.random() < 0.5:
        med.update(draw_t=junk(rng) if rng.random() < 0.3 else rng.uniform(0, 5000),
                   calls=rng.choice(({"a": junk(rng), "b": junk(rng)}, junk(rng))),
                   memgap=rng.choice((["t"] * rng.randint(0, 3), junk(rng))),
                   mob=rng.choice(({"t": rng.uniform(0, 5000), "last": junk(rng), "n": junk(rng), "bar": junk(rng)}, junk(rng))),
                   dose=rng.choice(({"n": junk(rng), "bar": junk(rng), "t": rng.uniform(0, 5000)}, junk(rng))),
                   grade=rng.choice(({"nerve": junk(rng), "mind": junk(rng)}, junk(rng))))
    if rng.random() < 0.3:
        med = Obj(**{k: v for k, v in med.items()})            # an attribute-style med (getattr path)
    bkw = {k: junk(rng) for k in K.BODY_DEFAULTS if rng.random() < 0.5}
    parts = rng.choice(({"head": {"pain": junk(rng), "bleed": junk(rng)}, "l_hand": {"frac": junk(rng), "bleed": rng.random()}},
                        junk(rng), {"head": Obj(pain=junk(rng), bleed=0.2, frac=False)}))
    bkw["parts"] = parts
    if rng.random() < 0.3:
        bkw.pop("blood_loss", None)
        bkw.update(blood=junk(rng), blood_max=junk(rng))
    body = None
    r = rng.random()
    if r < 0.4:
        body = bkw
    elif r < 0.6:
        b = BodyObj(**bkw)
        b._tb = junk(rng) if rng.random() < 0.5 else rng.random()
        body = b
    mind = maybe(0.5, rng.choice(({"fear": junk(rng)}, Obj(fear=junk(rng)))))
    dev = maybe(0.85, {"on": junk(rng), "jam": junk(rng), "fault": junk(rng), "broken": junk(rng),
                       "occ": rng.choice(([rng.choice(("n1", None, "", 0)) for _ in range(3)], junk(rng))),
                       "slots": junk(rng), "deck": junk(rng), "sab": junk(rng), "svc_t": junk(rng), "mask": junk(rng),
                       "wear": junk(rng), "up": junk(rng), "out": junk(rng), "p_low": junk(rng),
                       "st": rng.choice(({"on": junk(rng), "tray": junk(rng), "jam": junk(rng), "grow": junk(rng)}, junk(rng))),
                       "proc": rng.choice(({"stopped": junk(rng)}, junk(rng))), "p": {"pumps": junk(rng)},
                       "tray": rng.choice(({"haem": junk(rng), "resin": rng.randint(0, 4)}, junk(rng)))})
    hive = maybe(0.85, {"alarm": junk(rng), "power": junk(rng), "lumen": junk(rng), "doctrine": rng.choice(K.DOCTRINES + (None, 3)),
                        "gen": junk(rng), "reach": junk(rng), "faces": junk(rng), "money": junk(rng),
                        "eco": rng.choice(({"line": {"torque": junk(rng), "nerve": [junk(rng), junk(rng)], "sap": junk(rng)},
                                            "stock": {"haem": junk(rng), "crowns": junk(rng)},
                                            "power": rng.choice(({"bank": [junk(rng)] * 3, "band": [rng.choice(K.BANDS + ("x",))] * 3}, junk(rng))),
                                            "growth": {"walls": junk(rng)}}, junk(rng)))})
    return {"med": med if rng.random() < 0.9 else None, "body": body, "mind": mind,
            "ah": maybe(0.6, rng.choice(({"drawn": junk(rng), "ease": junk(rng), "x": junk(rng)}, Obj(drawn=junk(rng))))),
            "dev": dev, "hive": hive,
            "taken": maybe(0.5, {"read": junk(rng), "voice": junk(rng)}), "idx": maybe(0.5, {"read": junk(rng)}),
            "notes": maybe(0.5, {"strike": junk(rng)}),
            "ledger": maybe(0.5, rng.choice(({"hb": junk(rng), "plasma": junk(rng), "g": {"nerve": junk(rng)}}, {"g": junk(rng)}))),
            "held_h": junk(rng), "now": rng.choice((rng.uniform(0, 6000), junk(rng))),
            "waive": maybe(0.2, tuple(rng.sample(PATHS, 3)))}

total = diff = errs = hold = 0
for seed in (8675309, 271828, 1618033):
    rng = random.Random(seed)
    for i in range(20000):
        r = rule(rng)
        try:
            f = K.compile_rule(r)
        except ValueError:
            errs += 1
            continue
        c = ctx(rng)
        s = rng.randrange(1 << 30)
        c1, c2 = dict(c, rng=random.Random(s)), dict(c, rng=random.Random(s))
        try:
            a = f(c1)
        except Exception as e:
            a = ("raise", type(e).__name__)
        try:
            b = K.test(r, c2)
        except Exception as e:
            b = ("raise", type(e).__name__)
        total += 1
        same = c1["rng"].random() == c2["rng"].random()
        if a == b and same and not isinstance(a, bool):
            raised = globals().get("raised", 0) + 1; globals()["raised"] = raised
            continue
        if a != b or not same:
            diff += 1
            if diff <= 5:
                print("DIFF", r, "->", a, b, same)
        hold += a is True
print("rules %d (refused %d), differ %d, both raised %d, hold %d" % (total, errs, diff, globals().get("raised", 0), hold))
