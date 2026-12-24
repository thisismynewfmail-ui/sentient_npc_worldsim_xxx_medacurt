
---------------------------------------------------------------------------------------------------------------------

## 5. Poses: every new hold kind, joint by joint (`web/js/hollow/poses.js`)

Conventions are poses.js's (header, `poses.js:12-15`): the model faces -z; `shLZ < 0 / shRZ > 0` arms out; `shLX/shRX > 0`
forward; `shLY < 0 / shRY > 0` turned in; `el > 0` bend; `hipLX/hipRX > 0` legs forward at the hip; `kn < 0` bend; `an < 0` toes
point; `spineX/chestX > 0` torso back; `headX > 0` bows; `neckX > 0` tips back; `chestZ > 0` leans to her left; `headY > 0`
turns to her left. There is no wrist motion in person.js (`p.wrL/wrR` are set by some anims but no joint applies them):
hand motions are made with the elbow and the shoulder. `t = m.t`, `ph = m.holdPh`, `md = MODES[hold.m]`, `sg`, `sa` as
today; `slot = hold.s | 0` and `side = slot % 2 ? 1 : -1` (a neighbour to talk to, alternating along a row) are two new
consts at the top of `holdPose` (`S` is already its metres per skin pixel).

### 5.1 New helpers (module functions; `holdPose` gains an optional `out` it fills instead of allocating)

```js
const TAU = Math.PI * 2, PI2 = Math.PI / 2;
// her breath: the chest rises and falls; returns the wave (-1..1) for anything that follows it
function breathe(p, t, ph, hz, amp) { const b = Math.sin(t * hz * TAU + ph); p.chestX = (p.chestX || 0) - amp * b; p.shLX += amp * 0.3 * b; p.shRX += amp * 0.3 * b; return b; }
// how fast she breathes in a mode (Hz)
function breathHz(m) { return ({ panic: 0.45, terror: 0.5, struggle: 0.42, claustro: 0.45, plead: 0.33, doze: 0.17, dream: 0.16, limp: 0.18, faint: 0.18, calm: 0.2, haze: 0.2 })[m] || 0.25; }
// an imposed motion's envelope: up over `rise` s, held `hold` s, down over `fall` s (0 when not this kick)
function kickEnv(h, name, rise, hold, fall) { if (h.kick !== name || !(h.ka >= 0)) return 0; const a = h.ka; return a < rise ? a / rise : a < rise + hold ? 1 : Math.max(0, 1 - (a - rise - hold) / fall); }
// sitting on a floor, knees drawn up, arms round them (the origin is the floor)
function floorSit(p, B, o, px) {
  o.hipsY = px(0.07); p.hipLX = 2.05; p.hipRX = 2.0; p.knL = -2.25; p.knR = -2.3; p.anL = 0.25; p.anR = 0.25; p.hipLZ = 0.02; p.hipRZ = -0.02;
  p.shLX = 1.15; p.shRX = 1.15; p.shLY = -0.5; p.shRY = 0.5; p.shLZ = 0.06; p.shRZ = -0.06; p.elL = 1.5; p.elR = 1.5;
  p.spineX -= 0.18; p.chestX -= 0.12; p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0;
}
// lying on her back, arms at her sides, legs straight together (the berth's)
function lieBack(p, o) {
  o.lie = 1; o.headLying = true; arms(p, 0.08, 0.05);
  p.hipLX = 0; p.hipRX = 0; p.hipLZ = -0.01; p.hipRZ = 0.01; p.knL = -0.03; p.knR = -0.03; p.anL = -0.25; p.anR = -0.25;
  p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0;
}
// reclined in a couch or a throne: seated (origin the seat), the figure leaned back by holdGroupMath (RECLINE[k] or hold.rc
// about the hips); the upper legs `th` above level in the world, the lower legs `sh` below it
function recline(p, B, o, px, a, th = 0.2, sh = 0.75) { seat(p, B, o, px); p.hipLX = p.hipRX = PI2 - a + th; p.knL = p.knR = -(th + sh); o.look = false; }
// a natural stride in place from m.phase (person.js advances it by holdSpeed): amplitude A, knee lift `lift`
function walkLegs(p, m, A, lift = 0.7) {
  const w = Math.sin(m.phase || 0), wc = Math.cos(m.phase || 0);
  p.hipLX = A * w; p.hipRX = -A * w; p.knL = -Math.max(0, -wc) * lift - 0.05; p.knR = -Math.max(0, wc) * lift - 0.05;
  p.anL = Math.max(0, w) * 0.15; p.anR = Math.max(0, -w) * 0.15; p.hipLZ = -0.02; p.hipRZ = 0.02;
  p.pelvisY = 0.04 * w; p.pelvisZ = 0; p.chestY = -0.04 * w; p.spineZ = 0; return w;
}
// forearms forward along the rests of a chair (upper arm a little forward, elbow bent to lay the forearm level)
function restArms(p, fwd = 0.3, out = 0.1, el = 1.25) { p.shLX = fwd; p.shRX = fwd; p.shLY = 0; p.shRY = 0; p.shLZ = -out; p.shRZ = out; p.elL = el; p.elR = el; }
```

