"""The two findings of the verdict in docs/hollow.md: the ledger's lines (heat's own rule) and the kept device tables
(a hive beat2 has run on).  Every old text must stand exactly once, or nothing is written; only the lines touched are
wrapped anew (120 characters, as the page is)."""
import textwrap

P = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-docz/docs/hollow.md"
t = open(P, encoding="utf-8").read()

# ---- 1. the "Lines" bullet, from "The stored lines' ..." line on
old1 = """  launch, a black start) are drawn when they happen. Instantaneous (torque, rhythm, flow, temper, nerve, calm and heat
  per deck) follow who works now: they read their targets as the beat ends and move toward them from its start, a
  transient within their own time constants (20-60 s; temper and heat 120 s). A line no built device makes keeps its
  founding value. Heat: made by labour and fevers, delivered by the Heart's flow, shared by need - each deck's heat
  moves toward that target within the beat in closed form (the comfort lamps switched at the crossing of 0.7). The
  cisterns: drinking first and never stopped (a debt when dry), the processes down to a 15 % reserve, the vines first to
  stop.
"""
new1 = ("launch, a black start) are drawn when they happen. Instantaneous (torque, rhythm, flow, temper, nerve, calm and "
        "heat per deck) follow who works now (temper follows the alarm). All but heat read their targets as the beat ends "
        "and move toward them from its start, a transient within their own time constants (20-60 s; temper 120 s). Heat "
        "(120 s) reads its target again inside the beat, whenever someone comes to or goes from a device that makes heat "
        "or needs it, and at each turn of a power maker that makes heat too (the wheel). The target is what labour and "
        "fevers make, delivered by the Heart's flow and shared by need: 1.0 on a deck where nothing needs heat, 0 where "
        "something does and none is made. Each "
        "deck's heat moves toward it within the beat in closed form (the comfort lamps switched at the crossing of 0.7). "
        "Any line but heat that no built device makes keeps its founding value (brine leaks once a String is built). The "
        "cisterns: drinking first and never "
        "stopped (a debt when dry), the processes down to a 15 % reserve, the vines first to stop.")

# ---- 2. the kept device tables
old2 = """next read check it whole. Outside a scope every read checks the kept table whole (one pass over the device set). A
dropped hive's table is let go with it, two hives held at once each keep theirs, and `economy.forget()` lets every kept
table go (a world unloaded). A kind's work passes its own occupancy to `economy.made` (`background.occ_of`), or `made`
reads the device's own; a make in a kind's `work()` reads its deck's power as it stands when it is worked - within a
long beat the cursor works it after the ledger, at the beat's end.
"""
new2 = ("next read check it whole. Outside a scope every read checks the kept table whole (one pass over the device set). A "
        "dropped hive's table is let go with it, two hives held at once each keep theirs, and `economy.forget()` lets every "
        "kept table go (a world unloaded). A hive `beat2` has run on is the exception: the background's I/O queue and "
        "budget still hold its record after it is dropped, and so its table stays, until a world's unload clears them "
        "(nothing does yet) or another hive of the same id has its first beat. A kind's work passes "
        "its own occupancy to `economy.made` (`background.occ_of`), or `made` reads the device's own; a make in a kind's "
        "`work()` reads its deck's power as it stands when it is worked - within a long beat the cursor works it after the "
        "ledger, at the beat's end.")


def fill(s, ind):
    return textwrap.fill(s, width=120, initial_indent=ind, subsequent_indent=ind, break_long_words=False,
                         break_on_hyphens=False) + "\n"


for old, new, ind in ((old1, new1, "  "), (old2, new2, "")):
    assert t.count(old) == 1, (t.count(old), old[:80])
    f = fill(new, ind)
    for ln in f.split("\n"):
        assert not ln.strip().startswith(("- ", "+ ", "* ", "> ", "# ", "|")), ln      # (no line that Markdown reads as a list)
    t = t.replace(old, f)
open(P, "w", encoding="utf-8").write(t)
print("written")
