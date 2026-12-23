"""The Hollow's words (sentient/hollow/captive_lines.py, sentient/hollow/alien_lines.py, docs/hollow.md).

    python tests/test_hollow_lines.py            (a second; no world is made)

  * the tables: every key the captive mind, the alien mind and the town watch ask for is there - the abduction, the tow
    tether's moods, the Sorting Maw, every device and mode ("frame.dizzy", "cage.rain": the device keys built from the
    KindSpec dump, every MindSpec's lines under its line prefix, and asking for every key the v1 table did), the factory
    heard (amb.*) and the held women's whispers and plans (soc.*, plan.*), the people about a captive and
    her talk with the player, the Masks, the choir-speech, the witnesses, the families of the missing, the rumours by
    how much a town knows - with at least four lines each (a split key: four per category), and every inner thought
    (every device and mode, taken, hive, hope, despair, the ambient and social keys, the player's phrases and taps
    heard; every caste and a Mask's cover) with at least three (a caste: six);
  * every line is a (plain, strong) pair of non-empty strings, every thought a non-empty string, and no line repeats
    within its key; the lines use only the known names ({name}, {rel}, {full}, {first}, {town}, {captor}, {kin},
    {device}, {job}) and every one of them formats, with every name and with none, leaving no brace behind;
  * the content rules: no line or thought holds a word of the sexual vocabulary below, no captive is called a girl, no
    modern slang, no *actions*, nothing too long for a speech bubble; no childbirth in any of its phrasings (BIRTH: the
    phrases a word list misses - never "bore" or "labour" alone), no captive speaks or thinks of offspring (decisions.md,
    Dec 19 - her own mother and father she may call for), no form of "strip" in anything said or thought;
  * the v1 kinds as the boundaries left them (audit A1, A2, A3, A6, D4): the Sorting Maw searches her pockets and bands her
    wrist - no feelers, fingers, tickling, "get them off", nothing burned, branded or marked; the Echo Cistern seats her
    with a plate at her jaw - no kneeling, no probe, nothing at the throat; the Memory Loom's filaments rest on her hair -
    no needles, no nosebleed, no blood; the Lithic Cocoon stands behind her and has her by its cold bands - no shell round
    her, nothing she is inside, shut or buried in, no hole for her face, and what she says of it is the grip, the creak,
    the spine behind her head, the stones; no captive speaks of a brand, a scar or the hive's mark on her;
  * pick() and think(): for every key and category, with Strong language on and off, with every name and with none,
    for a person and for nobody - a line, never an exception; off, only the plain variants; on, mostly the strong ones;
    the speaker's temper chooses the category of a split key; a missing or empty name reads as a plain word (a searcher
    calls out "love", not "her"), the speaker's own names come from the person; an unknown key is "..."; the same seed
    picks the same line.
"""
import os
import random
import re
import string
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from sentient.hollow import captive_lines as CL      # noqa: E402  (after the path is set)
from sentient.hollow import alien_lines as AL        # noqa: E402
from sentient.hollow import CASTES                   # noqa: E402

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)


# ---------------------------------------------------------------- what the other parts of the Hollow ask for
# the v1 table as it was written by hand: the table built from the dump (below) must ask for every key of it
V1_DEVICE_MODES = {
    "berth": ["enter", "struggle", "panic", "muffled", "plead", "endure", "watch", "dream", "despair", "wake"],
    "frame": ["enter", "struggle", "endure", "count", "plead", "call", "watch_gems", "dizzy", "faint", "cold", "despair", "gem",
              "tingle"],
    "cocoon": ["enter", "claustro", "endure", "muffled", "plead", "listen", "numb", "despair", "crack"],
    "loom": ["enter", "work", "resist", "weep", "whisper", "slump", "pulse"],
    "memory": ["enter", "shield", "panic", "plead", "relive", "drift", "despair", "taken_home", "taken_kin", "taken_map"],
    "cradle": ["enter", "drift", "haze", "calm", "wake_panic", "despair"],
    "organ": ["enter", "hum", "break", "weep", "breathless", "despair"],
    "wheel": ["enter", "walk", "resist", "stumble", "despair", "collapse"],
    "echo": ["enter", "speak", "silence", "rage", "despair"],
    "cage": ["enter", "call", "plead", "despair", "gel_refuse", "gel_eat", "comfort", "pace", "rain", "night"],
}


