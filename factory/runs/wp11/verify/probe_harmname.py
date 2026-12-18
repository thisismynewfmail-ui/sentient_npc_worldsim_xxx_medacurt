"""Verifier probe: wave 0's rule that a verb named for harm (devices.HARM_WORDS) is never a player's - compile_controls
applies it to care verbs only.  CONTROLS' own names need only lock, clamp, seal (release) and drain, bleed, seal
(sabotage).  Do hive levers and intensifier names compile as a player's sabotage, release or loot verb?"""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
sys.argv = [sys.argv[0]]
import test_hollow_panel as TP
P, DV = TP.P, TP.DV
for name, cls in (("restart", "sabotage"), ("unjam", "release"), ("start", "sabotage"), ("resume", "release"),
                  ("go_faster", "sabotage"), ("tighten", "release"), ("boost", "sabotage"), ("put", "release"),
                  ("insert", "loot"), ("shock", "sabotage"), ("more", "loot"), ("restart", "care")):
    class X(DV.Kind):
        kind = "vk_name"
        label = "V name"
        slots = 1
        def exposure(self, H, hive, dev, slot, n, sm):
            return {}
    setattr(X, "do_" + name, lambda self, *a: None)
    X.controls = P.Controls(verbs=[P.Verb(name, cls, label="It")])
    try:
        P.compile_controls(X, write_spec=False)
        print("%-10s %-9s -> compiled as a player's verb; Kind.verbs[%r] = %r" % (name, cls, name, X.verbs.get(name)))
    except Exception as e:
        print("%-10s %-9s -> refused (%s)" % (name, cls, str(e)[:70]))
