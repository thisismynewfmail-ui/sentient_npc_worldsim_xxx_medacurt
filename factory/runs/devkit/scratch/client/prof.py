"""prof.py <variant>: which functions allocate in the suite's steady scene (V8's sampling heap profiler, 16-byte interval)."""
import json, os, re, sys
sys.argv, args = [sys.argv[0]], sys.argv[1:]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "heap.py")).read().split("for var in sys.argv[1:]:")[0])
T.RUN_JS = "import * as INSP from 'node:inspector';\n" + T.RUN_JS.replace("while (fr < 600) measure(true, wins);", """
  const ses = new INSP.Session(); ses.connect(); let prof = null;
  ses.post('HeapProfiler.startSampling', { samplingInterval: 16, includeObjectsCollectedByMinorGC: true, includeObjectsCollectedByMajorGC: true }, () => {});
  for (let i = 0; i < 600; i++) { n++; if (i % 90 === 89) flip(false); move(n); advance(1 / 60); D.update(1 / 60, cam); }
  ses.post('HeapProfiler.stopSampling', (e, r) => { prof = r.profile; });
  const tot = {}; const walk = (nd, path) => { const f = nd.callFrame, nm = f.functionName + ' ' + f.url.split('/').slice(-1)[0] + ':' + (f.lineNumber + 1); const p2 = path.concat(nm); if (nd.selfSize) tot[p2.slice(-3).join(' < ')] = (tot[p2.slice(-3).join(' < ')] || 0) + nd.selfSize; for (const c of nd.children) walk(c, p2); };
  walk(prof.head, []);
  globalThis.__prof = Object.entries(tot).sort((a, b) => b[1] - a[1]).slice(0, 24).map(([k, v]) => [k, +(v / 600).toFixed(1)]);
  while (fr < 600) measure(true, wins);""").replace("gc: !!globalThis.gc, builtAll", "prof: globalThis.__prof, gc: !!globalThis.gc, builtAll")
code = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "heap.py")).read()
loop = "for var in sys.argv[1:]:" + code.split("for var in sys.argv[1:]:")[1].replace('print(os.path.basename(var), json.dumps(h.get("alloc"))', 'a = h.get("alloc") or {}\n        for k, v in a.get("prof") or []: print("   %6.1f  %s" % (v, k))\n        print(os.path.basename(var), a.get("heapPerFrame")')
sys.argv += args
exec(loop)
