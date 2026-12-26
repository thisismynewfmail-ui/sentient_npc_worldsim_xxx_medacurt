# The browser client

Files in `web/js/`. three.js r170 is loaded from `web/lib` through an import map (`three`).

| File | Job |
|---|---|
| `main.js`, `game.js` | boot, menu, the game loop (`Game._frame`), input actions |
| `world.js`, `mesher_worker.js`, `textures.js` | chunk meshes (in workers), the block atlas, the world shader |
| `env.js` | sky, sun, moon, stars, haze, rain and snow, and the light shared by world and people |
| `clouds.js`, `cloudfield.js`, `particles.js`, `emitters.js`, `glow.js`, `biomes.js` | blocky clouds and their shadows, ambient particles, lamp glow, biome colours (weather.md) |
| `entities.js` | NPCs, creatures and items from snapshots: interpolation, models, labels, speech bubbles |
| `sight.js` | lines of sight through the blocks (what hides a face, what does not), for name tags and speech bubbles |
| `person.js`, `skin.js`, `face.js` | people: the jointed blocky body, its painted skin and clothes, the animated face |
| `models.js`, `itemmesh.js` | creatures; things as small meshes for the hand, the ground and a tray |
| `blockmodel.js` | an ordinary block by itself: the boxes and faces the mesher gives it, as one small model |
| `sprites.js`, `itemart.js` | the picture of a thing: for the interface a photograph of its own model, a cube of a block's faces or a drawing (`itemart.js`: every other item and every garment, as vectors); for the world the small pixel picture stood up in blocks |
| `ui.js` | the HUD (the bio monitor with its keys and mode buttons, the vitals panel, conditions, compass, day wheel and weather, the message line and the marks round what you look at, status, notices, hotbar, the kit, canister), the window manager, item slots, tooltips |
| `chassis.js` | the metal the HUD's instruments are set in: gunmetal plates as SVG, their edges lit by the way they face, and where everything sits on them (`VITALS`, `RAIL`, `KIT`, `TOP`) |
| `minimap.js`, `mapplan.js` | the plan of the ground about you in the corner of the HUD (a slice through the blocks at the height you stand at); the land under the world map as a deck plan |
| `icons.js` | every interface icon (some 250 pictures under 310 names - `trade` is `scales`, `money` is `coin`... - each a 24 x 24 vector picture served as a CSS class `ri ri-<name>`), and which icon goes with a notice kind, a weather, a season |
| `panels.js`, `settings.js`, `admin.js`, `debug.js` | windows, settings, the overseer's view (F6) and its camera flight, diagnostics (F7) and Full NPC Debug (F10) |
| `map.js`, `mapicons.js`, `travel.js` | the world map (your map: the towns and sites you have found, the Hollow's hives; the travel panel, explorers away from home and harrow-ships, live, the marker, the map key and its filter), its pictures (settlement plates, site plaques, roads by material, rivers, hives, ships...), and the screen while on the road |
| `signs.js`, `signtext.js`, `signedit.js` | the lettering on signs (an atlas layer per sign, drawn in its people's style), its layout, the sign editor |
| `beacon.js` | the map marker in the world: a beacon over the spot, and its compass-star on the compass strip - and the hives you know on the strip too |
| `display.js`, `display_pose.js`, `displaymenu.js` | the NPC Display Stand: the field, its cuffs and light; the pose maths shared with the server; the settings panel |
| `menu.js`, `menuart.js` | the start menu and its pages; the cables and the steel disc behind it |
| `mature.js` | the 18+ notice on the start menu |
| `dialog.js` | questions and messages in the game's own style (`uiConfirm`, `uiAlert`), in place of the browser's `confirm()` and `alert()` |
| `portrait.js`, `selfview.js`, `selfstate.js` | portraits (one shared WebGL renderer, studio-lit): the inventory doll, a conversation's face, the menu's favourite, the canister's faces - and your own live portrait in the HUD: how you are (`selfState`, pure), what just happened to you, its thought bubble |

## The interface (`ui.js`, `icons.js`, `style.css`)

The interface is a ship's instruments: black screens in gunmetal chassis, chamfered and notched, their edges lit from
above; deep teal fields and bevelled keys written on in mint; an amber light burning on whatever is live; blood red for
what hurts, ice blue for what is chosen; an icon for everything. The colours, frames and controls are CSS variables and
classes in `web/css/style.css` (`--field`, `--mint`, `--key-hi`, `--sel`, `--amber`, `--m1`...`--m8` for the metal; `.panel`,
`.btn`, `.tab`, `.slot`, `.li`, `.fieldbox`, `.strip`...). Four typefaces (`web/fonts`, all under the Open Font License):
Michroma for what is stamped in metal and for headings (`--ext`), Electrolize for keys, figures and names (`--head`), Saira
Semi Condensed for running text (`--font`), Share Tech Mono for what a machine prints (`--mono`).

`util.js` `panel(title, {icon})` makes a window: a chassis (two clipped layers in CSS, so it stretches with what is in it), a
black screen (`.pbody`), and down its right side a spine with the key that shuts it, its icon and its name stamped up it.
While the body has more in it than it shows, the keys that turn the page light up under the spine (`pageKeys`). `{tab: true}`
is the small kind - a thin rim, the name on a tab over its corner - for a letter, a question, the phone, a sign. `ui.js`
`deck(title)` is a plate inside a window (the inventory's EQUIP, CRAFT and PACK), `ui.slot(address, item, {hint, sil})` a
slot, with the outline of what goes in it while it is empty.

**Icons** (`icons.js`). Every icon is a 24 x 24 SVG built from a few drawing words (a shape with its line of black, a flat
fill, an outlined line...) and gradients by what a thing is made of (`GRAD`: the screens' mint, the amber light, blood red,
ice blue, bare metal, dark metal, bone, rust...). `installIcons()` (once, at boot: `main.js`) turns them into CSS classes,
one data URL each, so an icon is just an element - `icon('food')` makes `<i class="ri ri-food">` - crisp at any size,
nothing to load. `iconUrl(name)` is the same picture for an SVG `<image>` or a canvas. `KIND_ICON` / `kindIcon(kind)` give
a notice its icon, `weatherIcon(label, night)` the weather's (the moon on a clear night), `SEASON_ICON` the seasons',
`skillIcon`, `emotionIcon`, `needIcon` and `slotIcon` (the outline in an empty clothes slot) what their names say. A name
that is not an icon draws the plain `info` plate and logs an error once, so a mistyped name never goes unnoticed. To add
one: write its body into `I` (and, if it needs a new material, a gradient into `GRAD`); `tests/test_hud.py` checks that it
parses and that every icon the code names exists.

**Pictures of things** (`sprites.js` `itemIcon`, `itemart.js`). In a slot, in a list, under the mouse a thing is shown by
the photograph of its own model where it has one (weapons and ammunition `weapons/wicon.js`, furnishings `kit/picture.js`,
android parts and machines `android/icons.js`), by a cube of a block's own faces, and otherwise by a drawing: `itemArt(shape,
colours, key)` draws the shape the registry gives an item (`sprite.t`) in its colours - and by its key where one shape
stands for several things (`bun`: a sweet roll, a croissant, a muffin); `garmentArt(instance, template)` cuts a garment from
its template (sleeves, neck, length, trim, belt, apron, what is sewn on it...), prints its pattern on it and wears it (1 new
... 5 torn). Both return an SVG document, `artUrl` the address for `url(...)`. To add a shape: a function into `I` on a
64 x 64 grid (light from the upper left; `P` a shape with its black line, `rod` a straight piece, `mat` / `met` / `orb` /
`post` / `glow` what it is painted with). `tests/test_hud.py` draws every item and every garment the game has.

**Things in the hand, on the ground, on a tray** (`itemmesh.js makeItemMesh`). A thing that has a model is that model, small:
ammunition, furnishings (`kit/picture.js kitMesh`), the androids' machines and parts - and every ordinary block. A block's
(`blockmodel.js blockModel`) is what the mesher builds of it in the world: the same boxes (`shapes.js`), the same texture on the
same side, the same way up (`FACE_CORNERS`, `uvFor`, shared with `mesher_worker.js`), its front to the north, put down in the form
the kit's models have so that `kitMesh` makes a mesh of either - on one sheet of the textures it uses, all to one measure (a slab
is half a cube). What is less than a whole cube has its picture in the pack from it as well (`kitPicture`): stairs are stairs. It
is held upright in the view, the arm's own turn taken out again (`Player._inHand`), and upright in other people's hands
(`setHeld`). What is flat by nature - a plant, a ladder, a torch - and everything else is its small pixel picture (`itemCanvas`,
`drawSprite`), stood up in blocks. `tests/test_held_blocks.py` looks at every side of every block one can carry.

**The HUD** (`UI.init`, sized by `UI.layout`). Its metal is SVG (`chassis.js`), its readouts are laid on it by the places the
chassis names. Bottom left, the vitals cluster (`#meters`):

* *the bio monitor* (`#vitals`): three bars - health, blood, stamina - each with its mark at the root, a line down its
  middle and its figure in a black window beside it. A bar's length is eased by CSS, and what was lost fades after it (the
  ghost); a bar pulses when it is low (health under 30%, bleeding, stamina under 15%). Beside them the keys: the **test tube** folds the
  vitals panel away and brings it back (`foldVitals`, kept in `localStorage` `rb_vitals_folded`), **?** opens how to play, **MAP**
  the map; then *your purse* (the amount glows green when it grows, red when it shrinks) and
* *the mode buttons*: Live, Overseer (F6) and Creative (F4), lit for the mode you are in, their keys on them. With the mouse
  free (the overseer's view, before the first click) all of these are buttons (`.hud-click`): Live flies you back into your
  eyes, Overseer out of them, Creative switches creative mode;
* *the vitals panel* over it (`.tray`), a window of its own: your portrait, live, as on a screen (below: *your live
  portrait*); your wellbeing across the top (every need, your health, blood, pain and sickness, weighed, drawn from the real
  numbers - with the mood in a word: Thriving, Content, Getting by, Uneasy, Struggling, Miserable, in its own colour:
  `--mood`); and a key for each of your six needs - food, water, energy, warmth (37 °C is full; colder or hotter empties it),
  hygiene, bladder: its icon, its name, its figure (a percentage; the warmth in degrees) on the plate and never over the
  coloured fill, and a bar under them (`_gauge`); up to three arrows beside the figure while it rises or falls (`TREND_S`:
  the slope over the last six seconds, so the server's rounding is no trend; a jump starts the reckoning afresh); a need
  under a fifth turns its key blood red;
* *the conditions* over the tray (`_conditions`): a strip with an icon for each thing you are going through - pain,
  bleeding, out of breath, shock, dazed, drink, nausea, freezing or overheating, wet, a drawn weapon, seated, asleep,
  God mode, potion effects - the dangerous ones pulsing.

In the middle of the lower edge the hotbar in its rail; bottom right **the kit** (`_kit`): keys for the journal, the people
with you and your pack, and a screen with what is in your hand - rounds in the magazine and in the pack for a gun (with a
RELOAD key), how many, how sound a tool is - its name, and at the end of that line a word: a weapon drawn or stowed, a tool
sound, worn or failing.

Top: the compass (2 px a degree, its strip moved by a transform; `beacon.js` puts the marker's star on it the same
way) with your heading under it, the day wheel (a sky disc that turns with the time of day behind a hill - the sun
up by day, the moon and stars by night) with the time, date, season and the world's speed if it is not x1, and the
weather (its icon by day or night, the temperature, wind). Under it the **message line** (`setTarget`: what you are looking
at and what a hand does there), while four **corner marks** stand round the thing itself (`setBrackets`, from
`Game._entBox` / `_blockBox`: ice blue round a person, red round something hostile, mint round whatever one can use - a door and a
bed whole, both their cells). A plain block has its thin black outline in the world instead (`Player.outline`): one or the other,
never both, by one question, `Player._interactive`.
Top right: **the plan of the ground about you** (`minimap.js`), the town and your standing there on a lit plate, what people
call you and a bounty; the creative badge ("CREATIVE · FLYING" in flight). The capsule canister stands on the right in
creative mode, and only then.

Top left: **the notices** (`#notify`, `notify(kind, text)`), small strips with an icon for each kind: what the world has to
say - a hound's bite, a find, a gift, news from another town. The same one again is one strip with a count. They have the
upper quarter of that side and as many as fit in it (the oldest makes room; the journal keeps them all), what is said near
you the rest: it runs up a terminal over your conditions (`#chat`, whole lines only, the line you type under it), so the two
never meet (`tests/test_hud.py` fills both at seven sizes).

*The plan* (`MiniMap`) is a slice through the loaded blocks at the height you stand at, north up, you in the middle: open
floor dark, walls as bright lines round it, lower things dimmer, doors amber, glass ice blue, water ruled in blue. Your party and your
animals are always on it; anybody else only when you have seen them, their dot fading out where they were last in sight -
it never tells you who is behind a wall. The MINIMAP key on the world map puts it away (`rb_minimap`).

*With a window open* (`UI._stage`) the HUD makes room: one in the middle leaves only the bars along the lower edge
(`#hud.windowed`; `--hud-b` is their height, which windows keep clear of), a conversation not even those (`talking`), one
docked at the right (`.docked`: the display stand's, a device's, a machine's) all but what stands there (`docked`). The
notices keep their place at the top left and come up over the window (they are moved from the HUD to the page itself while it
is open); in the overseer's view they stand under its bar (`--adm-b`), beside its tools.

*Your live portrait* (`selfview.js`, made by `UI.updatePortrait`, its figure built anew when your clothes or your look
change). The shared portrait renderer (`portrait.js`) draws your character on the screen frame after frame - at most 30 a
second (`fps`), none while it can't be seen (`active()`: the HUD hidden, the panel folded away, creative mode, left out
of a narrow window), its pixels matching its size on the screen at any HUD scale (`screen`), a three-quarter bust
(`turn`) whose camera follows the head (`track`: seated, a child, someone tall all framed alike, the posture followed
gently so the breathing and the small movements still show), lit as in a studio whatever the world's light. It breathes,
blinks, shifts its weight and fidgets as anyone at rest does, and it shows how you are:

* `selfState(u, wb, prev)` (`selfstate.js`, pure - tests/test_hud.py runs it in Node) turns the HUD message and your
  wellbeing into the figure's state: the face of your strongest feeling (pain; fear when bleeding badly or drowning;
  disgust when sick or filthy; playful, then dreamy when drunk; worried in the cold, uneasy in the heat or out of
  breath; sad when hungry or thirsty; sleepy when tired; worried bursting for the toilet; a hard, set face with a weapon
  drawn) or, beneath it all, your mood's (Thriving happy, Content, Getting by, Uneasy, Struggling sad, Miserable in
  tears) - the face shown keeps its place against a rival only a little stronger (no flicker); the body's feeling
  (`em`: slumped in sadness, tense in fear...), shivering and arms in when cold, hunched in pain; the eyelids (`lids`:
  heavy when tired or drunk, shut asleep or out cold - upright, the head bowed a little, the face still in the frame);
  the breath (`breath`: panting - with the mouth working - when winded, slow and deep asleep); a hand to the forehead
  and a sway when dazed; what troubles you, most first (`why`: each an icon and a word) and the screen's looks (`fx`);
* what happens shows for a moment (`SelfView.react`): a blow (a flinch - `flinch` on the figure - a pained face, the screen
  flashing red), healing (relief, a green glow), eating (`bite`: the food from your hotbar to the mouth, chewing) and
  drinking (`sip`), money coming in (a smile), what you say in the chat (the mouth moves: `speak`), and the notices -
  a gift, a birth or a tamed animal (happy), a death (sad), the law or a warning (worried), a discovery (surprise, then
  curiosity), a skill (proud), a fight (angry), creative mode (playful); a stronger moment is never cut short by a weaker;
* it glances the way you turn (your view's turns carry its eyes and head a little that way, then back to you) and looks
  up or down as you do; drunk, its head sways; with the mouse free it looks at the mouse over it (`.hud-look`), and its
  tooltip says how you are ("You — Content, but hungry, cold");
* a sign in its corner shows what troubles you most (that need's or condition's icon), a sleeper's Zz or, when all
  is well, now and then a little sun; the screen frosts over in the cold, flushes in the heat, turns sickly when you are
  sick, glistens when soaked, dims asleep, goes grey in death and pulses red when your life is in danger.

`UI.dispose()` (the last step of `Game.stop`) stops it and takes the HUD, the tooltip and the drag icon off the page (each
game makes its own).

`UI.layout` (on every resize) scales the whole HUD (`--hs`, used with the CSS `scale` property) so that the monitor, the
hotbar and the kit never meet, whatever the shape of the window; where that would be under 0.72 of its size, the kit and
your portrait are left out and the hotbar stands at the right (`#hud.compact`), so the needs keep their names and figures as
large as can be - and the portrait is drawn as soon as there is room for it again (`tests/test_hud.py` tries seven sizes).

**F4: creative mode** (`UI.setCreative`). The HUD takes the class `creative`: the vitals panel folds away into the monitor (a
CSS transition of its transform and opacity), the monitor's bars empty, "Creative" is written over them, the Creative
button lights and a card says so (`modeCard`). Back in survival the tray unfolds and the needs come back one by one
(`.tray.unfold`). The trends start afresh either way.

**F6: the overseer's view** (`admin.js`). `Admin.active` is whether you are in the view; `Admin.camOn` whether its camera is
the one drawn - also while it flies between the view and your eyes (`game.js` renders, lights and labels the world from
`admin.camera` while `camOn`, and the beacon, the waypoint marker and the chains' hands follow it). Going in, the camera
flies from your eyes (`fly`, `FLY_IN` 1.05 s of game frames) along a gentle arc to the overseer's place - behind and above
you, looking the way you looked - with an eased position, a slerped turn and its field of view narrowing to 55 degrees,
while the cutaway sinks from the sky to its level (`cutAt()`: the floors above you peel away; people above it are hidden)
and the arm in your hand drops out of sight (`armDrop()`, read by `player.js`). Going back (`FLY_OUT` 0.9 s) it flies into
your eyes wherever they are now - you can already look about - and lands exactly there. F6 in mid-flight turns the flight
round from wherever the camera is. The HUD goes with it: the first-person parts (crosshair, compass, hotbar...) tuck
themselves away, the tool palette, the time bar (with the Sims-like speed buttons: pause, x1, x5, x20, x60) and the
banner slide in, the iris of the view turns once (`#viewshift`, blades of steel) and a card names the view
(`UI.setOverseer`). The bar's **Aliens** group (the Hollow, docs/hollow.md): *Hive here* founds a hive at the middle of the
view after a question (`{t: 'hollow_admin', op: 'hive_found', pos: [x, y, z], here: true}`, y the ground there as far
as the browser knows - the server finds its own; without `here` the server would found it beside the town nearest pos;
the chunks it grows into come back in `chunks_refresh`, and are fetched again; over ground somebody has changed - a
chunk edited or saved, a town's - the server refuses it and says why in a `notify`) and *Send a UFO* sends a harrow-ship
over it (`{op: 'ufo_fly', pos: [x, z]}`). The selected person's panel (built once per person, its lower part rebuilt
on every `npc_inspect`, 1.5 s) has an **Alien abduction (UFO)** button built once and brought up to date from the
reply's `ufo: {ok, why, hive}` (`_refreshUfo`): enabled, it asks first (`uiConfirm`) and sends
`{t: 'npc_admin', id, op: 'ufo_abduct'}`; disabled, the reason is written under it (a disabled button's tooltip is
easily missed). No reply field (a server without the Hollow) or someone under 18: no button at all. Below it the panel
shows the person's **clothing and inventory** as the same draggable slots the Inventory window uses (`ui.slot`, addresses
`p:<id>:<slot>` / `n:<id>:<slot>`), and under them **your own inventory** (`_playerInv`, the player's `i:`/`o:` addresses
as always) so things drag between the two: the drag system's mouseup sends `{t: 'inv', op: 'xfer', a, b, n}` and the
server's `_ref` resolves both sides (the `n:`/`p:` kinds carry the person so they notice a thing move, `_npc_notice`).
Double-click a slot for its old click action (take off / put on / remove); shift-click is the quick move. A **Take
everything** button above the clothing grid (`{op: 'take_everything'}`) empties every pocket and every garment into your
pack in one go - what doesn't fit stays with them, and they notice either way. The clothes of anyone under 18, and of a
woman the Hollow holds, stay on, by every one of these ways (`npcs._clothes_stay`). The panel's own part refreshes on every
`npc_inspect`; your part refreshes whenever the server pushes the inventory (`game.js` calls `admin.refreshPlayerInv`).

**Windows.** Every window has its icon on its spine and an icon on every tab; buttons carry the icon
of what they do. The 18+ notice, the menu, the New World screen, the pause menu,
the death screen, the travel screen, the Display Stand's panel and the F7 diagnostics are all in the same style. A
question (delete a world, quit, reset the settings, kill someone from the overseer's view) or a message (a world that
would not start) is a card of its own over a dimmed screen (`dialog.js`: `await uiConfirm(text, {title, ok, danger,
icon})` is true or false, `uiAlert` resolves once read): Enter answers yes, Escape or a click beside it no, and while it is
up every key goes to it alone (a window-level capture listener) - Escape never also closes the window behind it.

## Smooth movement (`entities.js`)

Snapshots arrive at 10 Hz carrying the server's `tick`. Positions are stamped with server time
(`tick * 0.05`), not arrival time. A render clock (`rt`) runs a little behind the newest server time; the margin is a
jitter buffer that grows with how unevenly packets arrive (0.12-0.4 s) and the clock speeds up or slows
down gently to hold it.

* **The server's rate.** The server's game time does not always run at real speed: with many people about (or on a
  slower machine) its ticks take longer than 50 ms and the game runs at, say, 85%. `_clock` learns that rate as well
  as the offset, from the fastest deliveries: local time minus server time has a lower edge that is a straight line,
  and its slope is how much slower the server runs (`drift`, `rate = 1 - drift`, kept within 0.5-1.1): from the fastest
  delivery of the older and of the newer half of the last 6 s, learnt over about a second of time (a clump of packets
  read after a long frame counts once, and a delivery that comes over 0.4 s late teaches nothing). The edge's height is
  the fastest delivery of the last second carried forward along it; it follows deliveries that come later only slowly
  (12% a packet). A step in that edge is not a new rate: the game thread held up for over half a second (a long save, a
  fast-travel arrival) loses that time for good, so when every delivery of over half a second comes more than 0.4 s
  later (or earlier) than the clock's course, the clock goes with it at once and the rate is learnt afresh from the
  deliveries since (the one learnt so far is kept meanwhile). The same happens when deliveries come late for a while
  (a busy browser) and then are back on time. (Taken over the window, a 3 s stall read as a server at 40-55%: everyone
  walked in slow motion for seconds afterwards, then the clock jumped.) `serverNow(now)` is the server time the
  freshest delivery would carry now, and `_tickClock` advances `rt` at that rate. (It used to advance at real speed:
  with the server at 85-87% it ran into the extrapolation cap and sat there - 46-82% of frames - so everyone was pushed
  ahead, frozen until the next packet, then hurried on: stop-and-go, legs still.)
* **The clock step.** Each frame `rt` moves on by the frame's real time (all of it, up to 2 s: a long frame - a busy
  browser - is not followed by a hurry to catch up) times the rate, plus a share
  (`1 - e^(-2.5 dt)`) of the way to its target, both taken at this moment and kept within 0.6-1.6x the rate. (The error
  used to be measured against where the clock was a frame ago: after a long frame - a busy browser - it overshot by
  a lot and then crawled, a swing in everyone's speed.) Past the newest snapshot (a late one) it slows down into the
  cap (`EXTRAP`, 0.2 s) rather than run into it and stop dead.
* **Between and past snapshots.** People and animals are interpolated along straight steps; past the newest snapshot
  they carry on along the last step (at most `EXTRAP`). When a new snapshot says something else about a moment
  already drawn (it came late and the entity was carried on past it), the difference is not jumped at once but blended
  out over 0.08 s (`_place`, `corr`): nobody snaps sideways or back. Teleports (more than 4 m in one step) snap.
* **The gait follows what is drawn.** `e.speed` - what drives the walk and run cycle (`person.js`: moving above 0.25 m/s,
  running above 3.2) - is the ground speed actually drawn this frame, smoothed over 0.12 s (more than 10 m/s is a jump, not a step - but a
  runner over a long frame is still running). Legs move when, and as fast
  as, the body does: nobody slides along with still legs, nobody walks on the spot. (It used to come from the
  snapshot step speed, which read 0 at the extrapolation cap while the body still jumped on.) A person far off (over
  36 m) or out of view (not within 4 m) is posed only every third or fourth frame - with all the time gone since they
  were last posed, so their walk cycle keeps pace with their body.
* **Models a few per frame.** A new person's model (and a rebuild for a changed look, the Skinnier option, an animal's
  winter coat) is built in the frame loop (`_modelFor`), nearest first, until 8 ms of the frame are spent (at least one
  a frame); until then a person whose look changed keeps the old body. (Thirty looks arrive in one `npc_app` answer;
  building them all there and then made 40-50 ms frames.)

## People (`person.js`, `skin.js`, `face.js`)

* `HumanModel(app)` builds the figure from the appearance sent by the server (`NPC.appearance()`):
  `_measure` turns sex, age, body form (`classic`/`slim`/`skinny`), fat, build and the body-shape genes (bust,
  hips, waist, thighs, shoulders, leg ratio) into box sizes in skin pixels; `build` makes the joints and boxes
  (a woman's torso steps in through the ribs and flares into the hips) and the 3D clothing pieces.
* `skin.js` `paintSkin` paints a Minecraft-style 64x64 layout (at 2 texels per pixel) - the underskin first,
  then underwear, trousers, tops, jackets, shoes, hair - plus extra areas for 3D pieces. Add a garment look in
  the painter for its `shape.kind`.
* `face.js` `FaceRig` draws the 16x16 face live: eyes with blinking and gaze, brows, mouth shapes, blush,
  tears; `EXPR` maps an expression name to eye, brow and mouth settings.
* `HumanModel.update(dt, state, ctx)` each frame: gait from speed, then the activity (`anim`: work motions - `work`
  itself, for any work with no station of its own, the Hollow at a machine and a rescuer at a stand among them: standing,
  legs together, both hands forward at the work in small motions in turn, the head bent to it -, kneel, squat, dance,
  cheer, cry, despair, rage, phone...), then a pose (`_pose`: hands on hips, arms crossed,
  hug self, wave...), then the emotional body-language layer (`_emotionLayer`), foot planting and pelvis
  height, smoothing, skirts, look-at with head and eye limits, the face, hair and cape sway. A portrait may also give
  `lids` (0..1: the eyelids - shut below 0.3 without lying down), `flinch` (0..1: the head jerks back, the shoulders
  come up), `breath` ([rate, depth]: the breathing's own phase, so panting or a sleeper's slow breath never jumps) and
  the close-up poses `bite` (food to the mouth and down) and `sip` (the drink raised, the head tipped back) - none of
  them used by the world's people, who move as before.

Extras on the model: `setRot(r)` greys a body as it rots (the `uRot` uniform mixes the skin toward grey; the
dead get no pose and hold nothing), `setPregnancy(f)` grows the belly (a box textured from the body's front
rows, base and over layers, on the spine joint; it shows from about f = 0.15 and grows to a full bump at
term), and `setCollar(on)` puts a steel band with a ring at the front round the neck (on the head joint;
`collarPoint(v)` gives the ring's world position for the chain). Poses for the chain: `dragged` (leaning
back, hands on the chain) and `collar_tug` (hands at the throat).

To add an animation: add a `case` in the activity switch in `update` (set joint angles on `p`; `swing(freq,
amp)` helps), and have the server set `npc.anim` to that name. For a pose: a `case` in `_pose` and `npc.pose`.
Check it with the portrait gallery (testing.md) from the front and the side.

## Creatures (`models.js`)

`CreatureModel(snap)` builds a rig of blocks by body plan (`BODY`: quadruped, small, bird, fish, insect, reptile;
legs on hip pivots, the head on a neck pivot at the front, -z) sized from the species' height and width, and the
species' own features from `LOOK` (ears, horns, antlers on males, beards, manes, humps, long hair, ringed or bushy
tails, crowns, wattles, glowing seams). `update` eases between poses by the server's `anim`: a walk cycle and head
bob with the ground speed, the head down for `graze`/`drink`/`eat` (a negative x-rotation of the neck: positive
lifts it), lying down for `sleep` (legs folded, birds' heads tucked), `alert` (head up; hares, marmots and red
pandas sit up), `stalk` (low), `attack` (a lunge), `warn` (big animals rear: `REARS`), `fly` (wings beat, legs
tucked) and `swim`. `entities.js` rebuilds a creature whose `coat` (a winter coat) or size (growing up) changed.
`node tools/creature_gallery.mjs` draws every species in every pose for checking.

## Light (`env.js`, `world.js`, `person.js`)

`env.js` computes, each frame, the sun (or moon) direction, a warm sun colour (golden at dusk, blue moonlight
at night) and a cool sky colour, and how much direct light falls (none under heavy cloud). It writes them to
the world shader uniforms (`uSunDir`, `uSunColor`, `uAmbColor`) and to `PERSON_LIGHT` (shared by every person
material). Blocks are lit by sky light (from the light engine) times sky + sun, plus warm torch light, smooth
ambient occlusion and fixed face shading indoors; people get wrap lighting, a faint rim and the warm tint of
nearby lamps (`setLight(brightness, torchShare)`). Both finish with the same soft highlight roll-off.

The direct light is golden and strong with the sun just above the horizon, and dimmed where cloud shadows pass.
Sky, clouds, haze, biome colours, snow cover and wet ground, ambient particles and lamp glow are described in
weather.md.

## Debug views

* F7 - diagnostics panel: render and server timing, weather, population, the learning networks.
* F10 - Full NPC Debug, anywhere: vision cones, hearing rings, what each NPC perceives, heard noises, paths,
  emotions and needs over every active person. `AWARE nn% seen by ...` is how watched that person feels -
  by anyone looking at them, other people as much as you (see npc-mind.md, "Being watched"); `SEES YOU` is
  their own awareness of you, and the vision fan glows red once they have spotted you. `METERS PAUSED`
  marks someone whose meters are paused. Works with or without the F7 panel.
* F6 - the overseer's (admin) view: a free camera and the admin tools, reached by a camera flight out of your eyes and
  back (see "The interface"); click a person to inspect them (also F2). The NPC panel has God mode and **Pause meters**
  side by side.

## The collar chain (`chain.js`, `Game._chains`)

`Chain` is a Verlet rope of 34 rigid links between two pinned ends - the player's hand (in the viewmodel's place
in first person) and the collar's ring - or with the hand end free when nobody holds it (it trails along the
ground behind them). Each frame is split into substeps (stable at any frame rate): the free links move under
gravity with drag, the link lengths are relaxed 14 times in alternating sweeps (one-sided: a chain bunches up
and piles on the ground but never stretches), and every link is pushed out of the world's collision boxes
(`physics.blockBoxes`) with friction where it rests. `tension` reports how far beyond its length the ends are
pulled. It is drawn as one `InstancedMesh` of oval steel links, each a quarter turn from the last, and it
clinks when it snaps taut and rattles as it swings (`Audio.chain`). Its length is the server's leash length
less the hand's reach and the ring's offset, so it goes taut exactly when the person is being dragged.
`Game.leashPull(pos)` holds the player back past the chain's length (the harder they pull back - the
snapshot's `leash` value - the slower you go, and 1.3 m past it you stop); `{t: 'collar', id}` puts the collar
on or takes it off, `{t: 'collar_tug'}` yanks it (`Chain.tug` sends a wave down the links), and `{t: 'leash'}`
tells the client whose chain is in hand.

