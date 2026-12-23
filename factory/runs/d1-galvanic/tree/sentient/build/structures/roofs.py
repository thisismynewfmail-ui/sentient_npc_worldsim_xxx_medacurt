"""Roofs of generation 3: one heightfield over any group of wings.

Every wing contributes a height function over its footprint grown by the overhang (a hip: the distance to the nearest
eave; a gable: the distance to the nearest long eave; a shed: the distance from the back; a cone or pyramid over round
and octagonal wings: the distance to the edge of the mask).  The roof of a group of wings with the same top is the
maximum of those functions, so ridges meet in valleys and hips exactly as real intersecting roofs do, and because each
function rises at most one step per cell, the surface never opens a gap: the attic under it is closed.  Each cell gets
a stair facing up the slope, or a full block at ridges, peaks, valleys and corners.  Under the surface, the outer walls
are filled up to it (gable ends), with a window in a high gable.

Domes (hemispherical shells with a lantern), spires and flat roofs with parapets are separate pieces.  Cells under a
taller wing are left out (its walls rise there), so a lower wing's roof always meets a wall, never the air.
"""
from ...world import blocks as B
from ..blueprint import PH_ROOF

N_, E_, S_, W_ = 0, 1, 2, 3
NEIGH = ((0, -1), (1, 0), (0, 1), (-1, 0))
b = B.bid


def _dist_field(cells, ov):
    """Distance (in cells, 4-connected) from each cell of the mask grown by `ov` to the outside of that grown mask."""
    grown = set(cells)
    for _ in range(ov):
        grown |= {(x + dx, z + dz) for (x, z) in grown for dx, dz in NEIGH}
    dist = {}
    frontier = [c for c in grown if any((c[0] + dx, c[1] + dz) not in grown for dx, dz in NEIGH)]
    for c in frontier:
        dist[c] = 0
    k = 0
    while frontier:
        k += 1
        nxt = []
        for (x, z) in frontier:
            for dx, dz in NEIGH:
                n = (x + dx, z + dz)
                if n in grown and n not in dist:
                    dist[n] = k
                    nxt.append(n)
        frontier = nxt
    return dist


def wing_field(wg, kind, ov):
    """{cell: level} for one wing's roof of the given kind."""
    out = {}
    if kind == "flat":
        for c in wg.cells:
            out[c] = 0
        return out
    if not wg.is_rect() or kind in ("cone",):
        return _dist_field(wg.cells, ov)
    X0, Z0, X1, Z1 = wg.x0 - ov, wg.z0 - ov, wg.x1 + ov, wg.z1 + ov
    along_x = (X1 - X0) >= (Z1 - Z0)
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            if kind in ("hip", "pyramid", "eave", "spire", "mansard"):
                v = min(x - X0, X1 - x, z - Z0, Z1 - z)
                if kind == "mansard":
                    v = min(v, 2)
            elif kind == "gable_x" or (kind == "gable" and along_x):
                v = min(z - Z0, Z1 - z)
            elif kind == "gable_z" or kind == "gable":
                v = min(x - X0, X1 - x)
            elif kind == "shed":
                v = (Z1 - z) // 2
            else:
                v = min(x - X0, X1 - x, z - Z0, Z1 - z)
            out[(x, z)] = v
    return out


