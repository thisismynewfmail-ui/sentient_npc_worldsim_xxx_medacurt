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
| `sentient/life/anatomy.py` | what lies under the skin and what comes of it when it is hit: where each organ, vessel and nerve lies in each part (`INSIDE`), the way in (`through`, `struck`), what goes on in there afterwards (`tick`), what shows of it (`signs`, `voiced`, `legs_back`, `gait`), and a doctor's hand in it (`cared`) |
| `sentient/life/body.py` | `Body.hit(...)` hands the new damage types to `wounds.apply`; `marks`, `mark_v`, `last_react`, `inner` |
| `sentient/ai/combat.py` | `weapon_of`, `resolve` (ranged: line of sight, spread, falloff, pellets; melee: reach, aim, how ready the other one is, the prod's charge), `describe` |
| `sentient/sim/struck.py` | what a blow does to whatever someone was doing: `grit`, `land`, `reel` and `down`, a shove into a wall, clothes on fire, and what is left of it (`lasting`: a limp, a bad arm, a hand on the wound) |
| `sentient/sim/stains.py` | blood that stays where it fell (`Stains`, `session.stains`): the trail, the pool, the spray and the wall behind a hit, footprints out of it; drying, rain, a block dug from under it, the end of it; saved in `stains.json`, told to the browser as `stains` |
| `sentient/sim/beasts.py` | animals struck: what has them (`land`), what they can take (`wound`), how much heart it leaves them (`daunt`, `breaks`), whom they keep clear of afterwards, a lame leg; no standing in the middle of whoever they bit (`between_bites`); cattle shy from a prod that missed them (`missed`) |
| `sentient/ai/weaponmind.py` | competence and familiarity, how far off a shot goes (`wobble`) and when the next one comes (`rhythm`), taste (`coolness`, `colour_harmony`, `aversion`, `appeal`), `best_weapon`, `starting_weapons`, `upgrade_npc`, the aftermath of a blow (`on_hit`), seeing a weapon (`sees_weapon`), `loot_target` |
| `sentient/ai/gunpoint.py`, `gunpoint_lines.py` | a weapon seen from the other end of it, from the side, and heard round the corner; the player's orders at gunpoint; what is said (some 400 lines, by who they are) |
| `sentient/ai/melee.py` | fighting at arm's length: distance, the blow drawn back, guard and dodge, how far a quarrel goes, somebody down |
| `sentient/ai/handling.py`, `handling_lines.py` | what people do with a weapon they are not using on anybody: how they carry it, look it over, clean it, practise, show it, give it, sell it, tell of one lying about |
| `sentient/ai/aftermath.py` | what other people do for whoever has been hurt: who goes, what they look at, press on, bind, ask and tell the guard; the dead; who comes running to a scream (actions `Aid`, `Tended`); and what the hurt do for themselves: call out (`helpless`), go to a doctor (`Seek`), lie down until it is better (`LaidUp`) |
| `sentient/ai/spoils.py` | weapons on the ground: taking one up by hand (`take_up`), what lies by the dead (action `FromTheDead`), who minds, giving it back, and one that lies there in the middle of a fight (`at_hand`) |
| `sentient/ai/outofreach.py` | somebody they cannot get at: what shows of them over a fence or up on a ledge (`within`), a place to shoot from (`vantage`), and, where there is no way, what they do instead (`step`) until they have had enough (`letbe`, `left`) |
| `sentient/ai/chase.py` | one runs, another runs after them: how long it is worth it (`pursuit`, `patience`), where to with somebody behind them (`flight`, `_places`), what somebody does who is gone for (`way`: stand, back away, run), enough of a brawl, and keeping out of each other's way afterwards (actions `Breather`, `GiveGround`, `KeepOff`) |
| `sentient/ai/traces.py` | what people make of blood on the ground: who sees it (`sees`), a look at it, down on a knee by it, after it to where it stops (action `Trace`), telling somebody (`TellBlood`), scrubbing it off their own floor (`Scrub`) |
| `sentient/ai/law.py` | what a guard does about a theft, a brawl, somebody with a weapon out: `answer`, `took`, `struck`, the action `Arrest`; somebody who got away, and is seen again (`cold`, `after`) |
| `sentient/sim/voltage.py` | the current of an NPC Display Stand, the Shock Stick's own through the cuffs: the way it takes (`way`), a jolt before it comes (`plan`) and as it comes (`jolt`), what piles up and ebbs (`ebb`), the snapshot's `disp.el` (`state`), what stays (`n.d["volts"]`, `fade`) |
| `sentient/ai/shocked.py`, `shocked_lines.py` | what it does to a mind: the held one's modes and words, those who see it, a rescuer's hands on the plate, the days after |
| `sentient/ai/actions.py` | `Fight` (keeps range with a gun, aims, reloads; asks `melee.py` up close), `Brandish` (a weapon held on someone) |
| `sentient/ai/brain.py` | the candidates: looting a weapon, buying one, a guard covering whoever walks the streets with one out |
| `sentient/sim/npcs.py` | `draw_weapon`, `attack` (the whole pipeline for NPCs and the player's blows), `armed_stranger`, reloads, `witness`, the snapshot fields (`_snap_arms`), `wspec`, the admin op `arm` |
| `sentient/sim/interact.py` | the player's attacks (`_attack_arsenal`), reloads, the `weapon` message |
| `sentient/sim/player.py` | the Shock Stick in new worlds and old saves (`give_shock_stick`, `granted_shock`) |
| `sentient/econ/market.py` | weapons on shelves (`_arsenal`: `@guns @melee @blades @prods @hunting @sidearm @pawnarms @finds @ammo`; `MODERN_GOODS`, `_rounds`), what a shop offers for yours (`store_view`), people buying |

In the browser, all in `web/js/weapons/`:

| File | What it holds |
|---|---|
| `kit.js` | the solids a weapon is built of: boxes, bars on their edge, tapering blocks, eight-sided drums; `TEXEL_DENSITY` |
| `fittings.js` | what goes on any gun: barrels, muzzles, magazines, grips, sights, what hangs under the barrel, stocks, a maker's extras |
| `guns.js`, `blades.js` | how each maker builds each kind, after `weapon_concept_images/` (`GUNS.<archetype>`, `BLADES.<archetype>`) |
| `wtex.js` | the pixel painter: per-face textures in the concept images' style (ramps, bevels, grain, grip, vents, coils, hazard stripes, chitin, blades, crystals, glow) |
| `wmodel.js` | puts them together: the boxes, one painted atlas a weapon, the parts that move, the anchors; `weaponAsset` (cached), `buildWeapon`, `poseLash`, `defineModel` |
| `ammo.js` | rounds, shells, cells, batteries, casings, primers, powder as models of the same make: the icon, the thing on the ground, the thing in the hand in a reload |
| `wicon.js` | inventory icons painted from the model's own faces |
| `index.js` | `Arsenal`: the spec cache (asks the server `wspec`), projectiles, beams, arcs, flashes, smoke, casings, blood, sparks; `weaponSound` |
| `viewmodel.js` | the first-person weapon: holds, sway, aim down sights, kick, slide, reloads, swings, the prod's arc |
| `reload.js` | a reload by how the weapon feeds: one account of it for your hands and for everyone else's |
| `volt.js`, `current.js` | the stand's current: the body it goes through (`VoltBody`: numbers only), and what is to be seen and heard of it (`Current`: strands, bones, sparks, smoke, a heart) |
| `npcweapon.js` | people's weapons: which hold, act, blow or reload is on, one easing into the next, both arms solved onto the weapon (`ik.js`), drawing and putting away, holsters |
| `holds.js` | where each kind of weapon is on somebody as they stand, walk, run, keep it ready, aim it - or hold it wrong |
| `strikes.js` | the blows: 31 of them, drawn back, driven in to the place they land, and what the weapon does then |
| `handling.js` | 28 things people do with a weapon in their hands: check the action, sight along it, try the edge, toss it, wipe it, clear a jam, show it, hold it out, puzzle over it |
| `reactions.js`, `moves.js` | how a body takes a blow: the jolt (springs), the move (158 of them, by what did the harm, where, and what it did inside), what is left of it |
| `beasts.js` | how an animal takes a blow: its own jolt and moves, the leg it nurses, over on its side and up again, the marks on its hide, its voice; where on it something was aimed (`partAt`) |
| `fall.js` | going down, lying there, getting up again; where they have come to lie (`lies`) |
| `aid.js` | hands on somebody else: on the wound, round the arm with a bandage, on the neck for a pulse, wherever the other one's body has got to |
| `barred.js` | blows at what is in the way, a stone taken up and thrown, what flies off either |
| `lying.js` | a weapon nobody has hold of: how it tumbles, knocks, comes to rest flat on its side, slides when it is kicked |
| `poses.js` | what people do about a weapon on them, beside them or heard: hands up, on their knees, behind somebody, ears covered... |
| `impact.js` | what a blow looks and sounds like where it lands, by the kind of harm; the cry; what you feel of one |
| `ablaze.js` | somebody on fire: flames, smoke, steam |
| `bleed.js` | blood that comes by itself: an open artery that spurts with the heart, drops off a wound, a fit of coughing and what comes up with it |
| `stains.js` | blood on the ground and on walls: each stain worked out from its own numbers, a texel at a time, laid over whatever is there - a step, a carpet, a table - and lit as the world is; and the scrubbing of it |
| `marks.js` | painting bruises, welts, cuts, gunshot wounds, burns, electrode burns, frost, scars and bandages onto the skin, and onto a face without covering its eyes (`paintFace`) |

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

An item of ammunition is not always one shot: a bullet or a shell is, a cell is several (three times as many for a beam) and a
battery pack fills a prod (`shots_per`, `items_for`, `fill`). A flintlock holds one, a double gun one for each barrel.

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

### Shops

A gunsmith, an armoury, a smithy, a machine shop, the stables, the lodges and a pawnshop each keep the arsenal's goods that suit
them (`STORE_GOODS`, the entries with an `@`), made by the makers of the town's own people at what its technology allows, finer the
finer the shop. Where people know how to make guns an armoury and a bowyer sell them too, and a village store keeps cartridges
(`MODERN_GOODS`); a gunsmith of its own is a thing of the big cities. Whatever is on the shelves, what goes into it is on them as well (`_rounds`) - except at a pawnshop, where things lie
as they were brought in, and for what only the Hollow make. A new weapon is empty (the Shock Stick is the exception). Its price
follows its rarity, its kind and its maker, flattened toward the top (some 10,000 for the finest); worn, it is worth less
(`items.value_of`). The shop window shows, against each thing in your own pack, what this shop would really give for it (`offers`).

Whoever is behind the counter is part of it (`handling.py`): a piece of the stock in their hands between customers, one held up as
you come in (`pitch`), and what you buy handed over with a word that fits it and you (`sold`: that it is empty and they have the
rounds, that it is an odd thing and wants care) - then they turn back to the counter. People buy the same way: `BuyAt` goes for
what they can work and pay for, and takes rounds along.

### Competence

`competence(n, inst)` (0..1) is the person's skill (`firearm`, `energy`, `melee`) times how familiar the weapon is
(`familiarity`: their people's makers, their trade's archetypes, `wxp` practice with it). Below `CAN_FIRE` (0.12) they
cannot work it at all - a farm girl with an alien raygun - and it is a club in their hands (`effectiveness`); below
`CLUMSY` (0.38) they aim badly, fumble reloads and may drop it; `EXPERT` (0.72) and up they are quick and steady. Using a
weapon teaches it (`learn`). Every shot goes off by the weapon's own spread and by the hands that hold it (`wobble`: a pistol
at arm's length worst, a stock in the shoulder steadier, worse with each round of a burst they can't hold down, worse
afraid), and comes when it comes (`rhythm`: short bursts and a moment to bring it back onto the mark from those who know how,
the trigger held down by those who don't). A jam is likelier in clumsy hands; it has to be worked free before the gun fires
again, and puts no round in it. The browser shows the difference: `wst: ["awk", how badly]` holds it at the hip, wrong, the
muzzle wandering.

### Taste: why someone wants a weapon

`appeal(n, inst)` adds up protection (need: fear, past assaults, trauma, the town's danger), coolness (rarity, the
exotic, a person's tags - flashy, gothic, punk...), how it goes with their outfit (`colour_harmony` of the weapon's
palette against their clothes), value to the greedy, and their people's taste for its maker (`CULTURE_TASTE`), against
aversion (the gentle, the pious, a phobia of the very thing that hurt them). Children under 16 never want a gun; under 12
nothing but a stick. The brain turns appeal into `PickUp` (a weapon lying in view, a body's - `loot_target`) and `BuyAt`
(a gunsmith, an armoury, a pawnshop); the reasons are spoken (`want_line`). Nobody loots in the thick of danger: a death
before their eyes sends people running (and someone who was just hurt by a kind of weapon may now want none at all), so
it is later, the panic past, that the greedy, the desperate and the hard come back for what lies by a body - everything
the dead carried falls scattered round them (`_death`); how they go about it is below ("What lies there"). A full pack is no bar: the least of what they carry (nothing they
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

**Inside them** (`life/anatomy.py`). Each part of the body is a box in which the organs, the great vessels, the nerves of the back and
the arteries have their places (`INSIDE`), and every hit has a way through it: from where it went in, the way it was going, as deep as
that kind of harm gets (`TRACK`: a rifle's round out at the other side, a pistol's now and then, a knife as far as its blade, a sword's edge hardly past the
ribs). Something hard goes in nowhere, but is felt further down. So it matters where one lands:

| hit | what comes of it |
|---|---|
| the brain | out at once; dead on the spot, or in a minute or two, or awake again after a while and slow for hours |
| the heart, the great vessels | a few steps, a hand to the chest, down; dead within half a minute, or a minute |
| a lung | the breath gets shorter while the hole is open; they cough blood and speak in snatches; bound up it gets better |
| the windpipe | no voice; the arteries beside it: light in the head at once, a minute or two |
| the back's nerves | the legs are gone, or from the neck the arms as well: on the ground and wide awake, calling; back on their feet after a while (`legs_back`), with a limp for days |
| liver, spleen, kidneys | bleeding nobody sees: pale, faint, minutes later. Past `TORN` it does not stop by itself, nor for a bandage: a doctor stops it |
| gut, stomach | pain, being sick, a fever the day after |
| an artery in a limb | it spurts until somebody binds it |
| an eye, the nose, the jaw | an eye that swells shut, or is gone; a nosebleed; not a word to be understood (`voiced`) |

What is going on in there is `Body.inner`; it is saved with the person. The same pistol that puts somebody out with a round in the head
puts nobody out with one in the thigh. A blow to the front of somebody who has turned their back is a blow to the back (`combat.faced`).
Made whole again (`full_heal`: healed, or back from the dead), all of it is gone, and what the blow left in their head with it (`BLOWS`).

### Taking a blow

What the blow does to whatever they were doing is `sim/struck.py`: `grit` (will, constitution, nerve, a trade that teaches it;
less when hurt or afraid already, dulled by drink and adrenaline) decides how long it has them - *reeling*, when they can't
aim, load, run or strike back, driven the way it went until a wall stops them - whether they keep their feet, and whether they
scream or groan through their teeth. Clothes catch fire: most run blindly, whoever keeps their head (or is shouted at to) drops
and rolls, water puts it out. `lasting` reads what is left of it off the body for as long as the body takes to mend: a limp, an
arm that hangs, a hand kept on the wound, no breath, a tremor, an artery that spurts, an eye swollen shut, a jaw that hangs, blood
under the nose.

The browser plays three things over whatever the person was doing (`reactions.js`): the **jolt** - pelvis, back, head and limbs
on springs, kicked the way the blow went by where it landed, blows adding up; the **move** (`moves.js`) - what they then do
about it, by what did the harm (a fist, a board, a blade, a light bullet, a heavy one, pellets, a current, a lash, fire, cold,
acid...), where, from which side and how well they bear it, the hands going to the very spot that was struck - and when it has
done something inside them, a move of that thing's own (`SIGN`: both hands at the throat, folded round the belly, sunk on a knee with a
fist on the breastbone, groping with the eyes shut, the legs gone from under them); and **what is
left**. Someone who goes down falls as a body does (`fall.js`): eighteen points held together the way a skeleton is, onto the
real ground, muscles letting go in an order that depends on the blow - a head shot drops them where they stand, a current topples
them like a plank - and gets up again from however they lie. The feet stay where they were put (`gait.js legTo`).

**An animal struck** (`sim/beasts.py`, `web/js/weapons/beasts.js`) takes it by its own weight: what throws a fox off its feet a cow
shakes off. A current locks a hound rigid until it lets go, puts a rat on its side, and makes a cow jolt and walk on - which is what a
prod was made for: cattle, sheep, horses move off from whoever holds it, and those beside them shy; prodded once too often, what has
horns turns round. What hunts people loses heart with every blow (a current, fire and heat most, a lash, a gun; a fist hardly), breaks
off when it has had enough and for some minutes keeps out of reach of that person, showing its teeth, for as long as they have
something in their hand - and comes on again if they put it away or turn their back. The dead feel nothing and come on.

How much an animal can take (`limit`) goes by its size, the measure hunting animals have for each other (`fauna.kill_wounds`); what a
blow counts for (`wound`), by where it lands and with what. One rifle shot has a deer, a pistol wants two or three for a hound, a club
eight or nine (it runs before that), bare hands get nowhere; what is hit badly enough runs, bleeds, and drops further on (`ebbs`). A
skeleton is stabbed for nothing and comes apart under a mace; the risen are best struck on the head. What is shot in the air comes down.
A leg that was hurt is not put down (`lame`), and all of it slower.

Between two bites an animal does not stand in the middle of whoever it bites, but backs off a pace, goes round them and in again; who
fights one can get a stick or a forearm in its way, or step out of it, and talks to it as to a beast (`melee.BEAST`).

The browser has moves for legs that are not a person's: it snaps at the place, bucks, rears, leaps, shudders, stands locked, staggers,
beats its wings, curls its legs in, lashes; one shot out of the air tumbles; fur, feathers or chips fly off where it was struck, and what
it bleeds is its own colour, or none. Your shot at an animal lands where the crosshair was on it (`partAt`), as at people.

### The aftermath in the mind

`weaponmind.on_hit` after every blow that lands: fear and anger by persona and by how often it has happened, shame when
whipped in public, a memory (`assault`: "Wanderer shocked me with a shock stick - my right arm"), what it did inside them if it did ("it went into my lung", `INNER`), a trauma record
(`ai/trauma.py`: `shocked`, `whipped`, `shot`, `burned`, `cut`, `stabbed`, `beaten`), and a conditioned fear of that kind
of weapon (`wfear[archetype]`). Later, seeing one (`sees_weapon`, from perception) brings the fear back before the
mind catches up - a flinch (`fl` in the snapshot) - and anxiety; aimed at them, fear by the threat (`threat_seen`) and
their courage (steadier if weapons are their trade). Fear and trauma feed everything else they do.

### Weapons in people's lives

**With one on them** (`gunpoint.py`, once a step). Do they know what it is - anyone knows a blade, a gun is known where there are
guns, nobody knows a Hollow raygun until they have seen what it does (`wknow`) - could it kill them from there, and is it meant?
The answer is weighed against their nerve and who they are: hands up, backing away, on their knees, eyes shut, talking it down,
standing up to it, in front of their child, behind their mother, reaching for their own weapon, laughing it off. It is judged
again with every step closer, shot, reload or empty click, needs them to *see* it (behind somebody's back they know nothing of
it), and is not over when it is over: the breath goes out of them, they shake, cry, shout after whoever it was, tell a guard,
remember it, trust them less, and carry a little of it (trauma `threatened`). Those who only see it stare, back off, take their
child away, fetch a guard. A shot makes people start; one that went close by puts them on the ground.

With a weapon on someone, E offers the player orders (hands up, on your knees, down, drop it, your money, go), and typed words are
heard as such. They are answered as the person is and as frightened as they are. Nobody under sixteen is ordered or robbed; a
child cries, hides or runs to someone.

**Up close** (`melee.py`). Each kind has its distance: a knife gets in close, a spear is kept long, a whip wants room. A blow is
drawn back first, for as long as such a thing takes them - the browser shows it (`npc_wind`), and whoever it is meant for sees it
too, and may parry it, step out of it, take it on the forearm or strike all the same - and lands, or does not, just when it said
it would. Now and then one never comes: a feint. **How far they go**: a quarrel is settled with fists; a weapon comes out when the
other one has something in their hand, when it is their life, or when they have lost their temper altogether. Somebody down is let
be, or stood over; going on with somebody who lies there senseless takes hatred or fury, and most never do it.

**One runs, another runs after them** (`chase.py`). Somebody gone for with nothing but fists puts up their own, runs, or backs away with
their hands open and asks what it is about (`way`) - and some are talked out of it by that. Whoever runs does not stop where they first
meant to: on they go for as long as the other is behind them - to a guard, in through a door, round a corner - with a look over their
shoulder and a shout now and then, slower as their breath goes. Whoever is after them strikes on the run and loses a stride by it, and keeps
at it for as long as their temper, their legs, their breath and what the other one has done make it worth it (`patience`: mostly some
seconds; the watch for longer; hardly at all with a guard looking on, or with a gun at somebody's back). Then a word after them, bent over
with their hands on their knees, and that is that until the other one comes back. An animal that turns tail is let go sooner. A brawl is
not to the death either: sooner or later one of the two has had enough of it, and says so. What they have done may sink in
(`handling.Stricken`): then the old grudge does not start it all over again (`enough`, `even`). Afterwards they make no small talk
(`sour`), the one who ran keeps out of the other's way (`KeepOff`), and goes and tells the watch (`law.complains`). A child only ever runs.

**Somebody is hurt** (`aftermath.py`). Whoever sees it - somebody bleeding, down, out cold, shaking from a current - may go to them:
the kind and those who are fond of them, a doctor or a guard because it is their work, nobody who is too frightened, hurt themselves,
or would have to go past the one who did it or the beast that bit them (their own go all the same). They kneel by one who lies there,
on the side the wound is on; one on their feet holds out the arm, gives them the leg, turns their back. A look, a hand pressed on it,
a bandage out of their own bag or a strip of cloth, some warmth rubbed into an arm a current has left numb, a splint from whoever has
one; it stops the bleeding by as much as they know and have, takes some of the fear and the pain, and both remember it. Somebody out
cold is shaken, spoken to, comes round; a doctor takes over from whoever got there first; those who run are run after ("I only want to
help!") and may stop for it; some won't be touched. Then: *who was it?* - and they say what they know, to a guard what makes it a
crime. The dead are felt for a pulse, mourned by their own, found and reported. You are helped the same way by anyone who likes you.
A child of theirs kneels by them and calls for help; no child tends a wound. Their own know a voice when they hear it cry out, go
before anybody else does - a guard too sees to their own first - and round whatever stands between. A guard who comes running to a
scream deals with whoever stands there with a weapon, and otherwise asks. What is said is in `aftermath.py` itself (added to `gunpoint_lines.LINES`), by who they are.

**Blood stays where it fell** (`stains.py`, `traces.py`). Whoever goes off bleeding leaves a trail, closer and heavier the worse it is;
where they stop it runs together, and under somebody who lies there it goes on spreading, as wide as what has run out of them makes it.
A blade throws it to one side, a bullet out behind them, onto the ground and the wall if there is one there; a fist or a board only
where the skin splits; a current and the cold none at all. Walk through it and it goes with you for some nine steps. It is wet for a
minute, brown in five, gone in a day or so - sooner in the rain, under fresh snow, or with the block it lies on. Animals leave it too
(a spider's is green, the risen dead's is old already, a skeleton has none).

People see it, if they look where they are going and there is light enough. Some have a word for it and walk on, some have none of it and
are off quicker than they came. A guard, a doctor, a hunter, the bold and the curious go down on a knee and put two fingers to it - still
wet, or an hour old? - and go after it, from one drop to the next, with a look round now and then: to where it stops, or to whoever it
has run out of, and what happens then is `aftermath.py`'s business. Whoever cannot read which way it was going may follow it back to
where it began, and have to turn round. Whose it is they mostly do not know - unless it is their own, or they were there, or it was they
who spilt it. Whoever comes by while somebody is on their knees over it stops and asks what they have found. A child runs and fetches a
grown-up, who goes and looks; others tell the watch. A guard who finds it fresh, and somebody standing by with a weapon out, wants to
know whose it is. And at home, in their shop, on their own doorstep, once nobody lies there any more, somebody gets down with a brush
and scrubs until it is gone (sooner if they are proud of their floor) - which takes longer once it has dried.

**What lies there** (`spoils.py`). A weapon on the ground is a thing on the ground: it lies flat where it came to rest, and whoever
wants it gets down on a knee, takes hold of it and comes up with it (`take_up`, the pose `takeup`) - in a fight in half the time.
One that lies by somebody dead is another matter. How much it goes against the grain (`qualms`: honesty, piety, kindness against
greed, need and a hard life; less for somebody who has just been fighting them) decides whether they go at all, how long they stand
over the body and look about, whether they kneel and say a word first, and what they carry away with it: guilt, a memory, or
nothing. Somebody watching is enough to stop the timid ("I was only looking"). They take the rounds as well. Their own dead people
see to first. Whoever sees it done thinks something of it: the dead one's own people say whose it was, and that it is to be put
back, and like you a great deal less - until you do. Hand it to them, or lay it down by them, and they will have that back too
(`given_back`, `put_down`). A guard takes a weapon by a body into keeping. All of this is for people of eighteen and over; the
young keep away from it, and a child who sees it done says nothing at all.

**In the middle of a fight** a weapon lying near is worth as much as it is better than what they have in hand (`at_hand`): somebody
whose sword has been struck out of their hand goes down for it if they think they will get there before the next blow, or has a
second one on them; somebody struck with a machete lying two steps off may turn round and take it up instead of running
(`turns_on`); a hand that is busy on the ground wards off nothing. And whoever has disarmed the other may see it lying there and
send it off with a boot (`fx` `kicked`), some three metres, spinning.

**Somebody they cannot get at** (`outofreach.py`). Over a fence, up at a ledge, down into a pit, only what shows of somebody can be
struck - worked out from the two bodies, the reach of the weapon and what stands between - and they strike at that and at nothing
else (`Bout.only`). Nothing at all is struck through glass. Where there is a way round, they take it. Where there is none they come
as near as it lets them, look for a way, shout, walk up and down, wait for the other one to come out; they hit what is in the way,
with what they have in their hand, a fist, a boot, a shoulder (and hurt themselves at most: nobody breaks the town's windows in a
quarrel); and some of them bend down for a stone - or earth, ice, whatever the ground there is made of, or a bottle or an egg out of
their own bag - and throw it, which the other one may see coming. Whoever sits safely behind it has things to say too. After ten or
twenty seconds they have had enough of it, say so, and leave it at that until the other one is somewhere else (`left`); nor does
anybody go and let somebody out whom they were shouting at a minute ago (`foes`). With a gun they look for a place to see them from;
whoever is fired at from up there runs for cover. Only people of fourteen and over do any of this.

**Using it.** `draw_weapon(n, dist)` picks the best weapon for the distance (`best_weapon`: effectiveness by competence, range and
ammunition) and sets it in hand (`held`, `hw`, `wdrawn`). `Fight` keeps a gunman at range with a line of sight, aims (longer for
the clumsy and the frightened), fires through `attack`, reloads from the pack when empty (`reload_until`), switches to a blade
when out of ammunition. `attack` runs the whole blow: a weapon they can't work becomes a club (with a line), an empty magazine a
reload, jams, fumbles, the round out of the magazine, practice, wear; then `combat.resolve`, the wound, the reaction, the screams,
the witnesses, the dead.

**Not using it** (`handling.py`). Picked up, bought or given, it is looked over: whoever knows guns works the action and sights
along it, whoever knows blades weighs it and tries the edge, whoever has never seen the like turns it round and round, looks down
the wrong end of it, and gives up, or works it out - or has it go off in their hands. They clean it of an evening, toss a knife
and catch it (mostly), practise if they are afraid and get a little better, show it to a friend, are taught by somebody who
knows, hand on or sell what is no use to them. A shopkeeper has a piece of the stock in their hands between customers and holds one
up when you come to look. A gun lying in the street is told of and fetched; a child never touches it. An act is `n.wact`, sent as
`wa`; how they carry it goes as `wc`. An offered weapon is refused by everyone under fourteen, a gun by everyone under eighteen.

**The law** (`law.py`). A guard who sees somebody walking their town's streets with a weapon out has a word first, and only then
covers them until it is put away - never their own party or a fellow guard. What a guard carries kills, and most of what people do
is not worth killing them for: a thief is covered, told to stand still, has what they took taken back for its owner, pays a fine and
is let go; whoever runs is run after ("Stop!", once a shot over their head); two with their fists hear one shot in the air; whoever
goes on hitting somebody with the guard's weapon on them has it used on them. A gun fired at somebody, or a blade used after the
guard has said to put it away, is met with the same at once; a club or a prod first with an arrest, and a shot over their head. One
theft is one theft, however many report it. A child gets a talking-to, and no weapon comes out for that.

Somebody who climbs up on something or gets behind a fence is gone round to, and where there is no way, dealt with from below.
Whoever gets away is run after to where they were seen last; the guard looks round there, and if there is nobody, lets it be
(`cold`) - and knows them again when they see them ("There you are."): you, too, and the second time it is not left at words. A guard
who has only been told of something goes to where it was.

A weapon somebody dropped and left lying in the street a guard takes into keeping (`law_kept`) - not while its owner is standing by
it - and whoever it belongs to gets it back when they next come by: at once if it was only lost, after a few minutes' cooling off
if it was used on somebody, and the heir gets what the dead leave. Whoever is walking off is called after ("Hold up - I've something of yours."), turns round and
comes back a few steps. Nobody calls the keeping a theft; and whoever has something to tell of a guard tells it to another one.

A person told to hold still (F6's **Hold still**, the harnesses: `Stay`) stays where they stand facing the player for
half a minute - pinned: nothing they decide, nor a blow, takes them out of it - so a reaction or a mark can be watched.

### The current in a Display Stand

The panel's Shock is the Shock Stick's own current (`sim/voltage.py`; the panel: an interval of 1 to 10 s, a Power of 10 to 100 %, and
"Jolt now"). The field charges - up to .6 s, less at short intervals - and says where it will go in and out (`display_charge`); then it
goes in at one cuff and out at another (`way`: the easiest way that it has not just burnt dry; near full power now and then in at both
wrists and out at both ankles), and does at each of them what the prod does: `Body.hit(..., "shock", shk=)`. No part goes below 35 % of
what it can take by it (`KEEP`), and nobody dies of it - the field shocks a stopped heart back. What goes on while it lasts is `rt["el"]`:

| | |
|---|---|
| the dose `k` | what piles up with every jolt, by its power, how long it runs and how hardy they are, and ebbs with a time constant of 22 s: from about .45 they may pass out, from .65 or so a fit comes (rigid, then beaten by it, 7-17 s), past .65 with the current through the chest at full power the heart may stop: `display_heart`, and the field charges and shocks it back 3.4 s later |
| the dread `d` | they learn how often it comes (`_beat`) and brace for the next one; one that comes early finds them open |
| breath, tremble, sweat | `b`, `t`, `s`: torn, shaking, and a wet skin that lets more of it in |
| what it does to them | a heart that stumbles, a nose that bleeds, a tongue bitten, wet clothes, hair singed, the skin under each cuff burnt deeper every time (`volts["cuff"]`, a ring of it on the skin), hands and feet gone numb (`body.nerves`) |

A jolt is told once (`display_jolt`: in, out, power, how long they are locked and jerk, a seed; a fit, a faint, a stopped heart), and the
snapshot's `disp.el.j` lets somebody who comes into view of it in the middle see the rest of it. In the browser every muscle on the way
locks within a few hundredths of a second - the head thrown back, the back arched, the toes pointed, shaking at 14-22 Hz -, lets go in
blows that weaken, and they hang from the wrists, heaving; between two of them each mode moves in its own way (`volt.js MANNER`).
`current.js` strings it from the cuffs along the limbs and through the trunk as beads of light in one buffer, with streamers to the wall of
the column, bolts from the toes over the plate, the bones standing white in a flesh gone blue and the heart red between them, hair on
end, sparks that fall and bounce, smoke, sweat, drips. Let go, their legs don't hold them; what stays fades by the day (persistence.md).
A stand of the Hollow's never shocks whoever it holds.

### The player

Left mouse fires (held: automatic weapons keep firing at their rate) or strikes; right mouse aims down the sights; R
reloads; H draws or holsters. Aimed, iron sights are looked over; an optic (its own part, `optic`) is put out of the way
and its reticle drawn instead - a red dot, a holographic ring, a crystal's diamond, in the weapon's glow where it has
one - and a scope fills the view, black past its glass, its crosshair ruled with mil dots, at its zoom. The browser casts the shot itself - one ray per pellet through the weapon's spread cone
from the eye, against the people models (`person.partAt`: which body part, which face of it, where) - and sends the hits
with the attack; the server checks them (range, line of sight) and resolves them as for anyone.

You are hurt as they are. The HUD says what is wrong inside, the urgent first (`hud.inside`: "Blood is spurting from your left thigh");
`hud.gait` is what your legs are still good for: slower, no running, no jumping, and with the legs gone you crawl. A doctor sees to
you as to anybody.

### The browser

The spec cache asks for unknown ids (`wspec`). A snapshot carries, of the arsenal (`npcs.py _snap_arms`):

| key | |
|---|---|
| `hw`, `hol` | the weapon in hand, drawn; up to two carried (holstered, slung) |
| `wst` | its state: `["rl", all, left]` reloading, `["aim"]`, `["awk", how badly]` |
| `wc`, `wa` | how they carry it (`holds.js`); what they are doing with it that is not using it: `[act, seconds in, of, its number]` (`handling.js`) |
| `wp` | what they do about a weapon: `[pose, seconds, fear, side]` (`poses.js`); hands on somebody who is hurt, or somebody whose hurt is being seen to: and `whom, part, face, u, v` (`aid.js`); a hand on a weapon on the ground: the same, `whom` being the thing and `part` `"item"` |
| `dn`, `ko` | down on the ground: knocked down, out cold or dead, for how long already, for how long still, which way they went |
| `bd` | what is left of the blows they have taken (`struck.py lasting`): `l`, `a` how lame each leg, how bad each arm; `w` the wound a hand is kept on; `b` no breath; `z` a swimming head; `t` a tremor; `n` chilled; `x` open arteries; `e` the eyes that are shut; `j` a broken jaw; `f` blood on the face, from the nose (`n`), at the mouth (`m`) |
| `fi`, `fl` | on fire, how much of them; a flinch |
| `mk`, `mkv` | the marks on the skin, sent when they change |

and of an animal (`beasts.py shown`): `lm` - how lame it is in each leg, front left, front right, hind left, hind right; `dl` - how much
longer it will be on the ground; `kn` - knocked out; `mk`, `mkv`; `anim` may be `reel` or `down`.

One thing goes the other way: how somebody comes to lie is worked out in the browser (`fall.js`), so it tells the server once they do
(`{"t": "lies", id, at}`: hips, neck, head, elbows, hands, knees and feet, x and z of each), and whoever goes to them kneels where
they are. Without a browser looking on the server goes by the way they fell.

A thing on the ground that is a weapon carries its id (`wid`), and is drawn as that weapon (`lying.js`): it tumbles as it falls, knocks
once, rocks, and lies on its nearer side, aside from a wall or along it, level over an edge. What you throw down, or what is struck
out of somebody's hand (`drop_held` says from where, `p`, and how it flies, `v`), falls at once from where it was seen, and becomes
the server's own thing when that arrives (`entities.js`, ghosts). Taken up, it stays in the hand's grip from the ground to the hold
(`npcweapon.js`: the body straightens out of the bend `aid.js` had it in, `bentTo`; near the ground neither end goes into it, `_level`).

Effects arrive as `fx` messages (`npc_wind`, `shot`, `melee`, `arc`, `reload`, `jam`, `drop_held`, `kicked`, `bash`, `scoop`, `thrown`, `slam`, `doused`, `purse`, `vomit`, `cough`) and
blows as `hit` (`{id, by, part, r, sev, dt, dir, ev}`); the player's own weapon state as `reload`, `ammo`, `jam`, `dry`. Whatever
glows is drawn twice (`deepOf`): its hue, deep and saturated, painted over the scene, and the light added on top - light alone is
white against a bright wall, and a weapon's projectile colour would be lost by day.

Shots go through window glass, people's and yours (`shapes.js T.pane`; the Hollow's own glass stops them): the pane cracks, and chips
fly off both sides of it (`_panes`), but it stays where it is.

Models are solids on a grid of units (`WEAPON_TEXELS_PER_SKIN_PX` = 5 to a skin pixel), each face painted in the style of
the concept images (`weapon_concept_images/`) at `TEXEL_DENSITY` texels a unit (0.5: the art's chunky pixels, measured
from the images), all faces packed into one atlas per weapon with a glow map. The builders' proportions follow the art:
`node tools/weapon_gallery.mjs --set concept` sets each image beside its look-alike and measures both silhouettes. A
palette may say which ramps a framed panel takes (`fr`: the rust scrapper's orange edging round dark plate). Moving parts
are their own pivots (`mag`, `slide`, `bolt`, `drum`, `cyl`, `prongs`, `trigger`); a whip's thong is a chain (`lash`,
posed each frame by `poseLash`: it hangs, sways, trails back on the wind-up and rolls out to the crack). Anchors (`grip`,
`fore`, `stock`, `sight`, `muzzle`, `magwell`, `tip`) place hands, flashes and effects.

Each frame says where the right fist is and how the weapon lies in it (a *hold*), whatever it comes from - a blow before a
reload before an act before the way they carry it - and both arms are solved onto the weapon, so a hand is always on what it
holds. A long gun has its stock in the right shoulder and the cheek down on it, a pistol is out in both hands or low in one, a
minigun hangs from its handles, a spear is levelled in both hands; somebody who can't work the thing they hold holds it wrong. A
reload goes by how the weapon feeds (`reload.js`): the magazine out and a fresh one in, a revolver filled round by round, a double
gun broken open, a flintlock stood on its butt and loaded down the muzzle, a prod's battery changed.

Between the hold and the arms the weapon is kept out of its owner (`npcweapon.js _place`), in this order: going from one hold to
another it takes a way round the body, chosen once (`_route`, `_along`; the drawing of a slung rifle, a blow back on guard); the
fist is pushed off the head, the trunk and the ground (`_clear`); what still goes through them is turned out about the fist
(`_turn`); it never spins faster about its own length than a wrist can (`_rolls`); and each elbow comes round toward where it
belongs a little at a time (`ik.js swivel`), a fist going round its own shoulder rather than through it (`around`). A blow is
aimed at where its target will be once the striker has stepped in, at the target's height above the ground (not above the
striker's own bent back: that shook), and practice swings are the same blows at nobody. `tests/test_weapon_client.py` measures all
of it frame by frame; `TOP=10` in its environment lists the worst of each measure.

## How to extend it

**A new archetype**

1. `ARCH[...]` in `weapongen.py`: kind, hand, skill, ammunition class, stat ranges, length, nouns, value.
2. Add it to the makers that make it (`FACTIONS[...]["arch"]`), and to `ARCH_PARTS` for its parts.
3. A design `GUNS.<name> = (K) => {...}` in `guns.js` (or `BLADES.<name>` in `blades.js`) with its anchors (`grip`, and `fore`,
   `stock`, `muzzle`, `magwell`, `tip` as it has them), a hold in `viewmodel.js HOLD` and (for melee) `MELEE_PITCH`; in `holds.js`
   its kind (`LONG`, `HEAVY`, `PISTOL`, `kindOf`), and on the server `handling.py KIND` and `melee.py MEASURE`.
4. `DEMO_MAKERS` for its palette icon, a recipe in `crafting.py`, a profession in `PROF_ARCH` if a trade knows it.
5. Run `tests/test_arsenal.py` and `node tools/weapon_gallery.mjs` and look at it next to the concept images.

**A new maker**: `FACTIONS[...]` (cultures, archetype weights, palettes, stat multipliers, technology, elements,
prefixes, model names), its palettes in `PAL`, part bias in `FACTION_PART_BIAS`, `CULTURE_TASTE` and `EXOTIC` in
`weaponmind.py`.

**A new damage type**: `wounds.DT` (and `HEAL`, `SCAR_KINDS` for its mark), a drawing in `marks.js`, its class in `moves.js`
(`CLASS`, `KICK`, and moves of its own if it has any), how it looks and sounds in `impact.js`, a trauma kind in `trauma.py` and
`weaponmind.TRAUMA_KIND`.

**A new pose, act or carry**: its drawing in `poses.js`, `handling.js` or `holds.js`, its name on the server (`gunpoint.py`,
`handling.py ACTS`), its lines in `gunpoint_lines.py` or `handling_lines.py`. `tests/test_weapon_people.py` checks that the browser
can draw every name the server uses, `tests/test_weapon_client.py` that nobody stands in the floor or holds it through themselves.

**A new effect**: a broadcast `{"t": "fx", "kind": ...}`, its name in `ARSENAL_FX` (`web/js/game.js`), its drawing in
`Arsenal.onFx` (`index.js`), and a line in the `events` section of `tests/test_weapon_client.py`.

## Pitfalls

* **Never draw from someone's own random stream for the arsenal.** People, towns and stores are made from shared seeded
  streams; one extra draw shifts everything made after it (and the tests that build worlds notice). Seed a stream of the
  arsenal's own (`random.Random(hash64(id, "arms"))`), as `_starting_items`, `upgrade_npc` and `demo_specs` do. A new skill is a
  draw too: `energy` is worked out from `firearm` and `alchemy` (`life/persona.py skills_for`) and draws nothing.
* **The spec is the weapon.** Saved instances keep their spec; regenerating from the seed after a generator change would
  change weapons people own. Bump `GEN_VERSION` and keep old specs readable instead.
* **A weapon's id is how the browser knows it.** Anything the browser draws (held, holstered, dropped) must be in the
  registry (`WG.remember(inst)`) so `wspec` can answer.
* **The tick is shared.** Perception calls `sees_weapon` for every person with a weapon out in view: keep it cheap (it
  remembers what it saw for 25 s).
* **The Hollow's castes fight with their own lash and claws** (hollow/alien_actions.py); the arsenal does not arm them, and none of
  `struck.py`, `gunpoint.py`, `melee.py`, `chase.py`, `handling.py`, `aftermath.py`, `spoils.py`, `outofreach.py`, `stains.py`, `traces.py` or `law.py`
  applies to anyone with a `species`, and whoever is held in a device leaves no blood on the ground. `hollow/captive_mind.py` subclasses `Flee`: only `Flee` itself (`type(self) is Flee`) runs by `chase.flight`.
* **An action that raises in `step` counts as failed**, and is on cooldown for half a minute at a quarter of its score: somebody who stops
  running and goes back to their stall with the other one behind them is a bug in the step, not in the scores.
* **An action's own keyword arguments** may not be called `why`, `score` or `cls` (`Brain.add` takes those), and the brain swallows
  what an action raises into `n.debug["action_error"]`: look there when nothing happens.
* **Harm without a time is not the world's.** `Body.hit(..., now=None)` (the Hollow's devices, bodies made hurt) keeps the rules it
  always had, to the last random draw; only with a `now` does a hit go through `anatomy.py`. Nor does it for anyone with a `species`
  (`Body.other`), nor for animals.
* **Weapons' harm to an animal is `Creature.harm`**, apart from `wounds` (bites, the ecology's own): `vigour()` is both and the body
  together, and what an animal decides by. The bodies are people's (`life/body.py`) and alone would stand a dozen sword cuts.
* **Things on the ground lose half their speed every tick** (`entities.py`), so nothing slides; what is kicked has `skid` set, and slows
  by `SKID` metres a second each second instead.
* **There are at most 600 stains in the world** (`stains.MOST`), and each is told to the browser once, and again only as it grows or is
  washed: `_put` and `feed` see to that. What a stain looks like is worked out from its id: both sides need the same numbers, and
  nothing is sent but the row. `LIFE` stands in both files (the client test compares them).
* **Blocks set by a test or a tool** need a `cause` (`world.set(..., cause=("player", id))`), and somebody moved by hand has to forget
  where they were (`n.situ`, `n.d["captive"]`): otherwise people go on thinking them shut in, and somebody comes to break them out.
* **`web/js/entities.js` must not import from `web/js/weapons/`**: it is tested without three.js.
