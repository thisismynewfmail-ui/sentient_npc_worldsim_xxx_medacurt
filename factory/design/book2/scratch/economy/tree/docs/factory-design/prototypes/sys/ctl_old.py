"""The fourteen existing kinds, given v2 control sets (their mechanics as they are at 7f1df70, plus small safe levers)."""
from ctl_base import K, W, P, V, S, St, L, C

KINDS = []

KINDS.append(K(
    "berth", "Transport Rack", slots=1, pose="supine (berth)", layout="one", where="the racks (v1) / beside the Shelf Wards (v2)",
    care_kind=True,
    head=W("head", "stasis", "readout", "Stasis", "held still since (game hours); the mist on / off (power 0.15 / 0.2)", ""),
    widgets=[
        W("held", "frozen", "note", "Held still", "her body as it was when the mist rose (the vitals block greys)", ""),
        W("held", "fog", "meter", "Lid fog", "st.fog 0-1", ""),
        W("machine", "field", "lamp", "Mist", "on / off; the rack's power draw", ""),
    ],
    verbs=[
        V("wake", "release", "slot", "Wake her gently", "occ, in stasis", "She is awake.", "the mist thins: she wakes over 20 clock s"),
        V("free", "release", "slot", "Open the pod", "occ (awake, or the plain way)", "", "she is out", "freed +0.35"),
        V("drain", "sabotage", "device", "Drain the pod's charge", "empty", "Someone is in it.",
          "the mist cannot rise in it until a Wright recharges it: the hive cannot park anyone here", "found +0.03"),
    ],
    seqs=[S("out", "release", "slot", "Let her out", [St("wake", "awake", gate="-", run="'waking' (20 clock s)"), St("free", "she is out")],
            note="`free` is offered at any time too: opened asleep she wakes inside it, as today")],
    cos=[C("fog", "range", "Lid fog", 0.6, "0-1 step 0.05 (existing)"), C("glow", "color", "Underside glow", "#5dff8a", "existing")],
    presets=[("Hive", "{fog: 0.6, glow: #5dff8a}"), ("Clear lid", "{fog: 0.1, glow: #5dff8a}"), ("Frost", "{fog: 0.9, glow: #b0e0ff}")],
    exposure=["held_s"],
    load="0 (a care kind)",
    logs=[("wake", "{name} woke in the pod")],
))

KINDS.append(K(
    "frame", "Harvest Frame", slots=1, pose="upright (frame)", layout="one", where="the hall (v1) / the Sanguine Hall (v2)",
    overload=True, override="Spring the clamps",
    head=W("head", "draw", "gauge", "Draw", "ml a game hour (0-300)", "mark 250: the hive's rate (x1.2 in a harvest hive)"),
    widgets=[
        W("held", "deficit", "meter", "Plasma deficit", "vit.deficit", "mark 0.55: the Cantor's rotation"),
        W("held", "gland", "meter", "The gland", "s.fill ml of her blood in it (0-350)", ""),
        W("held", "session", "meter", "Session", "ml / 800", ""),
        W("machine", "gem", "meter", "Gem", "st.gem 0-1 and st.gk", ""),
        W("machine", "flow", "meter", "Flow", "st.flow", ""),
    ],
    params=[P("pumps", "Ease the pumps", "x", 1.0, 0.3, 0.05, -1, "the draw slows (end time kept)")],
    verbs=[
        V("halt", "sabotage", "device", "Halt the draw", "drawing", "The draw is stopped.", "the pumps stop; a Wright restarts it", "+0.05 (existing)"),
        V("rinse", "care", "slot", "Rinse the gland back", "halted, the gland holds > 1 ml", "Halt the draw first.",
          "the gland's blood flows back into her (15 clock s)"),
        V("free", "release", "slot", "Unclamp her", "halted and the gland <= 1 ml (or nobody drawing)", "Rinse the gland back first.",
          "she is out", "freed +0.35"),
        V("choke", "sabotage", "device", "Choke the gland", "nobody drawing (empty, or halted and rinsed)", "Halt and rinse first.",
          "no gem grows until a Wright clears it", "found +0.05"),
        V("gem", "loot", "device", "Prise the half-grown gem", "st.gem >= 0.5", "Nothing to prise.", "its gem; the gland starts again",
          "found +0.03", item="gem_*"),
    ],
    seqs=[S("out", "release", "slot", "Unclamp her", [St("halt", "st.on is False", gate="-"), St("rinse", "the gland <= 1 ml", run="'rinsing'"),
                                                      St("free", "she is out")])],
    cos=[C("glow", "color", "Gland glow", "#5dff8a", "existing")],
    presets=[("Hive", "{glow: #5dff8a}"), ("Amber", "{glow: #ffbf50}")],
    exposure=["draw_ml", "held_s"],
    load="draw ml/h / 250 (0 halted)",
    logs=[("gem", "A gem: {k}"), ("faint", "{name} fainted"), ("halted", "The draw halted")],
    notes=["v2 change (the RX rule): every way out returns the gland's blood to her; today a free leaves it in the gland."],
))