`holdPose` keeps its signature and adds `breathe(p, t, ph, breathHz(hold.m), 0.02)` for every new kind (the old 14 keep
theirs as they are tested today) and the mode layer after the switch as today, scaled by `HEAD[k]`.

### 5.2 `SEATS` (one table for furniture and poses; exported, read by `biomech.seatGeo` and the kinds)

| seat | surface height (m) | back angle from vertical | arm rests (height, x) | used by |
|---|---|---|---|---|
| `chair` | 0.46 | 0.08 | 0.66, +/-0.3 | consoler (bench), mimic, lexicon, murmur |
| `throne` | 0.62 | 0.06 (tall, curving in) | 0.82, +/-0.32 | lattice |
| `stool` | 0.48 | - | - | galvanic, mirrorhands (bench) |
| `bench` | 0.46 | - | - | galley (bench, feet braced on a stretcher 0.55 m ahead) |
| `seatN` | 0.48 | 0.02 (spine-plate) | plates at 0.55, +/-0.34 | ganglion |
| `couch` | 0.55 | recline `rc` 0.17..0.61 | 0.70, +/-0.33 | orrery (hinged), orchard 0.52, thorn 0.42, palate 0.35, mindseye 0.52 |
| `deep` | 0.42 | 0.45 | 0.62, +/-0.34 | lung (deep throne) |
| `bed` | 0.62 | lying | - | bellows (bolster under the knees), somnarium (cushioned head rest) |
| `trough` | 0.50 | lying | - | bloom |
| `board` | 0.62 | lying, head raised 0.35 | - | arbour (patient) |
| `hammock` | -3.4 (in the heart) | 0.26 | - | inmost |
| `capsule` | 0.42 | curled | - | throatway |

### 5.3 The new cases (in `holdPose`'s switch)

