"""One kind's mind, voice and words, checked alone and in seconds (the suites themselves scan every kind; they have no option for
one).  Nothing is written into the tree.

    cd <your worktree> && PYTHONDONTWRITEBYTECODE=1 python3 -B <this file> --kind <key> [--tree <worktree>] [--draft <folder>]
        [--share]      how her modes share out over 60 random women (a minute each)
        [--read]       her words as a player meets them: persona, panel, replies, what she tells at home

--tree defaults to the worktree you stand in.  --draft: a folder with your files under the same relative paths (sentient/hollow/
kspec/<key>.py, dev_<key>.py, klines/<key>.py ...), laid over the tree without a copy.  The rules are imported from the suites that
own them (test_hollow_lines, test_hollow_words, test_hollow_minds2, test_hollow_captive_mind): never a copy that could drift."""
import argparse
import inspect
import io
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mount import mount                                             # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--kind", required=True)
ap.add_argument("--tree")
ap.add_argument("--draft")
ap.add_argument("--share", action="store_true")
ap.add_argument("--read", action="store_true")
A = ap.parse_args()
KEY = A.kind
TREE = os.path.abspath(A.tree or subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip())
FAILS, NOTES = [], []


def check(ok, what, bad=()):
    print(("ok   " if ok else "FAIL ") + what + ("" if ok or not bad else "\n       " + "\n       ".join(str(x) for x in list(bad)[:12])))
    if not ok:
        FAILS.append(what)
    return ok


def note(ok, what, bad=()):
    """Not a rule of a suite: a trap that costs an hour.  Printed, never counted as a failure."""
    if not ok:
        print("note " + what + "\n       " + "\n       ".join(str(x) for x in list(bad)[:12]) if bad else "note " + what)
        NOTES.append(what)


# ==================================================================== 1. the loaders take it
err = io.StringIO()
try:
    with redirect_stderr(err):
        M = mount(KEY, TREE, A.draft)
except Exception as e:                                              # (what would stop the whole game at import: said in one line)
    import traceback
    at = [f for f in traceback.extract_tb(e.__traceback__) if KEY in os.path.basename(f.filename)]
    print("FAIL refused at import: %s: %s%s" % (type(e).__name__, e, "\n       at %s:%d  %s" % (at[-1].filename, at[-1].lineno, at[-1].line) if at else ""))
    sys.exit("\n%s: refused at import; nothing else was looked at" % KEY)
KS, CL, CM, D, PT, SOC, KL = (M[k] for k in ("kindspec", "captive_lines", "captive_mind", "devices", "panel_text", "social", "klines"))
told = [x for x in err.getvalue().strip().split("\n") if x.strip()]
note(not [x for x in told if x.startswith("[hollow]")], "said at import (not the mind's; section 02 has the panel's rules)", [x for x in told if x.startswith("[hollow]")])
check(CM._cl() and not [x for x in told if not x.startswith("[hollow]")], "the row and the text module load without an error", told[-3:])
row = KS.SPECS[KEY]
mind = row["mind"]
import test_hollow_words as TW                                      # noqa: E402


def panel_and_words():
    """The panel's texts, and the words suite on this kind's files alone: a fixture that holds nobody has these too."""
    for tab, name in ((PT.DONE, "DONE"), (PT.LOG, "LOG")):
        mine = {k: v for k, v in tab.items() if k[0] == KEY}
        bad = ["%s: %d characters" % (k, len(v)) for k, v in mine.items() if len(v) > PT.TEXT_MAX]
        check(not bad, "%s: %d texts of at most %d characters" % (name, len(mine), PT.TEXT_MAX), bad)
    rels = ["sentient/hollow/kspec/%s.py", "sentient/hollow/dev_%s.py", "sentient/hollow/klines/%s.py", "web/js/hollow/kind_%s.js", "web/js/hollow/pose_%s.js", "docs/hollow-kinds/%s.md"]
    tmp = tempfile.mkdtemp(prefix="words_%s_" % KEY)
    try:
        n = []
        for r in rels:
            r = r % KEY
            for base in (A.draft, TREE):
                if base and os.path.exists(os.path.join(base, r)):
                    os.makedirs(os.path.dirname(os.path.join(tmp, r)), exist_ok=True)
                    shutil.copyfile(os.path.join(base, r), os.path.join(tmp, r))
                    n.append(r)
                    break
        fails, allowed, _, _ = TW.judge(tmp, TW.Allow(os.path.join(TREE, TW.ALLOW_FILE)))
        check(not fails, "the words suite over %d files of the kind (%d hits let through by the allow list)" % (len(n), len(allowed)),
              ["%s:%d [%s] %r: %s" % (f[1], f[2], f[3], f[4], TW.excerpt(f[5], f[4])) for f in fails])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


