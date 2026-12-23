# Drover's Ring (`drover`)

Status: live (WP-D3.6). The Hollow call it Zhouveth-Kael, "the round".

## What it is

A bone hub hangs in its socket at the foot of the only shaft of daylight in the hive and swings six chitin arms, like a
harvestman's legs. What turns it is the hall's own torque, down a twisted shaft out of the vault. A cord runs from each arm to a soft cuff over a walking woman's sleeve. Women kept still for days (in cocoons, cradles,
frames, niches) lose tone, and tone is what the labour halls run on; here they are walked until their legs are strong again. It
is also where they see the sky, talk, and sit down together to stop the round.

* **Place:** deck 1, the Paddock, a round hall under the grated 2x2 light shaft; one ring a hive.
* **Places and pose:** 6, `drover`: walking on a circle of 4 m round the hub; sitting on the inner kerb (3.2 m), facing the light.
* **Tended by:** the Wrights (`unjam`, `restart`) and the Keepers (`restart`): the hive's work, never the player's.

## One rule

    v = min(lever, 1.1, vmax, own pace of the weakest walker) x torque and power        (own pace = 1.1 x (0.35 + 0.65 energy) x legs)

`Drover.speed` is the only place it is written. `legs` is 1 for whole ones and as little as 0.3 for hurt ones. It is 0 with three women sitting, the ratchet locked, the hub jammed or stopped, or for
3 s after a stumble. From it come:

| what | how |
|---|---|
| the boom | `st.w` eases to v / 4 rad/s, `st.a` is its angle: closed form, so a long step is as good as many short ones |
| her tone | +0.08 a game hour at 0.9 m/s; at the padded bar +0.10 as far as 0.7; times (1 - her refusal); none while she sits |
| her energy | -0.03 a game hour at 0.9 m/s, half of it at the bar |
| the pull on her cord | the cuff's weight, more the nearer v is to her own pace; at a stumble it passes 15 kg and the clutch slips |
| what the browser shows | everyone's step, the arms' reach, the cords' sag and the hub's sound run from the same `a` and `w` |

`tick` (in the world), `bg` (out of it) and `exposure` (what the panel's monitor weighs) share the formula. Out of the world her
refusal is the constant 0.15, she tires by the hour as a body in the world does, and a long step is cut where somebody must sit or
where a session ends. A woman put in while nobody looked is taken to have the entry gate's least energy, 0.4, unless the index says
better (`taken.energy`): she is never walked faster than she can go. When she is seen, her own body is read.

## A stumble, a rest, a strike

* Walking over 85 % of her own pace gathers a stumble, sooner in weak legs, later at the bar or on a true pad. It stops the boom for
  3 s. Nobody is ever dragged. After the second the hive lowers the padded bar for her.
* She sits when a hand eases her down (`care`), when her energy falls under 0.2 (`body`, until 0.35), or because she will not walk (`will`).
  Out cold, or on a broken leg, she sits at once (`body`) and stays until she is awake, or whole.
  Her arm lets go of the round and lifts; the others walk on behind her. To go on she stands and waits until her own arm comes by.
* With three down the hub hangs out of balance, its pawl drops and the round stops for all. They all know why. A strike is noted
  once in a woman's stay, and a round that stops again within 90 s is still the same one.
* When anybody leaves, the others go no faster than the round was asked to go with her in it (`vmax`: that pace, never what a halt had left
  of the boom), until somebody new enters, the ring is empty or the round is started again.

## The session

It is a goal: tone 0.9, or 4 game hours at most. Whoever comes has tone under 0.55 and energy of 0.4 at least; afterwards she goes to a shelf or a
berth ("toned"). Whatever slows the round first lowers every end to the finish she had at the hive's pace, and never raises one:
slowing the lever, locking the hub or resting somebody never keeps anyone longer.

## The panel

* **Release:** lock the ratchet, pull the clutch pin (1 s), open her cuff. The console shows why a step is not offered yet. With the
  sigil and the pin out, every cuff at once.
* **Care:** ease her down, rest her at the bar, set her cuff's pad true (a lock of two rings: the better it sits, the later she
  stumbles), ease her feet (a hand under the elbow, shoes on: a stumble gathers half as fast for two hours), open the shaft's shutters (a third more light), speak, tap on the kerb.