```js
case 'carousel': {   // standing on the weighing plate, her back to the cradle-plate, wrists in loose cuffs at her sides
  stand(p); arms(p, 0.16, 0.1); p.spineX += 0.03;
  const st = hold.st | 0;                                          // the station she is at (hx.st)
  if (st === 2) { const b = Math.sin(t * 0.3 * TAU + ph); p.chestX -= 0.05 * b; p.shLZ -= 0.02 * b; p.shRZ += 0.02 * b; }   // the breath horn
  if (st === 3) o.gaze = [0.7 * Math.sin(t * Math.PI), 0.05];      // the pendulum (0.5 Hz)
  if (st === 4) p.headY = (p.headY || 0) + 0.45;                   // the lantern pane at her left
  const kk = kickEnv(hold, 'start', 0.08, 0.15, 1.2);              // the startle bell behind her
  if (kk) { p.shLX += 0.3 * kk; p.shRX += 0.3 * kk; p.elL += 0.7 * kk; p.elR += 0.7 * kk; p.chestX -= 0.06 * kk; p.headX = (p.headX || 0) - 0.12 * kk; p.headY = (p.headY || 0) + 0.4 * kk; }
  if (md.talk) p.headY = (p.headY || 0) - 0.35;                    // whispering to the next cradle (on her right)
  o.look = false; o.follow = true; break;
}
case 'shelfward': {  // free in her niche: four sub-poses by mode (holdGroupMath moves her to the grille or lays her down)
  const m = hold.m;
  if (LIE_SHELF[m]) { lieBack(p, o); if (m === 'despair') { p.hipLX = 1.6; p.hipRX = 1.5; p.knL = -2.0; p.knR = -2.05; p.shLX = 1.0; p.shRX = 1.0; p.elL = 1.5; p.elR = 1.5; } }   // flat, or curled on her side
  else if (GRILLE_SHELF[m] && (m !== 'watch' || ph < 0.3 * TAU)) {  // standing at the grille, hands on the bars (3 in 10 watchers)
    stand(p); p.shLX = 1.35; p.shRX = 1.35; p.shLZ = -0.12; p.shRZ = 0.12; p.elL = 0.9; p.elR = 0.9;
    if (m === 'call' || m === 'struggle') p.elR += 0.35 * Math.max(0, Math.sin(t * 1.6 * TAU + ph));   // knocking (<= 2 Hz)
    if (m === 'talk') { p.shRZ = 0.55; p.shRX = 0.6; p.elR = 0.2; p.headY = (p.headY || 0) - 0.4; }   // a hand through the bars toward the next niche
    o.follow = true;
  } else floorSit(p, B, o, px);                                     // sitting, hugging her knees (the default)
  break;
}
case 'lavage': {     // walking on the moving floor (holdSpeed: the floor's pace), a loop at the right wrist to the rail
  walkLegs(p, m, 0.2, 0.55); arms(p, 0.07, 0.12); p.shRX = 0.22; p.shRZ = 0.14; p.elR = 0.25;
  const u = Number.isFinite(hold.u) ? hold.u : 0.5;                 // where she is along the colonnade (0 entry .. 1 exit)
  const vap = u > 0.06 && u < 0.62 ? Math.min(1, (u - 0.06) / 0.04, (0.62 - u) / 0.04) : 0;   // under the vapour arches
  p.shLX += 1.45 * vap; p.shLY -= 0.6 * vap; p.elL += 2.0 * vap;     // a forearm across her brow
  p.headX = (p.headX || 0) + 0.2 * vap - 0.1 * (u > 0.62 ? 1 : 0); // head bowed into the vapour, lifted in the warm air
  o.follow = true; o.lean = 0.03; break;
}
case 'drover': {     // walking the ring (holdSpeed: the boom's pace), the cuffed right wrist lifted toward the cord
  if (hold.sat) {                                                   // eased down: sitting on the track, legs out together
    o.hipsY = px(0.08); p.hipLX = 1.5; p.hipRX = 1.5; p.knL = -0.15; p.knR = -0.15; p.anL = 0; p.anR = 0; p.hipLZ = -0.02; p.hipRZ = 0.02;
    p.shLX = 0.45; p.shRX = 0.45; p.shLZ = -0.08; p.shRZ = 0.08; p.elL = 0.9; p.elR = 0.9; p.spineX -= 0.05; break;
  }
  const sup = !!hold.sup;                                           // at the supported arm: forearms on the padded bar
  walkLegs(p, m, sup ? 0.24 : 0.38);
  if (sup) { p.shLX = 1.05; p.shRX = 1.05; p.shLY = -0.15; p.shRY = 0.15; p.shLZ = -0.05; p.shRZ = 0.05; p.elL = 1.45; p.elR = 1.45; o.lean = 0.08; }
  else { arms(p, 0.08, 0.15); p.shRX = 0.35; p.shRZ = 0.2; p.elR = 0.3; p.shLX = -0.12 * Math.sin(m.phase || 0); o.lean = 0.03; }
  if (md.talk) p.headY = (p.headY || 0) + 0.35 * side;
  if (hold.m === 'watch' && Math.sin(t * 0.3 + ph) > 0.6) { p.headX = (p.headX || 0) - 0.3; p.headY = (p.headY || 0) - 0.3; }   // up at the light
  const kk = kickEnv(hold, 'tug', 0.1, 0.1, 0.6); if (kk) { p.shRZ += 0.25 * kk; p.shRX += 0.2 * kk; p.chestZ = (p.chestZ || 0) - 0.06 * kk; }
  o.follow = true; break;
}
case 'consoler': {   // on the bench beside the effigy (at her left); its hand over her left hand
  seat(p, B, o, px); p.shLX = 0.3; p.shLZ = -0.1; p.elL = 1.25; p.shRX = 0.35; p.shRY = 0.3; p.shRZ = 0.05; p.elR = 1.3;
  const m = hold.m;
  if (m === 'sag' || m === 'despair') { p.chestX -= 0.12; p.spineX -= 0.05; p.headX = (p.headX || 0) + 0.3; }
  else if (m === 'calm' || m === 'doze' || m === 'listen') { p.chestZ = (p.chestZ || 0) + 0.12; p.headZ = (p.headZ || 0) + 0.25; }   // leaning on it
  else if (m === 'struggle' || m === 'resist' || m === 'defiant') { p.chestY = (p.chestY || 0) - 0.35; p.headY = (p.headY || 0) - 0.6; p.shLX = 0.1; p.elL = 0.4; }   // turned away
  o.look = false; break;
}
case 'mimic': case 'lexicon': case 'murmur': {   // seated upright, wrists cuffed on the rests (murmur: in the speaking cowl)
  seat(p, B, o, px); restArms(p); p.spineX += 0.04;
  if (k === 'lexicon') { p.headX = (p.headX || 0) + 0.12; p.chestX -= 0.06; o.gaze = [0, -0.4]; o.talk = hold.m === 'silence' ? 0 : Math.max(o.talk, 0.6); }
  if (k === 'murmur') { p.headX = (p.headX || 0) + 0.1; p.chestX -= 0.05; o.talk = hold.m === 'silence' ? 0 : Math.max(o.talk, hold.m === 'speak' || hold.m === 'talk' ? 1 : 0.4); }
  if (k === 'mimic') {                                              // her face is the work: talked with, expressions shift
    o.look = false;
    if (hold.m === 'silence' || hold.m === 'defiant') { o.expr = ['neutral', 1]; o.talk = 0; }                    // a blank face
    else if (hold.m === 'resist') o.expr = [Math.sin(t * 0.7 + ph) > 0 ? 'surprised' : 'bored', 0.8];         // deliberately wrong
    else { const E = ['uneasy', 'worried', 'neutral', 'sad', 'curious']; o.expr = [E[Math.floor((t * 0.22 + ph) % E.length)], 0.5]; o.talk = 0.5; }
  }
  break;
}
case 'ignition': {   // on the pedestal, both hands resting on the waist-high globe in front
  stand(p); p.shLX = 0.62; p.shRX = 0.62; p.shLY = -0.12; p.shRY = 0.12; p.shLZ = -0.14; p.shRZ = 0.14; p.elL = 0.35; p.elR = 0.35;
  const kk = kickEnv(hold, 'jolt', 0.06, 0.12, 0.5), s2 = kickEnv(hold, 'jolt', 0.6, 0.4, 1.4);   // the arc: a start, then a sag
  p.shLX += 0.12 * kk; p.shRX += 0.12 * kk; p.elL += 0.35 * kk; p.elR += 0.35 * kk; p.chestX -= 0.06 * kk; p.headX = (p.headX || 0) - 0.2 * kk;
  p.knL -= 0.12 * s2; p.knR -= 0.12 * s2; p.headX = (p.headX || 0) + 0.2 * s2;
  o.follow = true; o.lean = 0.06; break;
}
case 'lung': {       // deep in the throne, the mask over nose and mouth, breathing with the lung
  recline(p, B, o, px, 0.45, 0.25, 0.9); restArms(p, 0.25, 0.1, 1.1); p.headX = (p.headX || 0) - 0.1;
  const strike = hold.m === 'break' || hold.m === 'panic' || hold.m === 'terror';
  if (!strike && Number.isFinite(hold.bp)) p.chestX -= 0.035 * (hold.bp * 2 - 1);                  // with the lung's phase
  else if (strike) { p.chestX -= 0.05 * Math.sin(t * 0.5 * TAU + ph); p.headX = (p.headX || 0) - 0.25; o.gaze = [0.5 * Math.sin(t * 2.3), 0]; }
  const kk = kickEnv(hold, 'stutter', 0.1, 0.2, 1.0); if (kk) p.headX = (p.headX || 0) - 0.2 * kk;
  o.lids = strike ? 1 : Math.min(o.lids, 0.5); break;
}
case 'orrery': {     // reclined on the couch (its tilt in hold.rc), arms out on the rests, inner elbows up
  recline(p, B, o, px, Number.isFinite(hold.rc) ? hold.rc : 0.45, 0.15, 0.6);
  p.shLX = 0.12; p.shRX = 0.12; p.shLZ = -0.22; p.shRZ = 0.22; p.elL = 0.15; p.elR = 0.15;
  const d = c01(hold.drn);                                          // the bowl filling: quicker breath, a shiver
  breathe(p, t, ph, 0.25 + 0.2 * d, 0.015);
  if (d > 0.6) { const q = Math.sin(t * 40 + ph) * 0.012 * d; p.elL += q; p.elR -= q; }
  if (Array.isArray(hold.gz)) o.gaze = hold.gz;                     // her eyes on the outer band
  break;
}
case 'spinneret': {  // standing, her back to the board, arms low and out on the spars
  stand(p); p.spineX += 0.03;
  const low = !!hold.rest;                                          // spars lowered: arms rest
  p.shLX = 0.12; p.shRX = 0.12; p.shLZ = low ? -0.2 : -0.38; p.shRZ = low ? 0.2 : 0.38; p.elL = low ? 0.3 : 0.12; p.elR = p.elL;
  const pump = Math.sin(t * 0.5 * TAU + ph); p.elL += 0.08 * Math.max(0, pump); p.elR += 0.08 * Math.max(0, pump);   // the pump reflex
  p.headY = (p.headY || 0) + 0.25 * Math.sin(t * 0.15 * TAU + ph);   // following the spindles
  if (md.talk) o.talk = Math.max(o.talk, 0.4);                      // whispering across the aisle
  o.follow = true; break;
}
case 'thorn': {      // reclined in the trunk-chair, arms a little out on its arms; the fever moves her
  recline(p, B, o, px, 0.42, 0.2, 0.75); p.shLX = 0.2; p.shRX = 0.2; p.shLZ = -0.2; p.shRZ = 0.2; p.elL = 0.9; p.elR = 0.9;
  const f = c01(hold.tmp);                                          // 0 at 37 C .. 1 at 38.5 C
  if (f > 0.4) { const q = Math.sin(t * 38 + ph) * 0.015 * f; p.elL += q; p.elR -= q; p.chestX -= q * 0.4; }   // a fine tremor
  if (f > 0.55) p.headY = (p.headY || 0) + 0.3 * Math.sin(t * 0.12 * TAU + ph);                    // restless
  if (f > 0.6) { o.talk = Math.max(o.talk, 0.3); o.lids = Math.min(o.lids, 0.4); }                 // murmuring, half asleep
  break;
}
case 'bellows': case 'bloom': case 'somnarium': {   // lying on her back
  lieBack(p, o);
  if (k === 'bellows') { p.hipLX = 0.25; p.hipRX = 0.25; p.knL = -0.45; p.knR = -0.45; p.shLZ = -0.12; p.shRZ = 0.12; o.gaze = [0, 0.6]; }   // the bolster; eyes on the flasks
  if (k === 'bloom') { p.shLZ = -0.15; p.shRZ = 0.15; const a = c01(hold.ach) * Math.max(0, Math.sin(t * 0.1 * TAU + ph)); p.knL -= 0.12 * a; p.knR -= 0.12 * a; p.hipLX += 0.05 * a; p.hipRX += 0.05 * a; o.gaze = [0, 0.7]; }
  if (k === 'somnarium') { p.shLZ = -0.06; p.shRZ = 0.06; p.neckX = 0.08; if (hold.m !== 'watch') o.lids = 0;
    const turn = Math.sin(t * 0.007 * TAU + ph * 3); if (Math.abs(turn) > 0.7) p.headY = (p.headY || 0) + 0.3 * Math.sign(turn); }   // a sleeper's slow shift
  break;
}
case 'orchard': {    // reclined at 30 degrees facing the tree, forearms in cuffs, the line in her left forearm
  recline(p, B, o, px, 0.52, 0.2, 0.7); restArms(p, 0.35, 0.12, 1.05);
  if (md.talk) p.headY = (p.headY || 0) + 0.4 * side;
  if (Math.sin(t * TAU / 47 + ph) > 0.93) { p.shRX = 0.7; p.shRY = 0.55; p.elR = 1.7; }           // her hand going to the line, drawn back
  break;
}
case 'arbour': {     // the patient: lying on the sloped board (holdGroupMath raises her head), the hurt limb still in the cage
  lieBack(p, o); const L = hold.lim | 0;                            // 1 L forearm, 2 R forearm, 3 L shin, 4 R shin
  if (L === 1) { p.shLZ = -0.18; p.elL = 0.08; } if (L === 2) { p.shRZ = 0.18; p.elR = 0.08; }
  if (L !== 2) { p.shRZ = 0.25; p.elR = 0.35; }                     // her free hand at the board's edge
  breathe(p, t, ph, 0.45 - 0.2 * c01(hold.u), 0.03);                // hard breathing that slows as the bone knits
  p.headY = (p.headY || 0) + (L === 1 || L === 3 ? 0.35 : -0.35); o.lids = Math.min(o.lids, 0.5);
  break;
}
case 'healer': {     // the captive healer, standing at the board, both hands at work over the limb
  stand(p); p.shLX = 0.95; p.shRX = 0.95; p.shLY = -0.18; p.shRY = 0.18; p.shLZ = -0.05; p.shRZ = 0.05; p.elL = 1.15; p.elR = 1.15;
  const a = Math.sin(t * 0.8 * TAU + ph); p.shLX += 0.04 * a; p.shRX -= 0.04 * a; p.elL += 0.06 * a; p.elR -= 0.06 * a;
  p.headX = (p.headX || 0) + 0.45; o.lean = 0.12; o.follow = true; break;
}
case 'inmost': {     // in the membrane hammock, arms at her sides, wrists in pulse-cuffs; holding calm, or not
  recline(p, B, o, px, 0.26, 0.1, 0.35); p.shLX = 0.05; p.shRX = 0.05; p.shLZ = -0.1; p.shRZ = 0.1; p.elL = 0.15; p.elR = 0.15;
  if (hold.m === 'calm' || hold.m === 'endure') { o.lids = 0; o.talk = Math.max(o.talk, 0.25); }   // eyes closed, lips moving
  else if (hold.m === 'panic' || hold.m === 'watch') p.headY = (p.headY || 0) + 0.3 * Math.sin(t * 0.2 * TAU + ph);
  break;
}
case 'lattice': {    // on the tall throne facing the ring, a filament net on her hair; eyes open, unfocused
  seat(p, B, o, px); restArms(p, 0.3, 0.1, 1.25); p.spineX += 0.06;
  const sac = Math.floor(t * 1.25 + ph);                            // a saccade every 0.8 s (deterministic)
  o.gaze = [((sac * 7919) % 13) / 13 * 0.5 - 0.25, ((sac * 104729) % 11) / 11 * 0.3 - 0.15];
  o.lids = Math.min(o.lids, 0.9); o.talk = Math.max(o.talk, 0.3);   // lips moving silently
  p.headX = (p.headX || 0) + 0.05 * Math.sin(t * 0.4 * TAU + ph);  // a slight nodding rhythm
  if (md.talk) p.headY = (p.headY || 0) + 0.35 * side;
  o.look = false; break;
}
case 'galvanic': {   // on the stool in the half-shell, forearms forward in the troughs, palms on the plates
  seat(p, B, o, px); p.shLX = 0.8; p.shRX = 0.8; p.shLZ = -0.06; p.shRZ = 0.06; p.elL = 0.85; p.elR = 0.85;
  const kk = kickEnv(hold, 'fasc', 0.05, 0.05, 0.25); if (kk) { p.shRZ += 0.06 * kk; p.chestX -= 0.03 * kk; }   // a fasciculation
  const d = c01(hold.drn); p.chestX -= 0.15 * d; p.headX = (p.headX || 0) + 0.3 * d;                  // the slow slump
  if (md.talk) p.headY = (p.headY || 0) + 0.35 * side;
  break;
}
case 'stepmill': {   // climbing in place in her stall, hands on the rail in soft loops
  const w = Math.sin(m.phase || 0), wc = Math.cos(m.phase || 0);
  p.hipLX = 0.35 + 0.35 * w; p.hipRX = 0.35 - 0.35 * w; p.knL = -0.25 - 0.75 * Math.max(0, -wc); p.knR = -0.25 - 0.75 * Math.max(0, wc);
  p.anL = 0.1; p.anR = 0.1; p.hipLZ = -0.02; p.hipRZ = 0.02; p.pelvisY = 0; p.pelvisZ = 0; p.chestY = 0; p.spineZ = 0;
  p.shLX = 0.95; p.shRX = 0.95; p.shLZ = -0.1; p.shRZ = 0.1; p.elL = 0.85; p.elR = 0.85;
  p.headX = (p.headX || 0) + 0.2; o.lean = 0.12; o.follow = true; break;
}
case 'galley': {     // rowing on the bench, facing aft; the stroke phase from the oars (hold.u: 0 catch .. 0.45 finish .. 1)
  seat(p, B, o, px); p.hipLX = 1.35; p.hipRX = 1.35; p.knL = -1.15; p.knR = -1.15;
  if (hold.ship || sa > 0.7) { p.chestX -= 0.5; p.headX = (p.headX || 0) + 0.6; p.shLX = 0.9; p.shRX = 0.9; p.elL = 0.4; p.elR = 0.4; break; }   // slumped over the oar
  const u = Number.isFinite(hold.u) ? hold.u : (t * 0.4) % 1;
  const d = u < 0.45 ? u / 0.45 : 1 - (u - 0.45) / 0.55, e = d * d * (3 - 2 * d);      // 0 at the catch, 1 at the finish
  p.chestX += -0.32 + 0.44 * e; p.spineX += -0.18 + 0.23 * e;
  p.shLX = 1.45 - 0.9 * e; p.shRX = p.shLX; p.elL = 0.15 + 1.5 * e; p.elR = p.elL; p.shLZ = -0.12; p.shRZ = 0.12;
  p.knL += 0.1 * e; p.knR += 0.1 * e;                               // the legs drive
  if (hold.m === 'resist') { p.elL = 0.1; p.elR = 0.1; }            // arms rigid (the crown answers)
  p.headX = (p.headX || 0) + 0.2; break;
}
case 'yoke': {       // at the beam's end facing her partner, the jawbone bar across her shoulders, hands on its grips
  stand(p); p.shLX = 1.7; p.shRX = 1.7; p.shLZ = -0.22; p.shRZ = 0.22; p.elL = 2.0; p.elR = 2.0;
  const u = Number.isFinite(hold.u) ? hold.u : 0.5;                 // 1 = her end down
  const amp = hold.car === slot + 1 ? 1.2 : 1;                         // carrying for both: heavier
  const rest = hold.car && hold.car !== slot + 1;                      // the other carries: she stands slumped
  const b = rest ? 0.3 : u * amp;
  p.knL = -0.05 - 0.4 * b; p.knR = p.knL; p.hipLX = 0.25 * b; p.hipRX = p.hipLX; p.anL = 0.1 * b; p.anR = p.anL; o.lean = 0.05 * b;
  if (rest) { p.elL = 1.7; p.elR = 1.7; p.headX = (p.headX || 0) + 0.4; }
  o.follow = true; break;
}
case 'palate': {     // reclined in the fold of the gut, head back on a rest, forearms in shallow troughs
  recline(p, B, o, px, 0.35, 0.2, 0.75); p.shLX = 0.42; p.shRX = 0.42; p.shLZ = -0.08; p.shRZ = 0.08; p.elL = 0.95; p.elR = 0.95;
  p.headX = (p.headX || 0) - 0.25; p.neckX = 0.1;
  const cup = !!hold.cup, refuse = hold.m === 'resist' || hold.m === 'defiant' || hold.m === 'struggle';
  if (cup && refuse) { p.headY = (p.headY || 0) + 0.55; o.expr = ['disgusted', 0.6]; }             // she turns her face away
  else if (cup) { p.headX = (p.headX || 0) + 0.1; o.talk = 0.2; }                                    // a mouthful from the cup
  if (hold.u > 0.5) { o.lids = 0.2; o.expr = ['sad', 0.5]; }                                       // the taste of home (hx.u = home batch)
  break;
}
case 'mindseye': {   // reclined facing the slab, wrists cuffed, whiskers at her temples
  recline(p, B, o, px, 0.52, 0.2, 0.75); restArms(p, 0.35, 0.1, 1.1);
  o.gaze = [0.12 * Math.sin(t * 0.9 + ph), 0.25]; o.lids = hold.m === 'doze' ? 0.3 : Math.min(o.lids, 0.85); break;
}
case 'mirrorhands': {   // on the bench, forearms forward into the glass sleeves, her trade's motions on nothing
  seat(p, B, o, px); p.shLX = 1.0; p.shRX = 1.0; p.shLZ = -0.07; p.shRZ = 0.07; p.elL = 0.5; p.elR = 0.5; p.headX = (p.headX || 0) + 0.25;
  const sk = hold.sk | 0, a = t + ph;
  if (sk === 0) { p.shLY = 0.12 * Math.sin(a * 1.1 * TAU); p.shRY = -p.shLY; p.elL += 0.08 * Math.cos(a * 1.1 * TAU); }   // weaving
  else if (sk === 1) { p.elR += 0.22 * ((a * 0.7) % 1); p.elL = 0.6; }                                                       // carving: strokes toward her
  else if (sk === 2) { const k2 = Math.sin(a * 0.6 * TAU); p.shLX += 0.12 * k2; p.shRX += 0.12 * k2; p.elL -= 0.15 * k2; p.elR -= 0.15 * k2; }   // kneading
  else if (sk === 3) { p.shRY = 0.08 * Math.sin(a * TAU); p.elR += 0.08 * Math.cos(a * TAU); p.elL = 0.7; p.shLY = -0.15; }   // stitching
  else if (sk === 4) { const k2 = Math.sin(a * 0.35 * TAU); p.elL += 0.05 * k2; p.elR -= 0.05 * k2; p.shLY = -0.1; p.shRY = 0.1; }   // setting a bone
  else { p.elR += 0.06 * Math.abs(Math.sin(a * 1.4 * TAU)); p.shRY = 0.1; p.elL = 1.0; p.shLY = -0.2; }                     // strings
  if (hold.m === 'resist' && Math.sin(t * 0.4 + ph) > 0.8) { p.elL += 0.15; p.elR -= 0.15; }   // her quiet errors
  break;
}
case 'throatway': {  // curled in the padded capsule, knees drawn up, arms round them
  floorSit(p, B, o, px); p.hipLX = 2.05; p.hipRX = 2.05; p.knL = -2.3; p.knR = -2.3; p.spineX -= 0.08; p.chestX -= 0.13; p.headX = (p.headX || 0) + 0.5;
  const L = kickEnv(hold, 'launch', 0.1, 0.6, 1.0), sh = L || (hold.m === 'panic' || hold.m === 'terror' ? 1 : 0);
  if (L) p.chestX += 0.12 * Math.sin(hold.ka * 4.0) * L;            // rocked at the launch
  if (sh) { p.shLX = 1.8; p.shRX = 1.8; p.elL = 2.3; p.elR = 2.3; p.shLY = -0.3; p.shRY = 0.3; }      // arms over her head
  if (hold.u > 0.5) { p.hipLX = 1.6; p.hipRX = 1.6; p.knL = -1.6; p.knR = -1.6; p.headX = (p.headX || 0) - 0.4; }   // opened: uncurling
  o.look = false; break;
}
case 'vigil': {      // standing in the glass, wrists in soft bands at her sides, a ribbed rest at her neck
  if (hold.perch) { seat(p, B, o, px); o.hipsY = B.legLen * 0.82; p.hipLX = 0.55; p.hipRX = 0.55; p.knL = -0.55; p.knR = -0.55; }   // half-sitting on the perch
  else { stand(p); p.pelvisZ = 0.03 * Math.sin(t * 0.08 * TAU + ph); }                            // small weight shifts
  arms(p, 0.06, 0.08);
  if (hold.m === 'watch') p.headY = (p.headY || 0) + 0.22 * Math.sin(t * 0.13 * TAU + ph);      // scanning as shapes pass
  if (hold.m === 'shield' || hold.m === 'silence') { p.headX = (p.headX || 0) + 0.35; o.lids = 0.1; }   // eyes averted (hood, or her choice)
  else o.lids = Math.min(o.lids, 0.6);                              // narrowed against her own light
  if (Array.isArray(hold.gz)) o.gaze = hold.gz;                     // a slide of the eyes (guiding)
  o.follow = !hold.perch; o.look = false; break;
}
case 'ganglion': {   // in the narrow seat against the spine-plate, palms flat on the two plates at her sides
  seat(p, B, o, px); p.spineX += 0.04; p.shLX = 0.2; p.shRX = 0.2; p.shLZ = -0.3; p.shRZ = 0.3; p.elL = 0.45; p.elR = 0.45;
  const g = kickEnv(hold, 'sig', 0.04, 0.04, 0.12); if (g) p.headY = (p.headY || 0) + 0.06 * g * (Math.sin(hold.ka * 50) > 0 ? 1 : -1);
  const sc = kickEnv(hold, 'scream', 0.15, 2.0, 0.8);
  if (sc) { p.headX = (p.headX || 0) - 0.45 * sc; p.neckX = 0.25 * sc; o.expr = ['scared', sc]; o.talk = sc; }
  o.lids = sc ? 1 : Math.min(o.lids, 0.4); o.gaze = [0.1 * Math.sin(t * 7 + ph), 0]; o.talk = Math.max(o.talk, 0.3); o.look = false; break;
}
```

