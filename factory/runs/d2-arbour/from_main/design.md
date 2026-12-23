# The Mending Arbour - design (first builder, main machine, 09:50 UTC Dec 23)

Status: reasoned from reading the code at f43b66c; nothing here has been run. Facts with file:line are in notes.md; faults in shared code in needs.md.

## 1. One organism
A ribcage that grew out of the rock wall and learned to hold a broken arm. ROOT: one bone root in the back wall (z +0.5) at the floor, `rootFlare`; from it a spine climbs the wall and arches forward over the board
(`ribArch` along z: 4 band ribs, a vertebral keystone); the board hangs in the arch like a tongue on a stalk; five jointed bone fingers hang from the keystone on sinew tendons, a hand without a palm.
Silhouette at 30 m: an arch with five hanging finger-lines over a sloped board (its sigil too), amber light low in the middle where the cage is.
Contrast must sit in the silhouette (LESSONS 2: the hall's light can be any hue): pale matte bone arch and fingers, near-black board and tendons, one warm amber cage.

| living part | st key | what it shows |
|---|---|---|
| which limb the fingers stand round | `lim` 0..4 | 0 nobody hurt: fingers folded up; 1 L forearm, 2 R forearm, 3 L shin, 4 R shin |
| fingers' reach and figure-of-eight | `fing` 0/.25/.5/.75/1 | 0 folded, .25 feeling along the limb, .5 dressing, .75 setting (traction), 1 the cage held. Needs one meaning table, shared by server, lamp `fingers` and client |
| resin cage closing round the limb | `cg` 0..1 (step .25) | scale 1.8 -> 1.0; the Wright's pour makes it start; opens again when she is mended |
| glow inside the cage | `knit` 0..1 (step .05) | dull amber at 0, warm at .8 (`uI = .2 + .6*knit*pulse`, .3 Hz, glowStep) |
| the two alignment rings on the lantern | `clue` | exact lock pattern for `set`, only while setting |
| power, jam, sabotage | generic keys | tendons slacken and the fingers hang (jolt never a sag of HER), rings stop |
With the healer at her stand the fingers slow to half and two of them hold still over her hands (the lattice is learning): she can see she is being copied, which is what gives her `hide`.

## 2. The procedure: a chain of causes (one limb at a time, worst first)
1. `feel` (~12 s): fingers feel along her limbs; choose the worst (open fracture > fracture > bleeding wound > wound). A whole woman: they find nothing, fold, she is asked "done".
2. `dress` (~20 s, open wounds): needs 1 clotsilk from the tray; bleeding x0.2 (-80 %), part dressed. No silk: the wound waits, the `carry` chore is open and the panel says why.
3. `set` (~45 s of traction; long enough for a player to open the panel and turn two rings): event `set` (pain spike; a good alignment halves it). Her pain is worst here and only here.
4. `cast`: device-level `proc["cast"] = "wait"` opens the Wright's `resin` chore (1 geode, 10 ml ichor); no geode dust: a plain resin cast by itself after the unseen time, knit x0.5. `cg` 0 -> 1 as it cures.
5. `knit`: 0.133/gh x rate to 0.8 (6 gh), per broken part in `proc["s"][0]`; infection -0.08/gh; at 0.8 the `frac` flag clears, hp back to 0.8 max; next limb, or
6. mended: cage opens, the splint goes with her, ask "done" -> niche.
Rate = 0.133 x (1 + 0.5 study.medicine) x ECO.rate(hive, dev) x (1.3 if a stolen `medicine` was spent on the injury) x (0.5 without geode dust).
Chest, back, neck, head, hips: nothing is set and nothing touches them; "rest and back support" = med.bone +.02/gh and a time limit so that they never hold her there for ever.
Thighs and upper arms: traction at the ankle / wrist; the fingers never go above the knee or the elbow. Touches name the real part through `devices.sense` (pressure .2).

## 3. The healer (slot 1): a second person, not a second machine
- Session 4 gh (`session_s` returns it for slot 1, None for slot 0); she may stop (strain >= .4, or she says so): soft loops, never force.
- What she gives: `medicine` study +.02/gh for the hive. While she `hide`s: x.3, the patient still mends at the FULL rate (she only hides how).
- She talks to the woman on the board (branch lines; each knows the other is there); her calm lowers the patient's fear a little; the patient's cries raise the healer's strain. That coupling is the scene.
- `free` for her stands alone; no toll: load 0 (healer flag).

## 4. Emergent scenes to check by watching
a) Two broken women, one board: the worse one is called first; the other waits in a niche and is called when the board clears.
b) A clever healer teaches the hive, the Cocoon's fractures knit faster; a stubborn one hides it and the hive's `medicine` stalls: visible on the panel's skill meter, and the Cantor may move her.
c) The player halves the cage pressure and gives the draught: the patient sleeps through the set; the hive notices the missing medicine at the next service.
d) Sabotage: loot the splints and the next fracture gets a silk sling: slower knit, a line in the log, a `carry` chore.

## 5. Modes (voices; three each to start the words from)
Patient `endure`: "Don't look at it. Count the ribs of this thing instead." / "It's only an arm. I have another." / "You hold still for a horse, you can hold still for this."
Patient `watch`: watches the bone fingers as one watches a stranger's dog. Patient `calm`: relief she is ashamed of. `plead`: bargains with the healer, not the machine.
Healer `tend`: talks to her patient while her hands work. Healer `hide`: does it a beat slower than she needs to, and looks away from the fingers that copy her.
Healer `talk`: gossip and names; asks after the patient's kin to keep her awake.

## 6. Open questions with my answers
- Hurt woman sent to the healer's place (nobody checks roles per slot): the kind handles it: she waits seated, is dressed there, goes to the board by D.transfer when it is free. See needs.md 1.
- Who sends the injured? Nobody yet (needs.md 2): `work()` calls the worst injured captive itself with BG.move(prio 2) when the board is free and no order stands for her.
- Healing trades: no table exists; define in dev_arbour: healer, herbalist, physician, nurse, midwife is NOT usable (reproductive word: never in our text).
- `lying` pose, head end at +z in the rock wall: CLIENT's `[0,.62,.05,PI]` is wrong for the stamped alcove; seat [0, .62, -.45, PI], healer [.95, 0, -1.0, PI/2]. board/arch/fingers about z -.6..-1.0, nothing behind z +.5.