## More than one browser

There is one player, however many browsers have the world open - two tabs, or the devices of a network when it is shared
(`main.py --listen`). The last one to come in plays. The server tells the others (`{t: 'wheel', on: false}`): they look on
(`Game.watching`, `Game._wheel`) - no controls, the HUD's keys out of reach (`#hud.watching`), no window opened by what comes in
(`OPENS`), a plate over the hotbar that says so (`UI.watchBar`) - while your eyes go where they go in the browser that plays
(`{t: 'eyes'}`, `Player.follow`). *Take over* is to join again, which brings the pack and everything else up to date with it (and
the way back into life, if you died meanwhile); whoever is left when the one that plays is gone gets the controls (`left`). A line
that drops while looking on comes back looking on (`join` with `watch`) - or with the controls, if nobody has them by then. When the
world is closed, or another one opened, from one browser, the others go back to the menu and say why (`{t: 'unloaded'}`). *Leave*
there leaves the world as it is. On another machine (`/api/state`: `guest`) *Quit* leaves the game running where it runs - and the
world open while others have it open -, and the settings do not show the language model's key (architecture.md).
`tests/test_hud_play.py`, `tests/test_listen.py`.

## Creative mode and capsules

F4 toggles creative mode (`{t: 'creative'}`): the server holds the player's needs, stamina and health full
(`Player.hold_full`), the HUD folds the needs away into the monitor (see "The interface"), shows a CREATIVE badge, and the
capsule canister appears on the right
(`UI.updateCanister`: up to six glass capsules, each with a still portrait drawn once by the shared portrait
renderer; the chosen one is highlighted). Out of creative mode it is put away, whoever is in it - they are there again with the
next F4. Page Up / Page Down (`capsule_prev` / `capsule_next`, rebindable)
move the choice (`Game.capSel`); J (shared with the journal; in creative mode it is the capsule key) catches the
person under the crosshair (`{t: 'capsule', op: 'capture', id}`) or, if nobody is targeted, sets the chosen one
down at the block face you look at (`op: 'release'` with their `id`, like placing a block). J at an NPC Display Stand
(`op: 'display'`) and J at one of the Hollow's devices that hold people (`op: 'hdev'`, the same block face) put the chosen
one in; an empty canister at either, with someone already held, catches them instead. `capsule_in` / `capsule_out` effects draw a glowing sphere streaking into you or bursting open.

