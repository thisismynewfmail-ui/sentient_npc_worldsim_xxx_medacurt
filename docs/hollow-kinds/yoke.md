# Twin Yoke (`yoke`)

Status: planned, wave D2 (WP-D2.1). Its row (`sentient/hollow/kspec/yoke.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Eshoul-Kael, "the two who lift".

## What it is

A beam of black bone rocking on a pivot like a skull, with a yoke at each end. Two women who care for each other work
it, one down as the other rises, and lift the hive's water from the rock.

The factory's water. A rocking beam 12 blocks long of black bone on a pivot like an animal's skull, a woman at each end
with a yoke-bar curved like a jawbone across her shoulders: as one steps down the other rises, and the pivot drives the
well's piston into the cisterns. No crown: the hive pairs women by what it knows of their bonds (kin, friends from one
town - the Memory Loom's profiles), because pairs who care lift most, and its lever is the bond itself - a defiant pair
is parted. When one tires the other may carry for both; both may rest; both may defy. The most sentient machine in the
factory: it runs on two women's care for each other.

## Where and how

* **Place:** deck 3 (the Engine Deck): the Well Hall over the aquifer (wet green-lit walls, cisterns of translucent
  bladders); the water main rises through the column.
* **Places and pose:** 2, standing (at the beam's ends, the yoke-bar across the shoulders, hands on its grips in soft
  loops, stepping in place, facing each other).
* **Tended by:** Keepers (pair them; part a defiant pair), Wrights (the valve), Drones (water carried by hand when it
  fails), the Cantor (staffs it below cistern 0.4).

## What it never does

No crown - the choice to carry, rest or defy is theirs; the beam locks level when either one's energy falls under 0.1;
water always at hand; sessions at most 8 game hours; bonds are kinship and friendship only.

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

Its files: `sentient/hollow/kspec/yoke.py`, `sentient/hollow/dev_yoke.py`, `sentient/hollow/klines/yoke.py`,
`web/js/hollow/kind_yoke.js`, `web/js/hollow/pose_yoke.js`, `tests/kinds/yoke.py`. The design: plan.md WP-D2.1,
controls.md 4.3.4, client_arch.md 6.26, integration.md 2.1-2.3 (docs/factory-design/design/).
