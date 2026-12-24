# Haem Orrery (`orrery`)

The Hollow call it Morauveth-Ulm, "the turning red". Three rings of dark glass turn over a reclined woman; her blood
separates in them, the cells are kept, the rest goes back.

The factory's flesh is half alive, and flesh needs red cells the Hollow cannot make. The Orrery takes them from her: the
haem it banks is what keeps the hive's living machines warm (perfusion). With the bank empty they slacken.

## Where and how

* **Place:** deck 2, the Sanguine Hall. One place, reclined on a bone couch, a closed line at each inner elbow.
* **Tended by:** Wrights (restart, unjam and rebalance: hive-only) and Drones (they carry the flasks off). Where nobody
  sees, the hive's hand comes round by itself after 2 game hours (3 for a restart).
* **Who lies in it:** a fed, rested woman whose blood is near its best; the row's `entry` keeps the others out. She stays
  5 game hours at most and goes on to somewhere that mends her.

## What it does to her

All rates are a game hour's (50 clock seconds).

| | |
|---|---|
| the draw | 58 ml at the hive's setting and full power; less with short power, short brine, a lower governor, or while she fights the lines (up to 30 % less) |
| a session | 290 ml at most |
| her haemoglobin | 100 ml is one unit of haem and costs her 0.069 of `med.hb` (0.04 an hour) |
| the bowl | up to 250 ml of her blood outside her while the rings run; it fills in 20 clock seconds and runs home in 20 |

The bowl counts as blood lost for as long as it is out of her, and whatever ends her stay gives it back: the panel, the
override, a rescue, a transfer, a dark deck, a broken machine, the vital floor.

The draw ends for good at Hb 11.0 (`med.hb` 0.25), at the session's measure, at a blood loss of 0.12, under 0.6
consciousness, or after a minute over 130 beats a minute; before that minute is up it only waits for her heart. When it
ends, her session's end moves up to when the bowl is home, never back. The Cantor takes her out at the same marks, but
for blood loss: the machine stops itself at 0.12, and only a loss of 0.14 sends for her.

A racing heart is counted from 130 beats and goes on being counted until it is under 122. A clamped draw keeps every one
of these stops: whatever would have ended the draw then sends the bowl home. If nothing does, the bowl runs home by itself
25 clock seconds before her session's end, so she has it back when the bands open. However long a
beat of the clock is, no draw takes her past the 0.12.

Whoever is clamped, stopped or waited for costs the hive no salt and no heat and counts for no haem (`Orrery.eco_units`). Her
own hold keeps the count of what was drawn, near and far, so a save that lost the machine's record does not start her
measure over. The count ends with her session: the next one, whenever it is, begins at nothing.

One function (`Orrery.take`) says what the next stretch of time takes. The gauge, the projection, the exposure, the
tick and the far step all read it, so the panel cannot promise less than the machine does. The Draw gauge and the rings
show the draw of this moment: less while she fights the lines, nothing while it waits for her heart. What is still to come
is reckoned at the unhindered rate, the most it can be.

## What she makes of it

Seven modes: she endures, counts what drains, grows dizzy as her blood thins, shivers, bargains, strains against the
lines, or faints. Fighting costs the rings up to 30 % of their
rate: they slow, their hum sinks, and the gauge says so. Turning her head she sees
the bowl; the bowl filling, a flask let go, the bowl running home and the rings' stopping each reach her as events.

## Letting her up

*Let her up*: clamp the draw, return the bowl, withdraw the lines, open the bands. Each step waits for the one before, and
stopping at any of them leaves her no worse. *Trip the bands* does all of it at once and raises the alarm.

| verb | class | what it does |
|---|---|---|
| Ring governor | care | turns down only, to 0.3; what is left of the session shrinks with it |
| Warm the return line | care | what comes back no longer chills the arm it enters: she shivers less, and is thankful for it |
| Speak to her | care | a phrase |
| Shift the counterweight | sabotage | only with the bowl empty and the draw clamped: the rings stand until a Wright levels them |
| Press the petal catches | sabotage | the lock (three catches, in the order the machine lights them): the flasks on the rack spoil |
| Take a Haem Flask | loot | one whole flask off the rack |

No control starts the draw, speeds it or lengthens it.

## What you see

| key of `tile.st` | step | what it says | where it shows |
|---|---|---|---|
| `sp` | 0.05 | the rings' speed, 0..1: the draw as a share of the hive's rate, a tenth when nothing is drawn | their turning, the spokes' light, the hum; at speed the dark cells part from the clear |
| `bowl` | 0.05 | the bowl, 0..1 | the level in the caged glass over her |
| `tilt` | 0.1 | the couch's lean, 0..1 | its back, and she with it: 10 to 27 degrees, never so far that a skirt leaves her lap |
| `cw` | 0 | the counterweight shifted | the weight hangs low on the spine, its lever is down beside her, every ring sags to its own crooked angle and stands pale, drained of its blood |
| `ln` | 0 | her two lines: 0 out of her, 1 in and still, 2 drawing, 3 running home | the lines themselves: red and at her elbows, or dark and hanging beside the rests; their blood stands, runs up out of one arm and back into the other, or runs home down both. The glass over her head does the same, up to the bowl and back; a third tube, from the hub to the chute, falls thin while the bowl goes home |
| `fl` | 1 | flasks on the rack, 0..3 | the sealed flasks in the calyx on her right, as many as there are: a new one slides out of the chute, a taken one is lifted off |

The two lap ribs close over her as high as her own lap, and the footrest rides to her own soles, whatever her height. The
rings keep 12 cm and more from the tallest woman, hung crooked too, whether the couch lies back or stands upright; the couch stands on one root under her and carries its pad in a cradle
of ribs, clear of a long skirt's cloth.

Whoever tends it stands at her feet: the lever's end comes round to a Wright on her left (rebalance and restart at chest
height, unjam where the fallen lever lies), the calyx to a Drone on her right. No work point is on her.
A loading arm lifts flasks from the calyx (`out`, open above) and sets salt into the cup of bone behind it (`in`).

## The row

| | |
|---|---|
| block | 575 `hdev_orrery` "Haem Orrery", carpet, light 5 |
| decks, halls | 2: `sanguine` |
| tier | A |
| places | 1, pose `orrery` |
| release | "Open the bands" |
| power | 0.02 a place at work, let go third when a deck runs short |
| makes a game hour | haem 0.58 |
| uses a game hour | salt 0.01; heat 0.01, both only while she is drawn |
| holds | adds room for haem 6; a tray of haem 3 |
| wanted most by | the harvest doctrine |

Its files: `sentient/hollow/kspec/orrery.py` (the row), `sentient/hollow/dev_orrery.py` (the procedure and the panel),
`sentient/hollow/klines/orrery.py` (words), `web/js/hollow/kind_orrery.js` (model and voice), `web/js/hollow/pose_orrery.js`
(her pose), `tests/kinds/orrery.py` (its checks). The design: plan.md WP-D4.1, controls.md 4.2.1, client_arch.md 6.13,
integration.md 2.1-2.3 (docs/factory-design/design/).
