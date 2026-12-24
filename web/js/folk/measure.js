// A person's measures, in skin pixels, out of their genes, their age and their body form (sentient/life/genome.py).
//
// The figure is a blocky one: four heads high, a square head, narrow shoulders, slight arms that hang a little out from the sides,
// a short trunk drawn in at the waist, hips and thighs that carry the weight of it, long straight legs. Within that everybody is themselves: each gene moves
// the measure it is named for, one way, and by enough to be seen (tests/test_people_client.py holds it to that):
//
//   shoulders, waist, hips, bust, thighs, neck, leg_ratio   the trunk and the limbs          height (app.h)   the whole
//   build (muscle), fat (app.fat)                           how much there is on all of it   form             the frame it is on
//   face_w, jaw, chin, cheek                                the head's own shape (the face's other genes: face.js)
//
// Forms, as the genes give them (genome.py body_form), inherited:
//   classic    broad arms (4 px on a skin), a straight strong frame       skinny     fine-boned, long and narrow everywhere
//   slim       narrow arms (3 px), the usual woman's build                sturdy     thickset: a deep chest, short strong limbs
//   thin_skin  the "thin skin" figure: narrow arms and ribs, a small waist, full hips over legs that taper to the ankle
// A child has a child's body whatever the genes will make of it: a large head, short limbs, straight sides.
//
// The names are person.js _measure's, which the arsenal, the devices and the falls reckon with (weapons/, hollow/).
import { clamp, lerp } from '../util.js';

const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

// [chest w, d, waist w, d, hips w, d, rear, arm w, d, thigh, knee, calf, ankle]
const F = {
  classic: [5.9, 3.4, 5.5, 3.2, 8.0, 3.9, 0.6, 2.4, 3.0, 3.95, 3.25, 3.25, 3.1],
  slim: [5.4, 3.2, 5.0, 2.9, 7.8, 3.75, 0.7, 1.95, 2.7, 3.85, 3.05, 3.05, 2.9],
  skinny: [5.1, 3.0, 4.6, 2.7, 7.1, 3.4, 0.5, 1.8, 2.5, 3.5, 2.8, 2.8, 2.65],
  thin_skin: [5.3, 3.2, 4.8, 2.9, 8.35, 3.9, 0.95, 1.9, 2.65, 4.15, 3.1, 3.1, 2.95],
  sturdy: [6.7, 4.0, 6.5, 3.8, 8.8, 4.5, 0.7, 2.9, 3.4, 4.4, 3.7, 3.7, 3.5],
};
const M = {
  classic: [7.0, 3.7, 6.3, 3.5, 6.6, 3.7, 0.3, 2.65, 3.3, 3.35, 3.1, 3.15, 3.0],
  slim: [6.4, 3.5, 5.8, 3.2, 6.1, 3.4, 0.26, 2.3, 3.0, 3.1, 2.9, 2.95, 2.85],
  skinny: [5.8, 3.2, 5.2, 2.9, 5.6, 3.1, 0.2, 2.0, 2.7, 2.8, 2.6, 2.6, 2.5],
  thin_skin: [6.1, 3.4, 5.4, 3.1, 6.4, 3.6, 0.45, 2.15, 2.9, 3.25, 2.95, 2.95, 2.8],
  sturdy: [7.8, 4.4, 7.3, 4.2, 7.4, 4.3, 0.42, 3.2, 3.8, 3.75, 3.5, 3.5, 3.4],
};
export const FORMS = Object.keys(F);
const K = [5.6, 3.5, 5.5, 3.4, 5.8, 3.5, 0.14, 2.5, 2.9, 2.85, 2.7, 2.7, 2.65];       // a small child

// the option that steps everyone down one form (Settings: Skinnier bodies)
const DOWN = { sturdy: 'classic', classic: 'slim', slim: 'skinny', thin_skin: 'slim', skinny: 'skinny' };