KINDS.append(K(
    "cocoon", "Lithic Cocoon", slots=1, pose="sealed (cocoon)", layout="one", where="the gallery (v1) / Deep Rock (v2)",
    head=W("head", "grow", "gauge", "Geodes", "st.grow 0-1 (st.cr crystal clusters)", ""),
    widgets=[
        W("held", "bone", "gauge", "Bone", "med.bone (0.6-1.0)", "marks 0.72 the rotation, 0.6 the floor"),
        W("held", "nausea", "meter", "Nausea", "her nausea (the leach's)", ""),
        W("machine", "resin", "lamp", "Resin", "sealed / scored", ""),
    ],
    params=[P("leach", "Slow the leach", "x", 1.0, 0.3, 0.05, -1, "bone leached x leach; the geodes grow slower")],
    verbs=[
        V("water", "care", "slot", "Give her water", "occ", "", "thirst -0.3", cd="20 clock min"),
        V("score", "release", "slot", "Score the shell", "occ, not scored", "", "the shell scored round her", hold=2),
        V("free", "release", "slot", "Prise the shell open", "scored", "Score the shell first.",
          "she is out; ripe geodes fall at the stand", "freed +0.35", hold=3),
        V("sour", "sabotage", "device", "Sour the resin", "empty", "Someone is in it.", "this shell grows nothing until re-poured",
          "found +0.03"),
        V("geode", "loot", "device", "Break off a ripe geode", "st.grow >= 0.95", "Nothing is ripe.", "one gem; growth -0.25",
          "found +0.03", item="gem_*"),
    ],
    seqs=[S("out", "release", "slot", "Cut her out", [St("score", "scored", gate="-"), St("free", "she is out")])],
    cos=[C("amber", "color", "Resin hue", "#e8a040")],
    presets=[("Hive", "{amber: #e8a040}"), ("Honey", "{amber: #f0c060}")],
    exposure=["bone", "nausea", "held_s"],
    load="leach x bone rate / 0.03",
    logs=[("crack", "A shell cracked: {n} geodes")],
    notes=["No overload: it holds without power (the resin)."],
))

KINDS.append(K(
    "cradle", "Hush Cradle", slots=1, pose="curled (cradle)", layout="one", where="the cradles (v1) / the Recovery Wing (v2)",
    care_kind=True,
    head=W("head", "hush", "gauge", "Hush", "med.hush 0-1", "mark 0.35: 'rested' needs it"),
    widgets=[
        W("held", "sed", "meter", "Sedation", "her sedation", ""),
        W("held", "rested", "readout", "When she is moved on", "the Cantor's rested test: plasma, bone, strain, hoarse, hush - each met or not", ""),
        W("held", "mend", "readout", "Mending", "the parts mending", ""),
        W("machine", "vapour", "lamp", "Vapour", "on / off (power 0.1) / purged for her", ""),
    ],
    verbs=[
        V("purge", "care", "slot", "Purge the vapour", "occ, vapour on", "Her air is clean.",
          "clean air for her stay: sedation fades, no hush gained; mending goes on at half"),
        V("free", "release", "slot", "Cut her down", "occ", "", "she is out (sedation lingers 60-120 s unless purged first)", "freed +0.35"),
        V("resin", "loot", "device", "Scrape hush resin", "st.resin >= 1", "No resin yet.", "the condensate", item="hush_resin"),
    ],
    seqs=[S("out", "release", "slot", "Bring her down", [St("purge", "purged and sedation under 0.3", gate="-", run="'clearing'"),
                                                         St("free", "she is out")], note="`free` alone is offered too")],
    cos=[C("glow", "color", "Chrysalis glow", "#b388ff")],
    presets=[("Hive", "{glow: #b388ff}"), ("Pale", "{glow: #e0d0ff}")],
    exposure=["hush", "sed", "held_s"],
    load="hush rate (0 purged)",
    logs=[("woke", "{name} stirred")],
    notes=["Purging must not lengthen her stay: the hive's 'rested' test waives its hush mark for a woman whose vapour was "
           "purged (today `cantor._stock` needs hush >= 0.35 to move her on - an interface to ECONOMY & MINDS, section 8)."],
))

