# 04 Her mind, her voice, and all the words of a kind

For the rows `mind`, `social`, `amb` of `sentient/hollow/kspec/<key>.py`, the hooks of `dev_<key>.py` that her mind calls, `klines/<key>.py`, and every word anyone reads. Read on `factory-next` f43b66c, re-checked at
66dabc8 (the stubs of the 33 kinds; the registry suite over 47 kinds: trap 2 changed). Everything is **read** (`file:line`; `CM` = `sentient/hollow/captive_mind.py`) or **(run)**: reproduced on the real modules, scripts in `DK/scratch/mind/`. What I could not check says "(unverified)".
`F` = `/tmp/claude-0/s/700943689241/scratchpad/factory`, `DK` = `$F/runs/devkit`, `W` = your worktree. Clock seconds: a game hour is 50, a game day 1200 (`KS.GAME_HOUR`, `KS.GAME_DAY`).

**The ten-minute path**: (1) copy the three files of `DK/demo/mind/tree/sentient/hollow/` over your stubs' empty parts, rename, keep the stub's identity fields; (2) `check_mind.py` until it is green: 1 s of CPU, the only way to run the
words, lines and mind rules on ONE kind (the suites have no option for it; a fixture that holds nobody gets its texts and words checked); (3) write the lines last, with section 3 open; (4) `--share --read` once: which mode swallows the others, how it reads; (5) section 7.

    cd $W && PYTHONDONTWRITEBYTECODE=1 python3 -B $DK/demo/mind/check_mind.py --kind <key> [--draft $F/runs/<id>/draft] [--share] [--read]     # your gate; --draft: files not in the tree yet
    cd $W && PYTHONDONTWRITEBYTECODE=1 python3 -B $DK/demo/mind/run_demo.py [seed]                                                              # the demo itself, 26 checks, 0 failures on 7 seeds

---------------------------------------------------------------------------------------------------------------------

## 1. The skeleton (runs against the real modules)

The made-up kind `demo`, the Metronome Stall: four women side by side on a bench, a hand on each of two plates that rise and fall; the hall's belts run to their beat. Whole files: `DK/demo/mind/tree/`; `mount.py` lays them over a tree
without writing into it; `run_demo.py` proves every mode reached by her own scores, every event through its channel, both flags read (x 0.500 and x 0.200, as the row says), every line and thought drawn, contagion, the first sight.

### 1.1 The row: `mind`, `social`, `amb`

```python
    mind={
        "modes": ("endure", "press", "falter", "skew", "whisper", "panic", "despair"),   # 4-7. A shared name (2.2) brings its signs with it
        "hm": {"press": "work", "falter": "resist", "skew": "defiant"},                  # own mode -> the documented hold.m the browser draws
        "spec": {"press":  (0.0,  0.15, 0.9, (16.0, 25.0), "down", None),                # sg struggle, sa sag, ey eyes, (line gap) | None, gaze, shout
                 "falter": (0.25, 0.1,  1.0, (10.0, 16.0), "up",   None),
                 "skew":   (0.05, 0.05, 1.0, (12.0, 18.0), "down", None)},
        "class": {"falter": "resisting", "skew": "resisting"},                           # [defiant] is NOT resisting unless it is said here
        "scores": "scores", "body_text": "body_text",                                    # names of the Kind's hooks. There is NO key "feel": that hook is found by its name
        "events": {   # word: (forced mode | None, clock s, line key | None, [(emotion, -1..1, why)], (memory, valence, importance) | None)
            "chime":  ("watch", 4.0, "%s.chime", [("surprise", 0.15, "the chime over the bench")], None),        # watch, sag: event-only modes
            "cramp":  ("sag", 6.0, "%s.cramp", [("discomfort", 0.2, "a cramp from wrist to elbow")], None),
            "catch":  ("panic", 3.0, "%s.catch", [("fear", 0.2, "the plates stopped dead under my hands")],
                       ("The plates stopped dead under my hands and the machine listened for whoever had pressed false", -0.55, 0.6)),
            "step":   (None, 0.0, "%s.step", [("affection", 0.08, "a stranger's hands in step with mine")],
                       ("A stranger sat down beside me and our hands fell into step", 0.45, 0.5)),
            "lull":   (None, 0.0, None, [("contentment", 0.05, "the plates lay still a while")], None),          # feelings alone
            "phrase": ("watch", 4.0, "%s.phrase", [("trust", 0.1, "words from outside the walls")], None)},      # the player's fixed words (2.6)
        "will": {"falter": "falter", "skew": "skew"},                                    # mode -> the flag it writes into her hold record
        "reads": {"falter": "her beats x (1 - 0.5 falter)", "skew": "how true the beat runs x (1 - 0.8 skew)"},  # the runner checks this very form
        "readers": {"falter": "Demo.tick", "skew": "Demo.tick"},                         # who reads it: a LIVE kind must name a function for each flag (trap 2)
        "bg": {"falter": 0.15, "skew": 0.05},                                            # out of the world: the flag's constant
        "context": ("strain", "tone"),                                                   # documentation only: the med fields scores() leans on
        "words": {"watch": "watching the lamp over the bench", "sag": "nursing a cramped hand"},                 # words of the EVENT-ONLY modes (klines refuses them)
        "pains": "demo", "persona": "demo",
        "lines": ("enter", "endure", "press", "falter", "skew", "whisper", "panic", "despair", "chime", "cramp", "catch", "step", "phrase"),
    },
    social={"adjacent": "string", "range": 1.6, "channel": None},                        # one bench, seats 1.2 m apart: the next seat, no further
    amb={"sight": True, "adds": ()},                                                     # women in other devices of the hall see it once
```

### 1.2 The device's side

