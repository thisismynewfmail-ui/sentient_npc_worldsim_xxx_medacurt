import re
def sub(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:80]); return s.replace(a,b)
p="sentient/hollow/dev_lavage.py"; s=open(p).read()
s=sub(s,'''STEP = 0.06                       # ... and how much higher she lifts herself over its bank, stepping on
''','''STEP = 0.03                       # ... and how much higher she lifts herself over its bank, stepping on
BED_X, BED_Z = 0.5, 0.45          # the floor's own edges: half its width, and how far behind the entry its lip lies
''')
s=sub(s,'''CLEAR = 1.6                 # metres past the last pillars where the nearer row steps off (its ribs stand 0.6 past them)
''','''CLEAR = 1.6                 # metres past the last pillars where the nearest place to step off is (its ribs stand 0.6 past them)
''')
a=s.index("    @classmethod\n    def off_at("); b=s.index("    @classmethod\n    def through(")
s=s[:a]+'''    @classmethod
    def is_short(cls, dev):
        return len(cls.lane(dev)[0]) < 8

    @classmethod
    def off_at(cls, dev, slot):
        """Metres along at which the woman of `slot` steps off, clear of the last ribs: two rows of two past the long
        lane; past the short one a single file, all to the left (the Lull Censer's console is worked from the right)."""
        row = 3 - (int(slot) & 3) if cls.is_short(dev) else 1 - ((int(slot) >> 1) & 1)
        return cls.lane(dev)[0][-1] + CLEAR + row

'''+s[b:]
a=s.index("    @classmethod\n    def stand_at("); b=s.index("    def body_at(self, dev, slot")
s=s[:a]+'''    @staticmethod
    def height(x, back, step=0.0):
        """How high her soles are at a place: x metres off the lane's middle, `back` behind its entry.  The moving floor's
        height as long as either foot is still over it, the deck's beyond its bank, and `step` more over the bank itself."""
        d = max(abs(x) - BED_X, back - BED_Z)
        k = clamp((0.36 - d) / 0.24)
        u = (d - 0.08) / 0.2
        return FLOOR * k * k * (3.0 - 2.0 * k) + step * max(0.0, 1.0 - u * u)

    @classmethod
    def stand_at(cls, dev, slot, p):
        """(across, along, turn, up) of the woman of `slot` at p metres, in the lane's own frame: across to her right,
        along the way the floor runs, turn in radians to her left, up the height her soles are at (the deck's, or the
        moving floor's: `height`, by the place she is at).  Waiting (p < 0) she stands beside the entry, and steps on over
        the floor's bank (the row behind comes round over its lip); walking she keeps to the lane's middle (the pillars
        leave a metre between them); past the last arch she steps aside.  The browser's slotFrame is this same formula
        (kind_lavage.js laneAt)."""
        s, row = cls.side(slot), (int(slot) >> 1) & 1
        off, short = cls.off_at(dev, slot), cls.is_short(dev)
        if p < 0.0:
            k = min(1.0, -p / 1.2)
            x = WAIT_X["short" if short else "long"] * (k * k if row else k)
            back = k if row else ROUND * 4.0 * k * (1.0 - k) if short else 0.0
            return s * x, -back, 0.0, cls.height(x, back, STEP)
        if p <= off:
            return 0.0, p, 0.0, FLOOR
        k = min(1.0, (p - off) / ASIDE)
        s = -1.0 if short else s
        return s * OUT_X * k, off, s * 0.5 * math.pi * k, cls.height(OUT_X * k, -off)

'''+s[b:]
# finding 3
s=sub(s,'''        w, ws[slot] = ws[slot], None
        if isinstance(w, dict) and w.get("id") == nid and how''','''        self._last_steps(H, hive, dev, slot, nid)
        ws = dev["proc"]["w"]
        w, ws[slot] = ws[slot], None
        if isinstance(w, dict) and w.get("id") == nid and how''')
s=sub(s,'''    def on_free(self, H, hive, dev, slot, nid, n, by, how):''','''    def _last_steps(self, H, hive, dev, slot, nid):
        """The floor up to the moment she is let off: her place is empty by now, and without her in it what she walked since
        its last turn (a whole beat, out of the world) would be nobody's."""
        occ = dev.get("occ") or []
        if not (0 <= slot < len(occ)) or occ[slot] not in (None, nid):
            return
        was, occ[slot] = occ[slot], nid
        try:
            self.advance(H, hive, dev, H.now())
        finally:
            occ[slot] = was

    def on_free(self, H, hive, dev, slot, nid, n, by, how):''')
open(p,"w").write(s)

p="sentient/hollow/kspec/lavage.py"; s=open(p).read()
s=sub(s,'''           "restart": "hive", "unjam": "hive"},
    effects={"vent": "stop", "jam": "jam"},''','''           "restart": "hive", "unjam": "hive",
           # (the framework's own, which every panel of this kind has: its words, its dials, its override, its overload)
           "speak": "care", "tap": "care", "dial": "care", "override": "release", "ov_open": "sabotage",
           "ov_push": "sabotage", "retune": "hive"},
    effects={"vent": "stop", "jam": "jam", "override": "stop", "ov_open": "(step)", "ov_push": "break"},''')
open(p,"w").write(s)

