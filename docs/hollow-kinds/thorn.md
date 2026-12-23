# Fever Thorn (`thorn`)

Status: built, wave D4 (WP-D4.3). Row `sentient/hollow/kspec/thorn.py`, procedure and panel `sentient/hollow/dev_thorn.py`,
words `sentient/hollow/klines/thorn.py`, model `web/js/hollow/kind_thorn.js`, pose `web/js/hollow/pose_thorn.js`, its own
checks `tests/kinds/thorn.py`.

The Hollow call it Iraeth-Nai, "the kindling tree".

## What it is

A tree of black chitin in a warm hall. A prick through the sleeve, a mild fever, and in five days her blood has learned
a town's sicknesses; the trunk presses out a serum that keeps the Hollow well above ground.

The Hollow have no immunity of their own; every one of them that walks the surface brings its sicknesses home. The hive
borrows a human's. A trunk twisted like a spine lowers two bone boughs and taps a glass thorn into each upper arm, through
the sleeve: killed germs ground from the town dust the units carry home. Membrane leaves beat dry air over her as a mild
fever climbs, and the seams of the roots glow with her warmth. Days later, on the day her blood is at its best, she is
brought back, and the root-press draws it through a glass window full of white coral that turns gold, and returns the rest.
Dust becomes doses, doses titre, titre serum, and serum sends missions out: a loop of days that only the Cantor's planning
keeps full.

## Where and how

* **Place:** deck 2 (the Sanguine Works), the Warm Gallery.
* **Places and pose:** 1, `thorn`: reclined in a chair grown from the trunk, forearms on the rests, feet on a rail.
* **Tended by:** the Cantor (who comes, and when), Seekers, Reapers, Pilots and Masks (bring the dust, take the doses),
  Wrights (refill the thorns, tap the bole, put it right), Drones (the vials).

## How it works

One woman, one visit. Which visit it is follows from her own record (`med.dose`) the moment she sits.

| visit | when | game hours | what happens |
|---|---|---|---|
| a dose | fewer than three in the course, three days since the last | 6 | 45 seconds in, the boughs come down; the fever begins 0.2 h later |
| the press | within half a day of her peak | 3 | 2.5 h of drawing and returning |
| nothing | neither is due | 1 | she only sits |

Whatever the visit, a root first puts a line in just under her left elbow, from outside, over a claw beside the rest, and keeps a sip (4 ml) in the glass: the tree knows
its women by the taste. With the line withdrawn before the boughs come, no thorn comes.

