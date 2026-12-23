// How she lies in the Somnarium (WP-D2.2, CLIENT 5.3): on her back, legs together, arms at her sides, her head in the bed's
// cradle. Every state of her sleep has a body of its own, told apart from three metres:
//   doze    eyes shut, quite still; now and then her head rolls slowly to one side and stays there
//   dream   eyes shut, one forearm has crept onto her middle, its fingers' weight shifting; her head turns, seeking
//   watch   awake: her eyes and head go from the ceiling to the beds beside her; frightened (sg) both forearms are drawn up,
//           her head lifted, her look quick; sad (sa) her head lies turned away and hardly moves, one hand on her middle
//   talk    her head turned to the neighbour she whispers to (hold.nb: +1 the next bed, -1 the one before; else her pair)
//   calm    waking: her head comes up out of the cradle, her forearms bend to raise her
import { TAU, lieBack, flinch, kickEnv, registerPose } from './poses.js';

const k01 = (x) => (x > 0 ? (x < 1 ? x : 1) : 0);
const AFRAID = /^(fear|anxiety|panic|horror)$/, SAD = /^(sadness|grief|loneliness|despair)$/;
// which way she whispers: to the bed she is told of, else to her pair (beds 0 and 1, beds 2 and 3). Lying with her head
// toward +z, a turn to her left (+) looks along the row, toward the next bed
export const whisperTo = (nb, side) => 0.45 * (nb > 0 ? 1 : nb < 0 ? -1 : side > 0 ? -1 : 1);

registerPose('somnarium', {
  seat: 'bed', seatH: 0.62, origin: 'seat',
  pose(p, o, C) {
    const m = C.hold.m, t = C.t, ph = C.ph, em = C.s && C.s.em, xi = em ? k01(em[1]) : 0;
    // what she feels, from her hold and from her strongest feeling (lying awake is no struggle: her fear shows there)
    const sg = Math.max(k01(C.sg), em && AFRAID.test(em[0]) ? xi : 0), sa = Math.max(k01((C.sa - 0.3) * 1.7), em && SAD.test(em[0]) ? xi : 0);
    lieBack(p, o);
    p.shLZ = -0.06; p.shRZ = 0.06;
    p.neckX = 0.08;                                           // (lying, less than nought lifts her head off its rest)
    o.headLying = true;
    let turn = 0;
    if (C.md.talk) turn = whisperTo(C.hold.nb, C.side) + 0.05 * Math.sin(t * 0.11 * TAU + ph);
    else if (m === 'dream') {
      turn = 0.22 * Math.sin(t * 0.045 * TAU + ph) + 0.1 * sg * Math.sin(t * 0.4 * TAU + ph);
      p.elR = 0.62 + 0.05 * Math.sin(t * 0.7 + ph * 2); p.shRY = 0.55; p.shRX = 0.1 + 0.02 * Math.sin(t * 0.9 + ph);
    } else if (m === 'watch') {
      turn = (0.42 - 0.27 * sa) * Math.sin(t * (0.05 + 0.13 * sg) * TAU + ph) + 0.34 * sa * C.side;
      p.neckX -= 0.2 * sg;
      const up = Math.max(sg, 0.8 * sa);                      // (her forearms: both when she is afraid, one when she is sad)
      p.elR = 0.06 + 0.75 * up; p.shRY = 0.6 * up; p.shRX = 0.08 + 0.1 * sg;
      p.elL = 0.06 + 0.75 * sg; p.shLY = -0.6 * sg; p.shLX = 0.08 + 0.1 * sg;
    } else if (m === 'calm') {
      p.neckX = -0.3; p.elL = p.elR = 0.4; p.shLX = p.shRX = 0.1;
    } else {
      const slow = Math.sin(t * 0.007 * TAU + ph * 3);
      turn = 0.3 * k01((Math.abs(slow) - 0.6) * 8) * Math.sign(slow);
    }
    p.headY = (p.headY || 0) + turn;
    if (m === 'doze' || m === 'dream') o.lids = 0;
    flinch(p, 0.5 * kickEnv(C.hold, 'start', 0.08, 0.2, 0.9));
  },
  head: 0.35,
  lying: true,
  gallery: [
    { seat: 'bed', hold: { m: 'doze' }, label: 'asleep' },
    { seat: 'bed', hold: { m: 'dream' }, label: 'dreaming' },
    { seat: 'bed', hold: { m: 'watch' }, label: 'lying awake' },
    { seat: 'bed', hold: { m: 'watch', sg: 0.9 }, label: 'awake, afraid' },
    { seat: 'bed', hold: { m: 'watch', sa: 0.9 }, label: 'awake, sad' },
    { seat: 'bed', hold: { m: 'talk' }, label: 'whispering' },
    { seat: 'bed', hold: { m: 'calm' }, label: 'waking' },
  ],
  checks(T) {
    const a = T.pose({ k: 'somnarium', m: 'doze' }), b = T.pose({ k: 'somnarium', m: 'watch', sg: 0.9 }), c = T.pose({ k: 'somnarium', m: 'calm' });
    return [[a.lie > 0.95 && Math.abs(a.gz) < 0.05, 'somnarium: asleep she lies on her back (' + a.lie.toFixed(2) + ', turned ' + a.gz.toFixed(3) + ')'],
      [b.lie > 0.95 && c.lie > 0.95, 'somnarium: afraid and waking too (' + b.lie.toFixed(2) + ', ' + c.lie.toFixed(2) + ')'],
      [whisperTo(0, -1) > 0 && whisperTo(0, 1) < 0 && whisperTo(-1, -1) < 0, 'somnarium: the beds 0 and 1 whisper to each other, and to whom hold.nb says']];
  },
});
