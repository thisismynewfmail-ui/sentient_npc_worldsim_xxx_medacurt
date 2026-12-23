import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
# ---- 1 the skeleton
sub("(the whole file: `dev_demo.py`, 132 lines)","(the whole file: `dev_demo.py`, 147 lines)")
sub('''st={"on": 0, "tray": 0, "run": 0.1, "reed": 0.25},        # what the tile shows, and the step worth telling''',
    '''st={"tray": 0, "run": 0.1, "reed": 0.25},                 # what the tile shows, and the step worth telling''')
sub('''"when": [["dev.st.on", "==", False], ["dev.jam", "is", False]],''','''"when": [["dev.proc.stopped", "is", True], ["dev.jam", "is", False]],''')
sub('''def on_her(med, h):                                # THE rule on her body over h worked game hours; never rounded
    v = f_(med.get("strain"))
    if v < STRAIN["cap"]:
        med["strain"] = min(STRAIN["cap"], v + STRAIN["in"] * h)
''','''def at_stop(med):                                  # the row's `stops`: from here on she only sits
    return f_(med.get("strain")) >= STRAIN["cap"]
def on_her(med, h):                                # THE rule on her body over h worked game hours; never rounded
    if not at_stop(med):
        med["strain"] = min(STRAIN["cap"], f_(med.get("strain")) + STRAIN["in"] * h)
''')
sub('''        return {"on": True, "tray": 0, "run": 0.0, "reed": 1.0}      # exactly the row's st keys; "on" is the SWITCH
''','''        return {"tray": 0, "run": 0.0, "reed": 1.0}                  # exactly the row's st keys, every supply full
''')
a=s.index("    def eco_units(self, hive, dev, res, occ):"); b=s.index("    def work(self, H, hive, dev, dtc, now):")
s=s[:a]+'''    def eco_units(self, hive, dev, res, occ):                        # who works for `res`: a make, an eat, the heat it asks
        if reeds(dev) <= 0.0 or ECO.level(hive, "torque", dev) < ROW["eats"]["torque"]:
            return 0.0                                               # it stands: nothing made, no salt and no water taken
        on = [o for o in occ if not at_stop(o["med"])]               # (the settle does not read `stops`)
        if len(on) == len(occ):
            return None                                              # the engine's own count: tone, grip, nobody who fails
        return ECO.workers(None, hive, dev, ECO.row(self.kind), res, {dev["id"]: on})       # ... of those who still work
'''+s[b:]
sub('''        st, pr = dev.setdefault("st", {}), dev.setdefault("proc", {})
        if ECO.is_v2(hive):
''','''        st, pr, q = dev.setdefault("st", {}), dev.setdefault("proc", {}), 0.0
        if ECO.is_v2(hive):
''')
sub('''        st["run"] = round(effort(hive, dev), 2) if any(dev.get("occ") or ()) else 0.0
''','''        st["run"] = round(effort(hive, dev), 2) if q > 0 else 0.0
''')
sub("Restart, unjam, repair, regrow, collect and service need no code: `chores.py` does them.","`restart` and `unjam` need their row and no code; `repair`, `regrow`, `service` and `collect` not even a row (2.12).")
sub("both Stairs stopped: torque .078, the bench stands and eats nothing, back within 2 gh |","both Stairs stopped: torque .078, the bench stands and eats nothing, back within 2 gh; one of the two at her stop: half the cord, half the salt |")
# ---- 2.4
sub("Working units (`workers` 695): women not failing, each x","Working units (`workers` 695): women not failing (**one at her `stops` counts on**: take her out in `eco_units`), each x")
# ---- 2.6
sub("`occ` = `[{slot, nid, med, ah, world, failing}]`, `ah` None out of the world; no `now`; an exception is swallowed |","`occ` = `[{slot, nid, med, ah, world, failing}]`, `ah` None out of the world; no `now`; an exception is swallowed. The engine's count of some of them: `ECO.workers(None, hive, dev, ECO.row(kind), res, {dev[\"id\"]: those})` |")
# ---- 2.7
sub("your `in` comes on top. With `True` you must do it all yourself.","your `in` comes on top. With `True` you must do it all yourself. `fp/wp28` moves hush -.35, calls -.35, hb -.06, plt -.25, tone and titre too: move none of them back yourself.")
# ---- 2.10
sub("| `stops` | any of these rules true: she is never put in, and is eased. **Your `tick` and `bg` must stop too** |","| `stops` | any of these rules true: the Cantor never puts her in. **It stops nothing by itself**: `tick`, `bg` and `eco_units` must, by the same number. On a vital of the floor (`body.temp`, `blood_loss`, `spo2`, thirst, hunger) the stop must come before the exit |")
sub("`body.*` and `mind.*` clauses are False there in `entry` (being waived by `kits`). So: decide by `med.*`, or count with `CANTOR.note`.","`body.*` and `mind.*` clauses are False there; in an `entry` they read as a body at rest on `fp/kits`. So: decide by `med.*`, or count with `CANTOR.note`. **A key that is not there**: `==`, `<`, `>` are False, but `is False`, `!=` and `not in` are True (`v_when.py`).")
# ---- 2.11
sub("the daily budget. **Nobody stamps it on the preview**; `fp/wp28` does it for all: then drop yours |","the daily budget. **Nobody stamps it on the preview**; `fp/wp28` does it for every draw kind and refuses her for 24 gh (\"drawn today\"): then drop yours |")
sub("Thorn `med.dose` `{n, bar, peak, press}` (called at the titre's peak +- 12 gh, once a dose); Bloom `med.mob` `{n, bar, marrow}` (tonic .2 gh, collected at marrow .8, 48 gh later);","Thorn `med.dose` `{n, t, peak, press, bar}` (`t`, `peak` clock s; called at the peak +- 12 gh, once a dose: you set `press`); Bloom `med.mob` `{n, t, last, bar}` (tonic .2 gh, called back 48 gh after `t`; `med.marrow` = hours since `t`/48; the next tonic 20 days after `last`);")
# ---- 2.12
sub("**You write rows for** `restart` and `unjam` (without them a stopped machine stays stopped) and your own jobs","**You write rows for** `restart` and `unjam` (as in the skeleton: rows, no code; without them a stopped machine stays stopped) and your own jobs")
sub("**Nothing may be open at birth.**","**Nothing may be open at birth**: no new row has `on`, so `[\"dev.st.on\", \"is\", False]` is true on every new machine; ask `dev.proc.stopped`.")
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
L=s.split("\n"); print(len(L),"lines, longest",max(map(len,L)))
