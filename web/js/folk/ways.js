// How people get about, and how they carry themselves. person.js has the walk, the work, the feelings and the blows; this is what is
// said on top of it, through the hook an android's own ways come by (HumanModel.andr):
//
//   crawling   on hands and knees through whatever is too low to walk through: a hand and the other knee together, the back level,
//              the face up to see where they are going                           (snapshot crawl: ai/nav.py finds the way through)
//   climbing   a ladder: hand over hand, the feet after them                     (climb)
//   swimming   the breast stroke, and treading water where they stop             (swim)
//   the air    a leap, a fall and the landing: knees that give, arms that save the balance   (worked out from how the height changes)
//   running    thrown forward, the arms carried behind them, or driving - by how they are made
//   bearing    how a people holds itself: BEAR. A Remnant scavenger goes bent and wary, a courtier of the Crown as if watched
//   turning    the head goes first, the shoulders after it, the hips last
//
// Everything is written as people speak of it: a positive lean bows forward.
import { clamp, lerp } from '../util.js';

const ease = (a, b, r, dt) => a + (b - a) * (1 - Math.exp(-r * dt)), PI = Math.PI;
// lean, chest (opened: minus), head (chin up: minus), arms (held out), knees (give), hips (sway), narrow (feet to one line), swing (of the arms)
const BEAR = {
  hearth: { lean: 0.0, chest: 0, head: 0, arms: 0.02, knees: 0, hips: 1, narrow: 0.4, swing: 1.05 }, iron: { lean: 0.03, chest: 0.03, head: 0.03, arms: 0.05, knees: 0, hips: 0.8, narrow: 0.25, swing: 0.9 }, sun: { lean: -0.02, chest: -0.05, head: -0.05, arms: 0.03, knees: 0, hips: 1.25, narrow: 0.6, swing: 0.85 },
  frost: { lean: 0.02, chest: -0.02, head: 0, arms: 0.09, knees: 0.05, hips: 0.8, narrow: 0.1, swing: 1.1 }, verdant: { lean: 0.03, chest: 0, head: -0.02, arms: 0.04, knees: 0.08, hips: 1.2, narrow: 0.6, swing: 1 }, aurelian: { lean: -0.02, chest: -0.07, head: -0.07, arms: -0.02, knees: 0, hips: 1.05, narrow: 0.75, swing: 0.6 },
  meridian: { lean: 0.02, chest: -0.02, head: 0, arms: 0, knees: 0, hips: 1, narrow: 0.45, swing: 1 }, ashen: { lean: 0.12, chest: 0.06, head: 0.05, arms: 0.05, knees: 0.12, hips: 0.7, narrow: 0.2, swing: 0.7 }, stone: { lean: 0.06, chest: 0.04, head: 0.02, arms: 0.1, knees: 0.05, hips: 0.7, narrow: 0.1, swing: 0.95 },
  neo: { lean: 0.02, chest: 0, head: 0.04, arms: -0.02, knees: 0, hips: 0.85, narrow: 0.6, swing: 0.7 }, elder: { lean: -0.02, chest: -0.06, head: -0.04, arms: 0.02, knees: 0, hips: 0.8, narrow: 0.7, swing: 0.45 },
};
const GRIP = [1.05, 1.15, 0.85, 0, 0], PALM = [0, 0, 0.3, 0, 0], FLATH = [0, 0.02, 0.15, 0.02, 0];

export class Ways {
  constructor(m) { this.servo = 12; this.flat = false; this.gait = null; this.hand = {}; this.mode = null; this.ph = 0; this.vy = 0; this.y = null; this.landK = 0; this.air = 0; this.k = 0; this.lead = 0; this.fit(m); }
  fit(m) { this.m = m; const a = m.app; this.b = BEAR[a.cu] || BEAR.hearth; this.n = Math.abs(a.seed | 0) || 7; this.own = ((this.n * 2654435761) >>> 0) / 4294967296; }

