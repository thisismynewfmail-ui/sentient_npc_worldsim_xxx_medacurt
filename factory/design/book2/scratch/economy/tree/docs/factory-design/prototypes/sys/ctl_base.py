"""The controls design's per-kind data: constructors, the checker and the renderer.

Scratch tool for design/controls.md (never imported by the game).  Run: PYTHONDONTWRITEBYTECODE=1 python3 -B ctl_build.py
"""
import re

CLASSES = ("info", "care", "sabotage", "release", "loot", "cosmetic")
STD_VERBS = {  # verbs the framework provides to every kind that opts in (documented once in controls.md section 3)
    "free": "release", "override": "release", "ov_open": "sabotage", "ov_push": "sabotage",
}
WTYPES = ("section", "tabs", "slotmap", "gauge", "meter", "bars", "vitals", "spark", "wave", "curve", "flow", "map",
          "log", "readout", "list", "lamp", "seq", "lock", "dial", "toggle", "button", "phrases", "find", "tray",
          "face", "bones", "pins", "note", "cos", "presets", "strip", "series", "ring")
ITEMS_NEW = ("haem_flask", "clot_silk", "ichor_vial", "serum_vial", "bloom_flask", "hush_resin", "hive_band", "mimic_reel",
             "design_slate", "hand_spool", "drip_flask", "home_gel", "voice_reed")
ITEMS_OLD = ("lumen_cell", "thrall_crown", "chitin_plate", "neural_silk", "gem_*", "hollow_gel", "salt", "splint",
             "hive_sigil", "(stolen items)", "(her own items)", "(loom parts)")
EXPOSURE = ("draw_ml", "plasma_ml", "strain", "energy", "hoarse", "hush", "bone", "fever", "cold", "heat", "pain", "sed",
            "nausea", "head", "eye", "nerve", "hand", "pressure", "field", "fear", "thirst", "hunger", "paced", "held_s",
            "dose", "ache", "reading", "voice", "lancet", "grip", "spo2")


def K(key, name, **kw):
    d = dict(key=key, name=name, tabs=["held", "machine", "hive", "tamper", "looks"], widgets=[], params=[], verbs=[],
             seqs=[], locks=[], cos=[], presets=[], exposure=[], load="", logs=[], notes=[], overload=False,
             care_kind=False, fixture=False, override=None, layout="one", console="the anchor block", head=None)
    d.update(kw)
    return d


def W(tab, wid, wtype, label, src, note=""):
    return dict(tab=tab, w=wid, type=wtype, label=label, src=src, note=note)


def P(pid, label, unit, hive, lim, step, sdir, effect, scope="device", lo=None, hi=None):
    """A one-way dial: hive = the hive's setting (where it starts), lim = the floor (sdir -1) or the cap (sdir +1)."""
    return dict(p=pid, label=label, unit=unit, hive=hive, lim=lim, step=step, dir=sdir, effect=effect, scope=scope,
                lo=lo if lo is not None else (lim if sdir < 0 else hive), hi=hi if hi is not None else (hive if sdir < 0 else lim))


def V(verb, cls, on, label, when, why, does, alarm="-", hold=0, arg=None, item=None, cd=None, needs=None):
    return dict(v=verb, cls=cls, on=on, label=label, when=when, why=why, does=does, alarm=alarm, hold=hold, arg=arg,
                item=item, cd=cd, needs=needs)


def St(verb, done, gate="the step before is done", run=None):
    return dict(v=verb, done=done, gate=gate, run=run)


def S(sid, cls, on, label, steps, note=""):
    return dict(s=sid, cls=cls, on=on, label=label, steps=steps, note=note)


def L(lid, ltype, on, label, size, clue, ok, bad, verb, tries=3, lock_s=30):
    return dict(l=lid, type=ltype, on=on, label=label, size=size, clue=clue, ok=ok, bad=bad, verb=verb, tries=tries,
                lock_s=lock_s)


def C(key, ctype, label, default, extra=""):
    return dict(k=key, type=ctype, label=label, default=default, extra=extra)


# ---------------------------------------------------------------------------------------------- word scans (as the tests)
F1 = ("sex", "sexual", "naked", "nude", "nudity", "breast", "nipple", "genital", "erotic", "aroused", "arousal", "orgasm",
      "lust", "seduc", "undress", "strip her", "lewd", "fondl", "grope", "rape", "molest", "intercourse", "breed", "pregnan",
      "womb", "ovar", "fertil", "lingerie", "panties", "thong")