V1 = bool(mind and mind["branch"] == "v1")
if not mind and row["holds"]:
    sys.exit("%s has no mind in its row yet: a stub" % KEY)
if not mind:                                                        # a fixture: its panel's texts and its files' words, no more
    panel_and_words()
    print("\n%s: holds nobody, so no mind: %d failure(s), %d note(s)" % (KEY, len(FAILS), len(NOTES)))
    sys.exit(1 if FAILS else 0)
LK = mind["line_kind"] or CM.LINE_KIND.get(KEY, KEY)
MODES = tuple(mind["modes"])
EVM = tuple(m for m in dict.fromkeys(e[0] for e in mind["events"].values() if e[0]) if m not in MODES)
own = lambda table: {k: v for k, v in table.items() if k.startswith(LK + ".") or k == "sight." + KEY}         # noqa: E731
LINES, THOUGHTS = own(CL.LINES), own(CL.THOUGHTS)

# ==================================================================== 2. the row
import test_hollow_captive_mind as TC                               # noqa: E402  (FORBIDDEN, RULE_TEXT)
import test_hollow_lines as TL                                      # noqa: E402
import test_hollow_minds2 as TM                                     # noqa: E402
import test_hollow_registry as TR                                   # noqa: E402
from sentient.life.mind import EMOTIONS                             # noqa: E402

GAZES = {None, "alien", "human", "dart", "down", "up", "fellow", "player"}          # captive_mind._gaze
SHOUTS = {None, "call", "help"}                                                     # captive_mind._say -> NPCManager.shout's kinds
FRAME_AH = {"dev", "kind", "slot", "by", "hive", "t", "last", "how", "at", "yaw", "m", "end_t", "ease", "ease_t", "fl", "phrase_ev", "tap_ev"}
check(2 <= len(MODES) and all(CM._hm(KEY, m) in KS.DOC_MODES for m in MODES + EVM), "every mode shows a documented hold.m: " + ", ".join(
    m if CM._hm(KEY, m) == m else "%s [%s]" % (m, CM._hm(KEY, m)) for m in MODES + EVM))
known = set(CM.SPEC) | set(KS.DOC_MODES) | set(mind["hm"])
check(not [m for m in MODES + EVM if m not in known], "every mode has signs: a name of captive_mind.SPEC, or a hold.m in mind.hm",
      ["%s: it would show 'endure'" % m for m in MODES + EVM if m not in known])
bad = [(m, r[5]) for m in MODES + EVM for r in [CM._spec(KEY, m)] if r[4] not in GAZES] + \
      [(m, r[4]) for m in MODES + EVM for r in [CM._spec(KEY, m)] if r[5] not in SHOUTS] if len(CM._spec(KEY, MODES[0])) == 6 else \
      [(m, CM._spec(KEY, m)[5:]) for m in MODES + EVM if CM._spec(KEY, m)[5] not in GAZES or CM._spec(KEY, m)[6] not in SHOUTS]
check(not bad, "every gaze is one of %s, every shout one of %s" % (sorted(x for x in GAZES if x), sorted(x for x in SHOUTS if x)), bad)
bad = ["%s: %s" % (w, f[0]) for w, e in mind["events"].items() for f in e[3] if f[0] not in EMOTIONS]
check(not bad, "every feeling of an event is one the mind has (life/mind.py EMOTIONS)", bad)
bad = ["%s: mode %s for %g s" % (w, e[0], e[1]) for w, e in mind["events"].items() if e[0] and e[1] <= 0]
check(not bad, "every event that forces a mode holds it for some seconds", bad)
bad = ["%s: %r" % (w, e[4][0]) for w, e in mind["events"].items() if e[4] and re.search(r"%(?!\((?:noun|town|kin)\)s)", e[4][0])]
check(not bad, "no bare % in an event's memory (it is a %-format: %(noun)s, %(town)s, %(kin)s only)", bad)
gap = lambda m: CM._spec(KEY, m)[4 if len(CM._spec(KEY, m)) == 7 else 3]            # noqa: E731
need = ["%s.%s" % (LK, m) for m in MODES if gap(m)] + [LK + ".enter"] + ([] if V1 else ["sight." + KEY] if row["amb"]["sight"] else []) + \
       [e[2] % LK if "%s" in e[2] else e[2] for e in mind["events"].values() if e[2]]