def device_modes():
    """Every kind's line keys from the KindSpec dump (kindspec.dump(), what tools/dump_kindspec.py writes): each MindSpec's
    lines under its line prefix (the dynamo's walkers are "wheel."; economy_minds.md 7.7) - so a factory kind's lines are
    asked for as soon as its row names them - and the pens' ("cage": no kind)."""
    from sentient.hollow import kindspec as KS
    out = {}
    for key, row in KS.dump().items():
        m = row.get("mind") or {}
        if m.get("lines"):
            out[m.get("line_kind") or key] = list(m["lines"])
    out["cage"] = list(V1_DEVICE_MODES["cage"])
    return out


DEVICE_MODES = device_modes()
DEVICE_KEYS = ["%s.%s" % (k, m) for k, ms in DEVICE_MODES.items() for m in ms]
# the factory heard (ambient.py) and the held women's social life (social.py): WP-24's own keys
AMB_KEYS = ["amb.heart_stop", "amb.dark", "amb.light", "amb.strike", "amb.scream", "amb.bells", "amb.haze", "amb.shift"]
SOC_KEYS = ["soc.door", "soc.route", "soc.help", "soc.kin", "soc.strike", "soc.count", "plan.form", "plan.go", "plan.push"]
CAPTIVE_KEYS = (["taken_grab", "taken_stun_wake", "taken_beam", "taken_lure_turn", "ufo_inside", "first_alien", "hive_arrive",
                 "items_gone",
                 "tether_comply", "tether_plead", "tether_resist", "tether_panic", "tether_fight", "tether_limp_wake",
                 "maw_search", "maw_band", "maw_through"]
                + DEVICE_KEYS
                + ["alien_near", "alien_leaves", "kin_seen", "fellow_seen", "townsfolk_seen", "rescuer_seen", "rescuer_plea", "transfer",
                   "freed_flee", "freed_relief", "freed_rage", "freed_shaken", "rescued_thanks", "home_longing", "despair_general",
                   "greet", "reply_name", "reply_where", "reply_who", "reply_how_long", "reply_help", "reply_alien", "reply_default",
                   "reply_insult"]
                + AMB_KEYS + SOC_KEYS)
CAPTIVE_SPLIT = {"alien_near": CL.CATEGORIES + ("despair",), "alien_leaves": CL.CATEGORIES + ("despair",),
                 "greet": CL.CATEGORIES + ("despair",)}
CAPTIVE_THOUGHTS = DEVICE_KEYS + ["taken", "hive", "hope", "despair"] + AMB_KEYS + SOC_KEYS + ["plan.wait"]
# the player's fixed words and taps heard (panel_text.PHRASES, TAPS; integration G-11): a thought each
try:
    from sentient.hollow import panel_text as _PT              # noqa: E402
    CAPTIVE_THOUGHTS += ["phrase.%s" % k for k in _PT.PHRASES] + ["tap.%s" % k for k in _PT.TAPS]
except ImportError:                                            # (a tree before panel v2)
    pass
ALIEN_KEYS = ["mask_greet", "mask_small_talk", "mask_where", "mask_name", "mask_job", "mask_lure_injured", "mask_lure_curious",
              "mask_lure_kin", "mask_lure_voice", "mask_lure_trade", "mask_accept", "mask_refused", "mask_insist", "mask_slip",
              "mask_reveal",
              "choir_acquire", "choir_strip", "choir_store", "choir_soothe", "choir_assign", "choir_study", "choir_threat",
              "choir_screech", "choir_pain", "choir_death", "choir_cantor",
              "w_alien_terror", "w_ufo", "w_beam", "w_abduction", "w_suspicion", "w_warn", "w_report_alien", "w_mask_shed",
              "guard_alien", "kin_missing", "kin_search_call", "kin_grief", "kin_reunion", "rumour", "curfew"]
ALIEN_SPLIT = {"rumour": ("unknown", "rumour", "known")}
CASTE_KEYS = ["cantor", "mask", "pilot", "seeker", "reaper", "keeper", "wright", "sentinel", "drone"]

KNOWN = ("name", "rel", "full", "first", "town", "captor", "kin", "device", "job")
ALL_NAMES = {"name": "Tobin", "rel": "Mother", "full": "Ada Vell", "first": "Ada", "town": "Millbrook", "captor": "Vess-Arath",
             "kin": "Mira", "device": "Harvest Frame", "job": "cooper"}

