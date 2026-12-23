# d2-arbour: docs text for the closer

**Table of kinds**: `arbour`, Mending Arbour, block 503; places: patient (`arbour`, lying), healer (`healer`, standing). Its page: docs/hollow-kinds/arbour.md.

**What it does**: a ribcage grown from the floor over a bone board. It dresses open wounds, feels for a break, sets it (the set can be guided: it hurts half as much), closes a cage of ribs round the limb; a Wright pours resin and the bone knits 0.133 a game hour up to 0.8, then it holds. Limbs only; splints and dressings from outside only; sedation never above 0.3.

**Economy**: a cast costs 1 geode and 10 ml of ichor (the chore), a dressing 1 clot-silk, a stolen medicine makes the break knit 1.3 times as fast. `makes` and `eats` are 0: nothing goes by the hour. With a healer the hive learns medicine (`ECO.learn`, 0.02 a game hour); a healer who hides her craft teaches nothing and the patient loses nothing.

**Med record**: `med.inj = {part: 0..1}` (shared with WP-28 section 5), absent when she is whole.

**st keys**: those of the stub (`lim knit cg fing clue`); none added. `clue` belongs to the panel engine.

**Modes**: the healer's mode is `chat`; `talk` is the framework's word.

**Placement** (replaces CLIENT 6.19's numbers): the machine is centred one cell before its anchor. Seats: patient [0, 0.66, -0.65, PI], healer [0.82, 0.05, -1, PI/2].
