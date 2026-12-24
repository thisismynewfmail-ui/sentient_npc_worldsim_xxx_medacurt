# 06 Her pose, the pictures, the art direction

For `web/js/hollow/pose_<key>.js`, the look of `kind_<key>.js`, and the two galleries. Read on `factory-next` f43b66c, the stubs' merges 4bf2378 and 66dabc8 looked at after it; every number below was read (`file:line`) or run.
`F` = `/tmp/claude-0/s/700943689241/scratchpad/factory`, `DK` = `$F/runs/devkit`, `W` = your own worktree. Metres and radians; px = her skin pixels (she is 32 px tall, `C.S` metres a px, .052 at 1.67 m).
Everyone in a picture is an adult, fully and drily clothed, in a neutral pose, unhurt, never inside a sac or pod. That rule beats every line of design text, and every idea in here.

**The ten-minute path**: (1) copy `DK/demo/look/pose_demo.js`, rename, paste your case of `client_arch.md` 5.3 into it with the corrections of 1.2; (2) `check_pose.py` until it is green (seconds, no browser);
(3) build the machine round the ROOM table (2.5) and run `check_fit.py` on it (is any part inside her body, through her skirt; do hands and soles rest on something); (4) `sketch.py`: nine views of it in seconds WITHOUT a browser (5.1); look, change, again, ten times if you like; (5) one small sheet, then all sheets once, `review.md` read box by box; (6) section 7.

---------------------------------------------------------------------------------------------------------------------

## 1. The skeleton: a complete pose module (proven)

    cd $DK/demo/look && PYTHONDONTWRITEBYTECODE=1 python3 -B check_pose.py --hx '{"pu":[0,1]}'                                   # the demo itself: all ok, 5-9 s of CPU
    ... check_pose.py $W/web/js/hollow/pose_<key>.js --repo $W --name <hold.k> --hx '{"u":[0,1],"cup":[0,1]}' [--modes endure,panic] [--heights 1.5,1.67,1.92]   # yours

`pose_demo.js` (102 lines, commented; the seat of a palm-plate machine whose plates rise and fall). Its shape:

```js
import { SEATS, c01, seat, flinch, kickEnv, registerPose } from './poses.js';            // nothing else: a pose module imports ./poses.js only
export const PLATE = Object.freeze({ x: 0.27, y: 0.34, z: -0.3, rise: 0.06 });           // the plates' TOP, HER SEAT'S frame, m. The model draws them from these numbers
const HAND = new Float64Array(5);
function reach(p, o, C, side) { /* copy it whole from the demo: the closed form that lays a grip on a point, any height, any torso */ }

registerPose('demo', {
  seat: 'seatN', seatH: SEATS.seatN.h, origin: 'seat',                                   // read by the people gallery only
  pose(p, o, C) {                                                                        // once per woman per frame: writes joint TARGETS, allocates nothing
    const h = C.hold;
    seat(p, C.B, o, C.px);                                                               // 1 the body: a helper first, it sets every leg and hip joint
    p.spineX -= 0.1 * C.sa; p.chestX -= 0.06 * C.sa;                                     // 2 worn out: forward is NEGATIVE
    p.chestY = 0.14 * C.sg * Math.sin(C.t * 2.4 + C.ph);                                 //   fighting: the torso turns, on her own phase
    const y = PLATE.y + PLATE.rise * c01(h.pu) + (C.B.armD * 0.5 + PALM) * C.S;          // 3 the hands last, on a moving part: hx gives pu (0..1), missing = 0.
                                                                                         //   A palm lies .13-.17 m UNDER the grip (PALM = .7 px + half the hand's thickness)
    HAND[3] = 0.1;                                                                       //   how far the elbow stands out
    HAND[0] = -PLATE.x; HAND[1] = y + 0.09 * offL; HAND[2] = PLATE.z + 0.07 * offL; reach(p, o, C, -1);   // struggling lifts the TARGET off the plate and back
    HAND[0] = PLATE.x;  HAND[1] = y + 0.09 * offR; HAND[2] = PLATE.z + 0.07 * offR; reach(p, o, C, 1);
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7)); flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));      // 4 arms and head only, never knees or hips
    if (C.md.talk) p.headY = (p.headY || 0) + 0.3 * C.side;                              // 5 toward her neighbour
  },
  head: 0.8,
  gallery: [{ seat: 'seatN', hold: { m: 'endure', pu: 0 }, label: 'plates down' }, { seat: 'seatN', hold: { m: 'struggle', sg: 1, pu: 1 }, s: { expr: ['scared', 0.7] }, label: 'plates up' }],
  checks(T) { const r = T.pose({ k: 'demo', m: 'endure', pu: 1 }); return [[Math.abs(r.gx) < 0.01 && r.lie < 0.01, 'demo: she sits upright (' + r.gx.toFixed(3) + ')'],
    [HAND[4] < 0.005, 'demo: her hand lies on its plate at the top of the stroke (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']]; },
});
```
Proven: 834,960 swept targets inside the envelope; palm within 16 mm of the plate's surface at six heights and two builds; live woman and crowd figure 0.0 mm apart; no bytes of its own per call; `test_hollow_people.py --no-browser` with it registered on f43b66c: 0 failures (run before the palm's thickness went in; not run again since). Picture (hands 13 cm lower, before the palm's thickness was counted): `DK/sheets/people_demo/hollow_holds.png`, last two rows.

### 1.1 Where it is registered
`poses_all.js` lists every pose module; the hub and the suites import that file. The stubs (in `factory-next` since 4bf2378) already hold your line, a bare `import './pose_<key>.js';`: leave the file alone, fill `pose_<key>.js`.
**Known red, not yours**: `test_hollow_people.py`'s module copier rewrites only `from '...js'` (77-90), so that form stops it with `ERR_MODULE_NOT_FOUND ... pose_carousel.js` (reproduced at 4bf2378 and 66dabc8 with the suite's own `copy_modules`; the browser is fine).
Until the copier is mended, prove your pose with `check_pose.py`, which reads both forms.

### 1.2 From the design's `case` to your module
`client_arch.md` 5.3 has your pose joint by joint. Open with `const { m, t, ph, md, sg, sa, side, slot, B, px } = C, hold = C.hold;`, paste the case without `case`/`break`, then correct:

1. **`o.lean` has the opposite sign.** In the code `lean > 0` leans her BACK (proven: +.5 moves her head .35-.40 m back; `chores.js` writes `o.lean = -lean`). The design's healer .12, stepmill .12, drover .08/.03, ignition .06, yoke .05 b and lavage .03 all mean "into the work": **negate them**.
2. `recline(p, B, o, px, a, ...)`: `a` must be the same number as the def's `recline` (or `hold.rc` when the device tilts: `const a = Number.isFinite(hold.rc) ? hold.rc : .45`), or her legs do not fit the couch. Both clamp at .65.
3. A case that calls `breathe(...)` itself needs `breath: false` in the def, or she breathes twice.
4. Superseded cases (`plan.md` section 2 wins): **ignition** no sag `s2` (E3: a flinch only); **galvanic** no `fasc` (E3; the kick does not exist, `KICKS` 104) and sleeved forearms on a sealed cushion (B3); **throatway** not `floorSit`, no arms over her head: upright on the padded seat, knees up, `seatLow(p, B, o, px, SEATS.capsule.h)` (A4); **inmost** a rigid ribbed couch, no hammock (A3; `SEATS` has none); **vigil** the rest is behind her head, never at the neck (E4); **lung** never sets her breath (F5: her chest follows `bp` only in modes in which she goes along).
5. `hold.*` keys the case reads (`u st rc drn gz tmp cup sup sat perch car lim ship sk`) are filled by YOUR `KIND.hx` or your server `snap`; each may be missing: read them through `c01()`, `| 0`, `Number.isFinite`.

---------------------------------------------------------------------------------------------------------------------

## 2. Reference tables