# the content rules (docs/hollow.md, Hard rules): none of this vocabulary anywhere in the Hollow's words
SEXUAL = ["sex", "sexes", "sexual", "sexually", "sexy", "naked", "nude", "nudity", "undress", "undressed", "undressing", "unclothed",
          "breast", "breasts", "bosom", "nipple", "nipples", "groin", "crotch", "genital", "genitals", "buttock", "buttocks",
          "thigh", "thighs", "erotic", "arouse", "aroused", "arousal", "lust", "lustful", "seduce", "seduced", "seduction",
          "seductive", "flirt", "flirts", "flirted", "flirting", "kiss", "kisses", "kissed", "kissing", "caress", "fondle",
          "grope", "molest", "rape", "raped", "orgasm", "whore", "slut", "harlot", "brothel", "lingerie", "fuck", "fucking"]
NOT_GIRLS = ["girl", "girls", "lass", "lasses", "maiden", "maidens"]          # the Hollow's captives are grown women
MODERN = ["okay", "ok", "guys", "yeah", "yep", "awesome", "gonna", "wanna", "kinda", "dude", "cool"]
WORD = re.compile(r"[a-z]+")
LONGEST = 110                                                                # a speech bubble's worth (a reply, a lure, a rumour)
# childbirth in its phrasings (audit A6): what no single word catches - phrases only ("bore" or "labour" alone would give
# false hits: a bored guard, the Labor Loom)
BIRTH = re.compile(r"child\s*birth|gave birth|giving birth|birthing|\bbore (?:a |her |my |his |their |your )?"
                   r"(?:child|children|babe|baby|son|daughter)s?\b|\b(?:child|children|babe|baby|son|daughter)s? "
                   r"(?:she|i|you|we|they) bore\b|midwi|\bwith child\b|childbed", re.I)
STRIP = re.compile(r"\bstrip\w*", re.I)                                     # (audit A2: never in anything said or thought)
# offspring in any word (decisions.md, Dec 19: nothing of the Hollow refers to pregnancy, birth or offspring); a captive's own
# mother, father, sisters and grandmother are hers to name
OFFSPRING = re.compile(r"\b(?:(?:little|young|wee|small) ones?|(?:grand|god|step)?(?:child|children|sons?|daughters?)|childhood|babes?|"
                       r"bab(?:y|ies)|bairns?|infants?|toddlers?|kids?|offspring|orphans?|newborns?|pregnan\w*|unborn|motherhood)\b", re.I)
# the v1 kinds' own words as the boundaries left them (audit A1, A2, D4; decisions.md): key prefix -> what never comes back
V1_FIXES = {
    "the Sorting Maw (a search, a band)": (("maw_",), re.compile(r"\b(?:feelers?|fingers?|tickl\w*|burn\w*|brand\w*|scar\w*|"
                                                                r"mark(?:s|ed|ing)?|grab\w*)\b|get them off", re.I)),
    "the Echo Cistern (seated, a plate at the jaw)": (("echo.",), re.compile(r"\b(?:kneel\w*|knees?|probe\w*|throat\w*)\b|"
                                                                            r"mouth open", re.I)),
    "the Memory Loom (filaments on her hair)": (("memory.",), re.compile(r"\b(?:needles?|nose\w*|bleed\w*|bled|blood)\b", re.I)),
    "the Lithic Cocoon (in the open before its back-shell, held by bands)": (("cocoon.",), re.compile(
        r"\b(?:inside|in here|in there|in it|out of (?:it|here|there)|let me out|get me out|shells?|pods?|husks?|lids?|walls?|sealed|shut|"
        r"holes?|openings?|bur(?:y|ied)|entomb\w*|coffins?|moulds?|packed|clos(?:es|ed|ing)|(?:round|around|over) me|(?:only|just) my face|"
        r"thighs?|neck|throat)\b|crack (?:it|this) open", re.I)),
}
NO_MARK = re.compile(r"\b(?:brand(?:s|ed|ing)?|scar(?:s|red)?|marked)\b|\b(?:the|a|its|their|same) mark\b", re.I)


class Session:
    """The bits rating.mature reads: the 18+ notice accepted in the browser that joined, and Settings > Gameplay."""
    def __init__(self, ack, strong):
        self.mature_ack = ack
        self.app = type("App", (), {"settings": {"gameplay": {"strong_language": strong}}})()