* **The fever.** It climbs 0.55 C a game hour for three hours. At 38.0 the leaves beat (0.2 C an hour, times the deck's power),
  at 38.3 a gall opens and its sap takes one degree over two hours; by itself the fever falls 0.3 C an hour. It never passes
  38.5, power or no power, and it is over inside the visit. Let out in the middle she is at 37.4 or less.
* **A thorn can miss.** The boughs wait for a still arm: a full flinch halves their pace, and one time in two the drop breaks
  on the chair. That charge is gone. A drop on its way down that is stopped (skipped, latched, no power, she is let up) goes up
  again with the boughs and is still a dose; only a drain spills it.
* **A reaction.** Two doses in a hundred disagree with her. The tree lets go within 0.3 h and never tries her again
  (`med.dose.bar`).
* **Titre.** It peaks five days after a first dose (0.5) and three days after a booster (0.9). `med.dose.peak` holds that
  moment and the Cantor calls her back by it. The tree keeps the titre of every woman it ever pricked, on whatever shelf she lies.
* **The press** makes 3 x titre doses. It takes 0.04 of her plasma an hour, stops at 0.33, and leaves her 0.35 of the titre she
  came with; three days after the next dose it is whole again, and a second press takes the same share. The 60 ml that stand in the glass are counted as gone from her while they stand there, and are hers again on
  every way out. A press stamps the day's draw (`med.draw_t`).
* **The dust.** A Wright's refill grinds one town dust into four charges. With none left the boughs hang still, and after 1.5
  hours she is not kept waiting.
* **Near or far** the same function moves the visit: a step of six hours ends where 300 steps of a second do.

## Her

Modes: `endure`, `fever`, `plead`, `watch`, `struggle`, `despair`. Events: `branch`, `dose`, `miss`, `fever`, `ease`, `press`, `return`,
`reaction`. Above half a degree of fever she talks more than she knows, half in the hall and half somewhere else. Her
flinch (`ahold.flinch`, from `struggle`) is what the thorn waits for. Lines: `thorn.<mode or event>`, `sight.thorn`.

## Chores

| job | who | when | needs |
|---|---|---|---|
| `refill` | Wright | no charge is left | a town dust |
| `elute` | Wright | serum stands on the fronds and nothing is being pressed | - |
| `collect` | Drone, Wright | a vial is in the rack | - |
| `unjam` | Wright | a bough is latched, pinned or bound | - |
| `restart` | Wright | it was stopped | - |

A unit's hands go to the boughs, the bole and the rack, never to her.

## The panel

Head: her fever. **Held**: the fever's next six hours, what pulls at it, her hands and face, her titre by the day, the course, the
press, the way out. **Machine**: the circuit, the fronds, the vial wheel, the boughs, the thorns, the galls, the tree. **Hive**: serum,
heat, dust, whose blood has learned. **Tamper**: the binding.

| verb | class | what it does |
|---|---|---|
| Fan the canopy | care | half a degree less |
| Give a gall of ease | care | one degree less over two hours; the galls fill again in four |
| Skip her dose | care | no thorn comes; the next dose waits three days. A dose she has had keeps its peak, and the Cantor its press |
| Speak to her, Tap the chair | care | |
| Press flow (dial, 0.4 to 1) | care | less of her taken in the same hours, and less made; a Wright's service puts it back |
| Return the plasma, Withdraw the line, Unbind her | release | in that order |
| Spring the chair | release | at once, and loud |
| Latch the branch, Drive the bone pin, Turn the lock glyph | sabotage | in that order: the boughs hang high and nothing works until a Wright undoes it |
| Drain the thorns | sabotage | the charges and two town dust are gone |
| Flood the column | sabotage | what is on the fronds and the rest of this press are lost |
| the overload | sabotage | breaks it |
| Take serum vials | loot | up to three, from the rack |

**The lock's clue** is the glyph on the trunk over her head: its three rings show the pattern.
**Looks:** root ember hue (the seams), leaf glow (0: dark leaves); presets Hive and Coal. A hue chosen for the
whole device wins over the ember's.

## The model

| what is seen | reads |
|---|---|
| the ember seams of the roots | `st.tmp`, her temperature |
| the leaves beat | `st.fan` |
| the boughs come down and wait a hand's breadth off her sleeves; tap, or stop short and spill the drop on the chair; stopped by anyone, they are drawn home | `st.bough` |
| the left bough latched up (it strains once), the right one crossed over it by the bone pin, the glyph alight | `st.bind` 1, 2, 3 |
| town dust in the toothed horn on the trunk's right shoulder, amber in the two glass thorns (clear when none is left) | `st.ch` |
| leaves, embers and boughs stand still and the light sinks to a quarter; boughs on their way go home | no power, stopped or bound |
| boughs slack, leaves down | broken |
| the coral turns from white to gold | `st.fr` |
| the column in the glass moves | `st.press` |
| a glass thorn ripens on the twig over the wheel; when a Wright has tapped the bole the picker plucks it and sets it in the next of twelve cups; carried away, they are drawn out one by one | `st.vi` (whole vials), `st.fr` |
| three galls on the trunk, ridged and full or shrunken | `st.gall` |
| the line from the root, over its claw, to her elbow; drawn out, it runs back into the root | `st.line` |
| the rings of the glyph | `st.clue` |

For the loading arms the model names `in` (the horn's mouth: town dust) and `out` (the wheel: vials).

## What it never does

A prick through the sleeve only, in the upper arms, and one line just under the left elbow. The fever is mild and bounded, runs only in
the tree's own session and ends on every way out. Dry air only: no mist, no water. One dose in three game days, three a course. A
reaction ends it for good and leaves nothing on her skin. The press gives back all but the plasma, goes round at most one and a
half times, and never runs within a day of another draw. Nothing crosses her chest, neck or face, and nothing touches her but
the chair, a soft tendon that lies over each wrist, the two thorns and the line.

## The row

| | |
|---|---|
| block | 499 `hdev_thorn` "Fever Thorn", chair, light 5 |
| decks, halls | 2: `warm_gallery` |
| tier | A |
| places | 1, pose `thorn` |
| release | "Unbind her" |
| power | 0.01 a place at work, let go third when a deck runs short |
| makes a game hour | heat 0.05 while a dose's visit lasts |
| makes by the event | serum: 3 x titre a press |
| uses by the event | town dust: one for four doses |
| holds | adds room for serum 6; a tray of serum 12 |
| wanted most by | the harvest doctrine |

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `tmp` | 0.05 | her fever, 0..1 = 37.0..38.5 C |
| `fan` | 0.25 | the leaves fanning, 0..1 |
| `dose` | 0 | doses given (a counter) |
| `bough` | 0 | the boughs: 0 high, 1 on their way down to her, 2 they have tapped her, 3 they missed |
| `ch` | 0 | doses left in the thorns, 0..4 |
| `press` | 0 | the root-press at work |
| `line` | 0 | the line is in her arm |
| `fr` | 0.05 | the fronds loading, 0..1 |
| `vi` | 0 | whole vials in the rack, 0..12 |
| `bind` | 0 | the binding: 0 free, 1 latched, 2 pinned, 3 bound |
| `gall` | 0.25 | the galls of ease, 0..1 |
| `clue` | 0 | the glyph's rings, written by the panel engine |

The design: plan.md WP-D4.3, controls.md 4.2.3, client_arch.md 6.15, integration.md 2.1-2.3 (docs/factory-design/design/).
