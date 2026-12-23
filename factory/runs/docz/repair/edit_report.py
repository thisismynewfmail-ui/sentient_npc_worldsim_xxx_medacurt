"""report.md brought up to the repaired branch.  Every old text must stand exactly once.  Values from values.json."""
import json
import os

R = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/docz/"
V = json.load(open(R + "repair/values.json", encoding="utf-8"))
t = open(R + "repair/report_before.md", encoding="utf-8").read()


def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:100])
    t = t.replace(a, b)


# ---- the head
sub("""words suite passes. The registry suite's R-9 check passes; the suite itself is red here only on its two wall-clock limits
(section 2).
""", """words suite passes. The registry suite's R-9 check passes; the suite itself is red here only on its two wall-clock limits
(section 2).

**After the verdict**: the verifier found two wrong sentences in the ledger section of `docs/hollow.md` (what heat follows
within a beat, and which dropped hives stay in memory). Both findings are right and both are corrected (section 7).
""")
sub("Branch `fp/docz`, made from `factory` at 3756b6c, which has not moved since.",
    "Branch `fp/docz`, now at %(head)s, made from `factory` at 3756b6c, which has not moved since." % V)

# ---- 1. commits
sub("Thirteen, all signed, all with the two attribution lines:", "Fifteen, all signed, all with the two attribution lines. "
    "The last two are the repair's:")
sub("""| 31b4939 | docs: the allocator's time is judged on seven rounds, as its suite does |
""", """| 31b4939 | docs: the allocator's time is judged on seven rounds, as its suite does |
| 514c29c | docs: heat reads its target inside the beat; a beaten hive's table stays |
| dc0a4d6 | docs: who uses the Hollow's test helpers, and two checks of its ledger suite |
""")
sub("`docs/hollow.md` went from 1,108 to 1,776 lines,", "`docs/hollow.md` went from 1,108 to 1,781 lines,")

# ---- 2. checks
sub("""All on this branch, with a load average of 28 to 47 on 4 cores. The words and registry suites ran on 8fdab6e, the last
commit that touches `docs/hollow.md`. The one after it corrects a number in `docs/testing.md`, which neither suite reads.
""", """All on this branch. The first five rows and `owncheck.py` ran again after the repair, on the last commit, in a container
that had just restarted (load 0 to 8). The rows between them are the builder's, at a load average of 28 to 47 on 4 cores.
The restart deleted the builder's logs and the scripts in `out/docz/`; the repair's logs are in `logs/`.
""")
sub("""| `tests/test_hollow_words.py` | 8fdab6e | rc=0, 0 failures, 37 s |
| `tests/test_hollow_registry.py` (timed lane) | 8fdab6e | rc=1: 358 checks pass, among them R-9's ("the 32 documented hold.m modes are docs/hollow.md's (32)"); **2 wall-clock limits red**: R-11's fixtures 9.50 s (limit 1.5 s), the suite 17.67 s (limit 3 s) |
| R-9's other two conditions, by script (`out/docz/r9.py`) | 31b4939 | both hold |
""", """| `tests/test_hollow_words.py` | dc0a4d6 | %(words)s |
| `tests/test_hollow_registry.py` (timed lane) | dc0a4d6 | rc=1: 358 checks pass, among them R-9's ("the 32 documented hold.m modes are docs/hollow.md's (32)"); %(reg)s |
| `tests/test_hollow_econz.py` | dc0a4d6 | %(econz)s |
| the page against the measured code (`repair/page_check.py`) | dc0a4d6 | %(page)s |
| R-9's other two conditions, links, anchors, tables, code spans, quoted names (the verifier's scripts, `repair/static_only.sh`) | dc0a4d6 | %(static)s |
""" % V)
sub("`tools/hivetwin.py --self-test`", "`tests/hivetwin.py --self-test`")
sub("| `tests/test_hollow_logistics.py`, `test_hollow_econz.py`, `test_hollow_framework2.py`,",
    "| `tests/test_hollow_logistics.py`, `test_hollow_framework2.py`,")
sub("| `owncheck.py` | 31b4939 | CLEAN, 4 files |", "| `owncheck.py` | %(head)s | %(own)s |" % V)
sub("""**The registry suite's two red lines** are "R-11's fixture hives run in under 1.5 s" and "the suite runs in under 3 s". My
last run measured both clocks: 19.1 s on the wall for 3.6 s of processor time, so it spent most of its time waiting for a
processor (load 42 on 4 cores).""", """**The registry suite's two red lines** are "R-11's fixture hives run in under 1.5 s" and "the suite runs in under 3 s". The
builder's last run measured both clocks: 19.1 s on the wall for 3.6 s of processor time, so it spent most of its time
waiting for a processor (load 42 on 4 cores).""")
sub("""One run on a quiet machine should still confirm it on this branch.
""", """After the restart the suite
was not green either: its first run, on an idle but cold machine, took 3.07 s (R-11 passed, 1.48 s), and every later run was
slower beside other packages' runs. So I ran the base and the branch in turn, three times each (`repair/reg_ab.sh`): the
same two lines are red on both, with 3.0 to 3.9 s of processor time on the base and 3.4 to 3.8 s on the branch. The branch
changes no code. It is not a regression, but no run of this branch has yet been inside the 3 s limit.
""")
sub("""  there word for word was read. It is a rewording, or a later package replaced it, or it belongs in a file that is not mine.
""", """  there word for word was read. It is a rewording, or a later package replaced it, or it belongs in a file that is not mine.
  That reading still missed two sentences of the economy closer's delta (section 3, last row): the verifier found them.
""")

