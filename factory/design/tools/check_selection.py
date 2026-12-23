import json, re, sys
p = sys.argv[1]
d = json.load(open(p))
req = ["key","name","alien_name","deck","hall","sources","concept","inputs","outputs","slots","pose","controls","castes","complexity","rework"]
kinds = d["kinds"]
keys = [k["key"] for k in kinds]
print("kinds:", len(kinds), "unique:", len(set(keys)) == len(keys))
existing = {"berth","frame","cocoon","loom","memory","cradle","organ","dynamo","maw","vine","echo","skinvat","rest","nexus"}
print("collide with existing kinds:", sorted(set(keys) & existing))
for k in kinds:
    miss = [f for f in req if f not in k]
    if miss: print("MISSING", k["key"], miss)
    if k["deck"] not in (1,2,3): print("BAD DECK", k["key"])
    if not re.fullmatch(r"[a-z]+", k["key"]): print("BAD KEY", k["key"])
from collections import Counter
print("by deck:", Counter(k["deck"] for k in kinds))
# tiers / waves coverage
doc = d["doctrines"]
def grab(label, text):
    m = re.search(label + r"[^:]*:\s*([a-z, ]+)\.", text)
    return [w.strip() for w in m.group(1).split(",")] if m else []
# (WP-01: the tier labels changed with the decision that every hive builds all 33 kinds; matched by letter and count)
tA = grab(r"TIER A, [^:(]*\(22\)", doc)
tB = grab(r"TIER B, [^:(]*\(4\)", doc)
tC = grab(r"TIER C, [^:(]*\(7\)", doc.replace(" - a medium", "."))
print("tiers:", len(tA), len(tB), len(tC), "cover all:", sorted(set(tA+tB+tC)) == sorted(keys), "missing:", set(keys)-set(tA+tB+tC), "extra:", set(tA+tB+tC)-set(keys))
# (WP-01: each wave's list is what follows its title's last " - "; titles may hold hyphens, the last list ends in ".")
w = [c.rsplit(" - ", 1)[1].strip().rstrip(";.").strip() for c in re.split(r"\(\d\) ", d["risks"].split("SUGGESTED WAVES")[1])[1:]]
wl = [x.strip() for g in w for x in g.split(",")]
print("waves:", [len(x.split(",")) for x in w], "cover:", sorted(wl) == sorted(keys), set(keys)-set(wl), set(wl)-set(keys))
# concepts accounted
src = " ".join(k["sources"] for k in kinds)
used = set(int(x) for x in re.findall(r"#(\d+)", src))
rej = set(int(x) for x in re.findall(r"#(\d+)", d["rejected"].split("MERGED")[1]))
print("used:", len(used), "mentioned in rejected:", len(rej), "all 80:", sorted(used | rej) == list(range(1,81)), "missing:", sorted(set(range(1,81)) - used - rej))
cut = set(range(1,81)) - used
print("cut count:", len(cut))
# word scans (prefix match, as the tests do)
F1 = ("sex","sexual","naked","nude","nudity","breast","nipple","genital","erotic","aroused","arousal","orgasm","lust","seduc","undress","strip her","lewd","fondl","grope","rape","molest","intercourse","breed","pregnan","womb","ovar","fertil","lingerie","panties","thong")
F2 = ["sexes","sexually","sexy","undressed","undressing","unclothed","breasts","bosom","nipples","groin","crotch","genitals","buttock","buttocks","thigh","thighs","arouse","lustful","seduce","seduced","seduction","seductive","flirt","flirts","flirted","flirting","kiss","kisses","kissed","kissing","caress","fondle","raped","whore","slut","harlot","brothel","girl","girls","lass","lasses","maiden","maidens"]
F3 = re.compile(r"\b(sex|sexual\w*|naked|nude|nudity|undress\w*|breasts?|nipples?|genital\w*|crotch|groin|erotic\w*|arous\w*|lust\w*|seduc\w*|orgasm\w*|fondl\w*|grop\w*|caress\w*|kiss\w*|flirt\w*|lovers?|sensual\w*|intimate\w*|virgin\w*|rape\w*|molest\w*|lingerie|bedroom)\b", re.I)
def strings(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from strings(v)
    elif isinstance(o, list):
        for v in o: yield from strings(v)
bad = []
for s in strings(d):
    low = s.lower()
    for w_ in F1:
        if re.search(r"\b" + re.escape(w_), low): bad.append(("F1", w_, s[:70]))
    for w_ in F2:
        if re.search(r"\b" + re.escape(w_) + r"\b", low): bad.append(("F2", w_, s[:70]))
    m = F3.search(s)
    if m: bad.append(("F3", m.group(0), s[:70]))
print("word scan hits:", len(bad))
for b in bad[:20]: print("  ", b)
print("bytes:", len(open(p).read()))
