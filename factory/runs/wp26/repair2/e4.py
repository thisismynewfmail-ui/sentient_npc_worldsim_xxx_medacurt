P='web/js/hollow/chores.js'; s=open(P,encoding='utf-8').read()
def sub(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
sub('''      for (let i = 1; i <= 9 && TI[8] > 0.03; i++) {
        const a = 0.1 * i, was = TI[8], y0 = hipsY, k1 = B.thighLen * Math.cos(a + hipA), y1 = Math.max(k1, k1 + B.shinLen * Math.cos(hipA - knA - a));
        TI[0] = H.lean + tiltH; TI[5] = (y1 + B.hipsH) * S;
        tiltFor();
        if (TI[8] > was - 0.01) { TI[8] = was; hipsY = y0; break; }
        H.hip = a; H.kn = -2 * a; H.an = a; hipsY = y1;
      }
''','''      // (the first few degrees lower it hardly at all: each bend judged by itself, the least that brings the hand nearest kept)
      let best = TI[8], y0 = hipsY;
      for (let i = 1; i <= 9 && best > 0.03; i++) {
        const a = 0.1 * i, k1 = B.thighLen * Math.cos(a + hipA), y1 = Math.max(k1, k1 + B.shinLen * Math.cos(hipA - knA - a));
        TI[0] = H.lean + tiltH; TI[5] = (y1 + B.hipsH) * S;
        tiltFor();
        if (TI[8] < best - 0.01) { best = TI[8]; y0 = y1; H.hip = a; H.kn = -2 * a; H.an = a; }
      }
      TI[8] = best; hipsY = y0;
''')
open(P,'w',encoding='utf-8').write(s)
P='tests/test_hollow_chores.py'; s=open(P,encoding='utf-8').read()
sub('''        for (const x of [r, l]) { best = Math.min(best, body(x)); if (Math.abs(x.x)''','''        if (!on && !k._hands) return;                                          // (home: what an idle unit does with its hands - its own head scratched - is its own)
        for (const x of [r, l]) { best = Math.min(best, body(x)); if (Math.abs(x.x)''')
open(P,'w',encoding='utf-8').write(s)