  // what they are about, before the pose is made
  before(dt, s, ctx) {
    const m = this.m, w = ctx.worldPos, held = !!(s.disp || s.hold || s.dead || s.uncon || s.sit || s.sleep || s.dn), sp = s.speed || 0;
    // how fast the ground, or what they stand on, goes up or down under them
    if (w && dt > 0) { const v = this.y === null ? 0 : (w.y - this.y) / dt; this.y = w.y; this.vy = Math.abs(v) > 30 ? 0 : ease(this.vy, v, 22, dt); }
    const on = (k) => !held && !!s[k], fall = !held && !on('climb') && !on('swim') && (this.vy < -3.2 || this.vy > 3.4);
    this.air = fall ? this.air + dt : 0; if (fall) this.drop = Math.max(this.drop || 0, -this.vy);
    const was = this.mode; this.mode = on('crawl') ? 'crawl' : on('climb') || (!held && s.anim === 'climb') ? 'climb' : on('swim') || (!held && s.anim === 'swim') ? 'swim' : this.air > 0.05 ? 'air' : null;
    if (was === 'air' && this.mode !== 'air') { this.landK = clamp((this.drop || 0) / 11, 0.15, 1); this.drop = 0; } this.landK = ease(this.landK, 0, this.landK > 0.5 ? 4.5 : 7, dt); if (this.mode !== was) this.ph = 0;
    this.k = ease(this.k, this.mode ? 1 : 0, 9, dt); this.gait = this.mode; this.flat = !!this.mode; this.servo = this.mode === 'air' ? 16 : 12;
    this.hand = this.mode === 'climb' ? { L: GRIP, R: GRIP } : this.mode === 'crawl' ? { L: PALM, R: PALM } : this.mode === 'swim' ? { L: FLATH, R: FLATH } : {};
    this.sp = sp; if (!this.mode) return s;
    if (this.mode === 'crawl') return { ...s, duck: false, crouch: false, anim: s.anim === 'walk' || s.anim === 'run' || !s.anim ? 'idle' : s.anim, pose: null };
    return { ...s, duck: false, crouch: false, anim: 'jump', pose: null };
  }

  // the walk's own style: how near one line the feet go, how high the heels fly, how the weight rolls
  style(o) { const b = this.b, f = this.m.B.fem; o.narrow = f * b.narrow * 0.8; o.kick = f * 0.42; o.hips = 1 + f * 0.35 * b.hips; }

