// The hands: the plain end of the arm, until something is asked of them: then the fingers fold in two places and a thumb comes
// out of the block to meet them. They close on what is held, make a fist in a rage, stand open in a fright, lie flat in prayer.
//
// [fingers' curl, the tips' curl, thumb across 0..1, the wrist: in towards the palm, forward] for each hand.
import { clamp, lerp } from '../util.js';

const REST = [0, 0, 0, 0, 0], FIST = [1.35, 1.5, 1, 0, 0], OPEN = [0, 0, 0.35, -0.08, 0], FLAT = [0.0, 0.02, 0.15, 0.02, 0], GRIP = [1.05, 1.15, 0.85, 0, 0], CUP = [0.3, 0.3, 0.3, 0.2, 0], POINT = [0.5, 1.2, 0.8, 0, 0], CLAW = [0.35, 0.95, 0.3, -0.25, 0], LIMP = [0.18, 0.2, 0, 0.2, 0];
const DO = {
  wave: [REST, OPEN], cheer: [OPEN, OPEN], clap: [FLAT, FLAT], pray: [FLAT, FLAT], beg: [CUP, CUP], rage: [FIST, FIST], fight_stance: [FIST, FIST], cry: [FLAT, FLAT], despair: [OPEN, OPEN], embrace: [CUP, CUP], talk: [REST, CUP], lecture: [REST, OPEN], preach: [CUP, OPEN], hammer: [REST, GRIP], chop: [GRIP, GRIP], mine: [GRIP, GRIP], build: [CUP, GRIP], saw: [CUP, GRIP], farm: [CLAW, CLAW],
  knead: [CUP, CUP], press: [FLAT, FLAT], wash: [CUP, CUP], sew: [CUP, GRIP], weave: [CUP, CUP], write: [FLAT, GRIP], type: [CLAW, CLAW], examine: [CUP, CUP], play_music: [CLAW, CLAW], eat: [CUP, GRIP], drink: [REST, GRIP], pickup: [OPEN, CLAW], dance: [CUP, CUP], jump: [OPEN, OPEN], climb: [GRIP, GRIP], crawl: [OPEN, OPEN], swim: [FLAT, FLAT], phone: [REST, GRIP], point: [REST, POINT], salute: [FLAT, FLAT], run: [CUP, CUP],
};
const POSE = { hands_on_hips: [CUP, CUP], hand_on_hip: [CUP, REST], arms_crossed: [CUP, CUP], arms_behind_back: [CUP, GRIP], hands_clasped: [CUP, CUP], thinking: [CUP, CUP], hair_tuck: [REST, CLAW], shy: [CUP, CUP], cower: [OPEN, OPEN], hands_on_counter: [FLAT, FLAT], wave: [REST, OPEN], hug_self: [CUP, CUP], hands_to_fire: [OPEN, OPEN], dragged: [GRIP, GRIP], collar_tug: [GRIP, GRIP], hand_on_belly: [CUP, FLAT], stretch: [OPEN, OPEN], cover_body: [FLAT, FLAT], bow: [FLAT, FLAT] };

export function handPose(m, dt, s) {
  const H = m._hand || (m._hand = { L: [...REST], R: [...REST] }), j = m.j, em = s.em ? s.em[0] : null, ek = s.em ? s.em[1] : 0, W = m.ways && m.ways.hand;
  let L = REST, R = REST;
  if (s.dead || s.uncon || s.sleep) L = R = LIMP;
  else {
    const d = DO[s.anim], p = POSE[s.pose]; if (d) [L, R] = d; if (p) [L, R] = p;
    if ((em === 'anger' || em === 'jealousy') && ek > 0.4 && L === REST) L = R = FIST; if (em === 'fear' && ek > 0.45 && L === REST) L = R = CLAW;
    if (W) { if (W.L) L = W.L; if (W.R) R = W.R; }
    if (m.heldMesh || m.toolMesh) R = GRIP;
    if (m.arms && m.arms.w) { R = GRIP; if (m.arms.two || (m.arms.hold && m.arms.hold !== 'hand')) L = GRIP; }
    if (s.wp && ['hands', 'hands_up', 'surrender', 'up'].includes(s.wp[0])) L = R = OPEN;
  }
  const k = 1 - Math.exp(-dt * 13);
  for (const sd of ['L', 'R']) {
    const T = sd === 'L' ? L : R, c = H[sd], g = sd === 'L' ? 1 : -1;
    for (let i = 0; i < 5; i++) c[i] = lerp(c[i], T[i], k);
    const w = W && W['w' + sd];
    j['hand' + sd].rotation.set((w ? w[0] : 0) + c[4], w ? w[1] : 0, g * (c[3] + (w ? w[2] : 0)));
    j['fing' + sd].rotation.z = g * c[0]; j['tips' + sd].rotation.z = g * c[1]; { const t = clamp(c[2]); j['thumb' + sd].position.z = -(m._thz ?? (m._thz = Math.abs(j['thumb' + sd].position.z))) - t * 0.42; j['thumb' + sd].rotation.set(t * -0.25, 0, g * t * 0.5); }
  }
}