class Mgr:
    def __init__(self, ack=True, strong=True):
        self.s = Session(ack, strong)


class Person:
    """Enough of an NPC for category() and the speaker's own names."""
    def __init__(self, temper="afraid", first="Ada", last="Vell", job="cooper"):
        self.d = {"first": first, "last": last, "name": "%s %s" % (first, last), "profession": job}
        self.tags = {"anxious": 0.0, "aggressive": 0.0, "proud": 0.0, "rebellious": 0.0, "calm": 0.0, "disciplined": 0.0,
                     "curious": 0.0, "intellectual": 0.0, "shy": 0.0}
        self.values = {"modesty": 0.0}
        self.stats = {"courage": 1.0, "willpower": 0.0}
        self.mind = type("Mind", (), {})()
        self.mind.emotions = {"fear": 0.0, "anger": 0.0}
        if temper == "afraid":
            self.stats["courage"] = 0.0
            self.mind.emotions["fear"] = 1.0
            self.tags["anxious"] = 1.0
        elif temper == "angry":
            self.tags.update(aggressive=1.0, proud=1.0)
            self.mind.emotions["anger"] = 1.0
        elif temper == "calm":
            self.tags.update(calm=1.0, disciplined=1.0)
            self.stats["willpower"] = 1.0
        elif temper == "curious":
            self.tags.update(curious=1.0, intellectual=1.0)
        elif temper == "shy":
            self.tags["shy"] = 1.0
            self.values["modesty"] = 1.0

    @property
    def name(self):
        return self.d["name"]

    @property
    def profession(self):
        return self.d.get("profession")


def lists_of(v):
    """[(category or None, [entries])] of a table entry."""
    return list(v.items()) if isinstance(v, dict) else [(None, v)]


def fields(line):
    out = []
    try:
        for _, fname, _, _ in string.Formatter().parse(line):
            if fname is not None:
                out.append(fname)
    except ValueError:
        out.append("<malformed>")
    return out


def formatted_variants(mod, key, which, **fmt):
    """Every line of key (which: 0 plain, 1 strong) as pick() would print it with these names."""
    out = set()
    for _, lst in lists_of(mod.LINES[key]):
        for pair in lst:
            out.add(mod.fill(pair[which], None, mod.NAMES if mod is CL else AL._words(key), fmt))
    return out


