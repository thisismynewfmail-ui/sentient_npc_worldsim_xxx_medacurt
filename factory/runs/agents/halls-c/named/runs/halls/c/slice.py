# slice.py <hv dir> <x|y|z> <local value> <a0> <a1> <b0> <b1> ... : planes of the hive's voxels as text (x: z across, y up; z: x across, y up; y: x across, z down)
import json, struct, sys
hv = sys.argv[1]; D = json.load(open(hv + "/data.json")); P = D["plan"]
names = {b["id"]: b["name"] for b in (D["registry"]["blocks"] if "blocks" in D["registry"] else D["registry"])}
b = [w for w in P["wells"] if w["id"] == "column"][0]["box"]; ox = (b[0] + b[3] + 1) // 2 - 30; oz = (b[2] + b[5] + 1) // 2 - 30; oy = P["surf"]
raw = open(hv + "/world.bin", "rb").read(); C = {}; o = 0
while o < len(raw):
    n, = struct.unpack_from("<I", raw, o); o += 4; cx, cz = struct.unpack_from("<ii", raw, o + 4); C[cx, cz] = o + 20; o += n
S = {"hollow_bone": "B", "hollow_deck": "D", "hollow_grate": "g", "hollow_lamp": "L", "hollow_bars": "|", "hollow_vein": "v", "hollow_conduit": "P", "hollow_glass": "G", "hollow_stairs": "s", "hollow_door": "o", "hollow_flesh": "f", "hollow_resin": "r"}
def at(x, y, z):
    X, Y, Z = x + ox, y + oy, z + oz; q = C.get((X >> 4, Z >> 4))
    if q is None: return " "
    i, = struct.unpack_from("<H", raw, q + 2 * ((((X & 15) << 4) | (Z & 15)) * 128 + Y))
    if i == 0: return "."
    m = names.get(i, "?"); return S.get(m, "d" if m.startswith("hdev") or m.startswith("hollow_") and not m.startswith("hollow_c") else "#")
a = sys.argv[2:]
while len(a) >= 6:
    ax, v, a0, a1, b0, b1 = a[0], *map(int, a[1:6]); a = a[6:]
    print(f"-- {ax}={v}  across {a0}..{a1}")
    if ax == "y":
        for z in range(b0, b1 + 1): print("%4d " % z + "".join(at(x, v, z) for x in range(a0, a1 + 1)))
    else:
        for y in range(b1, b0 - 1, -1): print("%4d " % y + "".join(at(v, y, k) if ax == "x" else at(k, y, v) for k in range(a0, a1 + 1)))
