# Lull Censer: design proposal (first builder; nothing here is built or tested)

Numbers marked (M) are measured, see notes.md 1. Section 3's timing rules are written and checked in draft/breath_core.py
(pure functions; `python3 -B breath_core.py` runs its six checks, all green; never run inside the framework). The rest is a
proposal: change what does not work.

## 1. One organism

It is a breathing organ on a spine, not a lamp on a chain. One line runs through it: a bone root gripping the vault -> a
chain of vertebrae -> the neck's crown of 12 tines -> an upright ribbed urn with six STRAIGHT vertical gill slits. From the
console's lectern a ribbed resin conduit and a sinew pull-cord climb, clamp to the hall's edge and join the root, so the
console feeds it, a pull at the cord is felt above, and a cracked reservoir drains back down into the console's grate.
Silhouette at 30 m: a long spine, a crown, a narrow-necked ribbed urn. Angular shoulders, plates, a flat foot: never an
egg, sac or pod. Matte bone and near-black chitin; the only warm light is the ember behind the gills.

Two variants (variant(dev) from dev.g.h: h.y >= 5 is the gallery):

| | gallery | pens |
|---|---|---|
| root (M: the real ceiling) | h.y + 3 = 9.0 m over the floor | h.y + 1 = 4.0 m |
| chain | 4.2 m | 0.65 m |
| body | 2.4 m tall, r 0.45, foot 2.4 m over the floor | 1.15 m tall, r <= 0.40, foot 2.2 m over the floor |
| swing (6 degrees, 8 s) | along the aisle, local x; about 0.6 m each way | along the walk, local z; about 0.13 m each way |
| haze | sinks tier by tier | flows over the 3 m bars |

8 s is slower than a free pendulum of that length (4.7 s): the chain is muscle and holds the swing back. Probe the ceiling
cell in build() and keep the variant's height if the world is not there (gallery tool, tests).

## 2. What each part shows

| part | reads | motion |
|---|---|---|
| tines (bone + SWAY) | st.dq | quiver: uSw 0.004 + 0.02 dq, 7 Hz of geometry, never of light |
| reservoir window (glass, fluid) | st.ch | level |
| ember (glowSoft) | st.ch, power | 0.3 + 0.4 ch, 0.2 Hz |
| ribs (bone + BREATHE) | st.br change | contract to 0.9 and back over 2 s |
| 12 haze puffs (one instanced draw) | st.hz | born at the gills, down and out to 10 m over 120 s; glow <= 0.35 |
| chain and body | st.cap, brake | swing stops; the cap slides over the gills |
| crack line, console grate | st.crack | level to 0 over 30 s, resin in the grate |

Draws: console and root chitin, bone, swing chitin, swing bone (chain + ribs, BREATHE), tines, glass, fluid, ember = 8;
haze 9; cap 10 (the fixture class allows 10 / 4 far / 14k; CLIENT asks for 8 / 3 / 10k).

## 3. The procedure: a chain of causes

1. Heard: st.dq is what the tines hear: a loudness per woman within 10 m (same hall and deck) from her mode (terror and
   panic most, then calling, weeping, singing, whispering; asleep none). The same table gives "Loudest niches". When the
   Shelf Ward's tiers publish their own st.dq, take theirs for those women.
2. It breathes when dq has stayed at or over the dial for about 20 s, or when a Keeper pulls the cord (`breathe`), or in an
   alarm. The dial is a detent: at the hive's 0.6 a pull works at any level; raised, nothing breathes under the mark. So
   raising it can only lower exposure (S9). The log's {why} names the cause.
