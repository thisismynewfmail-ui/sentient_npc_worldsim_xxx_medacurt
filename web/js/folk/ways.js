// (first cut; grown below)
export class Ways {
  constructor(m) { this.m = m; this.servo = 12; this.flat = false; this.gait = null; this.hand = {}; }
  fit(m) { this.m = m; }
  before(dt, s) { return s; }
  after() {}
  style(o) { o.narrow = 0; o.kick = 0; o.hips = 1; }
  work() { return null; }
  stance(p, s, moving) { const B = this.m.B; if (!moving && !s.sit) { p.shLZ -= 0.1 + B.fem * 0.06; p.shRZ += 0.1 + B.fem * 0.06; } return 0; }
}