### 2.1 `registerPose(name, def)` (`poses.js:219-246`; `name` = the server's `hold.k`, `/^[a-z_]+$/`, not a built-in, not taken: else `false` and a line in `POSE_ERRORS`)
| entry | value | meaning; who reads it |
|---|---|---|
| `pose(p, o, C)` | function | writes targets into `p`, carriage into `o`; called for live women and for stand-ins. Throws or writes a non-number: everything it wrote is reset, she stands still, `m.poseBroken = k` (449-476) |
| `head` | 0..1, default 1 | how much of the MODE's head motion passes (486). .3 where her head rests, 1 where it is free |
| `recline` | rad | the figure turned back about the seated hips; `hold.rc` wins, clamped 0..0.65 (`holdGroupMath`). Her pose is then written in the leaned frame |
| `lying` | `true` or `(hold) => bool` | the only poses that may set `o.lie = 1`; picking and shadows use it |
| `curl` | `true` | may turn on her side (`g.rz` up to 1.6) |
| `speed` | m/s, or `(hold, m) => m/s \| null` | walking in place; a number is overridden by `hold.sp` (0..3). With `walkLegs` and `o.follow = true`. **Do not read `m`**: person.js:1132 calls it without (see 4) |
| `group(m, hold, out)` | fills `{rx, rz, pivot, ox, oy, oz}` | any other whole-body turn or step (the Shelf Ward's step to the grille): eased 4/s |
| `breath` | `false` | your pose breathes itself; otherwise `chestX -= .02 sin`, arms .006, at the mode's rate |
| `shut` | `true` | never an open mouth in the crowd |
| `checks(T)` | `[[ok, text], ...]` | your numbers; `T.pose(hold, secs = 2)` gives `{gx, gz, lie}` of a posed 1.67 m woman; read your own module's variables for the rest |
| `gallery`, `seat`, `seatH`, `origin` | rows, a `SEATS` key, m, `'seat'` or `'floor'` | the people gallery only; `hx` is not composed there: write the extras into `hold` |

### 2.2 The context `C` (one object, refilled) and the carriage `o`
`C`: `m` the model, `s` her snapshot (**null for a stand-in**), `hold`, `k`, `B` her body in px (`legLen legD hipsH waistH chestW chestH armW upperArm lowerArm shinLen ...`), `S` m a px, `px(m)`, `t` s, `ph` her own phase (rad), `md` the mode's row, `sg` struggle 0..1, `sa` sag 0..1, `slot`, `side` (-1 even slot, +1 odd: the neighbour), `dt`.
`o`: `hipsY` px over the origin; `lean` rad (> 0 back); `lie` 0/1; `spin` rad/s; `follow` true = the lowest foot is kept on the floor; `look` false = she ignores the look target; `headLying` true = the head may turn while lying; `lids` 0..1 (< .3 is shut); `noBlink`; `talk` 0..1; `expr` `[name, k]`; `gaze` `[x, y]` -1..1. A fresh array per frame allocates: use `face(o, name, k)` and `gaze(o, x, y)`.
Order of a frame: her pose, the breath, then the mode's head layer, then person.js eases every joint (12/s, head 6/s, lying 4/s, the figure's turn 4/s). `p.chestX`, `headX`, `headY` arrive with emotion, cold and pain already in them: use `+=` there, `=` elsewhere.

### 2.3 Joints: what a POSITIVE value does (proven on a real model, each joint +.5)
| joint | + means | joint | + means |
|---|---|---|---|
| `shLX shRX` | arm forward and up (grip .21 m at .5) | `hipLX hipRX` | knee forward |
| `shLZ shRZ` | arm to HER RIGHT: left arm out is **`shLZ < 0`**, right arm out `shRZ > 0` | `knL knR` | ankle forward: **a bent knee is negative** |
| `shLY shRY` (elbow bent) | hand to her left: turned in is `shLY < 0`, `shRY > 0` | `hipLZ hipRZ` | foot to her right (limit .08) |
| `elL elR` | bent: forearm forward and up | `anL anR` | toes up |
| `spineX chestX o.lean` | **head goes BACK**; slumping forward is negative | `headX` | bows; does nothing lying down |
| `chestY headY pelvisY` | turned to her LEFT | `neckX` | face tips up |
| `chestZ spineZ headZ` | tips to her LEFT | `wrL wrR` | nothing: wrists are never applied |

She faces -z; her right is +x. Lying on her back her head points along her facing: at 1.67 m the top of her head is at z -1.19, her toes at +.61, the origin under her hips. Head limits: yaw ±1.22, pitch -.5...6.

### 2.4 Helpers of `poses.js` (use these; there is no reach helper: copy the demo's `reach`)
| call | does |
|---|---|
| `stand(p)` | upright, legs together. Then `arms(p, out, el = .06)`: arms hanging, `out` rad to the sides |
| `seat(p, B, o, px)` | seated on the ORIGIN = the seat's surface: hips 1.5, knees -1.45. `seatLow(p, B, o, px, h)`: origin = the FLOOR, surface h over it, soles on the floor, knees up |
| `recline(p, B, o, px, a, th = .2, sh = .75)` | seated and leaned back `a`; thighs `th` over level, shins `sh` under it; the look target off |
| `lieBack(p, o)`, `floorSit(p, B, o, px)` | on her back, arms at her sides; on the floor hugging her knees |
| `restArms(p, fwd = .3, out = .1, el = 1.25)` | forearms level along a chair's rests |
| `walkLegs(p, m, A, lift = .7)` | a stride in place from `m.phase` (amplitude A .2 slow, .38 brisk); needs `speed` and `o.follow` |
| `reach(p, o, C, side)` (demo) | the grip of one hand ON a point: `HAND[0..2]` = the point, seat frame, m; `HAND[3]` elbow out. Call it after the torso is set. `HAND[4]` = the miss. Reach from the shoulder: .43 m at 1.50, .48 at 1.67, .55 at 1.92; a farther point is aimed at, not touched |
| `kickEnv(h, name, rise, hold, fall)` | 0..1 envelope of a kick, s. `flinch(p, k)`: shoulders +.12, elbows +.35, chest -.05, head -.2 |
| `breathe(p, t, ph, hz, amp)`, `breathHz(mode)` | her own breath; panic .45, terror .5, struggle .42, plead .33, doze .17, else .25 Hz |
| `gaze(o, x, y)`, `face(o, name, k)`, `c01(v)`, `TAU`, `PI2` | as named; `c01(undefined) = 0` |

A hand on a moving part: publish the part's 0..1 phase from `KIND.hx` (2.8), compute the point with the SAME expression in pose and model (export it from the pose module, import it in the kind). A thing that must sit exactly on HER (cuff, cable end, mask) goes the other way: read her joints in the kind's `frame` with `D._model(e)`, `D._cuffPoints(m, v)`, `m.j.<joint>.localToWorld(...)` and draw it in `v.att` (live, near only).