# ---------------------------------------------------------------- the tables
def table_checks():
    for mod, label, keys, split in ((CL, "captive", CAPTIVE_KEYS, CAPTIVE_SPLIT), (AL, "alien", ALIEN_KEYS, ALIEN_SPLIT)):
        missing = [k for k in keys if k not in mod.LINES]
        check(not missing, "%s lines: all %d keys are there%s" % (label, len(keys), (" - missing %s" % missing) if missing else ""))
        short = []
        for k in keys:
            v = mod.LINES.get(k)
            if v is None:
                continue
            if k in split:
                if not isinstance(v, dict):
                    short.append("%s (not split by category)" % k)
                    continue
                for c in split[k]:
                    if len(v.get(c) or []) < 4:
                        short.append("%s/%s" % (k, c))
            elif isinstance(v, dict) or len(v) < 4:
                short.append(k)
        check(not short, "%s lines: at least 4 per key (a split key: 4 per category)%s" % (label, (" - short: %s" % short) if short else ""))
        bad = []
        for k, v in mod.LINES.items():
            for c, lst in lists_of(v):
                if not isinstance(lst, list) or not lst:
                    bad.append("%s/%s (empty)" % (k, c))
                    continue
                for pair in lst:
                    if not (isinstance(pair, tuple) and len(pair) == 2 and all(isinstance(x, str) and x.strip() for x in pair)):
                        bad.append("%s: %r" % (k, pair))
        check(not bad, "%s lines: every entry is a (plain, strong) pair of non-empty strings%s" % (label, (" - %s" % bad[:5]) if bad else ""))
        dup = []
        for k, v in mod.LINES.items():
            seen = {}
            for c, lst in lists_of(v):
                for i, pair in enumerate(lst):
                    for x in set(pair):                      # (strong may equal its own plain)
                        if x in seen and seen[x] != (c, i):
                            dup.append("%s: %r" % (k, x))
                        seen[x] = (c, i)
        check(not dup, "%s lines: no line repeats within its key%s" % (label, (" - %s" % dup[:5]) if dup else ""))
        n = sum(len(lst) for v in mod.LINES.values() for _, lst in lists_of(v))
        print("     (%s: %d keys, %d pairs)" % (label, len(mod.LINES), n))

    # the device keys from the dump ask for every key the v1 table asked for (and more where a row names more)
    lost = ["%s.%s" % (k, m) for k, ms in V1_DEVICE_MODES.items() for m in ms if m not in DEVICE_MODES.get(k, ())]
    check(not lost, "the device keys built from the KindSpec dump ask for every key of the v1 table (%d keys from %d kinds%s)"
          % (len(DEVICE_KEYS), len(DEVICE_MODES), (" - lost %s" % lost) if lost else ""))
    # the thoughts
    miss = [k for k in CAPTIVE_THOUGHTS if len(CL.THOUGHTS.get(k) or []) < 3]
    check(not miss, "captive thoughts: every device and mode, taken, hive, hope and despair, the ambient and social keys, the "
          "player's phrases and taps heard - 3 or more each%s" % ((" - short: %s" % miss) if miss else ""))
    check(set(CASTE_KEYS) == set(CASTES), "the alien thoughts cover every caste of the hive (hollow.CASTES)")
    miss = [k for k in CASTE_KEYS if len(AL.THOUGHTS.get(k) or []) < 6] + ([] if len(AL.THOUGHTS.get("mask_cover") or []) >= 3
                                                                           else ["mask_cover"])
    check(not miss, "alien thoughts: 6 or more for every caste, and a Mask's cover%s" % ((" - short: %s" % miss) if miss else ""))
    for mod, label in ((CL, "captive"), (AL, "alien")):
        bad = [(k, t) for k, v in mod.THOUGHTS.items() for t in (v if isinstance(v, list) else [v])
               if not (isinstance(t, str) and t.strip())]
        check(not bad and all(isinstance(v, list) and len(v) >= 3 for v in mod.THOUGHTS.values()),
              "%s thoughts: lists of non-empty strings%s" % (label, (" - %s" % bad[:5]) if bad else ""))
        dup = [k for k, v in mod.THOUGHTS.items() if len(set(v)) != len(v)]
        check(not dup, "%s thoughts: none repeats within its key%s" % (label, (" - %s" % dup) if dup else ""))


def every_text():
    """(module, key, text) for every line and thought of both tables."""
    for mod in (CL, AL):
        for k, v in mod.LINES.items():
            for _, lst in lists_of(v):
                for pair in lst:
                    for x in pair:
                        yield mod, k, x
        for k, v in mod.THOUGHTS.items():
            for x in v:
                yield mod, k, x