3. Refused, with the reason shown, when: anyone in reach has consciousness < 0.5, SpO2 < 94 or sedation > 0.35; six
   breaths this game day; capped, cracked, no charge, stopped or no power; haze still standing.
   Two rules the self-check forced on me: after every haze it listens for the full 20 s again, however long the ward has
   been loud (else a higher mark can breathe MORE often: a dip during the haze restarted only the higher mark's wait); and
   the next breath counts from the last one's START + 120 s even after a purge (else purging, a care verb, brings it sooner).
4. The haze is a closed form of its age a: up over 2 s, then down to 0 at 120 s (a purge: 20 s). It reaches the top tier
   first, the middle about 8 s and the floor about 16 s later.
5. The dose: 0.35 x level in fixed strengths (0.1, 0.2, 0.3, 0.35) through sedate(), the others unsedated; never if all
   sources together would pass 0.4. Fear x0.7 and stress -0.05 ONCE a breath each (remember who was reached). The Hollow is
   immune. Everything clears within minutes.
6. Long steps: walk the breath times in a loop (at most 6 a game day), so one 1200 s step equals 1200 short ones (S10).
7. Ledger: eco_units gives calm 1.0 only while haze stands and resin 0.0; `refill` draws 1 resin for 4 breaths. Charge in
   breaths 0-24, st.ch = charge / 24.

Learned resistance: a woman who has lived through breaths holds a sleeve to her mouth and takes less; it spreads to the
women beside her and fades over days. Keep it on the device (proc, by id, only those in reach) - no new med field.

## 4. Verbs: effect and clue (classes and holds as CONTROLS 4.1.4)

| verb | effect | the clue |
|---|---|---|
| purge (care) | haze gone in 20 s | puffs drawn up into the vents |
| brake (sabotage) | swing stops | chain hangs dead; the lamp says braked |
| cap (sabotage) | no breath until a Wright uncaps it | the cap over the gills; tines still quiver with nothing following |
| crack (sabotage) | charge 0, up to 6 of the hive's resin spoiled | the level sinks for 30 s, resin in the grate |
| canister (loot) | -4 breaths, hush_resin 4 | the level drops a step |

No player verb makes it breathe. hush_resin is a material only, never used on a person.

## 5. Scenes that should come out by themselves

- A scream runs along a tier, the tines shiver, it breathes; songs stop mid-line, sleeves go up, and an hour later the
  first voice starts again.
- Capped, the ward stays loud; a Keeper pulls the cord, nothing comes, it looks up, and a Wright is sent.
- Cracked, the hive is short of resin until Wrights have scraped more from the Hush Cradles.
- The more it breathes, the cloudier the gems: the Cantor turns to the Consoler and the Murmur instead.

## 6. Open questions and my answers

- Pens: do they count as a ward? Yes: the women in the pens within 10 m, the same way.
- A woman out of the world: use her device's body position; whether sedation can be kept for her there is NOT checked.
- `hollow_haze` at the end of a breath: see needs.md 1.
- The "clear stock" trade-off is NOT there yet as far as I can see: economy, alloc, cantor and background mention sedation
  only in alloc.py:186, a table of which direction harms her. Yields read calm (economy.py:1078: x 0.8 + 0.2 calm), which
  rewards the haze. So "sedated blood sets cloudy gems" needs an owner, or the docs page must not claim it.
- calm for a long beat: the share of the beat with haze standing is truer than on/off. Work it out in eco_units from t0;
  do not keep it in proc (it differs between long and short steps, trap S10).

## 7. What the tines hear (proposed numbers, untested; mode names from captive_mind.py)

| loudness | modes |
|---|---|
| 1.0 | terror, panic, wake_panic, claustro, wake |
| 0.8 | struggle, break, rage, resist |
| 0.6 | call, plead |
| 0.4 | weep, despair, relive, speak |
| 0.3 | hum, whisper, talk, muffled (a gag or a visor dulls what it can hear) |
| 0.1 | endure, watch, count, listen, work, walk, and any mode not named here |
| 0.0 | silence, calm, drift, numb, doze, dream, limp, faint, collapse |

`silence` is a refusal, and it is also how the ward can starve it of a reason to breathe: worth a line of theirs.

dq = 0.5 x the loudest + 0.5 x the mean over the women in reach. One frantic woman among nine quiet ones gives about 0.6
(on the mark: 0.595), two give 0.64, so one scream leaves it to the Keeper's cord and two set it off. RESISTING, URGENT and
QUIET are at captive_mind.py:234-236: use those sets where they fit, so a new kind's modes fall in the right row.
