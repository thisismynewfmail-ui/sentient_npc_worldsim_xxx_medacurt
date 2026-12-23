# Mending Arbour: design

## The organism
One animal: a lying ribcage. A vertebral spine runs overhead along the board (z), four pairs of ribs come down from it and root in flared
feet; the board is its sternum, grown out of the same feet on webbing. Five long three-jointed fingers hang from knuckle capsules on the
spine, drawn by tendons that visibly shorten. An amber cage of six rings closes round one limb. Gold sap runs up two ribs, only as fast as
the machine really works. At 30 m: an arch with five hanging finger-lines. The healer stands in the gap between ribs two and three.

## The procedure as a chain of causes
1. A hurt woman is laid on the board (slot 0). The fingers FEEL along each limb (10 s) and choose the worst break; the cage opens there.
2. They SET it (20 s). This is the one bad moment: a pain spike when it goes home. The player may line up two rings on the bone lantern
   (`guide`): perfect halves the spike, poor changes nothing.
3. The bare ribs of the cage close. The bone knits at half rate and the break WAITS for a Wright to pour resin (`resin`: 1 geode, 10 ml ichor).
   So a hive short of geodes (nobody in the cocoons) mends its women slowly.
4. Cast: 0.133 a game hour x hands x (1 + 0.5 study.medicine) x 1.3 if a stolen medicine was spent on it. At 0.8 the bone holds: the
   break is over, the splint goes with her. The next break, if any, begins at 1.
5. Open wounds are DRESSED once each (one dressing from the tray, bleeding -80 %). A Drone refills the tray. Infection -0.08 a game hour.
6. Mended everywhere: the hive moves her on. "Mended for use" is the horror; no part of it is an injury.

## The healer
Slot 1 heals nobody but the patient on this board. With her there the patient's pain fades faster and the hive learns medicine from her
hands (0.02 a game hour x (1 - 0.7 hide)). `hide`: she turns her shoulder, does the clever part inside her sleeve, and the hive learns
little; the patient mends exactly as fast. Tiring work: 0.1 strain a game hour, so she is let go at 4 game hours or at strain 0.4.

## Verbs: effect and clue
| verb | effect | how one can tell |
|---|---|---|
| guide | spike x (1 - 0.5 quality) | the bright line on the bone lantern; the fingers slow |
| draught | pain -50 %, one stolen medicine | her breathing; the vaults' count |
| warm | +0.3 C toward 36.9 | vitals |
| cage dial | pressure felt | the rings stand off the limb |
| bands, fingers, free | the way out | bands hang, fingers fold up, she is out |
| splint, silk | loot from the trays | the tray empties; a wound waits longer, a Drone comes |

## Minds
Patient: endure (jokes through it), pain, calm (relief she is ashamed of), watch (studies the hands), plead (for her limb, for the woman
beside her). Healer: tend (the trade takes over), hide (thief's pride), talk (bedside manner in hell).

## Scenes that should happen by themselves
A stepmill fall ends on the board; a midwife's daughter from the next town is walked to the stool; she hides what she knows; the hive's
medicine stands still and no gauge says why. The player robs the splint tray and the next break waits.

## Open questions, answered
- eats are per event: `dev["pend"]` holds explicit zeros, events draw from the ledger themselves.
- Out of the world a body is not loaded: the slot's record carries her injuries and advances in closed form; `catch_up` gives it back.
- First free slot: a hurt woman who lands on the stool is never worked; an exit rule sends her to a cradle. A well woman on the board
  is let go.
- Nothing in the Cantor seats a healer or calls the injured in: the arbour asks (once a game hour). See needs.md.
