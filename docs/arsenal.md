# The arsenal: procedural weapons, wounds and the minds that carry them

Every gun, blade, prod and whip in the world is generated: a maker (one of eight), an archetype (one of 22), a rarity,
parts, a finish, traits and an element, rolled from a seed into a spec that travels with the item. 20,000 rolls give
19,900 different weapons; with condition, load and wear no two are alike. A weapon is an ordinary item instance - it
stacks to one, it is bought, sold, dropped, looted, saved - that carries its whole spec in `"w"`. What it does to a body
depends on the kind of harm (a low-calibre bullet, a rifle round, a shotgun's pellets, a blade, a club, a lash, fire,
electricity...) and where it lands, and it leaves marks that heal over days into scars, and memories, trauma and
conditioned fear that last much longer. People choose weapons by need, taste and look; most carry none; many cannot work
the ones they find.

The player starts every new world with a **Shock Stick** (a cattle prod, hotbar slot 7) and two spare batteries - the
showcase of the system: jab someone and watch the arc, their body lock, the burn it leaves, and how they look at you (and
at any prod) afterwards.

## Files

| File | What it holds |
|---|---|
| `sentient/items/weapongen.py` | the generator: palettes (`PAL`), makers (`FACTIONS`), archetypes (`ARCH`), ammunition (`AMMO`), rarities, elements, traits, legendaries, parts; `generate`, `make_shock_stick`, `upgrade_legacy`, `demo_specs`; reading a weapon (`spec`, `stats`, `describe`, `card`, `threat`); the id registry (`remember`, `lookup`) |
| `sentient/items/items.py` | the base items `wpn_<archetype>` (category `weapon`), ammunition and its components; `make("wpn_...")` rolls a weapon when given no `w` |
| `sentient/items/crafting.py` | recipes: casings, primers, bullets, slugs, cells, batteries, every `wpn_*` at its bench |
| `sentient/life/wounds.py` | damage types (`DT`), marks and scars (`add_mark`, `heal_stage`, `tick`, `client_marks`), `apply` - the wound itself |
| `sentient/life/body.py` | `Body.hit(...)` hands the new damage types to `wounds.apply`; `marks`, `mark_v`, `last_react` |
| `sentient/ai/combat.py` | `weapon_of`, `resolve` (ranged: line of sight, spread, falloff, pellets; melee: reach, aim, the prod's charge), `describe` |
| `sentient/ai/weaponmind.py` | competence and familiarity, taste (`coolness`, `colour_harmony`, `aversion`, `appeal`), `best_weapon`, `starting_weapons`, `upgrade_npc`, the aftermath of a blow (`on_hit`), seeing a weapon (`sees_weapon`), `loot_target` |
| `sentient/ai/actions.py` | `Fight` (keeps range with a gun, aims, reloads, closes in with a blade), `Brandish` (a weapon held on someone) |
| `sentient/ai/brain.py` | the candidates: looting a weapon, buying one, a guard covering whoever walks the streets with one out |
| `sentient/sim/npcs.py` | `draw_weapon`, `attack` (the whole pipeline for NPCs and the player's blows), `armed_stranger`, reloads, the snapshot fields, `wspec`, the admin op `arm` |
| `sentient/sim/interact.py` | the player's attacks (`_attack_arsenal`), reloads, the `weapon` message |
| `sentient/sim/player.py` | the Shock Stick in new worlds and old saves (`give_shock_stick`, `granted_shock`) |
| `sentient/econ/market.py` | weapons on shelves (`_arsenal`: `@guns @melee @blades @prods @hunting @sidearm @pawnarms @finds @ammo`), NPCs buying |
| `web/js/weapons/wtex.js` | the pixel painter: per-face textures in the concept images' style (ramps, bevels, grain, grip, vents, coils, hazard stripes, chitin, blades, crystals, glow) |
| `web/js/weapons/wmodel.js` | the Blockbench-style box models, one builder per archetype; `weaponAsset` (atlas + geometry, cached), `buildWeapon`, `poseLash` |
| `web/js/weapons/wicon.js` | inventory icons painted from the model's faces |
| `web/js/weapons/index.js` | `Arsenal`: the spec cache (asks the server `wspec`), projectiles, beams, arcs, flashes, smoke, casings, blood, sparks; `weaponSound` |
| `web/js/weapons/viewmodel.js` | the first-person weapon: holds, sway, aim down sights, kick, slide, reloads per feed type, swings, the prod's arc |
| `web/js/weapons/npcweapon.js` | people holding weapons (two-bone IK onto the grip and the foregrip), holsters, swings, hit reactions |
| `web/js/weapons/marks.js` | painting bruises, welts, cuts, gunshot wounds, burns, electrode burns, frost, scars and bandages onto the skin |

## How it works

### The spec

`generate(seed, faction, archetype, rarity, tech, culture, luck, ...)` is deterministic in its seed. The spec (`inst["w"]`):

| key | |
|---|---|
| `id` | eight hex digits from the seed and everything forced on the roll (maker, archetype, rarity, technology, name) - the weapon's identity: the browser asks for the spec by it and caches its model under it |
| `s` | the seed |
| `f`, `a`, `r` | maker, archetype, rarity (0 common .. 4 legendary) |
| `pal`, `pk`, `pat`, `wr` | palette ramps (`p s d m w a g`, plus `c` coils and `b` blade), its key, the finish pattern, wear |
| `pt` | parts: barrel, muzzle, magazine, stock, grip, sight, under-barrel, extras - each a variant the model builder draws |
| `st` | stats: `dmg dt rof mag rl spr ads rng rec noise jam pen ammo skill pel beam smoke` for guns; `spd reach chg shk` for melee; `wt dur` |
| `el`, `tr` | element (`fire shock cryo toxin neural plasma`) and traits (`hollowpoint ap quickdraw extended precise rapid heavy light silent rugged volatile bloodletter merciful twin overcharge chain keen brutal longreach`) |
| `pc`, `gl` | projectile colour and glow colour |
| `nm`, `mf`, `fl` | name ("Hushed Choir-Spike Longshot" - never the same root twice), maker's name, a legendary's flavour line |

The instance around it: `{"k": "wpn_<archetype>", "n": 1, "d": durability, "ld": rounds in the magazine (charges in a prod's
battery), "name", "value", "w": spec}`.

### Makers and who carries what

| maker | key | people (`cultures`: weight) | look |
|---|---|---|---|
| Ashen Scrapworks | `scrap` | ashen | rusted scrap, copper and plum, molten cracks |
| Consortium Foundry | `foundry` | iron (and stone, meridian, hearth...) | steam-age copper, brass and blued steel, rivets |
| Meridian Arms | `meridian` | meridian (neo, iron...) | service polymer, khaki, desert tan |
| Prefecture Neonworks | `neon` | neo | khaki and violet, jade, white and cyan, black and pink, glow |
| Keeper Relicworks | `relic` | elder | gold, teal and ivory, engraved; crystals |
| Hollow Bioforge | `hollow` | none - alien | chitin in crimson, teal, magenta and bone; veins, spines; lumen cells |
| Hearthwood Gunsmiths | `oldworld` | hearth, frost, sun, aurelian, verdant, stone | walnut and iron, black and brass, engraved silver; flintlocks |
| Lattice Prototype Works | `proto` | (rare everywhere) | teal prototypes, hazard stripes, copper coils |

`culture_makers(culture)` gives a people's makers; `pick_faction` weighs them by the town's technology. Hollow weapons
enter people's hands only as salvage: a pawnshop's rare piece, an explorers' lodge's find (`@finds`).

At world creation `weaponmind.starting_weapons` arms people by trade, people, temper and purse - guards and soldiers (a
sidearm, often a long gun), hunters, farmers and shepherds (a shotgun or a prod), butchers and cooks (a knife), gunsmiths,
the Ashen, the rough, the rich who want something fine to show - and no child ever. It draws from a stream seeded by the
person's id, so the rest of a person comes out exactly as it would without the arsenal (`life/npc.py _starting_items`).
People from older saves are upgraded once when they wake (`upgrade_npc`, flag `wv`): their old fixed weapons become
procedural ones of their people's make.

### Competence

`competence(n, inst)` (0..1) is the person's skill (`firearm`, `energy`, `melee`) times how familiar the weapon is
(`familiarity`: their people's makers, their trade's archetypes, `wxp` practice with it). Below `CAN_FIRE` (0.12) they
cannot work it at all - a farm girl with an alien raygun - and it is a club in their hands (`effectiveness`); below
`CLUMSY` (0.38) they aim badly, fumble reloads and may drop it; `EXPERT` (0.72) and up they are quick and steady. Using a
weapon teaches it (`learn`). The browser shows the difference: `wst: ["awk"]` holds it at the hip, wrong, the muzzle
wandering.

### Taste: why someone wants a weapon

`appeal(n, inst)` adds up protection (need: fear, past assaults, trauma, the town's danger), coolness (rarity, the
exotic, a person's tags - flashy, gothic, punk...), how it goes with their outfit (`colour_harmony` of the weapon's
palette against their clothes), value to the greedy, and their people's taste for its maker (`CULTURE_TASTE`), against
aversion (the gentle, the pious, a phobia of the very thing that hurt them). Children under 16 never want a gun; under 12
nothing but a stick. The brain turns appeal into `PickUp` (a weapon lying in view, a body's - `loot_target`) and `BuyAt`
(a gunsmith, an armoury, a pawnshop); the reasons are spoken (`want_line`). Nobody loots in the thick of danger: a death
before their eyes sends people running (and someone who was just hurt by a kind of weapon may now want none at all), so
it is later, the panic past, that the greedy, the desperate and the hard come back for what lies by a body - everything
the dead carried falls scattered round them (`_death`). A full pack is no bar: the least of what they carry (nothing they
treasure, wear or fight with) is set down to make room (`npc_pickup`). A gun they can't work and don't need is little
use to anyone but the greedy (who see its price).

### Damage types and wounds

`wounds.DT` describes each type: which tissue it harms, bleeding, fracture and organ chances, pain, how armour stops it,
the mark it leaves, stagger, exit wounds. `bullet_lo` and `bullet_hi` (calibre), `pellet`, `kinetic`, `plasma`, `burn`,
`shock`, `whip`, `cryo`, `toxin`, `neural`, `cut`, `chop`, `pierce`, `blunt`, `bite`... `Body.hit` passes these to
`wounds.apply`, which returns the events (`drop`, `knockdown`, `buckle`, `convulse`, `spasm_arm`, `cry`, `arrhythmia`...) and
the reaction the browser plays (`r`). Electricity: a pain spike, a tremor that lasts, adrenaline; to an arm the hand
opens (what it held falls) and the arm locks out shaking; to a leg it buckles; to the body it convulses and may knock
them down or stop the heart. A lash raises welts and makes them recoil. Marks (`body.marks`, at most 28, merged when close)
record part, kind, severity, where on the part (face, u, v, angle), when and by whom; they heal through stages over days
(`HEAL`), some leaving scars (at most 10). `client_marks` sends them to the browser, which paints them onto bare skin
(`marks.js`) - and blood soaking through clothes.

### The aftermath in the mind

`weaponmind.on_hit` after every blow that lands: fear and anger by persona and by how often it has happened, shame when
whipped in public, a memory (`assault`: "Wanderer shocked me with a shock stick - my right arm"), a trauma record
(`ai/trauma.py`: `shocked`, `whipped`, `shot`, `burned`, `cut`, `stabbed`, `beaten`), and a conditioned fear of that kind
of weapon (`wfear[archetype]`). Later, seeing one (`sees_weapon`, from perception) brings the fear back before the
mind catches up - a flinch (`fl` in the snapshot) - and anxiety; aimed at them, fear by the threat (`threat_seen`) and
their courage (steadier if weapons are their trade). Fear and trauma feed everything else they do.

### People using weapons

`draw_weapon(n, dist)` picks the best weapon for the distance (`best_weapon`: effectiveness by competence, range and
ammunition) and sets it in hand (`held`, `hw`, `wdrawn`). `Fight` keeps a gunman at range with a line of sight, aims
(longer for the clumsy and the frightened), fires through `attack`, reloads from the pack when empty (`reload_until`, the
snapshot's `wst: ["rl", total, left]`), switches to a blade when out of ammunition, and closes in with a blade or a club.
`attack` runs the whole blow: a weapon they can't work becomes a club (with a line), an empty magazine a reload, jams,
fumbles, the round out of the magazine, practice, wear; then `combat.resolve`, the wound, the reaction, the screams, the
witnesses, the dead. A guard who sees someone walking their town's streets with a weapon out covers them (`Brandish`
with `holstered`: their own weapon drawn and on them, "Put that away!") until it is put away ("Good. Keep it that way."),
never their own party or a fellow guard.

A person told to hold still (F6's **Hold still**, the harnesses: `Stay`) stays where they stand facing the player for
half a minute - pinned: nothing they decide, nor a blow, takes them out of it - so a reaction or a mark can be watched.

### The player

Left mouse fires (held: automatic weapons keep firing at their rate) or strikes; right mouse aims down the sights; R
reloads; H draws or holsters. Aimed, iron sights are looked over; an optic (its own part, `optic`) is put out of the way
and its reticle drawn instead - a red dot, a holographic ring, a crystal's diamond, in the weapon's glow where it has
one - and a scope fills the view, black past its glass, its crosshair ruled with mil dots, at its zoom. The browser casts the shot itself - one ray per pellet through the weapon's spread cone
from the eye, against the people models (`person.partAt`: which body part, which face of it, where) - and sends the hits
with the attack; the server checks them (range, line of sight) and resolves them as for anyone.

### The browser

The spec cache asks for unknown ids (`wspec`); snapshots carry `hw` (the weapon in hand), `hol` (up to two holstered),
`wst`, `ko` (knocked down), `fl` (a flinch), `mk`/`mkv` (marks, sent when they change). Effects arrive as `fx` messages
(`shot`, `melee`, `arc`, `reload`, `jam`, `drop_held`) and blows as `hit` (`{id, by, part, r, sev, dt, dir, ev}`); the
player's own weapon state as `reload`, `ammo`, `jam`, `dry`. Whatever glows is drawn twice (`deepOf`): its hue, deep and
saturated, painted over the scene, and the light added on top - light alone is white against a bright wall, and a
weapon's projectile colour would be lost by day.

Models are boxes on a grid of units (`WEAPON_TEXELS_PER_SKIN_PX` = 5 to a skin pixel), each face painted in the style of
the concept images (`weapon_concept_images/`) at `TEXEL_DENSITY` texels a unit (0.62: the art's chunky pixels, measured
from the images), all faces packed into one atlas per weapon with a glow map. The builders' proportions follow the art:
`node tools/weapon_gallery.mjs --set concept` sets each image beside its look-alike and measures both silhouettes. A
palette may say which ramps a framed panel takes (`fr`: the rust scrapper's orange edging round dark plate). Moving parts
are their own pivots (`mag`, `slide`, `bolt`, `drum`, `cyl`, `prongs`, `trigger`); a whip's thong is a chain (`lash`,
posed each frame by `poseLash`: it hangs, sways, trails back on the wind-up and rolls out to the crack). Anchors (`grip`,
`fore`, `stock`, `sight`, `muzzle`, `magwell`, `tip`) place hands, flashes and effects.

People hold a long gun with its stock in the right shoulder and both hands on it (two-bone IK; the support hand slides
back along the handguard to where it can reach), a pistol out in both hands or low in one, a heavy gun at the hip, a
blade or a club up on guard and a prod or a spear levelled along the forearm; swings are keyframed from the guard and
back. Reactions: a head snap, doubling over, an arm flung and clutched, a leg buckling, an arm locked out by a current,
the whole body seized, a lash's recoil, and the tremor afterwards.

## How to extend it

**A new archetype**

1. `ARCH[...]` in `weapongen.py`: kind, hand, skill, ammunition class, stat ranges, length, nouns, value.
2. Add it to the makers that make it (`FACTIONS[...]["arch"]`), and to `ARCH_PARTS` for its parts.
3. A model builder `ARCH.<name> = (K) => {...}` in `wmodel.js` with its anchors (`grip`, and `fore`, `stock`, `muzzle`,
   `magwell`, `tip` as it has them), a hold in `viewmodel.js HOLD` and (for melee) `MELEE_PITCH`; in `npcweapon.js` add it
   to `LONG`, `HEAVY` or `PISTOL` (or it is held in the fist).
4. `DEMO_MAKERS` for its palette icon, a recipe in `crafting.py`, a profession in `PROF_ARCH` if a trade knows it.
5. Run `tests/test_arsenal.py` and `node tools/weapon_gallery.mjs` and look at it next to the concept images.

**A new maker**: `FACTIONS[...]` (cultures, archetype weights, palettes, stat multipliers, technology, elements,
prefixes, model names), its palettes in `PAL`, part bias in `FACTION_PART_BIAS`, `CULTURE_TASTE` and `EXOTIC` in
`weaponmind.py`.

**A new damage type**: `wounds.DT` (and `HEAL`, `SCAR_KINDS` for its mark), a drawing in `marks.js`, a reaction in
`npcweapon.js _reactions` if it has its own, a trauma kind in `trauma.py` and `weaponmind.TRAUMA_KIND`.

## Pitfalls

* **Never draw from someone's own random stream for the arsenal.** People, towns and stores are made from shared seeded
  streams; one extra draw shifts everything made after it (and the tests that build worlds notice). Seed a stream of the
  arsenal's own (`random.Random(hash64(id, "arms"))`), as `_starting_items`, `upgrade_npc` and `demo_specs` do.
* **The spec is the weapon.** Saved instances keep their spec; regenerating from the seed after a generator change would
  change weapons people own. Bump `GEN_VERSION` and keep old specs readable instead.
* **A weapon's id is how the browser knows it.** Anything the browser draws (held, holstered, dropped) must be in the
  registry (`WG.remember(inst)`) so `wspec` can answer.
* **The tick is shared.** Perception calls `sees_weapon` for every person with a weapon out in view: keep it cheap (it
  remembers what it saw for 25 s).
* **The Hollow's castes fight with their own lash and claws** (hollow/alien_actions.py); the arsenal does not arm them.
