SEATS_NEW = "seats: [[1, -3, 0, 0], [0, -3, 0, 0], [-1, -3, 0, 0]], pose: 'wheel'"
SEATS_OLD = "seats: [[-0.9, -3, 0, 0], [0, -3, 0, 0], [0.9, -3, 0, 0]], pose: 'wheel'"
HANG = "      dev.va.visible = full && this._occOf(dev.key).length > 0;             // (cuffs, a mask, a lens: gone when she is)\n"
FROZEN = """    if (dev.gBroken || dev.sm.gr < 0.95) {
""" + HANG + """      if (dev.bat) dev.bat.set(dev);
      if (this.standins && this.standins.device) this.standins.device(this, dev, f);
      return;
    }
"""
MUT = [
 ("F2 the old seats, the new suite", "all", [(DEV, SEATS_NEW, SEATS_OLD)], ["its own seats where the server holds her", "the hub's crowd"]),
 ("F2 the new seats, the old suite (no walk cells)", "all", [("suite@3756b6c",)], ["its own seats where the server holds her"]),
 ("F4 a frozen device not looked at by the crowd (as it was)", "all", [(DEV, FROZEN, """    if (dev.gBroken || dev.sm.gr < 0.95) {
""" + HANG + """      if (dev.bat) dev.bat.set(dev);
      return;
    }
""")], ["is frozen, not who is in it", "is drawn in it no longer"]),
 ("F4 only a growing one looked at", "all", [(DEV, FROZEN, FROZEN.replace("if (this.standins && ", "if (!dev.gBroken && this.standins && "))], ["is frozen, not who is in it", "is drawn in it no longer"]),
 ("F4 only a broken one looked at", "all", [(DEV, FROZEN, FROZEN.replace("if (this.standins && ", "if (dev.gBroken && this.standins && "))], ["is frozen, not who is in it"]),
 ("F6 the origin turned the wrong way", "all", [(DEV, "ax = gax[0] - (o[0] * dev.cos + o[2] * dev.sin); ay = gax[1] - o[1]; az = gax[2] - (-o[0] * dev.sin + o[2] * dev.cos);",
   "ax = gax[0] - (o[0] * dev.cos - o[2] * dev.sin); ay = gax[1] - o[1]; az = gax[2] - (o[0] * dev.sin + o[2] * dev.cos);")], ["stands on its tile's g.ax at every facing"]),
 ("F6 the row not moved with its device", "all", [(DEV, "    if (dev.bat) dev.bat.setMatrix(dev);\n", "")], ["its row goes with it"]),
 ("F7 only three's form of the ray (as it was)", "all", [(DEV, "if (!ray || !ray.origin || !(ray.direction || ray.dir)) return null;", "if (!ray || !ray.origin || !ray.direction) return null;")], ["the player's own ray"]),
 ("F7 the ray not turned into the device's frame", "all", [(DEV, "const dx = d.x * dev.cos - d.z * dev.sin, dy = d.y, dz = d.x * dev.sin + d.z * dev.cos;", "const dx = d.x, dy = d.y, dz = d.z;")], ["the player's own ray"]),
 ("F5 the Memory Loom's frame() 0.1 ms slower", "all,heap", [(DEV, "    v.hazeDv.uI += glowStep((0.22 * k * pw * dev.look.hazeK) - v.hazeDv.uI);\n",
   "    v.hazeDv.uI += glowStep((0.22 * k * pw * dev.look.hazeK) - v.hazeDv.uI);\n    { let q = 0; for (let i = 1; i < 60000; i++) q += Math.sqrt(i); if (q < 0) sm.on = 0; }\n")], ["frame() at most 0.05 ms a device"]),
 ("F4 only a broken one looked at (again: the growing case frozen first)", "all", [(DEV, FROZEN, FROZEN.replace("if (this.standins && ", "if (dev.gBroken && this.standins && "))], ["is frozen, not who is in it"]),
 ("F3 the loom as it was (devices.js of 5800772), the new suite", "all,people", [("at@5800772", DEV)], ["nothing solid of it in a head in any drawn frame"]),
 ("F3 not waiting for her to be drawn in it", "all,people", [(DEV, "const m = D._modelIn(e);", "const m = D._model(e);")], ["nothing solid of it in a head in any drawn frame"]),
 ("F3 the halo resting where it did (2.04 m)", "all,people", [(DEV, "const HALO_REST = [0, 2.26, 0.36];", "const HALO_REST = [0, 2.04, 0.36];")], ["nothing solid of it in a head in any drawn frame"]),
 ("F3 the lens's arm out before the halo is on her", "all,people", [(DEV, "    if (!v.worn) v.arms.hide(3);\n", "    if (!f.full || !m) v.arms.hide(3);\n"),
   (DEV, "    if (!v.worn) { v.lensGlowDv.uI += glowStep(-v.lensGlowDv.uI); v.arms.commit(); return; }\n", "    if (!m || !f.full) { v.arms.commit(); return; }\n"),
   (DEV, "    v.lensK = v.worn ? v.lensK + (1 - v.lensK) * ea : 0;\n", "    v.lensK = 1;\n")], ["nothing solid of it in a head in any drawn frame"]),
 ("F3 the halo not carried by her head on its way down", "all,people", [(DEV, "      if (lift > 0) { dx += nx * lift;", "      if (lift > 1e9) { dx += nx * lift;")], ["nothing solid of it in a head in any drawn frame"]),
 ("F3 the halo rising at the old rate", "all,people", [(DEV, "(m ? 6 : 12)", "6")], ["nothing solid of it in a head in any drawn frame"]),
 ("F3 the lens never opened", "all,people", [(DEV, "      v.worn = dx * dx + dy * dy + dz * dz < 0.0036;\n", "      v.worn = false;\n")], ["through the game's own path"]),
 ("F4 (run with F3 ) what hangs on her joints left behind in a broken device (as it was)", "all", [(DEV, HANG, "")], ["what a kind hangs on her joints"]),
 ("F4 (run with F3 ) what hangs on her joints gone while she is still in it", "all", [(DEV, HANG, "      dev.va.visible = false;\n")], ["what a kind hangs on her joints"]),
 ("F3 the ring raised, its stalk not leaned back", "all,people", [(DEV, "[[0, 0.12, 0.56], [0, 0.5, 0.65], [0, 0.95, 0.85], [0, 1.32, 0.99], [0, 1.6, 0.98], [0, 2.05, 0.95], [0, 2.42, 0.86], [0, 2.58, 0.6],",
   "[[0, 0.12, 0.56], [0, 0.9, 0.72], [0, 1.6, 0.86], [0, 2.08, 0.81], [0, 2.32, 0.7], [0, 2.5, 0.5],")], ["touches none of the loom's own bones"]),
 ("M the merge's own: the dark machine's clock emptied every frame (factory-next's line)", "all", [(DEV, "    if (L.on !== dark) { L.on = dark; L.idle.fill(0); }\n", "    if (L.on !== dark) { L.on = dark; L.idle.fill(0); }\n    if (dark) dev.acc = 0;\n")], ["is frozen, not who is in it"]),
 ("F3 the inner fingers as they were", "all,people", [(DEV, "[x * 1.3, 1.18, 0.69], [x * 1.4, 1.3, 0.79]]", "[x * 1.3, 1.22, 0.66], [x * 1.35, 1.33, 0.66]]")], ["touches none of the loom's own bones"]),
]