F2 = ["sexes", "sexually", "sexy", "undressed", "undressing", "unclothed", "breasts", "bosom", "nipples", "groin", "crotch",
      "genitals", "buttock", "buttocks", "thigh", "thighs", "arouse", "lustful", "seduce", "seduced", "seduction", "seductive",
      "flirt", "flirts", "flirted", "flirting", "kiss", "kisses", "kissed", "kissing", "caress", "fondle", "raped", "whore",
      "slut", "harlot", "brothel", "girl", "girls", "lass", "lasses", "maiden", "maidens"]
F3 = re.compile(r"\b(sex|sexual\w*|naked|nude|nudity|undress\w*|breasts?|nipples?|genital\w*|crotch|groin|erotic\w*|"
                r"arous\w*|lust\w*|seduc\w*|orgasm\w*|fondl\w*|grop\w*|caress\w*|kiss\w*|flirt\w*|lovers?|sensual\w*|"
                r"intimate\w*|virgin\w*|rape\w*|molest\w*|lingerie|bedroom)\b", re.I)
# the Lavage is entirely dry (decisions.md, amendments): none of these words in its strings
DRY = re.compile(r"\b(wet\w*|damp\w*|mist\w*|soak\w*|drip\w*|moist\w*|sheen|cling\w*|spray\w*|shower\w*|water)\b", re.I)


def strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from strings(v)
    elif isinstance(o, (list, tuple)):
        for v in o:
            yield from strings(v)


def scan(o):
    bad = []
    for s in strings(o):
        low = s.lower()
        for w in F1:
            if re.search(r"\b" + re.escape(w), low):
                bad.append(("F1", w, s[:80]))
        for w in F2:
            if re.search(r"\b" + re.escape(w) + r"\b", low):
                bad.append(("F2", w, s[:80]))
        m = F3.search(s)
        if m:
            bad.append(("F3", m.group(0), s[:80]))
    return bad