KINDS.append(K(
    "loom", "Labor Loom", slots=1, pose="seated (loom), crowned", layout="one", where="the Loom Hall", overload=True,
    override="Spring her sleeves",
    head=W("head", "parts", "gauge", "Parts", "her part progress 0-1; st.tray", ""),
    widgets=[
        W("held", "strain", "meter", "Strain", "med.strain", "mark 0.85: rotation"),
        W("held", "energy", "meter", "Energy", "her energy", ""),
        W("held", "grip", "meter", "Crown grip", "the crown's grip (nerve, power, reach)", ""),
        W("machine", "tray", "tray", "Tray", "st.tray parts", ""),
        W("machine", "pattern", "readout", "Pattern", "the Mirror Hands pattern in use", ""),
    ],
    params=[P("pace", "Slow the shuttle", "x", 1.0, 0.4, 0.05, -1, "slower hands: strain rises slower")],
    verbs=[
        V("rest", "care", "slot", "Rest her hands", "occ, working", "Her hands rest.", "the sleeves still for a game hour"),
        V("still", "release", "slot", "Still the sleeves", "occ, sleeves moving", "", "the sleeves stop"),
        V("crown", "release", "slot", "Prise the crown off", "sleeves still, crowned", "Still the sleeves first.", "yours, inert",
          hold=2, item="thrall_crown"),
        V("free", "release", "slot", "Draw her arms free", "crown off", "Prise the crown off first.", "she is out", "freed +0.35"),
        V("snap", "sabotage", "device", "Snap the shuttle", "empty or the sleeves still", "Still the sleeves first.",
          "no parts until a Wright mends it", "noise 0.4"),
        V("tray", "loot", "device", "Empty the tray", "st.tray >= 1", "The tray is empty.", "the parts", item="(loom parts)"),
    ],
    seqs=[S("out", "release", "slot", "Free her", [St("still", "still", gate="-"), St("crown", "crown off"), St("free", "she is out")])],
    cos=[C("weave", "color", "Weave glow", "#5dff8a")],
    presets=[("Hive", "{weave: #5dff8a}")],
    exposure=["strain", "energy", "held_s"],
    load="pace x strain rate (0 resting)",
    logs=[("part", "A part: {k}"), ("pulse", "The crown pulsed")],
))

KINDS.append(K(
    "memory", "Memory Loom", slots=1, pose="seated reclined (memory)", layout="one", where="the Atelier of Faces", overload=True,
    head=W("head", "read", "gauge", "Reading", "progress 0-1", "marks 0.15 home, 0.40 places, 0.65 kin, 0.85 face"),
    widgets=[
        W("held", "headp", "meter", "Head pain", "her head pain", ""),
        W("held", "shield", "meter", "Holding back", "ah.shield", ""),
        W("held", "taken", "readout", "Taken", "what has been taken: her town, places, kin, a face", ""),
        W("machine", "cloud", "readout", "The light cloud", "st.img words", ""),
    ],
    params=[P("needles", "Slow the reading", "x", 1.0, 0.3, 0.05, -1, "a slower reading (end time kept)")],
    verbs=[
        V("still", "care", "slot", "Still the needles", "occ, reading", "The needles are still.",
          "the reading fades out over 10 clock s; lifted after it: no nosebleed and a lighter headache"),
        V("scramble", "sabotage", "device", "Scramble the reading", "progress > 0.05", "Nothing read yet.",
          "this session's reading is lost to the hive", "found +0.05"),
        V("free", "release", "slot", "Lift the halo", "occ", "", "she is out", "freed +0.35"),
    ],
    seqs=[S("out", "release", "slot", "Lift it gently", [St("still", "still for 10 clock s", gate="-", run="'fading'"), St("free", "she is out")],
            note="`free` alone is offered too (today's after-effects)")],
    cos=[C("halo", "color", "Halo glow", "#9fe8ff")],
    presets=[("Hive", "{halo: #9fe8ff}")],
    exposure=["reading", "head", "held_s"],
    load="needles x reading rate (0 still)",
    logs=[("taken", "Taken: {what}")],
))