def heightfield(eng, wings, top, kinds, ov, rise, mat, st, wall, skip, cap=None):
    """Lay the roof of `wings` (all with roof base slab at y = top).  kinds: {wing: roof kind}; skip: cells where a
    taller wing stands (left out); cap: the highest level (a mansard's flat top, a low pitch)."""
    bp = eng.bp
    H = {}
    for wg in wings:
        k = kinds.get(wg, "hip")
        if k == "flat":
            continue
        for c, v in wing_field(wg, k, ov if k != "shed" else max(ov, 0)).items():
            if c in skip:
                continue
            if cap is not None:
                v = min(v, cap)
            if v > H.get(c, -1):
                H[c] = v
    if not H:
        return {}
    union = set()
    for wg in wings:
        union |= wg.cells
    bp.phase = PH_ROOF
    surf = {}
    base_of = {}
    for (x, z), L in H.items():
        higher = [f for f, (dx, dz) in enumerate(NEIGH) if H.get((x + dx, z + dz), -9) == L + 1]
        lower = [f for f, (dx, dz) in enumerate(NEIGH) if H.get((x + dx, z + dz), -9) < L]
        face = None
        if len(higher) == 1:
            face = higher[0]
        elif not higher:
            diag = [(dx, dz) for dx in (-1, 1) for dz in (-1, 1) if H.get((x + dx, z + dz), -9) == L + 1]
            if diag:
                face = S_ if diag[0][1] > 0 else N_
            elif len(lower) == 1:
                face = (lower[0] + 2) & 3
        y0 = top + 1 + L * rise
        for r in range(rise - 1):
            bp.set(x, y0 + r, z, mat)
        ys = y0 + rise - 1
        if face is None:
            bp.set(x, ys, z, mat)
        else:
            bp.set(x, ys, z, st, face)
        surf[(x, z)] = ys
        base_of[(x, z)] = y0
    # an overhang tile that touches the rest of the roof only at a corner (where wings of different pitch meet) is left
    # out - it is outside the walls, so the attic stays closed
    changed = True
    while changed:
        changed = False
        for (x, z), ys in list(surf.items()):
            if (x, z) in union:
                continue
            if any(surf.get((x + dx, z + dz)) == ys for dx, dz in NEIGH):
                continue
            if any(surf.get((x + dx, z + dz), -99) == ys - 1 and base_of.get((x + dx, z + dz), -99) <= ys - 1 for dx, dz in NEIGH) \
                    and rise > 1:
                continue
            for y in range(base_of[(x, z)], ys + 1):
                bp.blocks.pop((x, y, z), None)
            del surf[(x, z)]
            changed = True
    bp._ordered = None
    # a course that only touches its neighbours at the corners (a peak, the crossing of two ridges, a step of a cone)
    # gets a block under it, so every piece of the roof rests on the course below
    for (x, z), ys in surf.items():
        if ys <= top + 1:
            continue
        if any(surf.get((x + dx, z + dz)) == ys for dx, dz in NEIGH):
            continue
        if bp.get(x, ys - 1, z) in (None, 0):
            bp.set(x, ys - 1, z, mat)
    # gable ends and eave friezes: outer walls filled up to the roof surface
    for c in union:
        if c in skip or c not in H:
            continue
        if not any((c[0] + dx, c[1] + dz) not in union for dx, dz in NEIGH):
            continue
        y_s = top + 1 + H[c] * rise
        for y in range(top + 1, y_s):
            if bp.get(c[0], y, c[1]) in (None, 0):
                bp.set(c[0], y, c[1], wall)
    return surf