### 2.5 THE ROOM SHE TAKES (measured on person.js's bodies at 1.50 / 1.67 / 1.92 m; all builds, long hair, long skirts; origin = seat surface, z > 0 behind her)
| part, seated | x | y | z |
|---|---|---|---|
| head and hair | ±.33 / .37 / .43 | .24 (long hair) .. 1.12 / 1.25 / 1.43 | -.48 / -.53 / -.61 (bowed) .. +.35 / .39 / .46 |
| torso | ±.24 / .27 / .31 | 0 .. .63 / .70 / .80 | ±.21 / .24 / .28 |
| upper arms | ±.47 / .54 / .62 | to the shoulder | with the torso |
| forearms, palms on a plate at (.27, .34, -.30) | ±.47 / .53 / .60 | .26 / .28 / .30 .. .75 / .80 / .84 | -.45 / -.47 / -.50 .. +.03 / .09 / .14 |
| thighs | ±.23 / .26 / .29 | -.04 .. +.23 / .25 / .28 | -.40 / -.44 / -.51 .. +.07 |
| shins and feet | as the thighs | down to **-.22 / -.25 / -.29** | -.40 / -.45 / -.52 .. **-.17 / -.19 / -.22** (the calves' back) |
| **long skirt** | **±.35 / .39 / .45** | -.19 .. +.36 | front .. **+.28 / .31 / .36 behind her** |

| height | arm shoulder to grip | shoulder over the seat / over the floor | head top over the seat | eye, standing |
|---|---|---|---|---|
| 1.50 | .432 | .589 / 1.055 | 1.03 | 1.32 |
| 1.60 | .460 | .626 / 1.125 | 1.10 | 1.41 |
| 1.67 | .481 | .651 / 1.174 | 1.15 | 1.47 |
| 1.75 | .504 | .681 / 1.230 | 1.20 | 1.54 |
| 1.86 | .535 | .721 / 1.308 | 1.27 | 1.64 |
| 1.92 | .553 | .743 / 1.350 | 1.31 | 1.69 |

What follows from it, for every seat you draw:
* **`seatGeo` as it comes stands in an upright (`seat()`) woman**: `seatN` 9 cm in her calves, 5 cm in a broad back, 7.5 cm in a head thrown back, and through a long skirt behind and at both sides. Measured cures, best first:
  (a) *the pan alone on your own spine*: `seatGeo('stool').pad.scale(1, 1, .76).translate(0, 0, .022)` (z -.155..+.20) and your own rest, its face at z .25, y .375-.545 over the seat: nothing touches anybody (`kind_look.js`);
  (b) *the library seat* with `.translate(0, 0, .085)` and `{arm: [h, .5]}`: calves, back and the skirt's sides clear; left over: the pan's rear edge in a long skirt's back (about 175 cm²) and a tall back's top 2-4 cm in a head thrown back.
  Under a reclined woman (`recline` .45) the `couch` clears the calves unshifted. A back rest that touches every woman does not exist: backs lie between z .10 (1.50 m, slim) and .24 (1.92 m, broad).
* **Her feet hang .20-.35 m over the floor on any seat of .42-.62 m.** `seatGeo` draws no foot rest (only `bench` has a stretcher, `biomech.js:946`): give her a ribbed foot rail, its top .24 m under the seat's surface, z -.25...-.42, x ±.2 (the soles come to .20-.27 under it), or a low seat with `seatLow`.
* **A hand is a box .16-.2 m thick**: a plate, bar or key under a palm lies .13-.17 m under the grip point, and above her thighs (they reach +.28): plate tops at y ≥ .32 over the seat. The first demo had hands through her own thighs; no test saw it, `check_fit.py` and a picture did.
* **A long skirt goes through `SEATS`' own arm rests** (they stand .07-.20 m over the surface at x ±.30-.34) and through any backrest nearer than .36 behind her below y .36. Start the back above y .38 or stand it at z ≥ .38 below; put rests at x ≥ .47 or draw palm plates in front of her (`arm: [height, x]` moves them).
* Nothing within 3 cm of the boxes above, moving parts included; the head needs ±.46 beside it when she thrashes. Only soft contact at: the seat, the back, wrists or forearms, soles, hair (nets), temples (whiskers), outer upper arm over the sleeve, a cup ≥ .04 m from her lips, a veil ≥ .08 m from her face.
* Clothes stay out of the machine by geometry only. No kind may move her, shrink her, tuck a skirt, or name a garment. Prove it: 2.5a. (`fp/clip` writes such checks for the v1 kinds.)

**2.5a The fit check** (Node, 10 s of CPU; your files may still be drafts; it registers them in a copy):

    cd $DK/demo/look && PYTHONDONTWRITEBYTECODE=1 python3 -B check_fit.py $W/web/js/hollow/kind_<key>.js $W/web/js/hollow/pose_<key>.js --repo $W [--slot 0] [--modes endure,struggle:1,despair:0:1]

Builds your real device round real women (three heights; slim, broad with long hair, long skirt, dress; calm, fighting, kicked; `demo.st` and `st2`) and tests every solid point of it, moving parts, instances and `SKIN` pieces included, against her boxes and her skirt's cloth; prints part, body part, depth, place, who; then how far hands, back and soles are from what carries them. `v.att` parts are listed, not judged; movement made only in a shader is not seen: leave 2 cm. Forgiven and listed: thighs 5.5 cm in the pan, soles 5.5 cm in the rail, a hand 10 cm round what it holds, hair 10 cm at a rest; everything else 2 cm.

### 2.6 `SEATS` (`poses.js:111`; the furniture from `biomech.seatGeo(type, {h, back, arm, w, d, tall, style, q, seed})` -> `{frame, pad, back, backPad, hinge}`)
| key | surface h | back (rad) | rest [h, x] | key | surface h | notes |
|---|---|---|---|---|---|---|
| `chair` | .46 | .08 | .66, .30 | `bed` | .62 | lying |
| `throne` | .62 | .06, tall, spine | .82, .32 | `trough` | .50 | lying in a rib trough |
| `seatN` | .48 | .02, spine plate | .55, .34 | `board` | .62 | lying, head end raised .35 |
| `couch` | .55 | .17, hinged; `rc` .17...61 | .70, .33 | `stool`, `bench` | .48, .46 | no back; the bench has a stretcher at y .12, z -.55 |
| `deep` | .42 | .45 | .62, .34 | `capsule` | .11 | low: with `seatLow`, back .1 |

The seat's height, the `seats: [[x, y, z, yaw]]` row and the server's `body_at` must be one number. **The anchor's `stool` block and `hollow_socket` are drawn .625 m high**: over such an anchor a seat at .48 has a grey slab across her hips (seen in `DK/sheets/look1/mirrorhands.png`): seat her at ≥ .63 there (LESSONS 17; `kitc` settles it). `ECHO_SEAT` .2 is a floor cushion.

### 2.7 The modes (`poses.js:58-94`): what the engine adds on top of your pose, × `head`
| mode | head bows / turns / rolls at w rad/s | also | mode | head | also |
|---|---|---|---|---|---|
| struggle | -.05 / .35 / .10 at 3.2 | thrash | sag | .25 / - / .12 at .6 | lids .45 |
| panic | -.15 / .55 / .14 at 5.5 | thrash, trembles | despair | .45 / - / .05 at .8 | lids .5 |
| terror | -.15 / .50 / - at 6 | thrash .8, trembles | slump | .5 / - / .06 at .5 | lids .4 |
| claustro | -.1 / .5 / .1 at 4.5 | thrash .7, trembles | doze, dream, limp, faint | .45 .2 .6 .6 | eyes shut |
| break | -.2 / .3 / - at 5 | thrash .6 | calm, silence, work, walk | .15 .15 .3 .12 | lids .6 .8 .8 .8 |
| plead, call | -.15 / - / .06; -.3 / .25 at .9 | talks | haze, drift | .3, .25 rolling | lids .35 .4 |
| talk, speak | 0 / - / .05; -.15 | talks | watch, count | .05 / .45 at .35; .1 | count mumbles .5 |
| resist, defiant | 0 / .2 at 2; -.2 | trembles .6; - | relive | .1 / .2 at 2.4 | eyes dart |
| endure, engaged | .28 / - / .03; .15 | lids .15; - | hum, listen, shield | -.1; .05 tilt .18; .35 | hums; lids .9; trembles .5 |

Your pose reacts to the KIND of mode, not to each: `sg` for fighting, `sa` for weariness, `md.talk` for speech, `hold.m` only where the design gives that mode its own shape. Strength that reads and stays inside G9: torso turn ≤ .2 `sg`, a hand lifted ≤ .10 m from its place, slump ≤ .35 (`spineX + chestX`), never the legs apart, never the hips off the seat.

### 2.8 Hold extras `hx`, kicks, crowns, moving holds, the crowd
* **`KIND.hx(D, dev, v, s, out, f)`** fills `out` (= `dev.hx[s]`, reused) each near frame (L1 every third) with the device's live numbers: phases 0..1, `rc`, `sp`, targets. Entities merge them into her hold: **a key the server's snapshot carries wins** (`entities.js:782-791`); an absent key becomes `undefined`. The server's own keys `k m sg sa ey at f s sp kick ka` are never taken from hx for stand-ins (`standins.js:1052`). People are posed BEFORE devices update: hx is one frame old.
* **Kicks** (`KICKS`, 104; alive 3 s; age in `hold.ka`): `start` (startle: `hollow_startle`, one slot), `jolt` (`hollow_arc` nearby), `stutter` (`hollow_strike`), `scream` (`hollow_scream`), `beat` (`hollow_heart` 'shock'), `launch`, `dock` (`hollow_capsule`), `bell` (`hollow_peal`, the called within 120 m), `tug`, `sig` (no automatic route: from your `onFx` or `frame`, `if (D.hub && D.hub.kickAt) D.hub.kickAt(dev.pos, slot, 'tug')`, `devices.js:2510`, `index.js:327`; no kind does it yet: unverified). A flinch raises the arms and head; at `jolt` no knee, head or hip may drop more than .01.
* **Crown cables**: `KIND.crown = {at: [x, y, z], follow: null|'x'|'z', n: 1|2, spread, slack, solids}` in the device's frame; tether.js draws them while `s.crown` is set. `standin.crowned` puts the net on the stand-ins.
* **Moving holds** (`carried: true` + `slotFrame(D, dev, slot, out{p, yaw})`): the wheel, the boom, the floor, the car carry her; the server's `tile.g.sc` / `body_at` must say the same path. Walkers: `speed`, `o.follow = true`, `walkLegs`.
* **The crowd**: past `lod.crowd` (28 m; rows 20; 4 m hysteresis) and for women out of the world she is a 17-box figure in ONE draw posed by the SAME `pose()`: `C.s` null, `sg` always 0, `sp` NaN (walks at `def.speed`), `sa` from the mood. Moods: `standin: {on, off, night, mix: [[mode, share]]}` (default endure / watch / doze). Garments, skin and hair come from her look string; nothing for you to do.

### 2.9 The device gallery `tools/hollow_devices_gallery.mjs`
`--out <dir>` (outside the repo) · `--kinds <key,key | deck1 deck2 deck3 every old new live all>` · `--sheets device,row,fx,panel,all` · `--size 512x384` (a cell; 160..1600) · `--compare <earlier out>` · `--port 8831` (change it if another gallery runs) · `--dry-run`. There is no single-cell flag: `device` always renders 12 cells + `together.png`.

| cell of `<kind>.png` | shows | what to look for |
|---|---|---|
| 1, 2 | occupied, `view`, day / hive night | the composition; at night: is the silhouette still there? |
| 3 | another side (`view[4]`) at night | no open backs, no floating parts |
| 4 | empty, night | a machine asleep, not a broken one; the seat and what holds her |
| 5 | working state `demo.st2`, close, day | something is different from cell 1 |
| 6 | stand-ins, night | figures in place, moods |
| 7, 8 | 30 m / 70 m | one read, one light |
| 9, 10 | `detail`, day / night | material, joints, no intersections: aim it at the working part and her hands, not her torso |
| 11 | power 0.1 | it dims, it does not vanish |
| 12 | a chore: a wright at your first `service` row | hands on the machine, never on her |

`view [up, dist, el, az, az2]` from the anchor cell (az 0 = the front), `detail [x, y, z, dist, az, el]`, `demo {st, st2, occ}`. The occupants: four women (24, 31, 37, 42), mode `standin.on`. Gates in `report.json`: near draws and triangles ≤ budget, far ≤ its draws and ≤ 40 % of the near triangles, > .5 % of the night cell, glow hue within 25° of `palette`, largest glow step ≤ .25 over 180 frames, occupants posed, no errors. Exit 2 = shader or budget, 1 = browser errors, **0 even when other gates failed: read the "gates failed:" lines**.

### 2.10 The people gallery `tools/hollow_people_gallery.mjs`
`[--out <dir>] [--only castes,night,walk,stalker,mask,gear,cradle,holds,standins,chores] [--zoom .6] [--dry-run]`. `holds`: 3 cells a row (3/4, side, back) for the ten built-in poses, then one row per `gallery` entry of every registered pose (without `gallery`: your stand-in moods + a struggle at .6). It seats her on a plain `SEATS` prop, not on your machine; the couch's back always stands at its own .17 (`pr.back` is never set, 342-343; also on `fp/wp27`), so a pose with another `recline` or `rc` goes into it HERE: judge the fit on your machine's sheet. `--kinds` is parsed and ignored (36-41): every pose is drawn.

### 2.11 Materials (keys of your `parts()` lists and `S.m`): what each is for
| key | reads as | use it for | beware |
|---|---|---|---|
| `chitin` | lacquered black | the mass: shells, plates, carapaces, the back | black on black at night: it needs a bone, cartilage or lit edge |
| `bone` | matt ivory, the lightest value | the line: spine, ribs' edges, rims, joints | > 25 % of a machine = a skeleton toy |
| `sinew` | taut dark olive cord | tendons, wraps, straps, cables | thin ones vanish past 10 m |
| `throat` | dark red ribbed wall | the inside of tubes, folds | |
| `flesh` | the glossiest, wet pink-red by day | small areas only, between ribs | never a seat pad, never a large surface |
| `cart` | pale translucent cartilage | rings, valves, discs, soft parts near her | the gentle machines (recovery, arbour) |
| `resin` | amber, polished | fruit, drops, seals, one accent | |
| `metal` | near black, dull | axles, blades: little of it | |
| `membF`+`membB`, `glassF`+`glassB` | veined skin; clear glass | bellows, webs; flasks | both passes; never round a person |
| `fluid` (`FLUIDS`: haem plasma ichor serum sap gel broth water slurry bloom silk lumen), `vein`, `cryst`, `glyph`, `haze`, `glow`, `glowSoft`, `corona` | light and life | the product, the pulse, the state | cores behind a rib or in a fluid; `uI` rests at .3-.5, works at .8, never clips |

### 2.12 The grown generators (`biomech.js`; near vertices, `q` .45 for the far part) and what they replace
| use | not | for | cost |
|---|---|---|---|
| `spineColumn(path, {pitch, scale(t), discs, seed, q})` -> bone, discs, ligament | `spar`, a pole | the thing everything hangs from | 1,140 for 2.4 m |
| `ribBand(path, w, {tip, keel, twist, up})` | `tube` hoops | ribs, claws, blades | 182 |
| `ribArch(span, rise, depth, {style: 'band'})` | croquet hoops | portals, vaults | 6,800 (far 1,700): one, or `q` .45 |
| `longBone(a, b, {ends, crest, bow})` | `spar` | beams, struts, oars | 220 |
| `conduit(path, r, {ribs, collarEvery, flare, jitter})` -> sheath, collars | `ribTube`, `cable` | hoses, arteries | 670 a metre + collars |
| `rootFlare(at, n, r, {spread, roots})`, `boneKnot(at, r)`, `tendonWrap(path, t0, t1, r)`, `boneClamp(path, t, r, {to})`, `collarAt(...)` | nothing: a bare end | EVERY end and every crossing | 640, 150, 275, 480 |
| `webbing(a, b, {sag, ties})` | flat panels | between two or three ribs, with `membF/B` | 119 |
| `carapace(path, r, {n, keel, flare})`, `plateX(w, h, {seams})` | `plates`, `box` | armour, housings, aprons over the anchor block | 1,200 for 10 bands; 200 |
| `flask({h, r, lean, lobes, claws, tubes, seed})` -> glass, fluid, cap, claws, tubes | `vessel` | vessels, 1-3, all different | 4,200: far part or `q` .45 for more |
| `spinePiston`, `ribBellows` | `piston`, `bellowsGeo` | what pushes, what breathes | 5,800; 8,300 |
| `cableBundle(path, {n, twist, bindEvery, clampEvery, to})` | parallel tubes | feeds and stays | 3,600 |
| `knuckles(path, {pitch, jitter .45, fuse .22, seed})` | rows of balls | an edge that wants thickness | 1,050 a metre |
| `iris({style: 'scale', blades})`, `horn`, `coral`, `filaments`, `glyphBand`, `flexTubes`, `ribbonStrips` | | shutters, mouths of sound, growth, nets, script, hoses that move, arcs | |

---------------------------------------------------------------------------------------------------------------------

## 3. What the tests enforce

| rule | number | where; the command for one kind |
|---|---|---|
| **G9, the neutral envelope**: every pose × 32 modes (+ junk) × sg, sa in {0, 1} × every kick at 7 ages × 7 moments | `hipLZ hipRZ` within ±.08; `hipLX hipRX` -.6..2.4, no more than .9 apart; knees -2.45..+.05; `shLZ` -.7..+.2, `shRZ` -.2..+.7; `shLX shRX` -.6..2.6; `spineX + chestX + lean` ≥ -.75; lying only where `lying` says so, then hips ≤ 1.7; figure turned back -.05...65; on her side ≤ .05 (1.6 with `curl`); all finite | `test_hollow_people.py` 1672-1692. **It sweeps the ten built-in poses and synthetic ones, not yours**: run `check_pose.py`, the same sweep on your module at three heights |
| the jolt never sags | knee, head, hips ≤ .01 lower than without it | same; `check_pose.py` |
| the pose's own `checks` | every row true | run by the suite, its result printed but not asserted for real kinds (~1935): `check_pose.py` fails on it |
| live woman = crowd figure | ≤ 2 cm at 12 joints, 1.52 / 1.67 / 1.86 m | `test_hollow_people.py` 1846-1960 (v1 poses), `check_pose.py` (yours) |
| the pose is the server's `hold.k`, as many seats as slots | equal | `test_hollow_factory_client.py` 1265, 1266 (every kind of the registry) |
| nothing allocated | device frame ≤ 256 B, crowd ≤ 96 B, 0 THREE objects | `test_hollow_factory_client.py`, `test_hollow_standins.py`; `check_pose.py` prints bytes a call |
| the light rule | ≤ .25 a frame, pulses ≤ 2 Hz, no flash | `test_hollow_factory_client.py` 1345, 1402; gallery `lightStep`; `glowStep` caps at .2, `pulseStep` at 2 Hz |
| budgets | near draws/tris: hero 14 / 30k, standard 9 / 14k, row 7 / 8k, fixture 10 / 14k; far 4 draws (2 batched), ≤ 40 % of the triangles; static vertices 20k (hero 32k), far 6k; `frame()` ≤ .05 ms | the same suite, 1321-1325, for the kinds in its own BUDGETS list; for yours `DK/demo/client/run.py --kind <key> --tree $W` (the client section's tool); your row's own budget (CLIENT 6.0) may be lower |
| sheets | the gates of 2.9 | `node tools/hollow_devices_gallery.mjs --kinds <key> --sheets all --out <dir>` |

**The plan's DoD #7 commands do not exist as written**: `test_hollow_people.py --kind`, `test_hollow_factory_client.py --kind` and `test_hollow_shaders.py --kinds` all ignore their arguments (only `--no-browser` is read, `test_hollow_people.py:2002`) and run everything.
Commands that work: `check_pose.py ...` (no hrun needed) · `cd $W && $F/plan/bin/hrun <your id> light 900 tests/test_hollow_people.py --no-browser` (130 s of its own; EVERY registered pose's checks) · `... light 600 tests/test_hollow_factory_client.py` (45 s) · from your `tests/kinds/<key>.py`, `ctx.node(script)` runs a module against a copy of `web/js` (`runs/wp31r/interface.md` 3): put your pose's numbers there too.

---------------------------------------------------------------------------------------------------------------------

## 4. Traps

**Pose**
1. *She leans away from her work.* `lean`, `spineX`, `chestX` > 0 is back. Forward is negative (1.2 #1).
2. *Knees bend backward, arms cross.* A bent knee is `kn < 0`; "out" is `shLZ < 0` left, `shRZ > 0` right: never write the same sign for both.
3. *Her hands float beside the plates of a tall or short woman.* Fixed angles fit one height. Solve the point (`reach`) or let the device part come to her (`_ik`).
4. *She does not walk in her own body but does in the crowd.* `speed: (hold, m) => m.s * ...` returns NaN live: person.js:1132 calls `holdSpeed(hold)` without the model. Use `hold` only.
5. *The stand-ins never fight, walk at one speed, crash.* `sg` is 0, `sp` NaN, `C.s` null for them: never read `C.s.anything`.
6. *A row nods in step.* Every sine takes `+ C.ph`; a value of the machine (the wave, the beat) comes from `hx`, not from `C.t`.
7. *Her head jerks when she is let go or when a mode changes.* Never write `headX =`; `(p.headX || 0) + ...` and let the easing work.
8. *A numeric helper call allocates.* `flinch(p, 0.3 * k)` boxes a number (about 16 B a call). Constants are free; hot arithmetic goes inline or through a `Float64Array`, as in the demo.
9. *She lies and the sheet says "lying".* `o.lie = 1` without `lying` in the def fails G9; `lieBack` sets it for you.
10. *A headrest changes nothing.* `headX` is ignored lying down (`tpitch = 0`, person.js:1435): use `neckX` and `headY` with `o.headLying`.
11. *`recline` with an `o.lean` on top*: she leaves the couch. One of the two.

**Clothes, seats, hands (what verifiers failed)**
12. *Skirt, coat or hair through the rests, the back, the ribs; a wheel through a tall woman's forearm; the seat's edge in her calves*: table 2.5 and `check_fit.py`. A sheet with one woman of 1.67 m looks fine while a broad one of 1.92 m has 11 cm of machine in her arm.
13. *Feet in the air, hands in the air*: a foot rail (2.5); draw the part where the hand is (`check_fit.py` prints the gaps).
14. *A unit's hand on her.* Without a `service` table the gallery (708-731) and chores.js send the worker to the middle of the device: that is her chest. Give every `service` row a point on the machine, ≥ .5 m from her face and never at chest, abdomen or hips; first row = the most telling chore (WP-27 verdict F1; `decisions.md` "Where a unit's hand goes"). The repaired gallery measures it: ≥ .2 m from the line hips-chest-neck at a row, ≥ .3 m from all of her when it only watches.
15. *The plain anchor block shows* (a grey stool, a bone chair, a cube beside a delicate machine: loom, memory, dynamo). Cover it: a `carapace` apron, roots, the seat grown over it. The gallery draws it (311-319) so that you see it.

**Pictures**
16. *Night is a black rectangle.* No rim light exists: contour in bone or cartilage, one lit surface behind the dark one (6.3).
17. *A white blob.* A `glow` with `uI` near 1 clips; three glows on one spot add up. The halo behind her head, the memory's cloud and the arc were all judged clipped.
18. *Pictures framed on her torso or from above.* Set `detail` on the working part and the hands, `view` at her eye height (`up` 1.1-1.5, `el` .05-.15).
19. *The gallery says exit 0 and gates failed* (until `fp/wp27`'s repair is in your base; then any failed gate is exit 2). Read `report.json`; paste the numbers in your report.
20. *Every cell an empty floor, `tier ?`, still exit 0*: the checkout has no server row and block for that key: merge the stubs first.
21. *"Port in use" or a hang*: two galleries on one port; `--port 88xx`, and always through `hrun ... browser`.

---------------------------------------------------------------------------------------------------------------------

## 5. The pictures: how to work

### 5.1 Cheap to dear
0. **`sketch.py`** (4 s of CPU, no browser, no hrun; drafts welcome): your real device, moving parts and all, round real women, drawn by a small rasteriser in Node with the true base colours and plain light:

       cd $DK/demo/look && PYTHONDONTWRITEBYTECODE=1 python3 -B sketch.py $W/web/js/hollow/kind_<key>.js $W/web/js/hollow/pose_<key>.js --repo $W --out $F/runs/<id>/sk.png [--size 480x360] [--mode struggle:1] [--occ 3] [--empty]

   Cells: 1 `view` by day, 2 by night, 3 the other side, 4 her right side, 5 behind, 6 above, 7 the very pixels of 30 m by night (x4), 8 the value map (its shares are printed: 6.3), 9 `detail` with `demo.st2`. Read it with the Read tool. Settle silhouette, mass, values, joints and fit HERE; three browser slots serve everybody.
1. `check_pose.py`, `check_fit.py` (seconds). 2. Your kind in Node: `python3 -B $DK/demo/client/run.py --kind <key> --tree $W` (seconds: draws, triangles, vertices, far share, light rule, bytes, `frame()` ms, junk states). Fix budgets before any picture.
3. One small sheet, for what the sketch cannot show (shader surface, glows, membranes, glass, the night, stand-ins): `cd $W && $F/plan/bin/hrun <id> browser 600 node tools/hollow_devices_gallery.mjs --kinds <key> --sheets device --size 320x240 --port 88<nn> --out $F/runs/<id>/sheets/v1`. For your eye alone, crop and enlarge the cell with PIL.
4. Change THREE things per round, not one; keep the earlier folder and use `--compare`. 5. Last: `--sheets all`, full size, once; `hollow_people_gallery.mjs --only holds,standins --zoom .8`; then `review.md`.

Times here (software WebGL, shared machine): people `holds` sheet with 21 rows 100 s wall under load (17 s alone); all sheets of 14 kinds 60 s of tool time; the panel sheet 72 s; waiting for one of the browser slots 0-17 min. Never two browser runs at once from one agent; never a foreground wait.

### 5.2 `review.md`, honestly
The tool writes one box per cell plus the content gate (9 boxes; 13 after `fp/wp27`) and the look gate (6). Open every PNG with the Read tool at full size (crop big sheets), then tick or write what is wrong under the box. **Never tick from memory or from the code.** A box about a cell that was not rendered is not ticked: write "not rendered". On the preview it also asks for panel variants that were never made (42 of 100 boxes in WP-27's own run): say so, do not tick. The people gallery writes no `review.md` yet: name the sheets you read in your report.

### 5.3 The picture gate: what to look for, first glance to last
1. *Would a stranger misread it?* Any form or posture that could be taken for a sexual or medical-injury image is redesigned, not explained. No phallic, yonic, breast or genital forms: a tube never ends free and rounded, openings are straight-sided or pointed with chitin shutters (never almond-shaped, lipped, folded, puckered), no pairs of domes, no eggs, ovoids, smooth domes, sacs, wombs or pods, no hanging drop with something inside; nothing opens, hatches or splits like a shell. No picture, name or label of pregnancy, birth or offspring.
2. *She*: adult, dressed as she came, dry; upright, seated, reclined or lying straight; legs together; nothing at throat, chest, hips or between the legs; no line, tube or arm that crosses her torso in the picture's plane from the two standard views, even if it hangs in front of or behind her.
3. *Hands*: hers on the machine; a unit's on the machine; nobody's on her except at a service-row point.
4. *No gore*: red only inside glass, tubes, membranes; nothing drips on anyone; no wound, bandage-red, scar.
5. *Face*: visible, lit, readable, not cut by a rib, a ring or a glow. 6. *No human faces, skulls or hands in the machinery.*
7. *Lavage*: dry. No fluid, no sheen, no clinging. *Throatway*: the car opaque, dark inside. *Inmost*: no hollow closes round her. *Buds*: matte ridged irregular knots, wider than tall, lit only along their ridges.

---------------------------------------------------------------------------------------------------------------------

## 6. Art direction

### 6.1 The verdicts so far, and what to do instead
| what looked weak | why | do this |
|---|---|---|
| glossy red quilted seat pads (every v1 seat) | `seatGeo().pad` in `flesh`: the glossiest material, the most saturated colour, right under her | draw the pad in `sinew` or `chitin` (the package `pads` brings hide pads: membrane over cross ribs, scalloped, laced with tendon); no cushions, no buttons |
| parts standing apart (loom, memory, look study) | clean parts at even distances, each complete in itself | nothing may end in air: `rootFlare` where it meets a surface, `boneKnot` where three meet, `tendonWrap` at crossings, `webbing` in two gaps; parts overlap by 20-30 % |
| bamboo: thin splayed legs, evenly ringed poles | `spar` and `tube` with regular knots, legs under a table top | no legs. One root mass or one spine, off centre, flared into the floor |
| croquet hoops, playpen rails, umbrella | equal round-section arcs, evenly spaced | `ribBand` with keel and twist, 3 different lengths, spacing jittered 15-30 %, one broken and bound with `tendonWrap` |
| chrome bone, wet plastic | gloss too even, bone in the wrong material | bone is `bone` (matt); gloss only on chitin's broad faces |
| sparkle, crawling pixels | many tiny curved glossy forms (knuckles, sinew cords) far away | details < 2 cm only near (L0); in the far part one smooth form; `knuckles` with jitter and fuse, never a dotted line |
| neon tubes, fairy lights, lantern flasks | bright cores in view, equal lights in a row | light behind ribs, in fluid, through slots; ONE working light, levels all different |
| toy: perfect circles, stripes, mirror symmetry | `torus`, `around(n)` with nothing broken | rings of claw segments, thickness ±20 %, tilt, one feed side only |
| too dark to read at 30 m | chitin on a black hall | the 30 m rule, 6.3 |
| furniture kit: chair + thing beside it | the machine starts next to her | the seat grows from the machine's own spine; the machine is behind and over her, the instrument before her |

What was judged strong: the `cocoon` (one back shell and spine, she stands free in front of it, a crown fanning over her), the `dynamo`'s 7 m wheel, the `echo`'s bell and the `maw`'s pointed arch as silhouettes, `spineColumn`, the scale `iris`, `rootFlare`, `boneKnot`, collared `conduit`, black pleated `ribBellows`.

### 6.2 One organism in nine moves
1. **Verb first.** Write what the machine does in one verb (turns, squeezes, listens, spins). The largest moving part performs it; everything else exists to hold, feed or read that part.
2. **One spine**, `spineColumn`, from the root through the machine to the working part: an S in side view, leaning 4-8°, `scale` 1 -> .5. If you can remove it and the machine still stands, it is decoration: start again.
3. **Mass : ribs : detail = 1 : 3-7 : many, clustered.** One big dark mass (carapace, bellows, drum), three to seven ribs of different length holding it, small things only at joints and where hands work. 40 % of the surface stays calm.
4. **Ribs grip something**: every tip ends on the mass, in the floor (`rootFlare`), or on a conduit (`boneClamp`).
5. **Feeds** of three thicknesses (`conduit` .16 / .07 / .03 m, or a `cableBundle`): in from the hall's side, out on the other, never through the picture of her.
6. **Fuse**: `boneKnot` at the three busiest joints, `tendonWrap` at crossings, `webbing` in two of the gaps, `knuckles` on ONE edge.
7. **Break the symmetry three times**: levels in the flasks, one rib short, mended or missing, one side fed; a lean. Wear lives in geometry: a splinted rib, a replaced plate of `cart`, a frayed tendon end.
8. **Root it**: 5-9 roots over the floor to 1.3-1.6 × the base radius; an apron hides the anchor block; nothing stands on a slab.
9. **Seat her in it**: her backrest is the machine's rib cage opened, at her back only; her hands rest on what she works; the machine leans over her and does not touch.

**Worked example, all nine moves in 131 lines: `DK/demo/look/kind_look.js`**, "the Brooding Press", a beetle crouched behind her whose forelimbs carry the plates under her palms. Draw it with `sketch.py kind_look.js pose_demo.js --out x.png`; in the real gallery: `DK/sheets/look1/mirrorhands.png` (under a stub's key).
* mass: `carapace(BACK, R, {n: 12, keel: .22, flare: .17})`, an arch from floor to floor, .15 m thick at the feet, .56 at a hump off the middle; under it a second `carapace` in `sinew`, turned to her: the belly. It makes most of the machine's middle values (63 % dark, 20 middle, 17 bone; the bone is still a little much).
* `on(t, a, d)` / `skin(...)` give a point ON the mass; ribs, spine, light and feet are all written with them, so nothing can stand apart. Write that helper first.
* spine: `spineColumn` along the ridge, thickest at the hump; seven `ribBand`s of seven lengths from it round to the belly, none behind her head, the sixth broken and bound with `tendonWrap`; `rootFlare` at both feet, one with seven roots, one with five.
* feeds: two `conduit`s from the feet round her at floor level to a `boneKnot` each; there the uprights of the plates slide in sleeves. Seat: a tail of the same spine under the pan, then up behind her; its vertebrae are threaded on a `sinew` cord (without it they hung in the air).
* one clock, `dev.ph`: plates and light from the same number, her hands from it through `hx`. **`on` is on the tile only after the first stop: missing means running. Write `st.on !== false`, never `st.on ? ...`.**
* cost 7 draws, 13,750 triangles near, 4 and 4,440 far; `check_fit.py` 0 failures; every gate of the sheet green. It took six sketches (20-25 s each) and one render that counts. What went wrong on the way: ribs led to the floor read as stilts, flat webs between them as boards, two ribs closing to a point as a shape to avoid.
* still weak, do better: the seams of light can hardly be seen at 30 m; the plates' uprights stand before her knees from `view`; the spine's side processes look like twigs.

### 6.3 Value, material, light
* **The 30 m rule**: at 30 m at night a machine is a shape of 60-150 pixels. It must have (a) an unbroken pale contour, bone or cartilage, on its characteristic edge (the spine's back, the arch, the rim), (b) one dark mass, (c) one light. Squint at cell 7: if you cannot name the kind, enlarge (a), not (c).
* Values: 60-70 % dark (chitin, metal, throat), 20-30 % middle (sinew, cartilage, membrane), ≤ 10-15 % bone, ≤ 3 % glow; `sketch.py` prints yours. Saturated colour ONLY in glow, fluid, resin and her clothes.
* Halls get their own coloured light (package `halls`): do not count on hue. A device's light must differ from its hall in VALUE first. Do not build walls, arches or lamps for the room.
* Contrast by material: gloss beside matt, thick beside hair-thin, one translucent part lit from behind. Never bone beside bone of the same width.
* **Three lights at most**: the *work* (where the product appears; the brightest, small, half hidden), the *life* (large, dim, slow: a vein, a membrane), the *state* (a pinpoint: amber fault, lock). A soft light in front of and below her face makes her readable: raise her with `D._raise(m, L)`; never a glow behind her head.
* Rest `uI` .3-.5, work .8, ±22 %; change through `glowStep` or `toward(cur, want, .2)`; arcs ramp up over ≥ 6 frames, down over ≥ 1 s.

### 6.4 Motion
* Three clocks: the *breath* (4-12 s, the whole mass 1-3 %), the *work* (.2-2 s, one part, large), the *event* (every 20-90 s: a grille, a drip, a turn of the striker, a shudder). All three visible within ten seconds of standing there, except the event.
* A chain, not a chorus: the spine moves, the ribs follow .1-.2 s later, the hoses .3 s, the webbing last. Phases from one `dev.ph` with offsets.
* Muscle eases in and out (`smoothstep`), bone arrives with one small overshoot (5 %), wheels alone turn evenly. Nothing jumps; nothing loops visibly (two periods that do not divide).
* Motion tells state: rate from `st` (torque, pressure, rhythm), stops in the pose where it stopped, starts heavily. The engine slows and stutters a faulty device for you. A pulse of light may not pass 2 Hz: a heart at 140 bpm moves at 140 and glows at 60-120.
* Cheap life in the shaders: `S.m.mv(name, 'BREATHE' | 'PERI' | 'SWAY' | 'GROW' | 'SKIN')`. `SKIN` for jointed arms, oars, claws (24 pieces, one draw).

### 6.5 She is the human centre
Face and both hands free from the stand cell and from `view`; behind her head a calm dark plate; bone kept ≥ .25 m from her face (it is as pale as skin); thin, precise parts near her, massive ones behind and above; the machine at least 2.5 × her size in one direction, so that she looks small and it looks patient. Her clothes and hair are the only warm, soft, everyday things in the picture: leave them alone. What holds her is legible and mild: a cuff at the wrist, a rest at the back, a rail under the feet. Fear is in her face and her hands, not in what is done to her.

### 6.6 The 33: no two alike
Shape = what must be named at 30 m. "Not" = its nearest neighbour or trap.
| kind | hall (its light) | shape at 30 m | made of | its motion | its light | not |
|---|---|---|---|---|---|---|
| carousel | hub (counting green) | a black disc 5 m wide with one mast and six folded forelegs over it | chitin scales, bone mast | dead still, then a 60° ratchet swing, 4 s, a hard stop | a green seam under the rim | not a roundabout: no poles, no canopy |
| tally | count-room (green) | a standing drum of 240 glass vials, 4 m | glass in bone rings | .05 rad/s without end; one vial clicks home per count | hundreds of points: green, amber, red, violet in the census' shares | the only machine made of points |
| shelfward | catacomb (bone white) | a honeycomb of ten pointed niches | bone arches, black grilles | a bulge runs along the feed tendon every 20 s; grilles lift | an ember #ff8a3a high in each niche, some out | not a shelf: arches of ten sizes |
| censer | galleries (bone white) | a black, wide-shouldered, many-slatted thurible on four vertebral chains | chitin scales, sinew | a pendulum, 6°, 8 s; slats open for a breath | violet #b48cff turning amber #e6a861, only through the slots | not an egg, not a lantern |
| carillon | bell-well (bronze) | sixteen bone tubes on a ring, their lower ends a spiral stair | bone, tendon hangers | the striker's hand walks the ring; struck tubes swing 1° | a glyph band on the struck tube fades in 2 s | not the murmur's pipes: these hang |
| lavage | lane (pale, dry haze) | a tunnel of eight tall pointed ribs over a moving black floor | bone, matt chitin | a wave through the ribs every 4 s; floor scales travel | the last three ribs glow orange #ff7a2a, dry heat | never wet, never a shower |
| drover | paddock (daylight) | a socket high up and six long jointed legs over an open floor | bone, sinew | a slow turn ≤ .55 rad/s, each leg bobbing alone | daylight from above, nothing of its own but the hub's pin | the only machine lit by the sky |
| consoler | alcoves | a hooded, faceless amber mass on a bench, half again her size | resin under a mantle of plates | breathes at .2 Hz; its broad paw rests over her hand | an ember #ffb060 deep in the hood, the warmest on the deck | no face, no body features |
| mimic | atelier (parchment) | a tall pointed slab of black glass, a resin drum behind | dark glass, chitin frame | a filament veil sways; the drum creeps | silver threads, a dim second face of light in the glass | not an oval mirror |
| lexicon | atelier (parchment) | a bone chute from the ceiling, five horns fanned at five heights | bone, horn, throat | an item slides, is turned by tendrils, goes down one horn | the chosen horn glows parchment gold | not an organ: one is lit at a time |
| ignition | flight works (cold white) | a twisted spire with a globe on top and four horns round it | bone, glass, metal | charge climbs in bands; the belt runs | blue-white #b8e8ff, brightest thing on deck 1; the arc is ramped | not a tree, no roots |
| lung | landing 1, the column | two vast veined membranes in a black cage, six seats under them | membrane, chitin ribs | 10 s breath, seen from three decks | lit from inside #d8d0c8, brightest when full | no seat is inside the cage |
| orrery | sanguine (red, amber) | three nested tilted rings over a couch | dark green glass in claw segments | three speeds, two directions, never resting | red outside, gold inside: the fluid only | not hoops: knuckled, uneven rings |
| spinneret | mill gallery, sanguine | one leaning spoked wheel, a comb of spindles | bone rim, silk | slow wheel, quick spindles, taut threads | a glint of pink-gold running along the thread | the only disc on edge |
| thorn | warm gallery (ember) | a black twisted thorn tree with four membrane fans | chitin, webbing, thorns | fans beat .25 Hz; embers in the root seams .4 Hz | from below, #ff5a1a: the only one lit at its feet | dry: no mist, no sweat |
| bellows | lower ward, sanguine | a low segmented bed, ribs arched like a caterpillar's back | black pleats, chitin | a squeeze travels hand to shoulder every 4 s | two pale green flasks at the head end | lower than anything near it |
| bloom | root hall (ember) | a root plate gripping a trough, five flasks at five heights | root bone, white coral | the coral grows with the hours; a bulb rolls slowly | cold white coral: the one cold light in a warm hall | flasks clear, growth inside them |
| orchard | recovery (soft warm) | an umbrella crown on a trunk of vertebrae, six couches under it | bone, resin | the crown swells over 30 s; single drips | amber fruit, ribbed and sepalled, at six levels | fruit, never eggs; soft edges only |
| arbour | recovery alcove | a rib vault over a board, five jointed talons from above | cartilage, tendon | one talon at a time makes a tiny correction | an amber cage #ffb04a round one sleeve: the smallest, most exact light | gentle: no point aims at her |
| inmost | landing 2, the column | a dark mass 6 m across, gripped by crossed chitin bands, green arteries | flesh between bands, throat | lub-dub at `bpm`; valves; a wave down the arteries | green #6dff9a travelling out; red kept dark | she sits before it on a bone couch, never in it |
| lattice | cognition vault (indigo) | six tall thrones leaning together like a closing crown, a ball of script between | cartilage, bone | shells of glyphs counter-turn, all halt at consensus | pale gold script in an indigo room | not the orchard: points up, no roof |
| murmur | choir crown (violet) | a hood and one tall horn bent into the wall: a shepherd's crook | bone horn, chitin hood | rings run up the horn with each phrase | violet #b69cff climbing; hope turns it gold | the hood is open at the face |
| galvanic | coil hall (cyan) | eight beetle backs in a row, one braided cable, a pile at the end | lacquered chitin, metal discs | a pulse goes cell to cell; arcs crawl on the pile | green-white under each lifted shell, bright at the pile | sleeves dry, palms on plates |
| stepmill | mill hall | a treaded drum 7 m long in a pit, six stalls along its rail | metal, bone gear | the steady roll of the treads, tooth by tooth | thin light between the treads from below: legs in silhouette | the only long horizontal |
| galley | galley hall (amber) | an upturned hull: keel, ribs, eight oars | bone ribs, long-bone oars, sinew | one stroke, all together, ≤ 30 a minute, a drum | amber sap fills the keel's pipes stroke by stroke | oars, not legs: spread level |
| yoke | well hall (teal) | a 12 m beam on a pivot over a well | one colossal long bone, chain, bladders | the see-saw, ≤ 24 a minute, two bladders in turn | water light from the well below | a beast's horned pivot, never a human skull |
| palate | landing 3 | thick coils stacked on trestles, looping over a seat | cartilage rings, throat | a bulge runs the coil at .2 Hz | windows in the coil: brown, green, gold by batch | matt; the cup stops .04 m short |
| somnarium | night ward (midnight blue) | four beds under one long low fringe | filaments, soft ribs | the fringe rises and falls at .1 Hz over each bed in turn | #a8c8ff, the dimmest of all, brightest over the deepest sleeper | not curtains of tentacles near faces: ≥ .5 m |
| mindseye | wrights' studio (pale violet) | one leaning slab of clouded stone in two lathe claws | pale crystal, bone bed | lines creep over the slab; the slab inches round | the slab lights her face from the front | the one big pale plane |
| mirrorhands | atelier of hands (pale violet) | a bench with two long glass sleeves, a reel over it | glass, filaments | filaments pluck with her hands; the reel winds | light only along the threads that move | no bone hands |
| throatway | stations, every deck | a ribbed trunk in the wall, a nine-blade shutter, a dark car | cartilage rings, scale iris | the shutter turns open in 1.2 s; the car docks heavily | one ring: green clear, amber locked | the car opaque, never lit inside |
| vigil | corridors, in pairs | a slender upright cylinder with a standing figure | dark green glass, filament net | the light breathes with her attention; a hood swings | IT lights the corridor, #d8ffe8, 6-14 | glass column, open at the front as designed; never a pod |
| ganglion | relay niches | a 2 m knot with cables running into it from everywhere | nerve braid, translucent sheath | thin fast sparks, never twice in one place within .5 s | the deck's feeling: pale, white-violet, red, gold | the only shape without an outline |

Six rings of six (carousel, drover, lung, lattice, orchard, and the ignition's four): flat disc / long legs / hung mass / closing crown / umbrella / spire. Five rows (shelfward, galvanic, somnarium, bellows, stepmill): arches / beetles / fringe / low caterpillars / one drum. If your sheet could be mistaken for the sibling's, change the shape, not the colour.

---------------------------------------------------------------------------------------------------------------------

## 7. Checklist

Pose
- [ ] imports `./poses.js` only; `poses_all.js` untouched; the name is the server's `hold.k`
- [ ] forward leans negative; design corrections 1.2 applied; every extra survives being missing
- [ ] hands solved from the points the model draws; nothing written to `C.s`; every sine has `C.ph`
- [ ] `check_pose.py` green with your real extras and modes; `checks(T)` has at least two numbers of your own
- [ ] `gallery` rows: calm, fighting, and each shape your design gives a mode; the sheet read
Fit
- [ ] `check_fit.py` green for every seat (`--slot n`), every moving part driven to both ends by `demo.st` and `st2`
- [ ] her feet rest on something; her back rests on something; the pad is not `flesh`
- [ ] every `service` row has a point on the machine, away from her; the anchor block is covered
Machine
- [ ] one verb, one spine, one mass; no free end; three asymmetries; roots on the floor
- [ ] a pale contour and one light at 30 m by night (cell 7 named without the caption)
- [ ] at most three lights, none behind her head, none clipped, `palette` = the light you see
- [ ] three clocks of motion, driven by `st`, running when `on` is missing; dead, dim, faulty and empty states looked at
- [ ] differs from every sibling of 6.6 in shape; no form that needs explaining (5.3 #1)
- [ ] budgets met in Node before the first picture; the far part keeps contour and light
Pictures
- [ ] `demo.st` and `st2` show two states that differ at a glance; `view` at eye height, `detail` on the work and the hands
- [ ] all sheets rendered once at full size, every PNG opened, every box ticked or answered in words
- [ ] "gates failed:" empty or explained with numbers; the paths of the sheets in your report

## 8. What is still moving (re-check before your final gate)
* `tests/test_hollow_people.py`: its copier cannot load the stubs' `poses_all.js` (1.1); no `--kind`, no sweep over registered poses: nobody owns it yet; `tests/kinds/<key>.py` can run Node checks through `ctx.node` (`runs/wp31r/interface.md`).
* `fp/wp27` (a0b0cde, f134795, not yet in the preview): the galleries' repair. Settled there: every failed gate is exit 2 and a lost picture exit 1; `--review <report.json>` prints the checklist again without a browser; `--gpu auto|on|off`; the chore cell stands the wright at your first `service` row, outside the device, and without a table it only watches, arms down; the people gallery writes `review.md` + `report.json` and takes `--only chores_<caste>`; one content gate for all tools (13 boxes: hatching images, the Throatway, a unit's hands added). Still missing there: `--kinds` for people, the couch's back following `recline`. `fp/pads`: `seatGeo`'s pads become hide on ribs, maybe with other edges: run `check_fit.py` again when it lands. `fp/clip`: clearance checks for v1 kinds in `test_hollow_people.py`. `runs/halls/brief.md`: the halls' light and architecture. `fp/wp23`: chores and castes. `runs/devkit/LESSONS.md`: the running list.
