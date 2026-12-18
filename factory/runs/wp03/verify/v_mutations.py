"""Verifier probe: defects the builder's mutations did not try, injected in-process into SPECS; which sections see them."""
import copy, importlib.util, os, sys, io, contextlib
ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("treg", os.path.join(ROOT, "tests", "test_hollow_registry.py"))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
K = T.K
SECTIONS = (T.todays_values, lambda: T.v1_tables(5), lambda: T.other_sites(5), T.accessors, T.strings)

def trial(name, mutate):
    why = []
    saved = copy.deepcopy(K.SPECS)
    v1 = copy.deepcopy(K.V1)
    try:
        mutate()
        K._derive()
        T.FAILS.clear()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            for s in SECTIONS:
                s()
        n = len(T.FAILS)
        why = [f[:90] for f in T.FAILS[:1]]
    finally:
        K.SPECS.clear(); K.SPECS.update(saved)
        K.V1.clear(); K.V1.update(v1)
        K._COMPILED.clear(); K._derive()
    print("%-70s %s (%d FAIL) %s" % (name, "caught" if n else "MISSED", n, why if n else ""))

def body(k, **kw):
    def m():
        K.SPECS[k]["body"] = dict(K.SPECS[k]["body"], **kw)
    return m

trial("baseline (expect MISSED: 0 FAIL)", lambda: None)
trial("memory touch: head PAIN 0.2 (D4: no needle, no pain)", body("memory", touches=(("head", "pain", 0.2),)))
trial("maw touch: hands GRAB 0.2", body("maw", touches=(("l_hand", "grab", 0.2), ("r_hand", "grab", 0.2))))
trial("echo touch: head pain 0.15", body("echo", touches=(("head", "pain", 0.15),)))
trial("maw describe: 'a glyph seared into her hand'", lambda: K.SPECS["maw"].__setitem__("describe", "An arch: a glyph seared into her hand."))
trial("berth temp_band (35.0, 38.5) (v1 clamps 35.9-37.7)", body("berth", temp_band=(35.0, 38.5)))
trial("frame st step gem 0.05 -> 0.5", lambda: K.SPECS["frame"]["st"].__setitem__("gem", 0.5))
trial("cocoon v1 entry gate bone >= 0.95 (a v1 gate nobody had)", lambda: K.SPECS["cocoon"].__setitem__("entry", [["med.bone", ">=", 0.95]]))
trial("organ v1 entry gate hoarse < 0.2", lambda: K.SPECS["organ"].__setitem__("entry", [["med.hoarse", "<", 0.2]]))
trial("loom v1 session cap_h 4.0 (v1: until the strain exit)", lambda: K.SPECS["loom"].__setitem__("session", {"kind": "session", "cap_h": 4.0}))
trial("frame v1 stops: blood loss 0.30 (STOP_LOSS 0.32)", lambda: K.SPECS["frame"].__setitem__("stops", [[["body.blood_loss", ">=", 0.30]], [["body.consciousness", "<", 0.3]]]))
trial("dynamo v1 stops dropped", lambda: K.SPECS["dynamo"].__setitem__("stops", []))
trial("cradle v1 med hush in 0.05 (HUSH_UP 0.04)", lambda: K.SPECS["cradle"]["med"].__setitem__("hush", {"in": 0.05, "cap": 1.0}))
trial("echo exit why 'voice'", lambda: K.SPECS["echo"].__setitem__("exit", [([["med.voice", "is", True]], ("@wants", "berth"), "voice")]))
trial("skinvat skin chore w 1.2", lambda: K.SPECS["skinvat"]["chores"][0].__setitem__("w", 1.2))
trial("cocoon crack chore when grow >= 0.9", lambda: K.SPECS["cocoon"]["chores"][0].__setitem__("when", [["dev.st.grow", ">=", 0.9]]))
trial("loom collect chore unseen_h 2.0 (DELIVER_H)", lambda: K.SPECS["loom"]["chores"][0].__setitem__("unseen_h", 2.0))
trial("frame fit hist dropped", lambda: K.SPECS["frame"].__setitem__("fit", {}))
trial("berth not care", lambda: K.SPECS["berth"].__setitem__("care", False))
trial("cradle mind modes reordered", lambda: K.SPECS["cradle"]["mind"].__setitem__("modes", ("haze", "drift", "calm", "wake_panic", "despair", "doze")))
