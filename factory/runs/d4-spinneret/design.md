# Clot Spinneret (`spinneret`), Thyssa-Kael, "the binding thread": design

Written by the first builder (main machine, Dec 23). Nothing here has been built, run or rendered. Where it differs from CONTROLS / CLIENT the reason stands beside it. **[A]** marks an assumption to settle in the code.

## 1. The machine in one verb: it SPINS
A spinning jenny grown out of a spine. One leaning spoked wheel of bone stands on edge behind her left shoulder; its sinew band drives a comb of upright spindles on her right. Her blood goes out on her left, the pale part of it
is set by a gland's broth in a glass gutter over her head, four bone fingers draw it off as thread, the spindles twist and wind it, and what they do not need goes home into her right arm.
**The sign to read from across the hall: forward it takes, backward it gives back.** Whenever a session stops for any reason the wheel's sinew spring unwinds, the wheel turns backwards, and her blood runs home while it does. That is the
RX rule made visible, it works without power, and a player learns it by watching.

### Silhouette (06_look.md 6.6: "one leaning spoked wheel, a comb of spindles ... the only disc on edge")
At 30 m: a pale leaning wheel upper left, a comb of teeth upper right, one dark plate between them, one pink-gold glint. NOT symmetrical: one side is fed, the other works.

### Room (device frame: +x her right, y up, z back, she faces -z; metres)
Devices stand 3 m apart, the wall is at z +0.5 in small hives, the stand cell (|x| < 0.5, z < -0.5, y < 2) must stay free. So everything lives in **x -1.43..+1.43, z -0.48..+0.47, y 0..3.8**.
(CLIENT 6.14 puts the trough at z -0.6 and the uprights and rotors at z -0.9: that is where a wright, the player and she herself walk. Deviation: the machine goes over and beside her, her front stays open.)

| part | where | made with | shows |
|---|---|---|---|
| root and spine | floor (-0.28, 0, 0.36), an S up behind the plate, 5 deg lean, to the hub (-0.48, 2.30, 0.27), on as a crest to (0.42, 3.6, 0.1) | `rootFlare` 7 roots, `spineColumn` scale 1 -> .5, `boneKnot` at the hub | the organism; the crest carries the gland |
| great wheel | centre (-0.48, 2.32, 0.24), r 0.92, normal about (0.14, -0.12, -1): leaning and a little turned; z stays under 0.46 | rim = 11 overlapping curved bone felloes (not a torus), 11 `ribBand` spokes: one missing, one splinted with `tendonWrap` | turn = `sp`, negative = giving back; angle = spindle angle / 6.8 (true gearing) |
| back plate | x +-0.31, y 0.1..1.95, z 0.24..0.32, curved, dark | `carapace` in `chitin`, pad in `sinew` (never `flesh`), 5 ribs of different length from the spine gripping its edge | the calm dark plate behind her head; no bone within .25 m of her face |
| spars | two `longBone`s from the plate's flanks at hip height, 25 deg out and down, under her forearms; left ends at the settling glass, right ends in the comb's beam | SKIN bones | `rest`: 0.2 m lower; a wide sinew strap over the sleeve at each wrist |
| settling glass (left, the fed side) | leaning flask, foot (-1.0, 1.05, -0.02), 0.75 tall | `flask` lobed, clawed; `fluid` uMode 0, uSep | level = the circuit (0..200 ml): cells sink, straw plasma rises |
| glass gutter | half pipe, x -0.72..+0.50, y 2.22 -> 2.14, z -0.12: over her head, under the wheel's hub line | `glassF/B`, `fluid` silk | her plasma runs right; it clouds pink-gold after the drip: the WORK light |
| gland | lumpy ridged knot hung from the crest at (0.16, 2.78, -0.08), r 0.17, duct to the gutter | `gland`/`membF` + BREATHE | drips every 1.6/(0.2+drip) s; dark and still when sealed: the LIFE light, dim amber |
| three toggles + glyph plaques | round the gland's collar, facing the front | `horn` levers (SKIN), `glyph` instanced | the lock's clue: the plaques pulse in the lock's order, .8 s each, 1.6 s dark: the STATE light |
| four fingers | at the gutter's right lip | SKIN, 2 joints each | draw the strand off, 0.8 Hz x sp |
| comb | beam `longBone` (0.58..1.40, 1.02, 0.08); spindles at x 0.76 and 1.18, y 1.05..2.45, flyers r 0.2 (edge x 0.56: outside her head's +-.46) | chitin spindles, bone U flyers, small bone drum at the foot with quarter-turned cords to the whorls (a jenny's real drive) | (6 + 2 sp) rad/s, opposite senses; the second one winds: spool r 0.02 -> 0.07 with `bob` |
| rack | six pegs like comb teeth under a rib from the crest, x 0.56..1.36, y 2.85, z 0.2 | bobbins instanced | `rk` |
| thread | gutter lip -> flyer 1 -> guide hook -> flyer 2 | flex, sag 0.12 (1 - ten); snarled: sag 0.35 and a knot | tension; a glint runs along it (<= 2 Hz, steps <= .2) |
| blood lines | left elbow -> settling glass; glass foot -> behind the plate -> right elbow. Neither crosses her in the picture | flex, `fluid` uMode 1 | flow direction follows the sign of `sp` |

