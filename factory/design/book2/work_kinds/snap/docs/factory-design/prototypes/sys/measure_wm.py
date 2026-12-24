import sys, time, random
sys.path.insert(0, "/home/user/sentient_npc_worldsim_xxx_medacurt")
from sentient.world.worldmap2 import WorldMap2
from sentient.ai import routes as R
t0 = time.time()
wm = WorldMap2(4242, 2048)
wm.build()
print("wm build %.1f s" % (time.time() - t0), "rivers", len(wm.rivers), "roads", len(wm.roads), "sites", len(wm.sites), "lakes2", len(getattr(wm, "lakes2", [])))
rng = random.Random(1)
pts = [(rng.uniform(200, 1800), rng.uniform(200, 1800)) for _ in range(4000)]
t0 = time.time()
for x, z in pts:
    wm.column(x, z)
dt = time.time() - t0
print("wm.column %.1f us" % (dt / len(pts) * 1e6))
lm = R.landmap(wm)
t0 = time.time()
for x, z in pts:
    lm.column(x, z)
dt = time.time() - t0
print("lm.column (cold) %.1f us" % (dt / len(pts) * 1e6))
t0 = time.time()
for x, z in pts:
    lm.column(x, z)
dt = time.time() - t0
print("lm.column (warm) %.2f us" % (dt / len(pts) * 1e6))
# features_near per 64-cell
t0 = time.time()
n = 0
for x, z in pts:
    n += len(wm.features_near(x, z))
print("features_near %.2f us, avg feats %.1f" % ((time.time() - t0) / len(pts) * 1e6, n / len(pts)))
# a 128x128 exact column sweep
t0 = time.time()
cx, cz = 1000, 1000
for dx in range(-64, 64):
    for dz in range(-64, 64):
        wm.column(cx + dx, cz + dz)
print("128x128 exact sweep %.2f s" % (time.time() - t0))
