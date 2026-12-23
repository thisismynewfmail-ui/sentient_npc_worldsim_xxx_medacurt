"""R-5 at 66dabc8 on the demo's row (run in a tree where `demo` is registered): the reader is named, and its source holds the literal call."""
import os, sys, io, contextlib
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
import test_hollow_registry as T
K = T.K
from sentient.hollow import devices as D   # (registers the kinds: _reads_flag looks the module up)
print("WILL_READS of demo:", K.WILL_READS.get("demo"), "| mind.readers:", K.SPECS["demo"]["mind"]["readers"], "| will:", K.SPECS["demo"]["mind"]["will"])
for fl, fn in (("falter", "Demo.tick"), ("skew", "Demo.tick"), ("falter", "Demo.bg"), ("falter", "Demo.scores"), ("falter", "Demo.nowhere"), ("falter", "_ready")):
    try:
        print("%-8s %-14s %s" % (fl, fn, T._reads_flag("demo", fl, fn)))
    except Exception as e:
        print("%-8s %-14s %s: %s" % (fl, fn, type(e).__name__, e))
import re
rx = r"""(ah\.get\(|will\(\s*\w+,\s*)["']%s["']""" % "falter"
for t in ('KS.will(ah, "falter", BG)', 'kindspec.will(ah, "falter")', 'KS.will(her.ah, "falter", BG)', 'KS.will(n.d.get("ahold"), "falter", BG)', 'ah.get("falter", 0.0)', "KS.will(ah, 'falter', BG)", 'KS.will(ah, FLAG, BG)', 'W(ah, "falter", BG)', 'self.will(ah, "falter")', 'KS.will(None, "falter", BG)', 'ah["falter"]'):
    print("%-46s %s" % (t, bool(re.search(rx, t))))