check(not [k for k in need if k not in CL.LINES], "a line for entering, for every mode with a line gap, for every event that names one%s" % (
    "" if V1 or not row["amb"]["sight"] else ", for the sight of it"), ["missing: " + k for k in need if k not in CL.LINES])
named = ["%s.%s" % (LK, x) for x in mind["lines"]]
check(set(named) == {k for k in LINES if not k.startswith("sight.")} or V1, "mind.lines names every line key, and no other (the lines suite asks for what it names)",
      ["only in the row: %s" % sorted(set(named) - set(LINES)), "only in klines: %s" % sorted({k for k in LINES if not k.startswith("sight.")} - set(named))])
words = {m: CM.WORDS.get((KEY, m)) for m in MODES + EVM}
# without words of its own a mode falls to captive_mind.PLAIN_WORDS: right for some, another machine's for others
STRANGE = ("work", "walk", "hum", "break", "shield", "relive", "watch_gems", "silence", "speak", "calm", "claustro", "haze", "doze", "dream", "far", "enter")
none_ = [m for m in words if not words[m]]
check(V1 or not [m for m in none_ if m not in CM.PLAIN_WORDS or m in STRANGE], "words of its own for every mode whose plain words are missing or another machine's",
      ["%s: she is '%s'" % (m, CM.PLAIN_WORDS.get(m, m)) for m in none_ if m not in CM.PLAIN_WORDS or m in STRANGE])
note(V1 or not [m for m in none_ if m in CM.PLAIN_WORDS and m not in STRANGE], "modes with the plain words only: a line of this machine's own reads better",
     ["%s: she is '%s'" % (m, CM.PLAIN_WORDS[m]) for m in none_ if m in CM.PLAIN_WORDS and m not in STRANGE])
MAGIC = {"wake": "hope +0.20", "gem": "hope -0.02", "pulse": "hope -0.04, and ah['resist'] = 0", "band": "hope -0.05, hatred of her captor", "taken_home": "hope -0.08, hatred of the hive",
         "taken_kin": "hope -0.08, hatred of the hive", "taken_face": "hope -0.08, hatred of the hive", "taken_map": "hope -0.08, hatred of the hive"}
note(V1 or not set(mind["events"]) & set(MAGIC), "event words whose NAME does something besides the row (captive_mind.py:1530-1549): take another word unless you want it",
     ["%s: %s" % (w, MAGIC[w]) for w in mind["events"] if w in MAGIC])
if mind["scores"] or mind["body_text"]:
    k = D.KINDS.get(KEY)
    check(k is not None and all(callable(getattr(k, h, None)) for h in (mind["scores"], mind["body_text"]) if h), "the Kind has the hooks the row names (%s)" % (
        ", ".join(h for h in (mind["scores"], mind["body_text"]) if h)))
flags = sorted(set(mind["will"].values()))
check(not set(flags) & FRAME_AH, "no will flag takes a name of the framework's in her hold record", sorted(set(flags) & FRAME_AH))
note(not set(flags) & set(EMOTIONS), "a will flag named like a feeling: in the kinds' runner her.set / her.pin(<name>=...) is the FLAG and feel_<name>= the feeling; a new flag gets a name of its own",
     sorted(set(flags) & set(EMOTIONS)))