```python
    def tick(self, H, hive, dev, slot, n, ah, dtc, now):          # about once a REAL second; dtc clock seconds; returns event words
        falter = KS.will(ah, "falter", FALTER_BG)                 # one call site a flag, always through kindspec.will
        skew = KS.will(ah, "skew", SKEW_BG)
        ah["beats"] = ah.get("beats", 0.0) + BEATS_H * dtc / KS.GAME_HOUR * (1.0 - FALTER_K * falter)     # resisting always LOWERS the hive's yield
        ev = []
        if now - ah.get("chime_t", now) >= CHIME_S and _ready(H, n, "chime_r", 20.0):                     # a clock AND a floor in real seconds
            ah["chime_t"] = round(now, 1); ev.append("chime")
        if err < 0.5 <= dev["st"]["err"] and _ready(H, n, "catch_r", 30.0): self._all(H, dev, "catch")    # a crossing, never a state; a DEVICE's number crosses in one woman's second: tell every seat
        return ev
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):          # out of the world no mind runs: each flag is its constant
        falter = KS.will(None, "falter", FALTER_BG)

    def scores(self, c, d, cm, now):                              # {mode: score}; about 0..1.2; -1 = out. What you leave out keeps its generic score
        beside = [f for f in c["fel"] if f[1] <= 1.6]             # fellows near: (id, metres, kin or loved, of her town)
        return {"press": 0.35 + 0.3 * c["disciplined"] + 0.2 * c["strain"] - 0.2 * c["Ag"],
                "falter": 0.8 * d["resist"] + 0.3 * c["strain"],
                "skew": 0.6 * d["resist"] + 0.4 * c["will"] + 0.3 * c["intellectual"] - 0.5 * c["F"],
                "whisper": 0.3 + 0.35 * c["outgoing"] + 0.2 * c["kind"] + 0.3 * c["ties"][1] if beside else -1.0}
    def feel(self, H, n, ah, rt, cm, c, now, dt):                 # each real second, before the events: what the procedure does to her feelings
        if c["strain"] > 0.2:                                     # approach(emotion, level, rate, src, why, where, t): toward a level, never past it
            n.mind.approach("discomfort", 0.2 + 0.4 * c["strain"], 0.04, None, "my hands ache and there is no putting them down", n.d.get("hollow_where"), now)
        if rt.get("cm") == "skew":
            cm["hope"] = clamp((cm.get("hope") or 0.0) + 0.002 * dt)      # HER hope (2.7): only code moves it, never an event row
    def body_text(self, n, now):                                  # one or two sentences, second person, what it does to her body NOW; "" for nothing
        return "Your hands ache to the wrists." if (n.d.get("med") or {}).get("strain", 0.0) > 0.2 else "Your hands have learned the beat and go on without you."
```

### 1.3 `klines/<key>.py`: one key of each table (the whole file: 14 keys, 58 pairs, 42 thoughts)

```python
LINES = {"demo.skew": [("One beat late. Just the one. Let them go looking for it.", "One beat late. Just the one. Let the bastards go looking for it."), ...],   # 4+ (plain, strong) TUPLES in a LIST
         "sight.demo": [("One of them is a hair behind the rest. Good for her.", "One of them's a hair behind the rest. Good for her, damn it."), ...]}          # said from another device
THOUGHTS = {"demo.skew": ["If I keep my face empty nobody looks at my hands.", "Every sixth beat. They'll blame the gears.", ...]}                               # the same keys, 3+
PERSONA = "You sit upright on a cold bone bench in a Metronome Stall, the plates of two bronze pads rising under your palms ..."                                  # one paragraph, <= 1200
WORDS = {"endure": "sitting it out at the plates", "skew": "pressing false beats and keeping her face still", ...}                                                # every mode of `modes`
PAINS = "the bar across the bench and the plates that never stop coming up"                                                                                       # a "why" in HER voice, <= 110
DONE = {("demo", "steady"): "The plates slow. Four pairs of shoulders come down."}                                                                                # (key, verb), <= 140
LOG = {("demo", "skew"): "Beat false at place {slot}: {v} in 100. Gears inspected. No fault found."}                                                              # (key, log key), {plain} fields
```

### 1.4 `tests/kinds/<key>.py`: what the runner cannot know from the row (whole file: `DK/demo/mind/tree/tests/kinds/demo.py`)

Run on `fp/wp31r` d01ac2e with `--only U1,U4,U-M,U-W,U7,U9,OWN`: 27 ok, 3 skipped, the one FAIL is "its row is not live"; four seeds. The runner's own 17 scenes reached six of the seven modes and three of the six words; `REACH` brings on the rest.

```python
REACH = {"catch": _spoils, "cramp": _worn, "whisper": _talks, "step": _in_time, "phrase": _heard}    # event word | mode | fx | "verb:<verb>": fn(bed, her, t), called before each second of 90
def _spoils(bed, her, t): her.pin(skew=1.0)                          # bring about the CAUSE, never the answer
def _talks(bed, her, t):                                             # a mode that needs a fellow: put her in, and give the percept by hand at the seats' REAL distance (a bed has no eyes; the
    if t == 0: bed.mate = bed.put("rested")                          # runner's own fellow is seen at 1.8 m, too far for a bench of 1.2 m)
    her.n.percepts = [{"kind": "person", "id": bed.mate.nid, "dist": 1.2, "held": bed.dev["kind"], "taken": bed.hive["id"], "name": "Else"}]
def _in_time(bed, her, t): ...; her.ah["chime_t"] = bed.now - 101.0  # a word on a clock longer than 90 s: move the clock
def _heard(bed, her, t):
    if t == 3: her.n.ahold_rt.setdefault("ev", []).append("phrase")  # the player's words: trap 21
def checks(ctx):                                                     # each flag's factor by your own number, bg's closed form, the machine's one great moment
    ctx.near("falter 1 against 0, her beats", _factor(ctx, "falter", lambda her: her.ah["beats"]), 0.5, rel=0.05)          # two beds, ctx.bed(mind=False), her.pin(falter=0.0 / 1.0), 100 s
    return ctx.results
```

---------------------------------------------------------------------------------------------------------------------

## 2. Reference

### 2.1 `mind`, field by field (`kindspec.py:908-983`; tables built by `CM.load_minds`, 409-470)