# ---------------------------------------------------------------------------------------------- the checker
def check(kinds):
    errs = []
    seen = set()
    for k in kinds:
        key = k["key"]
        if key in seen:
            errs.append("%s: duplicate kind" % key)
        seen.add(key)
        verbs = {v["v"]: v for v in k["verbs"]}
        if len(verbs) != len(k["verbs"]):
            errs.append("%s: duplicate verb" % key)
        for v in k["verbs"]:
            if v["cls"] not in CLASSES:
                errs.append("%s.%s: class %r" % (key, v["v"], v["cls"]))
            if v["on"] not in ("device", "slot", "row", "pair"):
                errs.append("%s.%s: on %r" % (key, v["v"], v["on"]))
            if v["cls"] == "loot" and not v["item"]:
                errs.append("%s.%s: loot without an item" % (key, v["v"]))
            if v["item"] and not v["item"].startswith("("):
                for it in re.split(r"[ ,/]+", v["item"]):
                    if it and it not in ITEMS_NEW and it not in ITEMS_OLD and not it.startswith("gem_") and not it.startswith("("):
                        errs.append("%s.%s: unknown item %r" % (key, v["v"], it))
            if len(v["label"]) > 44:
                errs.append("%s.%s: label too long (%d)" % (key, v["v"], len(v["label"])))
            if v["why"] and len(v["why"]) > 96:
                errs.append("%s.%s: why too long (%d)" % (key, v["v"], len(v["why"])))
            if v["hold"] and not (0 < v["hold"] <= 5):
                errs.append("%s.%s: hold %r" % (key, v["v"], v["hold"]))
        for p in k["params"]:
            lo, hi = p["lo"], p["hi"]
            if not (lo <= p["hive"] <= hi and lo <= p["lim"] <= hi) or p["dir"] not in (-1, 1):
                errs.append("%s.%s: bad dial %r" % (key, p["p"], p))
            if p["dir"] < 0 and p["lim"] >= p["hive"]:
                errs.append("%s.%s: a down dial's floor must lie under the hive's setting" % (key, p["p"]))
            if p["dir"] > 0 and p["lim"] <= p["hive"]:
                errs.append("%s.%s: an up dial's cap must lie over the hive's setting" % (key, p["p"]))
            steps = round((p["hi"] - p["lo"]) / p["step"], 6)
            if abs(steps - round(steps)) > 1e-6:
                errs.append("%s.%s: range not a whole number of steps" % (key, p["p"]))
        for s in k["seqs"]:
            if s["cls"] not in CLASSES:
                errs.append("%s seq %s: class" % (key, s["s"]))
            for st in s["steps"]:
                if st["v"] not in verbs and st["v"] not in STD_VERBS and not st["v"].startswith("("):
                    errs.append("%s seq %s: step verb %r not declared" % (key, s["s"], st["v"]))
        for lk in k["locks"]:
            if lk["verb"] not in verbs:
                errs.append("%s lock %s: verb %r not declared" % (key, lk["l"], lk["verb"]))
            if lk["type"] not in ("match", "order", "timing", "pins", "align"):
                errs.append("%s lock %s: type" % (key, lk["l"]))
        wids = [w["w"] for w in k["widgets"]]
        if len(set(wids)) != len(wids):
            errs.append("%s: duplicate widget ids %s" % (key, sorted(x for x in wids if wids.count(x) > 1)))
        for w in k["widgets"]:
            if w["type"] not in WTYPES:
                errs.append("%s.%s: widget type %r" % (key, w["w"], w["type"]))
            if w["tab"] not in k["tabs"] and w["tab"] != "head":
                errs.append("%s.%s: tab %r not in %s" % (key, w["w"], w["tab"], k["tabs"]))
        for e in k["exposure"]:
            if e not in EXPOSURE:
                errs.append("%s: exposure %r" % (key, e))
        if k["care_kind"] and k["overload"]:
            errs.append("%s: a care kind is never overloaded" % key)
        if k["fixture"] and any(v["cls"] == "release" for v in k["verbs"]):
            errs.append("%s: a fixture holds nobody: no release verb" % key)
        if not k["fixture"] and not any(v["cls"] == "release" for v in k["verbs"]) and not any(
                st["v"] == "free" for s in k["seqs"] for st in s["steps"]):
            errs.append("%s: a holding kind needs a way out" % key)
        if key == "lavage":
            for s in strings({x: k[x] for x in k if x != "notes"}):
                m = DRY.search(s)
                if m:
                    errs.append("lavage: a word that is not dry: %r in %r" % (m.group(0), s[:60]))
    return errs


# ---------------------------------------------------------------------------------------------- the renderer
def _fmt_num(x):
    if isinstance(x, float):
        s = ("%.3f" % x).rstrip("0").rstrip(".")
        return s
    return str(x)


def _esc(s):
    return str(s).replace("|", "/")