check(V1 or set(mind["bg"]) == set(flags), "a background constant for every will flag (mind.bg)", sorted(set(flags) - set(mind["bg"])))
fac = r"x\s*\(\s*1\s*-\s*(?:(\d*\.?\d+)\s*\*?\s*)?%s\s*\)"                # (the kinds' runner's own: tests/test_hollow_kind.py FACTOR)
odd = [f for f in flags if not re.search(fac % re.escape(f), mind["reads"].get(f, ""))]
check(V1 or not [f for f in flags if not mind["reads"].get(f)], "mind.reads says of every will flag what it does", [f for f in flags if not mind["reads"].get(f)])
note(V1 or not odd, "mind.reads without a factor 'x (1 - 0.35 flag)': the kinds' runner (U-W) then asks only that something changes; measure it in your own checks(ctx)", ["%s: %r" % (f, mind["reads"].get(f)) for f in odd])
src = inspect.getsource(M["dev"]) if M["dev"] else ""
bad = [f for f in flags if not re.search(r"""(?:will|get)\([^\n]{0,90}?["']%s["']""" % re.escape(f), src)]
(note if V1 else check)(not src or not bad, "the device module reads every will flag in her hold (kindspec.will(ah, \"<flag>\", bg))", bad)
calls = {f: len(re.findall(r'will\(ah,\s*"%s"' % f, src)) for f in flags}
note(all(n <= 1 for n in calls.values()), "one call site a flag is the rule (economy_minds 7.4): read it once, pass the number on", ["%s: %d" % kv for kv in calls.items() if kv[1] > 1])
# R-5 and the registry suite's rule for a live kind (66dabc8 on): mind.readers names, for every will flag, the function that reads it
check(V1 or not src or set(flags) <= set(mind["readers"]), "mind.readers names the function that reads each will flag (test_hollow_registry.py asks it of a live kind)",
      ["%s: \"readers\": {\"%s\": \"<Class>.tick\"}" % (f, f) for f in flags if f not in mind["readers"]])
reads_flag, bad = getattr(TR, "_reads_flag", None), []
for f, fn in mind["readers"].items() if src and reads_flag else ():
    try:
        got = reads_flag(KEY, f, fn)
    except Exception as e:
        got = None
        fn = "%s (%s: %s)" % (fn, type(e).__name__, e)
    if not got:
        bad.append("%s: %s" % (f, fn))
check(not bad, "each reader's own source holds the literal will(ah, \"<flag>\" or ah.get(\"<flag>\" (R-5; not her.ah, not a constant for the name, not a helper it calls)", bad)
note(reads_flag is not None, "this tree's test_hollow_registry.py is older than 66dabc8 (R-5 accepts only ah.get(\"<flag>\" there): merge factory-next")
note(V1 or not [m for m in MODES if CM._hm(KEY, m) == "defiant" and CM._cls(KEY, m) != "resisting"], "a [defiant] mode that is not in mind.class as 'resisting' neither spreads nor tires her",
     [m for m in MODES if CM._hm(KEY, m) == "defiant" and CM._cls(KEY, m) != "resisting"])
note("talk" not in MODES or V1, "an own mode called 'talk' is chosen anew every second unless the player talks to her (captive_mind.py:1795): call it 'whisper'")
note(V1 or not [m for m in mind["will"] if CM._cls(KEY, m) != "resisting"], "a will mode that is not 'resisting' (name it in mind.class): no neighbour takes it up, it tires nobody",
     [m for m in mind["will"] if CM._cls(KEY, m) != "resisting"])
s_ = row["social"] or {}
note(V1 or not (s_.get("adjacent") is None and s_.get("range")), "social.range without social.adjacent: she has no neighbours (social.range_of gives 0)")
note(V1 or not (s_.get("adjacent") == "row" and row["slots"] > 1), "adjacent 'row' pairs the women of DIFFERENT devices only, out of the world: one device's own seats are a string, ring or tier")
note(row["noun"].startswith("the ") and row["noun"] == row["noun"].lower(), "the noun is read after 'in' and in 'what <noun> does to the women held in it': 'the <singular, lower case>'", [row["noun"]])

# ==================================================================== 3. the lines suite's rules, on this kind's keys
bad = ["%s: %r" % (k, type(v).__name__) for k, v in LINES.items() if not isinstance(v, list)] + \
      ["%s: %r" % (k, p) for k, v in LINES.items() if isinstance(v, list) for p in v
       if not (isinstance(p, tuple) and len(p) == 2 and all(isinstance(x, str) and x.strip() for x in p))]