| field | form | what it does, and what is NOT checked for you |
|---|---|---|
| `modes` | tuple of lower-case names, 1+ (design: 4-7) | her repertoire. Take shared names where they fit (2.2). Never `talk` (trap 1) |
| `hm` | {mode: one of the 32 `KS.DOC_MODES`} | what the browser draws (`hold.m`). An own name with no `hm` silently shows `endure` (438) |
| `spec` | {mode: (sg, sa, ey, (lo, hi) \| None, gaze \| None, shout \| None)} | sg, sa, ey 0..1; the gap in clock s (`None`: a mode without routine lines). Gaze `alien human dart down up fellow player`, shout `call help`: **any other word is accepted and does nothing**. Left out: the signs of the shared mode of that name, else of the first shared mode with that `hold.m` |
| `class` | {mode: `resisting` \| `urgent` \| `quiet`} | see 2.4. Without it the class comes from the mode's name, then from its `hold.m` (376-389): `resist struggle break silence shield haze` count as resisting, **`defiant` never does** |
| `scores` | the hook's name | 2.5. Without it every mode has its generic score |
| `events` | {word: (mode, secs, line key, feelings, memory)} | 2.6. The line key as `"%s.word"`. Emotion names are not checked, a wrong one is a feeling nobody reads. They are (`life/mind.py:19`): `joy sadness anger fear disgust surprise shame embarrassment affection trust boredom curiosity pride guilt loneliness contentment discomfort anxiety grief gratitude hope` (`jealousy` and `attraction` have no place here). **There is no `relief`, `defiance`, `amusement`** (five drafts had one): `contentment` or `("fear", -0.1, why)`, `anger` or `pride`, `joy` |
| `will` | {mode: flag} | 2.8. Keys must be own modes |
| `reads` | {flag: text} | write the factor as `x (1 - 0.35 falter)`, also a full one (`x (1 - silence)`): the runner's `U-W` plays the same game hour with the flag at 1 and at 0 and wants that ratio, ± .05, in what the row `makes`; if nothing it makes moved, in any number of the device, her hold, med or body. A text without the factor (`x (1 + ...)` too): it only wants something to change |
| `readers` | {flag: "Class.method" or "function"} | the function of your module that reads the flag. **A live kind names every one** (`test_hollow_registry.py`, `factory_shared`, since 66dabc8), and that function's own source holds the literal `will(ah, "<flag>"` or `ah.get("<flag>"` (R-5): not `her.ah`, not a constant for the name, not a helper it calls (run) |
| `bg` | {flag: 0..1} | the constant your `bg()` passes: `KS.will(None, flag, bg)` |
| `context` | names of `KS.MED_DEFAULTS` only: `plasma bone hush strain hoarse voice mark memgap tone hb plt titre dose mob draw_t grade band calls` | documentation: every field of 2.5 is there whatever you write. `loss`, `fear` are not med fields: the import refuses them |
| `words` | {own or event-only mode: words} | panel words; `WORDS` of klines wins over it, but klines refuses event-only modes (522): theirs belong here |
| `pains`, `persona` | a key, your kind's | the name under which klines' `PAINS`, `PERSONA` are kept |
| `body_text` | the hook's name | 2.12 |
| `lines` | the line keys without the prefix | what `test_hollow_lines.py` asks for: a key missing HERE is a key nobody checks |

### 2.2 Shared modes (`CM.SPEC`, 175-218): the name alone brings signs, gaze, line gap (clock s)

| drive (generic score) | names `[hold.m]` gap |
|---|---|
| resist | `struggle` 9-16, `resist` 10-16, `break` 9-15, `rage [struggle]` 8-14, `silence` 14-22, `shield` 10-18, `stumble [resist]` 6-10 |
| panic | `panic` 5-9, `wake`/`wake_panic [panic]` 5-9 shouts help, `claustro` 6-11 shouts help, `terror` 5-9 |
| near someone | `plead` 8-14, `call` 7-12 shouts help, `muffled [call]` 9-15; `whisper [talk]` 10-16, `speak` 8-14 |
| watch | `watch` 14-22, `count` 16-25, `listen` 16-25, `watch_gems [watch]` 14-22 |
| endure | `endure` 16-25, `cold [endure]` 12-20, `work` 16-25, `walk` 16-25, `hum` 16-25 |
| despair | `despair` 12-22, `weep [despair]` 12-20, `relive` 10-18 |
| weak, faint | `dizzy`/`breathless [sag]` 10-16 / 14-22, `slump` 16-25; `faint`, `collapse [faint]` no lines (only when consciousness < .5) |
| numb | `drift` 18-25, `haze` 12-20, `numb [drift]` 18-25, `calm` 20-25; `doze`, `dream` no lines (+.25 at night) |

`defiant`, `sag`, `engaged` are documented `hold.m`s without a shared mode of that name: use them through `hm`. `limp` (unconscious) and `talk` (the player speaks to her) belong to the framework and need no declaration.

### 2.3 One second of her mind (`CM._tick`, 1671-1718), after your `tick` has returned its words

events collected (yours, `rt["ev"]`, the player's words) → unconscious? then only `limp`, the rest is dropped → context `c` → **feelings** (the frame's, then your `feel`) → people (aliens, rescuers, kin: free) → **events**, in order →
the one ambient word → **mode** (forced, else held, else your `scores`) → **will flags** → social second → one line: queued, else a whispered rumour, else her mode's → every 30 s the lasting harm. So: your `tick` reads the flags of the
second before; an event's mode is already hers when the flags are written; a mode forced now is drawn now.
An exception in `scores`, `feel`, `body_text` is reported and only that hook is lost; anywhere else in the second the whole second is lost (1661-1668).

### 2.4 How the mode is chosen (`_pick_mode` 1775, `_choose` 1247)

- A chosen mode stands 6-20 s (resisting: x (1 + .3 will)); then it is weighed again with -.3, and -.2 more for every time it was kept (6-14 s each): nothing lasts for ever. What she left less than 40 s ago counts up to -.3 less. Every score gets 0-.15 of chance:
  **differences under .15 are a coin toss, differences over .5 are a law**. `despair` stays shut for 60 s after it ended.
