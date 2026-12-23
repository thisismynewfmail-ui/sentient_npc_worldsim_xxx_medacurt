P='web/js/hollow/chores.js'; s=open(P,encoding='utf-8').read()
def sub(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
sub("WORK_MIN = 0.2, CRATE_MIN = 0.45;                // (a crate takes more room before the unit's own trunk)",
    "WORK_MIN = 0.2, CRATE_MIN = 0.45, TOOL_MIN = 0.45;   // (a crate takes more room before the unit's own trunk, a long tool before its shoulder)")
sub("w < (prop === 'crate' ? CRATE_MIN : WORK_MIN)","w < (prop === 'crate' ? CRATE_MIN : has(TOOL_LEN, prop) ? TOOL_MIN : WORK_MIN)")
sub("clamp(u, 0.95 * Hh, 1.15 * Hh) : clamp(u, 0.45 * Hh, 0.75 * Hh);","clamp(u, 0.95 * Hh, 1.15 * Hh) : clamp(u, 0.45 * Hh, (style === 'lift' ? 0.55 : 0.75) * Hh);")
sub("        // (a long tool stays below the shoulder: overhead its way goes wider than is known to be free)\n",
    "        // (a long tool stays below the shoulder: overhead its way goes wider than is known to be free; a lift is taken at the waist,\n        // the hands rising to it close before the body)\n")
sub("      H.lean = lean < bend ? lean : bend; H.cy = cy; H.hx = 0.3;","      H.lean = lean < bend ? lean : bend; H.cy = cap < 9 ? 0 : cy; H.hx = 0.3;")
open(P,'w',encoding='utf-8').write(s)