def content_checks():
    sexual, girls, modern, acts, long_ = [], [], [], [], []
    for mod, k, x in every_text():
        words = set(WORD.findall(x.lower()))
        sexual += ["%s: %r" % (k, x) for w in SEXUAL if w in words]
        girls += ["%s: %r" % (k, x) for w in NOT_GIRLS if w in words]
        modern += ["%s: %r" % (k, x) for w in MODERN if w in words]
        if "*" in x:
            acts.append("%s: %r" % (k, x))
        if len(x) > LONGEST:
            long_.append("%s (%d)" % (k, len(x)))
    check(not sexual, "no line or thought holds a word of the sexual vocabulary (%d words)%s" % (len(SEXUAL), (" - %s" % sexual[:5]) if sexual else ""))
    check(not girls, "no captive is called a girl, a lass or a maiden: they are grown women%s" % ((" - %s" % girls[:5]) if girls else ""))
    check(not modern, "no modern slang%s" % ((" - %s" % modern[:5]) if modern else ""))
    check(not acts, "plain speech: no *actions*%s" % ((" - %s" % acts[:5]) if acts else ""))
    check(not long_, "every line fits a speech bubble (%d characters at most)%s" % (LONGEST, (" - %s" % long_[:5]) if long_ else ""))
    # the phrases a word list misses (audit A6) - and the patterns do catch them, and nothing innocent
    born = ["%s: %r" % (k, x) for mod, k, x in every_text() if BIRTH.search(x)]
    check(not born, "no line or thought speaks of childbirth in any of its phrasings%s" % ((" - %s" % born[:5]) if born else ""))
    caught = ["Grandmother bled for every child she bore and lived to ninety.", "She gave birth in the spring.", "after the childbirth",
              "the birthing room", "the midwife came", "she bore a child at sixteen", "she was with child", "Childbirth."]
    spared = ["I'm bored.", "She bore the pain.", "The Labor Loom.", "the labour of her hands", "Grandmother worked the flax-mill sixty winters.",
              "a mother and her child", "my birth town", "born in Millbrook"]
    check(all(BIRTH.search(x) for x in caught) and not any(BIRTH.search(x) for x in spared),
          "the childbirth patterns catch every phrasing (%d) and spare innocent words (%d)" % (len(caught), len(spared)))
    # (the captives' own words: the townsfolk's are alien_lines')
    young = ["%s: %r" % (k, x) for mod, k, x in every_text() if mod is CL and OFFSPRING.search(x)]
    check(not young, "no captive speaks or thinks of offspring, hers or anyone's%s" % ((" - %s" % young[:5]) if young else ""))
    caught = ["My little ones are waiting supper on me!", "Tell my daughter.", "her sons", "The baby!", "a child of ten", "my grandchildren",
              "She has kids.", "Not the bairns.", "Our young ones."]
    spared = ["My mother's ring.", "Father died that winter.", "Sisters and cousins, both held.", "a little longer", "the small hours",
              "Grandmother worked the flax-mill sixty winters.", "one of the young men", "a reason", "for a season", "little by little, one by one"]
    check(all(OFFSPRING.search(x) for x in caught) and not any(OFFSPRING.search(x) for x in spared),
          "the offspring pattern catches every word for them (%d) and spares her own mother, father and sisters (%d)"
          % (len(caught), len(spared)))
    stripped = ["%s: %r" % (k, x) for mod, k, x in every_text() if STRIP.search(x)]
    check(not stripped, "no form of 'strip' in anything said or thought - the Hollow take items, never clothing%s"
          % ((" - %s" % stripped[:5]) if stripped else ""))


def v1_checks():
    """The v1 kinds a v2 hive keeps, in their own words, as the boundaries left them (audit A1, A2, D4; decisions.md)."""
    for what, (prefixes, bad) in V1_FIXES.items():
        keys = [k for k in CL.LINES if k.startswith(prefixes)] + [k for k in CL.THOUGHTS if k.startswith(prefixes)]
        hits = ["%s: %r" % (k, x) for mod, k, x in every_text() if mod is CL and k.startswith(prefixes) and bad.search(x)]
        check(len(keys) >= 3 and not hits, "%s: its lines and thoughts (%d keys) say nothing the boundaries took away%s"
              % (what, len(keys), (" - %s" % hits[:4]) if hits else ""))
    marked = ["%s: %r" % (k, x) for mod, k, x in every_text() if mod is CL and NO_MARK.search(x)]
    check(not marked, "no captive speaks of a brand, a scar or the hive's mark on her: the Maw bands her wrist%s"
          % ((" - %s" % marked[:4]) if marked else ""))
    co = {k: " ".join(x for pair in CL.LINES[k] for x in pair) + " " + " ".join(CL.THOUGHTS[k]) for k in CL.LINES if k.startswith("cocoon.")}
    told = {"its grip": ("cocoon.enter", r"round my arms|bands?"), "its hold on her": ("cocoon.claustro", r"\bbelt\b.*\bshins\b|\bshins\b.*\bbelt\b"),
            "the resin's creak": ("cocoon.listen", r"\bcreaks?\b"), "the spine behind her head": ("cocoon.enter", r"spine behind my head"),
            "its roots": ("cocoon.enter", r"\broots\b"), "the stones it grows": ("cocoon.despair", r"\bstones\b"),
            "the stillness it asks of her": ("cocoon.endure", r"wants me still")}
    lost = [w for w, (k, rx) in told.items() if not re.search(rx, co.get(k, ""), re.I)]
    check(len(co) == 9 and not lost, "the Lithic Cocoon: she says what does hold her - its bands on her arms, her belt and her shins, the creak, the "
          "spine behind her head, its roots, the stones%s" % ((" - not a word of %s" % lost) if lost else ""))
    band = [x for k in ("maw_band",) for pair in CL.LINES.get(k) or () for x in pair] + list(CL.THOUGHTS.get("maw_band") or ())
    check(band and all(re.search(r"\bband\b|wrist|count|tall|number|light", x, re.I) for x in band[:2]),
          "the Maw's band: what she says of it is the band at her wrist (%d lines and thoughts)" % len(band))