KINDS.append(K(
    "organ", "Choir Organ", slots=1, pose="upright (organ)", layout="one", where="the Choir Crown", overload=True,
    head=W("head", "chord", "gauge", "Chord", "st.hum 0-1; st.brk", ""),
    widgets=[
        W("held", "hoarse", "meter", "Hoarseness", "med.hoarse", "mark 0.85: rotation"),
        W("machine", "voices", "readout", "Voices", "st.n in the chord; the hive's reach", ""),
    ],
    verbs=[
        V("rest", "care", "slot", "Rest her voice", "occ, humming", "She is silent.", "she stops for a game hour; the chord thins"),
        V("water", "care", "slot", "Give her water", "occ", "", "thirst -0.3", cd="20 clock min"),
        V("free", "release", "slot", "Unfasten her", "occ", "", "she is out; the chord breaks", "freed +0.35, on_alarm 'chord' (existing)"),
        V("crack", "sabotage", "device", "Crack a pipe", "empty", "Someone sings in it.", "this alcove's voice is lost until mended",
          "noise 0.6"),
    ],
    cos=[C("pipe", "color", "Pipe glow", "#5dff8a")],
    presets=[("Hive", "{pipe: #5dff8a}")],
    exposure=["hoarse", "thirst", "held_s"],
    load="hoarse rate / 0.06 (0 resting)",
    logs=[("broke", "The chord broke")],
))

KINDS.append(K(
    "dynamo", "Lumen Dynamo", slots=3, pose="walking (wheel), crowned", layout="row3", where="the Coil Hall", overload=True,
    override="Spring her off",
    head=W("head", "power", "gauge", "Power", "the power its walkers make against the need", ""),
    widgets=[
        W("held", "slots", "slotmap", "Walkers", "per place: name, energy, strain, on her feet", ""),
        W("held", "strain", "meter", "Strain", "med.strain", "mark 0.85"),
        W("machine", "spin", "readout", "Wheel", "st.spin rad/s; walkers", ""),
    ],
    params=[P("pace", "Ease the wheel", "x", 1.0, 0.4, 0.05, -1, "slower walking for every place")],
    verbs=[
        V("jam", "sabotage", "device", "Jam the axle", "turning", "The axle is already jammed.",
          "v2: it brakes over 2 s (smooth) and locks", "+0.10, noise 0.85 'bang' (existing)"),
        V("brake", "release", "device", "Brake the wheel", "turning", "The wheel is still.", "a smooth stop over 3 s"),
        V("crown", "release", "slot", "Prise the crown off", "occ, the wheel still", "Brake the wheel first.", "yours, inert",
          hold=2, item="thrall_crown"),
        V("free", "release", "slot", "Step her off the wheel", "crown off", "Prise the crown off first.", "she is out", "freed +0.35"),
    ],
    seqs=[S("out", "release", "slot", "Free her", [St("brake", "still", gate="-", run="'braking' (3 s)"), St("crown", "crown off"),
                                                   St("free", "she is out")])],
    cos=[C("coil", "color", "Coil glow", "#5dff8a")],
    presets=[("Hive", "{coil: #5dff8a}")],
    exposure=["strain", "energy", "held_s"],
    load="pace x strain rate",
    logs=[("stumble", "{name} stumbled"), ("jam", "The axle jammed")],
    notes=["`unjam` stays the hive's own (declared \"hive\", never offered)."],
))

KINDS.append(K(
    "maw", "Sorting Maw", slots=1, pose="maw", layout="one", where="the surface, under its hood", overload=True,
    head=W("head", "phase", "readout", "The Maw", "feelers / strip / scan / band (v2) or mark (v1) / through", ""),
    widgets=[
        W("held", "took", "tray", "What it took", "the items stripped from her, still in its crop", "row button: Take back"),
    ],
    verbs=[
        V("stay", "care", "slot", "Stay the brand", "occ, before the band or mark step", "Too late.", "the band or mark step is skipped for her"),
        V("free", "release", "slot", "Pull her out", "occ", "", "she is out", "freed +0.35"),
        V("back", "loot", "device", "Take back what it took", "items in its crop", "Its crop is empty.",
          "an item of hers (to give back to her)", item="(her own items)", arg="an item index from the offered set"),
        V("jaw", "sabotage", "device", "Jam the jaw", "empty", "Someone is in it.", "intake stops until a Wright frees it",
          "+0.05, noise 0.7"),
    ],
    cos=[C("throat", "color", "Throat glow", "#5dff8a")],
    presets=[("Hive", "{throat: #5dff8a}")],
    exposure=["held_s"],
    load="0 after the strip; her seconds left",
    logs=[("intake", "{name} taken in")],
))