`LIE_SHELF = {doze, limp, faint, dream, haze, drift, despair}`; `GRILLE_SHELF = {talk, plead, call, defiant, struggle,
panic, terror, watch}` (watch: on 3 in 10 women, by her own phase `ph`, else sitting).

### 5.4 The tables round the switch

* `HOLD_KINDS` += the 31 keys above (`carousel shelfward lavage drover consoler mimic lexicon ignition lung orrery spinneret
  thorn bellows bloom orchard arbour healer inmost lattice murmur galvanic stepmill galley yoke palate somnarium mindseye
  mirrorhands throatway vigil ganglion`).
* `HEAD` += `{lung .5, orrery .7, thorn .8, bellows .6, bloom .6, orchard .9, arbour .6, inmost .5, lattice .6, murmur .6,
  mimic .6, mindseye .5, palate .8, somnarium .5, vigil .5, ganglion .5, throatway .7}`.
* `holdLying(hold)`: berth, cradle (as today), bellows, bloom, somnarium, arbour; shelfward when `hold.m` is in
  `LIE_SHELF`. `entities.js:856` and `game.js:576` call `holdLying` instead of their own copies (one rule, three users).
* `RECLINE = {lung .45, thorn .42, orchard .52, inmost .26, palate .35, mindseye .52, orrery .45}` (`hold.rc` wins);
  `holdGroupMath(m, hold, out)` returns `{rx, rz, pivot, ox, oy, oz}`: today's cradle and sling cases; RECLINE kinds `rx`
  about the hips' height (`pivot = (px(0.04) + B.legD * 0.3) * s`); `arbour` `rx = 0.35` about `(B.hipsD/2 + B.hipsZ +
  0.1) * s` (the lying body's hips: raises her head 20 degrees); `shelfward` on the grille modes `oz = -0.55` (toward the
  grille), on `despair` `rz = 1.45` (on her side, like the cradle) - eased by the same `1 - exp(-4 dt)`; `holdGroup`
  applies it to `m.group` and puts everything back on a null hold (exact zeros, as tested).
* `holdSpeed(hold)`: wheel (as today); `lavage` `hold.sp ?? 0.25`; `drover` `hold.sp ?? 0.9` (0 when `sat`); `stepmill`
  `hold.sp ?? 0.45`; `shelfward` 0.5 while `|m.holdTurn.oz - target| > 0.05` (a few steps to the grille), else null;
  everything else null.

### 5.5 The neutral envelope (G9; `test_hollow_people.py`, every kind x every one of the 32 modes x sg, sa in {0, 1})

| measure | allowed | why |
|---|---|---|
| `hipLZ`, `hipRZ` | within +/-0.08; `hipLZ - hipRZ` >= -0.16 | legs together |
| `hipLX`, `hipRX` | -0.6 .. 2.4; `abs(hipLX - hipRX)` <= 0.9 | strides, seats, knees drawn up only |
| `knL`, `knR` | -2.45 .. 0.05 | |
| `shLZ` / `shRZ` | -0.7 .. 0.2 / -0.2 .. 0.7 | arms never wide |
| `shLX`, `shRX` | -0.6 .. 2.6 | arms forward or up in front (bars, grips, a brow) |
| `spineX + chestX + lean` | >= -0.75 | never bent over (the Galley's catch is -0.55) |
| `lie` | 0 or 1 only for the lying kinds (and shelfward's lying modes) | |
| group turn | `rx` 0..0.65, `abs(rz)` <= 1.6 only for the curled kinds | |
| `lie = 1` | `hipLX, hipRX` <= 1.7 and the hip abduction rule above | no spread legs lying |
| every value | finite; unknown kinds and modes stand still (as today) | |

**Verified.** The helpers of 5.1 and the cases of 5.3, exactly as written here, were patched into a scratch copy of the
wave-0 `poses.js` (`sys/client/proto/poses_proto.mjs`; nothing written to the repository) and evaluated 215 160 times with
`node` (`proto/envelope.mjs`): every new kind x the 32 modes and an unknown one x `sg`, `sa` in {0, 1} x the kind's device
extras (stations, phases, recline angles, trades, fever, carrier, perch, cup, limb, drain) x its kicks at six ages x nine
times. Every target is finite and inside the envelope of 5.5; no non-lying kind lies. `proto/sample.mjs` prints sample
joints (the Lung reclined with hips at 1.37 rad and knees at -1.15; the Galley's catch at a forward lean of -0.5 and its
finish at +0.17; the Yoke's knees at -0.45 with her end down; the Throatway curl at hips 2.05 and knees -2.3).