p="web/js/hollow/kind_lavage.js"; s=open(p).read()
a=s.index("export function laneAt("); b=s.index("const HAZE_MAX")
s=s[:a]+'''const offOf = (short, slot) => lastOf(short ? SHORT : LONG) + CLEAR + (short ? 3 - (slot & 3) : 1 - ((slot >> 1) & 1));      // (the short lane: a file, all to the left)
const endOf = (L) => lastOf(L) + CLEAR + (L === SHORT ? 3 : 1) + 0.4;                                                 // (where the scales go under)
// how high her soles are, x off the middle and `back` behind the entry: the scales' height while a foot is over them, the deck's beyond the bank
function height(x, back, step) {
  const d = Math.max(Math.abs(x) - 0.5, back - 0.45), k = c01((0.36 - d) / 0.24), u = (d - 0.08) / 0.2;
  return FLOOR_Y * k * k * (3 - 2 * k) + step * Math.max(0, 1 - u * u);
}
export function laneAt(short, slot, p, out) {
  const row = (slot >> 1) & 1, off = offOf(short, slot);
  let s = slot % 2 === 0 ? -1 : 1;
  if (p < 0) {
    const k = Math.min(1, -p / 1.2), x = (short ? 1.5 : 1.1) * (row ? k * k : k), back = row ? k : short ? ROUND * 4 * k * (1 - k) : 0;
    out[0] = s * x; out[1] = -back; out[2] = 0; out[3] = height(x, back, 0.03);
  } else if (p <= off) { out[0] = 0; out[1] = p; out[2] = 0; out[3] = FLOOR_Y; }
  else { const k = Math.min(1, (p - off) / ASIDE); if (short) s = -1; out[0] = s * 1.1 * k; out[1] = off; out[2] = s * 0.5 * Math.PI * k; out[3] = height(1.1 * k, -off, 0); }
  return out;
}
'''+s[b:]
s=sub(s,"scales(0.34, -(lastOf(L) + CLEAR + 1.35), 1)","scales(0.34, 0.05 - endOf(L), 1)")
s=sub(s,"exit = -(last + CLEAR + 1.4);","exit = -endOf(L);")
s=sub(s,"n = L.pil.length, z1 = L.pil[n - 1] + CLEAR, a =","n = L.pil.length, short = L === SHORT, a =")
s=sub(s,"off = z1 + (1 - ((i >> 1) & 1)), on =","off = offOf(short, i), on =")
s=sub(s,"const off = last + CLEAR + (1 - ((i >> 1) & 1)), m =","const off = offOf(L === SHORT, i), m =")
s=sub(s,"p > -1.2 && p < off + ASIDE ? 0.25 : 0;","p > -1.2 && p < off + ASIDE ? s.pace * (p > 0 ? 0.9 : short ? 1.5 : 1.1) : 0;")
# the lever, by lane
s=sub(s,'''    // the entry's lever: a short hip of bone out of the first lip, on her right (the hands that start the floor)
    if (!far) {
      const lv = [[0.63, 0.04, 0.44], [0.7, 0.34, 0.5], [0.63, 0.62, 0.42], [0.66, 0.82, 0.36]];
      bone.push(sweep(lv, (t) => 0.05 - 0.028 * t, { radial: 6, nseg: 8, q: 1, knot: 0.2 }), boneKnot(lv[3], 0.05, { q: 0.4, seed: 14 }));''','''    // the entry's lever, on her right, clear of every way onto the floor (the hands that start it): out of the bank before the
    // first arch; on the short lane, whose pillar stands at the entry, out of the first rib's root and round the pillar's corner
    if (!far) {
      const lv = L === SHORT ? [[0.8, 0.05, -0.42], [1.2, 0.08, -0.45], [1.56, 0.09, -0.48], [1.74, 0.34, -0.62], [1.69, 0.62, -0.66], LEVER.short]
        : [[0.6, 0.05, -0.98], [0.82, 0.16, -0.95], [0.93, 0.42, -0.88], [0.96, 0.66, -0.92], LEVER.long];
      bone.push(sweep(lv, (t) => 0.056 - 0.03 * t, { radial: 6, nseg: 10, q: 1, knot: 0.2 }), boneKnot(lv[lv.length - 1], 0.05, { q: 0.4, seed: 14 }));''')
s=sub(s,"service: { put: ['guide', [0.3, 1.0, 0.75]], service: ['reach_up', [0.72, 1.9, -1.4]], unjam: ['low', [0.5, 0.16, 0.42], 'hook'], restart: ['lever', [0.66, 0.84, 0.4]], _: ['tend', [0.66, 0.84, 0.4]] },",
"service: hands(LEVER.long),\n  layoutOf: (dev) => (isShort(dev) ? { service: hands(LEVER.short) } : {}),")
s=sub(s,"const KIND = {\n","""const LEVER = { long: [1.03, 0.85, -0.82], short: [1.72, 0.86, -0.6] };
const hands = (lv) => ({ put: ['guide', [0.3, 1.0, 0.75]], service: ['reach_up', [0.72, 1.9, -1.4]], unjam: ['low', [0.5, 0.16, 0.42], 'hook'], restart: ['lever', lv], _: ['tend', lv] });

const KIND = {
""")
open(p,"w").write(s)
