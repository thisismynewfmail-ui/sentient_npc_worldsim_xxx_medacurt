# 02 The panel and its controls

For the class attribute `controls = P.Controls(...)` and its hooks in `sentient/hollow/dev_<key>.py`, and `DONE` / `LOG` in `klines/<key>.py`. Read on `factory-next` 4bf2378 (66dabc8, 10:30 UTC, changes none of the files cited here); every number was read (`file:line`) or run.
`F` = `/tmp/claude-0/s/700943689241/scratchpad/factory`, `DK` = `$F/runs/devkit`, `W` = your worktree. Bare `.py` names lie in `sentient/hollow/`, bare `.js` in `web/js/hollow/`. One game hour (gh) = 50 clock s; real s = `tick_n * 0.05`.
The player's controls only inspect, care, sabotage, release, loot or change looks; nothing on a panel ever starts or strengthens what is done to her. That beats every line of a design table.

**The ten-minute path**: (1) copy the shape of `DK/demo/panel/dev_demo.py` into your stub: state, one formula, hooks, table; (2) fill it from your CONTROLS section 4.x with the corrections of 2.5-2.8 and section 4; (3) `gate.py --kind <key>` until it is green (section 3); (4) section 5.
**Read `DK/LESSONS.md` facts 29-36 as well.** For the panel: **30** a lock per place at an EMPTY place is a known red until `kits` lands (4.6); **31** floor what you give `lower_end` (4.1); **32** keep `vals()` cheap (4.7); **34** an argument the player chooses live has no widget yet (4.5). 29, 33, 35, 36: your own scratch folder, the runner's pins, the Carillon's patterns, the stubs. Later ones that touch the panel: **39** (the clue key, 2.8), **40** (I-PREFIX, 3), **42** (`st.on`, 2.7), **43** (the fuzz's own reds, 3).

## 1. The skeleton (proven)

    cd $W && $F/plan/bin/hrun <your id> light 400 $DK/demo/panel/gate.py                # the demo: ALL OK in about a minute, the queue comes on top
    cd $W && $F/plan/bin/hrun <your id> light 400 $DK/demo/panel/gate.py --kind <key>   # yours, live or not ([--walks 60] [--only verbs,size,...])

`demo` is the Slow Bench: three sit under one slow pendulum, a hand each on a warm grip, and wind the hive's salt press. Its session is a GOAL (120 squeezes) under a clock (4 gh), the harder of the two forms. `dev_demo.py` (316 lines, commented) is complete and
runs against the real modules; here are the parts the panel lives on. Its state: `dev["st"]` published to the tile, `dev["proc"]["s"][slot]` private and per place, `dev["p"]` the dials (the framework's; read them with `P.dial(dev, name, slot)`).

**One formula** drives `tick`, `bg` and `exposure`, so the panel cannot lie; `keep_ends` comes before anything that slows or stops a goal session:
```python
def rate(self, dev, slot, strain):                 # squeezes a clock second asked of her now
    p = self.look(dev, slot)                       # (a stop or a jam sets proc["stopped"] on every kind; st["on"] only this row has)
    if (dev.get("proc") or {}).get("stopped") or dev.get("broken") or p["still"] or p["turns"] >= QUOTA or strain >= STRAIN_STOP:
        return 0.0
    return TURNS_GH / GH * num(P.dial(dev, "pace"), 1.0)

def ahead(self, dev, slot, strain, secs):          # (squeezes, strain, energy) over the next secs clock seconds
    p = self.look(dev, slot)
    turn = STRAIN_TURN * num(P.dial(dev, "grip", slot), 1.0) * (1.0 - 0.3 * p["fit"])
    k = max(0.0, min(self.rate(dev, slot, strain) * secs, QUOTA - p["turns"], (STRAIN_STOP - strain) / turn))
    return k, k * turn, k * ENERGY_TURN

def exit_t(self, H, hive, dev, slot, n, sm):       # a goal session's projected finish; None: her clock's end alone holds
    r = self.rate(dev, slot, num(self.med(n, sm).get("strain")))
    return H.now() + (QUOTA - self.look(dev, slot)["turns"]) / r if r > 0 else None

def exposure(self, H, hive, dev, slot, n, sm):     # what it still takes of her in the NEXT GAME HOUR, or to her exit if sooner
    secs = min(GH, P.horizon_s(H, hive, dev, slot, self, n, sm))
    _, strain, energy = self.ahead(dev, slot, num(self.med(n, sm).get("strain")), secs)
    return {"strain": strain, "energy": energy}

def keep_ends(self, H, hive, dev, only=None):
    """BEFORE anything that slows or stops a goal session: her end lowered to the finish she had, at the hive's own pace.
    Without it the goal moves away, her projected exit falls back to the clock's end, held_s rises and the monitor undoes
    the verb.  A device-wide stop (a jam, the override of ONE place) stops the others too: lower all of them.  Floored to
    a tenth: lower_end rounds to 0.1 s, and 0.05 s rounded UP is already a rise."""
    for i, nid in enumerate(dev.get("occ") or ()):
        if nid and (only is None or i == only):
            end = H.now() + max(0.0, QUOTA - self.look(dev, i)["turns"]) / (TURNS_GH / GH)
            DV.lower_end(H, nid, math.floor(end * 10.0) / 10.0)

def scale_session(self, H, hive, dev, slot, p, old, new):      # called after a dial of apply="scale_session" has turned
    self.keep_ends(H, hive, dev)

def emergency(self, H, hive, dev, slot):
    """The override's half: every step of her release at once; the framework frees her next, then STOPS THE DEVICE.  (Does
    it hold something of her body?  H.devices.give_back(hive, dev, slot, "override") here, as the default does.)"""
    self.keep_ends(H, hive, dev)
    self.place(dev, slot).update(still=True, band=False)
```
**What the predicates and more than one widget read** (`do_<verb>(self, H, hive, dev, slot, arg, by, conn)` are in the file, 166-227; `restart` 136: the framework's default does nothing, so a kind that can be stopped needs its own):
```python
def vals(self, H, hive, dev, slot, n, sm):
    """What the predicates and more than one widget read: v["..."] and "fn:...".  Small, no writes, no record loads, the
    same keys every time.  (One widget's drawing belongs in a callable src= in the table: computed only in view.)"""
    held = slot is not None and bool((dev.get("occ") or ())[slot:slot + 1] and dev["occ"][slot])
    p = self.look(dev, slot) if held else FRESH
    strain = num(self.med(n, sm).get("strain")) if held else 0.0
    r = self.rate(dev, slot, strain) if held else 0.0
    return {"turns": p["turns"], "still": p["still"], "band": p["band"], "fit": p["fit"], "strain": strain, "rate": r * GH,
            "soft": 0.0 if p["soft_t"] is None else clamp((H.now() - p["soft_t"]) / SOFT_S),
            "left": T.held_words((QUOTA - p["turns"]) / r) if r > 0 else "none asked of her now"}
```
**The table**: every one of the 30 widget types, all 5 lock types, every kind of entry.
```python
controls = P.Controls(
    head=[W.gauge("spring", "The spring", src="st.w", lo=0, hi=1, dec=2, marks=[(0.2, "the press slows", 1)], bands=[(0.0, 0.2, 1)],
                  tip="Every squeeze winds it a little; the press lets it down.")],
    tabs={
        "held": [
            W.section("hand", "Her hand", [
                W.meter("tired", "How tired it is", src="med.strain", lo=0, hi=1, marks=[(STRAIN_STOP, "the grip lets her be", 2)]),
                W.bars("grips", "The grip", items=[("ask", "Asks of her", "p.grip"), ("fit", "Fits her palm", "fn:fit")], scope="slot"),
                W.bones("bones", "Hand and forearm", ["r_hand", "r_forearm"], src=lambda c: {"r_hand": {"knit": 1.0}, "r_forearm": {"knit": 1.0}}, scope="slot"),
                W.face("face", "Her face", src=lambda c: {"brow": clamp(c.v["strain"] / STRAIN_STOP), "eyes": 0.5, "mouth": 0.3}, scope="slot")]),
            W.wave("squeeze", "Her squeeze", src=lambda c: {"hz": c.v["rate"] / GH, "amp": 0.6 if c.v["rate"] > 0 else 0.0, "ph0": 0.0}, shape="breath", scope="slot"),
            W.readout("count", "Her count", rows=[("turns", "Turns given", "fn:turns"), ("left", "Still to give", "fn:left")], scope="slot"),
            W.note("word", "What it asks", src=lambda c: "She squeezes when it passes, about %d times an hour." % round(c.v["rate"]) if c.v["rate"] > 0 else "The grip asks nothing of her.", scope="slot"),
            W.dial("grip"), W.lock("pad"), W.seq("out"), W.phrases("speak"), W.phrases("tap")],
        "machine": [
            W.flow("train", "From hand to press", src=lambda c: {"e": {"hand": num(c.v["st.w"]), "drive": num(c.v["st.w"]), "press": 0.5}, "n": {"spring": 1 if num(c.v["st.w"]) < 0.2 else 0}},
                   nodes=[{"id": i, "label": lab, "x": x, "y": y, "kind": "bone"} for i, lab, x, y in (("grips", "Grips", 0, .5), ("spring", "Spring", .4, .5), ("press", "Press", .8, .2), ("rack", "Rack", .8, .8))],
                   edges=[{"id": "hand", "a": "grips", "b": "spring", "res": "torque"}, {"id": "drive", "a": "spring", "b": "press", "res": "torque"}, {"id": "press", "a": "press", "b": "rack", "res": "heat"}]),
            W.ring("pend", "The pendulum", n=3, src=lambda c: {"angle": 0.35 * math.sin(c.now * 0.8), "cells": [1 if o else 0 for o in c.dev["occ"]]}),
            W.series("leaves", "Leaves of the spring", n=4, src=lambda c: {"cells": [clamp(num(c.v["st.w"]) * 4 - i) for i in range(4)]}),
            W.spark("wind", "Wind, the last minute", src="st.w", n=60, every=1.0),
            W.curve("down", "If they all stopped", src=lambda c: {"pts": [[i, max(0.0, num(c.v["st.w"]) - LETDOWN_GH * i)] for i in range(0, 13, 2)], "now": 0}, xhi=12, yhi=1, xunit="h", marks=[(0.2, "the press slows", 1)]),
            W.map("hall", "Along the bench", decks=[1], nodes=[{"id": "n%d" % i, "label": "Seat %d" % (i + 1), "x": i, "y": 0} for i in range(3)] + [{"id": "sp", "label": "Spring", "x": 1, "y": 1}],
                  edges=[{"id": "e%d" % i, "a": "n%d" % i, "b": "sp"} for i in range(3)],
                  src=lambda c: {"tok": [{"id": "t%d" % i, "e": "e%d" % i, "t": (c.now * 0.05 + i / 3.0) % 1.0, "tone": 0, "label": "a turn"} for i, o in enumerate(c.dev["occ"]) if o], "e": {}}),
            W.pins("cam", "The press's cam", rows=3, cols=6, src=lambda c: CAM),
            W.list("sat", "Who sits here", cols=[("who", "Name"), ("turns", "Turns")], src=lambda c: [{"who": c.H.name_of(o), "turns": int(c.k.look(c.dev, i)["turns"])} for i, o in enumerate(c.dev["occ"]) if o]),
            W.lamp("press", "The press", {"turning": ("Turning", 0), "slack": ("Slack", 1), "still": ("Still", 2)}, src=lambda c: "still" if c.v["st.on"] is False else "slack" if num(c.v["st.w"]) <= 0.02 else "turning"),
            W.strip("cakes", "On the rack", n=6, src=lambda c: [1.0 if i < num(c.v["tray.salt"]) - 0.999 else 0.0 for i in range(6)]),
            W.tray("take", "The rack", src=lambda c: [{"i": 0, "k": "salt", "label": "Cakes of salt", "n": int(num(c.v["tray.salt"]))}] if num(c.v["tray.salt"]) >= 1 else []),
            W.toggle("damp", "Felt on the tick", on="Hushed", off="Ticking", src="st.damp")],
        "hive": [W.meter("salt_bank", "Salt in the vaults", src="stock.salt", lo=0, hi=40, dec=0)]},
    dials=[Dial("grip", "Ease her grip", unit="x", hive=1.0, lim=0.3, step=0.05, dir=-1, on="slot", tip="How hard it asks her to squeeze. A Wright's service puts it back."),
           Dial("pace", "Slow the pendulum", unit="x", hive=1.0, lim=0.5, step=0.05, dir=-1, apply="scale_session"),
           Dial("warm", "Warm the grips", unit="C", hive=34.0, lim=36.0, step=0.5, dir=1)],
    verbs=[
        # care.  (`when` answers None: offered, or the words that say why not.  A device's verb reads "st.x", never plain "x": trap 4.7)
        Verb("rest", "care", on="slot", label="Rest her hand", cd=60.0, when=lambda c: None if c.v["strain"] > 0.01 else "Her hand is rested."),
        Verb("salve", "care", on="slot", label="Salve her palm", draws={"gel": 0.2}, cap_gh=2, tip="A little of the hive's gel: never offered at its care reserve."),
        Verb("guide", "care", on="slot", label="Set the pad true"),                          # the align lock's input
        Verb("damp", "care", label="Lay felt on the tick", when=lambda c: T.WHY["latched"] if c.v["st.damp"] else None),
        Verb("fill", "care", label="Fill the trough", when=lambda c: None if P._food_keys(c.player) else "You carry no food."),
        Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name")),
        Verb("tap", "care", on="slot", label="Tap the bench", fx="tap", arg=ArgSpec.keys("hope", "wait")),
        # her way out
        Verb("still", "release", on="slot", label="Still her grip", when=lambda c: "Her grip is still." if c.v["still"] else None),
        Verb("lift", "release", on="slot", label="Lift the wrist band", hold=1.0, when=lambda c: None if c.v["band"] else "The band is up."),
        Verb("free", "release", on="slot", label="Let her up", fx="free", when=lambda c: "Lift the wrist band first." if c.v["band"] else None),
        Verb("sigil", "release", label="Show it a sigil", needs="sigil", hold=1.0, opens="tumblers", effect="lockout:2"),
        Verb("rise", "release", label="Let all of them up", needs="sigil", hold=3.0, fx="free_all", when=lambda c: "Nobody sits here." if c.empty else None),
        # sabotage
        Verb("cover", "sabotage", label="Lift the spring's cover", hold=1.0, effect="(step)", when=lambda c: "It is off already." if c.v["st.cover"] else None),
        Verb("slip", "sabotage", label="Slip the spring", hold=2.0, needs="metal", noise=("scrape", 0.4), effect="line_zero:mainspring@dev:0",
             alarm=Alarm(now=0.05, found=0.05, why="noise", noise=("clang", 0.8)), when=lambda c: "The spring has slipped." if c.v["st.slipped"] else None),
        Verb("wedge", "sabotage", label="Wedge the pendulum", needs="metal_or_plate", effect="jam", alarm=Alarm(now=0.10, found=0.05, noise=("crunch", 0.7)),
             when=lambda c: "It hangs still already." if c.v["st.on"] is False else None),
        Verb("haul", "sabotage", label="Tip the empty bench", trap=True, effect="stop", when=lambda c: "It hangs still already." if c.v["st.on"] is False else None),
        Verb("turn", "sabotage", label="Turn the tumblers", effect="lockout:2"),             # the four gates' inputs
        Verb("order", "sabotage", label="Press the toggles", effect="stock_spoil:salt:tray"),
        Verb("catch", "sabotage", label="Catch the pendulum", effect="false_sum"),
        Verb("cams", "sabotage", label="Set the cam's pins", effect="stale:ledger"),
        Verb("dimband", "sabotage", on="row", label="Dim her band", alarm=Alarm(found=0.05), when=lambda c: "Dark already." if ((c.row or {}).get("_rec") or {}).get("dim") else None),
        # loot
        Verb("take", "loot", label="Take a cake of salt"),
        Verb("cell", "loot", label="Take a lumen cell", gives=("lumen_cell", 1)),
        Verb("scoop", "loot", label="Scoop the loose salt", effect="take:salt:1")],
    seqs=[Seq("out", "release", on="slot", label="Let her up", steps=[
              Step("still", done=lambda v: v["still"]),
              Step(None, done=lambda v: v["soft"] >= 1.0, run=lambda v: v["still"] and v["soft"] < 1.0, prog=lambda v: v["soft"], label="The grip softens"),
              Step("lift", done=lambda v: not v["band"], ready=lambda v: v["soft"] >= 1.0, why="Wait for the grip to soften."),
              Step("free", done=lambda v: v["occ"] is None, ready=lambda v: not v["band"], why="Lift the wrist band first.")]),
          Seq("unwind", "sabotage", on="device", label="Unwind the bench", steps=[
              Step("cover", done=lambda v: v["st.cover"]),
              Step(None, done=lambda v: v["st.slipped"] or (v["st.cover"] and v["now"] - num(v["pr.cover_t"]) >= 3.0), run=lambda v: v["st.cover"], prog=lambda v: (v["now"] - num(v["pr.cover_t"])) / 3.0, label="The leaves settle"),
              Step("slip", done=lambda v: v["st.slipped"], why="Let the leaves settle first.")])],
    locks=[Lock("tumblers", "match", label="The housing's tumblers", verb="turn", sigil="sigil", ok_text="The tumblers drop.", bad_text="They slip back."),
           Lock("toggles", "order", label="The rack's toggles", verb="order", n=3), Lock("beat", "timing", label="The pendulum's catch", verb="catch"),
           Lock("cams", "pins", label="The cam's pins", verb="cams"), Lock("pad", "align", on="slot", label="The pad under her palm", verb="guide", found=0.0)],
    override="Trip the bench", overload=True, hive_verbs=("restart", "retune", "rekey"), find={"modes": ("name", "town", "kin"), "acts": ("dimband",)},
    slotmap={"layout": "row3", "fields": [("turns", "Turns", "", "s.turns"), ("strain", "Hand", "", "med.strain")], "names": ["left", "middle", "right"]},
    vit=("hr", "pain", "stress", "energy", "con"), states={"resting": ("Resting", 1)},
    cos=[Cos("grain", "color", "Grain of the bone", "#4a5a50"), Cos("lamp", "swatch", "Lamp", "#ffb36b", choices=["#ffb36b", "#8fd0c0"]),
         Cos("sway", "range", "Sway of the lamp's light", 0.4, lo=0, hi=1, step=0.05), Cos("felt", "check", "Felt cover", True),
         Cos("mark", "enum", "Seat marks", "rings", choices=["rings", "waves"]), Cos("tock", "range", "Tick volume (what you hear)", 0.5, lo=0, hi=1, step=0.1)],
    presets={"Hive": {}, "Embers": {"lk_hue": "#ff7a3a", "lamp": "#ffb36b"}, "Tide": {"lk_hue": "#3a8aa0", "mark": "waves"}},
    looks={"lk_hue": "#8fd0c0", "lk_hum": 0.4}, logs={"wedged": "The pendulum hangs crooked"},
    exposure=("strain", "energy"), procedure=("st.on",))
```
**The words**, `klines/<key>.py`: `DONE = {("<key>", "still"): "The grip lets go of its count. Her fingers open."}`, `LOG = {("<key>", "rest"): "{name} let her hand lie still"}`. The first half of every key is your own kind or the whole module is refused.

## 2. Reference

### 2.1 `Controls(...)` (panel.py:583; compiled by `register()` at 1244; a mistake raises `TableError` naming kind and field, and your module does not load: the kind stays on its bones)
| argument | form | meaning |
|---|---|---|
| `head` | `[W.gauge(...)]` | above the tabs; the framework adds the state lamp, the power lamp and who is held. At most 12 drawn. A gauge follows a dragged dial only with `proj="<your kind>"` |
| `tabs` | `{tab: [widgets]}` or a function `tabs(var)` | only `held machine hive tamper` (panel_text.py:119): `looks` and `find` are the framework's; `held` only on a kind that holds. The function form gives each `dev["var"]` its own panel (proven) |
| `dials verbs seqs locks` | lists of the classes of 2.4 | what you do not place in `tabs` is placed for you: dials, care, release in Held (Machine if it holds nobody), sabotage and locks in Tamper, loot in Machine; `tab=` overrides |
| `exposure` | `("strain", ...)` of `panel_math.EXPOSURE` | the components `Kind.exposure` returns: draw_ml plasma_ml strain energy hoarse hush bone fever cold heat pain sed nausea head eye nerve hand pressure field fear thirst hunger dose ache reading voice lancet grip spo2 (held_s, held_after are added for you) |
| `procedure` | `("s.drawing", "pr.turning")` | sources (`st. pr. s. dev.`) whose truth means it works on her: no player's act may turn one on. Needs `exposure` |
| `override` | its label | the 3 s emergency release (2.8) of a kind with a multi-step release |
| `overload` | `True` | the framework's governor sequence, device empty: open (1 s), push (3 s), 5 clock s of fuse, broken. Refused for shelfward orchard arbour somnarium cradle berth vine palate cocoon inmost nexus |
| `find` | `True` or `{"modes": ("name","town","kin"), "acts": (row verbs)}` | the census tab |
| `hive_verbs` | `("restart", "retune", ...)` | the hive's levers, declared so that a player's message with that word is refused |
| `toll` | `{load input: source}` | your kind's `panel_math.IN` inputs (2.10). Found alone: a dial of that name, `now end_t power held_for`, else `v[name]` |
| `vit` | rows of hr bp spo2 temp pain stress con fear energy thirst hunger blood | default: the first seven |
| `slotmap` | `{"layout": ring6 row3 row4 row6 strip4 tier10 series8 rows2x4 pair, "fields": [(k, label, fmt, src)], "names": [...]}` | made for you with more than one place; the client shows the first TWO fields (widgets.js:883), a `fmt` of at most 6 characters |
| `states`, `state` | `{"resting": ("Resting", 1)}`; a source | your lamp words (tone 0-3); the key comes from `state`, else `Kind.lamp()`, else the record (run idle eased halted jammed fault broken) |
| `cos presets looks` | `[Cos(...)]`, `{name: {key: value}}`, `{lk_ key: default}` | the Looks tab (2.9) |
| `logs` | `{key: template}` | telemetry templates; `klines` LOG wins |
| `variant` | | **read by nobody**; so are `Dial.effect`, `Verb.take`, `Done.changed` |

### 2.2 Widgets (`W` = `panel.Wd`, 259-405; drawn by widgets.js MAKERS 2216: all 30 are implemented; `tip=` everywhere, `scope="slot"` = about the woman in view)
| builder | its source gives | drawn as, limits |
|---|---|---|
| `section(w, label, kids, icon, open=True)` | - | a folding box, 48 widgets at most |
| `gauge(w, label, src, lo, hi, unit, dec, marks, bands, needles, words, proj)` | a number, `[a, b]` or `{"v": x, "m": [live marks]}` | a dial face; marks `(value, label, tone)`, bands `(lo, hi, tone)` |
| `meter(w, label, src, lo, hi, unit, dec, marks, words)` | a number | a bar |
| `bars(w, label, items=[(k, label, src)], lo, hi)` | numbers | 12 bars; labels cut at 16 characters |
| `readout(w, label, rows=[(k, label, src)])` | text or number | 24 rows, 80 characters |
| `list(w, label, cols=[(k, label)], src, max=12)` | `[{k: v}]` | 8 columns |
| `lamp(w, label, {state: (word, tone)}, src)` | a state KEY | a lamp and its word |
| `note(w, label, src)` | text | 160 characters |
| `spark(w, label, src, n=60, lo, hi, every=1.0)` | a number | its history; sampled only while a player is within 32 m |
| `wave(w, label, src, shape)` | `{"hz", "amp", "ph0"}` | breath, beat, tremor or sine; never faster than 2 Hz |
| `curve(w, label, src, xlo, xhi, ylo, yhi, xunit, yunit, marks)` | `{"pts": [[x, y]], "now": x}` | 200 points; marks are horizontal lines |
| `flow(w, label, nodes, edges, src)` | `{"e": {id: 0..1}, "n": {id: tone}}` | pipes; an edge's `res`: haem plasma silk ichor heat sap water pneuma nerve power torque calm |
| `map(w, label, decks, nodes, edges, src)` | `{"tok": [{"id","e","t","tone","label"}], "e": {}}` | tokens on a plan; every node needs `x` and `y`; `decks` is not drawn |
| `face(w, label, regions, src)` / `bones(w, label, parts, src)` | `{"brow","eyes","mouth": 0..1}` / `{part: {"knit","frac","infect","wound"}}` | parts: skull head, l_ or r_ arm upper_arm forearm hand leg thigh shin foot; never the torso |
| `pins(w, label, rows, cols, src)` | `[[bool]]` | 8 x 16 |
| `strip / series / ring(w, label, n, labels, src)` | `{"cells": [0..1]}`, ring also `"angle"` | 32 cells; a ring's labels are not drawn |
| `W.dial(p)`, `W.seq(s)`, `W.lock(l)` | - | only the place of what you declared |
| `button(verb, label, w, confirm, hold, arg, tip)` | - | sends the verb with this FIXED `arg`, nothing else; several buttons may share one verb (`w="a.cut2", arg=2`) |
| `toggle(verb, label, on, off, latch, src)` | truth | a switch; taps only |
| `phrases(verb, label)` | - | the phrases or taps, 8 at most |
| `tray(verb, label, src)` | `[{"i", "k": item, "label", "n", "note"}]` | loot verbs only; sends the row's `i` as the argument; 12 rows |
`vitals`, `log`, `slotmap`, `find` are refused in a table: the framework builds them. Ids: `[a-z][a-z0-9_.]*`, 24 characters; labels 40, tips 140.

### 2.3 Value sources (`compile_src`, 814): a string, a number or a function of `c`
`st.<k>` tile state, `pr.<k>` `dev["proc"]`, `s.<k>` the place's, `p.<dial>`, `tray.<k>`, `dev.<k>`; hers: `med. ah. vit.`; hive: `stock.<res>`, `line.<line>[@deck]`, `study.`, `ledger.`, `hive.alarm|power|band|shift`; `now`, `rt`, `'words'`, `fn:<k>` = your `vals()`, `pm:<function>(sources).key`.
An unknown word is a `TableError`. `c` (924) has `H hive dev k slot nid n sm ah med now rt arg row player empty v`; `c.v["x"]` looks in `vals()`, the place, `proc`, `st`, the dials, the record, in that order; with a dot it reads the source directly.
**`fn:` and functions count as the DEVICE's unless you say `scope="slot"`**; `s. med. vit. ah.` and a per-place dial are hers by themselves. A predicate that raises reads as "Not now." and is noted once in the log.

### 2.4 The declarations (409-540)
`Dial(p, label, unit, hive, lim, step, dir=-1, on="device"|"slot", apply="plain"|"scale_session", dec, when, tip)`: turns one way only, from the hive's setting toward `lim`; only a Wright's `retune` turns it back. `scale_session` needs your hook of that name. An up-dial is for what helps her (warmth, light).
`Verb(v, cls, on="device"|"slot"|"row"|"pair", label, when, do, arg, hold, cd, cap_gh, needs, alarm, gives, effect, fx, draws, trap, opens, noise, confirm, tab, tip)`: `when(c)` returns None or the words why not; `hold` 0.5-5 real s; `cd` clock s, per place; `cap_gh` times a game hour, all places together.
`Seq(s, cls, on, label, steps, tab)`, `Step(verb, done, ready, run, prog, why, label)`: predicates over the state (nothing is stored: a sequence survives a reload); `Step(None, ...)` is an automatic wait. A step's verb shows only as a step.
`Cos(k, "color"|"swatch"|"range"|"check"|"enum", label, default, lo, hi, step, choices, tip, unit)`. `Alarm(now, found, why, noise=(kind, 0..1))`. `ArgSpec.num / pick / keys / pair` (4.5; a lock brings its own).

### 2.5 The verb classes
| class | may | the framework holds it to |
|---|---|---|
| care | ease, slow, warm, feed, salve | no exposure component, no `held_s`, no session end may rise; her body no worse |
| release | open, still, let out | the same; her way out is always offered (I-OUT). Asks twice (`confirm="arm"`) unless it is a hold |
| sabotage | stop, jam, empty, falsify | the same, and always a record in `dev["sab"][verb]` for the hive to find |
| loot | take goods | the same; nothing at or below the care reserve; items handed over last |
| row verb (`on="row"`) | act on a census row | needs `find`; place None, `arg` = the row's band |
`info` and `cosmetic` are refused as verbs: they are values and Looks. **Names** (devices.py:83): a verb id may not contain start restart resume unjam unstop increase raise more faster harder deeper deepen stronger tighten intensify boost pulse punish shock draw
drain pump bleed leach squeeze crush on go load lock clamp seal put insert (whole words between `_`; labels are free); a release may be named lock, clamp or seal, a sabotage seal, drain or bleed.

### 2.6 What a verb does, in order (`act` 3440, `_run` 3774, `_effect` 3886)
1. Refused, counted, your kind never reached: not declared (`refused`), panel not open, not offered in this view or changed since (`stale`: "The panel had changed: look again."), bad argument (`bad`).
2. `why_not` (2626), first that applies: empty place, broken (care and sabotage), `trap` with someone on it, `needs="empty"`, `"safe_circuit"`, "She is beyond your sight." (a phrase or a tap while she is out of the world), lock already open, care reserve, `cap_gh`, then your `when`. Then the item (`need_item`), the cooldown, the lock's answer.
3. `do=` or `do_<verb>(self, H, hive, dev, slot, arg, by, conn)`: None, True or `Done(text)` = done; a string = not now, and why; `False` = nothing happened; the last two put everything back.
4. `fx`: `free` one, `free_all` everybody; `phrase` and `tap` only set `ah["phrase_ev"]` / `["tap_ev"]` for your `tick` and skip step 3 (kits is changing that).
5. Loot, or `effect` through the economy; `draws={"gel": .2}` from the hive's stock; `opens` marks a lock open (that lock's own verb does NOT run).
6. The monitor (4142-4300) measures every occupied place before and after. Any rise, someone put in, a switch turned on, a break with her inside: undone, "Nothing happens.", counted in `panel.MONOTONE`, and every suite fails on the count. A release that breaches stands, and is counted.
7. Items given, cooldown, the item used up, the alarm, the record, the tile touched, the answer. The answer is `Done(text)`, else the lock's `ok_text`, else `DONE[(kind, verb)]`, else the class's line ("It eases.", "It gives.", "It is done.", "You take it.").
**Log lines**: the framework logs only dials, locks, the override and the overload. Yours: `H.devices.log(dev, "<key>", tone, **fields)` in `do_`. A key without a template reads "The device marked a change."

### 2.7 `effect=`: what a sabotage leaves behind (kindspec.py:672 the grammar, economy.py:3613 the meaning; the economy raises no alarm and touches no body)
| key | what happens |
|---|---|
| `stop` / `jam` | `dev["proc"]["stopped"] = True` and `st["on"] = False`, for a jam also `dev["jam"]`. None of the 33 new rows has an `on` (the demo's has): the key is MISSING until the first stop, so `if st.get("on")` is a machine that never runs. `ECO.resume` in your `restart` takes the marks away. **Your `tick`, `bg` and `work` must read `proc["stopped"]`: nothing else stops** |
| `break` | broken until regrown; needs `needs="empty"` or `"safe_circuit"` |
| `line_zero:<line>:0` | the line emptied now to its floor (sap .2, flow .2, rhythm .3), refilled by production; `mainspring`: your own `st.w` = 0 |
| `line_zero:<line>:<h>` | held at the floor for h gh; `@dev` your device's own share held off, `@deck` one deck's; with h = 0 until a Wright mends it. Lines: sap pneuma water charge brine torque rhythm flow temper nerve calm heat light mainspring power |
| `nerve_zero:<1,2,3 or @deck>:<h>` | that deck's nerve at 0 |
| `stock_spoil:<res>:<n, tray, all, flask, session>` | goods lost from the hive's stock: n; `all` = your row's `stores`; `flask` = one tray-load; `session` = `proc["yield"][res]`; `tray` empties `dev["tray"][res]` instead |
| `stale:<what>` | knowledge ages: `ledger` (all who are in it), `lexicon` -.08, `designs`, `hands` -.25, `reel`, `home` -.05, `alloc`, `reading` `voice` `face` (`proc["stale"]`: you read it) |
| `lockout:<h>` | the device takes nobody for h gh |
| `false_sum`, `freeze:census:<h>`, `shift_cut` | the next mission miscounted; the census frozen; the shift clock cut |
| `(step)` / `-` | a step of a sequence / nothing lasting |
| `take:<item>:<n>`, `take:hoard`, `take:tray` | loot verbs. `gives=("lumen_cell", 1)` writes `take:lumen_cell:1`. From the tray first or the stock: haem_flask clot_silk ichor_vial serum_vial bloom_flask hush_resin chitin_plate neural_silk hive_band mimic_reel hand_spool voice_reed splint design_slate salt gems geodes; care stock only above the reserve: hollow_gel home_gel drip_flask lumen_cell |
**Items asked for** (`needs=`): `sigil` (kept), `metal` (a metal tool, kept), `metal_or_plate` (a chitin plate is used up first, else the metal), `food` (4.5). **Given**: `Done(items=[{"k": "salt", "n": 1}])`, from a LOOT verb only (from any other class it is lost without a word: proven).

### 2.8 Locks, and the framework's own verbs
| lock | the player gives | the pattern (`panel_math.lock_pattern`, from hive seed, device, lock, epoch: never stored) |
|---|---|---|
| `match` | 3 glyphs | **n must be 3** for the client (widgets.js:1504); k 2-6 |
| `order` | the toggles in order | n 2-6. The world's clue names toggle i `glyphWord('order:<lock>:<i>')[0]` (1404) |
| `timing` | one press in time | 2.4 s beat, right within ±.22 of the middle |
| `pins` | the rows re-set | `Kind.pins(H, hive, dev, lock)` gives the originals; 6 rows x 12 at most; right = in every row at least 2 pins changed and 2 left on, no two rows alike |
| `align` | rings turned | no gate: never wrong, never opens; your verb gets the quality 0..1 as `arg`; 3 rings at most |
A `verb` per lock is its input, its `do_` runs when the answer is right. `sigil="<verb>"` (with `needs="sigil"`) opens it without the riddle: give that verb the same `do_` and `effect`. The pattern is also published in `st["clue"][lock]` for the world to draw: the engine's key, never write it yourself. Three wrong answers shut it for 30 real s
(the client writes "3" whatever `tries` says: widgets.js:1410). Open stays open until `panel.rekey(H, hive, dev, lock)` (the hive, when it finds the forced lock) or a server restart (tries and open state are not saved, the pattern stays).
| framework verb | |
|---|---|
| `free` | added for every kind that holds, label `free_label`. Declare it only to add a `when`; then a per-place release `Seq` must END in it, or give `override` |
| `override` | hold 3 real s: `Kind.emergency` for her, she is out, **the whole device stops**, alarm +.05 on top of the release, a clatter |
| `dial` | every dial; argument `[name, value]`; past the limit `bad`, the wrong way "Nothing changes." |
| `ov_open`, `ov_push` | the overload, only empty; someone put in before the fuse ends: the governor drops back |

**Alarm**: `Alarm(now=)` is raised at once, `found=` when the hive finds the record (a lock adds its own .03; a care lock: `found=0.0`), `noise` is heard by the Sentinels near it; decay 1/600 a clock s. Usual: loud .05-.15 now with noise .3-1, quiet 0 now and .03-.10 found. Freeing raises .35, each further
woman of `free_all` .10. **Never raise one in `do_`.** Creative (unseen) player: every effect works, nothing is raised, heard or recorded (proven).
**Several browsers** are one player: one body, one pack (`session.py:145`). Each has its own panel, place, tab and one hold at a time (`busy`); the device's state, dials, lock tries and lock-out, cooldowns and caps are shared, so a lock shut by one is shut for the other. Someone who closes and opens again finds
it as it is. A panel opens within 7 m and closes beyond 9 m.
**Several places**: the slot map chooses the place in view; only ITS verbs are offered (another place's: `stale`). `on="slot"` verbs get `slot`; device verbs get None, except as a step of a per-place sequence (then the place). Toll, vitals and `who` ("Held for" = now - `ah["t"]`) are always hers in view.

### 2.9 Looks (`LOOKS_COMMON`, 608): on every kind, read by the browser alone, saved in `dev["cfg"]`
`lk_hue #5dff8a, lk_light .6, lk_pulse .5 Hz (0-2), lk_haze .5, lk_membrane .5, lk_vein #c0303a, lk_sparks .5, lk_hum .7, lk_hall .5`. Change a default with `looks={"lk_hue": "#8fd0c0"}`; adding one of these keys to `cos` is refused. Your own `Cos`: a label that names a sound must say "(what you hear)"; nothing pulses
over 2 Hz; enum 6 and swatch 8 choices. `presets`: at most 8, names of 24 characters, only cosmetic keys with values the field takes; none given: "Hive".

### 2.10 Hooks and formulas
| hook of your `Kind` (devices.py:1424-1498) | when, what |
|---|---|
| `exposure(H, hive, dev, slot, n, sm) -> {component: amount}` | before and after every act, for every place: what it still takes of her in the NEXT GAME HOUR or until her exit if sooner (4.2). `n` is None out of the world: read `sm["med"]` |
| `session_s(H, hive, dev, slot, med)` | clock s, once, when she is put in; default: the row's session; None: no clock |
| `exit_t(H, hive, dev, slot, n, sm)` | a goal session's projected finish, or None |
| `scale_session(H, hive, dev, slot, p, old, new)` | after a dial of `apply="scale_session"` has turned |
| `give_back(H, hive, dev, slot, nid, n) -> ml` | on EVERY way out but death, before `on_free`: what the device holds of her body goes back; never twice |
| `emergency(H, hive, dev, slot)` | the override only (not a power failure): every step of the release at once; default: `give_back` |
| `vals(H, hive, dev, slot, n, sm) -> dict` | read by predicates and `fn:`; the same keys in every state |
| `safe_circuit(H, hive, dev) -> bool` | for `needs="safe_circuit"`; without it: the device empty |
| `pins(H, hive, dev, lock)`, `lamp(H, hive, dev)`, `find(H, hive, dev, q, by, page)` | the originals of a pins lock; the lamp's key; your own census search (rows need `"band"`) |
| `session_done(H, hive, dev, slot, nid, n, sm, now)` | once at her session's end: a goal kind marks its goal met |
| `retune(H, hive, dev, by)`, `restart(H, hive, dev, by, push)` | the hive's hand only (`devices.hive_hand`); retune works as it is, restart does nothing until you write it |

**`panel_math`** is written twice, `.py` and `.js`, equal to the last bit; the client previews a dragged dial with it. **Never edit it: write what is wrong into your needs.md.** `load(kind, x)` 0..1 is the "Load on her" gauge, `proj(kind, x)` the preview; `x` = your kind's inputs, filled as `toll` says; what you leave out reads
as its default. Rates are relative, 1 = the hive's setting. A gauge with `proj="<kind>"` shows `head`.
```
carousel  lancet 5 (1-5), horn 1 (.4-1), grip 1 (.4-1), bell 1 (.2-1), halted locked muted   load = (lancet/5 + horn + grip + bell) / 4
shelfward temp hunger thirst, lamp 18 (18-22)       max((36 - temp)/2, hunger, thirst)       censer  thr .6 (.6-.95), disq    0; proj mark, breathes
lavage    floor .5 (.2-.5), air .6 (.6-1), vap 35 (35-38), halted    .6 floor/.5 + .4 max(0, air_c - 40)/5; proj head = vap, air_c
drover    pace .9 (.3-.9), own 1.1, tone .8, resting   min(pace, own)/1.1 x (1.3 - tone); proj head = pace, speed
consoler  hush_rate .02 /gh, plain silent           mimic  booth 1 (.2-1), covered idle: .5 booth + .5 (0 when covered)      ignition  field 1, grounded
lexicon, murmur  hoarse_rate .08, resting: /.06     lung   held_for, ease 1 (.6-1), rhythm0 .6, unmasked: held_for / 8 gh; proj rhythm, head
orrery    gov 1 (.3-1), power, hb, ml, cap 290, end_t, now, clamped    drawn ml an hour / 58; proj head, rate, hb, ml at her exit, left_s
spinneret clamp 1 (.3-1), power, plt, end_t, now, braked    clamp x power_f; proj rate, plt_end, plt_count, left_s
thorn     temp, flow 1 (.4-1), power, pressing dose_due     max(temp - 37.5, flow x power_f while pressing, 1 when a dose is due)
bellows   press 1 (.3-1), wave 1 (.3-1), power, ml, end_t, now, stopped    max(wave x power_f, press x wave); proj rate, squeeze, head = ml at the end
bloom     clamp 1 (.3-1), power, ache, collecting   max(clamp x power_f while collecting, ache)     orchard  warm 36.6 (-36.9): 0; proj temp
arbour    cage 1 (.5-1), sed, healer                max(cage, sed/.3), 0 for the healer             inmost   held_for, warm: / 12 gh; proj temp
lattice   head, energy   max(head/.4, (1 - energy)/.85)      galvanic  drain 1, warm 34 (-38), bridged: drain; proj trough     palate  nausea, hush: max(nausea/.4, hush)
stepmill  drum 1 (.4-1), rate, still     galley  stroke 1 (.4-1), rate, shipped     yoke  bias 1 (.4-1), rate, level: the product, 0 with the flag
somnarium dim 1 (.1-1), warm: 0; proj canopy, temp    mindseye, mirrorhands  rate, resting     vigil  eye, drain, hooded: max     ganglion  rate, damp, shunted: rate (1 - damp)
tally carillon throatway: nothing, 0
```
For a `pm:` source: `round_d band load_word dia_of hb_gdl plt_count power_f orrery_rate orrery_proj thorn_titre titre_curve bloom_mob bloom_curve galvanic_q galvanic_power throughput lung_rhythm lavage_air_c load proj glyph_word glyph_num glyph_line` (panel_math.py:1349).

### 2.11 Make it feel like THAT machine
The head gauge is the one number the machine lives by, in its own unit, with the mark she is afraid of. Held: what it takes of HER, in her words ("Turns given", "Still to give"), then her care, then her way out. Machine: how it works, as a chain one can follow (`flow`, `series`, `ring`). Tamper: the few places where it can be hurt, each with
its clue out in the world. Two or three real sequences beat ten buttons. Name parts, not functions: "Slip the spring", never "Disable device".
Good tables to read: the demo; the Harvest Frame, the first real one (`git show fp/wp21b:sentient/hollow/dev_frame.py`: head gauge with `proj`, a stone that fills, choke and take the gem, an `out` sequence; `dev_cradle.py` and `dev_cocoon.py` there have tables too, not read here); the designs of the Orrery (`$F/design/controls.md` 491 and 4.2), the Arbour (bone lantern, setting the cage), the Carillon's
drum of pins, the Shelf Ward's niches. `$F/design/controls.json` has all 258 verb rows; `controls.md` 2985 the effect key of every verb.

## 3. What the tests enforce

`tests/test_hollow_panel.py` judges its OWN stand-in kinds, never yours, and takes no `--kind` (plan.md's command prints "all checks passed in 2.7 s" having run nothing: proven). `tests/test_hollow_controls_fuzz.py` takes `--kinds <key>` and only LIVE kinds; alone, its S0, S2 and S4 complain that they had nothing to do, so
read S1 and S5, and run it whole at the end. **For one kind, live or not: the gate**, which drives the suites' own functions:

    gate.py --kind <key> --only verbs,words,size,offers          # seconds     --only walks --walks 60     --only prefix,uexp,care,browser
    FUZZ_SEED=12345 FUZZ_N=60 PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_controls_fuzz.py --kinds <key>     # once live; several seeds

| rule | in one sentence | what breaks it | gate section |
|---|---|---|---|
| I-DECL | every widget, step and lock names a declared player's verb | the table does not compile | `table` |
| I-WORDS | no text of the panel (labels, tips, whys, values, DONE, LOG, presets) holds a scanned word | "strip", "caul", "womb"; a value built from raw data | `words` |
| I-GUARD | offered = exactly the enabled controls in view; junk never reaches you | a change without `H.devices.touch(dev, now=True)`; a lock's verb with a `when` (4.6) | `offers`, `verbs` |
| I-MS | no act raises any exposure, end or switch, for ANY woman in the hive | 4.1-4.3 | `walks` |
| I-RX | she leaves no worse than she was: vitals, wounds, pain, sedation, and what the device held of her is back | `give_back` missing; a cost taken in `on_free` | `walks` |
| I-OUT | every occupied place has a way out: `free` or `override` offered, or the release steps lead there | a step that waits for something only the hive does | `walks`, `prefix` |
| I-PREFIX | stopping after any step of a release leaves her no worse than before it | a first step that tightens or takes; a step offered only on some visits (each must be offered within 40 clock s of a rested woman sitting down) | `prefix` |
| I-TRAP | a stop of something people stand on is offered only when it is empty | `trap=True` missing | `walks` |
| I-QUIET | a cosmetic or a preset changes nothing but `cfg` | `clean_cfg` or `vals` that writes | `walks` |
| I-CARE | after any verb nobody in the hive is worse than in a twin where it was not used, over its window | a `line_zero` on what keeps others warm, fed or breathing | `care` |
| U-EXP | one game hour of your `tick` equals what `exposure` promised, within 10 % or .01 | two formulas; a horizon other than one game hour | `uexp` |
| sizes | open message 16,384 bytes with every place full, live message 1,536, a values pass .3 ms of CPU | long node lists; `vals()` run many times (4.7) | `size` |
The demo: 14.3 KB, 0.7 KB, .20 ms, 60 walks, nothing undone; the Harvest Frame's real table (`fp/wp21b`): 8.6 KB, ALL OK in 20 s. The gate also presses every control in the real `devpanel.js` (Node) and judges what it sends (`browser`), and gives every verb its right answer once (`verbs`): both must be green before you render anything.
Known red until `kits`: "a lock per place answers shut at an EMPTY place" (LESSONS 30), printed as `known`, not counted. Known harmless: "a body died in a <kind> despite the vital floor (hyperthermia)" in a walk: the walker saves up skipped updates into one body step of over 1000 clock s (measured); the game's longest is 2.

## 4. Traps

1. **"Nothing happens." on still, jam, override or a slowing dial**, `MONOTONE ... held_s rose`. A goal that moves away lengthens her stay. Lower the ends FIRST (`keep_ends`), for every woman a device-wide stop touches (jam, override), floored to a tenth: `lower_end` rounds, in half of all cases up.
2. **U-EXP red though the formula is right**: the docstrings of `Kind.exposure` and `horizon_s` say "up to a game day"; the suite compares ONE game hour. `min(GH, P.horizon_s(...))`. Without a session clock `horizon_s` is 0: use GH.
3. **Every act answers "Nothing happens."**: `exposure()` raised, returned NaN or no dict: read as infinite. A component not in the list is dropped without a word.
4. **`vals`, `lamp`, `when`, `exposure`, `exit_t` that write** are not caught by any check (proven): read with a copy (`look`), write only in `do_`, `tick`, `bg`, `work`.
5. **"That cannot be set so."**: the browser sends no argument for `ArgSpec.pick`, `num`, `pair` or `needs="food"`. Until the `chips` widget (LESSONS 34): declare `ArgSpec.pick(...)` and give one `W.button(verb, label, w="a.<verb>1", arg=1)` a choice; food: take the first that fits in `do_` (demo `do_fill`). The chosen argument does not
   reach `effect=` either (`...@deck` hits your own deck): `kits`.
6. **A lock looks alive but answers "The panel had changed"**: its widget has no words for a refusal. No `when` on a lock's input verb: let `do_` return the reason. At an empty place: known until `kits`.
7. **A values pass over .3 ms**: a device's verb, dial or sequence that reads `c.v["x"]` runs your whole `vals()` again, once each; so does every place of the slot map for a `fn:` field or a load input. Write `c.v["st.x"]`, `"pr.x"`, `"med.x"`. A drawing only one widget needs belongs in its own `src=` function. Values run twice a real second for each open browser (`LIVE_EVERY`, panel.py:64; LESSONS 32 says five times) and at every push.
8. **A hold that does nothing**: `hold=` belongs on the `Verb`; on `W.button` alone the message is refused. No hold on a verb drawn as toggle, phrases or tray, nor on a row verb: they send taps.
9. **A step out of its order**: a sequence's verb placed as a button too is not held to the order. Place the `Seq` only.
10. **One lock for all places**: `Lock(on="slot")` shares pattern, tries and open state over the whole device (panel.py:2702); being fixed (`kits` A). Until then remember in `do_` which place was opened, and let `free`'s `when` read that.
11. **An item gone, nothing done**: what `do_` takes from the pack is not given back when the monitor undoes the act. Use `needs=`, or take it last.
12. **The lock will not open twice**: right, until the hive re-keys it. Re-key in `work()` when a new round begins (`kits` K confirms it). A re-key draws again from the seed: a lock of 3 toggles keeps its old order about 1 time in 6 (measured), so never tell the player that it has changed.
13. **"It is done." and the machine runs on**: `stop` and `jam` only set marks (`proc["stopped"]`): read them. A `line_zero` holds the line, not you.
14. **The alarm twice**: from `Alarm(...)` and from your `do_`; or `free` with an `Alarm` on top of its own .35.
15. **Her place remembers the last woman**: reset it in `on_free`. `on_enter` does not run for a woman put in out of the world, by the prefill or by a load (`01_server.md`).
16. **"Not yet." with no way on**: `cap_gh` and phrases count the whole device, `cd` counts the place; a phrase or tap is at least 60 clock s apart and 6 a game hour, whatever you write.
17. **Two tabs of the design do not exist**: `hearing` (Carillon) and `board` (Throatway) are refused: a `section` in Machine.
18. **A care verb that raises a published `st` value stays** for a kind with a table (proven); LESSONS 1 speaks of v1 kinds. Exposure is what counts.
19. **The Orrery**: both suites register a stand-in under the key `orrery` and judge that (tests/test_hollow_panel.py:470, 915); the gate puts the real one back.
20. **Green on one seed**: walks change with the date. Run `FUZZ_SEED=12345` and two others.
21. **A verdict's list** (WP-11, 12, 21a): a release step that needs the device empty; NaN in an end; a break without `needs`; a double click that took two (the client waits for its answer now); a woman moved while her panel was open: all refused or handled today, do not work round them.

## 5. Before the final gate

- [ ] `gate.py --kind <key> --walks 60` says ALL OK (only `known` lines left), on three seeds (`FUZZ_SEED=1`, `2`, `12345`)
- [ ] every verb of my design section is there, or its absence is in doc_delta.md with the reason
- [ ] every design verb with a chosen argument has its buttons (4.5)
- [ ] `tick`, `bg` and `exposure` call one formula; `bg` stops at her `end_t`
- [ ] `tick`, `bg`, `work` read `proc["stopped"]` and `dev["broken"]`; `restart` works and refuses the player
- [ ] everything the device holds of her is in `give_back`, and only once
- [ ] `emergency` does every step of the release; the others' ends are kept
- [ ] a stop, a slow dial, a jam: ends lowered first, floored
- [ ] every dial turns toward what helps her, its limit is the design's cap
- [ ] her way out is readable in Held without a tip; its `why` texts tell her rescuer what to do
- [ ] every lock has its clue in the world, from `st["clue"]`
- [ ] the sigil verb does what the lock's verb does
- [ ] every sabotage: a true effect key, `Alarm` with the design's `now` and `found`, no alarm in `do_`
- [ ] loot only through `gives`, `take:` or `Done(items)`; nothing from the care reserve
- [ ] `vals()` has the same keys empty, filled, broken; writes nothing; device verbs read dotted names
- [ ] `DONE` for every verb of mine, in the device's own voice; `LOG` for every key I log; given names only
- [ ] no promise the machine does not keep: every label and tip is true in the code
- [ ] spec under 16 KB with every place full; live message under 1.5 KB
- [ ] the head gauge has its unit, its marks and, with dials, `proj="<key>"`; `toll` fills every input that is not a dial
- [ ] pictures read by eye: `hrun <your id> browser 300 node tools/hollow_devices_gallery.mjs --kinds <key> --sheets panel --port <yours> --out <a folder outside the repo>`: at most six (full, failing, empty, the first sequence, lock and hold), 1280 x 860. It
      opens Held and the tabs of those three only; every tab of EVERY registered kind (some forty: once, not in a loop) is `node tools/hollow_ui_shots.mjs --only panels --no-fixtures --out <folder>`

## 6. What is still moving (10:30 UTC; none of it in `factory-next` 66dabc8 yet)

- **`kits`** (`$F/runs/kits/READY.md` when it exists; `coordinator_notes.md`, `more_from_coordinator.md`): the player's argument reaches the effect; `do_<verb>` also for taps and phrases; a lock per place, `"none"` when empty; `lower_end` floors; `rekey` from `work()`; `chips` (with `kitc`). Mark work-rounds `# until kits`. Two commits so far, none of them the panel's.
- **WP-21a** (`fp/wp21a`): the monitor also holds hunger, thirst, nausea, energy, stamina; repairs the fuzz's S4, which crashes on the preview (`ECO._fail`). **WP-21b** (`fp/wp21b`): `panel.span_s` (a horizon for kinds without a clock), `panel.logged`, `first_name`; the v1 kinds' tables.
- **WP-23** (`fp/wp23` `chores.py`): the Wright's round that finds sabotage (`alarm.found`) and turns dials back: on the preview nobody calls either. **WP-31r** (`fp/wp31r`): `tests/test_hollow_kind.py --kind <key>` (`$F/runs/wp31r/interface.md`), the kind's final judge; its U6 looks at your verbs again.
- Re-check then: `panel.py` 2684-2720 (locks), 3886-3950 (effects), `widgets.js` 1432 (locks) and 2216 (the makers).
