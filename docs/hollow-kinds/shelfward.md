# Shelf Ward (`shelfward`)

Status: built, wave D3 (WP-D3.3). Row `sentient/hollow/kspec/shelfward.py`, procedure and panel
`sentient/hollow/dev_shelfward.py`, words `sentient/hollow/klines/shelfward.py`, model `web/js/hollow/kind_shelfward.js`,
pose `web/js/hollow/pose_shelfward.js`, its own checks `tests/kinds/shelfward.py`.

The Hollow call it Azoul-Oss, "the shelving of the stock".

## What it is

One tier of the ward: ten niches cut into ribbed bone, each long enough to lie down in, shut by a black grille that
slides up on sap. Every step taken on the sprung floors winds the springs that hold the grilles shut.

The herd's home between stations - cheaper than a berth (no stasis power) and quieter than a pen. Each device is one
tier of a gallery wall: ten niches cut into ribbed bone, 2 high, 1 wide, 2 deep, each shut by a black ribbed grille that
slides up on sap; tendon feed-tubes ripple along the tier and drip gel and water into a basin in every niche. Hundreds
of faces at grilles, tier above tier - the factory's overwhelming image of scale - and its richest social space: whisper
chains along a tier, knocking codes, songs at night, a hand through the bars toward the next niche. Every niche floor is
a sprung treadle: each step she takes winds the tier's one mainspring, so the herd's own restlessness holds the grilles
shut through a power failure - and stillness, chosen together, lets the springs run down.

## Where and how

* **Place:** deck 1 (the Fold): the Shelf Wards (the Catacomb): two long vaulted galleries 8-10 high joined at their
  heads by the Bell-Well; two tiers a wall (three in large hives) on fixed bone catwalks and stairs.
* **Places and pose:** 10, free in her niche - sitting, lying flat, curled, or standing at the grille (the pen's loose
  mind: knock, whisper, sing, comfort through the bars).
* **Tended by:** Keepers (orders in and out; bowls when the spouts run dry), Sentinels (the gallery heads), Drones (the
  spout lines), the Cantor (reads disquiet and miasma).

## How it works

The whole tier hangs on one number, `st.w`, the wind of its mainspring (0 to 1). Her body, the panel's gauge and the model
all read that number.

* **Winding.** A woman on her feet (pacing, knocking, singing, whispering, comforting) winds 0.004 a game hour; one resting
  a quarter of that. A woman who lies still on purpose gives `1 - 2.5 x still`: past `still` 0.4 her dead weight runs the
  ratchet back. A woman out of the world counts with the row's constant (`still` 0.1).
* **The dark.** When the deck's power has failed the springs alone hold the grilles, and spend 0.1 of wind a game hour.
  Spent, every grille lets go and slides up into its slot, and all ten are free (`power`). A full spring holds ten game hours; one that
  was starved or bled holds none. The kind therefore has `needs_power` False: its work must go on in the dark.
* **What she learns.** Ninety clock seconds of pacing (half as long for a quick mind) and the click underfoot means something to
  her; or a neighbour who knows tells her (eight seconds of whispering). Only then can `still` win among her modes. So
  a tier's stillness starts with one woman and spreads niche by niche, and nobody scripts it.
* **The grilles.** A lift takes 0.002 of the sap main. Under 0.25 sap the grille that rose hangs open (`st.g`) and is owed
  a Wright's `crank`; when the sap is back it comes down by itself.
* **The spouts.** Gel and water run from the hive's stock (`st.sp`). The tendon does not work in the dark: then a Keeper
  brings the hungriest a bowl of the hive's gel, again and again. With the water line low a Drone carries water, four
  game hours of it.
* **The disquiet** (`st.dq`). The mean of what the ten sound like, smoothed over two clock minutes: knocking 0.9, despair 0.5,
  pacing 0.3, rest 0.05; a song takes 0.12 off, a comforting voice 0.08. The Lull Censer reads it.
* **The miasma** (`proc.mia`). Crowding times want of washing; the Lavage reads it. She is disgusted by it, never ill.
* **The knotted thread.** Two neighbours whispering begin it; whoever holds it ties a knot and hands it to the next woman
  awake. It stays in the niche when its holder is taken, for the next one to find.

## Her