check(not bad, "%d line keys: lists of (plain, strong) tuples" % len(LINES), bad)
short = ["%s: %d" % (k, len(v)) for k, v in LINES.items() if len(v) < 4] + ["%s: %d thoughts" % (k, len(THOUGHTS.get(k) or ())) for k in named if k in LINES and len(THOUGHTS.get(k) or ()) < 3] + \
        ["%s: %d thoughts" % (k, len(v)) for k, v in THOUGHTS.items() if k not in named and len(v) < 3]
check(not short, "4 pairs a key; 3 thoughts for every key mind.lines names (sight.%s may do without)" % KEY, short)
dup = []
for k, v in LINES.items():
    seen = {}
    for i, p in enumerate(v):
        for x in set(p):
            if seen.setdefault(x, i) != i:
                dup.append("%s: %r" % (k, x))
dup += ["%s: a thought twice" % k for k, v in THOUGHTS.items() if len(set(v)) != len(v)]
check(not dup, "nothing repeats within its key", dup)
said = [(k, x) for k, v in LINES.items() for p in v for x in p] + [(k, x) for k, v in THOUGHTS.items() for x in v]
long_ = ["%s (%d): %r" % (k, len(x), x) for k, x in said if len(x) > CL.LONGEST]
check(not long_, "%d texts of at most %d characters" % (len(said), CL.LONGEST), long_)
sees = [(k, x) for k, x in said if k.startswith("sight.")] + [("WORDS." + m, w) for m, w in words.items() if w] + [("PAINS", CM.PAINS.get(mind["pains"], ""))]
rules = [("word of the sexual vocabulary", lambda x: set(TL.WORD.findall(x.lower())) & set(TL.SEXUAL)), ("girls, lasses, maidens", lambda x: set(TL.WORD.findall(x.lower())) & set(TL.NOT_GIRLS)),
         ("modern slang", lambda x: set(TL.WORD.findall(x.lower())) & set(TL.MODERN)), ("*actions*", lambda x: "*" in x), ("childbirth", TL.BIRTH.search),
         ("'strip'", TL.STRIP.search), ("brand, scar or mark on her", TL.NO_MARK.search), ("word of test_hollow_captive_mind's list", TC.FORBIDDEN.search),
         ("a name other than %s" % ", ".join("{%s}" % x for x in TL.KNOWN), lambda x: [f for f in TL.fields(x) if f not in TL.KNOWN])]
for what, f in rules:
    hit = ["%s: %r" % (k, x) for k, x in said if f(x)]
    check(not hit, "in her lines and thoughts: no %s" % what if not what.startswith("a name") else "in her lines and thoughts: no {name} but %s" % ", ".join(TL.KNOWN), hit)
for what, rx in (("sexual or reproductive word", TM.SEXUAL), ("girl", TM.GIRLS), ("strip", TM.STRIP), ("wet, damp, clinging", TM.WET), ("daughter, son, child, mother", TM.GENERATION)):
    hit = ["%s: %r" % (k, x) for k, x in sees if rx.search(x)]
    check(not hit, "M7, over sight.%s, WORDS and PAINS: no %s" % (KEY, what), hit)
bad = ["%s: %r" % (m, w) for m, w in words.items() if w and (re.search(r"\b(she|herself|hers|him|his)\b", w) or w != w[:1].lower() + w[1:] or w.endswith("."))]
note(V1 or not bad, "WORDS read after 'she is', 'you are' and \"I'm\": lower case, no full stop, 'her' only as a possessive (never she, herself, hers)", bad)
dull = [k for k, v in LINES.items() if sum(p[0] == p[1] for p in v) > len(v) // 2]
note(not dull, "more than half of these keys' strong lines are their plain ones", dull)

# ==================================================================== 4. the persona, the panel's texts
per = CM.P_DEVICE.get(mind["persona"] or "")
if check(bool(per), "PERSONA is there (the language model is told where she is)"):
    check(len(per) <= 1200 and "\n" not in per and per.startswith("You "), "PERSONA: one paragraph, 'You ...', %d of 1200 characters" % len(per))
    hit = [m.group(0) for rx in (TC.FORBIDDEN, TM.SEXUAL, TM.STRIP, TM.BIRTH, TM.GENERATION) for m in rx.finditer(per)] + [r for r in TC.RULE_TEXT if r in per]
    check(not hit, "PERSONA: no word of the lists, no rating rule", hit)
mod = sys.modules.get("sentient.hollow.klines." + KEY)
if not V1 and mod is not None:
    check(all(getattr(mod, t, None) for t in ("PAINS", "WORDS")), "PAINS and WORDS are written (the registry suite asks both of a live kind, with the persona)",
          [t for t in ("PAINS", "WORDS") if not getattr(mod, t, None)])
    note(row["live"], "the row says live: False: the registry suite wants a stub EMPTY (no mind, verbs or words), so `live: True` comes in the same commit as these")
panel_and_words()


# ==================================================================== 6. how it plays (asked for)
def stall(seed, **tags):
    import hollowstand as HS
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=(KEY,))
    dev = HS.device(H, hive, KEY)
    n = HS.woman(H, "w0", seed=seed, age=20.0 + seed % 40)
    n.d["town"] = "t1"
    n.tags.update(tags)
    H.s.npcs.active[n.id] = n
    H.s.player.pos = [dev["a"][0] + 4.0, dev["a"][1], dev["a"][2] - 3.0]
    why = H.devices.put(n, dev["id"], 0, by="a1")
    if why:
        raise SystemExit("Devices.put refuses her: %s" % why)
    return H, hive, dev, n


