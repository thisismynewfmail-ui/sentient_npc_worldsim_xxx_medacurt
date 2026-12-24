"""Dense compile prototype: per chunk, per column, runs of defined cells as array slices (scratch)."""
import sys, time, array, tracemalloc, gc
sys.path.insert(0, ".")
import check, gen2
from grid import UNDEF, B
from sentient.build.blueprint import rotate_xz, rotate_meta

H = 128
size = sys.argv[1] if len(sys.argv) > 1 else "large"
h = check.build(1234, "harvest", size)
g = h.g
# the tight box of defined cells
xs = []; zs = []; ys = []
t0 = time.time()
nz, ny = g.nz, g.ny
ids = g.ids
for i in range(g.nx):
    for k in range(nz):
        base = (i * nz + k) * ny
        col = ids[base:base + ny]
        if col.count(UNDEF) != ny:
            xs.append(i + g.x0); zs.append(k + g.z0)
print("tight box x %d..%d z %d..%d (%d x %d) scan %.2f s" % (min(xs), max(xs), min(zs), max(zs), max(xs) - min(xs) + 1, max(zs) - min(zs) + 1, time.time() - t0))
cells = len(ids) - ids.count(UNDEF)
tight = (max(xs) - min(xs) + 3) * (max(zs) - min(zs) + 3) * ny
print("defined cells %d; dense grid (tight box) %d cells = %.1f MB (ids 2 B + meta 1 B)" % (cells, tight, tight * 3 / 1e6))
FACING = [False] * B.NUM_BLOCKS
for b in range(1, B.NUM_BLOCKS):
    FACING[b] = rotate_meta(b, 0, 1) != 0 or rotate_meta(b, 1, 1) != 1

def compile_dense(rot, ox=1000, oz=1000, oy=60):
    w = d = 60
    out = {}
    nbytes = 0
    for i in range(g.nx):
        x = i + g.x0
        for k in range(nz):
            z = k + g.z0
            base = (i * nz + k) * ny
            col = ids[base:base + ny]
            if col.count(UNDEF) == ny:
                continue
            rx, rz = rotate_xz(x, z, w, d, rot)
            X, Z = ox - w // 2 + rx, oz - d // 2 + rz
            key = (X >> 4, Z >> 4)
            e = out.get(key)
            if e is None:
                e = out[key] = []
            j = 0
            while j < ny:
                if col[j] == UNDEF:
                    j += 1
                    continue
                j0 = j
                while j < ny and col[j] != UNDEF:
                    j += 1
                Y0 = oy + g.y0 + j0
                run_ids = col[j0:j]
                run_meta = bytearray(g.meta[base + j0:base + j])
                if rot:
                    for t in range(len(run_ids)):
                        b = run_ids[t]
                        if b and FACING[b]:
                            run_meta[t] = rotate_meta(b, run_meta[t], rot) & 255
                cidx = (((X & 15) << 4) | (Z & 15)) * H
                e.append((cidx + Y0, run_ids, bytes(run_meta)))
                nbytes += len(run_ids) * 3 + 40
    return out, nbytes

for rot in (0, 1):
    gc.collect()
    tracemalloc.start()
    t0 = time.time()
    out, nb = compile_dense(rot)
    dt = time.time() - t0
    cur, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    runs = sum(len(v) for v in out.values())
    print("rot %d: compile %.2f s, %d chunks, %d runs, ~%.1f MB payload, traced %.1f MB (peak %.1f)" % (rot, dt, len(out), runs, nb / 1e6, cur / 1e6, peak / 1e6))
# apply: slice assignment into a chunk's arrays
worst = max(out.values(), key=lambda v: sum(len(r[1]) for r in v))
cids = array.array("H", [0]) * (16 * 16 * H)
cmeta = bytearray(16 * 16 * H)
t0 = time.time()
for _ in range(20):
    for (i0, run_ids, run_meta) in worst:
        cids[i0:i0 + len(run_ids)] = run_ids
        cmeta[i0:i0 + len(run_meta)] = run_meta
print("apply worst chunk (%d cells, %d runs): %.2f ms" % (sum(len(r[1]) for r in worst), len(worst), (time.time() - t0) / 20 * 1000))
# the v1-style dict blueprint for comparison
gc.collect(); tracemalloc.start()
dd = {}
for i in range(g.nx):
    for k in range(nz):
        base = (i * nz + k) * ny
        for j in range(ny):
            v = ids[base + j]
            if v != UNDEF:
                dd[(i + g.x0, j + g.y0, k + g.z0)] = (v, g.meta[base + j])
cur, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
print("the same plan as v1's dict of tuples: %.1f MB" % (cur / 1e6))
