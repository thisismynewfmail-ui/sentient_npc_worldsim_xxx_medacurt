// The yard machines: twenty frames with one job each, put together out of what was left over - and twelve more that only the great works of a metropolis has (frames3.js).
import { Rig, RIB } from './yard.js';
import { FRAMES1 } from './frames1.js';
import { FRAMES2 } from './frames2.js';
import { FRAMES3 } from './frames3.js';
const FORMS = { ...FRAMES1, ...FRAMES2, ...FRAMES3 };
export const FORM_KEYS = Object.keys(FORMS);
const WAS = { stork: 'gibbet', panecrab: 'glazier' };

// a frame of its own kind, as torso.js wants a torso
export function errandTorso(S) {
  const R = new Rig(S), o = (FORMS[S.d.form] || FORMS[WAS[S.d.form]] || FORMS.gibbet)(S, R), C = S.J('chest'), y = o.chestH;
  // (the post the collar is on: down into whatever it stands on)
  C.lathe([[y + 0.2, 0.78], [-0.7, 0.9]], RIB(S.f.d, 0.5), { seg: 10 }); C.lathe([[-0.1, 1.25], [-0.6, 1.35]], S.f.j, { seg: 10, cap: true });
  return { tracked: true, errand: true, rig: R.list, go: o.go, lift: o.lift || 0, frame: o.view, high: o.high || 0, hipsH: o.hipsH, waistH: 0, chestH: o.chestH, neckH: 0.5, collar: 0.95, neckR: 0.8, chestW: 4, chestD: 3, waistW: 4, waistD: 3, hipsW: 6, hipsD: 6, hipsZ: 0, bust: 0,
    sh: o.sh || [2.5, 0, 0], hip: [1.5, 0], post: o.post || [0, 0], spin: [], prof: null };
}