def format_checks():
    unknown, left = [], []
    for mod, k, x in every_text():
        for f in fields(x):
            if f not in KNOWN:
                unknown.append("%s: {%s}" % (k, f))
        words = mod.NAMES if mod is CL else AL._words(k)
        for fmt in (ALL_NAMES, {}):
            out = mod.fill(x, None, words, fmt)
            if "{" in out or "}" in out or not out.strip():
                left.append("%s: %r" % (k, out))
    check(not unknown, "the lines use only the known names %s%s" % (", ".join("{%s}" % k for k in KNOWN), (" - %s" % unknown[:5]) if unknown else ""))
    check(not left, "every line and thought formats with every name and with none, leaving no brace%s" % ((" - %s" % left[:5]) if left else ""))
    used = {f for _, _, x in every_text() for f in fields(x)}
    check(used >= {"name", "rel", "full", "first", "town", "captor", "kin", "device", "job"},
          "the tables use every placeholder (%s)" % ", ".join(sorted(used)))


# ---------------------------------------------------------------- pick() and think()
def pick_checks():
    on, off, unacked = Mgr(True, True), Mgr(True, False), Mgr(False, True)
    people = [None] + [Person(t) for t in CL.CATEGORIES]
    bad, n_calls = [], 0
    for mod, split in ((CL, CAPTIVE_SPLIT), (AL, ALIEN_SPLIT)):
        for key, v in mod.LINES.items():
            cats = [None] + (list(v.keys()) if isinstance(v, dict) else [])
            for cat in cats:
                for mgr in (on, off, None):
                    for fmt in (ALL_NAMES, {}, {k: None for k in KNOWN}, {k: "" for k in KNOWN}):
                        for who in people:
                            rng = random.Random(n_calls)
                            n_calls += 1
                            try:
                                out = mod.pick(mgr, key, who, rng=rng, cat=cat, **fmt)
                            except Exception as e:                   # never: a line is always said
                                bad.append("%s/%s raised %r" % (key, cat, e))
                                continue
                            if not isinstance(out, str) or not out.strip() or "{" in out or "}" in out:
                                bad.append("%s/%s: %r" % (key, cat, out))
    check(not bad, "pick(): every key and category, Strong language on and off, every name and none, a person or nobody - "
          "a clean line every time (%d calls)%s" % (n_calls, (" - %s" % bad[:5]) if bad else ""))
    bad = []
    for mod, keys in ((CL, CL.THOUGHTS), (AL, AL.THOUGHTS)):
        for key in keys:
            for fmt in (ALL_NAMES, {}):
                for who in (None, Person()):
                    out = mod.think(key, who, rng=random.Random(7), **fmt)
                    if not isinstance(out, str) or not out.strip() or "{" in out:
                        bad.append("%s: %r" % (key, out))
    check(not bad, "think(): every key, every name and none - a clean thought%s" % ((" - %s" % bad[:5]) if bad else ""))

    # an unknown key is "...", and nothing a careless caller passes raises
    odd = [CL.pick(on, "no_such_key"), AL.pick(on, "no_such_key"), CL.think("no_such_key"), AL.think("no_such_key"),
           CL.pick(on, None), AL.pick(None, 7), CL.think(None), CL.pick(on, "greet", {"not": "a person"}),
           CL.pick(on, "greet", cat="no_such_temper")]
    check(odd[:7] == ["..."] * 7 and all(isinstance(x, str) and x for x in odd[7:]),
          "an unknown key (or not a key at all) says \"...\"; a record or an unknown temper in place of a person still gets a line")
    malformed = [CL.fill(x, None, None, {"name": "Tobin"}) for x in ("{0} and {name}", "{name", "{name.upper}", "{name[9]}")]
    check(all(isinstance(x, str) for x in malformed) and malformed[:2] == ["{0} and {name}", "{name"],
          "a malformed line (a positional field, an unclosed brace, an attribute or index) never raises")

    # Strong language: off (or the 18+ notice not accepted) only the plain lines, on mostly the strong ones
    for mod, key in ((CL, "frame.struggle"), (CL, "tether_panic"), (AL, "w_alien_terror")):
        plain = formatted_variants(mod, key, 0, **ALL_NAMES)
        strong = formatted_variants(mod, key, 1, **ALL_NAMES) - plain
        rng = random.Random(11)
        p_off = [mod.pick(off, key, rng=rng, **ALL_NAMES) for _ in range(60)]
        p_un = [mod.pick(unacked, key, rng=rng, **ALL_NAMES) for _ in range(60)]
        p_on = [mod.pick(on, key, rng=rng, **ALL_NAMES) for _ in range(200)]
        n_strong = sum(x in strong for x in p_on)
        check(all(x in plain for x in p_off + p_un) and 110 < n_strong < 190 and all(x in plain | strong for x in p_on),
              "%s: Strong language off or the notice not accepted - only the plain lines; on - the strong ones %d of 200 times"
              % (key, n_strong))

    # the speaker's temper chooses the category of a split key
    for key in ("alien_near", "alien_leaves", "greet"):
        ok = []
        for t in CL.CATEGORIES:
            want = {CL.fill(x, None, None, ALL_NAMES) for pair in CL.LINES[key][t] for x in pair}
            got = [CL.pick(on, key, Person(t), rng=random.Random(i), **ALL_NAMES) for i in range(25)]
            ok.append(all(g in want for g in got))
        check(all(ok), "%s: an afraid, angry, calm, curious or shy speaker speaks from her own category" % key)
    want = {CL.fill(x, None, None, ALL_NAMES) for pair in CL.LINES["greet"]["despair"] for x in pair}
    check(all(CL.pick(on, "greet", Person("calm"), rng=random.Random(i), cat="despair", **ALL_NAMES) in want for i in range(20)),
          "cat= overrides her temper (greet: despair, as the Display Stand's mind asks)")
    want = {AL.fill(x, None, AL.NAMES, {}) for pair in AL.LINES["rumour"]["known"] for x in pair}
    check(all(AL.pick(on, "rumour", rng=random.Random(i), cat="known") in want for i in range(20)),
          "rumour: cat is how much the town knows (unknown, rumour, known)")

    # names: given, missing, empty; the speaker's own from the person
    ada = Person("calm", "Ada", "Vell", "barrel_maker")
    check(CL.fill("I'm {full}. {first}. The {job}.", ada) == "I'm Ada Vell. Ada. The barrel maker.",
          "the speaker's own names and trade come from the person ({full}, {first}, {job})")
    check(CL.fill("{kin}! {name}, from {town}.", None, None, {"kin": "", "name": None}) == "Mother! friend, from my town.",
          "a missing or empty name reads as a plain word (a captive: Mother, friend, my town)")
    check(CL.fill("{captor} is back.", None) == "That thing is back." and CL.fill("{captor} is back.", None, None, {"captor": "Vess-Arath"})
          == "Vess-Arath is back.", "{captor}: the alien's designation, or \"that thing\" (capitalised at the start of a line)")
    calls = {AL.pick(on, "kin_search_call", rng=random.Random(i)) for i in range(40)}
    check(all(x.startswith("Love!") for x in calls) and not any("Her!" in x for x in calls),
          "a searcher with no name to call calls out \"love\", never \"her\" (%d lines)" % len(calls))
    missing = {AL.pick(on, "kin_missing", rng=random.Random(i)) for i in range(40)}
    check(all(" her" in x.lower() for x in missing), "the missing are spoken of as \"her\" when no name is given")
    lure = {AL.pick(on, "mask_lure_kin", rng=random.Random(i), kin="Mira") for i in range(40)}
    check(all("Mira" in x for x in lure), "a Mask's lure names the kin it was given")

    # the same seed, the same line
    a = [CL.pick(on, k, Person("angry"), rng=random.Random(42), **ALL_NAMES) for k in CAPTIVE_KEYS]
    b = [CL.pick(on, k, Person("angry"), rng=random.Random(42), **ALL_NAMES) for k in CAPTIVE_KEYS]
    c = [AL.think(k, rng=random.Random(42)) for k in CASTE_KEYS]
    d = [AL.think(k, rng=random.Random(42)) for k in CASTE_KEYS]
    check(a == b and c == d, "the same seed picks the same lines and thoughts")


def main():
    t0 = time.time()
    table_checks()
    content_checks()
    v1_checks()
    format_checks()
    pick_checks()
    print("\n%d failure(s)  (%.1f s)" % (len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