  // the ways of getting about that are not a walk: all of the body's pose. -> what is added to the lean and the height
  work(p, anim, s, dt, moving) {
    const m = this.m, B = m.B, S = m.s, sp = this.sp || 0; void anim;
    if (this.landK > 0.02 && !this.mode && !s.sit) {
      // the knees give, the arms go out, and they are up again
      const k = this.landK; p.hipLX += 0.95 * k; p.hipRX += 0.85 * k; p.knL -= 1.65 * k; p.knR -= 1.5 * k; p.anL += 0.6 * k; p.anR += 0.55 * k; p.shLZ -= 0.6 * k; p.shRZ += 0.6 * k; p.shLX -= 0.25 * k; p.shRX -= 0.25 * k; p.elL += 0.3 * k; p.elR += 0.3 * k; p.headX = (p.headX || 0) + 0.18 * k; return { lean: 0.42 * k, dy: 0 };
    }
    if (!this.mode) { const g = this.b.knees * (moving ? 0 : 1); if (g) { p.hipLX += g; p.hipRX += g; p.knL -= g * 1.9; p.knR -= g * 1.9; p.anL += g * 0.9; p.anR += g * 0.9; } return null; }
    for (const k in p) if (k !== 'headY') p[k] = 0; this.tip = 0;
    if (this.mode === 'crawl') {
      // hands under the shoulders, knees under the hips: the left hand goes with the right knee
      this.ph += (dt * sp * PI) / (B.legLen * S * 0.5); const a = Math.sin(this.ph), c = Math.cos(this.ph), q = moving ? 1 : 0, br = Math.sin(m.t * 1.7) * 0.02, lift = (v) => Math.max(0, v) * q;
      p.hipLX = 0.1 + a * 0.4 * q; p.hipRX = 0.1 - a * 0.4 * q; p.knL = -1.66 - lift(c) * 0.24; p.knR = -1.66 - lift(-c) * 0.24; p.anL = 1.3; p.anR = 1.3; p.hipLZ = -0.06; p.hipRZ = 0.06;
      p.shLX = 1.36 - a * 0.4 * q; p.shRX = 1.36 + a * 0.4 * q; p.elL = 0.08 + lift(-c) * 0.5; p.elR = 0.08 + lift(c) * 0.5; p.shLZ = -0.1; p.shRZ = 0.1; p.wrL = 0; p.wrR = 0; p.pelvisZ = c * 0.05 * q; p.pelvisY = a * 0.08 * q; p.chestY = -a * 0.07 * q; p.chestX = br; p.headX = 0;
      const low = clamp((m.dims.H * 0.63 - 0.93) / 0.13); this.tip = 1.22 + low * 0.24; this.legs = 1; p.elL += low * 0.7; p.elR += low * 0.7; p.shLX += low * 0.3; p.shRX += low * 0.3;      // (the tall go lower: it has to be under a block)
      return { lean: 0.2, dy: B.shinD * 0.42 };
    }
    if (this.mode === 'climb') {
      this.ph += (dt * Math.max(Math.abs(this.vy), sp * 0.4) * PI) / 0.42; const a = Math.sin(this.ph);
      p.shLX = 2.25 + a * 0.5; p.shRX = 2.25 - a * 0.5; p.elL = 0.75 - a * 0.45; p.elR = 0.75 + a * 0.45; p.shLZ = 0.06; p.shRZ = -0.06; p.hipLX = 0.95 - a * 0.5; p.hipRX = 0.95 + a * 0.5; p.knL = -1.35 + a * 0.5; p.knR = -1.35 - a * 0.5; p.anL = 0.3; p.anR = 0.3; p.pelvisZ = a * 0.05; p.spineZ = -a * 0.05; p.headX = this.vy < -0.3 ? 0.4 : -0.25; return { lean: 0.04, dy: B.legLen * 0.06 };
    }
    if (this.mode === 'swim') {
      const go = moving && sp > 0.35; this.ph += dt * (go ? 4.4 : 3.2); const u = (this.ph / (PI * 2)) % 1, c = Math.sin(this.ph);
      if (go) {
        // out in front, round to the sides, in under the chest, and away with a kick
        const r = u < 0.45 ? u / 0.45 : 0, i = u >= 0.45 && u < 0.7 ? (u - 0.45) / 0.25 : u >= 0.7 ? 1 - (u - 0.7) / 0.3 : 0, sw = Math.sin(r * PI * 0.5), kick = u >= 0.45 && u < 0.72 ? Math.sin(((u - 0.45) / 0.27) * PI) : 0;
        p.shLX = lerp(2.95, 1.5, Math.max(i, sw * 0.5)); p.shRX = p.shLX; p.shLZ = -sw * 1.25 * (1 - i); p.shRZ = -p.shLZ; p.elL = p.elR = 0.1 + i * 1.7 + sw * 0.3; p.hipLX = p.hipRX = -0.08 + kick * 0.95; p.knL = p.knR = -0.1 - kick * 1.5; p.hipLZ = -0.06 - kick * 0.5; p.hipRZ = 0.06 + kick * 0.5; p.anL = p.anR = 0.8 - kick * 0.7; p.chestX = -0.1 * i; this.tip = 1.2 - i * 0.1; this.legs = 0; return { lean: 0.1, dy: B.legLen * 0.62 + c * 0.4 };
      }
      p.shLX = 0.55 + c * 0.14; p.shRX = 0.55 - c * 0.14; p.shLZ = -0.95 - Math.cos(this.ph) * 0.25; p.shRZ = 0.95 + Math.cos(this.ph) * 0.25; p.elL = p.elR = 0.65; p.hipLX = 0.55 + c * 0.35; p.hipRX = 0.55 - c * 0.35; p.knL = -0.95 + c * 0.45; p.knR = -0.95 - c * 0.45; p.anL = p.anR = 0.5; p.headX = -0.12; return { lean: 0.12, dy: B.legLen * 0.1 + Math.sin(m.t * 1.6) * 0.5 };
    }
    // in the air: rising, one knee drawn up and the arms with it; falling, arms and legs spread to meet the ground
    const up = clamp(this.vy / 4), dn = clamp(-this.vy / 9), flail = Math.sin(m.t * 9 + this.own * 6) * clamp((dn - 0.7) * 2.4);
    p.hipLX = 0.75 * up + 0.28 * dn; p.hipRX = -0.2 * up + 0.1 * dn; p.knL = -1.05 * up - 0.5 * dn; p.knR = -0.55 * up - 0.35 * dn; p.anL = p.anR = 0.5; p.shLX = 0.7 * up - 0.1 * dn + flail * 0.4; p.shRX = -0.4 * up - 0.1 * dn - flail * 0.4; p.shLZ = -0.35 - 1.25 * dn - flail * 0.2; p.shRZ = 0.35 + 1.25 * dn - flail * 0.2; p.elL = p.elR = 0.4 + 0.2 * up; p.headX = 0.3 * dn; return { lean: 0.12 * up + 0.1 * dn, dy: 0 };
  }

