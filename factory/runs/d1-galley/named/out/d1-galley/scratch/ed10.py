exec(open('/tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-galley/scratch/ed5.py').read().split("F('sentient")[0])
G='web/js/hollow/kind_galley.js'; P='web/js/hollow/pose_galley.js'
F(P,[("hand: Object.freeze([0.43, 0.81]), end: 0.95","hand: Object.freeze([0.36, 0.87]), end: 0.975"),("L = B.lowerArm - 0.7, b","L = B.lowerArm - 0.5, b"),("(the bar lies 0.7 px short","(the bar lies half a pixel short"),
("HAND[3] = 0.16;","HAND[3] = 0.08;")])
F(G,[("LOOP_R = 0.09, LOOP_W = 0.125","LOOP_R = 0.08, LOOP_W = 0.115"),("0.012 * bump(t, butt, 0.02)","0.004 * bump(t, butt, 0.02)"),
("        a.fi[i] = fi; a.li[i] =" if False else "      a.fi[i] = fi; a.li[i] = OAR.lift * Math.sin(Math.PI * back) * go * s.cp;",
"""      a.fi[i] = fi; a.li[i] = OAR.lift * Math.sin(Math.PI * back) * go * s.cp;
      // (her limbs follow a pose a tenth of a second late: she is told where the oar will be then, so that her hands are on it now)
      let wl = w + s.hz * LEAD; if (wl >= 1) wl -= 1;
      const bl = wl < DRIVE ? 0 : (wl - DRIVE) / (1 - DRIVE);
      a.hf[i] = OAR.amp * Math.cos(Math.PI * (wl < DRIVE ? wl / DRIVE : 1 + bl)) * (1 - a.hold[i]) * s.cp + free * (1 - s.cp); a.hl[i] = OAR.lift * Math.sin(Math.PI * bl) * go * s.cp;"""),
("out.fi = a.fi[s]; out.li = a.li[s];","out.fi = a.hf[s]; out.li = a.hl[s];"),
])
