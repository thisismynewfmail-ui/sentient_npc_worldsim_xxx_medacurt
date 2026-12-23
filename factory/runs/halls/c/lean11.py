p = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"
s = open(p, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110])
    s = s.replace(a, b)
# the vertebra near the eye: twelve sides, five rows (two flared plates and a waist)
sub("DRUM_LOW = [DRUM[0], DRUM[2], DRUM[4], DRUM[6]];", "DRUM_LOW = [DRUM[0], DRUM[2], DRUM[4], DRUM[6]], DRUM_FINE = [DRUM[0], [-0.4, 1, 1], [0, 0.64, 0.5], [0.4, 1, 1], DRUM[6]];")
sub("const lo = B.low || o.low, R = lo ? DRUM_LOW : DRUM,", "const lo = B.low || o.low, R = lo ? DRUM_LOW : o.fine ? DRUM_FINE : DRUM,")
# the wall ribs over the walk: six points instead of eight, five sides
sub("for (const l of legs) { const q = curve(l, low ? 5 : 8); if (!clear(U, q, 0.13)) continue; rib(U, 'bone', q, 0.1, 0.22, T, { e0: 1.25, e1: 0.75, col, sec: S6 }); if (due(B)) yield; }",
    "for (const l of legs) { const q = curve(l, low ? 5 : 7); if (!clear(U, q, 0.13)) continue; rib(U, 'bone', q, 0.1, 0.22, T, { e0: 1.25, e1: 0.75, col, sec: S5 }); if (due(B)) yield; }")
# great domes: longer barrels
sub("hose(U, 'bone', pts, r, o.pitch || 1.05, side, { sec: RIB, open: true, col: o.col }); if (due(B)) yield;", "hose(U, 'bone', pts, r, o.pitch || 1.7, side, { sec: RIB, open: true, col: o.col }); if (due(B)) yield;")
# the shelves' vault
sub("hose(B, 'bone', pts, (t) => [0.15, 0.19 - 0.05 * t], 1.05, [0, 0, g ? -1 : 1], { sec: RIB, open: true, col });", "hose(B, 'bone', pts, (t) => [0.15, 0.19 - 0.05 * t], 1.7, [0, 0, g ? -1 : 1], { sec: RIB, open: true, col });")
open(p, "w", encoding="utf-8").write(s)