# ---- 3. the econz row
sub("| econz | applied |\n", """| econz | applied. Two of its sentences were wrong here until the repair. "The other instantaneous lines (torque, rhythm, flow, nerve, calm) read their targets as the beat ends" had been written as if heat did so too. "A hive beat2 has beaten is held by background's I/O queue and budget until the world's unload clears them with `economy.forget()`" had been left out. Both are in now, the second without saying that `forget()` clears the queue and the budget: it clears only the kept tables |
""")

# ---- 5. deviations
sub("""3. **Thirteen commits, where the brief says "one or a few".** The first two carry the text of the deltas, the third the
   testing rows; the others are small follow-ups.""", """3. **Fifteen commits, where the brief says "one or a few".** The first two carry the text of the deltas, the third the
   testing rows; the others are small follow-ups, the last two the repair.""")

# ---- 6. for others
sub("""* **Suites outside the Hollow without a row**:""", """* **A line whose only maker is broken stands still** (`economy.lines_settle`, for whoever holds `economy.py`; the same on
  every branch I looked at: `factory`, `fp/integ`, `fp/hot1`, `fp/wp30`). The function leaves broken makers out and skips a
  line that has none left, so the line neither falls nor leaks. A game day after the only Heart of a stand-in hive breaks,
  flow is still 0.7; with the Heart whole and empty it is 0.1. Sap likewise: 0.7 against 0.1. So breaking a line's last
  maker shelters the line. I found no rule in the design that asks for this and no check on it. The page does not describe it.
* **When WP-30 merges**, "(nothing does yet)" in the sentence on dropped hives is no longer true: its `manager.shutdown`
  clears the tables, the queue and the budget. The new wording is in `doc_delta.md` section 2.
* **Suites outside the Hollow without a row**:""")

# ---- 7. the repair
t = t.rstrip("\n") + """

## 7. The repair after the verdict

The verdict on 31b4939 was FAIL, with two findings. I confirmed both in the code and measured them on stand-ins before
changing the page (`repair/measure.py`).

| finding | the page said | the page says now |
|---|---|---|
| 1, bug | heat reads its target as the beat ends, like the other instantaneous lines | all but heat do. Heat reads it again inside the beat, whenever someone comes to or goes from a device that makes heat or needs it, and at each turn of a power maker that makes heat too (today the wheel) |
| 2, minor | a dropped hive's table is let go with it, without exception | a hive `beat2` has run on is the exception: the background's I/O queue and budget still hold it, and so its table stays, until a world's unload clears them (nothing does yet) or another hive of the same id has its first beat |

The measurement behind finding 1, 120 clock s after a woman lands 30 s in:

| line | beats of 1 s | of 20 s | one of 120 s | "read as the beat ends" would give |
|---|---|---|---|---|
| heat | 0.82194 | 0.82194 | 0.82194 | 0.92642 |
| torque, for comparison | 0.86582 | 0.87705 | 0.89267 | 0.89267 |

It also showed three inexact statements in the same bullet, corrected in the same commit:

* "A line no built device makes keeps its founding value" is not true of heat. It goes to 1.0 on a deck where nothing needs
  heat and to 0 where something does.
* Nor is it true of brine once a String is built: brine then leaks, 0.60 to 0.12 in a game day.
* Temper follows the hive's alarm, not who works.

**The proof.** `repair/page_check.py` measures the code and compares the page's sentences with it. %(proof)s

**The small things the verdict named.** `docs/testing.md` no longer says that several suites share `tests/hivewalk.py`, and
the ledger suite's row names its Cocoon check and its check of the care reserve (dc0a4d6). `tests/hivetwin.py` has its
right folder in this report. I left one sentence of `docs/client.md` alone, "every `hollow_*` effect": it is an old one,
and WP-26's delta quotes it word for word as the text to replace. Six effects have no handler in the browser, before or
after WP-26; `doc_delta.md` section 3 names them for its closer.
""" % V
os.makedirs(R + "repair", exist_ok=True)
with open(R + "report.md", "w", encoding="utf-8") as f:
    f.write(t)
print("report.md written,", t.count("\n"), "lines")