- It is weighed at once when fear jumps by .2 in a second, one of them comes within 4.5 m, a human from outside appears or touches her, an event's hold ends, she comes round (then the mode she is in has +.15).
- Score **-1.0 or less = out**. Anything finite is taken; `None`, `nan`, `True` and unknown modes are ignored (1165-1169).
- A neighbour's stand adds up to +.4 to the mode **of the same name** (x their tie, for 60 s; `social.py:394-397`).
- In `despair` and `weep` one line in three is a shared one (`home_longing`, `despair_general`, 1851).
- Forced (an event's `mode, secs`): shown at once, nothing is weighed; the next force replaces it. A mode only events name (`watch`, `sag` above) says no routine lines (1836).
- `class`: **resisting** longer holds, +.2 will when weighed, wears her out (`ex` +1 in 25 s), is a stand her neighbours feel; **urgent** may speak every 5 s instead of 8 and over others; **quiet**: her eyes do not turn to a rescuer, and in a walking kind she stands still (1874, 1924); it does not silence her (that is `None` for the gap).
- The player talks to her (`engaged`): mode `talk` in every kind while it lasts, and her will flags ebb: company costs the hive nothing.

### 2.5 What `scores` and `feel` may read

`c` (952-1047), 0..1 unless said: feelings `F` fear `Ag` anger `X` anxiety `S` sadness or grief `Cu` curiosity · `hope` (hers) · body `pain energy sed con loss cold tired` · med `plasma bone hush strain hoarse tone hb plt titre calls` (`calls`: the
strongest pattern), `fever` °C over 37.2 · character `courage will selfc stub` and the tags `kind shy anxious calm curious intellectual disciplined pious outgoing cheerful aggressive proud` · `held_d` `held_a` clock s in this device / in the hive, `days`,
`new` (< 90 s) · `quell` = .8 hush + sedation · `ex` winded · `grip` the crown's · `st` your device's `dev["st"]` · `night` · `al` nearest alien `(id, m, caste)` or None, `al_d` (99.0), `for_me` · `hu` nearest free human `(id, m)` or None ·
`fel` fellows ≤ 20 m, 8 at most · `ties` (how many over .3, the strongest), `nres` the share of neighbours resisting, `know` (strength, kind), `door`, `help`, `kin_here` · `amb` her deck's record (2.10).

`d` (1085-1118), about -1..1.5: `resist` = (.3 + .6 Ag + .25 courage + .5 stub + .3 new)(1 - .8 quell) - .6 tired - .08 a day (≤ .4) - .7 ex; `panic` = .9 F + .4 X + .4 anxious - .35 courage - .3 calm ...; `plead` only with one of them or a human near; `call`;
`endure` = .2 + .4 disciplined + .3 calm + .3 will + .25 selfc + held (≤ .3); `watch` = .05 + .5 curious + .4 intellectual - .4 F; `despair` only when hope < .5 (else -1); `weak`; `numb`.

`cm` = her passing state, not saved: `hope`, `ex`, and what you put there under your own prefix. Numbers that must survive a save go into `ah` (her hold) or `n.d["med"]`.

### 2.6 How the device reaches her: four channels, no other (there is no `mind_event`, and no `captive_mind.on_event` as `devices.py:1340` says)

| channel | use |
|---|---|
| the list `tick()` (or `ease()`) returns | the normal way: heard the same second |
| `n.ahold_rt.setdefault("ev", []).append(word)` | from outside the tick: a verb, `work()`, another woman's act; heard on her next second. Check `getattr(n, "ahold_rt", None)` is a dict |
| `ah["phrase_ev"]`, `ah["tap_ev"]` | written by the panel for `fx="phrase"` / `"tap"` verbs. The framework applies the key's fixed effect (`PHRASE_FX`, `TAP_FX`: help/look hope +.15, hold fear -.1, breathe fear -.1 and calm, name will +.05, taps hope +.1; halved for each repeat within 4 game hours), then your event row **`phrase`** / **`tap`** if there is one: its mode, line, feelings, memory. Read them in `tick`, never pop them (1678-1681) |
| `ambient.event(hive, "strike_t" \| "scream_t" \| "stop_t", now, deck)` | everyone awake on the deck, 2.10. Nobody else calls it: a kind that can strike or scream does |

- Your own row wins over a shared word of the same name (1515). Shared words you may send without a row: `faint dizzy cold tingle slump stumble collapse` ... (`CM.EVENTS`, 246-280), but their lines are written for the v1 machines: a `"%s.x"` line you have not written falls back to the Harvest Frame's (1561). Give your own row.
- **Eight names do something whatever your row says** (1530-1549, run): `wake` hope +.20, `gem` -.02, `pulse` -.04 and a flag called `resist` set to 0, `band` -.05 and hatred of her captor, `taken_home`/`_kin`/`_face`/`_map` -.08 and hatred of the hive. The Somnarium's gentle waking wants another word (`surface`).
- A word nobody knows is dropped in silence (1516-1519). An event reaches the woman it was sent to; for all of a device, send it to each.
- Feelings are dealt x (1 - .5 quell), the memory **once a hold**, the line at once or within 5 s (else lost). Put `why` in the first person or as a bare noun: the persona quotes it ("You feel afraid - the plates stopped dead under my hands").
- Good feelings are swallowed by fear (`life/mind.py` `OPPOSE`, `_balance`): +.05 contentment is a grace note, .2-.3 is a moment she notices.
- The memory text is a %-format: `%(noun)s %(town)s %(kin)s` and nothing else with a `%` (trap 5).

### 2.7 Hope, fear, defiance, trust, helplessness, recovery

- **Hope has two homes.** `cm["hope"]` drives despair (`< .5`), plead, call; the emotion `hope` is only shown. An event row's `("hope", .1)` moves the emotion alone (run: .00 → .47 while `cm["hope"]` stayed .888). Where the design says "hope +.1", move `cm["hope"]` in `feel()` or where your code makes the event.
  It settles by .02 a second to .72 - .1 a day - .35 hush - .1 sedation + a little will, courage, cheer (1071-1075).
- What moves it for free: a human from outside +.35, a human touch +.15, a "help" rumour +.1 once, the heart's stop and the dark +.05, a scream +.1, the player's "help"/"look" +.15, a strike +.1 for a woman who knows it is one; the lights coming back -.05.
- **Learned helplessness** is the sum of `days` and `ex`: resist falls .08 a day, hope .1 a day, sadness follows hope. **Recovery**: `ex` drains in 40 s of not fighting; company, news of help and seeing a neighbour stand lift it at once. A kind that gives something back (daylight, a song, a true answer) does it through `cm["hope"]`.
- **Trust**: her captor and the hive lose it at entry and once a minute; the player gains `like .4, trust .35` by freeing her (2285). Your `phrase` event may add `("trust", .1, ...)`, a feeling, not a bond.
- **Fear**: `n.mind.approach("fear", level, .02-.05, None, why, where, now)` in `feel`; never `emotions["fear"] = x`. Within 6 m of an alien the frame does it.
- **Hush and calls** (crowned halls, the haze): `quell` = .8 hush + sedation takes up to .8 of her resistance, half of every event's force, .4 of a will flag and .35 of her hope; `hush` and `calls` push the numb modes (+.6, +.5). A kind for quiet women needs a `drift` / `calm` / `haze` mode, or they sit in `endure`.
- **Lasting harm** `hollow_scar` (2474-2502): days held (≤ .35), .06 a distressing kind, .25 of her worst fear; half gone every 5 days. Your row's `distressing=False` keeps a mild kind out of it. Nothing else of a kind may last.
- **Far from any player** no mind runs: `bg()` with the flags' constants, ties and rumours in closed form (near "full", far "bg", remote nothing: `background.social_mode`), no lines, no memories but those of the framework's return note (2110-2139). Decide nothing by feelings there.

### 2.8 Will flags

`v = .25 + .4 will + .15 courage + .2 stub - .4 quell - .3 tired - .2 ex` while she is in the flag's mode, else x .6 a second to 0 (1811-1825): 0..~.9, typically .5-.7. Written into `ah[<flag>]` after your tick. Read it as `KS.will(ah, "<flag>", BG)` once and pass the number on. Its effect: the hive's yield falls, never her harm rises.
Names: **not a feeling** (`hope`, `fear`, `trust` ...). The Murmur's and the Consoler's flag is called `hope`, like her feeling of hope and like `cm["hope"]`: three things of one name. In the runner `her.set/pin(hope=1)` means the FLAG where the kind has one, `feel_hope=` the feeling; everywhere else the reader is lost, so a new flag gets a name of its own (`slip`, `plant`). **Not a key of the hold record** (`dev kind slot by hive t last how at yaw m end_t ease ease_t fl phrase_ev tap_ev`, and your own `ah` keys).

### 2.9 Neighbours (`social`; `social.py`)

| `adjacent` | in the world | out of the world: pairs of (run) |
|---|---|---|
| `string` | every fellow within `range` m (between the PLACES: measure your real layout) | seat i with i+1 |
| `ring`, `pair` | same | all of one device |
| `tier` | same | i with i+1 fully, the others x .3 |
| `row` | same | women of **different** devices of the kind in one hall within `range` + 1 m; one device's own seats: **never** |
| `None` | nobody, whatever `range` says | nobody |

`channel` is the rate of what passes: none or `whisper` 1.0, `facing` 2.0, `tap` .5, `knock` .3, `trunk` .5 **and** ties to every other device of the kind in the whole hive (115, 767; run). Free with an `adjacent`: ties grow (.02 a game hour together, kin .8 and townswomen .3 from the start), the stand's contagion, rumours (door, route, help, kin, strike, count) passed on **in her own modes named
`talk whisper knock sing comfort tap`** (112), plans when two know a way out, `kin_here`. You call (`from . import social as SOC`; ids, not NPCs): `SOC.bond(H, a, b, SOC.TIE_SHARED, now)` for a shared stand (a strike, a stillness kept together; nobody calls it yet), `SOC.learn(H, hive, nid, "strike", deck=d, now=now)` when she learns of one, `SOC.knows(H, nid, "strike", .3, hive)` (her strength, 0 if none).
Outside: her kin and her town search and grieve by `town_watch.py`; the kind has no part in it.

### 2.10 The factory heard (`ambient.py`): a record a deck, read by her mind; you never "tell" it

One word at most every 20 real seconds: heart_stop, dark, light, strike, scream, bells, haze, shift, then the first **sight** of each other kind in her hall (`amb.sight` True, someone in it, on, not broken): fear .1, 5 s `watch`, `sight.<key>` line, a memory "I saw what <noun> does to the women held in it", once a hold.
Its forced `watch` / `panic` happen only if your kind has that mode (own or event-only). `amb.adds` + a hook `amb(self, H, hive, dev, rec, now)` writes into the deck's record (`bpm steady breath stutter_t bell haze murmur` are the known keys, 71); `dev["st"]["dq"]` 0..1 is the ward's disquiet the Cantor reads.

### 2.11 `klines/<key>.py`: the seven tables (loaded at import by three loaders)

| table | keys | limits | refused at import | left to the tests |
|---|---|---|---|---|
| `LINES` | `<key>.<mode or event>`, `<key>.enter`, `sight.<key>` | pairs of 1-line strings ≤ 110 | another kind's key, a longer line, not a pair | ≥ 4 pairs, tuples in a list, no repeats, names, words |
| `THOUGHTS` | the same keys | ≤ 110 | an empty list | ≥ 3 for every key `mind.lines` names, no repeats. Drawn: a mode's when it begins (6 in 10), `enter`, `sight.<key>` (optional). **An event word's thoughts are demanded and never drawn** (`_event` thinks its MODE's; run, reported): three plain ones, no polish |
| `PERSONA` | - | one paragraph ≤ 1200, no line break | both | words; begins "You ..." |
| `WORDS` | own modes only | ≤ 80 | an event-only or unknown mode | reads after "she is", "you are", "I'm" |
| `PAINS` | - | one line ≤ 110 | both | words. Used by the frame only while body pain > .1 (1321) |
| `DONE` | `(<key>, verb)` | ≤ 140, 1 line | both | words. None written: the framework's, then the class's ("It eases.") |
| `LOG` | `(<key>, log key)` | ≤ 140, plain `{name}` fields | `{x:.2f}`, `{0}` | a field you do not send prints a dash, one longer than 60 is cut |

**Placeholders** in lines and thoughts, and nothing else in braces: her own `{first} {full} {job}` · `{town}` (else "my town") · `{kin}` her closest: husband or wife, child, parent, sister, friend (else "Mother") · `{captor}` (else "that thing") · `{device}` = your noun without "the ". `{job}` after "a": write round it ("a innkeeper"). `{name}`, `{rel}` belong to the rescuer's and the searchers' shared lines: in yours they read "friend", "love".
A key may also hold `{temper: [pairs]}` (`CL.CATEGORIES`) for a line that differs by character; four pairs each.
`strong` is said three times in four when the player accepted the notice and strong language is on (`ai/rating.py`), else `plain`: both must stand alone.

### 2.12 What she tells: persona, answers, home

- **Persona** (language model; `_persona` 2632): `PERSONA` + `body_text()` + "Right now you are <WORDS>." + who took her, town, the others, her two strongest feelings with their `why`, what she can do. So `PERSONA` holds only the place, what grips her, what it makes her do, and what is hers to refuse. No rating rule, no "mature themes", no feelings (they change), no numbers.
- **Without a model** `CM.reply` (2897-3025) answers from shared keys (help, who, where, how long, alien, "how are you": "How do you think? I'm <WORDS>, and I can't stop any of it."). Your WORDS are heard there too.
- **The panel** shows WORDS after "she is", DONE after a verb, LOG in the log.
- **Home**: her memories travel. What a kind leaves: "They put me in <noun> in <hive>" (-.85, .9), your events' memories, "The Hollow held me in <noun> for hours". One with |valence| ≥ .45 and importance ≥ .45 becomes an urge to tell (`life/mind.py:289`); another retells it with I/me/my turned into her name (`ai/society.py:490`). So write memories in the
  first person, past tense, **one clause a neighbour could repeat over a fence, no full stop at the end**: "The plates stopped dead under my hands and the machine listened for whoever had pressed false". Later she has flashbacks and the persona lists your noun ("held you in their hive (metronome stall)"). All of it free.

---------------------------------------------------------------------------------------------------------------------

## 3. The voice

**Who speaks.** A grown woman of a pre-modern town with a trade, people, a temper, taken today or six days ago. She is frightened, and she is also funny, stubborn, practical, bored, proud of her hands, rude to a wall. The horror is the machine's: her line never explains it, she answers it.
1. **One concrete thing a line**: bread, a mill bell, hens, a brother's boots. Not "my old life".
2. **Every mode another voice**: endure bargains with time, defiance is dry, whisper asks for a name, despair is small and exact, panic has no metaphors.
3. **Short breath.** 40-75 characters; two or three sentences; no semicolons; "I'm", "don't", "won't". Said aloud it must fit one breath.
4. **She has a will.** At least one line in every key looks outward (at another woman, at a plan, at the thing) instead of at her suffering. No begging in `endure`, no self-pity in `falter`.
5. **`strong` is not `plain` + "bloody"**: it is what she says when nobody she respects is listening. The mildest oath that is true: damn, hell, bloody, bastard, gods.
6. **A thought contradicts its line** (says "I never could count", thinks "They'll blame the gears").
7. **The hive's log** is cold, clinical and wrong about people: it names a deviation, a measure, and never a reason. **DONE** is what the player sees, one plain sentence, never a score.

| mode | plain | why it is good |
|---|---|---|
| endure | It can have my hands till supper. It can't have the rest of me. | a bargain, a clock, a border |
| press [work] | When I go slow the belts go slow. So that's what we are. A clock. | she works the machine out: the player learns it from her |
| falter [resist] | Press it yourself. I'm sitting this one out. | a strike in nine words |
| skew [defiant] | Three, four, six. Oh dear. I never could count. | comedy as sabotage |
| whisper [talk] | You, on the end. What do they call you? I'm {first}. | a tie begins; a name is resistance |
| panic | Which hand is that? Is that mine? I can't tell which are mine! | the procedure's own terror, no gore |
| despair | {kin} will have stopped laying my place by now. | small, domestic, exact |
| catch (event) | Nobody move. Let it think it was the gears. | four women become one |
| sight.demo | Four women in a row, patting at nothing. No. Keeping time. | a stranger understands in front of you |
| LOG | Beat false at place 3: 11 in 100. Gears inspected. No fault found. | the hive cannot imagine that she meant it |

**Lines that fail** (each run through the gate or read by a verifier):

| line | caught by | why |
|---|---|---|
| "Okay. I heard you. Don't go far." · "It's cool in here" | lines suite, `MODERN` | `ok okay yeah yep guys gonna wanna kinda awesome dude cool`: also the temperature. "cold", "chill" |
| "Two girls make a better clock ..." | lines suite, `NOT_GIRLS` | `girl lass maiden`: "two of us", "that woman" |
| "They'll strip the seat off its bolts" · "a striped shawl" | lines suite, `\bstrip\w*` | any word that begins so. "pull", "a banded shawl" |
| "They've been marked like casks." · "brand new" | lines suite, `NO_MARK` | no brand, scar, "a/the mark" by any captive. "counted like casks", "new-made" |
| "One of them could be my mother." in `sight.*` | minds2 M7, `GENERATION` | no parent-child words in `sight.*`, WORDS, PAINS. "my aunt", "my neighbour". In her own lines they pass the suites, but nothing may hint at children near a device: prefer sister, aunt, brother, `{kin}` |
| "*sobs* I can't keep hold of it!" | lines suite | speech only |
| "Do you know {village}?" | lines suite, `KNOWN` | nine names exist |
| "Oh gods oh gods please no no no" | a reader | could be anyone, anywhere, in any machine: the victim caricature |
| "This apparatus drains my vital essence!" | a reader | explains the machine; nobody talks like that |
| "The unit suffered greatly." (LOG) | a reader | the hive does not know that word. "Output 0.61. Unit exchanged." |
| WORDS "while she keeps still" · "Endures." | the gate's note | read it after "you are": her → your/my, nothing else is turned |

---------------------------------------------------------------------------------------------------------------------

## 4. The words suite: every list and where it looks (run on samples: `DK/scratch/mind/words_matrix.py`)

`tests/test_hollow_words.py` scans `sentient/hollow/**/*.py`, `web/js/hollow/**/*.js`, the Hollow part of `web/js/textures.js`, `docs/hollow.md`, `docs/hollow-kinds/*.md`, `docs/factory-design/**`. Not `tests/` (the boundaries hold there all the same).

| list | docstring, comment, `errors.report` text | string anyone may read | key-like string (`"choir_strip"`) | name in code | js string | js comment | docs |
|---|---|---|---|---|---|---|---|
| **rules**: words that BEGIN with `arous breast breed caress erotic fertil flirt fondl genital grop intercourse intimate kiss lewd lingerie lust molest naked nipple nude nudity orgasm ovar panties pregnan rape seduc sensual sex thong undress virgin womb`, and "strip her"; the words `bedroom bosom brothel buttock(s) crotch groin harlot lover(s) slut thigh(s) unclothed whore` and the common oath with f | **hit** | **hit** | - | - | **hit** | - | **hit** |
| **birth**: childbirth, gave/giving birth, birthing, bore a child, midwife | **hit** | **hit** | - | - | **hit** | - | **hit** |
| **caul, womb** inside any word (not cauldron, caulk, wombat) | **hit** | **hit** | **hit** | **hit** | **hit** | **hit** | **hit** |
| **strip** strips stripped stripping | - (but "strip her..." is a rule: "strip here" is a hit) | **hit** | - | - | **hit** | - | - |
| **the Lavage only**: mist damp wet soak sheen drip rinse, all forms; in a file, string, docs section or value that names it | hit | hit | hit | - | hit | - | hit |

The attribute `sex` in code passes in the forms `n.sex`, `sex ==`, `"sex"`, `target_sex` (`test_hollow.ALLOW`). **The allow list** `tests/data/words_allow.txt`: `<path> | <word> | <fragment of the line, 12+ characters>`: only for a sentence that states a rule. "A word anyone reads in the game may not."

**The accidental hits, and what to write instead**

| innocent word | hit | write |
|---|---|---|
| lustre, lustrous, luster | prefix `lust` | gleam, shine, glow |
| strip of light, stripped bolt, to strip | strip | band, ribbon, seam; worn; peel, pull |
| thigh pad, buttocks, groin, bosom | whole word | leg pad, upper leg, hip, lap, seat; the joint name `"l_thigh"` alone in code is fine, "# the thigh" is not |
| breastbone, breastplate | prefix | chest, rib plate |
| intimate, lover, bedroom, virgin wool | captive list | close, private; sweetheart, the one she loves; her room; new wool |
| breed, fertile, brood of eggs | prefix; `egg larva ova` in `sight.*`, WORDS, PAINS | raise, grow; rich; clutch, bud |
| arouse suspicion | whole word | raise, wake |
| cauliflower | caul | cabbage |
| sexton, sextant | prefix `sex` | bell-ringer, gravedigger; star-glass |
| thong, rapeseed, "grope for" | prefix | strap, lash; flax; feel for |
| wet, damp, clinging, sheen (every kind) | M7, in `sight.*`, WORDS, PAINS | cold, slick, tight, gleam |
| kiss of frost | whole word | touch, bite |

---------------------------------------------------------------------------------------------------------------------

## 5. What the tests enforce

| rule | suite: check | for one kind |
|---|---|---|
| row well-formed: keys, ranges, modes named in `will/hm/spec/class/words` exist | `kindspec._mind`, at **import** (`_Bad`, the whole game stops) | any run; `check_mind.py` prints it |
| klines limits and own keys (2.11) | three loaders, at import (`ValueError: klines/<key>.py: ...`) | the same |
| ≥ 4 pairs, ≥ 3 thoughts, tuples, no repeats, ≤ 110, names, slang, girls, strip, mark, birth, sexual | `test_hollow_lines.py` (1.3 s, all kinds) | `check_mind.py` part 3, by the suite's own lists |
| `sight.*`, WORDS, PAINS: sexual, girls, strip, birth, wet, generation | `test_hollow_minds2.py` M7 (`--no-world`) | `check_mind.py` part 3 |
| words of 4 | `test_hollow_words.py` (8 s of CPU; `--list` shows what is let through) | `check_mind.py` part 5 (your six files) |
| every mode reached by her own scores, documented, with words | kinds' runner `U-M` | `tests/test_hollow_kind.py --kind <key> --only U4,U-M,U-W,OWN` (`fp/wp31r`; 3 s of CPU) |
| every event word once, with its mode, feelings, memory; every word you emit is in the table | `U4` | the same; a rare word or mode: `REACH` (1.4) |
| each flag 1.0 against 0.0 changes what the device does by the factor in `reads`; out of the world the same as in it at `bg`'s constant, ± 5 % | `U-W` | the same |
| a live kind: every key of `mind.lines` with 4 pairs and 3 thoughts, PERSONA, PAINS, WORDS written, every flag in `readers`; a kind with `live: False`: **no mind, no verbs, no words at all** | `test_hollow_registry.py` `factory_shared` | `check_mind.py`; `live: True` comes in the same commit as the words |
| mind ≤ .05 ms a held woman a tick | `test_hollow_minds2.py` M8 | keep `scores` and `feel` free of loops over the hive |
| each function in `readers` holds the literal call | `test_hollow_registry.py` R-5 | `check_mind.py`, by the suite's own function; trap 2 |

---------------------------------------------------------------------------------------------------------------------

## 6. Traps

| # | symptom | the right way |
|---|---|---|
| 1 | A mode called `talk` lasts 2-4 s and is chosen over and over (run: 16 stretches against 8 of 30 s), without lines | 1795 ends `talk` every second unless the PLAYER talks to her; the shared `talk` has no line gap. `whisper` (passes rumours on) or `answer` with `hm: talk`. The design's `talk` of Drover, Orchard, Arbour, Yoke: `whisper` |
| 2 | `test_hollow_registry.py` red: "will flags nothing reads: ['falter']", or "Demo.tick reads the will flag falter (R-5: WILL_READS)" although it does | **Changed at 66dabc8** (this section said "leave `readers` out" until 10:36 UTC): name every flag there; `KS.will(ah, "falter", bg)` now counts, written out in the named function itself. A tree older than that knows only `ah.get("falter"`: merge `factory-next` |
| 3 | A `[defiant]` mode spreads to nobody, tires nobody, ends soon | `"class": {"<mode>": "resisting"}`. Mimic, Lexicon, Lattice, Murmur, Yoke, Mind's-Eye, Mirror Hands, Vigil. The same for any will mode with another `hold.m` |
| 4 | "Hope +.1" of the design changes nothing: she despairs as before | an event row moves the emotion; `cm["hope"]` in `feel()` or at the event's cause (2.7) |
| 5 | A memory with "5 % of" loses her whole second: no mode, no line, `TypeError: %o format` in the log; "5 % and" writes a Python dict into her memory (run) | no `%` in memory texts: "a twentieth" |
| 6 | An event every second: she never leaves its mode, says nothing of her own | crossings and clocks, plus a floor of 20-40 real seconds kept in `n.ahold_rt` (`_ready`): the clock may run 60 times as fast. And a number of the DEVICE crosses its line in whichever woman's second it is: her neighbour got the word that was meant for her (run) - send it to every seat (`_all`) |
| 7 | She faints while refusing and the device goes on reading a will of .69 for as long as she is out; the events you send meanwhile, and the player's words, are lost (run) | the mind stops at `limp` before the flags (1684-1702). In `tick`: `if n.body.unconscious:` flags count 0, and hold back a memory that matters until she wakes. Your own `faint` / `collapse` row's memory is not used either (1652 takes the shared one) |
| 8 | Neighbours never tie, no stand spreads | `range` without `adjacent` is 0 m; `row` pairs different devices only; `range` smaller than the real distance of the places (2.9) |
| 9 | `ValueError: WORDS names 'watch'` at import | event-only modes: `mind.words` of the row |
| 10 | "she is holding her voice back" in a machine for hands | a mode without WORDS falls to `PLAIN_WORDS`, written for the v1 machines (`work` "working under the crown", `walk` "walking the wheel", `calm` "drugged and calm"). WORDS for every mode |
| 11 | A gaze `neighbour`, an emotion `terror`, an event mode `flinch`: accepted, nothing happens (or `endure` shows) | nothing checks these names; `check_mind.py` does |
| 12 | A slip in one text module hurts everybody (run): a syntax error, or a bad WORDS, PERSONA, PAINS, DONE, LOG or row, and no world starts (`sim/session.py:195`); a bad LINES or THOUGHTS (111 characters, a foreign key) and the game runs, but **every captive in every machine** says a handful of fallback lines ("Let me go!"), with one report in the log | run the gate before every commit |
| 13 | She does not flinch when one of them touches her | the flinch takes `panic`, or the first of `struggle resist claustro terror break` **by that name** in `modes` (2213-2215): have one, or accept stillness |
| 14 | "remembered once" comes back after a long stay | 24 once-flags are kept a hold (585, run): memories, sights, kin share them |
| 15 | `body.touches` with `"lHand"` | body names are `l_hand r_forearm head back ...` (`life/body.py:27`); joint names belong to the pose |
| 16 | A stand-in run where half the women never get a second | `update_held` works every other tick by the parity of her id: advance `tick_n` one by one |
| 17 | A mode `wake` that should be calm (Somnarium) is urgent | the class comes from the name; `class` has no "none": call it `surface`, `waking` |
| 18 | The generic scores make `endure` win half the time | normal (`--share`: endure 42 %, falter 34 %, skew 11 %, press 6 %). Score the modes that ARE your machine by hand |
| 19 | Her line repeats the machine's own voice | a device that speaks for her asks `CM.may_speak(H, n)` before and calls `CM.spoke(H, n)` after its line |
| 20 | From the verifiers: a rescue hope while an alien stood by (wp24), a line of another kind through a `"%s"` key (wp24), Maw and Echo wording (needle, throat, mark; wp03, wp08), "Mothers and daughters" (wp24), words looked up by `hold.m` instead of the mode in the browser (wp09) | send `mode` words from the server (`CM.mode_words`), never a table of your own in js |
| 21 | The runner: "'phrase' of mind.events never reached anyone", though the player's words do reach her in the game (run for `phrase`; `tap` goes the same way) | its listener counts what `tick` returns and `rt["ev"]`, not `ah["phrase_ev"]` / `ah["tap_ev"]` (`fp/wp31r` d01ac2e; reported). Until it does: the last line of `REACH` in 1.4 |

---------------------------------------------------------------------------------------------------------------------

## 7. Checklist

- [ ] `check_mind.py --kind <key>` 0 failures; every note read and answered in your report
- [ ] 4-7 modes; each does something only this machine makes a person do; one refuses, one endures, one reaches for another
- [ ] every own name has `hm` and `spec`; every `[defiant]` and every will mode has its `class`; none is called `talk` or `limp`
- [ ] flags: own names, no feeling, no framework key; read once through `KS.will`; resisting lowers the yield and never raises her harm
- [ ] `reads` in the runner's form, `readers` with the function that holds the literal call; `bg` for each flag, and `bg()` uses the same constants
- [ ] each event from a crossing or a clock, with a floor in real seconds; none sent to an unconscious woman and forgotten
- [ ] every design sentence "hope + x" moves `cm["hope"]`; every "it reminds her" is a memory in one tellable clause
- [ ] `phrase` (and `tap` where the panel has it) has a row and four lines; the player's voice changes something
- [ ] `feel()` uses `approach`, names its why in her words, and gives something back where the design does
- [ ] `body_text()` changes with the state you show; never a number
- [ ] `social.adjacent` fits the seats, `range` ≥ the real distance; a shared stand calls `SOC.bond`
- [ ] `amb.sight`, `sight.<key>` with four lines a stranger would say
- [ ] `lines` of the row = the keys of LINES = the keys of THOUGHTS (plus `sight.<key>`)
- [ ] read all lines aloud, mode by mode, with the names covered: can you tell the mode? the machine? is one of them funny?
- [ ] no line explains the machine; no two keys open with the same word three times; {town}, {kin}, {first} used, none forced
- [ ] WORDS for every mode, read after "she is", "you are", "I'm"; event-only ones in the row
- [ ] PERSONA: where, what grips, what it makes her do, what is hers to refuse; no feelings, no rating rule
- [ ] DONE for every verb of yours, LOG for every key you log: cold, a measure, no reason
- [ ] comments, docstrings, docs page, js strings: section 4's right column
- [ ] `--share`: no mode over 60 %, none at 0 that needs no company; `--read` once, slowly
- [ ] `tests/kinds/<key>.py`: `REACH` for rare events and modes, your own check of each flag's factor; `--only U4,U-M,U-W,OWN` green on three seeds (`FUZZ_SEED=11`)
- [ ] `live: True`, the mind, the words and `tests/kinds/<key>.py` in one commit (section 5)
- [ ] the content boundaries once more: adults, clothed, unhurt afterwards, nothing on children, birth or desire; the player only ever eases

## 8. What is still moving

- `tests/test_hollow_kind.py` (`fp/wp31r`): the options are fixed (`$F/runs/wp31r/interface.md`); not merged at 10:35 UTC. Take it with `git show fp/wp31r:tests/test_hollow_kind.py` (and `tests/kinds/__init__.py`, `specs.json`).
- `devices.py:1340`'s docstring, trap 1's `talk`, trap 5's `%`, trap 7's frozen flag, trap 21's listener: reported to the coordinator, some in work (`fp/kits`: `kindspec` will refuse modes named `talk` and `limp`); re-check the lines named before you work round them.
- `fp/v1txt` (the texts of v1's machines): `captive_mind.py` moves by about a dozen lines from 300 on, `PLAIN_WORDS` changes for `claustro`, `%(noun)s` in a memory becomes what she is held in (yours: the noun, as now).
- **Not your fault, red as soon as ANY factory row has a `mind`** (run with `demo` registered; reported): `test_hollow_minds2.py:307` "no factory kind is live yet", and `test_hollow_captive_mind.py:450-472`, which looks for every mode of every kind in scenes made for v1 (`demo.press`, `demo.whisper` not found) and runs past its time. The kinds' runner `U-M` is the check that counts for yours; both suites are `kits`' to repair (its items U and Z).
