// The Reckoning Lattice's pose (CLIENT 5.3): on the tall throne facing the ring, forearms in the cuffs, eyes open and unfocused.
// DRAFT: never run (runs/devkit/demo/look/check_pose.py is the gate).  C: m mode, s hold state, k quality, B body, t, ph, md mode record.
import { registerPose, seat, restArms, TAU } from './poses.js';

function pose(p, o, C) {
  const t = C.t, ph = C.ph, md = C.md;
  seat(p, C.B, o, C.px); restArms(p, 0.3, 0.1, 1.25);
  p.spineX += 0.06;
  const sac = Math.floor(t * 1.25 + ph);                                   // a saccade every 0.8 s: she reads what is not there
  if (o.gaze) { o.gaze[0] = ((sac * 7919) % 13) / 13 * 0.5 - 0.25; o.gaze[1] = ((sac * 104729) % 11) / 11 * 0.3 - 0.15; }   // (?) is o.gaze an array here?
  if (o.lids > 0.9) o.lids = 0.9;
  if (!(o.talk > 0.3)) o.talk = 0.3;                                       // lips moving, no sound
  p.headX = (p.headX || 0) + 0.05 * Math.sin(t * 0.4 * TAU + ph);          // the slight nod of someone counting
  if (md && md.talk) p.headY = (p.headY || 0) + 0.35 * (C.side || 1);      // turned to her neighbour
  if (C.m === 'strain') { p.headX += 0.14; o.lids = 0.45; }                // the ache: her head sinks, her eyes narrow
  o.look = false;
}
registerPose('lattice', { pose, head: 0.6, seat: 'throne', origin: 'seat',
  gallery: [{ seat: 'throne', hold: { m: 'reckon' }, label: 'reckoning' }, { seat: 'throne', hold: { m: 'collude' }, label: 'colluding' },
    { seat: 'throne', hold: { m: 'strain' }, label: 'her head aches' }] });