def render(k, num):
    out = []
    a = k.get("alien") or ""
    out.append("#### %s `%s` - %s%s" % (num, k["key"], k["name"], (" (%s)" % a) if a else ""))
    out.append("")
    facts = []
    if k["fixture"]:
        facts.append("**Holds** nobody (a fixture)")
    elif k["layout"] == "one":
        facts.append("**Holds** 1 (%s)" % k["pose"])
    else:
        facts.append("**Holds** %d (%s; slotmap `%s`)" % (k["slots"], k["pose"], k["layout"]))
    if k.get("where"):
        facts.append("**where** %s" % k["where"])
    facts.append("**panel opens from** %s" % k["console"])
    facts.append("**tabs** %s" % ", ".join("`%s`" % t for t in k["tabs"]))
    flags = []
    if k["care_kind"]:
        flags.append("a care kind (nothing here takes from the herd; never overloaded)")
    if k["overload"]:
        flags.append("overload allowed (needs it empty)")
    if k["override"]:
        flags.append("override: \"%s\"" % k["override"])
    if flags:
        facts.append("**framework verbs** " + "; ".join(flags))
    out.append("- " + "; ".join(facts) + ".")
    if k["head"]:
        h = k["head"]
        out.append("- **Header gauge** `%s` %s \"%s\" - %s%s." % (h["w"], h["type"], h["label"], h["src"], (" - " + h["note"]) if h["note"] else ""))
    if k["widgets"]:
        out.append("")
        out.append("| tab | id | type | label | shows (source) | notes |")
        out.append("|---|---|---|---|---|---|")
        for w in k["widgets"]:
            out.append("| %s | `%s` | %s | %s | %s | %s |" % (w["tab"], w["w"], w["type"], _esc(w["label"]), _esc(w["src"]), _esc(w["note"])))
    if k["params"]:
        out.append("")
        out.append("One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):")
        out.append("")
        out.append("| id | label | on | unit | hive's setting | %s | step | safe way | effect |" % "limit")
        out.append("|---|---|---|---|---|---|---|---|---|")
        for p in k["params"]:
            way = "down only (floor %s)" % _fmt_num(p["lim"]) if p["dir"] < 0 else "up only (cap %s)" % _fmt_num(p["lim"])
            out.append("| `%s` | %s | %s | %s | %s | %s | %s | %s | %s |" % (p["p"], _esc(p["label"]), p["scope"], p["unit"], _fmt_num(p["hive"]),
                                                                   _fmt_num(p["lim"]), _fmt_num(p["step"]), way, _esc(p["effect"])))
    if k["verbs"]:
        out.append("")
        out.append("| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |")
        out.append("|---|---|---|---|---|---|---|---|")
        for v in k["verbs"]:
            extra = []
            if v["arg"]:
                extra.append("arg: " + v["arg"])
            if v["item"]:
                extra.append("gives `%s`" % v["item"] if v["cls"] == "loot" else "item: " + v["item"])
            if v["needs"]:
                extra.append("needs: " + v["needs"])
            if v["cd"]:
                extra.append("cooldown " + v["cd"])
            does = v["does"] + ((" [" + "; ".join(extra) + "]") if extra else "")
            when = v["when"] + ((" (else: \"%s\")" % v["why"]) if v["why"] else "")
            out.append("| `%s` | %s | %s | %s | %s | %s | %s | %s |" % (v["v"], v["cls"], v["on"], _esc(v["label"]), _esc(when), _esc(does),
                                                                  _esc(v["alarm"]), _fmt_num(v["hold"]) if v["hold"] else "-"))
    if k["seqs"]:
        out.append("")
        for s in k["seqs"]:
            out.append("- Sequence `%s` (%s, per %s) \"%s\"%s:" % (s["s"], s["cls"], s["on"], s["label"],
                                                               (" - " + s["note"]) if s["note"] else ""))
            for i, st in enumerate(s["steps"], 1):
                bits = ["`%s`" % st["v"] if not st["v"].startswith("(") else "*%s*" % st["v"].strip("()"),
                        "done when %s" % st["done"]]
                if st["gate"] and st["gate"] not in ("the step before is done", "-"):
                    bits.append("interlock: %s" % st["gate"])
                if st["run"]:
                    bits.append("runs: %s" % st["run"])
                out.append("  %d. %s" % (i, "; ".join(bits)))
    if k["locks"]:
        out.append("")
        for lk in k["locks"]:
            out.append("- Lock `%s` (%s, per %s) \"%s\": %s; clue: %s; right: %s; wrong: %s; tries %d, then shut %d s; input verb `%s`."
                       % (lk["l"], lk["type"], lk["on"], lk["label"], lk["size"], lk["clue"], lk["ok"], lk["bad"], lk["tries"],
                          lk["lock_s"], lk["verb"]))
    if k["cos"]:
        out.append("")
        cs = []
        for c in k["cos"]:
            cs.append("`%s` %s \"%s\" (default %s%s)" % (c["k"], c["type"], c["label"], c["default"], (", " + c["extra"]) if c["extra"] else ""))
        out.append("- **Looks**: " + "; ".join(cs) + ".")
        if k["presets"]:
            out.append("- **Built-in presets**: " + "; ".join("\"%s\" %s" % (n, c) for n, c in k["presets"]) + ".")
    if k["exposure"]:
        out.append("- **Exposure** (`Kind.exposure` keys): %s. **Load on her** (the `toll` gauge, shared maths): %s." % (
            ", ".join("`%s`" % e for e in k["exposure"]), k["load"]))
    if k["logs"]:
        out.append("- **Log keys**: " + "; ".join("`%s` \"%s\"" % (a, b) for a, b in k["logs"]) + ".")
    for n in k["notes"]:
        out.append("- " + n)
    out.append("")
    return "\n".join(out)
