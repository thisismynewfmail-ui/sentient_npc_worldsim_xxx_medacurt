// The picture of a part, as it is: this arm, this worn, in these colours (and a head with whoever is in it looking out).  Used
// wherever a thing has an icon - a slot, the hotbar, a drag, a shop's shelf - through sprites.js setLookIcons.
import { loose } from './model.js';
import { still } from '../portrait.js';
import { setLookIcons } from '../sprites.js';

const done = new Map();
const HOLD = { torso: [2.72, 0.12, 0, 1.22], head: [2.62, 0.1, 0, 1.55], l_arm: [2.5, 0.05, 0.62, 1.16], r_arm: [3.7, 0.05, -0.62, 1.16], l_leg: [2.4, 0.05, 0.5, 1.16], r_leg: [3.8, 0.05, -0.5, 1.16] };
const SLOT = { h: 'head', t: 'torso', la: 'l_arm', ra: 'r_arm', ll: 'l_leg', rl: 'r_leg' };

export function partCanvas(look, body, px = 96, on = true) {
  const key = look + '|' + (body || '') + '|' + px + (on ? '' : '|off'); let c = done.get(key); if (c) return c;
  const it = loose(look, body, { on }); if (!it) return null;
  const s = SLOT[look.split('.')[2]] || 'torso', [yaw, pitch, roll, k] = HOLD[s] || HOLD.torso, z = it.size;
  // (as large as it goes, whichever way it is long: an arm lies across the corner of its square)
  const long = Math.abs(roll) > 0.1 ? z[1] * 0.86 : Math.max(z[1], z[0] * 1.02);
  it.group.updateMatrixWorld(true);
  c = still(it.group, { w: px, h: px, span: long * k, mid: [0, it.mid, 0], yaw, pitch, roll });
  it.dispose();
  if (done.size > 260) done.delete(done.keys().next().value);
  done.set(key, c); return c;
}

setLookIcons((inst) => partCanvas(inst.look, inst.body || null, 96, !inst.dark));
