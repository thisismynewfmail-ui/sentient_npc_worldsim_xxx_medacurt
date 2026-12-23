# Twin Yoke (`yoke`)

*Eshoul-Kael, "the two who lift". Engine Deck, the well hall. Two places, twelve metres apart, on one bone.*

## What it is
Something long dead lies buried to the brows in the floor of the well hall. Its skull - four sockets, a long folded muzzle, tusks, a crest that runs into the neck: no beast anyone has a name for - is the pivot, and its spine lies half out of the floor to either side, five ribbed vertebrae a side, one over each of the hall's sockets. Out of the crown rises a neck of vertebrae, and on the neck rocks a beam of
black bone twelve metres long. At each end a jawbone hangs from two cords and lies across a woman's shoulders. When one bends her knees the other rises. The beam works the
skull's own lower jaw, the jaw pumps, water falls from its teeth into a trough and runs through two ribbed throats to three caged cisterns behind it. Everything in the hive that drinks, drinks this.

## The procedure
The Cantor yokes two rested women who care for each other (a tie of 0.5 or more, or kin). One rule moves the beam, and her body, the water, the panel and the model all read it:

    stroke = (1 - 0.5 (defy a + defy b)) x (1 - 0.5 (rest a + rest b))

| | |
|---|---|
| water | 8 a game hour a beam x the stroke x (0.7 + 0.3 their bond) x (0.7 + 0.3 their mean tone) x (0.5 + 0.5 bias) x the lung's rhythm |
| strain | +0.05 a game hour x bias x (1 + 0.5 her own carry) x (1 - 0.5 the other's carry); never past 0.6 |
| energy | -0.05 a game hour x bias, on top of what standing awake costs |
| shift | 8 game hours, then the night ward |

The beam stands level, with no water and no strain, while an end is empty, a hand has locked it, either woman is worn out (energy under 0.1), eased or past her session, both rest, both refuse, or the
valve is fouled. Nobody ever carries it alone. A shared rest holds half a game hour; then the beam's own weight swings it on, at half a stroke.

## The people on it
| mode | when | the beam |
|---|---|---|
| lift | the work | goes |
| carry | the other is spent, and she is kind or loves her | her strain x 1.5, the other's x 0.5; `st.car` says who |
| answer | she calls down the bone to the other end | goes |
| rest | both are tired | one: half a stroke; both: level |
| defy | she has had enough, and more so when the other has | one: half a stroke; both: level |
| wait, despair | the beam is level; hope is gone | - |

A woman who has carried a full hour for the other deepens the tie between them, and the water comes easier for it. A pair that refuses together for a game hour of a shift is parted by the Cantor and
never yoked together again. Nothing harsher follows. The empty beam raises the hive's want of water: vines and mist stop first, drinking never.

## At the panel
* **Care**: lock the beam level (an hour), ease the bias (x1 to x0.4), draw water for her, set the bars true (align lock: strain x 0.8), speak, tap the beam.
* **Release**: unyoke her, once the beam is level; release both; show the latch a sigil.
* **Sabotage**: foul the check valve (dry until a Wright clears it), turn the bar's latch (nobody yoked for two hours; the skull's pattern lock), set the counter's cam (what the hive has on file of the two under the bar counts as out of date until they are read again), break the governor.
* **Loot**: the light from a socket, salt scale from the trough.
* **Looks**: cistern glow, light in the sockets, the swing you see, the creak.

## What to watch for
The jaw works but nothing falls from the teeth: the valve is foul. The beads under the beam dim: it stands level. One woman bends deeper than the other: she is carrying. A bar hanging still: somebody got away.

## The row

| | |
|---|---|
| block | 510 `hdev_yoke` "Twin Yoke", cube, light 4 |
| decks, halls | 3: `well_hall` |
| tier | A |
| places | 2, pose `yoke` |
| release | "Unyoke her" |
| power | draws none |
| makes a game hour | water 8, heat 0.08 |
| uses a game hour | nothing |
| holds | adds room for water 20 |
| wanted most by | the labor doctrine |

How the rates are read: a beam with both ends worked.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `sr` | 1 | strokes a minute |
| `lock` | 0 | the beam locked |
| `car` | 0 | who carries for both, 0..2 |
| `cis` | 0.05 | the cisterns, 0..1 |
| `vlv` | 0 | the water main shut |
| `bias` | 0.25 | the pivot's bias, 0..1 |

## Files
`kspec/yoke.py` the row - `dev_yoke.py` the rule, the panel - `klines/yoke.py` her words - `kind_yoke.js`, `pose_yoke.js` the model and her pose - `tests/kinds/yoke.py` its own checks.