* **Pace lever:** 0.3 to 0.9 m/s; down only for a player.
* **Sabotage:** jam the hub (only while nobody is in it), turn on the lap wheel (only with somebody on the round: two hundred laps more for each, and the hive must take their measure again), the overload cover.
* **Loot:** a lumen cell out of a tusk at the south gate.
* **Looks:** `arms` (the light in the arms), `haze` (the dust in the shaft).

**The clues** stand on the ring of bone over the console. The thread of light in it breathes with the shutters' catch: press when it is dimmest. The two
white beads show where the two rings of the pad seat true for the arm that is passing the desk: every arm has its own. A Wright who starts the round again closes the shutters and
keys both locks afresh.

## Her mind

Five ways of bearing it: `walk`, `whisper` (to the woman ahead; only with somebody within 6 m), `look` (up, at the light), `sit` (she refuses;
the will flag `sit`) and `slump` (tired at the end of the cord). Events: `daylight` (once a stay), `stumble`, `stall` (three sat down
together) and `phrase` (a voice from outside the round: she looks up). A game hour of open sky gives 0.02 hope, half of it in thick weather, three
quarters behind closed shutters.

## What it never does

No harness on the body, only a cuff over the sleeve and, for the weak, a bar under the forearms. Never faster than 1.1 m/s or than the
slowest of them. The boom stops for anyone who stumbles. Nothing here makes a session longer. It does not count among the distressing procedures.

## The model (`kind_drover.js`)

A hero kind with its own far form: at most 13 draw calls and 30 000 triangles near, 4 far.

* The hub is a ribbed ball in a socket that grows out of the shaft's rim on three spine columns with webs between them; the light column,
  its motes and the bright floor are the shaft's own daylight (`clock`, weather, shutters, `haze`). Its back is armoured: four rings of
  scute, six roots of bone over them.
* 24 skinned pieces: three to a leg, the ball, the lap wheel on the desk (a tooth for every arm that passes), the ratchet's pawl, the two
  wings that shut the shaft, and the drive's shaft with its pinion.
* The shutters (`st.louvre`): the two wings hang open and the light is a third wider and stronger.
* The tips hang over her right side, so that no cord crosses a bowed head. An arm whose woman sits is lifted, one with an empty place
  carries its open cuff at the cord's end. A sitter keeps her cuff.
* A bar hangs from a wishbone, so that no post stands before her face. Its leg stops flexing, and the limb reaches down to her own height
  (17.6 of her skin pixels), so it lies under every woman's forearms.
* The console is one growth with the ring: a rooted foot, a waist, a desk whose lit inlay has the arms' colour, the clue ring on two
  horns, the post with the clutch pin and its ring, sinews and roots that bind them to each other and to the kerb's tusks.
* Shapes for every state: running; without power the legs sag, the cords hang slack and every light but the sky's is out; locked or
  jammed the pawl is down in the ball (jammed: amber); broken, the ball leans in its socket and one leg hangs (played by a hook on the
  leg mesh, since a broken machine gets no `frame`).
* `slotFrame` moves each hold with `a` and `w`; `st.rest` keeps a sitting woman where she sat.
* The state lives in typed arrays on `v`, and `frame` makes no garbage.

## The row

| | |
|---|---|
| block | 569 `hdev_drover` "Drover's Ring", cube, light 4 |
| decks, halls | 1: `paddock` |
| tier | B |
| places | 6, pose `drover`; not counted as room for captives |
| release | "Open her cuff" |
| power | 0.002 a place at work, let go second when a deck runs short |
| makes a game hour | nothing: her tone is her body's own |
| uses a game hour | torque 0.3 |
| wanted most by | the labor doctrine |

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `a` | 0.01 | the boom's angle at the push (rad) |
| `w` | 0.01 | its speed (rad/s) |
| `sup` | 0 | arms with the bar down (6 bits) |
| `sat` | 0 | women who sit (6 bits) |
| `jam` | 0 | the hub jammed |
| `slip` | 0 | the clutch has slipped (a counter) |
| `louvre` | 0 | the shaft's shutters stand open |
| `rest` | 0 | a list of six: the angle on the kerb where she sits, null while she walks |

The angle runs on in the browser from the last push: a push is due only when something changes its running.

Its files: `sentient/hollow/kspec/drover.py`, `sentient/hollow/dev_drover.py`, `sentient/hollow/klines/drover.py`,
`web/js/hollow/kind_drover.js`, `web/js/hollow/pose_drover.js`, `tests/kinds/drover.py`. The design: plan.md WP-D3.6,
controls.md 4.1.7, client_arch.md 6.7, integration.md 2.1-2.3 (docs/factory-design/design/).