Asymmetries: one spoke gone, one splinted, one side fed, bobbins at different fill. Wear: the band's splice knot travels round (sinew + PERI). Three clocks: the gland breathes (6 s); wheel and spindles work; the bobbin comes off (about every 75 s).
Draws (budget 9 near / 2 batched far; CLIENT asks 8): bone SKIN, chitin SKIN, gland memb BREATHE, glass, fluid mesh, fluid flex silk, fluid flex blood, sinew PERI band, glow/glyph instances. **[A]** if one too many: put the strap cuffs and band into the base and merge glass into the base's glass.

## 2. The procedure as a chain of causes (GAME_HOUR = 50 clock s)
1. **Power** turns the wheel (`power_f`), the wheel the spindles: `sp` follows with a 4 s lag.
2. **The circuit fills**: 200 ml of her blood stand outside her while it runs (0.05 of 4 l), 10 ml a clock second. Counted in her blood loss from the first drop; returned on every way out but death.
3. **The glass settles it.** 120 ml of platelet-rich plasma an hour pass through the gutter. The thread takes the platelets and the clotting protein; the *serum* is squeezed out as the clot tightens and goes home with the cells. So `med.plt` rises
   0.08 a gh and `med.plasma` does not (economy_minds R4 lists only plt; with the plasma lost it would reach the frame's 0.55 exit within one session). The tightening is what one sees (`ten`).
4. **The gland drips** 13.3 ml of the hive's ichor an hour (20 a bobbin). No ichor: the drip slows, the plasma does not set, and the draw slows WITH it (rate = `ECO.rate`): the hive does not waste her.
5. **Silk**: 0.667 bobbins a gh x ECO.rate x rhythm x anatomy x (1 - 0.4 slack), gathered in `proc["bob"]`; at 1 a whole bobbin leaves: `LG.put(hive, "clotsilk", 1, dev)`, fx `hollow_bobbin`, her event `bobbin`, `rk = min(6, int(tray))`.
6. **The hive lives on it**: repairs (1 a job), regrowth (2), the Arbour's dressings. A strike here is felt in every faulty machine an hour later.
7. **It stops itself** at plt 0.35 (about 4.4 gh from rest), any open bleed, blood loss 0.1, consciousness 0.7 -> the wheel unwinds, the circuit goes home in 15 s, the Cantor sends her to the Orchard or a Cradle ("spun").
**A stopped circuit clots**, so a pause longer than 20 s rinses itself back. That is why the brake is care: it ends in a rinse, not in 200 ml left standing in glass.
**What it leaves her**: wounds bleed longer (x (1 + plt)), her forearms ache, tired; plt mends 0.25 a day, 0.5 in the Orchard or a Cradle.

### Closed forms (U8: one 1200 s step = 1200 one-second steps within 0.01)
Everything linear in time at a constant rate, with two events inside a step (circuit full, stop reached). Integrate exactly: time to the next event first, never "rate x dt then clamp". Whole bobbins by floor of the running sum.
Sub-steps <= 10 s like dev_frame would also pass; keep never-rounded sums in `proc`.

## 3. Verbs: effect, clue, what lasts
| verb | class | effect | what one sees or reads |
|---|---|---|---|
| `clamp` dial 1 -> 0.3 | care | draw and silk x clamp, end time kept | slower wheel, thinner strand; projection on the panel |
| `spars` Lower the spars | care | `rest` 1: arm touches 0.2 -> 0.12, strap slack; silk x 0.95 | spars 0.2 lower, her shoulders drop. `harsh["rest"] = "down"` or the guard undoes it |
| `brake` Brake the spindles | care | draw 0 until a wright restarts; the strand gels and is wasted (bob -0.05); after 20 s the rinse | spindles stop dead, wheel unwinds |
| `toggle` x3 (lock `seal`) | sabotage | right order: sealed = `jam` (alarm 0.1), draw stops, rinse. Wrong: the gutter's strand gels, 3 tries, then shut 30 s | clue: the plaques' pulses; also in her `watch` lines |
| `snarl` Snarl the spool | sabotage | tray and strand spoiled (0.05) | tangle; a wright rethreads |
| `rinse` > `withdraw` > `free` | release | 15 s rinse; lines out (hold 1 s); spars open, freed +0.35 | wheel backwards; lines slack; straps fall |
| `bobbin` | loot | a Clot-Silk bobbin, only when rk >= 1 | a peg empties |
| override / overload | release / sabotage (empty) | frees at once, circuit given back / breaks it | framework |
`unjam` of a sealed gland costs the hive bloom 1; rethreading a snarl costs none: two chore rows with different `when` **[A: check that kindspec allows one job twice]**.

## 4. Her mind: six modes, three voices each (samples; the full tables are in draft/sentient/hollow/klines/spinneret.py)
* **endure**: "The spar hums. I can tell how fast it runs with my eyes shut." / "One arm it takes from, one arm it pays. I keep the accounts." / "Breathe out when it drips. That way it is my drip."
* **whisper** (the whirr covers low voices): "Talk while it whirs. When it stops, look bored." / "They pass every fourth bobbin. Tell the next one down." / "I'm {first}. Say yours. Somebody ought to know it."
* **struggle** (will `slack`: she slackens at the wrong moment on purpose and the thread snarls): "Go limp on the pull. Watch it knot." / "Spin that, you crooked wheel!" / "It wants me steady. So."
* **watch**: "It winds forward when it takes. Backward, it gives. Remember that." / "The three lights over the drip have an order. I've had nothing to do but learn it." / "My gran spun flax. She'd have had words about the tension."
* **dizzy**: "Floor's further off than it was." / "Talk to me. Anything. Keep me up." / "Grey at the edges."
* **despair**: "Four bobbins. That's four of me on a peg." / "It mends them. I'm what they mend with." / "Do you suppose they notice, down there, when one of us stops?"
Event `bobbin`: watch for 3 s, disgust .08; a remark counts bobbins, never blood.

## 5. Emergent scenes to find
1. **The strike that breaks machines elsewhere.** Two women slacken together, silk falls, and an hour later the wrights stand idle at faulty devices.
2. **The plan in the whirr.** Neighbours whisper only while the spindles run; a player who brakes them to be kind also takes away their cover.
3. **She teaches the lock.** After three bobbins of `watch` she speaks about the plaques' order; the player who listens needs no clue-reading.
4. **Unwinding.** Power fails, every wheel in the gallery turns backwards at once, and for fifteen seconds the whole hall gives back.
5. **Ichor famine.** The rest niches drink the ichor, the drip slows, the thread sags, the wheel idles, she rests: a wounded garrison is a mercy here.

## 6. Open questions and my answers
* *Session length*: R3 names no `cap_h`. The plt stop gives about 4.4 gh from rest; `cap_h` 5.0, `min_h` 0.5 as the Orrery's row has them.
* *Social range*: 4.0 works for today's single row (3 m apart); 5.5 once deck2.py interleaves the spots (needs.md).
* *Is there a key for "giving back"?* The row's st keys are fixed, so `sp` runs -1..1 and its sign says it.
* *plt recovery while spinning*: `panel_math` projects a net +0.08 a gh, so no recovery of plt while the draw runs; it recovers while paused.
* *Entry*: plt < 0.08, plasma < 0.25, hb < 0.15; alloc adds `med.draw_h >= 24` to every draw kind by itself (kindspec.DRAW_MED holds plt).
* *power in the projection*: panel_math knows power but not an ichor shortage; when ichor is short the panel's projection runs ahead of the truth. Pass an equivalent power, or raise it in needs.md.