KINDS.append(K(
    "echo", "Echo Cistern", slots=1, pose="kneeling (echo)", layout="one", where="the Atelier of Faces", overload=True,
    head=W("head", "voice", "gauge", "Her voice", "progress 0-1 to keeping it", ""),
    widgets=[
        W("held", "silence", "meter", "Her silence", "ah.silence", ""),
        W("held", "said", "log", "What it made her say", "the forced lines", ""),
    ],
    params=[P("bell", "Muffle the bell", "x", 1.0, 0.3, 0.05, -1, "fewer forced lines; slower keeping")],
    verbs=[
        V("reed", "sabotage", "device", "Crack the bell's reed", "a session running", "Nothing to spoil.",
          "her voice is not kept this session", "found +0.05"),
        V("free", "release", "slot", "Lift the bell", "occ", "", "she is out", "freed +0.35"),
    ],
    cos=[C("bell", "color", "Bell glow", "#5dff8a")],
    presets=[("Hive", "{bell: #5dff8a}")],
    exposure=["voice", "held_s"],
    load="bell x forced-line rate",
    logs=[("spoke", "She was made to speak")],
))

KINDS.append(K(
    "vine", "Nutrient Vine", slots=0, pose="none", fixture=True, layout="none", where="the halls and the Gut Hall",
    tabs=["machine", "looks"],
    head=W("head", "pods", "gauge", "Pods", "st.pods 0-1", ""),
    widgets=[W("machine", "q", "readout", "Gel", "quality (the Palate's), refill rate", "")],
    verbs=[V("bowl", "loot", "device", "Squeeze a pod into a bowl", "st.pods >= 0.4", "Too little left: the herd needs it.",
             "pods -0.2", item="hollow_gel")],
    cos=[C("pod", "color", "Pod glow", "#9fd08a")],
    presets=[("Hive", "{pod: #9fd08a}")],
    notes=["No sabotage: it feeds the captives."],
))

KINDS.append(K(
    "skinvat", "Skin Vat", slots=0, pose="none", fixture=True, layout="none", where="the Atelier of Faces", overload=True,
    tabs=["machine", "tamper", "looks"],
    head=W("head", "grow", "gauge", "The face", "st.grow 0-1", ""),
    widgets=[W("machine", "for", "readout", "For", "which Mask, and the town's culture of the face", "")],
    verbs=[V("spoil", "sabotage", "device", "Spoil the face", "st.grow > 0", "Nothing grows.", "the Mask waits a game day for another",
             "found +0.05")],
    cos=[C("fluid", "color", "Fluid hue", "#c8e0b0")],
    presets=[("Hive", "{fluid: #c8e0b0}")],
))

KINDS.append(K(
    "rest", "Rest Niche", slots=0, pose="none", fixture=True, layout="none", where="the quarters, the Mending Hall", overload=True,
    tabs=["machine", "tamper", "looks"],
    head=W("head", "mend", "readout", "Mending", "who of the Hollow mends here now, and the ichor it drinks", ""),
    verbs=[V("foul", "sabotage", "device", "Foul the niche", "clean", "It is fouled.", "no mending here until a Drone cleans it",
             "found +0.03")],
    cos=[C("glow", "color", "Niche glow", "#5dff8a")],
    presets=[("Hive", "{glow: #5dff8a}")],
))

KINDS.append(K(
    "nexus", "The Cantor's Dais", slots=0, pose="none", fixture=True, layout="none", where="the Choir Crown",
    tabs=["machine", "hive", "tamper", "looks"],
    head=W("head", "will", "readout", "Its will", "the Cantor's top need x want now", ""),
    widgets=[
        W("machine", "needs", "bars", "Needs", "the hive's shortfalls per line and stock", ""),
        W("machine", "alloc", "list", "Planned moves", "who it means to move where, and why", ""),
        W("hive", "orders", "log", "Orders", "the last orders sent", ""),
    ],
    verbs=[V("smear", "sabotage", "device", "Smear the glyph ring", "not smeared this game hour", "It is smeared.",
             "the Cantor's next allocation is lost", "found +0.05, noise 0.2")],
    cos=[C("ring", "color", "Ring hue", "#5dff8a")],
    presets=[("Hive", "{ring: #5dff8a}")],
    notes=["No overload: breaking the dais would end the hive's allocation outright - the Cantor's death is the way to do that."],
))