export function measure(app, opts = {}) {
  const age = app.age ?? 30, sex = app.sex;
  const grow = Math.pow(clamp(age / 18), 0.85);
  const fem = sex === 'f' ? sstep(11, 18, age) : 0, masc = sex === 'm' ? sstep(12, 19, age) : 0;
  const adultF = sex === 'f' ? sstep(14.5, 18, age) : 0, old = clamp((age - 58) / 30);
  let form = F[app.form] ? app.form : (sex === 'f' ? 'slim' : 'classic');
  if (opts.skinny) form = DOWN[form];
  const g = app.face || {}, G = (k, lo = -1.5, hi = 1.5) => clamp(g[k] || 0, lo, hi);
  const fat = clamp(app.fat ?? 0.22, 0.05, 0.6) - (sex === 'f' ? 0.26 : 0.18), build = clamp(app.build || 0, -1.5, 1.5);
  const soft = Math.max(0, fat), lean = Math.max(0, -fat);
  // the grown body, then as far along the way to it as they are
  const hipsG = G('hips', -1.2, 1.9), waistG = G('waist', -1.2, 1.7), thighG = G('thighs', -1.2, 1.6), shG = G('shoulders', -1.4, 1.6), man = sex === 'm' ? 1 : 0;
  let [cw, cd, ww, wd, hw, hd, rear, aw, ad, th, kn, cf, an] = (man ? M : F)[form];
  cw += shG * (man ? 0.42 : 0.24) + build * (man ? 0.3 : 0.1) + soft * 2.4 - lean * 1.1;
  cd += build * (man ? 0.18 : 0.04) + soft * 3.0 - lean * 0.8;
  ww += -waistG * 0.27 + soft * 5.0 - lean * 1.3 + build * 0.1;
  wd += -waistG * 0.12 + soft * 5.8 - lean * 0.8;
  hw += soft * 3.4 - lean * 0.9; const hipK = hipsG * (man ? 0.2 : 0.34) * grow;
  hd += hipsG * (man ? 0.05 : 0.1) + soft * 2.8 - lean * 0.5;
  rear += hipsG * 0.13 + thighG * 0.06 + soft * 0.6 - lean * 0.35;
  aw += soft * 1.9 - lean * 0.45 + build * (man ? 0.2 : 0.06); ad += soft * 1.8 - lean * 0.6 + build * (man ? 0.16 : 0.05);
  th += thighG * 0.21 + soft * 2.3 - lean * 0.75 + build * 0.06; kn += thighG * 0.05 + soft * 1.2 - lean * 0.38; cf += soft * 1.3 - lean * 0.38 + build * 0.07; an += soft * 0.65 - lean * 0.18;
  // the waist never as wide as the ribs unless they are heavy; the old lose the shape of it, and some of the flesh
  ww = Math.max(ww, cw * 0.66); ww = lerp(ww, Math.max(ww, cw * 0.86), old * 0.6); aw -= old * 0.18; th -= old * 0.22; rear *= 1 - old * 0.5;
  [cw, cd, ww, wd, hw, hd, rear, aw, ad, th, kn, cf, an] = [cw, cd, ww, wd, hw, hd, Math.max(0.05, rear), aw, ad, th, kn, cf, an].map((v, i) => lerp(K[i], v, grow));
  // heights: the trunk, the legs (a gene of their own), the arms after the trunk
  const long = { sturdy: 0.95, skinny: 1.05 }[form] || 1, legs = lerp(5.9, man ? 14.0 : 14.2, grow) * lerp(1, long, grow) * (1 + G('leg_ratio') * 0.04 * grow);
  const trunk = lerp(6.9, man ? 10.2 : 9.5, grow), k = trunk, arm = lerp(0.66, 1, grow) * lerp(1, long, grow) * (man ? 1.05 : 1);
  const neckH = lerp(0.12, man ? 0.42 : 0.34, grow) * (1 + G('neck') * 0.8 * grow), neckW = lerp(2.9, man ? 3.7 : 2.9, grow) + build * 0.12 * masc + soft * 1.3 - G('neck') * 0.08;
  const gap = fem * clamp((form === 'skinny' ? 0.46 : form === 'thin_skin' ? 0.1 : 0.24) - soft * 1.6 - thighG * 0.12, 0.02, 0.6) + (1 - fem) * 0.06;
  hw = Math.max(hw, th * 2 + gap - 0.5 * fem - (man ? 0.24 * grow : 0)) + hipK;                  // (as wide as the legs under them, at the least - and then what the gene makes of it)
  const bust = adultF * clamp(0.95 + G('bust', -1.5, 1.7) * 0.32 + soft * 0.6 - (form === 'skinny' ? 0.2 : 0), 0.35, 1.55);
  const B = {
    age, grow, child: grow, fem, masc, adultF, old, form, slimTex: form !== 'classic' && form !== 'sturdy', sex, fat, soft, build,
    chestW: cw, chestD: cd, chestH: 0.53 * k, waistW: ww, waistD: wd, waistH: 0.18 * k, hipsW: hw, hipsD: hd, hipsH: 0.29 * k, hipsZ: rear * 0.28, rear,
    bust, pec: masc * clamp(0.14 + build * 0.13 + soft * 0.5, 0.04, 0.6), belly: soft * 2.4 * (man ? 1.15 : 0.8) + old * 0.12 + (1 - grow) * 0.22,
    armW: aw, armD: ad, upperArm: 5.0 * arm, lowerArm: 4.6 * arm, grip: 1.05,
    legW: th, legD: th * 0.98, kneeW: kn, shinW: cf, shinD: cf * 1.06, ankleW: an, thighLen: legs * 0.48, shinLen: legs * 0.52, gap,
    head: 8, neckH, neckW,
  };
  B.kneeX = -Math.max(0, th - kn) * 0.31;                              // (the leg narrows on its outer side: the knees stand in under the hips)
  B.legX = th / 2 + gap / 2; B.legLen = B.thighLen + B.shinLen; B.torsoH = B.chestH + B.waistH + B.hipsH;
  B.total = B.legLen + B.torsoH + B.neckH + B.head;
  // the head: its breadth, its cheeks, how far the jaw is drawn in, the chin's own width and how far it stands forward
  B.headW = 8 * (1 + G('face_w') * 0.024); B.cheekW = B.headW * (1 + G('cheek') * 0.012);
  B.chinW = clamp(B.headW * 0.985 + G('jaw') * 0.24 * lerp(0.4, 1, grow) + soft * 0.5 + (man ? 0.05 : -0.03), 6.9, 8.5); B.chinZ = G('chin') * 0.16 + (man ? 0.05 : 0);
  B.foot = lerp(3.3, man ? 4.6 : 4.2, grow) + (an - 3.1) * 0.6;
  return B;
}
