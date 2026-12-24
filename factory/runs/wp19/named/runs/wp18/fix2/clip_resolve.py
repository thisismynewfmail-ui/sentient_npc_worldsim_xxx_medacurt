"""KIND.memory where fp/clip and fp/wp18-r2 meet: clip_resolve.py <devices.js with the conflict marks of `git merge`> <out>, whichever
of the two was merged into the other (or into a branch that has it).  What holds: clip's ring (its size, its height over her head,
where its arms hold it), fingers, thumb and arched arms - hair up to 6.36 px and 2.07 m; wp18-r2's resting height, knuckle, cloud
and stalk - the ring above every head on its way in and clear of its own stalk - and everything in frame() (no conflict there)."""
import re, sys
s = open(sys.argv[1], encoding='utf-8').read()
parts = re.split(r'(<<<<<<< [^\n]*\n.*?>>>>>>> [^\n]*\n)', s, flags=re.S)
hunks = [p for p in parts if p.startswith('<<<<<<<')]
assert len(hunks) == 3, len(hunks)
def sides(h):
    body = h.split('\n', 1)[1].rsplit('>>>>>>> ', 1)[0]
    a, b = body.split('=======\n')
    return a, b
S = [sides(h) for h in hunks]
if 'HALO_PX = 6.85' in S[0][0]:                                   # (ours is wp18-r2, theirs fp/clip)
    S = [(b, a) for a, b in S]
(c1, m1), (c2, m2), (c3, m3) = S
assert 'HALO_PX = 6.85' in m1 and 'HALO_REST = [0, 2.26' in m1 and 'HALO_REST = [0, 2.26' not in c1, "not the conflict this was written for"
def line(t, start):
    L = [x for x in t.splitlines(True) if x.startswith(start)]
    assert len(L) == 1, (start, len(L))
    return L[0]
note = """// her crown, round enough to clear the head and the hair of any woman 1.50-1.92 m at any turn of the head. Nobody held, it
// rests over the empty chair ABOVE every head and wider than any: also a head still on its way in, when she is set down
// standing on the chair and only then sits (a 1.92 m woman's top 2.15 m up then; seated 1.89 m). It comes down onto her head
// - never through it: not before she is drawn in the chair, and over every corner of her head until it is on her; the lens and
// its arm, which reach down before her face, unfold only then. The stalk leans away behind the chair, climbs behind the
// farthest her head and its hair ever reach and arches high over them to the knuckle the halo's arms hang from, clear of the
// halo round her head too, at rest and on its way down (seated, any mode, feeling and hair, in the device's frame: a 1.92 m
// woman's hair reaches z 0.88 m at y 1.26-1.42 m and y 2.0 m, pinned up on her crown 2.07 m; a 1.50 m woman's z 0.69 m and y
// 1.6 m). The hand's fingers open round that same room - the inner two back beside the stalk, the outer two out past her
// shoulders - and its thumb lies low along the chair's side, under her forearm and outside a long skirt. D.haloOf(at) tells
// tether.js where the halo is, and whether it is on her.
"""
ring = c1[c1.index('// where the three arms hold the ring'):c1.index('const MEM_CLOUD')]
r1 = (note + line(c1, 'const HALO_PX') + line(c1, 'const HALO_UP') + line(c1, 'const POD') + line(m1, 'const HALO_REST') + line(c1, 'const HALO_R0')
      + line(m1, 'const MEM_KN') + ring + line(m1, 'const MEM_CLOUD'))
top = re.search(r'pick: \[\[(.*?)\]\]', m2).group(1).split(', ')[4]
r2 = re.sub(r'(pick: \[\[(?:[-\d.]+, ){4})[-\d.]+', lambda q: q.group(1) + top, c2)
f = '    for (const x of'
r3 = m3.split(f)[0] + f + c3.split(f)[1]
it = iter([r1, r2, r3])
out = ''.join(next(it) if p.startswith('<<<<<<<') else p for p in parts)
assert '<<<<<<<' not in out and '>>>>>>>' not in out and '\n=======\n' not in out
open(sys.argv[2], 'w', encoding='utf-8').write(out)