  // how they hold themselves, laid over whatever they do
  stance(p, s, moving, busy) {
    const m = this.m, B = m.B, b = this.b; if (this.mode || s.sit || s.sleep || s.dead || s.uncon || s.disp || s.hold) return 0;
    const f = B.fem, free = !s.hw && !s.held && !s.wp && !s.wa && !s.pose && !busy && !s.hh && !s.rg, grow = B.grow, out = (busy ? 0 : 1) * ((moving ? 0.05 : 0.1) + f * (moving ? 0.03 : 0.06) + b.arms);
    p.chestX += b.chest * grow; if (!m.headFixed) p.headX = (p.headX || 0) + b.head * 0.8; if (free || !moving) { p.shLZ -= out; p.shRZ += out; }
    let lean = b.lean * grow * (busy ? 0.4 : 1); const run = m.gait && moving ? m.gait.run : 0;
    if (moving && free) {
      const w = Math.sin(m.phase), sw = b.swing; p.shLX *= lerp(sw, 1, run); p.shRX *= lerp(sw, 1, run);
      if (run > 0.05 && !(s.em && s.em[0] === 'fear' && s.em[1] > 0.6)) {
        // running light: thrown forward, the arms left behind, a little away from the sides, hardly swinging
        const k = run * f * 0.9; p.shLX = lerp(p.shLX, -0.62 - w * 0.2, k); p.shRX = lerp(p.shRX, -0.62 + w * 0.2, k); p.shLZ = lerp(p.shLZ, -0.34, k); p.shRZ = lerp(p.shRZ, 0.34, k); p.elL = lerp(p.elL, 0.26 + Math.max(0, w) * 0.2, k); p.elR = lerp(p.elR, 0.26 + Math.max(0, -w) * 0.2, k); lean += 0.2 * k + 0.08 * run * (1 - f);
      }
    }
    return lean;
  }

  // what goes on top once the joints are set: the head first into a turn, the trunk after it; a tilt of interest
  after(dt, s) {
    const m = this.m, j = m.j; if (!j || s.disp || s.hold || s.dead || s.uncon || s.sleep || s.dn) { this.lead = 0; this.over = 0; return; }
    // (on all fours, or stretched out on the water, it is the pelvis that is turned over, and the whole back with it; the face comes up)
    this.over = ease(this.over || 0, this.mode ? this.tip || 0 : 0, 8, dt); if (this.over > 0.01) { const o = this.over, g = this.legsK = ease(this.legsK ?? 1, this.legs ?? 1, 8, dt); j.hips.rotation.x -= o; j.hipL.rotation.x += o * g; j.hipR.rotation.x += o * g; const up = clamp(o, 0, 1.25) * 0.8 - Math.max(0, -(j.neck.rotation.x + j.head.rotation.x)); j.neck.rotation.x += o * 0.42; j.head.rotation.x += Math.max(0, up) * 0.62; } else this.legsK = undefined;
    this.lead = ease(this.lead, clamp(m.yawV || 0, -5, 5), 7, dt); const l = this.lead; if (Math.abs(l) > 0.02) { j.head.rotation.y += l * 0.055; j.neck.rotation.y += l * 0.035; j.chest.rotation.y -= l * 0.03; j.head.rotation.z -= l * 0.012; }
    const e = s.expr ? s.expr[0] : null, tilt = (e === 'curious' ? 0.16 : e === 'pleading' || e === 'smitten' || e === 'dreamy' ? 0.1 : e === 'suspicious' ? -0.08 : 0) * (this.own < 0.5 ? 1 : -1) * (s.expr ? s.expr[1] : 0); this.tl = ease(this.tl || 0, tilt + (m.headYaw || 0) * -0.05 * m.B.fem, 4, dt); j.head.rotation.z += this.tl;
  }
}
