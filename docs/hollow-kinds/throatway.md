# Throatway Station (`throatway`)

Status: planned, wave D1 (WP-D1.6). Its row (`sentient/hollow/kspec/throatway.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Kheissa-Tesh, "the swallowing ways".

## What it is

A station on the tubes that run through every deck. An opaque, ribbed, padded car carries one seated captive or a crate
of goods, swallowed along by a slow bulge of the wall; without pressure it coasts to the nearest station and opens.

The factory's circulation and the backbone of Keeper throughput. Translucent tubes of ribbed resin two blocks wide run
along the walls and down the Spine like enormous tracheae, ringed with cartilage bands; a capsule - an opaque, padded,
ribbed car with a sliding side hatch, holding one seated woman or a crate of goods - is swallowed along them by
peristalsis, a bulge racing down the tube as the bands contract, an iris of chitin plates dilating at each station.
Keepers choose by path cost: an order to another deck, or more than about 40 blocks' walk, becomes a walk to a station,
a capsule (5-20 clock s), a handoff at the far station (that deck's Keeper, or the Carillon for the hushed) and a walk
to the device. Every deck's gullet sends its goods to the Vault Hall in goods capsules, so Drones never climb. The
blindness is the point: she learns no way out. Without pressure the capsules coast to the nearest station and open, and
the Keepers walk.

## Where and how

* **Place:** every deck. The Spine: a lined 3x3 shaft from the Surface Lock beside the Maw's hood down through every
  deck in the Vital Column's wall; a station at each deck's hub (the Fold station on deck 1) and at each wing's head
  (4/6/8 by size); tubes run along each deck's Long Throat.
* **Places and pose:** 1, seated (upright on the capsule's padded seat, knees up, hands on her knees or the grab rail;
  she steps out dizzy through the side hatch; a station holds one docked capsule).
* **Tended by:** Keepers (send and meet), Drones (goods capsules), Wrights (stations, irises, stuck capsules).

## What it never does

An opaque car, never a translucent shell or a pod: she sits upright, knees up, and steps out through the side hatch -
nothing splits or opens round her. No launch unsealed, nor while her nausea is over 0.5, nor before the far deck's
Keeper is reserved; trips spaced; fail-open on any pressure loss (a capsule coasts to the nearest station and opens
itself); docking deceleration capped; fresh air in the capsule and at every station; a docked capsule with a captive
that no Keeper meets equalises and opens its hatch after 60 clock s, and she steps out at the station (her order is
kept); the player can only send her toward a way out, never into a device.

## The row

| | |
|---|---|
| block | 515 `hdev_throatway` "Throatway Station", carpet, light 5 |
| decks, halls | 0, 1, 2, 3: `courtyard`, `intake`, `hub`, `bell_well`, `landing_d2`, `recovery`, `sanguine`, `landing_d3`, `coil_hall` |
| tier | A |
| places | 1, pose `throatway`; not counted as room for captives |
| release | "Open the hatch" |
| power | 0.002 idle, let go fourth when a deck runs short |
| makes a game hour | nothing |
| uses a game hour | pneuma 0.02, sap 0.001, plates 0.025 |

How the rates are read: pneuma a trip, sap a dock, a plate every 40 trips.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `dock` | 0 | 0 empty, 1 closed, 2 open |
| `ir` | 0.25 | the iris, 0..1 |
| `pn` | 0.1 | pneuma, 0..1 |
| `lock` | 0 | the station locked |
| `bleed` | 0 | the tube bled |
| `who` | 0 | 0 nobody, 1 a captive, 2 goods |
| `clue` | 0 | the bone pins |

Its files: `sentient/hollow/kspec/throatway.py`, `sentient/hollow/dev_throatway.py`,
`sentient/hollow/klines/throatway.py`, `web/js/hollow/kind_throatway.js`, `web/js/hollow/pose_throatway.js`,
`tests/kinds/throatway.py`. The design: plan.md WP-D1.6, controls.md 4.3.9, client_arch.md 6.31, integration.md 2.1-2.3
(docs/factory-design/design/).