**Flying** (creative only): a double-press of Space - two presses within 320 ms, timed by the keys themselves
(`Input.doublePressed`, so it works at any frame rate) - takes off; another double-press lands. `Player._flyStep` moves
with the same collision as walking (`moveEntity` without gravity): Space rises, crouch sinks, sprint flies faster
(10.9 / 21.6 blocks a second). Coming down onto the ground lands; so do leaving creative mode, sitting, sleeping, dying,
a respawn and a journey's end (`correct` with `respawn`). The creative badge reads CREATIVE · FLYING meanwhile
(`UI.setFlying`). The
'input' message carries `fly: true`; the server accepts it only in creative mode (`player.flying`) and never counts a
fall against you in creative mode, so a flight ended in mid-air never hurts. In survival a double-press does nothing.

## The NPC Display Stand (`display.js`, `display_pose.js`, `displaymenu.js`)

The stand is a block of shape `plate` (a 3/16 slab in `shapes.js`, collision identical to the server's; the mesher draws
the plate with its own textures - `display_top`, `display_side`, and the glowing emitter on the `front` slot only, never the
underside). Its tile `{type: 'display', v, occ, name, since, cool, cfg}` comes with the chunk payload and every `blocks`
edit; live changes come as `display_state` (no re-mesh). `DisplayFields` (`game.displays`) keeps one entry per stand
(`stands`, keyed 'x,y,z'): a payload's tile and a `display_state` are compared by the cfg version `v` and the newer always
wins, so a chunk still loading never undoes a change made a moment ago. Visuals are built within 64 m of the camera,
reduced past 48 m (the plate's glow only) and gone past 72 m; each stand updates in its own try/catch.

* **The field** (when someone is held): the column (a shader: drifting noise, a fresnel rim, scan lines, the field
  colour and glow, the frosted veil, a flare ripple when they struggle), two broken rings turning with the body, the cuffs
  at wrists and ankles (and the waist band) placed every frame from the person's own joints, tethers of light from the cuffs
  to the rings, motes, sparks where a cuff jerks, the field's light on the person (`model.lightF`: they are seen at night),
  the hum. Effects: `display_in` (a beam, the column growing, the cuffs snapping shut), `display_out` (collapse, ring
  shock, sparks), `display_break` (crackle, sparks, a dim-out) and `display_tamper` (sparks toward the rescuer).
* **No strobe** (photosensitivity): the column's throb is a +/-22 % swell of at most 2 Hz (`pulseRate`, quickening with
  the occupant's fear), integrated as a phase so a rate change never jumps; a field recovering after a rescue dims and
  swells smoothly (`flickerAt`: at most two eased dips a second, never a fresh random brightness per frame). Tested.
* **The body** (`entities.js` calls `displays.place(e, st, dt)` right after placing a held person): the yaw is the newest
  snapshot's yaw carried forward on the render clock by the field's turn rate (`yawAt(yaw, w, t, rt)`, clamped to a
  second), so every browser draws the same turn for the same server instant; x/z are the stand's centre, the float bob
  (`bobAt`, at most 6 cm) and the tilt about the hips are applied to the model. `person.js` calls `displayPose` after the
  emotion layer: arms held out by the cuffs (`shLZ = -(0.20 + arm*2.40)`, signs in the file's header), legs by
  `legEff * 0.5`, thighs forward by the hip bend, the torso leaning back against them; the person's own state on top -
  a struggle pulls against the cuffs (`sg`, swing rates by mode), a flinch when the flare jumps (`fl`), sagging limp
  (`sa`), the head bowed, lifted, lolling or thrashing by mode, eyes shut or half-lidded (`ey`), a tremble with fear or
  strain past half. It poses from what the field really holds (`disp.cur`, the server's ramped and room-limited values),
  not from the settings, so a late joiner or a room limit never shows a pose the person isn't in; this browser's own panel
  previews its change at once (`model.dispPreview`) until the field's values catch up. The envelope (`envelope`, `legEff`)
  is applied to whatever arrives - junk, presets, struggles: hip -20..45 degrees, tilt within 20, legs drawn in as the hips
  bend or the body reclines. Guards in `person.js` keep a held body from crouching, sitting, planting its feet or holding
  an item.
* **The current** (`disp.el`, and the effects `display_charge`, `display_jolt`, `display_heart`): `weapons/volt.js` moves the
  body (`VoltBody`, laid over the pose after its smoothing), `weapons/current.js` draws and sounds it (`Current`, one per
  occupied stand while there is anything to show: `v.cur`): arsenal.md. While it runs the column's own flare stands back
  (`st.volt`) so that the person is to be seen. Its brightness swells and fades like everything else at a stand; only
  thin strands and small sparks jump.
* **The panel** (`displaymenu.js`, from `display_open`: right-click, E or X on the plate, or "Field settings" in a held
  person's menu): docked right, the world in view; who is held and for how long (in game time), their activity, a live
  Comfort meter computed with `display_pose.strain` on the values the room allows (`lim`) and the occupant's body factor
  (`pf`, sent with `display_open` and every `display_state`); every setting with its range and unit (`data-k` on each
  control), sent at most every 160 ms while dragging and once more on release (`display_cfg` with `final`); the section
  Current: the Shock interval, its Power, and "Jolt now" (`display_jolt`); presets
  (built-in and up to 12 of your own), Face me, Reset, Release (a second click within 3 s). A control being dragged is never
  overwritten by another browser's echo. Escape closes it (from a slider or the name box too); it closes itself 9 m away,
  when the stand goes or when you die; closing sends `display_close`. At a stand holding one of the Hollow's captives
  `display_open` and `display_state` carry `hive: {why, keys, env}` (the keys the player may still set - the field's
  look - and the envelope the pose is kept in); the server refuses the rest with a notice and sends the settings as
  held, so the sliders go back to them.
* **J at a stand** (`Game._capsule`): the crosshair's person first (catch them), then the stand under the crosshair - with
  a capsule chosen, `{t: 'capsule', op: 'display', x, y, z, id}`; with an empty canister and someone held, catch them -
  then the old paths. An empty canister at an empty stand is a notice in the browser.

`display_pose.js` is pure (no imports): the cfg table and `cleanCfg` (bit for bit `display_cfg.clean_cfg`, the rounding rule
`floor(v*10^d + 0.5)/10^d` included), `strain`, `comfortWord`, `limited`, the envelope, `displayPose`, `yawAt`, `bobAt`,
`pulseRate`, `flickerAt` - all run in Node by `tests/test_display_stand.py` against the Python.

## The 18+ notice (`mature.js`)

The first time the start menu opens in a browser, a card over it says the game is for adults: violence, injury and death;
captivity and restraint; psychological distress. It is for adults, and adult content - including sexual content - is part of it.
Strong language is a setting (Settings > Gameplay). Continue, Play and both Create world buttons show it first
(`showMatureNotice` with what to do on accepting); **I am 18 or older - continue** stores
`localStorage.sentient_mature_ok = '1'` and goes on; **Leave** leaves
the card saying "You can close this tab now." `Boot.startGame()` itself is not gated, so programmatic starts work. Both
joins send `{t: 'join', mature: matureAck()}`; with the Strong language setting this turns on the rougher variants of the
stand's lines (npc-mind.md). Browser harnesses accept it in an init script (testing.md).

## Escape: one press, one thing

Escape closes the window on top (the map, the inventory, a conversation, a shop, the journal, the travel screen's map
panel...), or leaves the admin view, or pauses - one of them, never two. The cause of the pause menu popping up after a
single press closed the map: closing a window took the pointer lock back at once, inside the Escape key-down; the
browser then let the lock go again as the key came up (Escape releases the pointer), and the game read the lost lock
as a request to pause. Now:

* `Input` sees Escape first (capture listeners on `window`, so text fields and the chat box count too): `escDown`,
  `escAt`, `escUpAt`, and `escUsed` - whether this press has done its one thing yet.
* `Game.onUIClosed` calls `Input.lockSoon`: with Escape still held, the pointer is taken back only once the key is up
  (or after 4 s if the key-up is never seen).
* The `pause` action (when bound to Escape), the `escape` event (Escape in a text field) and the lost-lock handler each do
  nothing if the press is already used; a lock lost as an echo of a press that closed a window (`Input.escapeEcho`) just
  takes the pointer back. A press that pauses by losing the lock marks itself used, so a key-down that arrives after
  the lock change (some browsers) doesn't close the pause menu again.

## The world map and fast travel (`map.js`, `travel.js`)

`MapWindow` (M) draws the server's map image, rivers, roads and towns on a base canvas (redrawn when you pan, zoom or
something changes) and a live layer on a second canvas over it (`drawFx`, every frame while the map is open). It is
your map: outside creative mode it shows only what you have found (`_mapTowns`) - on opening it asks `GET /api/travel`
for the towns on it (`discovered`: those you have been to or come within sight of, and the hidden peoples' towns anyone
has found - see travel.md) and the sites (`places`: those explorers have found and those you have come upon); a town
you have not found is not drawn, has no realm disc, no name, nothing to click or hover. A town or site found while the
map is open comes at once (`map_found`). Explorers away from home are always shown. The towns you have visited
(`visited`, `here`) get a gold waystone ring and a bold name, the one you are in "you are here". Clicking a town (a click is a press and release that did not drag) selects it
and opens the travel panel at the right: for a visited town it asks `GET /api/travel/plan?to=<id>` and shows the
distance by road (and by boat), the journey's length on foot or riding with its nights and rests, when you set off and
arrive (clock labels), where you arrive (beside your bed, in the square...), who comes along and who stays, what your
pack holds and how you will be on arrival, and a Travel button - or, if the server refuses, the reason in red with the
button disabled. The planned route is drawn dashed on the map. Travel sends `{t: 'travel', to}`; a refusal comes back
as `{t: 'travel', phase: 'refused', reason}` (shown in the panel) and a notification.

Explorers away from home: the map polls `GET /api/explorers/away` every 1.5 s (`POLL_MS`) while it is open and draws
each party between its last two positions (interpolated over the poll interval, so the icons glide): a compass diamond
for an expedition, a square for a work party, a ring for an outing, coloured by what they are doing (travelling ice blue,
returning mint, camping orange with a little fire, resting grey, exploring violet, working amber), an arrow toward
their next waypoint and the leader's name with the party size. Hovering one shows a tooltip (leader, home town, people,
days out, what they are doing and where they are headed) and a dashed line to their goal (unless it is a hidden town no
one has found). `dispose()` (the window closing) stops the polling and the animation and removes the window listeners.

**The view** (zoom and centre) is kept: in memory (`game.mapView`) the moment the map closes, and on the server with the
player (`{t: 'map_view'}` on closing and a moment after panning or zooming stops; `map_state` brings it back on joining),
so the map opens where you left it - after closing, after a reload, after Save & quit. "Map" on a house or a lot for sale
(`Game.mapMark`) opens it on that place with a red pin (`game.mapPin`, not your marker).

**The marker**: a right-click on the map sets it there (`{t: 'map_marker', x, z}`); a right-click again, anywhere, takes it
away (`{t: 'map_marker', clear: true}`) - the legend line says which. The server answers every client with `marker`. On
the map it is an amber compass-star on a pin with a ring breathing round it (`_drawMarker`, in the live layer).
In the world `MarkerBeacon` (`beacon.js`, updated every frame from `Game._frame`) draws a pillar of ember light from the
ground with sparks drifting up it (soft camera-facing quads occluded by the land: an amber haze that reads against a
bright sky, an additive core that glows at night), a brass compass ring turning slowly on the ground (near enough to make
out), and a floating brass compass-star drawn through everything with the distance under it (an HTML label on a small
dark plate: metres, then km). The star keeps a readable size at any distance:
`clamp(64 - 9.5 * log10(d), 34, 60)` pixels, turned into a world size from the camera's field of view; the beam widens
with distance, and from afar is never thinner than 9 pixels on screen or shorter than 300 (and a little stronger), so
the pillar still stands out against a bright sky; beyond `FAR` (900 m) it is all drawn that far along the line of sight,
scaled to match, inside the camera's far plane. It stands on the ground once the chunk there is loaded (the top solid block, looking down through
leaves and logs; `_groundY`), before that at the height the world map gives (`marker.y`), easing between the two; it
fades as you come within a few metres; and its star (the `marker` icon) shows its bearing on the compass
strip (at the strip's end, an arrow pointing, when it is behind you). The waypoint block's marker (O) stays blue: the two never look alike.

**Creative mode** (F4): every town is on the map, and `GET /api/travel` adds to `places` every site of the lost age and
the hidden peoples' towns (a dashed teal ring, the name in italics) - and every place on the map is clickable for the
travel panel: a town (visited or not), a site (a plaque by kind: `mapicons.js drawSite`), a party of explorers
(their icon), your marker. The legend says so in
green, the panel shows a CREATIVE line and an "Arrive at once" checkbox (off by default; the plan is asked for with
`instant=1` and the journey sent with `instant: true`). Survival shows the sites someone has found (`places`), clickable for
what they are, but travel goes only to visited towns.

**The land under it** is a deck plan (`mapplan.js`): `landPlan(img)` reads the server's picture of the world (one point for
every 16 or 32 blocks) back into land and water, kinds of country and relief once, and `drawPlan` lays it under the map -
black water ruled in blue, dark teal land with its coast a bright chamfered line, thin lines between one kind of country and
the next, marks for woods, mountains, dunes and waste; coast and borders are paths, so they stay sharp however near you
zoom, and the blocks round you are shown in the plan's own colours (`planColour`). The globe among the buttons shows the land
in its natural colours instead (kept in `localStorage`, `rb_mapland`).

**Its pictures and the key** (`mapicons.js`). Everything on the map is drawn by `mapicons.js`: each kind of settlement as
an octagonal plate with its own pictogram (`TOWN_KINDS`: metropolis, city, town, village, hamlet, fortress, monastery,
mining, fishing, farm and industrial towns, camps and ruins) ringed in its realm's colour, grey and cracked when ruined,
teal and dashed when hidden, with a waystone ring of gold round the towns you have visited; the land a town holds as a
soft disc of its colour; the sites of the lost age as diamond plaques (`SITE_KINDS`); roads by what they are made of
(`ROAD_KINDS`: a highway of dark asphalt with a dashed line, a cobbled road, a gravel road, a dashed dirt track - all of
one material drawn layer by layer so crossings join); rivers by their width; your journey (marching dashes, red when
refused); you as an arrow with the cone of your view; your marker, a pin, people, companions, animals and hostile
creatures, explorers by kind and state; a compass rose, a faint grid and a scale bar of round lengths. The **map key** at
the bottom left (`MapWindow._buildKey`, folding, its tab kept in `localStorage`) has five tabs - towns (and the marks
on a settlement: visited, hidden, ruined), places (sites, the Hollow's hives, you and your marks), routes (roads by
material, rivers, your journey), life (people and creatures near you, explorers by kind and by what they are doing, the
harrow-ships), realms (the known realms and their colours) - and draws every entry with the same functions, so it
always shows exactly what the map does; a
right-click over it is a right-click on the map. Every entry is a switch with a count beside it (`_keyState`, from
`_counts`: how many are on your map - "2/5" when the filter shows two of five - and for roads and rivers how long they
are). A click shows only that kind (`_toggle`: the filter `game.mapFilter`, a set of values for each of town, mark,
realm, site, hive, line, life, exp, state, ufo - kept while you play; every key row's `cat` must be one of them, or
`_keyState` and `_toggle` fail): towns, sites, people and explorers of the kinds chosen, the
rest hidden (`_passTown`, `_passSite`, `_passLife`, `_passExp`: within towns the kinds, marks and realms chosen each
narrow it); roads and rivers are filtered on their own (`_passLine`), so choosing a kind of town leaves the land's roads
drawn. More clicks add more kinds, a double-click shows a kind alone; the filter's chips sit under the tabs (each takes
its kind away again) with "Show all", a dot marks a tab with a choice in it, and the folded key's head says "filtered".
Hovering an entry makes every such place on your map glow (`_drawKeyHover`: `drawHalo`, `drawLineGlow` for roads and
rivers - hidden by the filter or not, a preview; `drawHiveHalo` in the Hollow's green for hives and ships); an entry
the filter hides is dimmed, one with none on your map faded
and inert. "You", "your marker", "a house or lot", "in your address book" and "chosen to travel to" centre the map on
them. The info line counts the towns on your map, and while the filter is on how many places it shows.

**The address book** (`MapWindow._buildBook`, above the key and as wide: the two share the left column `.mapside`, under
the compass rose, the book giving way first when room is short and scrolling). Every place you bookmark is listed,
newest first (`game.bookmarks`, kept by the server: travel.md): its own picture (`_placeIcon`), its name and a line about
it (`_bookLine`: a town's kind, realm and whether you have visited it, a site's kind, a spot's coordinates - and how far
from you, kept up to date as you go; "not on your map yet" for one kept in creative mode), a compass when you can travel
there, an x to take it out. A click is a click on the place on the map (`_openBook`: centred, its travel panel open; a
kept spot sets your marker there again and opens the marker's panel); hovering one makes it glow on the map; it folds like
the key (kept in `localStorage`). The **Bookmark** toggle is in the travel panel, under the place's name and what it is
(`_bmToggle`): "Bookmark" - in the address book - "Bookmarked"; a town, a site, your marker (kept as a spot named after
the nearest town on your map: "Spot near Kettenwerk") - a party of explorers moves on and has none. The server's answer
(`bookmarks`) lists the book again and redraws the panel (`onBookmarks`). On the map a bookmarked town or site wears a
pink ribbon (`drawBookmarkTab`) and a kept spot is a stud with its ribbon and name (`drawSpot`). The keys at the bottom right zoom,
centre on you or your marker, show the land in its natural colours, and put the HUD's plan away or bring it back (MINIMAP); when the travel panel reaches down to them (a long journey on a small screen) they step
aside to its left (`_fitZoom`, run by a `ResizeObserver` on the panel, the map and the buttons). Both canvases are drawn
at the screen's pixel ratio. To add a kind: its pictogram in
`TOWN_GLYPH` / `SITE_GLYPH` and its line in the kinds' list (`tests/test_hud.py` checks every kind the world can make).

**The Hollow on the map** (docs/hollow.md). Every alien hive is on your map, in survival and creative alike: the places
of kind `hive` in `GET /api/travel` (`{id: 'hive:<id>', name, x, z, r, visited, alive}`) merged with `game.hives` (the
hub's list from `{t: 'hollow', kind: 'hives'}`, sent on joining and on any change; the hub then calls `refresh()`) by id
in `_hives()`, visited if either says so. A hive is never hidden by the key's filter (`_passHive`: the switch "Alien hive"
shows the hives alone, nothing hides them), always named, and drawn on the live layer (`_drawHives`, before `drawFx`'s
early return for no explorers, in a `try` of its own - a fault there would stop the live layer for good): `drawHive` - a
black ribbed hexagon round a slit-pupilled green eye, its glow breathing over about three seconds (no light swings more
than about a fifth), a dashed green ring once you have been inside, grey and unlit when the hive is dead (`alive:
false`). Hovering one points (`_hiveAt`, 14 px) and names it in the info line, which also counts the hives and the
ships. Clicking one opens its panel in the Hollow's green (`.tpanel.hive`, breathing slowly): "Alien hive · the Hollow ·
never entered / you have been inside", a line of what it is, no Bookmark toggle (it is always on your map), and - unlike
any other place - the journey is always asked of the server (`select`), so a hive you have never set foot in shows the
server's reason in red with Travel disabled ("You have never set foot inside ...") and the distance as the crow flies,
and one you have been inside (`_canTravel`) shows its journey and can be travelled to. When a refresh brings a new list
while a hive's panel is open (you have just walked inside it), the panel takes the new hive and asks for its journey
again (the panel compares the chosen place by identity). **Harrow-ships**: `GET /api/hollow/ufos` (`{list: [{id, pos:
[x, z], state, alt, beam, dir}]}`) is polled with the explorers (`_pollUfos`, its own `try`), but only once the server
has the Hollow - `game.hives` is a list or a hive is among the places - so an older server is never asked for a path it
would answer with a 404 (a console error). Each ship glides between its last two positions like a party (`_drawUfos`,
`drawUfo`: a dark ribbed saucer under a green dome, a faint glow round it, its ring of lights going round, its shadow
further off the higher it flies, a wake behind it, its beam and the pool of light it makes when `beam` is up); the
explorers' tooltip shows a ship too (`_ufoTip`: what it is doing, how high, which way). Ships are no destinations
(`_placeAt` skips them). Key rows: "Alien hive" on the places tab, "Harrow-ship" on the life tab (`tests/test_hud.py`
counts the rows: places 11, life 14). `tools/hollow_ui_shots.mjs` draws all of it from mock data.

`TravelOverlay` (`travel.js`) handles `travel` messages: `depart` opens a full-screen modal (a UI window, so you can't
walk about and the mouse is free; Esc can't close it while on the road) with the route on a small map, the journey's
length, a progress bar, the clock racing on and what you are doing (on the road, resting, camping, on a boat); `road`
updates it (`p`, `pos`, `clock`, `doing`); `arrive` moves the player (with the server's `correct`), turns them to face
the town's centre or their bed, shows the summary and keeps the screen up until the chunks around the new place are
loaded and meshed (`World.readyAround`), then fades out. Lightning is not shown while on the road.

## The Hollow in the interface (textures, sprites, icons, menus, the compass)

The alien faction's own parts of the browser are in `web/js/hollow/` (docs/hollow.md); these are its marks on the rest:

* **Block textures** (`textures.js`, the section "the Hollow"): a painter for every texture name the Hollow's blocks use
  (`sentient/world/blocks.py` `HOLLOW_BLOCKS`; `tests/test_hud.py` paints each in Node and checks it has a painter of its
  own and paints the same every time). Black glossy chitin is shaded smoothly (`gloss`) with a hard highlight along each
  plate, pale ribbed bone, a red-purple flesh, amber resin, and lumen green - the one colour that glows, always a soft
  halo round a bright core (`hiveGlow`), never a lone speck. Materials `hollow_carapace(_top)`, `hollow_bone(_top)`,
  `hollow_flesh`, `hollow_resin` (blend: clear, bubbles, threads), `hollow_deck` (hex plates, `hiveDeck`), `hollow_grate`
  (cutout hex bars), `hollow_glass` (blend), `hollow_lamp` and `hollow_vein` (self-lit at light 10+: their own colours
  are their glow), `hollow_conduit` (the pipe's box shows columns 10-21), `hollow_bars` (pane: a bar on the post's columns
  14-17), `hollow_spines` (cross), `hollow_pad`; the Seal-Door's halves are `hollow_door_lo` / `hollow_door_up` - never
  `door_<kind>_lower/upper`, which `P.door` would paint as a wooden door; the conveyor's `hollow_belt_top/side/front`
  (its top reads alike in every direction: the top is not turned by facing, and devices.js moves the treads), the
  gullet's iris mouth, the ossuary's bone frame (a chest: its box shows columns 2-29, rows 4-31). The device anchors use
  the parametrised `P.hdev_top(t, kind)` / `P.hdev_side(t, kind)` (texture names `hdev_top:<kind>`, seeded per name): a
  carpet anchor's top is a socket plate - a ring of bone round black chitin - wearing its kind's sigil (`HDEV_SIGIL`: the
  pod, the ribcage under its gland, the rooted shell, the eye under needles, the pipes, the wheel, the jaw, the bell, the
  closed eye, the Cantor's ring of glyphs), its sides (two rows seen) a chitin edge and its seam; the loom's stool, the
  memory chair, the dynamo's axle and the skin vat are drawn as what they are; the cradle and the vine hang on cords in
  columns 15-16 (the chain's box), the rest of their side texture a picture of the device for its item icon.
  `tools/atlas_preview.mjs` (filter `hollow` or `hdev`) and `tools/hollow_ui_shots.mjs` show them.
* **Its things** (`itemart.js` in the interface, `sprites.js` in the hand): `crown` (a spiked chitin crown, green at its tips and along its band: the Thrall
  Crown); a second colour far brighter than the first is drawn as a glow (`glows`), so the tow tether (`collar` in chitin
  and green) shows a lit seam and the neural lash (`rope`) a live tip; a `rope`'s second colour marks its end (a
  tourniquet's red tag).
* **Icons** (`icons.js`; gradients `ch` chitin, `ag` lumen green, `lv` lavender, `ar` amber resin - lowercase letters only):
  `hive`, `ufo`, `crown`, `tether`, `pod`, `gland`, `cocoon`, `organ`, `wheel`, `maw`, `bell`, `cradle`, `memory`, `vine`,
  `sigil`, `gem`, `unlock`. `KIND_ICON.hollow` is `hive`: `{t: 'notify', kind: 'hollow'}` is an eerie green strip
  (`#notify .note.hollow`, its glow breathing over 3.4 s).
* **A held captive's menu** (`panels.js` `NPCMenu`): the server may name entries itself (`m.labels`, e.g. `{"free": "Open
  the pod", "device": "Device"}`); they are shown in the Hollow's green with their icons (`unlock`, `hive`), and send
  `{t: 'npc_action', id, a}` like the rest (the log says what you did in the label's own words). The conversation's live
  portrait copies the new snapshot fields with the rest (`hold`, `crown`, `lead`, `mark`, `al`, `cst`, `cloak`).
* **Using things** (`player.js`): blocks tagged `hollow_device` are interactive (right-click or E sends `use_block`, as a
  station does: the server answers with the device panel), and the tow tether (`hollow_tether`) is the NPC Collar in the
  hand - every collar test is `isCollar` (`COLLAR_KEYS`): on someone and off, the tug, hooking to a block.
* **The compass** (`beacon.js` `_hiveMarks`, every frame): each hive you have been inside, and any within `HIVE_NEAR`
  (220 m), is a green eye on the strip where it lies (an arrow at the end when it is behind you), from `game.hives`;
  silent hives are left off, and none show in the overseer's view.

## The Hollow's people and machines (`web/js/hollow/`)

* **The hub** (`hollow/index.js`, `game.hollow`): made by game.js after the displays; it owns the device visuals, the
  ships, the tethers and the effects (each built and updated in its own try/catch), keeps `game.hives` from
  `{t: 'hollow', kind: 'hives'}`, opens the device panel (`hdev_open`) and closes it when the server says it is no longer
  open there (`hdev_close`: too far, the device gone), asks again for the panel it shows after a reconnect (`rejoin`:
  `hdev_open` with `reopen`, taken out to 9 m), routes `hdev_state` and the `hollow_*` effects, and makes ship models for
  entities.js (`ufoModel(snap)`). `chunks_refresh` (a hive stamped into chunks already sent) drops
  those chunks - and any fetch of the old copy still in flight - for the loader to fetch again.
* **The true form** (`hollow/alien.js`, `skin.js paintAlien`, `person.js`): an alien in its true form (`app.alien`) is
  the person model with a black glossy ribbed carapace and dim green veins (a second, unlit glow canvas through
  `glowShadedMaterial`), a swept-back cranium, swaying dorsal tubes and claws, longer limbs and a wasp waist (`alienBody`),
  and each caste's own pieces (the Cantor's crest and mantle, a Sentinel's plates, a Keeper's ribbed apron, a Wright's
  tendrils, a Seeker's long fingers, a Pilot's hood, a Drone's hump); a Stalker is darker with a faint rim shimmer and
  `cloak` makes it translucent with a slow fresnel rim. `AlienFace` (face.js) gives it glowing slit eyes that blink only
  slowly. Name tags of a true form (`al: 1`) show its designation and caste in green. A Mask is an ordinary person with
  `MaskTells`: long stares, then a slow blink or a triple flutter, and in the dark now and then a faint green glint in
  the eyes. A Wright, Keeper or Drone at a machine (`anim: 'work'`) works it with both hands, as a person does. The
  Thrall Crown's throb takes its phase from the wearer's appearance (`seedPhase`): never `Math.random` for a brightness.
* **Device poses** (`hollow/poses.js`, import-free; `hollow/poses_all.js` is poses.js with every registered pose
  module - none is listed yet - and is what the browser and the Node tests import): the snapshot's `hold`
  (docs/hollow.md, "hold.k kinds and poses") poses the body - lying in a berth, upright in a frame, a cocoon, an organ
  alcove or the Maw, seated at a loom or reclined in the memory chair, curled in a cradle, seated upright on the echo's
  low bench, walking the wheel (`sp`), floating in a beam or slung behind a Reaper - and the mode (`hold.m`: 32 in
  `MODES`, each giving every field) drives the head, the eyes and the struggle. `holdPose(m, p, s, hold, dt, out)`
  writes into `out` (or an object kept on the model) and makes nothing per call; a pose that throws or gives a
  non-finite angle is drawn standing - nothing it wrote kept, its turn off while it stays broken. A hold kind it does
  not know goes to the pose registry: `registerPose(name, {pose, head, recline, lying, curl, speed, group, breath, shut,
  checks})` (a lower-case name no built-in kind has; `HOLD_KINDS` is the built-in kinds, then each registered one;
  `curl` lets the pose turn her on her side, `shut` keeps her face from ever being held open, as the echo's). The
  helpers a pose module builds with: `gaze`, `face`, `stand`, `seat` and `seatLow` (from `SEATS`, the same table as
  biomech.js's `SEAT_DEFS`: the transit car's seat 0.11 m, knees up), `arms`, `restArms`, `breathe`, `floorSit`,
  `lieBack`, `recline`, `walkLegs`, `flinch`, `kickEnv`. `holdGroup` turns the whole figure (the cradle on its side, the
  sling, a reclining seat about the seated hips - a device's `rc` wins, at most 0.65 rad) and puts it back to exact
  zeros when the hold ends; `holdLying` says which holds lie (the berth, the cradle, a registered pose that declares
  it); `holdSpeed` / `holdSpeedTo` give a walking hold's pace (the wheel, a registered walker). Kicks (`KICKS`: start,
  jolt, launch, dock, stutter, sig, scream, tug, bell, beat) are short reactions the hub adds to a held woman's hold for
  3 s (`kick`, its age `ka`); the arc's `jolt` is a flinch at the sound and the light, never a sag. Every `!s.disp`
  guard in person.js respects a hold; a held body is picked lying (entities.js) only when `holdLying` says so (game.js
  `_nearestLooked` keeps its own berth-or-cradle test). Gear: `setCrown`, `setMark`, `setClamp`, `setCloak`, and the
  points tether.js hangs its ropes from (`crownPoint`, `collarPoint`, `gripPoint`).
* **Stand-ins and the crowd** (`hollow/standins.js`): every occupied slot of a device is drawn by exactly one figure. A
  live woman within her kind's crowd radius (`lod.crowd`, 28 m unless the kind says otherwise, 4 m of hysteresis) is her
  own model; beyond it - and until her model has been built and drawn once - a crowd figure posed by the same hold from
  her model's clock and stride (within 2 cm of the model), crowned only while her snapshot has a crown, her speech
  bubble and name tag still placed every frame. The crowd takes her only where it draws her (a device it draws: never
  slung behind an alien or lifted in a beam, never at a device the manager hides - her model draws her there, at any
  distance), and draws her in the slot her snapshot names even before the tile lists her. A woman the device's tile
  holds but no snapshot carries (a far captive) is a stand-in in the tile's look, on the kind's seat, in a mood from the
  kind's `standin` table (on, off, night, a mix) chosen again every 40-90 s, staggered by her seed; a carried kind's
  stand-ins ride its slot frames. A hidden or unbuilt device draws no stand-ins. A figure's face follows her state,
  never her seed: eyes closed when her lids are low, afraid only in the modes of fear, uneasy in the hard ones - never
  the open-mouthed face for the echo (nor a registered pose that says `shut`). All the figures are one `InstancedMesh`
  of 16 boxes and a crown box each (256 figures, one draw, bmat.js's crowd program), posed every frame within 16 m,
  every second frame to 36 m, every fourth beyond; nothing is made per frame once warm. Looks: the tile's `lk[s]`,
  `a:SKIN:HAIR:HL:TOP:SL:BOT:BK:SHOE:H:B:SEED` (hex colours; hair length 0-3, sleeves 0-2, the bottom 0 trousers, 1 to
  the knee, 2 long; height 140-200 cm, build -3..3, a seed), read by `parseLook` (anything malformed, or nothing at
  all - the chunk's tile does not carry `lk` yet, docs/hollow.md "Device tiles" -: a default woman seeded by her slot)
  and made from an appearance by `lookOfApp` (the server's derivation, the same string). The garment rule: torso, waist
  and hips are always drawn in garment colours, and a garment is drawn in one colour wherever it is - at least 96 apart
  from her skin (a skin-toned garment is drawn darker or lighter, away from it) on the sleeves and both parts of the
  legs too, so it never reads as bare limbs under a band of cloth. Seats: the tile's `g.sc`, else the kind's `seats`
  turned by its facing, else the 14 v1 kinds' own (where the server seats them: its `body_at`; the dynamo's walkers on
  the blueprint's walker cells). The crowd is driven by the device manager's hook (`devices.standins`: `device(D, dev,
  f)` after a device's frame, `hide(D, dev)`, `flush(D)`), or by its own update over the manager's records where a
  manager has none; its frame makes nothing once warm. A figure's body accessor (`figureAt(devKey, s)`: `point(joint,
  [x, y, z], out)`, `quat(joint, out)`) is the same as a live model's points.
* **The hub's people calls** (`hollow/index.js`): `kindDef(kind)` (the kind's entry, from devices.js),
  `crowdDraws(hold)` (whether the crowd would draw her: a device it draws), `crowdRadius(hold)`, `holdExtras(hold)` (a
  device's per-slot extras `dev.hx[s]`, merged into her hold by entities.js; the snapshot's own fields win),
  `carriedFrame(hold, pos, rot)` (a `carried` kind's moving slot frame from its `slotFrame`: she rides it, her name tag
  with her; the snapshot's place when the device is not built), `crownOf(hold)` (the kind's `crown` socket for
  tether.js; the loom and the wheel have v1 defaults), `serviceTarget(tend, e, out)` (where and how an alien works at a
  device), `kick(id, name)` and `kickAt(pos, slot, name)` (the effects kick: the arc's jolt, a startle, a strike's
  stutter, a scream, a shock's beat, a capsule's launch as it leaves and its dock as it arrives - the trip's `dur`
  later, 4..25 s, a reroute moving it - the peal's bell), and each tile's `lk`/`g` kept from chunk payloads and device
  states (`tileLooks`, `tileGeom`) for a manager that does not keep them on its records.
* **Devices** (`hollow/devices.js` `DeviceVisuals`, the renderer manager v2): every device kind from its anchor's `hdev`
  tile (a newer `v` wins; `hdev_state` is written back into the chunk's tile). Each kind is one entry of a table - tier
  (hero, standard, row, fixture), LOD radii, budget, seats, pose, stand-in modes, demo state and views, beacons, pick
  boxes, sound `{r, fn, landmark}`, `reads`, `onFx`, `lamp`, `slotFrame`, and the optional `origin`, `atOf`, `variant`,
  `sig`, `hx` - read by others through `kindMeta(kind)` (a copy) and `kindDef(kind)` (the live entry). The tile's static
  `g` places it when the tile carries one (else the anchor and the kind's own seats do): `sc` gives every slot's body
  frame, `ax` the model's origin - the model is drawn at anchor + `ax` less the kind's `origin` (the point of its model
  that `ax` names: 0 for a kind drawn about its origin; the v1 dynamo, drawn about its axle cell, names its walkers'
  centroid [0, -3, 0]); `atOf(dev, out)` may take the device's middle (world) from `g`, `variant(dev)` a geometry
  variant (its static body, warm-up and batch are per kind:variant; a new `g` that changes it rebuilds the device).
* **A frame of the devices**: one record of one shape per device (what a frame reads of its kind, its visuals and its
  generic state is kept on it). Every frame: the hub signals (`sig.breath`, `sig.beat` from the nearest kind with
  `sig(D, dev, out)`, moved at most 0.05 a frame; `sig.shock` from `hollow_heart`); distance and tier with 2 m of
  hysteresis (L0 near, L1 the far model at 0.45 quality, its frame every third frame, L2 beacons only, L3 nothing; freed
  3 s beyond `free` or 20 s hidden by a deck culler); builds nearest first within 6 a frame and 3 ms (a kind not merged
  yet only as a frame's first build; one kind merged ahead of need on a fast frame, but after a cold build's merge only
  when that took under half the 3 ms); cross-device batches (one `InstancedMesh` per material per part per deck once two
  devices share it; a lone device draws itself); the impostor beacons (one `Points`, 1024 at most, listed every 0.25 s,
  coming up over 18 m inside `any`); the six nearest lamps; the nearest three sounds and two landmarks (a kind sounds
  through its own entry or the one `sound.fn` names); `onFx` to the kind nearest the effect's place; `hx(D, dev, v, s,
  out)` after the frame for every seat (`out = dev.hx[s]`, which `holdExtras` hands on); the Looks (`lk_*`); and the
  fallback LOD step (hero radii down to 60 % while frames take over 22 ms). A device's light is read from its chunks'
  light arrays by keys kept on it; low power dims it and lets it falter (display_pose.js `flickerAt`); the belts' treads
  and the gullets are drawn beside the devices; and the F6 cutaway cuts them (a device goes whole only when its lowest
  part is above the cut). Nothing is made in a frame (tests/test_hollow_factory_client.py: a counting three, typed-array
  counters and the heap). Two doors wait for their callers: `pickDevice(ray, max)` (the anchor of the nearest built
  device whose pick boxes the ray meets: a big or hanging device still opens only from its anchor block) and `decks` (a
  deck culler's `{update, visible, deckOf, wellOf, deckSeen}`).
* **The kinds' modules**: the fourteen kinds stand in devices.js; the 33 new ones come in through
  `hollow/kinds_fold.js`, `kinds_works.js`, `kinds_engine.js` and `kinds_every.js` (by deck, a `kind_<key>.js` a kind,
  through `collect`; all four empty today; a v1 kind is never replaced) with `hollow/kinds_common.js` (`TIERS`,
  `TIER_LOD`, `TIER_BUDGET`, `stubKind(key, meta)`, the seat helpers, the frame helpers `glowStep` / `glowTo` and
  `pulseStep`). They are built from `hollow/biomech.js` (the geometry kit: the plain shapes `xf`, `box`, `cyl`, `sph`,
  `torus`, `lathe`, `tube`, `merge`, ... in metres, uv in metres; the part library below; `num`, `c01`, `toward`,
  `setHex`, `rawCol`, `hexCol`, `seeded`, `hashKey`), `hollow/bmat.js` (every device shader; `makeUniforms`,
  `makeMaterials`, `shaderMaterial`; `APPLY`, which writes a mesh's per-device values before it is drawn;
  `deviceTextures`, the memory panes and the dais's glyphs) and `hollow/anchors.js` (import-free constants: `TAU`,
  `HIVE_GLOW`, `DIRS`, `GEM`, `GEODE`, `PANES` and each kind's anchors and profiles - `GLAND_C`, `HALO_C`, `LOOM_BASES`,
  `PIPES`, `WHEEL_R`, `COCOON`, `CHRYS`, `BELL`, `ARCH`, `VINE` - which tether.js, the panel and the Node tests may
  import raw).
* **The part library** (`hollow/biomech.js`; docs/factory-design/design/client_arch.md 1): the vocabulary the new kinds'
  models are to be made of (the fourteen of today use the plain shapes): pure generators in metres in the kind's own
  frame (origin the anchor cell's floor centre, `-z` its facing), uv in metres (u round a part, v along it - the way the
  bio layers are painted), and the attributes the animated shaders read - `aT` (along the part, 0..1 or metres), `aW`
  (how far a vertex moves: 1 free, 0 at a seam or root), `aR` (across a tube's section), `aK` (a rib's, vertebra's,
  plate's or strand's index). Under them `sweep` (rotation-minimising frames, profiles `FLAT`/`RIBBED`, twist, knots,
  caps, closed rings) and `tubeGrid` (a tube whose radius changes round its section as well as along it, normals from
  the surface itself: crests, flutes, condyles, pinches, keels).

  Bone that reads as bone: `vertebra` (rims, a long bladed spinous process, tubercled transverse processes, articular
  processes with `artic`), `vertebralArch`, `spineColumn` (vertebrae, cartilage discs, a ligament binding the spinous
  processes: pillars, masts, a piston's rod), `ribBand` (a broad, flat, keeled, twisting rib with a knobbed head; its
  rings follow its shape - at most 24 a rib, packed toward the head near, a four-sided section far), `ribCage` built of
  them (`vert` passes options to its spine's vertebrae; `axis: 'z'` lays it open-side-up as a trough), `ribArch`
  (`style: 'band'`: band ribs on rooted feet), `longBone` (a bowed shaft of rounded-triangle section with a turning
  crest, condyles at both heads), `spar` (a plain bone). The first, plainer shapes are still made exactly by `style:
  'v1'` (`vertebra`, `vertebralArch`, `ribArch`, `seatGeo`) and `ribCage({style: 'tube'})`.

  Conduits that breathe: `conduit` (cartilage rings, the soft wall swelling in segments between vertebral collars and
  pinched under them, flutes near, ends flared where it grows into what it meets; `{sheath, collars}`, `aT` in metres,
  `aW` for BREATHE/PERI; uneven by seed: `jitter` 0.35, 0 regular) with `collarAt`, `ribTube`, `cable` (strands with
  gaps a core shows through, an optional sheath), `cableBundle` (cords bound by tendons and clamped in bone). Junctions
  that grow one part into the next: `rootFlare` (a fillet widening into buttress roots on the surface), `tendonWrap`,
  `boneClamp` (band, lugs, pin, an optional strut), `boneKnot`, `knuckles` (seeded bony tubercles grown out of an edge,
  a crest or a rim, each its own size and spacing - `jitter` 0.45, some fused, `fuse` 0.22 - give each strip its own
  `seed`).

  Machines: `spinePiston` (a cylinder of overlapping chitin bands held by bone clamps and gripped by ribs from a back
  spine, a rod of vertebrae, a gasket of scales, a ribbed feed hose grown from its foot - `{body, sleeve, rod, gasket,
  feed}`), `ribBellows` (pleats quilted by sinew straps, a rib in each valley from a back spine, knuckled chitin
  plates - `{pleats, ribs, caps, straps}`), and the plain `piston` and `bellowsGeo`. Vessels: `flask` (lobed, leaning
  glass blown long into a tapering neck, standing in a rooted bone socket, knuckled claws closing on a bone ferrule
  round the neck, a short banded chitin sleeve clasped by a ring of scales, one ribbed feed tube curling down along the
  body into the socket's roots - `drop` makes it fall away instead; `dims.top` where a hanging flask hangs from; the
  fluid's `aT` its height fraction), `vessel` (a plain bottle), `ringTube`, `lamp`. Skins and walls: `sac` (lobes,
  pinches, a squareness, seeded veins), `gland`, `webbing` (membrane stretched between two paths, scalloped between
  ties), `carapace` (overlapping chitin bands with lips and a keel), `plates`, `plateX` (a bevelled, seamed chitin panel
  studded with knuckles), `iris` (`style: 'scale'`: domed keeled scales in a knuckled ring); and `tendril`,
  `tendrilBundle`, `glyphBand`, `filaments`, `coral`, `horn`.

  Where she sits: `capsule` (the Throatways' transit car: a round, opaque, ribbed chitin carrier with two sealing rings
  and sled runners, a hatch that slides round the hull over the roof - `hatch.rotation.z` 0 to `dims.slide` about
  `dims.axis` - and a low padded seat where she sits upright with her knees up; sized from person.js's own figures so
  every captive of 1.50-1.85 m keeps 3 cm from the hull; `dims` gives the seat frame, the floor, the opening and
  `passR`, the farthest any part reaches from the axis) and `seatGeo` (the seats with their surface where the pose puts
  her - `SEAT_DEFS`; the couch's hinged back as `back`, bone, and `backPad`, cushion, on one hinge; no membrane is ever
  a seat).

  Hero detail (processes, spines, studs, roots, flutes, knuckles, straps' plates) is built only at the near quality
  (`q` >= 0.7); the far quality (0.45) keeps the silhouette. The factory's own forms fail soft (the plain shapes do
  not): a path of no length, one point or junk points becomes a 1 mm stub, sizes that are not positive numbers take
  their defaults. For the factory's look a kind takes `longBone` for `spar`, `flask` for `vessel`, `spinePiston` for
  `piston`, `ribBellows` for `bellowsGeo`, `conduit` for `ribTube`, `cableBundle` for `cable`, `carapace` / `plateX` for
  `plates`, `ribArch({style: 'band'})` and `iris({style: 'scale'})`. Helpers: `mergeX` (keeps the attributes), `frames`,
  `frameAt`, `pathLength`, `latheX`, paths (`pathArc`, `pathHelix`, `pathCatenary`, `ringPoints`, `around`), ready-made
  assemblies (`armChain`, `seatRow`). Moving pieces without allocation: `flexTubes(n, seg, radial)` and `ribbonStrips(n,
  seg)` own their buffers and rewrite them in place (`set`, `hide`, `commit`; the hub wraps each in one mesh a device),
  `spanMatrix` lays a unit part between two points, `ik2` bends a two-bone limb toward a target.

  The parts' vertex counts at full quality (`q` 1) and at the far quality (`q` 0.45), for the kinds' budgets
  (tests/test_hollow_biomech.py prints them and fails on a drift of more than 25 %):

  | part | full / far | part | full / far | part | full / far |
  |---|---|---|---|---|---|
  | `sweep` (5 pts, capped) | 386 / 94 | `tubeGrid` (sample) | 434 / 117 | `ribTube` | 712 / 180 |
  | `vertebra` | 288 / 129 | `vertebra` `'v1'` | 301 / 136 | `spar` | 152 / 56 |
  | `vertebralArch` (2.4 m) | 4608 / 2064 | `vertebralArch` `'v1'` | 4816 / 2176 | `longBone` | 220 / 105 |
  | `ribCage` | 5442 / 2220 | `ribCage` `'tube'` | 5526 / 2336 | `ribBand` | 182 / 47 |
  | `ribArch` | 5469 / 2032 | `ribArch` `'band'` | 6789 / 1712 | `ribArch` `'v1'` | 5599 / 2102 |
  | `spineColumn` discs / ligament (2.4 m) | 975 / 450, 164 / 58 | `rootFlare` | 640 / 50 | `tendonWrap` | 275 / 135 |
  | `boneClamp` | 479 / 212 | `boneKnot` | 150 / 42 | `knuckles` (3.3 m) | 3462 / 1500 |
  | `conduit` sheath / collars (3.3 m) | 2200 / 469, 1792 / 308 | `cable` (2.2 m) / sheath | 2864 / 984, 198 / 54 | `cableBundle` strands / binds / clamps (3.3 m) | 1690 / 470, 1398 / 726, 518 / 214 |
  | `piston` body / rod / gasket | 471 / 160, 57 / 32, 119 / 36 | `spinePiston` body / sleeve / rod | 1165 / 337, 2610 / 1310, 925 / 240 | `spinePiston` gasket / feed | 504 / 306, 484 / 105 |
  | `bellowsGeo` | 759 / 286 | `ribBellows` pleats / ribs | 2337 / 551, 3072 / 1596 | `ribBellows` caps / straps | 1572 / 144, 1095 / 605 |
  | `vessel` glass / fluid / cap | 147 / 70, 189 / 90, 85 / 40 | `flask` glass / fluid / cap | 693 / 150, 611 / 142, 668 / 278 | `flask` claws / tubes | 1796 / 292, 222 / 100 |
  | `ringTube` | 539 / 138 | `lamp` bulb / core / cage | 133 / 63, 117 / 42, 476 / 264 | `glyphBand` | 130 / 60 |
  | `sac` | 315 / 70 | `sac` veins (6) | 387 / 188 | `gland` bulb / duct | 391 / 88, 175 / 52 |
  | `webbing` | 119 / 32 | `carapace` (10 bands) | 1200 / 360 | `plates` (36) | 2016 / 1224 |
  | `plateX` | 200 / 72 | `iris` blade / ring | 54 / 30, 637 / 184 | `iris` `'scale'` blade / ring | 218 / 80, 2436 / 180 |
  | `tendril` | 68 / 30 | `tendrilBundle` (3) | 354 / 134 | `filaments` (2) | 76 / 40 |
  | `coral` | 1952 / 1144 | `horn` | 345 / 77 | `armChain` segment | 152 / 56 |
  | `capsule` shell / hatch / pad / frame | 1092 / 296, 350 / 116, 374 / 96, 1809 / 654 | `seatGeo` capsule frame | 576 / 214 | `seatRow` stool x4 | 3064 / 1288 |
  | `seatGeo` chair frame / pad | 2008 / 778, 374 / 96 | `seatGeo` throne frame | 9072 / 5194 | `seatGeo` seatN frame | 5248 / 2842 |
  | `seatGeo` couch frame / back / backPad | 1472 / 576, 568 / 202, 187 / 48 | `seatGeo` deep frame | 2140 / 808 | `seatGeo` stool / bench frame | 766 / 322, 1236 / 468 |
  | `seatGeo` bed (board) frame | 1072 / 382 | `seatGeo` trough frame | 7032 / 3083 | | |

  A flask is a hero part (about 4k vertices near): a rack of them asks `q` 0.45 or `tubes: 0`; a conduit costs about 670
  vertices a metre near and 140 far. At the full quality most kinds' named parts together are over their near budget (six
  thrones are 75k triangles against a hero kind's 30k), so a kind builds them at a lower `q`.

* **Materials v2** (`hollow/bmat.js`; client_arch.md 2): every lit material (chitin, bone, flesh, metal, sinew, throat,
  resin, cartilage `cart`) samples one texture array (`textures.js` `bioLayers()`: 21 layers of 32 x 32 - the devices'
  own chitin (black lacquer in fine ribs, every fourth a deep seam), bone (ivory lamellae along the part, pores, tobacco
  staining in its pits), flesh (the wall's lobes and veins), resin, vein and conduit, membrane veins, sinew, cartilage
  (pearly), scales, coral, the glyph script as distance fields, the stand-ins' four faces, a noise, and `bio_env`, a
  latitude-longitude picture of a hall painted from the hive's palette for glossy surfaces to mirror); each lit detail
  layer carries its height in alpha. The lit shader: a relief and crevices from that height, light wrapping round soft
  tissue, the hall mirrored by what is glossy (Schlick's fresnel, one whole mip level a material from its base
  roughness, its strength following the pixel's roughness, the sky's gradient outdoors; F0, roughness, crease depth and
  translucency per material in `SURF`), a crisp bright core in each highlight (fading where the pixel spans more of it
  than it can draw, and on rough surfaces), the relief fading where the painting's texels are under two pixels; bone
  matte and porous - ivory to tobacco by its cavities, age blotches and grime runs, polished only on its worn ridges -,
  chitin's oily thin film, flesh glossy on its lobes, cartilage pearly with lamplight through it, the hive's veins in
  world space running on from part to part, undersides less lit, and contact darkness within half a metre of a device's
  floor (off until `dv.uFloorY` names the floor's world height; nothing sets it yet).
* **The materials' shared uniforms**: `uTone` (0.4 - the factory's grade toward a cold, dark, nearly monochrome steel,
  bone graded half; glows, veins, glyphs, a device's glow on its seams and a fluid's own light are never graded, so the
  status colours stay whole; 0 is the full colour) and `uSheen` (1; 0 is the cheap level: no reflection read, no
  curvature, veins, bone age or pores). Both change every lit surface at once, so whoever moves them does it only
  through `stepTone(U, want)` / `stepSheen(U, want)`: at most `SURF_STEP` (0.05) a frame, junk counting as the default
  (nothing moves them yet: they stand at their defaults). Glass mirrors the hall and shows its thickness along the
  silhouette, with an opt-in etched scale (`dv.uEtch`); membranes glow with lamplight from behind, their veins dark on
  it. The six nearest Vigils' lamps (`uLamps`/`uLampC`; `stepLamp`: a lamp is a watched glow, moved at most 0.2 a frame,
  a slot fading out before it moves; junk from a tile counts as dark) light every surface with their glints.
* **The device programs**: `VERT2` takes defines - `BREATHE` (a membrane's breath or a wave along `aT`: `uPh`, `uAmp`,
  `uK`), `PERI` (a bulge travelling along a tube: `uBT`, `uBT2`, `uBA`, `uBW`), `SWAY` (`uSw`), `SKIN` (`uBones[24]` by
  `aK`), `BATCH` (instance columns `iA`, `iC`), `GROW` (only `aT < uGrow` drawn) - and `S.m.mv(name, 'BREATHE')` makes a
  material's variant once (a new program, never a new material a device). Beside the lit one: `fluid` (a level and
  meniscus, two bands parting as `uSep` rises, a swirl, flow and bubbles; the `FLUIDS` palette), `vein` (beads and a
  travelling front along a core in metres - the front's strength is `uInner`, a watched name; a conduit's core takes its
  type's colour and beads from `CONDUITS` by `aK` with `uTyped`; the light rule clamped in the shader: beads and the
  front at most 0.4 m wide, the front's strength at most 1, beads passing a point at most twice a second), `glyph` (the
  Hollow's script round a `glyphBand` - a device's word through `setWord(dv, tokens)`, else a seeded run - or on
  instanced plaques, a token in each instance colour's red), `crowd` (the stand-ins); `glow` also draws soft discs (a
  hot core in a wide skirt), coronas, filaments and haze puffs (`glowSoft`, `corona`, `filament`, `haze`). Glass,
  membrane and resin draw both passes with one program each (`uSide`). `PROGRAM_FORMS` lists every program the device
  materials make - 31, the budget is 32 - and `warmScene(S.m)` holds one tiny object of each, for
  `renderer.compileAsync` at the hub's start. A conduit's sheath that should show its glowing core is a membrane
  (`membB`/`membF` with the cartilage tint), not the opaque `cart`.
* **The device panel** (`hollow/devpanel.js`, `hollow/widgets.js`; docs/hollow.md, "The device panel"): docked on the
  right (`#hdev-panel`; panel v2 `#hdev-panel.hv2`) from the server's spec, `free` asking for a second click:
  `devicePanel(game, m)` - a v2 spec through `DevicePanel` (built once per `sig`, updated in place; `refresh`, `onLive`,
  `onResult`, `onFound`, `onPresets`, `onState`, `tick`, `dispose`, `widgets`), a v1 spec (what the server sends today)
  through its own layout - and `widgets.js` the 30 widget types (`makeWidget(spec, ctx)` -> `{el, set, busy, tick,
  dispose}`; its stylesheet `hdev-panel-style-v2`); `freePanel(game, win, m)` wires a held woman's menu (`free_panel`).
* **The glyph script** (`hollow/anchors.js` `GLYPHS`, `glyphOf`, `glyphZones`): the strokes of the Hollow's 216
  composite glyphs and its numerals, import-free - the panel's glyph lines and lock clues draw with them (the same table
  as `panel_math.js`'s, held equal by the panel client suite).
* **Ships, ropes, effects** (`hollow/ufo.js`, `hollow/tether.js`, `hollow/fx.js`; `chain.js` generalised with options -
  `look: 'links'|'segments'|'tube'`, solids, a waypoint, a pull - and bit-for-bit the old collar chain without them):
  the harrow-ship (legs, ramp, beam cone and motes, haze far off, three hums at most) - kept in view in the F6 cutaway;
  tow tethers (ribbed sinew, a sling's pale field), feed tubes with blood pulsing at the frame's flow, crown cables (to the
  socket a kind declares in `crown`, following her crown along a rail or a keel; the loom and the wheel by default), the
  Memory Loom's contact filaments resting on her hair - a woman's ropes hidden while the crowd draws her far off; every
  `hollow_*` effect, with sounds in audio.js.
* **The panel's shared maths** (`hollow/panel_math.js`, no imports): the twin of `sentient/hollow/panel_math.py`, bit for
  bit (docs/hollow.md, "The device panel"): the bands and load words the vitals block and the toll gauge show, every
  kind's `load` and `proj` (the previews while a dial is dragged), the one-way dial rule that limits a dial's slider
  (`dialRange`, `dialTake`), the glyph locks and the timing ring's glow (`timingGlow`), the glyph script and strokes
  (`GLYPHS`), `cleanCos` and `presetName`; `FUNCS` holds the functions a widget's `pm:<fn>(...)` source may name, by
  their snake_case names. Only + - * / and comparisons on floats (no Math.pow, sin, exp or log on a value), so the two
  languages never differ in the last bit.
* **Checks**: `tests/test_hollow_people.py`, `tests/test_hollow_standins.py`, `tests/test_hollow_devices.py`,
  `tests/test_hollow_factory_client.py`, `tests/test_hollow_ufo_client.py`, `tests/test_hollow_panel_math.py`,
  `tests/test_hollow_panel_client.py`, `tests/test_hollow_biomech.py` (Node, some with shader compiles in headless
  Chromium where it is there) and `tests/test_hollow_shaders.py` (every device program compiled and drawn in Chromium);
  galleries `tools/hollow_people_gallery.mjs`, `tools/hollow_devices_gallery.mjs`, `tools/hollow_ufo_gallery.mjs`,
  `tools/hollow_ui_shots.mjs` (mock data) and `tools/hollow_tour.mjs` (a live hive in the real game).

## Placing and breaking blocks (`player.js`, `physics.js`)

* **Jumping** is integrated exactly under gravity (`moveEntity` moves by the mean of the velocities over each step), so
  a jump (8.1 up, `GRAV` 26) rises 1.26 blocks at any frame rate. The plain Euler step it replaced reached 1.02 blocks
  at 10 fps, 1.13 at 30 and 1.20 at 60 - too low to land on a block placed under you.
* **Placing**: a use press with a block in hand asks for the cell against the face looked at (`_requestPlace`). If your
  own box is still in that cell (the server's test: solid blocks other than carpet, layer, torch, sign, painting,
  banner, door) the request waits up to `PLACE_WAIT` (0.5 s) and goes out the moment you are clear of it
  (`_flushPlace`) - so looking down and jumping puts the block under your feet. Holding the button places again
  every `PLACE_REPEAT` (0.22 s), only for blocks (never re-opening a door or eating again). Each request is sent right
  after an `input` message with your position and carries `pos` itself: the server tests the block against your body
  where it is now (`Session._place_pos`, `body_in_cell`: the 0.3 half-width box, 1.8 tall, 1.5 crouched, 0.01 slack
  for rounding), not where you were up to 50 ms ago.
* **Prediction**: a broken block is drawn as air at once, and a plain cube you place is drawn at once
  (`_predictPlace`; blocks that turn to face you, carry contents or are logs wait for the server). The server answers
  every refused dig or place with what really is in that cell (`Session.resync_cells`, a `blocks` message to that
  client only), so a prediction never outlives the server's no.

## Things on the ground (`entities.js`)

Dropped items are entities in the `ents` snapshots (with `v`, their velocity in blocks/s, while they fly or slide;
on the server `ItemEntity.step` falls them under gravity 22 and sets them down on the top of what they hit, a slab's or
a step's included, in the tick they hit it): one missing from a snapshot leaves the map and the scene
(`Entities.forget`: out of the map and the group first, the model freed afterwards and guarded - a model that fails to
free can't keep it drawn, nor stop the next ones going), and a `pickup` message takes it away at once. Items are not
picked by the crosshair (`Entities.pick` skips them): they are walked over, never clicked, and must not stand between
you and the block you are aiming at. With no room in the pack an item stays where it is and the server says the pack
is full (at most every 30 s); part of a stack that fits is taken and the inventory is sent.

A thrown or dropped thing moves smoothly (`Entities._itemAt`): between snapshots along a monotone cubic curve per axis
through them (Fritsch-Carlson slopes: the curve never rises while the snapshots fall and never steps back while they
go forward; at the top of a throw the slope is zero; where it lands it comes in at its falling speed and leaves at
rest); past the newest snapshot it flies on with the snapshot's `v` (the server's drag, gravity 22 taken off before each
50 ms step) down to the ground (the tops of the blocks it would land on: `sentient/sim/entities.py _solid`, `_top`) for
at most 0.3 s; a thing at rest (no `v`) stays put. (Straight 10 Hz steps, a height held
while extrapolating and a snap back at the next snapshot made items shudder down.) An item is not shown before the
render clock reaches its first snapshot: something thrown by someone else used to hang where it left their hand for
the length of the jitter buffer, then fall.

Q (or Shift+Q) does not wait for the server: `player.js` calls `Entities.predictDrop`, and the item leaves the hand at
once, flying the way the server will throw it (`session.py _throw`: from the hand, 4.5 m/s forward and 2.5 up) in the
server's own 50 ms steps (`ItemSim`, a copy of `ItemEntity.step` and `_landing`: down on the top of what it hits, a
slab's too), drawn
between its last two steps. When the server's item turns up in a snapshot (the same kind, first seen within 2.5 m of
where the throw started, within 20 snapshots of the key) it takes over the prediction's place: it is drawn on the predicted flight until
both have come to rest - the server's on the delayed render clock - then slides over to the server's place in 0.2 s
(the server's is the truth: pickup, NPCs seeing it). A prediction nobody claims (nothing was dropped after all) goes
after 15 snapshots (1.5 s of server time; 8 s if none come). The wait is counted in snapshots, not seconds: a browser
stalled for a second or two receives nothing meanwhile, and on the clock alone it gave the drop up just before the server's
item came in, which was then thrown a second time from the hand. (Before, the item appeared 0.3-0.6 s after the key - the jitter buffer plus the round trip - hanging at
the hand before it fell.)

**A slow browser does not fall behind.** One that is busy drawing takes a message or two out of its socket for every picture, however small they are; at twenty ticks a second they
would pile up there, and what it shows be a minute old after a while. So `Link` says on opening that it takes lists (`{"t": "hi", "bundle": 1}`); the server puts whatever is waiting
into one message, a JSON list, and sends no more than four that have not been acknowledged (`{"t": "ack"}`, `net/websocket.py`). And where pictures take longer than the screen's
own beat, `Game._next` leaves a breath of two milliseconds between one and the next, in which everything that has come is read. (`tests/test_link.py`; a client that says nothing
gets every message by itself, as before.)

Messages the browser cannot parse are logged (`Link`, at most every 10 s) - the server never sends a bare NaN or
Infinity (`net/websocket.py dumps` writes them as null): a lost `ents` snapshot would leave every person, animal and
item on screen where it was.

## Signs and their lettering (`signs.js`, `signtext.js`, `signedit.js`)

A sign is a block of shape `sign` (`sign`, `menu_board`) with a tile `{type: 'sign', text}`. Its meta: bits 0-1 the way
the lettering faces (N E S W), bit 2 (4) standing on a post, bit 3 (8) hanging from the block above, neither: on the wall
behind it (`shapes.js` `signParts`: the board is always 16 x 10 sixteenths; a wall sign is lettered on its front, the
others on both sides). Generated shops, halls and cafés carry their name or menu; the town's builders word a finished
building's sign ("Name / Since 2031", then the owner's own line from the language model); the player writes their own.

The text reaches the browser in the chunk payload (`chunk.client_tile`: `text`, `cu` - the people of the plot's town,
from `World.plot_culture` - and `glyphs` for the lost age's legends) and with every `blocks` edit; a tile that changes on
its own (`World.update_tile`: words written or worded later) bumps the chunk's version (so no cached payload holds the
old words) and goes out as a `blocks` edit of the same block (`Session._on_tile`). `world.js` keeps it in `c.tiles`.

`SignBoards` (signs.js, `world.signs`) gives every sign with text within `TEXT_CHUNKS` (5) chunks of the camera a layer
of one `DataArrayTexture` (256 x 160, one byte per texel: the ink's coverage; it starts at 32 layers and doubles as
needed, up to 1024) when its chunk is sent to be meshed (`forChunk`), and draws the lettering into it a few signs per frame
(`update`, about 3 ms at most) with a 2D canvas, uploading that layer alone (`addLayerUpdate`). The mesher draws the
sign's board, post or cords and puts the layer and the style on the faces that carry lettering (flag 11: layer in the
tint's red and green, the corner's place in the lettering and the style in its blue) and the style on the rest (flag 12).
The chunk shader lays the ink over the board's own texture before the light (`uSignTex`, `uSignInk`, `uSignBoard`), so
the lettering is lit exactly like the board - dark at night unless a lamp is near - never z-fights and costs no draw call;
glowing styles add their own light (and a halo drawn into the layer) after it, gilt glints in the sun. Up close the
coverage is sharpened about its edge (crisp at any magnification, no mipmaps needed); far off it is box-filtered and
fades to an even tone. New words for a sign that has a layer are drawn again in place. A chunk unloading hands its layers
back at once; one the camera leaves behind is meshed again without them and they cool for 120 frames before reuse.

Styles (`signtext.js` `STYLES`, by `cu`): dark ink on oak (Hearthfolk and anything else), brass on sooty wood (Ironclad),
indigo on sun-bleached wood (Sunvale), letters cut into weathered wood (Frostholm) or into stone-grey wood (Stonewright),
green ink (Verdant), gold leaf on oxblood lacquer (Aurelian), a backlit white panel (Neo-Meridian), rust-red scrawl
(Ashen), neon in pink, cyan, amber or green on black lacquer (the Neon Prefectures, by position), gold on jade (the Elder
Remnant), chalk on a framed slate (any `menu_board`), and the lost age's runes under the site's name cut in limestone
(`glyphs`). `layoutSign` sets the first line (the name) bigger than the rest, word-wraps to the board, picks the largest
size that fits and ends what cannot fit with an ellipsis.

Placing a sign: on a wall it hangs there, on top of a block it stands on a post, under one it hangs from it - both of
the last turned to face you. A blank sign you put up opens the sign editor (`signedit.js`, `{t: 'sign_edit'}`) with the
sign drawn live as you type (`drawSignPreview`); Done sends `{t: 'sign_write', x, y, z, text}` (at most 8 lines of 40
letters, 4 on a sign in the editor). Using your own sign (or a blank one, or any in creative mode) opens it again;
anyone else's is read (`{t: 'read'}`).

To add a style: append to `STYLES` (16 at most: the shader's uniform arrays), map a culture to it in `CULTURE`, and check
it with the probe in testing.md.

## Labels and subtitles

Nothing is written under the crosshair for blocks or things on the ground; people and creatures still show
their name and what they are doing. What people say appears centre-screen with their name ("NPC World
Subtitles" in Settings > Gameplay > Display, `gameplay.subtitles`; every line goes through `UI.say`) - heard, so
also through walls.

**Name tags and speech bubbles** (`Entities._labels`, DOM elements in `#labels`, placed over the head each frame) are
for people only: animals, monsters and things on the ground carry none (look at one to read its name under the
crosshair; F7 and F10 show creature information). Name tags show within 14 m (`gameplay.show_names`; party members
in green, anyone marked hostile in red, a star for your favourite), speech bubbles within 28 m - and both only while the camera can
see the person's head. `Entities._seen` tests two lines through the blocks, to the top of the head and to the mouth
(taken from the model's head joint, so a sitting, kneeling or lying person is looked at where their head really is),
and the person is seen if either is clear. `sight.js` `lineClear` walks the cells along the line (Amanatides & Woo):

* opaque cubes and work stations hide the whole cell; so does a paper screen (a cut-out texture painted opaque), and
  so do leaves (cut-out, but drawn as a mass: a hedge or a crown of leaves hides whoever is behind it);
* glass of every kind, window frames, ice, grates and crystal (cut-out or blended cubes), water, iron bars,
  ladders, scaffolding, torches, lamps, candles, chains, signs, paintings, banners, vines, flowers, crops and potted
  plants never hide a face;
* everything else (slabs, stairs, doors, fences, walls, gates, beds, chests, tables, chairs, benches, carpets, snow,
  floodgates, cactus, lava...) hides only where its boxes are (`visualBoxes`): a half slab under the line or an open
  door beside it hides nothing, a closed door does, the window in the upper half of a glass door does not, nor the
  window of a wooden or dark door (its frame does), and a
  fence (1.5 high) hides a child's face but not a grown-up's;
* nothing loaded counts as clear, the cell the camera is in is skipped, and in the admin view nothing above the
  cutaway (which is not drawn) hides anyone.

Each person's line of sight is tested again about four times a second (each at their own moment, so the tests spread
over the frames; a 28-block line costs a few microseconds) and at once when they come back into view or the camera
jumps (respawn, a teleport, fast travel); the tag and bubble fade in and out over 150 ms so an edge going by does not
make them flicker. Name tags follow the same rule at any distance: nobody's name shows through a wall.
The person you are talking to follows the same rule: their words are in the conversation window anyway.

To add a block that looks see-through but is not (a cut-out texture painted opaque all over) put its name in
`SOLID_CUTOUT` in `sight.js`; a new small decorative shape goes in `DECOR`; a new partial shape needs nothing (its
`visualBoxes` are used). Run `tests/test_labels.py`.

## People's looks

`npc_look` / `npc_app` messages carry a person's appearance; `Entities._setApp` rebuilds the model only when it
really differs from the one already shown (a rebuild restarts their animation).

## Nothing stays stuck on screen

`UI.closeAll` closes every window on its own (one failing can't stop the rest), hides the tooltip and cancels a
drag; `UI.tick` (every frame) hides a tooltip whose element has gone and drops a drag whose own root closed - a window
OR a panel, since the F6 panel is a panel and its drags must survive a frame with no windows open; a
conversation window closes itself when its person dies, vanishes or walks off; and leaving a world shuts the
debug views down completely (`Debug.shutdown`: the F10 overlay, its labels and scan lines).

## The start menu's pages (`menu.js` `go`)

The home screen is a terminal hung at a slant among cables (`menuart.js`), its lines the buttons (Continue, New world, Load
world, Settings, Quit), another with a welcome in the middle and your favourite person on a screen at the right; a great disc of steel
stands half out of the picture behind them, the game's bloom set in it as an eye. A button opens its page **alone, centred** in the menu's stage (`#menu .menu-stage`,
a one-cell grid over the whole screen): Create a new world, Saved worlds, Settings, and the progress of a world being made
or loaded (Continue, Play, Create world). Each page is sized to the screen it is on (at most the stage, less a margin; the
New World form and the save list scroll inside it, the sketch of the land shrinks on a short screen, and below 980 px the
New World side column folds under the form), so no page runs off the edge whatever the window.

`Menu.go(mode)` plays the change in the game's own style: the buttons are swept off to the left one after another (the
one pressed flares and follows the page in), a line of light across the screen and a scatter of sparks
burst from it (`_burst`), the room darkens round the middle, the great disc rolls out of its corner, turning as it goes,
to stand larger behind the page, and the page comes up on its screen (`.menu-page.entering`). **Back** - beside Defaults above Create world on the New World page, in the
footer of Saved worlds and of Settings (its close button too), and on the progress page once its job has failed or is
gone (the server restarted), or while the server has not answered for ten seconds (it keeps waiting: a world that
comes still starts the game) - or
**Esc** sends the page away (`.leaving`) and the buttons come home in turn (`#menu.returning`); they arrive the same way
when the menu opens. Esc is left alone while a question (`dialog.js`) or the 18+ notice is up, while a key is being
bound in Settings, and while a world is being made. A second click while a page opens does nothing; every transition
carries a token, so the timers of an earlier one never touch a later page; a world deleted while Saved worlds is open
redraws the buttons and the welcome only when the page closes. Continue and Play load one world at a time (a double
click asks once). While a key is being bound in Settings, a click on a button, tab, close button or field cancels the
binding instead of becoming it. What was swept away is `inert` (nothing
hidden can be clicked or tabbed to). With "reduce motion" asked of the system the pages simply fade. Choosing a world
in Saved worlds marks it without drawing the list again (it keeps its place); deleting one redraws it where it was.

## The New World screen (`menu.js` `newForm`)

Built from the server's description of the world options (`GET /api/world_options`, `sentient/world/options.py schema()`):
sections (World, Land, Age, Settlements and sites, You), a short description under every option (and under the chosen
terrain or era), sliders that name their setting ("Mostly sea · 50%"), checkbox grids for the kinds of settlement and of
lost-age site, and an Advanced fold (`Show advanced options`) for the less common ones. On the right: a sketch of the land
for the seed and options (`GET /api/preview.png?seed=&size=&opts=`, redrawn half a second after a change; the seed field
starts with a random number so the sketch and the world agree), and what creating it will take (`SIZES`: time, memory, disk,
towns), then the page's buttons: Back and Defaults side by side, Create world under them. `POST /api/new` sends
`world: {...}` with the options. The Load list shows each world's type and size. If the server cannot describe the
options, the old short form is shown (with Back beside its Create world).

Name tags, speech bubbles and the entities themselves (`entities.js`):

* `Entities._remove` takes everything of an entity away whatever happens on the way (a model whose `dispose()`
  throws is still taken out of the scene, its tag and bubble still go), and an entity gone from a snapshot leaves the
  list before it is removed. (The walking dead, skeletons, ghouls and night stalkers are person models inside a
  creature: `CreatureModel.dispose` called `dispose()` on their heads' material array and threw. That one throw left
  every entity after it in the list for good - ghost items, frozen animals and people with their tags - and on
  leaving the world it stopped `clear()`, so their tags stayed on the screen over the menu and the next game.)
* each entity's frame runs on its own (`Entities.update` -> `_step`, `_labels`, each guarded): one that fails is
  reported once (`Entities._fail`) and shows nothing until it works again; a model that cannot be built is tried
  again only every few seconds;
* every frame ends with a sweep: a tag or bubble not placed this frame is hidden, so nothing can stay where it was
  drawn last;
* with no snapshot for 3 s (connection lost, server stopped) no tags or bubbles show;
* leaving a world (`Entities.clear`) and the server's clock going back (another world - or the same one - loaded
  under a running game) forget everything: entities, appearances and pending requests, speech (ids repeat from world
  to world: "n12" is someone in every world). There is one `#labels` layer: a new game removes any left by another;
* one game at a time: `Boot.startGame` does nothing while a game is starting or running (a double click on
  Continue started two games side by side, the hidden one drawing its tags fixed on the screen and never stopped).

## Leaving a world

"Save & quit to menu" (`Game.quitToMenu`) shows "Saving the world...", waits for the server's reply (sent once
the save is on disk) but never more than 45 s, then tears the game down step by step (`Game.stop`: each step
guarded, so one failure can't leave the game half-closed and the menu never shown) and returns to the menu.
A second click while saving does nothing.