Eight modes: `rest`, `pace`, `knock`, `whisper`, `sing`, `comfort`, `still`, `despair`. Whisper and comfort need a neighbour;
comfort needs a frightened or grieving one. She remembers the dark, the thread and what the clicking was. Tone falls
0.1 a game day lying down, never under 0.3 here, and not at all while she paces; she sleeps back her energy on the ribs.

## The panel

Head: the mainspring, marked in game hours of dark. **Held**: her readings, her legs, what the tier hears of her, the
niche tumblers, "Raise her grille", the whisper log, words and taps through the bars. **Machine**: the coil, steps niche by
niche, the wind lately, what it would do if the power failed now, sap, spouts, floor lamps, disquiet, miasma, the thread.
**Find**: a name, a town or kin through every tier of the gallery.

| verb | class | what it does |
|---|---|---|
| Open the spouts | care | a drink and a portion in every basin; carried water for four game hours |
| Turn the tumblers | release | three glyphs, the ones on the lintel; the key bar slides and every grille of the tier can be raised for 36 s |
| Prise it up by hand | release | hold 3 s; no glyphs, loud; the grille stands for 30 s |
| Raise the grille, Use the sigil, Open the tier | release | one free; the bar opened without glyphs; all ten free |
| Jam a grille open | sabotage | the first empty niche takes nobody until a Wright's service |
| Open the spring housing, Pull the pawl | sabotage | the wind to 0, and none until the service: the next power failure opens the tier |
| Floor lamps | dial | 18 C (the hive's setting) to 22 C, warmer only |

The key bar is one a tier: the panel engine keeps one state a lock, not one a place.

## The model

One rib cage on its side, twenty metres long, never higher than 1.95 (the next tier's catwalk lies on its head). Eleven spines,
ribs drooping onto the black frames of ten pointed mouths, and a feed tendon with a slow bulge along the top. The middle spine is
hollow: the mainspring lies open in it. Server places map to the model's through `g.sc`, so one model serves both walls.

| what is seen | reads |
|---|---|
| a grille's bars fold up into the stone; lean and stick half way | `st.g`; `st.jam` |
| the spring's ribs draw in or splay; the beads lit round it | `st.w`, `st.bled` |
| its ratchet twitches | how many of them are walking |
| embers under the lip and in each niche | `st.lamp`; the hue is the player's |
| beads falling in a niche | `st.sp` |
| the shut bars tremble | `st.dq` |
| the glyphs over a niche | `st.clue` |

## What it never does

No restraint at all; every niche long enough to lie flat; held at 18 C or more; the springs are wound only by her own
free movement; fixed, railed catwalks and stairs, never a moving gantry; no ward illness - miasma only lowers
hygiene-linked yields.

## The row

| | |
|---|---|
| block | 487 `hdev_shelfward` "Shelf Ward Tier", carpet, light 3 |
| decks, halls | 1: `shelf_s`, `shelf_n` |
| tier | A |
| places | 10, pose `shelfward` |
| release | "Raise the grille" |
| power | 0.001 a place at work, let go fourth when a deck runs short |
| makes a game hour | mainspring 0.004 |
| uses a game hour | sap 0.002; heat 0.002 |
| wanted most by | the transport doctrine |

How the rates are read: the springs' wind a woman moving; sap a grille lift. Her gel and water are the wards' care draw,
not the tier's.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `g` | 0 | grilles open (10 bits) |
| `w` | 0.1 | the springs' wind, 0..1 |
| `sp` | 0 | the spouts open |
| `lamp` | 0.25 | the floor lamps, 0..1 |
| `dq` | 0.1 | disquiet, 0..1 |
| `bled` | 0 | the springs bled |
| `jam` | 0 | grilles jammed open (10 bits) |
| `clue` | 0 | the lintels' glyphs, written by the panel engine |

Its files: `sentient/hollow/kspec/shelfward.py`, `sentient/hollow/dev_shelfward.py`,
`sentient/hollow/klines/shelfward.py`, `web/js/hollow/kind_shelfward.js`, `web/js/hollow/pose_shelfward.js`,
`tests/kinds/shelfward.py`. The design: plan.md WP-D3.3, controls.md 4.1.3, client_arch.md 6.3, integration.md 2.1-2.3
(docs/factory-design/design/).
