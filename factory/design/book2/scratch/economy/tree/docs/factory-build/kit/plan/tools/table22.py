"""Generate section 2.2 (tile st keys, renames, verbs, dials/seqs/locks, effects) - scratch."""
import json
V = json.load(open("/tmp/claude-0/s/700943689241/scratchpad/factory/plan/verbs.json"))
K = json.load(open("/tmp/claude-0/s/700943689241/scratchpad/factory/plan/kinds_all.json"))
ST = {
 "carousel": ("`k` wheel step 0..5; `tq` 0..1 (0.1); `act` 6 bits (stations working); `mute`; `pane` 0/1; `jam`; `lock`",
              "R2 `ang`->`k`, `tq`; `gate`->`pr.gate`, `bell`->fx `hollow_startle`; CTL `st.angle`->`k`, `st.locked`->`lock`, `st.halt`->`on`=0 (`pr.why` 'halt'), `st.pace`/`st.bands`/`st.sent`->`pr.`, `s.station/cuffs/verdict` per place"),
 "tally": ("`c` [green, amber, red, violet, dim] (0.05 each); `sort` #; `tg`; `dimv` #",
           "R2 `glyph lit dim`->`c`/`dimv`; CTL `st.tangle_until`->`tg` (+`pr.`), `st.missing`/`st.spare`->`pr.`/`tray.band`"),
 "shelfward": ("`g` 10 bits open; `w` 0..1 (0.1); `sp` spouts; `lamp` 0..1 (0.25); `dq` 0..1 (0.1); `bled`; `jam` 10 bits; `clue` (10 niche locks)",
               "R2 `wind`->`w`, `open`/`lift`->`g`, `mia`->`pr.mia`; CTL `st.wind`->`w`, `st.disquiet`->`dq`, `st.bled`->`bled`, `st.housing/miasma/spout_*/temp`->`pr.`"),
 "censer": ("`dq` 0..1 (0.1); `hz` 0..1 (0.25); `ch` 0..1 (0.1); `cap`; `crack`; `br` #",
            "R2 `haze`->`hz`, `ch`; `swing`: drawn from `br`; CTL `st.charge`->`ch`, `st.capped`->`cap`, `st.braked`->`pr.`"),
 "carillon": ("`wedge`; `muf` 16 bits; `scr`; `call` # (the `hollow_peal` fx carries the sequence); `clue` (the drum)",
              "R2 `call`, `wedge`; `ph`: in the fx; CTL `st.wedged`->`wedge`, `st.rows/next/spindle_locked`->`pr.`"),
 "lavage": ("`d` metres moved 0..24 (0.1); `v` m/s 0..0.3 (0.02); `vap` 0..1 (0.25); `ht` 0..1 (0.25); `jam`; `n` 0..4",
            "R2 `ph`->`d`, `tq`->`v`, `vap`; CTL `st.floor`->`v`, `st.halt`->`on`=0, `st.vap_c/air_c`->`pr.` (`vap`, `ht` their 0..1)"),
 "drover": ("`a` boom angle at the push (0.01 rad); `w` rad/s 0..0.55 (0.01); `sup` 6 bits; `sat` 6 bits; `jam`; `slip` #",
            "R2 `spd`->`w`, `arms`->`sup`/`sat`; CTL `st.angle`->`a`, `st.speed`->`w`, `st.locked`->`pr.`"),
 "consoler": ("`hum` 0..1 (0.1); `vc` 0/1 (kept voice); `hand` 0 lifted / 1 resting; `ph` #", "R2 `hum`, `hand` (same)"),
 "mimic": ("`rec` 0..1 (0.05); `cov`; `dim` 0..1 (0.25); `spoil`; `mask`; `clue` (the drum)", "R2 `rec`, `mask`; CTL `st.face`->`pr.`, `st.reel`->`tray.reel`; dial `booth`->`dim`"),
 "lexicon": ("`it` item key or ''; `rt` -1 / 0..4; `q` 0..9; `salt`", "R2 `item`->`it`, `rec`->`pr.rec`; CTL `st.queue`->`q`"),
 "ignition": ("`ch` 0..1 (0.02); `bs` 0..1 (0.1); `gnd` 4 bits; `slip`; `bleed`", "R2 `belt`->`bs`, `arc`->fx `hollow_arc`; CTL `s.field` per place"),
 "lung": ("`ph` breath phase at the push (0.05); `per` 6..14 s (0.5); `rh` (0.05); `pn` (0.05); `mask` 6 bits worn; `still`; `ease`; `stut` #",
          "R2 `br`->`ph`/`per`, `rh`, `pn`, `still`, `sync`->`pr.sync`; CTL `st.rate/depth`->`per`/`pr.depth`, `st.still_until`->`still` (+`pr.`), `s.breath` per place"),
 "orrery": ("`sp` 0..1 (0.05); `bowl` 0..1 (0.05); `tilt` 0..1 (0.1); `cw`; `fl` 0..4", "R2 `spin`->`sp`, `bowl`, `fl`; CTL `st.rpm`->`sp`, `st.rack`->`fl`, `st.sep`->`pr.`, `s.bowl_ml/clamp/ml` per place, `s.end_t`->`ah.end_t`"),
 "spinneret": ("`sp` (0.1); `bob` (0.05); `drip` (0.1); `ten` (0.1); `seal`; `snarl`; `rk` 0..6; `rest`; `clue` (the seal)",
               "R2 `spin`->`sp`, `bob`, `thr`->`ten`; CTL `st.rpm`->`sp`, `st.bobbin`->`bob`, `st.bobbins`->`rk`, `st.tension`->`ten`, `st.sealed`->`seal`, `st.gland`->`pr.`, `s.circuit_ml` per place"),
 "thorn": ("`tmp` 0..1 = 37.0..38.5 C (0.05); `fan` (0.25); `dose` #; `press`; `fr` (0.05); `vi` 0..6; `bind`; `gall` (0.25); `clue` (the bind)",
           "R2 `ph`->`press`/`dose`, `fv`->`tmp`, `load`->`fr`, `bound`->`bind`; CTL `st.bound`->`bind`, `st.rack`->`vi`, `st.latched/pinned`->`pr.`"),
 "bellows": ("`wv` (0.1); `pr` (0.1); `fl` (0.05); `punct`; `back`", "R2 `wave`->`wv`, `fl`; CTL `s.bladder_ml/ichor_ml` per place"),
 "bloom": ("`mob` (0.05); `col` (0.05); `fl` [5] (0.1); `sep` (0.1); `chill`; `wth` -1/0..4", "R2 `ph`->`mob`/`col`, `fl`; CTL `s.ache/phase/yield` per place"),
 "orchard": ("`dr` [6] (0.25); `fr` (0.1); `tx` 6 bits; `warm` (0.25)", "R2 `drip`->`dr`, `pump`->`fr`; CTL `st.rack`->`tray.drip`, `s.cap/ml` per place"),
 "arbour": ("`lim` 0..4; `knit` (0.05); `cg` (0.25); `fing` (0.25); `clue` (the set)", "R2 `set`->`knit`, `cage`->`cg`, `heal`->`pr.`; CTL `s.cage`->`cg`, `st.splints/dressings`->`tray.`"),
 "inmost": ("`bpm` 40..140 (2); `fl` (0.05); `tp` (0.05); `ho`; `stop`; `bleed`", "R2 `bpm` band 0..4 -> real bpm (the ambient record keeps the band), `fl`, `stop`; CTL `st.bled_until`->`bleed` (+`pr.`)"),
 "lattice": ("`sum` (0.05); `cons` (0.05); `cnt` #; `mind` 6 bits; `pause`; `fal`; `clue` (the false sum)", "R2 `sph`->`sum`, `cons`; CTL `st.consensus`->`cons`, `st.false_sum`->`fal`, `st.housing`->`pr.`"),
 "murmur": ("`ph` #; `hope` (0.25); `cut` 3 bits (decks 1-3 whose vein is cut)", "R2 `talk`->`ph`, `veins`->`cut` (inverted); CTL `st.says`->`pr.`"),
 "galvanic": ("`cur` (0.05); `cells` 8 bits closed; `br` 8 bits bridged; `open`; `pile` (0.1); `q` [8] (0.1)", "R2 `v`->`cur`, `n`->`cells`, `run`->`on`, `open`, `pile`; CTL `s.bridged`->`br`, `st.trough_c`->`pr.`, `s.drain` per place"),
 "stepmill": ("`w` rad/s 0..1.2 (0.05); `jam`; `stall` 6 bits; `n` 0..6", "R2 `spin`->`w`, `jam`"),
 "galley": ("`sr` 0..30 a minute (1); `sap` (0.05); `ship` 8 bits; `cpl` 0/1; `rel` (0.25)", "R2 `stroke`->`sr`, `sap`, `relief`->`rel`; CTL `st.valve`->`rel`"),
 "yoke": ("`sr` 0..24 (1); `lock`; `car` 0..2; `cis` (0.05); `vlv`; `bias` (0.25)", "R2 `stroke`->`sr`, `lock`, `bias`"),
 "palate": ("`bt` (0.1); `home`; `cup`; `gel` (0.1); `sour`; `clue` (the valves)", "R2 `batch`->`bt`, `cup`, `peri`->`pr.`; CTL `st.soured`->`sour`, `st.crop`->`pr.`"),
 "somnarium": ("`stage` four digits '0'..'3'; `dim` (0.25); `warm` (0.25); `sh` (0.05); `wake` 4 bits", "R2 `shift`->`sh`, `canopy`->`dim`, `cut`->`pr.cut`"),
 "mindseye": ("`des` (0.05); `rest`; `smear`; `tools` [<= 4 item keys]; `kind` (the bottleneck kind)", "R2 `prog`->`des`, `slab`->`pr.`; CTL `st.design`->`des`, `st.slates`->`tray.slate`"),
 "mirrorhands": ("`sk` 0..5; `rec` (0.05); `scr`; `rest`", "R2 `rec`, `sk`; CTL `st.spools`->`tray.spool`, `s.fidelity` per place"),
 "throatway": ("`dock` 0 empty / 1 closed / 2 open; `ir` (0.25); `pn` (0.1); `lock`; `bleed`; `who` 0 / 1 captive / 2 goods; `clue` (the wheels)", "R2 `press`->`pn`, `dock`, `who`, `lock`"),
 "vigil": ("`lt` 6..14 (0.5); `fl` (0.1); `rel` 0 sending / 1 averted / 2 blind; `perch`; `shade`; `hood`; `loop`; `open`; `gd` -1/0/+1 (G-12); `clue` (the loop)",
           "R2 `lt`, `relay`->`rel`, `av`->`gd`/`rel`, `shade`; CTL `st.light`->`lt`, `st.loop_until`->`loop` (+`pr.`), `s.eye`->`ah.eye`"),
 "ganglion": ("`nv` (0.05); `fe` 0 calm / 1 fear / 2 anger / 3 hope; `fid` (0.1); `sh`; `gnd`; `damp`", "R2 `ng`->`nv`, `feel`->`fe`, `ground`->`gnd`, `spark`: the browser's conduit sparks; CTL `s.fidelity`->`fid`, `s.nerve`->`ah.ns`, `st.silent_until`->`pr.`"),
 "berth": ("v1: `fog`, `on`", "-"), "frame": ("v1: `gem`, `gk`, `flow`, `on`", "CTL `s.fill` per place"), "cocoon": ("v1: `grow`, `cr`", "-"),
 "loom": ("v1: `tray` (v2: the total of `dev[\"tray\"]`), `on`", "-"), "memory": ("v1: `on`, `img`", "-"), "cradle": ("v1: `on`, `pulse`", "CTL `st.resin`->`tray.resin`"),
 "organ": ("v1: `hum`, `n`, `brk`", "-"), "dynamo": ("v1: `spin`, `n`, `jam`", "-"), "maw": ("v1: `busy`", "-"), "vine": ("v1: `pods`", "-"),
 "echo": ("v1: `on`", "-"), "skinvat": ("v1: `grow`", "-"), "rest": ("-", "-"), "nexus": ("-", "-"),
}
EFF = {
 "carousel": "jam: jam; cloud: stale:ledger; band: take:hive_band:1",
 "tally": "dim: - (a false 'missing' at her last place); tangle: freeze:census:1; silence: - (`census[band].silent`); bands: take:hive_band:1",
 "shelfward": "jam_open: - (the niche out of use); bl_open: (step); bl_pawl: line_zero:mainspring@dev:0 (until `service` resets the pawl)",
 "censer": "brake: (step); cap: stop; crack: stock_spoil:resin:all; canister: take:hush_resin:4",
 "carillon": "spindle: (step); wedge: stop; muffle: - (that chime's patterns are noise until `service`); pins: lockout:24",
 "lavage": "vent: stop; jam: jam", "drover": "jam: jam", "consoler": "reed: take:voice_reed:1",
 "mimic": "wipe: stale:reel; catch: take:mimic_reel:1", "lexicon": "salt: stale:lexicon; take: take:hoard (the item in hand, by identity)",
 "ignition": "slip: stop; chain1-3: (step); chain4: line_zero:charge:0",
 "lung": "decouple, valve1, valve2: (step); valve3: line_zero:pneuma:2 + line_zero:rhythm:2",
 "orrery": "weight: jam; flask: take:haem_flask:1",
 "spinneret": "toggle: jam (the gland sealed: its `unjam` needs bloom 1); snarl: stock_spoil:clotsilk:tray; bobbin: take:clot_silk:1",
 "thorn": "latch, pin: (step); glyph: jam; drain: stock_spoil:towndust:2; flood: stock_spoil:serum:session; vials: take:serum_vial:n",
 "bellows": "puncture: stock_spoil:ichor:150; backflush: stock_spoil:ichor:tray; vials: take:ichor_vial:n",
 "bloom": "wither: stock_spoil:bloom:flask; chill: stop; flask: take:bloom_flask:1",
 "orchard": "dripflask: take:drip_flask:1; salt: take:salt:1",
 "arbour": "splint: take:splint:1; silk: take:clot_silk:1",
 "inmost": "cock: (step); closecock: line_zero:flow:2; tap: take:lumen_cell:1",
 "lattice": "housing, rings: (step); closeh: false_sum",
 "murmur": "cut: line_zero:calm@deck:0 (that deck's share from her, until `service` mends the vein)",
 "galvanic": "open: stop (the pile spent into its rod); tap: take:lumen_cell:n",
 "stepmill": "jam: jam", "galley": "crack: (step); openv: line_zero:sap:1; uncouple: stop",
 "yoke": "foul: stop", "palate": "crop: (step); valves: stale:home; gel: take:hollow_gel:1; homegel: take:home_gel:1; salt: take:salt:1",
 "somnarium": "cutclock: shift_cut", "mindseye": "smear: stale:designs; slate: take:design_slate:1",
 "mirrorhands": "scramble: stale:hands; spool: take:hand_spool:1",
 "throatway": "bleed: line_zero:pneuma:0; wheels: lockout:2; goods: take:hoard (the capsule's crate)",
 "vigil": "shade: - (her light hidden); junction, catch: (step); seal: - (2 gh of a looped picture); blind: - (the relay cut until `service`); cell: take:lumen_cell:1",
 "ganglion": "cap: (step); rod: nerve_zero:@deck:1",
 "berth": "drain: stop", "frame": "halt: stop; choke: stop (the gland makes no gem); gem: take:gem:1",
 "cocoon": "sour: stop; geode: take:gem:1 (a large one)", "loom": "snap: jam; tray: take:tray (its parts)",
 "memory": "scramble: stale:reading", "cradle": "resin: take:hush_resin:1", "organ": "crack: jam (that alcove)",
 "dynamo": "jam: jam", "maw": "jaw: jam; back: take:hoard (her own items, by identity)", "vine": "bowl: take:hollow_gel:1",
 "echo": "reed: stale:voice", "skinvat": "spoil: stale:face", "rest": "foul: stop", "nexus": "smear: stale:alloc",
}
order = "carousel tally shelfward censer carillon lavage drover consoler mimic lexicon ignition lung orrery spinneret thorn bellows bloom orchard arbour inmost lattice murmur galvanic stepmill galley yoke palate somnarium mindseye mirrorhands throatway vigil ganglion berth frame cocoon loom memory cradle organ dynamo maw vine echo skinvat rest nexus".split()
rows = ["| key | tile `st` keys the browser reads (+ generic) | renamed onto them | verbs (CONTROLS) + framework verbs | dials, sequences, locks | sabotage and loot effects (3.9) |",
        "|---|---|---|---|---|---|"]
for k in order:
    v = V[k]
    verbs = " ".join("`%s`" % x for x in v["verbs"].split())
    fw = " ".join("`%s`" % x for x in v["fw"].split()) if v["fw"] else ""
    dsl = []
    if v["dials"]:
        dsl.append("dials " + ", ".join("`%s`" % d for d in v["dials"].split()))
    if v["seqs"]:
        dsl.append("seq " + "; ".join(v["seqs"].split("; ")))
    if v["locks"]:
        dsl.append("lock " + v["locks"])
    st, ren = ST[k]
    rows.append("| `%s` | %s | %s | %s%s | %s | %s |" % (k, st, ren, verbs, (" + " + fw) if fw else "", "; ".join(dsl) if dsl else "-", EFF[k]))
open("/tmp/claude-0/s/700943689241/scratchpad/factory/plan/table22.md", "w").write("\n".join(rows) + "\n")
print(len(rows))