def gable_windows(eng, wings, top, surf, rise, window):
    """A window high in each gable end wide enough to need one (an attic light)."""
    if not window:
        return
    bp = eng.bp
    for wg in wings:
        if not wg.is_rect():
            continue
        for (x, z) in ((wg.x0, (wg.z0 + wg.z1) // 2), (wg.x1, (wg.z0 + wg.z1) // 2), ((wg.x0 + wg.x1) // 2, wg.z0),
                       ((wg.x0 + wg.x1) // 2, wg.z1)):
            ys = surf.get((x, z))
            if ys is None or ys - top < 4:
                continue
            y = top + 2 + (ys - top - 3) // 2
            v = bp.get(x, y, z)
            if v and B.SHAPE[v] == "cube" and B.OPAQUE[v] and bp.get(x, y + 1, z) not in (None, 0):
                bp.set(x, y, z, window)


def eave_tips(eng, wings, top, ov, mat, st, skip):
    """Turned-up eave corners and ridge ornaments (pagoda and temple roofs of the Prefectures and the Elder Remnant)."""
    bp = eng.bp
    for wg in wings:
        if not wg.is_rect():
            continue
        X0, Z0, X1, Z1 = wg.x0 - ov, wg.z0 - ov, wg.x1 + ov, wg.z1 + ov
        for (cx, cz, f) in ((X0, Z0, S_), (X1, Z0, S_), (X0, Z1, N_), (X1, Z1, N_)):
            if (cx, cz) in skip:
                continue
            bp.set(cx, top + 1, cz, mat)
            if bp.get(cx, top + 2, cz) in (None, 0):
                bp.set(cx, top + 2, cz, st, f)


def flat(eng, wings, top, parapet, skip, rail=None):
    """A flat roof: the top slab is the roof; a parapet (or a railing on a roof terrace) runs round its edge."""
    if not parapet and not rail:
        return
    bp = eng.bp
    union = set()
    for wg in wings:
        union |= wg.cells
    bp.phase = PH_ROOF
    for c in union:
        if c in skip:
            continue
        if any((c[0] + dx, c[1] + dz) not in union for dx, dz in NEIGH):
            if bp.get(c[0], top + 1, c[1]) in (None, 0):
                bp.set(c[0], top + 1, c[1], rail or parapet)


def dome(eng, wg, top, mat, finial=None, drum=0, drum_mat=None, window=None):
    """A hemispherical shell over a wing (its largest inscribed circle), on an optional drum, crowned by a finial."""
    bp = eng.bp
    bp.phase = PH_ROOF
    cx = (wg.x0 + wg.x1) / 2.0
    cz = (wg.z0 + wg.z1) / 2.0
    r = min(wg.width, wg.depth) / 2.0 - 0.5
    if r < 2:
        return None
    y0 = top + 1
    ring = [(x, z) for x in range(wg.x0, wg.x1 + 1) for z in range(wg.z0, wg.z1 + 1)
            if r - 0.75 <= ((x - cx) ** 2 + (z - cz) ** 2) ** 0.5 <= r + 0.25]
    for i in range(drum):
        for (x, z) in ring:
            bp.set(x, y0 + i, z, drum_mat or mat)
        if window and i == drum // 2:
            for (x, z) in ring[::3]:
                bp.set(x, y0 + i, z, window)
    y0 += drum
    rr = int(r + 1)
    for dy in range(0, rr + 1):
        for x in range(wg.x0, wg.x1 + 1):
            for z in range(wg.z0, wg.z1 + 1):
                d = ((x - cx) ** 2 + (dy * 1.05) ** 2 + (z - cz) ** 2) ** 0.5
                if r - 0.85 <= d <= r + 0.3:
                    bp.set(x, y0 + dy, z, mat)
    apex = y0 + int(r * 0.96) + 1
    if finial:
        ix, iz = int(round(cx)), int(round(cz))
        bp.set(ix, apex, iz, finial)
        bp.set(ix, apex + 1, iz, finial)
    return apex


def spire(eng, wg, top, mat, st, finial=None, rise=2):
    """A steep pyramid (rise 2 or 3 per step) over a square wing: church towers, watchtowers, pagoda finials."""
    bp = eng.bp
    bp.phase = PH_ROOF
    X0, Z0, X1, Z1 = wg.x0, wg.z0, wg.x1, wg.z1
    i = 0
    y = top + 1
    while X0 + i <= X1 - i and Z0 + i <= Z1 - i:
        x0, z0, x1, z1 = X0 + i, Z0 + i, X1 - i, Z1 - i
        for r in range(rise):
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    edge = x in (x0, x1) or z in (z0, z1)
                    if not edge:
                        continue
                    if r < rise - 1 or (x1 - x0 <= 1 and z1 - z0 <= 1):
                        bp.set(x, y + r, z, mat)
                    else:
                        f = S_ if z == z0 else N_ if z == z1 else E_ if x == x0 else W_
                        bp.set(x, y + r, z, st, f)
        y += rise
        i += 1
    cxm, czm = (X0 + X1) // 2, (Z0 + Z1) // 2
    if finial:
        bp.set(cxm, y, czm, finial)
        bp.set(cxm, y + 1, czm, finial)
        return y + 1
    return y