def run(H, n, secs):
    out = {}
    for _ in range(int(secs * 10)):
        H.s.clock.t += 0.1
        H.s.tick_n += 1
        if n.d.get("ahold"):
            H.devices.update_held(n, 0.1, 0.002, H.now())
            m = n.ahold_rt.get("cm")
            out[m] = out.get(m, 0) + 1
    return out


if A.share:
    tot, rng = {}, random.Random(5)
    random.seed(5)
    for i in range(60):
        H, hive, dev, n = stall(i)
        for e, top in (("fear", 0.9), ("anger", 0.8), ("sadness", 0.7), ("anxiety", 0.7)):
            n.mind.emotions[e] = rng.random() * top
        n.stats.update(courage=rng.random(), willpower=rng.random(), self_control=rng.random())
        n.tags.update({t: max(0.0, rng.random() * 1.6 - 0.6) for t in ("calm", "disciplined", "proud", "outgoing", "kind", "intellectual", "anxious", "cheerful", "shy")})
        n.d["med"].update(strain=rng.random() * 0.7, hush=max(0.0, rng.random() - 0.6), plasma=rng.random() * 0.5)
        CM._cm(n)["hope"] = rng.random()
        for m, v in run(H, n, 60).items():
            tot[m] = tot.get(m, 0) + v
    s = sum(tot.values())
    print("\n---- a minute each of 60 random women alone in it: " + ", ".join("%s %.0f%%" % (m, 100.0 * v / s) for m, v in sorted(tot.items(), key=lambda kv: -kv[1])))
    note(max(tot.values()) < 0.6 * s, "one mode takes more than 60 % of the time: lower its score or raise the others'")
    note(not [m for m in MODES if m not in tot], "never chosen here (a mode that needs a neighbour or a rare state is fine)", [m for m in MODES if m not in tot])
if A.read:
    H, hive, dev, n = stall(3)
    run(H, n, 3)
    ctx = type("C", (), {"s": H.s, "now": lambda self: H.now(), "name_of": H.s.npcs.name_of, "active": H.s.npcs.active, "index": H.s.npcs.index,
                         "town_name": lambda self, x: "Millbrook"})()
    print("\n---- PERSONA CLAUSE\n" + CM.persona_clause(n, ctx).strip())
    print("---- THE PANEL")
    for m in MODES + EVM:
        w = CM.mode_words(n, m)
        print("  %-10s she is %s / you are %s / \"I'm %s\"" % (m, w, CM._words_as(w, "your"), CM._words_as(w, "my")))
    print("---- WHAT SHE CARRIES HOME")
    for m in n.mind.memories:
        if "hollow" in (m.get("tags") or ()):
            print("  %+.2f %.2f  %s" % (m["v"] if "v" in m else m.get("valence", 0), m.get("imp", m.get("importance", 0)), m["text"]))
    for w, e in mind["events"].items():
        if e[4]:
            print("  %+.2f %.2f  %s" % (e[4][1], e[4][2], e[4][0] % {"noun": row["noun"], "town": "Millbrook", "kin": "Mira"}))
print("\n%s: %d failure(s), %d note(s)" % (KEY, len(FAILS), len(NOTES)))
sys.exit(1 if FAILS else 0)
