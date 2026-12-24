"""The mind of someone the Hollow hold (docs/hollow.md): in any of their devices, and loose in a hive or shut in its pens.

devices.py, manager.py and hooks.py call this module; every caller guards its call, and every function here guards itself
too, so a broken mind never stops a device.  Modelled on the Display Stand's mind (ai/display_mind.py), for every device
kind and for the captives the devices are not holding:

  modes      KIND_MODES[kind]: what she is doing in it right now - fighting the barbs, counting the drops, watching her
             own blood set into a jewel, humming against her will, shielding her home from the filaments.  Chosen once a
             second (tick) from her feelings, her body (pain, energy, sedation, blood loss, the device's toll in
             n.d["med"]), her temperament, how long she has been held, who is about (the Hollow, her kin, women of her
             town, a human come from outside) and what the device just did (Kind.tick's events: a gem, a faint, the
             crown's pulse...).  A mode holds 6-20 s unless an event or a sharp change forces another; the strong-willed
             resist longer, everyone tires, despair deepens with the days and hope flares when someone comes.
             rt["mode"] is the snapshot's hold.m (docs/hollow.md's names), rt["cm"] the mode itself; rt["sg"], rt["sa"],
             rt["ey"] the struggle, the sag and the eyes the browser poses her with.
  feelings   the restraint and the procedure on her body; the aliens close; the other captives; hope and despair;
             what she thinks of whoever put her there and of the hive itself (relations with "hive:<id>").
  words      rare lines (captive_lines.py: "<kind>.<mode>" and the shared keys, a plain line wherever a key is missing),
             thoughts, memories of what mattered (tags "hollow" and the device).
  her will   what she does against the device is written into the hold for the device to read: ah["resist"] (the
             loom's hands slow), ah["shield"] (the memory loom reads slower), ah["break"] (the organ's chord breaks),
             ah["silence"] (the cistern gets no voice) - each 0..1.
  release    on_release: why she is out decides how she takes it and what she does next (the gate, flight, a daze);
             on_release_record for someone out of the world (a memory in her record).
  after      n.d["hollow_scar"] = {"sev", "t", "hive", "kinds", ...}: the lasting harm, fading over days; flashback(H, n,
             trigger) when something brings it back (the town watch calls it).
  talk       persona_clause (what the language model is told of her situation) and reply (the template answers).
  loose      candidates: a captive loose in a hive or shut in its pens - the gate she cannot know is sealed until she
             tries it, a seal-door gone slack that her weight can force, the gel she will not eat until hunger wins, the
             woman in the next cell, pacing, lying down in the cold, despair - next to the game's own captivity
             (ai/situation.py, Brain._captive).  A pen whose door has fallen or stands open is no pen (_pen): she takes the
             way out, and clear of it she is loose on record too (_left_pen).

Nothing here is ever sexual: the horror is restraint, machines, needles, loss and fear.  The lasting harm is the
Hollow's own (hollow_scar), not ai/trauma.py's, which belongs to the Display Stand alone.

The factory's minds (economy_minds.md 7; plan.md WP-24):
  MindSpec   every kind whose KindSpec row carries a mind has its tables built from it at import (load_minds): its modes,
             its own modes' SPEC rows (each shown as one of the 32 documented hold.m - no new hold.m), their classes,
             its events, its will flags, its panel words, and the names of its Kind's hooks - scores(c, d, cm, now) ->
             {mode: score} (else each mode is scored from the drives by its hold.m), feel(H, n, ah, rt, cm, c, now,
             dt) and the body text.  The ten kinds of the first hives keep their own branches below (their rows say
             branch "v1" and agree with these tables: tests/test_hollow_minds2.py).  The factory kinds' words live in
             klines/<key>.py (load_klines: PERSONA -> P_DEVICE, WORDS, PAINS; captive_lines merges LINES, THOUGHTS).
  context v2 her new med fields (tone, hb, plt, titre, the fever, the strongest pattern she was conditioned to), the
             ambient record of her deck (ambient.py) and her social life (social.py: her ties near, what she knows, a
             kin held here, her neighbours' stands) move her drives a little (7.3): weak, tired, resist - the share of
             her neighbours standing against the machine and a door or route to wait for -, despair (help on its way or
             a kin near holds it off) and numb (the conditioning).
  will       a resisting mode writes its flag into her hold (the row's will table; one formula for every kind) and the
             device reads it through kindspec.will(ah, flag, bg) - always to lower the hive's yield, never as a harm.
  ambient    once a real second, the factory as she hears it (ambient.word: the heart stopped, the dark, a strike, a
             scream, the bells, the haze, the shift, a first sight): one word at most every 20 real seconds, only in the
             world; on_return reads a stopped heart she slept through.
  social     her social second (social.held_tick): ties grow with the women beside her, a whispering mode may pass
             what she knows, a stand she takes steadies her neighbours (the same mode's score + 0.4 x tie for 60 s);
             loose, a plan's window open, she is offered the plan's escape (HollowEscape mode "plan"), or to keep with the
             one who went first (HollowStayWith: on her own feet along the way she has seen her go, beside her at a door
             that holds, by herself at one that has shut between them - nobody is ever set down beside anybody).  Social
             life never moves a body by itself and never reaches the hive's answers (F2).
  phrases    the player's fixed words and taps (panel_text.PHRASES, TAPS; integration G-11): heard on her next tick
             as the event word phrase or tap, their effect by key from PHRASE_FX and TAP_FX, each key's force halved
             for every time it was heard in the last HEARD_H game hours; "help is coming" is a help rumour, a tap may pass on
             along the trunk as a strike's sign.
  after      the lasting harm counts only the distressing kinds she was held in (the row's distressing flag: never the
             Lavage, the Drover, the Orchard, the Somnarium or the Consoler - audit D8) and fades by half every
             SCAR_HALF (five game days) once she is out: from its worst (about 0.9) to under 0.1 in about sixteen days.
             The Memory Loom's gaps are read only through dev_memory.gaps_now (each name back within 1-3 game days,
             never past 5 - audit D4): she is never told of a gap that has closed.
"""
import math
import random
import re

from ..core import errors
from ..core.rng import clamp
from ..life.memory import GAME_HOUR, GAME_DAY
from ..ai import actions as A
from ..ai import situation as SIT
from ..ai import rating as R
from ..items import items as I
from ..world import blocks as B
from . import is_hollow
from . import route as ROUTE

# ====================================================================== the lines (captive_lines.py is optional)
_CL = None


def _cl():
    """captive_lines, if it is there (a plain line stands in for any key it lacks).  A faulty text module of one kind
    costs that kind its own words, never everybody theirs (_lines_kind_by_kind)."""
    global _CL
    if _CL is None:
        try:
            from . import captive_lines as CL
            _CL = CL
        except Exception:
            _CL = _lines_kind_by_kind() or False
    return _CL or None


def _lines_kind_by_kind():
    """captive_lines when its import failed: loaded without the factory kinds' text modules (klines/<key>.py), then each
    of those merged on its own - a faulty one left out and named in the log.  None when captive_lines itself is broken."""
    try:
        from . import klines
        names, klines.KINDS = klines.KINDS, ()
        try:
            from . import captive_lines as CL
        finally:
            klines.KINDS = names
    except Exception:
        errors.report("the Hollow: the captives' lines")
        return None
    _each_kind(CL.load_klines)
    return CL


def _each_kind(load):
    """load(kinds=(key,)) for every text module of klines: a faulty one costs its own kind its words, said once in the
    log with the kind and the reason (the suites call the loaders themselves, and there it is an error)."""
    try:
        from . import klines
        names = tuple(klines.KINDS)
    except Exception:
        errors.report("the Hollow: the factory kinds' words")
        return
    for key in names:
        try:
            load(kinds=(key,))
        except Exception as e:
            why = "%s: %s" % (type(e).__name__, e)
            errors.note(("klines", key, why), "[hollow] the kind %r goes without its own words (klines/%s.py): %s" % (key, key, why))


# plain stand-ins: by line key, then by the mode part of "<kind>.<mode>", then "_"
FALLBACK = {
    "struggle": ("Let me go!", "Get this off me!", "No - let go of me!"),
    "panic": ("Help! Somebody help me!", "Get me out - get me out!", "No, no, no..."),
    "plead": ("Please... let me go.", "Please. I want to go home.", "I'll do anything. Please."),
    "call": ("Help! Can anyone hear me?", "Is anyone there? Help!"),
    "muffled": ("Mmh - hhelp - mmh!", "Hnn... hhelp..."),
    "endure": ("Breathe. Just breathe.", "Hold on. Hold on."),
    "watch": ("Remember everything. Every turn.", "What is this place..."),
    "despair": ("Nobody is coming.", "I want to go home."),
    "resist": ("No. Not for you.", "I won't."),
    "wake": ("Where am I? Let me out!", "It's stopped - let me out!"),
    "enter": ("No - not in there!", "Let me go - please!"),
    "items_gone": ("Everything I had... it's all gone.",),
    "transfer": ("Where are you taking me now?",),
    "alien_near": ("Stay away from me!", "Don't come near me..."),
    "alien_leaves": ("It's gone... it's gone.",),
    "kin_seen": ("No - not you too!",),
    "fellow_seen": ("You too? Are you hurt?",),
    "townsfolk_seen": ("I know you - you're from home!",),
    "rescuer_seen": ("A person - a real person! Over here!",),
    "rescuer_plea": ("Please, get me out of here!",),
    "rescued_thanks": ("Thank you. Thank you.",),
    "freed_flee": ("Out - run!",),
    "freed_relief": ("It's off... it's really off...",),
    "freed_rage": ("They'll answer for this.",),
    "freed_shaken": ("Is it over? Is it really over?",),
    "home_longing": ("I want to go home.",),
    "despair_general": ("Nobody is coming.",),
    "reply_default": ("Please. Just get me out.",),
    "_": ("Please...", "Let me go...", "Gods help me."),
}
THOUGHT_FALLBACK = {
    "items_gone": "Every pocket empty. Everything gone.",
    "hive": "Bones and green light. Find the way out.",
    "hope": "Someone will come.",
    "despair": "Nobody's coming.",
    "taken": "This can't be happening.",
}
# what a flashback sounds like (the Hollow's lasting harm is its own: no key in captive_lines)
FLASH = {
    "alien": [("No - not again - not again!", "No - gods, not again - NOT AGAIN!"),
              ("It's one of them... it's one of them...", "It's one of them - get it away from me!"),
              ("I can feel the cuffs again. I can feel them.", "The cuffs - I can feel the damned cuffs again -")],
    "mask": [("That face... there's something wrong with that face.", "That face is wrong - it's one of THEM wearing it -"),
             ("Don't look at me like that. Don't.", "Don't you look at me like that. Don't you dare.")],
    "green": [("That light... green, like down there...", "That green light - like down there - gods, no..."),
              ("Put it out. Please put that light out.", "Put that damned light out!")],
    "chord": [("That hum - I know that hum -", "That hum - it's THEIR hum - make it stop!"),
              ("Make it stop. It's in my teeth again.", "Make it stop - it's in my teeth again, damn it!")],
    "ship": [("Lights in the sky - get inside - get inside!", "Lights in the sky - get inside, for gods' sake!"),
             ("Not the light. Not the light again.", "Not that light again. Not again.")],
    "hive": [("I know this smell. Bone and copper.", "Bone and copper - I know that stink -"),
             ("No. I'm not going back down there.", "I'm not going back down there. Never.")],
    "_": [("It's happening again...", "It's happening again - gods -"),
          ("Breathe. You're out. You got out.", "Breathe. You got out. You got OUT.")],
}
FLASH_MEM = {
    "alien": "I saw one of them again and it all came back - the cuffs, the green light, the hum",
    "mask": "A face looked at me the wrong way and I was back in their hive",
    "green": "A green light, and I was back down there among their machines",
    "chord": "I heard a hum like their chord and I was back in the hive",
    "ship": "Lights in the sky, and I was back in their ship",
    "hive": "Near the hive again: the smell of bone and copper brought it all back",
    "_": "It all came back - the hive, the machines, the green light",
}
FLASH_W = {"alien": 1.0, "mask": 0.8, "ship": 0.9, "hive": 0.9, "chord": 0.75, "green": 0.55, "needle": 0.8}
# when she cannot bear another promise
BITTER = [("Everyone says that. Then they leave.", "Everyone says that. Then they bloody leave."),
          ("Don't promise. I can't bear promises any more.", "Don't promise. I can't bear one more damned promise."),
          ("Help? Then help. Don't talk about it.", "Then help, damn you. Don't just talk about it.")]
COMFORT_REPLY = ("Thank you... I'm so frightened.", "Don't let go. Please.", "I'm still here. I'm still here.", "Stay with me.")

# ====================================================================== modes
# mode -> (hold.m for the browser, struggle, sag, eyes, (seconds between its lines) or None, gaze, a call others hear)
SPEC = {
    "struggle":   ("struggle", 0.85, 0.05, 1.0, (9.0, 16.0), "alien", None),
    "panic":      ("panic", 1.0, 0.0, 1.0, (5.0, 9.0), "dart", None),
    "plead":      ("plead", 0.15, 0.05, 1.0, (8.0, 14.0), "alien", None),
    "call":       ("call", 0.25, 0.05, 1.0, (7.0, 12.0), "human", "help"),
    "muffled":    ("call", 0.3, 0.05, 1.0, (9.0, 15.0), "human", None),
    "endure":     ("endure", 0.08, 0.2, 0.3, (16.0, 25.0), "down", None),
    "watch":      ("watch", 0.02, 0.05, 1.0, (14.0, 22.0), "up", None),
    "count":      ("count", 0.03, 0.15, 0.6, (16.0, 25.0), "up", None),
    "watch_gems": ("watch", 0.0, 0.1, 1.0, (14.0, 22.0), "up", None),
    "dizzy":      ("sag", 0.05, 0.75, 0.4, (10.0, 16.0), None, None),
    "faint":      ("faint", 0.0, 1.0, 0.0, None, None, None),
    "cold":       ("endure", 0.2, 0.3, 0.6, (12.0, 20.0), "down", None),
    "despair":    ("despair", 0.1, 0.6, 0.4, (12.0, 22.0), "down", None),
    "dream":      ("dream", 0.0, 0.7, 0.0, None, None, None),
    "wake":       ("panic", 0.95, 0.0, 1.0, (5.0, 9.0), "dart", "help"),
    "claustro":   ("claustro", 0.9, 0.0, 1.0, (6.0, 11.0), "dart", "help"),
    "listen":     ("listen", 0.0, 0.1, 0.5, (16.0, 25.0), None, None),
    "numb":       ("drift", 0.0, 0.5, 0.3, (18.0, 25.0), None, None),
    "work":       ("work", 0.1, 0.2, 0.7, (16.0, 25.0), "down", None),
    "resist":     ("resist", 0.7, 0.05, 1.0, (10.0, 16.0), None, None),
    "weep":       ("despair", 0.1, 0.45, 0.4, (12.0, 20.0), "down", None),
    "whisper":    ("talk", 0.05, 0.1, 0.9, (10.0, 16.0), "fellow", None),
    "slump":      ("slump", 0.0, 0.8, 0.3, (16.0, 25.0), "down", None),
    "shield":     ("shield", 0.3, 0.05, 1.0, (10.0, 18.0), "up", None),
    "relive":     ("relive", 0.1, 0.2, 1.0, (10.0, 18.0), "up", None),
    "drift":      ("drift", 0.0, 0.5, 0.35, (18.0, 25.0), None, None),
    "haze":       ("haze", 0.3, 0.4, 0.4, (12.0, 20.0), None, None),
    "calm":       ("calm", 0.0, 0.4, 0.4, (20.0, 25.0), None, None),
    "wake_panic": ("panic", 0.95, 0.0, 1.0, (5.0, 9.0), "dart", "help"),
    "doze":       ("doze", 0.0, 0.7, 0.0, None, None, None),
    "hum":        ("hum", 0.0, 0.15, 0.6, (16.0, 25.0), "up", None),
    "break":      ("break", 0.6, 0.05, 1.0, (9.0, 15.0), None, None),
    "breathless": ("sag", 0.05, 0.7, 0.5, (14.0, 22.0), "down", None),
    "walk":       ("walk", 0.1, 0.15, 0.8, (16.0, 25.0), None, None),
    "stumble":    ("resist", 0.9, 0.3, 1.0, (6.0, 10.0), "down", None),
    "collapse":   ("faint", 0.0, 1.0, 0.0, None, None, None),
    "terror":     ("terror", 0.9, 0.0, 1.0, (5.0, 9.0), "alien", None),
    "speak":      ("speak", 0.1, 0.1, 0.9, (8.0, 14.0), None, None),
    "silence":    ("silence", 0.3, 0.05, 1.0, (14.0, 22.0), "alien", None),
    "rage":       ("struggle", 0.85, 0.0, 1.0, (8.0, 14.0), "alien", None),
    "limp":       ("limp", 0.0, 1.0, 0.0, None, None, None),
    "talk":       ("talk", 0.05, 0.05, 1.0, None, "player", None),
}
HM_OVER = {("organ", "weep"): "hum"}          # weeping on the organ: the hum goes on through it
KIND_MODES = {
    "berth": ("struggle", "panic", "muffled", "plead", "endure", "watch", "dream", "despair", "wake"),
    "frame": ("struggle", "endure", "count", "plead", "call", "watch_gems", "dizzy", "faint", "cold", "despair"),
    "cocoon": ("claustro", "endure", "muffled", "plead", "listen", "numb", "despair"),
    "loom": ("work", "resist", "weep", "whisper", "slump"),
    "memory": ("shield", "panic", "plead", "relive", "drift", "despair"),
    "cradle": ("drift", "haze", "calm", "wake_panic", "despair", "doze"),
    "organ": ("hum", "break", "weep", "breathless", "endure", "despair", "faint"),
    "dynamo": ("walk", "resist", "stumble", "despair", "collapse"),
    "maw": ("terror", "struggle"),
    "echo": ("speak", "silence", "rage", "despair"),
}
NEUTRAL = ("struggle", "panic", "plead", "endure", "watch", "despair")
LINE_KIND = {"dynamo": "wheel"}                 # captive_lines calls the dynamo's walkers "wheel.<mode>"
RESISTING = ("struggle", "resist", "break", "silence", "shield", "haze", "rage")
URGENT = ("panic", "wake", "wake_panic", "claustro", "terror")
QUIET = ("dream", "doze", "limp", "faint", "collapse")
LINE_GAP = 8.0                                  # never two lines closer than this (clock seconds) ...
LINE_GAP_URGENT = 5.0                           # ... unless she is panicking
EVENT_GAP = 2.5                                 # what a device just did may be said this soon after another line
VOICE_GAP = 1.2                                 # a hall full of captives is a murmur, not a chorus: one routine line at a time
SCAR_HALF = GAME_DAY * 5.0                      # the lasting harm halves in five game days
TALK_GAP = 60.0                                 # clock seconds of silence that end a conversation
FLINCH_SG = 0.2                                 # a mode struggling this much can be a flinch
FLAGS_LOOSE = 24                                # once-a-hold flags of no table kept (the kin seen ...)
HELD_MEM = 40                                   # memories one captivity leaves her at most (of her memory's 220)
FADED = 0.1                                     # a memory's strength under this: all but forgotten
FLASH_GAP = 120.0                               # one flashback at most every this many clock seconds

# event -> (mode it forces, seconds, line key, feelings [(emotion, amount, why)], memory (text, valence, importance) once
# per hold).  %(noun)s (what she is held in: _held_in), %(town)s, %(kin)s are filled in.
EVENTS = {
    "gem": ("watch_gems", 8.0, "frame.gem", [("fear", 0.06, "another gem of my own blood"), ("disgust", 0.12, "my blood, set into a jewel")],
            ("My blood was drawn up into the swollen gland above me and set into a jewel", -0.8, 0.85)),
    "faint": ("faint", 6.0, "%s.faint", [("fear", 0.15, "everything went grey")], ("I fainted in %(noun)s", -0.6, 0.6)),
    "dizzy": ("dizzy", 8.0, "%s.dizzy", [("anxiety", 0.15, "the floor won't keep still")], None),
    "cold": ("cold", 10.0, "frame.cold", [("discomfort", 0.2, "I'm so cold")], None),
    "tingle": (None, 0.0, "frame.tingle", [("anxiety", 0.1, "my lips and fingers are fizzing")], None),
    "wake": ("wake", 14.0, "%s.wake", [("fear", 0.35, "I woke up inside it"), ("surprise", 0.5, "I woke up inside it")],
             ("I woke inside %(noun)s - the thing that held me had failed", -0.7, 0.8)),
    "crack": (None, 0.0, "cocoon.crack", [("fear", 0.12, "they snapped a crystal off the thing behind me"),
                                          ("discomfort", 0.15, "my bones ache")],
              ("They cracked a crystal off the amber at my back, grown out of my own bones", -0.7, 0.75)),
    "taken_home": ("relive", 10.0, "memory.taken_home", [("guilt", 0.5, "it read my town out of my head"),
                                                          ("fear", 0.25, "now they know the way to my town")],
                   ("The filaments read my town out of my head - now they know the way to %(town)s", -0.9, 0.95)),
    "taken_kin": ("relive", 10.0, "memory.taken_kin", [("guilt", 0.5, "it took the faces of my people out of my head"),
                                                        ("fear", 0.3, "now they know her face")],
                  ("The filaments took %(kin)s's face out of my head", -0.9, 0.95)),
    "taken_face": ("relive", 8.0, "memory.taken_kin", [("guilt", 0.35, "it took a face out of my head")],
                   ("The filaments took faces out of my memory", -0.8, 0.85)),
    "taken_map": ("relive", 10.0, "memory.taken_map", [("guilt", 0.4, "it took every road I know")],
                  ("The filaments read every road I know out of my head", -0.8, 0.9)),
    "band": ("terror", 4.0, "maw_band", [("fear", 0.25, "they closed a band round my wrist"), ("anger", 0.2, "they tallied me like stock")],
             ("They closed a band of black chitin round my left wrist, and a light in it was lit for me", -0.8, 0.85)),
    "search": (None, 0.0, "maw_search", [("fear", 0.2, "the arch closed round me like a jaw"), ("anger", 0.1, "it took what was in my pockets")],
               None),
    "through": (None, 0.0, "maw_through", [("fear", 0.1, "it looked inside me")], None),
    "slump": ("slump", 8.0, "loom.slump", [("sadness", 0.1, "I can't hold my head up")], None),
    "pulse": ("work", 6.0, "loom.pulse", [("fear", 0.3, "the crown burned through my head"), ("anger", 0.1, "it punished me")],
              ("The crown burned through my head when I fought it", -0.85, 0.85)),
    "stumble": ("stumble", 4.0, "wheel.stumble", [("fear", 0.1, "I tripped and it jerked me up")], None),
    "collapse": ("collapse", 10.0, "wheel.collapse", [("fear", 0.2, "my legs gave out")], ("I collapsed on their wheel", -0.7, 0.7)),
    # (the plate drew the line out of her itself - dev_echo.tick, through spoke() below: the event is the mode and the feelings,
    #  never a second line in the same breath)
    "speak": ("speak", 8.0, None, [("fear", 0.15, "it's making me speak"), ("anger", 0.1, "it stole my voice")], None),
}
EV_KEY = {("cradle", "wake"): "cradle.wake_panic", ("dynamo", "faint"): "wheel.collapse", ("dynamo", "pulse"): "loom.pulse"}
EV_MODE = {("dynamo", "faint"): "collapse", ("dynamo", "pulse"): "walk", ("organ", "dizzy"): "breathless", ("cradle", "wake"): "wake_panic",
           ("memory", "pulse"): "panic"}

# the device panel's words for a mode (devices.panel_spec): by kind, then plain
WORDS = {
    ("berth", "struggle"): "struggling in slow motion in the pod", ("berth", "panic"): "panicking under the lid",
    ("berth", "muffled"): "calling out through the mask", ("berth", "plead"): "pleading through the glass",
    ("berth", "endure"): "lying still, enduring it", ("berth", "watch"): "watching through the fogged lid",
    ("berth", "dream"): "adrift in a stasis dream", ("berth", "despair"): "weeping in the pod",
    ("berth", "wake"): "awake in the failed pod",
    ("frame", "struggle"): "fighting the barbs", ("frame", "endure"): "enduring the draw", ("frame", "count"): "counting the drops",
    ("frame", "plead"): "begging to be unclamped", ("frame", "call"): "calling for help",
    ("frame", "watch_gems"): "watching her blood set into a gem", ("frame", "dizzy"): "dizzy from the draw",
    ("frame", "faint"): "fainting in the frame", ("frame", "cold"): "shivering, drained", ("frame", "despair"): "sagging in despair",
    ("cocoon", "claustro"): "panicking in the bands", ("cocoon", "endure"): "holding still in the bands",
    ("cocoon", "muffled"): "calling to anyone who can hear", ("cocoon", "plead"): "begging to be cut loose",
    ("cocoon", "listen"): "listening to the crystals grow behind her", ("cocoon", "numb"): "gone numb and far away",
    ("cocoon", "despair"): "weeping in the bands",
    ("loom", "work"): "working under the crown", ("loom", "resist"): "slowing her own hands", ("loom", "weep"): "weeping as she works",
    ("loom", "whisper"): "whispering to the worker at her side", ("loom", "slump"): "slumped over the bench",
    ("memory", "shield"): "shielding her home from the filaments", ("memory", "panic"): "panicking under the filaments",
    ("memory", "plead"): "begging it to stop", ("memory", "relive"): "reliving what it reads", ("memory", "drift"): "drifting, emptied",
    ("memory", "despair"): "weeping under the halo",
    ("cradle", "drift"): "murmuring in the haze", ("cradle", "haze"): "fighting the haze", ("cradle", "calm"): "drugged and calm",
    ("cradle", "wake_panic"): "waking in a panic", ("cradle", "despair"): "weeping in the membrane", ("cradle", "doze"): "asleep",
    ("organ", "hum"): "humming against her will", ("organ", "break"): "fighting the chord", ("organ", "weep"): "weeping through the hum",
    ("organ", "breathless"): "gasping between the notes", ("organ", "endure"): "enduring the chord", ("organ", "despair"): "in despair",
    ("organ", "faint"): "fainting at the organ",
    ("dynamo", "walk"): "walking the wheel", ("dynamo", "resist"): "fighting her own legs", ("dynamo", "stumble"): "stumbling",
    ("dynamo", "despair"): "walking in despair", ("dynamo", "collapse"): "collapsed on the rim",
    ("maw", "terror"): "rigid with terror", ("maw", "struggle"): "struggling in the arch",
    ("echo", "speak"): "made to speak", ("echo", "silence"): "holding her voice back", ("echo", "rage"): "raging at the bell",
    ("echo", "despair"): "weeping under the bell",
}
PLAIN_WORDS = {
    "struggle": "fighting the restraints", "panic": "panicking", "plead": "pleading", "call": "calling for help", "defiant": "defiant",
    "endure": "enduring it", "watch": "watching", "talk": "talking", "sag": "sagging", "despair": "in despair", "doze": "asleep",
    "limp": "unconscious", "engaged": "talking", "dream": "dreaming in stasis", "faint": "fainting", "count": "counting",
    "claustro": "panicking, held too tight", "listen": "listening", "shield": "shielding her memories", "drift": "drifting",
    "relive": "reliving her memories", "haze": "fighting the haze", "calm": "drugged and calm", "hum": "humming against her will",
    "break": "fighting the chord", "speak": "made to speak", "silence": "holding her voice back", "work": "working under the crown",
    "resist": "resisting", "walk": "walking the wheel", "slump": "slumped", "terror": "terrified", "muffled": "calling out, muffled",
    "watch_gems": "watching the gland", "dizzy": "dizzy", "cold": "shivering", "wake": "awake and panicking", "numb": "numb",
    "weep": "weeping", "whisper": "whispering", "wake_panic": "waking in a panic", "breathless": "out of breath",
    "stumble": "stumbling", "collapse": "collapsed", "rage": "raging", "enter": "just put in", "far": "beyond your sight",
}

# ====================================================================== v2: the MindSpec tables (economy_minds.md 7.1)
# The ten kinds of the first hives keep the tables above: their KindSpec rows say branch "v1" and name the same modes,
# hold.m, will flags, line prefix, pains and persona (tests/test_hollow_minds2.py M4 proves that they agree).  Every
# other kind with a MindSpec has its tables built from it by load_minds() - at import, and again when a test registers a
# stand-in kind - as overlays keyed by (kind, mode), so no kind's own mode ever changes another kind's.
V1_KIND_MODES = dict(KIND_MODES)        # the v1 kinds' modes as this module has them
KSPEC = {}                              # (kind, mode) -> a SPEC row of a MindSpec kind's own mode (its hold.m documented)
KCLASS = {}                             # (kind, mode) -> "resisting" | "urgent" | "quiet" (the row's class)
KEVENTS = {}                            # (kind, event) -> an EVENTS row of a MindSpec kind (its own words before EVENTS')
EV_MODES = {}                           # kind -> the modes its events force that are not its own (the Consoler's phrase ->
                                        # watch): shown by their documented hold.m for the event's seconds, then hers again
# (flag, mode, kind): what a resisting mode writes into her hold for the device to read - the v1 kinds' five first
_WILL = [("resist", "resist", "loom"), ("shield", "shield", "memory"), ("break", "break", "organ"),
         ("silence", "silence", "echo"), ("resist", "resist", "dynamo")]
WILL_OF = {}                            # kind -> {flag: (modes that write it)}
SCORERS = {}                            # kind -> the name of its Kind's scores hook (mind.scores)
BODY_TEXT = {}                          # kind -> the name of its Kind's body-text hook (mind.body_text)
PAIN_KEY = {}                           # kind -> its PAINS key (mind.pains)
PERSONA_KEY = {}                        # kind -> its P_DEVICE key (mind.persona)
WALKS = {}                              # kind -> her body walks in it (the row's posture: the browser's walk)
MINDS = ()                              # the kinds whose tables were built from their MindSpec (not a v1 branch)
# the documented hold.m -> the drive a MindSpec mode with no score of its own is scored by
_HM_DRIVE = {"struggle": "resist", "resist": "resist", "break": "resist", "defiant": "resist", "silence": "resist",
             "shield": "resist", "panic": "panic", "claustro": "panic", "terror": "panic", "plead": "plead", "call": "call",
             "despair": "despair", "relive": "despair", "watch": "watch", "count": "watch", "listen": "watch",
             "engaged": "watch", "endure": "endure", "work": "endure", "walk": "endure", "hum": "endure", "sag": "weak",
             "slump": "weak", "faint": "faint", "drift": "numb", "calm": "numb", "doze": "numb", "dream": "numb",
             "haze": "numb", "talk": "talk", "speak": "talk", "limp": None}

# ====================================================================== the player's words and taps (integration G-11)
# panel_text.PHRASES / TAPS: the verb sets ah["phrase_ev"] / ah["tap_ev"] = key, read on her next tick as the event word
# "phrase" / "tap".  CONTROLS 2.14's numbers.  The mind's own caps: each key's force halves for every time she heard it
# in the last HEARD_H game hours (the same words again and again carry less), a phrase's will is a while's courage (at most
# WILL_BOOST, fading WILL_FADE a game hour), the calm the Heart's "breathe" lends lasts CALM_S, and nothing passes its
# bounds (hope and feelings 0..1).
PHRASE_FX = {"help": {"hope": 0.15}, "hold": {"fear": -0.10}, "name": {"will": 0.05}, "look": {"hope": 0.15},
             "breathe": {"fear": -0.10, "calm": 0.10}}
TAP_FX = {"hope": {"hope": 0.10}, "together": {"hope": 0.10}, "wait": {"hope": 0.10}}
HELP_WORDS = ("help", "look")           # the phrases that are a help rumour (economy_minds.md 7.6)
TAP_STRIKE_P = 0.3                      # a tap passes on along the trunk as a strike's sign with this chance (G-11)
HEARD_H = 4.0                           # game hours a phrase or a tap she heard still dulls the next of the same
WILL_BOOST = 0.15
WILL_FADE = 0.05
CALM_S = 60.0
ESC_HOLD = 0.45                         # her run for the gate holds this far over the game's own away-escape (below)
STAY_R = 2.6                            # m: beside the one she keeps with (HollowStayWith)
STAY_LOST = 40.0                        # ... and past this she has lost her
STAY_TRIES = 3                          # ways looked for that took her nowhere before she gives up following
STAY_S = 240.0                          # clock s: at most this long after her at a time (her own run for the gate: the same)
TRAIL_STEP = 8                          # cells of the way the other went, walked at a time ...
TRAIL_MAX = 240                         # ... and kept
PEN_KEPT = 4.0                          # m: one of theirs this near an open pen's door: it is still their pen


def _cls(kd, m):
    """A mode's class for this kind: the row's (a MindSpec kind), else the v1 tuples by its name, else by its hold.m."""
    c = KCLASS.get((kd, m))
    if c is not None:
        return c
    for name, tup in (("resisting", RESISTING), ("urgent", URGENT), ("quiet", QUIET)):
        if m in tup:
            return name
    if (kd, m) in KSPEC:
        h = KSPEC[(kd, m)][0]
        for name, tup in (("resisting", RESISTING), ("urgent", URGENT), ("quiet", QUIET)):
            if h in tup:
                return name
    return None


def _resisting(kd, m):
    return _cls(kd, m) == "resisting"


def _urgent(kd, m):
    return _cls(kd, m) == "urgent"


def _quiet(kd, m):
    return _cls(kd, m) == "quiet"


def _spec(kd, m):
    """The SPEC row of a mode in this kind: a MindSpec kind's own, else the shared one (endure's for an unknown)."""
    return KSPEC.get((kd, m)) or SPEC.get(m) or SPEC["endure"]


def load_minds(kinds=None):
    """(Re)build the tables of every kind whose KindSpec row has a MindSpec (economy_minds.md 7.1), or of `kinds`.  A
    v1 kind (branch "v1", one of V1_KIND_MODES) keeps its branch; for the others: KIND_MODES[k] = its modes, KSPEC its
    own modes' rows (a mode it does not row keeps the shared SPEC row shown as its hm, or endure's signs when nothing
    names it), KCLASS, KEVENTS, the will flags, WORDS, the line prefix and the hook names.  Returns the kinds built."""
    global MINDS
    from . import kindspec as KS
    built = []
    for k in (list(kinds) if kinds is not None else list(KS.SPECS)):
        row = KS.SPECS.get(k)
        m = (row or {}).get("mind") if isinstance(row, dict) else None
        if not m:
            continue
        WALKS[k] = ((row.get("body") or {}).get("posture") == "walking")
        PAIN_KEY[k] = m.get("pains") or k
        PERSONA_KEY[k] = m.get("persona") or k
        if m.get("branch") == "v1" and k in V1_KIND_MODES:
            continue
        modes = tuple(m["modes"])
        KIND_MODES[k] = modes
        hm = m.get("hm") or {}
        rows = m.get("spec") or {}
        evs = m.get("events") or {}
        ev_modes = tuple(sorted({e[0] for e in evs.values() if e and e[0] and e[0] not in modes}))
        EV_MODES[k] = ev_modes
        for mode in modes + ev_modes:
            base = SPEC.get(mode)
            # a mode named as one of the 32 documented modes (the design's event rows: "fever (sag 10)") is shown as
            # itself unless the row's hm says otherwise; a mode of no documented name, as endure
            h = hm.get(mode) or (base[0] if base else (mode if mode in KS.DOC_MODES else "endure"))
            if mode in rows:
                KSPEC[(k, mode)] = (h,) + tuple(rows[mode])
            elif base is None:
                like = next((r for r in SPEC.values() if r[0] == h), SPEC["endure"])     # (the signs of its hold.m)
                KSPEC[(k, mode)] = (h,) + tuple(like[1:])
            else:
                KSPEC.pop((k, mode), None)
                if hm.get(mode):
                    HM_OVER[(k, mode)] = h
        for mode, cls in (m.get("class") or {}).items():
            KCLASS[(k, mode)] = cls
        for ev, er in evs.items():
            KEVENTS[(k, ev)] = tuple(er)
        for mode, flag in (m.get("will") or {}).items():
            if (flag, mode, k) not in _WILL:
                _WILL.append((flag, mode, k))
        for mode, w in (m.get("words") or {}).items():
            WORDS[(k, mode)] = w
        if m.get("line_kind"):
            LINE_KIND[k] = m["line_kind"]
        if m.get("scores"):
            SCORERS[k] = m["scores"]
        if m.get("body_text"):
            BODY_TEXT[k] = m["body_text"]
        built.append(k)
    WILL_OF.clear()
    for flag, mode, k in _WILL:
        WILL_OF.setdefault(k, {}).setdefault(flag, [])
        if mode not in WILL_OF[k][flag]:
            WILL_OF[k][flag].append(mode)
    MINDS = tuple(sorted(set(MINDS) | set(built)))
    return tuple(built)


def unload_mind(k):
    """A stand-in kind's tables removed (tests: hollowstand.forget_kind's partner)."""
    global MINDS
    if k in V1_KIND_MODES:
        return
    KIND_MODES.pop(k, None)
    for t in (KSPEC, KCLASS, KEVENTS, HM_OVER):
        for key in [x for x in t if isinstance(x, tuple) and x and x[0] == k]:
            t.pop(key, None)
    for key in [x for x in WORDS if isinstance(x, tuple) and x[0] == k]:
        WORDS.pop(key, None)
    _WILL[:] = [w for w in _WILL if w[2] != k]
    WILL_OF.pop(k, None)
    for t in (SCORERS, BODY_TEXT, PAIN_KEY, PERSONA_KEY, WALKS, LINE_KIND, EV_MODES):
        t.pop(k, None)
    MINDS = tuple(x for x in MINDS if x != k)


KLINES = ()                             # the kinds whose PERSONA, WORDS and PAINS were merged


def load_klines(package=None, kinds=None):
    """Merge PERSONA (-> P_DEVICE[its mind.persona key]), WORDS ({mode: words} -> WORDS[(kind, mode)]) and PAINS (->
    PAINS[its mind.pains key]) of every per-kind text module named in klines/__init__.py (plan.md 0.3; captive_lines
    merges their LINES and THOUGHTS).  A module that breaks the rules - a persona not one plain paragraph, words for a
    mode its kind is never in (neither its own nor one its events force: _forceable), pains not one line - is a ValueError
    naming it.  Returns the kinds merged."""
    global KLINES
    import importlib
    pkg = package or (__package__ + ".klines")
    try:
        root = importlib.import_module(pkg)
    except ImportError:
        return ()
    names = kinds if kinds is not None else getattr(root, "KINDS", ())
    if not isinstance(names, (tuple, list)):
        raise ValueError("klines/__init__.py: KINDS must be a tuple of kind keys")
    persona, words, pains = {}, {}, {}
    for key in names:
        mod = importlib.import_module("%s.%s" % (pkg, key))
        p = getattr(mod, "PERSONA", None)
        if p is not None:
            if not (isinstance(p, str) and p.strip() and "\n" not in p and len(p) <= 1200):
                raise ValueError("klines/%s.py: PERSONA must be one plain paragraph of at most 1200 characters" % key)
            persona[PERSONA_KEY.get(key, key)] = p
        w = getattr(mod, "WORDS", None)
        if w is not None:
            if not isinstance(w, dict):
                raise ValueError("klines/%s.py: WORDS must be a dict of mode -> words" % key)
            for mode, text in w.items():
                if not _forceable(key, mode):
                    raise ValueError("klines/%s.py: WORDS names %r, not one of the kind's modes" % (key, mode))
                if not (isinstance(text, str) and text.strip() and "\n" not in text and len(text) <= 80):
                    raise ValueError("klines/%s.py: WORDS[%r] must be one short line" % (key, mode))
                words[(key, mode)] = text
        pn = getattr(mod, "PAINS", None)
        if pn is not None:
            if not (isinstance(pn, str) and pn.strip() and "\n" not in pn and len(pn) <= 110):
                raise ValueError("klines/%s.py: PAINS must be one line of at most 110 characters" % key)
            pains[PAIN_KEY.get(key, key)] = pn
    P_DEVICE.update(persona)
    WORDS.update(words)
    PAINS.update(pains)
    KLINES = tuple(KLINES) + tuple(k for k in names if k not in KLINES)
    return tuple(names)


# ====================================================================== small helpers
def _toward(a, b, step):
    return min(b, a + step) if a < b else max(b, a - step)


def _cm(n):
    """Her transient state, kept across devices and transfers (not saved; the hold's rt is the device's)."""
    cm = getattr(n, "hollow_cm", None)
    if cm is None:
        cm = {"hope": None, "ex": 0.0, "did": {}, "line_t": -1e9, "seen": {}, "q": [], "despair_t": -1e9, "pulse_t": -1e9,
              "gems": 0, "scar_t": -1e9, "al_near": None, "hu_t": {}, "uncon": False, "tired": 0.0, "sed": 0.0}
        n.hollow_cm = cm
    return cm


def _rt(H, n, now):
    rt = getattr(n, "ahold_rt", None)
    if rt is None:
        try:
            rt = H.devices._rt(n, now)
        except Exception:
            rt = {"acc": 0.0, "t0": now, "first": False, "mode": "enter", "mode_t": now, "next_line": now + random.uniform(2.0, 6.0),
                  "sg": 0.0, "sa": 0.0, "ey": 1.0, "look_t": 0.0, "ev": []}
            n.ahold_rt = rt
    return rt


def _mgr(H):
    return getattr(getattr(H, "s", None), "npcs", None)


def _now(H):
    try:
        return float(H.now())
    except Exception:
        return 0.0


def _flag(ah, key):
    """A once-per-hold flag (kept in the hold record, so a reload does not repeat a memory): True the first time.  Those
    of a table ("ev:" an event's row, "sight:" a kind, "hive") all stay for the hold: there are no more of them than rows;
    of the rest (a kin seen, a stopped heart slept through) the last FLAGS_LOOSE."""
    fl = ah.get("fl")
    if not isinstance(fl, list):
        fl = ah["fl"] = []
    if key in fl:
        return False
    fl.append(key)
    loose = [x for x in fl if not str(x).startswith(("ev:", "sight:", "hive"))]
    if len(loose) > FLAGS_LOOSE:
        fl.remove(loose[0])
    return True


# ---------------------------------------------------------------- what she remembers of it
def _fill(text, **kw):
    """A memory's text with its %(noun)s, %(town)s, %(kin)s filled in; any other % stands as it is written."""
    for k, v in kw.items():
        text = text.replace("%%(%s)s" % k, str(v))
    return text.replace("%%", "%")


def _held_since(d, ah=None):
    """(when this hold began, when they took her): from d (n.d or a record) and her hold."""
    now = float("inf")
    try:
        tk = float((d.get("taken") or {}).get("t"))
    except (TypeError, ValueError):
        tk = now
    try:
        t = float((ah or d.get("ahold") or {}).get("t"))
    except (TypeError, ValueError):
        t = tk
    return t, min(t, tk)


def _of_hive(m, since):
    return m.get("t", 0.0) >= since - 0.1 and "hollow" in (m.get("tags") or ())


def _drop_memory(mem, m):
    mem._unindex(m)
    mem.items[:] = [x for x in mem.items if x is not m]


def _again(mem, m, now, n=1):
    """It happened again: the memory she has of it counts one more and is fresh - never a second copy."""
    m["n"] = int(m.get("n", 1)) + n
    m["s"] = round(min(2.0, mem.strength(m, now) + 0.3), 3)
    m["rt"] = round(max(now, m.get("rt", 0.0)), 1)
    return m


def _remember(mind, d, now, kind, text, who=None, where=None, valence=0.0, importance=0.3, tags=(), ah=None):
    """A memory the hive makes in a held woman (every writer here; a device's: remember).  The same one of the same hold
    is joined (its count and its last time) instead of copied; HELD_MEM at most of one captivity, the faintest giving
    way; and with her memory full one she has all but forgotten makes room, or one of the hive's own - never a memory of
    her life that still means something to her.  A memory of theirs gives way only to one that weighs as much or more: a
    fainter newcomer is not kept (None), so no small thing takes the place of what they did to her."""
    mem = mind.mem
    hold, since = _held_since(d, ah)
    for m in reversed(mem.items):
        if m.get("t", 0.0) < hold - 0.1:
            break
        if m.get("text") == text and m.get("kind") == kind:
            return _again(mem, m, now)
    own = [m for m in mem.items if _of_hive(m, since)]

    def weight(m):                                            # (repeating keeps it fresh, it never makes it greater)
        return min(1.0, mem.strength(m, now)) * m.get("imp", 0.3)
    out = None
    if len(own) >= HELD_MEM:
        out = min(own, key=weight)
    elif len(mem.items) >= mem.CAP:
        out = min(mem.items, key=lambda m: mem.strength(m, now))
        if mem.strength(out, now) > FADED:
            out = min(own, key=weight) if own else None
    if out is not None:
        if mem.strength(out, now) > FADED and weight(out) > importance:      # (a new one's strength is 1)
            return None
        _drop_memory(mem, out)
    mem.CAP = max(type(mem).CAP, len(mem.items) + 1)          # (this one drops nothing more: MemoryStore._forget)
    try:
        return mind.remember(now, kind, text, who, where, valence, importance, tags=tags)
    finally:
        del mem.CAP


def remember(H, n, text, valence, importance, tags=(), kind="hollow", who=None):
    """For the devices: a memory of what they did, by the same rules (_remember; tags: the event's word)."""
    try:
        ah = n.d.get("ahold") or {}
        return _remember(n.mind, n.d, _now(H), kind, text, who, _where(n), valence, importance,
                         tags=["hollow", ah.get("kind") or "device"] + list(tags), ah=ah)
    except Exception:
        errors.report("the Hollow: a captive's memory", who=getattr(n, "id", None))
        return None


def _fold_memories(mind, d, now, ah=None):
    """Whatever a device wrote into her memory by itself: equal ones of this hold become one, with their count."""
    mem = mind.mem
    hold = _held_since(d, ah)[0]
    first, gone = {}, []
    for m in mem.items:
        if _of_hive(m, hold):
            a = first.setdefault((m.get("kind"), m.get("text")), m)
            if a is not m:
                gone.append(m)
                _again(mem, a, m.get("rt", m.get("t", now)), int(m.get("n", 1)))
    for m in gone:
        _drop_memory(mem, m)
    return len(gone)


def _where(n):
    return [round(v) for v in n.pos]


def _kinds():
    from . import devices
    return devices.KINDS


def _noun(kd):
    k = _kinds().get(kd) if kd else None
    return getattr(k, "noun", None) or "their machine"


# what she is held in, where a sentence has her "in" it or "out of" it: the machine - but one that stands open behind her
# has her only by its bands
HELD_IN = {"cocoon": "the cocoon's bands"}


def _held_in(kd, kind=None):
    return HELD_IN.get(kd) or getattr(kind, "noun", None) or _noun(kd)


def _device_word(kd):
    w = _noun(kd)
    return w[4:] if w.startswith("the ") else w


def _hm(kd, m):
    return HM_OVER.get((kd, m)) or _spec(kd, m)[0]


def _modes(kd):
    return KIND_MODES.get(kd, NEUTRAL)


def _mode_key(kd, m):
    if kd == "maw":
        return "maw_search"
    return "%s.%s" % (LINE_KIND.get(kd, kd), m)


def _clean(text):
    return bool(text) and isinstance(text, str) and text.strip() not in ("", "...") and "{" not in text and "}" not in text


def _fallback(key):
    lst = FALLBACK.get(key) or FALLBACK.get(str(key).split(".")[-1]) or FALLBACK["_"]
    return random.choice(lst)


def _line(H, key, n, cat=None, silence=False, **fmt):
    """A line for key (or the first of several keys captive_lines knows), filled with names; a plain one if it has none.
    silence: a held breath ("...") is kept as no line at all."""
    keys = key if isinstance(key, (list, tuple)) else (key,)
    CL = _cl()
    fmt = {k: v for k, v in fmt.items() if v}
    if CL is not None:
        lines = getattr(CL, "LINES", None) or {}
        for k in keys:
            if k not in lines:
                continue
            try:
                out = CL.pick(_mgr(H), k, n, cat=cat, **fmt)
            except Exception:
                errors.report("the Hollow: a captive's line", who=getattr(n, "id", None))
                break
            if silence and isinstance(out, str) and out.strip() in ("", "..."):
                return None
            if _clean(out):
                return out
            break
    return _fallback(keys[0])


def _think(H, n, key, now, **fmt):
    CL = _cl()
    txt = None
    if CL is not None and key in (getattr(CL, "THOUGHTS", None) or {}):
        try:
            txt = CL.think(key, n, **{k: v for k, v in fmt.items() if v})
        except Exception:
            txt = None
    if not _clean(txt):
        txt = THOUGHT_FALLBACK.get(key) or THOUGHT_FALLBACK.get(str(key).split(".")[-1])
    if txt:
        n.mind.think(now, txt)


def _can_say(cm, now, gap):
    vh = cm.get("vhold")
    if isinstance(vh, list) and len(vh) == 2 and vh[0] <= now < vh[1]:
        return False                                      # (the plate is about to speak for her: one voice)
    return now - cm.get("line_t", -1e9) >= gap


def may_speak(H, n, now=None, gap=None):
    """May a device that speaks for her (the Echo Cistern's plate) draw a line out of her now - one voice: nothing of
    her own said within EVENT_GAP (devices call this before their line, and spoke() after it)."""
    try:
        now = _now(H) if now is None else now
        return now - _cm(n).get("line_t", -1e9) >= (EVENT_GAP if gap is None else gap)
    except Exception:
        return True


def _voice_hold(n, kd, hive, dev, ah, now):
    """While the device that speaks for her is about to (the Echo Cistern's plate: its next forced line due within
    EVENT_GAP, its session on the device record), her own words wait - the one-voice rule from her side too (a line of
    hers two seconds before the plate's was two voices).  [from, until] or None."""
    if kd != "echo" or not isinstance(dev, dict):
        return None
    try:
        from . import dev_echo as DE
        if not dev.get("on", True) or dev.get("broken") or float((hive or {}).get("power", 1.0)) <= 0.0:
            return None
        ss = dev.get("sess")
        slot = int(ah.get("slot", 0) or 0)
        sess = ss[slot] if isinstance(ss, list) and 0 <= slot < len(ss) else None
        if not isinstance(sess, dict) or sess.get("nid") != n.id:
            return None
        silence = clamp(float(ah.get("silence", 0.0) or 0.0))
        t0 = float(sess.get("say_t", now))
        # (the earliest the plate can speak - her held voice ebbs, so it may come sooner than her will now says - until
        #  the latest, when it speaks or lets her hold it in and the session's clock starts again)
        return [round(t0 + DE.SPEAK_EVERY - EVENT_GAP - 0.5, 2), round(t0 + DE.SPEAK_EVERY * (1.0 + silence) + 1.0, 2)]
    except Exception:
        return None


def _say(H, n, text, shout=None, now=None, cm=None):
    """Out loud (H.s.npcs.say; a call for help is shouted, so others hear it).  False when there was nothing to say."""
    if not _clean(text):
        return False
    mgr = _mgr(H)
    if mgr is None:
        return False
    try:
        if shout:
            mgr.shout(n, text, shout)
        else:
            mgr.say(n, text)
    except Exception:
        errors.report("the Hollow: a captive speaking", who=getattr(n, "id", None))
        return False
    (cm if cm is not None else _cm(n))["line_t"] = _now(H) if now is None else now
    return True


def whispered(H, n, key, now, cm=None, ah=None):
    """Something she knows has passed to the woman beside her (social.py): what she whispered, low - unless she has only just
    spoken, or another of them is speaking.  True when she said it."""
    cm = _cm(n) if cm is None else cm
    if not _can_say(cm, now, LINE_GAP) or 0.0 <= now - _VOICE["t"] < VOICE_GAP:
        return False
    _VOICE["t"] = now
    return _say(H, n, _line(H, key, n, **_fmt(H, n, cm, ah)), now=now, cm=cm)


def spoke(H, n, now=None):
    """A device made her speak and said the line itself (the Echo Cistern's plate): one voice - the mind's spacing starts
    again from now, so nothing of her own (a mode's line, an event's, a queued one) comes out over it in the same breath.
    Every device that speaks for her calls this (docs/hollow.md "The captive's mind")."""
    try:
        _cm(n)["line_t"] = _now(H) if now is None else now
    except Exception:
        errors.report("the Hollow: a line said for her", who=getattr(n, "id", None))


def _queue(cm, key, due, until, fmt=None, shout=None):
    """A line that must not be lost to the spacing (or that comes a moment later, as it dawns on her)."""
    q = cm.setdefault("q", [])
    q.append([key, dict(fmt or {}), due, until, shout])
    if len(q) > 4:
        del q[0]


def _flush(H, n, cm, now, fog=False):
    """Say the first queued line that is due (if the spacing allows).  True when one was said."""
    q = cm.get("q")
    if not q:
        return False
    keep = []
    said = False
    for item in q:
        key, fmt, due, until, shout = item
        if now > until:
            continue
        if not said and now >= due and (not fog or str(key).endswith(".enter")) and _can_say(cm, now, EVENT_GAP):
            said = _say(H, n, _line(H, key, n, **fmt), shout=shout, now=now, cm=cm)
            continue
        keep.append(item)
    cm["q"] = keep
    return said


def _town_name(H, n):
    d = n.d if hasattr(n, "d") else n
    tid = d.get("town") or (d.get("taken") or {}).get("town")
    try:
        t = H.town(tid) if (H is not None and tid) else None
    except Exception:
        t = None
    return (t or {}).get("name")


def _kin(H, n):
    """Her closest, by the name she calls out for: a husband or wife, her mother and father, her sisters and brothers - else
    her best friend.  Never a child of hers (decisions.md, Dec 19: nothing of the Hollow speaks of offspring).  (id, first
    name) or (None, None)."""
    fam = n.d.get("family") or {}
    order = []
    if fam.get("spouse"):
        order.append(fam["spouse"])
    order += [fam[k] for k in ("mother", "father") if fam.get(k)]
    order += list(fam.get("siblings") or [])
    if not order:
        best = None
        for oid, r in (n.mind.rel or {}).items():
            if isinstance(oid, str) and not oid.startswith("hive:") and r.get("kin") != "child" and r.get("like", 0.0) > 0.45 \
                    and (best is None or r["like"] > best[1]):
                best = (oid, r["like"])
        if best:
            order.append(best[0])
    mgr = _mgr(H)
    idx = getattr(mgr, "index", None) or {}
    for oid in order:
        sm = idx.get(oid)
        if sm is not None and not sm.get("alive", True):
            continue
        nm = (sm or {}).get("first")
        if not nm and mgr is not None:
            try:
                nm = mgr.name_of(oid)
            except Exception:
                nm = None
        if nm and nm != "someone":
            return oid, nm
    return None, None


def _captor_word(H, by):
    """What the lines call whoever took her: its designation if she could know it, else the lines' own plain word."""
    mgr = _mgr(H)
    if not by or mgr is None:
        return None
    o = (getattr(mgr, "active", None) or {}).get(by)
    if o is not None:
        return ((o.d.get("hollow") or {}).get("desig")) if is_hollow(o) else None
    return ((getattr(mgr, "index", None) or {}).get(by) or {}).get("desig")


def _fmt(H, n, cm, ah=None):
    """The names her lines are filled with: her town, her closest, whoever took her, the device."""
    now = _now(H)
    base = cm.get("fmt")
    if base is None or now - cm.get("fmt_t", -1e9) > 120.0:
        base = {"town": _town_name(H, n), "kin": _kin(H, n)[1]}
        cm["fmt"] = base
        cm["fmt_t"] = now
    out = {k: v for k, v in base.items() if v}
    by = (ah or {}).get("by") or (n.d.get("taken") or {}).get("by")
    cw = _captor_word(H, by)
    if cw:
        out["captor"] = cw
    kd = (ah or {}).get("kind")
    if kd:
        out["device"] = _device_word(kd)
    return out


def _rel_word(n, oid, name):
    k = (n.mind.rel.get(oid) or {}).get("kin")
    return {"mother": "Mother", "father": "Father"}.get(k) or name


def _ago_words(secs):
    h = secs / GAME_HOUR
    return "a little while ago" if h < 2 else "hours ago" if h < 20 else "a day ago" if h < 48 else "days ago" if h < 24 * 9 \
        else "a long time ago"


def _held_words(secs):
    h = secs / GAME_HOUR
    return "a little while" if h < 2 else "for hours" if h < 12 else "for a day" if h < 48 else "for days"


def _is_alien(H, oid):
    mgr = _mgr(H)
    o = (getattr(mgr, "active", None) or {}).get(oid)
    if o is not None:
        return is_hollow(o)
    return bool(((getattr(mgr, "index", None) or {}).get(oid) or {}).get("hcaste"))


def _hive(H, n, ah=None):
    try:
        hid = (ah or {}).get("hive") or (n.d.get("taken") or {}).get("hive")
        return H.hives.get(hid) if hid else H.hive_of(n)
    except Exception:
        return None


def _night(H):
    try:
        return bool(_mgr(H).is_night())
    except Exception:
        return False


def _far_factor(H, n):
    """Lines come rarer when the player is far off (NPCs still hear them: only rarer)."""
    try:
        p = H.s.player.pos
        return 1.0 if math.hypot(p[0] - n.pos[0], p[2] - n.pos[2]) < 40.0 else 1.6
    except Exception:
        return 1.0


def _hopev(cm, dflt=0.5):
    h = cm.get("hope")
    return dflt if h is None else h


def _held(n):
    d = n.d
    return bool(d.get("ahold") or d.get("tether") or d.get("crown") or d.get("beam"))


# ====================================================================== who is about
def _scan(H, n):
    """From what she sees (n.percepts): the nearest of the Hollow (id, dist, caste), the nearest human from outside
    (id, dist) - the player or anyone not theirs - and the captives near [(id, dist, kin, of her town)]."""
    mgr = _mgr(H)
    idx = getattr(mgr, "index", None) or {}
    al = hu = None
    fel = []
    home = n.d.get("town")
    for pc in getattr(n, "percepts", None) or ():
        if pc.get("kind") != "person":
            continue
        oid = pc.get("id")
        if oid is None or oid == n.id:
            continue
        dd = pc.get("dist")
        dd = 99.0 if dd is None else float(dd)
        if pc.get("hollow") or pc.get("mask") is not None:
            # (a man walking free among them, in their hive, is one of them wearing a face)
            if dd < 24.0 and (al is None or dd < al[1]):
                al = (oid, dd, pc.get("hollow") or "mask")
        elif pc.get("held") or pc.get("taken"):
            if dd < 20.0 and len(fel) < 8:
                r = n.mind.rel.get(oid) or {}
                kin = bool(r.get("kin")) or r.get("romance", 0.0) > 0.4 or r.get("like", 0.0) > 0.45
                town = bool(home) and (idx.get(oid) or {}).get("town") == home
                fel.append((oid, dd, kin, town))
        elif dd < 32.0 and (hu is None or dd < hu[1]):
            hu = (oid, dd)
    fel.sort(key=lambda f: f[1])
    return al, hu, fel


# how much the sight of each of them frightens her (the Reapers took her; the Cantor's song commands the rest)
CASTE_FEAR = {"reaper": 1.25, "cantor": 1.15, "sentinel": 1.05, "keeper": 1.0, "wright": 0.9, "seeker": 0.9, "pilot": 0.9,
              "mask": 0.85, "drone": 0.7}


def _for_me(H, aid, n):
    """Is the one close to her doing something to her - its action or its task naming her (a Keeper come to move her,
    a Wright at her device)?"""
    mgr = _mgr(H)
    br = (getattr(mgr, "brains", None) or {}).get(aid)
    cur = getattr(br, "current", None)
    kw = getattr(cur, "kw", None) or {}
    if any(v == n.id for v in kw.values() if isinstance(v, str)):
        return True
    o = (getattr(mgr, "active", None) or {}).get(aid)
    task = ((getattr(o, "d", None) or {}).get("hollow") or {}).get("task") or {}
    return isinstance(task, dict) and n.id in [v for v in task.values() if isinstance(v, str)]


# ====================================================================== what presses on her
def _context(H, n, hive, dev, kind, kd, ah, rt, cm, now):
    e = n.mind.emotions
    b = n.body
    t, s, v = n.tags, n.stats, n.values
    g = t.get
    med = n.d.get("med") or {}
    tk = n.d.get("taken") or {}

    def mf(k, dflt):
        try:
            x = med.get(k, dflt)
            return clamp(float(dflt if x is None else x))
        except (TypeError, ValueError):
            return dflt
    c = {"F": e.get("fear", 0.0), "Ag": e.get("anger", 0.0), "X": e.get("anxiety", 0.0), "Cu": e.get("curiosity", 0.0),
         "S": max(e.get("sadness", 0.0), e.get("grief", 0.0))}
    c["pain"] = clamp(float(getattr(b, "pain", 0.0) or 0.0))
    c["energy"] = clamp(float(getattr(b, "energy", 1.0)))
    c["sed"] = clamp(float(getattr(b, "sedation", 0.0) or 0.0))
    c["con"] = clamp(float(getattr(b, "consciousness", 1.0)))
    bm = max(1.0, float(getattr(b, "blood_max", 4200.0) or 4200.0))
    c["loss"] = clamp(1.0 - float(getattr(b, "blood", bm)) / bm)
    c["plasma"], c["bone"], c["hush"] = mf("plasma", 0.0), mf("bone", 1.0), mf("hush", 0.0)
    c["strain"], c["hoarse"] = mf("strain", 0.0), mf("hoarse", 0.0)
    temp = float(getattr(b, "temp", 37.0) or 37.0)
    c["cold"] = clamp((36.6 - temp) / 1.4) + clamp(float(getattr(b, "cold_stress", 0.0) or 0.0)) * 0.5
    c["courage"], c["will"], c["selfc"] = s.get("courage", 0.5), s.get("willpower", 0.5), s.get("self_control", 0.5)
    c["will"] = clamp(c["will"] + _will_boost(cm, now))      # ("remember your name": a while's courage, G-11)
    for k in ("kind", "shy", "anxious", "calm", "curious", "intellectual", "disciplined", "pious", "outgoing", "cheerful", "aggressive",
              "proud"):
        c[k] = g(k, 0.0)
    c["kind"] = max(c["kind"], g("empathetic", 0.0))
    c["stub"] = clamp(c["will"] * 0.5 + c["proud"] * 0.35 + g("rebellious", 0.0) * 0.35 + g("stubborn", 0.0) * 0.5
                      + v.get("freedom", 0.5) * 0.2 + c["aggressive"] * 0.15)
    c["held_d"] = max(0.0, now - float(ah.get("t", now) or now))
    try:
        c["held_a"] = max(c["held_d"], now - float(tk["t"])) if tk.get("t") is not None else c["held_d"]
    except (TypeError, ValueError):
        c["held_a"] = c["held_d"]
    c["days"] = c["held_a"] / GAME_DAY
    c["new"] = c["held_d"] < 90.0
    c["quell"] = clamp(c["hush"] * 0.8 + c["sed"])
    c["ex"] = cm.get("ex", 0.0)
    # v2 (economy_minds.md 7.3): the new med fields - tone (default 0.8), the haem and platelet debts, the titre - and
    # the fever; the strongest pattern she was conditioned to (med.calls: the Carillon's)
    c["tone"] = mf("tone", 0.8)
    c["hb"], c["plt"], c["titre"] = mf("hb", 0.0), mf("plt", 0.0), mf("titre", 0.0)
    c["fever"] = max(0.0, temp - 37.2)
    c["calls"] = _calls(med.get("calls"))
    c["tired"] = clamp((1.0 - c["energy"]) * 0.6 + c["ex"] * 0.5 + c["loss"] * 1.0 + c["plasma"] * 0.5 + c["strain"] * 0.4
                       + 0.3 * c["hb"] + 0.2 * (1.0 - c["tone"]))
    cm["tired"], cm["sed"] = c["tired"], c["sed"]
    c["night"] = _night(H)
    cr = n.d.get("crown")
    try:
        c["grip"] = clamp(float((cr or {}).get("grip", 0.85))) if cr else (0.85 if kd in ("loom", "dynamo") else 0.0)
    except (TypeError, ValueError):
        c["grip"] = 0.85
    c["st"] = (dev or {}).get("st") or {}
    c["fog"] = bool(getattr(kind, "stasis", False)) and (hive or {}).get("power", 1.0) > 0.05 and (dev or {}).get("on", True)
    al, hu, fel = _scan(H, n)
    c["al"], c["hu"], c["fel"] = al, hu, fel
    c["al_d"] = al[1] if al else 99.0
    c["al_w"] = CASTE_FEAR.get(al[2], 1.0) if al else 1.0
    c["for_me"] = bool(al and al[1] < 6.0 and _for_me(H, al[0], n))
    rt["al"], rt["hu"] = al, hu
    rt["fe"] = fel[0][0] if fel else None
    c["hope"] = _hope(cm, c, now)
    # v2 (7.3): the factory as heard on her deck (ambient.py) and her social life (social.py): her ties near, what she
    # knows, a kin of hers held here, the share of her neighbours standing against the machine and what each stand of
    # theirs adds to the same mode of hers (boost)
    try:
        from . import ambient as AMB
        c["amb"] = AMB.record(H, hive, dev, now=now) if hive is not None else {}
    except Exception:
        errors.report("the Hollow: a captive hearing the factory", who=getattr(n, "id", None))
        c["amb"] = {}
    soc = {}
    try:
        from . import social as SOC
        soc = SOC.context(H, n, hive, dev, kd, c, now) if hive is not None else {}
    except Exception:
        errors.report("the Hollow: a captive's social life (context)", who=getattr(n, "id", None))
    c["ties"] = soc.get("ties", (0, 0.0))
    c["know"] = soc.get("know", (0.0, None))
    c["kin_here"] = bool(soc.get("kin_here")) or any(k.startswith("k:") for k in cm.get("seen", {}))
    c["nres"] = soc.get("nres", 0.0)
    c["door"], c["help"] = bool(soc.get("door")), bool(soc.get("help"))
    boost = dict(soc.get("boost") or {})
    cb = cm.get("calm_b")
    if isinstance(cb, list) and len(cb) == 2 and now < cb[1]:
        for mode in _modes(kd):
            if _hm(kd, mode) == "calm":
                boost[mode] = boost.get(mode, 0.0) + cb[0]    # ("breathe slowly": the calm held more easily)
    c["boost"] = boost
    return c


def _calls(v):
    """The strongest pattern she was conditioned to (med.calls: {pattern: strength}, or one number), 0..1."""
    if isinstance(v, dict):
        best = 0.0
        for x in v.values():
            if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x):
                best = max(best, float(x))
        return clamp(best)
    if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v):
        return clamp(float(v))
    return 0.0


def _will_boost(cm, now):
    """What the player's "remember your name" still lends her will (at most WILL_BOOST, fading WILL_FADE a game hour)."""
    wb = cm.get("will_b")
    if not (isinstance(wb, list) and len(wb) == 2):
        return 0.0
    return max(0.0, min(WILL_BOOST, float(wb[0]) - WILL_FADE * max(0.0, now - float(wb[1])) / GAME_HOUR))


def _hope_base(c):
    """Where hope settles by itself: it ebbs with the days held, the haze and the drugs; the strong-willed and the
    cheerful keep more of it."""
    return clamp(0.72 - c["days"] * 0.1 - c["hush"] * 0.35 - c["sed"] * 0.1 + c["cheerful"] * 0.1 + c["will"] * 0.15 + c["courage"] * 0.1,
                 0.05, 0.9)


def _hope(cm, c, now):
    h = cm.get("hope")
    if h is None:
        h = cm["hope"] = _hope_base(c)
    return h


def _drives(c):
    """The pulls underneath every device's modes."""
    F, Ag, X, S = c["F"], c["Ag"], c["X"], c["S"]
    q, tired, hope = c["quell"], c["tired"], c["hope"]
    new = 0.3 if c["new"] else 0.0
    hu = c["hu"]
    d = {}
    d["resist"] = (0.3 + Ag * 0.6 + c["courage"] * 0.25 + c["stub"] * 0.5 + new) * (1.0 - q * 0.8) - tired * 0.6 \
        - min(0.4, c["days"] * 0.08) - c["ex"] * 0.7
    d["panic"] = (F * 0.9 + X * 0.4 + c["anxious"] * 0.4 - c["courage"] * 0.35 - c["calm"] * 0.3 - c["selfc"] * 0.2 - 0.2 + new * 0.8) \
        * (1.0 - q * 0.9) - tired * 0.3 - c["ex"] * 0.5
    near = c["al_d"] < 5.0 or (hu is not None and hu[1] < 8.0)
    d["plead"] = (0.25 + c["kind"] * 0.2 + c["shy"] * 0.2 + (1.0 - c["courage"]) * 0.3 + F * 0.3 + (0.2 if hope < 0.6 else 0.0)
                  + (0.3 if c["for_me"] else 0.0)) if near else -1.0
    if c["for_me"]:
        d["resist"] += 0.15 * c["stub"]                       # (it has come for her: the bold fight, the rest beg)
        d["panic"] += 0.2 * (1.0 - c["courage"])
    d["call"] = 0.12 + F * 0.2 + hope * 0.25 + c["outgoing"] * 0.2 - c["shy"] * 0.2 + (0.65 if hu else 0.0) + (0.1 if c["fel"] else 0.0) \
        - (0.45 if c["al_d"] < 6.0 else 0.0) - q * 0.3
    d["endure"] = 0.2 + c["disciplined"] * 0.4 + c["calm"] * 0.3 + c["will"] * 0.3 + c["selfc"] * 0.25 + c["pious"] * 0.2 \
        + min(0.3, c["held_d"] / 600.0) + tired * 0.2
    d["watch"] = 0.05 + c["curious"] * 0.5 + c["intellectual"] * 0.4 + c["Cu"] * 0.3 - F * 0.4
    d["despair"] = ((0.45 - hope) * 1.6 + S * 0.6 + min(0.4, c["days"] * 0.08) + tired * 0.2 - c["cheerful"] * 0.2 - c["will"] * 0.1
                    - (0.35 if hu is not None and hu[1] < 20.0 else 0.0)) if hope < 0.5 else -1.0
    d["weak"] = c["loss"] * 1.6 + c["plasma"] * 0.9 + (1.0 - c["energy"]) * 0.4 + (1.0 - c["con"]) * 0.8
    d["numb"] = c["hush"] * 0.6 + c["sed"] * 0.9 + min(0.3, c["days"] * 0.05) - F * 0.3
    # v2 (economy_minds.md 7.3), all small: the new med fields weaken her; her neighbours' stand (tie-weighted) and a
    # door or a route to wait for stiffen her; help on its way or a kin near holds despair off; the conditioning numbs
    d["weak"] += 1.0 * c.get("hb", 0.0) + 0.5 * c.get("plt", 0.0) + 0.6 * c.get("fever", 0.0)
    d["resist"] += 0.2 * c.get("nres", 0.0) + (0.15 if c.get("door") else 0.0)
    if d["despair"] > -1.0 and (c.get("help") or c.get("kin_here")):
        d["despair"] -= 0.25
    d["numb"] += 0.5 * c.get("calls", 0.0)
    return d


def _generic_scores(kd, c, d):
    """A MindSpec kind's modes scored from the drives by each one's hold.m (_HM_DRIVE) - what stands for a mode its
    Kind's scores hook does not score: a fight from resist, a panic from panic, a talk only with a woman near."""
    out = {}
    for mode in _modes(kd):
        h = _hm(kd, mode)
        dr = _HM_DRIVE.get(h, "endure")
        if dr is None:
            v = -1.0
        elif dr == "faint":
            v = (d["weak"] - 0.9) if c["con"] < 0.5 else -1.0
        elif dr == "weak":
            v = d["weak"] + c["tired"] * 0.8 - 0.45          # (worn out: weak, or tired to the bone)
        elif dr == "talk":
            rng = 3.0
            try:
                from . import social as SOC
                rng = max(rng, SOC.range_of(kd))
            except Exception:
                pass
            near = [f for f in c["fel"] if f[1] <= rng]
            v = (0.25 + c["outgoing"] * 0.3 + c["kind"] * 0.2 + (0.2 if any(f[2] for f in near) else 0.0)
                 - c["quell"] * 0.3) if near else -1.0
        elif dr == "numb":
            v = d["numb"] + (0.25 if h in ("doze", "dream") and c["night"] else 0.0)
        else:
            v = d[dr]
        out[mode] = v
    return out


def _mind_scores(kd, c, d, cm, now):
    """A MindSpec kind's modes: its Kind's scores hook (the row's mind.scores: kind.<name>(c, d, cm, now) -> {mode:
    score}) for what it scores, the drives by hold.m for the rest; a score that is no finite number is not taken."""
    out = _generic_scores(kd, c, d)
    name = SCORERS.get(kd)
    k = _kinds().get(kd) if name else None
    fn = getattr(k, name, None) if k is not None else None
    if callable(fn):
        try:
            got = fn(c, d, cm, now)
        except Exception:
            errors.report("the Hollow: a kind's mode scores (%s)" % kd)
            got = None
        if isinstance(got, dict):
            for mode in out:
                v = got.get(mode)
                if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v):
                    out[mode] = float(v)
    return out


def _kind_scores(kd, c, d, cm, now):
    """Each of the device's modes, scored from the drives and what this device is doing to her."""
    if kd in MINDS:
        return _mind_scores(kd, c, d, cm, now)
    F, Ag, S = c["F"], c["Ag"], c["S"]
    q, tired = c["quell"], c["tired"]
    st = c["st"] if isinstance(c["st"], dict) else {}
    if kd == "berth":
        fog = c["fog"]
        return {"struggle": d["resist"] * 0.8, "panic": d["panic"] + c["anxious"] * 0.2 + (0.0 if fog else 0.25),
                "muffled": d["call"] + 0.05, "plead": d["plead"], "endure": d["endure"], "watch": d["watch"] + 0.1,
                "dream": (0.1 + d["numb"] * 0.5 + min(0.7, c["held_d"] / GAME_HOUR * 0.35) + (0.3 if c["night"] else 0.0) - F * 0.6)
                if fog else -1.0,
                "despair": d["despair"], "wake": -1.0 if fog else F * 0.8 + 0.35}
    if kd == "frame":
        try:
            gem = float(st.get("gem", 0.0) or 0.0)
        except (TypeError, ValueError):
            gem = 0.0
        return {"struggle": d["resist"], "endure": d["endure"],
                "count": 0.2 + c["disciplined"] * 0.3 + c["intellectual"] * 0.35 + c["will"] * 0.2 + min(0.3, cm.get("gems", 0) * 0.05)
                + (0.1 if st.get("flow") else 0.0) - F * 0.25,
                "plead": d["plead"], "call": d["call"], "watch_gems": d["watch"] + min(0.4, gem * 0.6) + c["curious"] * 0.15,
                "dizzy": d["weak"] * 1.2 - 0.35, "faint": (d["weak"] - 0.9) if c["con"] < 0.5 else -1.0,
                "cold": c["cold"] * 1.2 + c["plasma"] * 0.4 - 0.3, "despair": d["despair"]}
    if kd == "cocoon":
        try:
            grow = float(st.get("grow", 0.0) or 0.0)
        except (TypeError, ValueError):
            grow = 0.0
        return {"claustro": d["panic"] + c["anxious"] * 0.4 + 0.15 - min(0.4, c["held_d"] / 1800.0), "endure": d["endure"],
                "muffled": d["call"], "plead": d["plead"],
                "listen": 0.1 + c["curious"] * 0.3 + min(0.4, c["held_d"] / 1200.0) + d["numb"] * 0.2 + grow * 0.2,
                "numb": d["numb"] + (1.0 - c["bone"]) * 1.5 + min(0.3, c["held_d"] / 2400.0) - F * 0.2, "despair": d["despair"]}
    if kd == "loom":
        pulsed = now - cm.get("pulse_t", -1e9) < 30.0
        near = [f for f in c["fel"] if f[1] < 3.6]
        return {"work": 0.35 + q * 0.5 + c["grip"] * 0.3 + tired * 0.1,
                "resist": d["resist"] * (1.0 - c["grip"] * 0.45) + c["stub"] * 0.1 - (0.5 if pulsed else 0.0),
                "weep": S * 0.7 + max(0.0, d["despair"]) * 0.5 + c["kind"] * 0.1 - 0.05,
                "whisper": (0.3 + c["outgoing"] * 0.3 + c["kind"] * 0.2 + (0.2 if any(f[2] for f in near) else 0.0)) if near else -1.0,
                "slump": tired * 1.1 + c["strain"] * 0.8 - 0.45}
    if kd == "memory":
        read = now - cm.get("read_t", -1e9) < 25.0
        return {"shield": d["resist"] * 0.8 + c["will"] * 0.4 + (0.25 if c["new"] else 0.0), "panic": d["panic"] + 0.1,
                "plead": d["plead"], "relive": 0.2 + S * 0.5 + (0.45 if read else 0.0) + d["numb"] * 0.2,
                "drift": d["numb"] * 0.8 + tired * 0.3 + min(0.3, c["held_d"] / 1800.0), "despair": d["despair"]}
    if kd == "cradle":
        sed = c["sed"]
        return {"drift": 0.2 + d["numb"] * 0.7 + sed * 0.4,
                "haze": d["resist"] * 0.7 + c["will"] * 0.3 - sed * 0.6 - c["hush"] * 0.3,
                "calm": d["numb"] * 0.9 + c["hush"] * 0.4 - F * 0.3 - 0.05,
                "wake_panic": (F * 0.9 + 0.15 - sed * 1.2) if sed < 0.3 else -1.0, "despair": d["despair"],
                "doze": 0.25 + sed * 0.8 + (1.0 - c["energy"]) * 0.5 + (0.3 if c["night"] else 0.0)}
    if kd == "organ":
        return {"hum": 0.4 + q * 0.5 + tired * 0.15, "break": d["resist"] * 0.9 + Ag * 0.3 - c["hoarse"] * 0.4,
                "weep": S * 0.7 + max(0.0, d["despair"]) * 0.4,
                "breathless": c["hoarse"] * 0.8 + (1.0 - c["energy"]) * 0.4 + c["strain"] * 0.3 - 0.3, "endure": d["endure"],
                "despair": d["despair"], "faint": (d["weak"] - 0.9) if c["con"] < 0.5 else -1.0}
    if kd == "dynamo":
        pulsed = now - cm.get("pulse_t", -1e9) < 30.0
        return {"walk": 0.4 + q * 0.5 + c["grip"] * 0.3, "resist": d["resist"] * (1.0 - c["grip"] * 0.45) - (0.5 if pulsed else 0.0),
                "stumble": tired * 0.5 - 0.25, "despair": d["despair"],
                "collapse": ((1.0 - c["energy"]) * 1.2 + c["strain"] * 0.8 - 1.1) if c["energy"] < 0.12 else -1.0}
    if kd == "maw":
        return {"terror": F * 1.0 + 0.4, "struggle": d["resist"] + 0.1}
    if kd == "echo":
        spoke = now - cm.get("speak_t", -1e9) < 12.0
        return {"speak": 0.1 + q * 0.6 - d["resist"] * 0.4 + (0.6 if spoke else 0.0), "silence": d["resist"] * 0.9 + c["will"] * 0.3,
                "rage": Ag * 1.0 + c["aggressive"] * 0.3 + c["proud"] * 0.2 - F * 0.3 - 0.1, "despair": d["despair"]}
    return {"struggle": d["resist"], "panic": d["panic"], "plead": d["plead"], "endure": d["endure"], "watch": d["watch"],
            "despair": d["despair"]}


def _choose(kd, c, rt, cm, now, due=True):
    """The mode that fits now (and its scores).  A sharp change re-scores with the mode she is in holding an edge; when
    its time is up (due) it is worn instead - it goes on only if it still clearly leads, and each time it does, it needs
    a wider lead (nobody fights, weeps or counts for ever).  What she just left counts for less (variety); the
    strong-willed hold on to a fight longer."""
    d = _drives(c)
    sc = _kind_scores(kd, c, d, cm, now)
    for k, b in (c.get("boost") or {}).items():
        if k in sc and sc[k] > -1.0:
            sc[k] += b                                    # (a neighbour's stand, the calm a phrase lends: social.py)
    cur = rt.get("cm")
    did = cm.setdefault("did", {})
    for k in list(sc):
        if sc[k] <= -1.0:
            continue
        if k == "despair" and cur != "despair" and now - cm.get("despair_t", -1e9) < 60.0:
            sc[k] = -1.0
            continue
        sc[k] += random.uniform(0.0, 0.15)
        if k == cur:
            grip = c["will"] * 0.2 if _resisting(kd, k) else 0.0
            sc[k] += (grip - 0.3 - 0.2 * rt.get("ext", 0)) if due else (0.15 + grip)
        else:
            age = now - did.get(k, -1e9)
            if age < 40.0:
                sc[k] -= 0.3 * (1.0 - age / 40.0)
    best = max(sc, key=sc.get)
    return best, sc


def _set_mode(H, n, kd, ah, rt, cm, m, now, think=True):
    """The bookkeeping of a new mode: what was left is stamped (variety, despair's spacing), the hold's word, a thought, and
    the new mode's first line soon (never on top of the last)."""
    old = rt.get("cm")
    if old == m:
        return
    if old:
        cm.setdefault("did", {})[old] = now
        if old == "despair":
            cm["despair_t"] = now
    rt["cm"] = m
    rt["mode"] = _hm(kd, m)
    rt["mode_t"] = now
    ah["m"] = m
    spec = _spec(kd, m)
    if spec[4]:
        rt["next_line"] = min(rt.get("next_line", now + 4.0), now + random.uniform(1.5, 4.0))
    if think and random.random() < 0.6:
        _think(H, n, "despair" if m == "despair" and random.random() < 0.3 else _mode_key(kd, m), now, **_fmt(H, n, cm, ah))


def _forceable(kd, m):
    """May an event force mode m on her in this kind?  One of the kind's own modes, talk or limp - or a mode one of a
    MindSpec kind's own events names (EV_MODES: the Consoler's phrase -> watch, the Thorn's reaction -> panic), shown by
    its documented hold.m (KSPEC, HM_OVER or the shared SPEC) for the event's seconds."""
    return m in _modes(kd) or m in ("talk", "limp") or m in EV_MODES.get(kd, ())


def _force(rt, kd, m, secs, now):
    """An event forces a mode for a while (when the device has it, or its own event row names it)."""
    if _forceable(kd, m):
        rt["force"] = [m, now + secs]
        return True
    return False


# ====================================================================== the second's feelings
def _feelings(H, n, kd, ah, rt, cm, c, now, dt):
    m = n.mind
    e = m.emotions
    by = ah.get("by")
    hid = ah.get("hive")
    w = n.d.get("hollow_where")
    # the restraint, and what the device does to her body
    if c["pain"] > 0.1 or kd in ("frame", "cocoon", "maw"):
        m.approach("discomfort", 0.2 + c["pain"] * 0.5, 0.05, by, PAINS.get(PAIN_KEY.get(kd, kd), "it holds me fast and won't let go"),
                   w, now)
    if kd == "frame" and (c["plasma"] > 0.25 or c["loss"] > 0.12):
        m.approach("fear", 0.25 + c["plasma"] * 0.4, 0.04, by, "they're draining me", w, now)
    elif kd == "cocoon" and c["bone"] < 0.9:
        m.approach("discomfort", 0.3 + (1.0 - c["bone"]) * 1.5, 0.04, None, "my bones ache from the inside", w, now)
    elif kd == "organ" and c["hoarse"] > 0.3:
        m.approach("discomfort", 0.25 + c["hoarse"] * 0.4, 0.04, None, "my throat is raw", w, now)
    elif kd in ("loom", "dynamo") and c["strain"] > 0.3:
        m.approach("discomfort", 0.25 + c["strain"] * 0.4, 0.04, None, "my arms ache and my hands are numb" if kd == "loom"
                   else "my feet are raw and my legs won't stop", w, now)
    elif kd == "memory":
        m.approach("anxiety", 0.35, 0.05, None, "something is in my head, reading", w, now)
    elif kd in MINDS:
        k = _kinds().get(kd)
        fn = getattr(k, "feel", None) if k is not None else None
        if callable(fn):
            try:
                fn(H, n, ah, rt, cm, c, now, dt)          # (what this kind's procedure does to her body and mind)
            except Exception:
                errors.report("the Hollow: a kind's feelings (%s)" % kd, who=getattr(n, "id", None))
    # one of them close
    if c["al_d"] < 6.0:
        lvl = (0.3 + 0.35 * (1.0 - c["courage"])) * (1.0 - c["al_d"] / 6.0) * (1.0 - c["quell"] * 0.6) * c["al_w"]
        if c["for_me"]:
            lvl = min(1.0, lvl + 0.25)
        m.approach("fear", lvl, 0.15, c["al"][0], "it's coming for me" if c["for_me"] else "one of them is right here", w, now)
        m.approach("disgust", 0.2, 0.05, c["al"][0], "that black shine, those eyes", w, now)
    # the haze and the conditioning damp fear and fight (the Hush Cradle's whole purpose)
    damp = (c["sed"] + c["hush"] * 0.5) * 0.02 * dt
    if damp > 0:
        for k in ("fear", "anger", "anxiety"):
            if k in e:
                e[k] *= max(0.0, 1.0 - damp)
    # hope settles; despair deepens with the days
    h = _hopev(cm)
    base = _hope_base(c)
    cm["hope"] = h = clamp(h + (base - h) * min(1.0, 0.02 * dt))
    if h < 0.5:
        m.approach("sadness", (0.5 - h) * 0.9, 0.03, None, "nobody is coming for me", w, now)
    if c["stub"] > 0.45 and by:
        m.approach("anger", c["stub"] * 0.45, 0.03, by, "how dare they do this to me", w, now)
    # what she thinks of them grows worse, slowly (once a minute)
    if now - cm.get("rel_t", -1e9) > 60.0:
        cm["rel_t"] = now
        if by and m.rel_of(by).get("like", 0.0) > -0.8:
            m.adjust(by, like=-0.02, trust=-0.02, fear=0.01)
        if hid:
            m.adjust("hive:" + hid, like=-0.02, fear=0.01)
    # winded by struggling and panic; it passes once she stops
    mode = rt.get("cm")
    if _resisting(kd, mode) or mode in ("claustro", "wake", "wake_panic", "stumble"):
        cm["ex"] = min(1.0, cm.get("ex", 0.0) + dt / 25.0)
    elif mode in ("panic", "terror") or (kd in MINDS and _hm(kd, mode) in ("panic", "terror", "claustro")):
        cm["ex"] = min(1.0, cm.get("ex", 0.0) + dt / 15.0)
    else:
        cm["ex"] = max(0.0, cm.get("ex", 0.0) - dt / 40.0)
    sc = n.d.get("hollow_scar")
    if isinstance(sc, dict):
        sc["pk"] = round(max(float(sc.get("pk", 0.0) or 0.0), e.get("fear", 0.0)), 3)


PAINS = {"frame": "the barbs in my arms", "cocoon": "the cold bands at my arms, my hips and my shins",
         "maw": "the arch round me, the band at my wrist",
         "loom": "the sleeves move my fingers for me", "dynamo": "it walks my legs for me", "organ": "the plate on my back, the sac at my throat",
         "echo": "the plate against my jaw", "berth": "the bands and the mask", "cradle": "the membrane and the sweet air",
         "memory": "the filaments on my hair"}


# ====================================================================== the people about her
def _people(H, n, kd, ah, rt, cm, c, now):
    """An alien coming close and going away; a human come from outside (hope, and a plea); her kin or a woman of her town
    among the captives.  True when she said something."""
    m = n.mind
    seen = cm.setdefault("seen", {})
    al, hu = c["al"], c["hu"]
    said = False
    fog = c["fog"]
    fmt = _fmt(H, n, cm, ah)
    cat = "despair" if c["hope"] < 0.2 else None
    w = n.d.get("hollow_where")
    if al is not None and al[1] < 4.5:
        if cm.get("al_near") != al[0]:
            cm["al_near"] = al[0]
            m.feel("fear", 0.12 + 0.2 * (1.0 - c["courage"]) * (1.0 - c["quell"] * 0.6), al[0], "one of them came right up to me", w, now)
            m.adjust(al[0], fear=0.04, like=-0.03)
            rt["sharp"] = True
            if not fog and now - seen.get("an", -1e9) > 40.0 and _can_say(cm, now, 4.0) and random.random() < 0.7:
                seen["an"] = now
                said = _say(H, n, _line(H, "alien_near", n, cat=cat, **fmt), now=now, cm=cm)
    elif cm.get("al_near") and (al is None or al[1] > 9.0):
        cm["al_near"] = None
        if not fog and now - seen.get("al", -1e9) > 40.0 and _can_say(cm, now, 4.0) and random.random() < 0.5:
            seen["al"] = now
            said = _say(H, n, _line(H, "alien_leaves", n, cat=cat, **fmt), now=now, cm=cm)
    if hu is not None:
        hid, hd = hu
        hs = cm.setdefault("hu_t", {})
        first = now - hs.get(hid, -1e9) > 240.0
        hs[hid] = now
        if len(hs) > 12:
            for k in sorted(hs, key=hs.get)[:4]:
                hs.pop(k, None)
        if first:
            # someone from outside: hope flares (it was low; it is not now) - and it is news to whisper (a help rumour)
            cm["hope"] = min(1.0, _hopev(cm) + 0.35)
            m.feel("hope", 0.45, hid, "someone from outside is here", w, now)
            m.feel("surprise", 0.3, hid, "a person - not one of them", w, now)
            _learn(H, n, ah, "help", s=0.9)
            rt["re"] = 0.0                                     # (whatever she was doing is over: someone is here)
            rt["hope_t"] = now
            if not said and _can_say(cm, now, EVENT_GAP):
                key = _mode_key(kd, "muffled") if fog else "rescuer_seen"
                said = _say(H, n, _line(H, key, n, name=_name(H, hid), **fmt), shout=(None if fog or hd < 7.0 else "help"), now=now, cm=cm)
                seen["hp"] = now
        elif hd < 12.0 and not said and now - seen.get("hp", -1e9) > random.uniform(12.0, 20.0) and _can_say(cm, now, 6.0) \
                and not 0.0 <= now - _VOICE["t"] < VOICE_GAP:
            seen["hp"] = now
            rt["hope_t"] = now
            _VOICE["t"] = now
            key = _mode_key(kd, "muffled") if fog else "rescuer_plea"
            loud = not fog and hd >= 6.0 and c["al_d"] > 10.0
            said = _say(H, n, _line(H, key, n, name=_name(H, hid), **fmt), shout=("help" if loud else None), now=now, cm=cm)
    if not said and not fog:
        for fid, fdist, kin, town in c["fel"]:
            if kin:
                key = "k:" + fid
                if now - seen.get(key, -1e9) <= 300.0:
                    continue
                if not _can_say(cm, now, 3.0):
                    break
                seen[key] = now
                nm = _name(H, fid)
                m.feel("sadness", 0.35, fid, "they have %s too" % nm, w, now)
                m.feel("anger", 0.2 + c["stub"] * 0.3, ah.get("by"), "they have %s too" % nm, w, now)
                m.feel("fear", 0.15, fid, "what are they doing to %s?" % nm, w, now)
                if _flag(ah, "kin:" + fid):
                    _remember(m, n.d, now, "hollow", "The Hollow have %s too - I saw %s held in their hive" % (nm, nm), fid, _where(n), -0.85, 0.9,
                              tags=["hollow", "captive", "kin"], ah=ah)
                    _learn(H, n, ah, "kin", s=0.9, who=(n.id, fid))
                f2 = dict(fmt)
                f2["kin"] = nm
                said = _say(H, n, _line(H, "kin_seen", n, rel=_rel_word(n, fid, nm), **f2), shout=("help" if fdist > 6.0 else None),
                            now=now, cm=cm)
                break
            if town and now - seen.get("t:" + fid, -1e9) > 600.0:
                seen["t:" + fid] = now
                if random.random() < 0.5 and _can_say(cm, now, 6.0):
                    said = _say(H, n, _line(H, "townsfolk_seen", n, **fmt), now=now, cm=cm)
                    break
            elif now - seen.get("f:" + fid, -1e9) > 300.0:
                seen["f:" + fid] = now
                if random.random() < 0.3 and _can_say(cm, now, LINE_GAP):
                    said = _say(H, n, _line(H, "fellow_seen", n, **fmt), now=now, cm=cm)
                    break
    if len(seen) > 40:
        for k in sorted(seen, key=seen.get)[:len(seen) - 40]:
            seen.pop(k, None)
    return said


def _learn(H, n, ah, k, **kw):
    """Something she saw is news among the held (social.learn): a rumour born of it, known to her."""
    try:
        from . import social as SOC
        hive = _hive(H, n, ah)
        if hive is not None:
            SOC.learn(H, hive, n.id, k, **kw)
    except Exception:
        errors.report("the Hollow: a rumour born", who=getattr(n, "id", None))


def _name(H, oid):
    try:
        if oid == H.s.player.id:
            return H.s.player.name
    except Exception:
        pass
    try:
        nm = H.name_of(oid)
    except Exception:
        nm = None
    return nm if nm and nm != "someone" else None


# ====================================================================== what the device did
def _event(H, n, kd, ah, rt, cm, c, ev, now):
    """A word from the device (Kind.tick): a forced mode, a line, feelings, a memory that matters.  True when she spoke.
    A MindSpec kind's own words (KEVENTS) come before the shared ones; ("phrase", key) and ("tap", key) are the
    player's fixed words and taps reaching her (_heard)."""
    if isinstance(ev, tuple) and len(ev) == 2 and ev[0] in ("phrase", "tap"):
        return _heard(H, n, kd, ah, rt, cm, c, ev[0], ev[1], now)
    if not isinstance(ev, str):
        return False
    own = KEVENTS.get((kd, ev))
    spec = own or EVENTS.get(ev)
    if spec is None:
        if ev == "work" and random.random() < 0.1:
            _think(H, n, "loom.work", now)
        return False
    mode, secs, key, feels, mem = spec
    m = n.mind
    by = ah.get("by")
    fmt = _fmt(H, n, cm, ah)
    w = n.d.get("hollow_where")
    for f in feels:
        emo, amt = f[0], f[1]
        why = f[2] if len(f) > 2 else "what %s did" % _noun(kd)
        m.feel(emo, amt * (1.0 - c["quell"] * 0.5), by if emo in ("fear", "anger") else None, why, w, now)
    hope = _hopev(cm)
    if own:
        pass                                                  # (a kind's own word does what its row says, whatever its name)
    elif ev == "gem":
        cm["gems"] = cm.get("gems", 0) + 1
        hope -= 0.02
    elif ev == "pulse":
        cm["pulse_t"] = now
        ah["resist"] = 0.0
        hope -= 0.04
    elif ev in ("taken_home", "taken_kin", "taken_face", "taken_map"):
        cm["read_t"] = now
        hope -= 0.08
        if ah.get("hive"):
            m.adjust("hive:" + ah["hive"], like=-0.1)
    elif ev == "wake":
        hope += 0.2                                           # (the thing failed: a chance)
    elif ev == "speak":
        cm["speak_t"] = now
    elif ev == "band":
        hope -= 0.05
        if by:
            m.adjust(by, like=-0.15, fear=0.1)
    cm["hope"] = clamp(hope)
    if mem and _flag(ah, "ev:" + ev):
        txt = _fill(mem[0], noun=_held_in(kd), town=fmt.get("town") or "my town", kin=fmt.get("kin") or "my mother")
        _remember(m, n.d, now, "hollow", txt, by, _where(n), mem[1], mem[2], tags=["hollow", kd or "device", ev], ah=ah)
    m_ = EV_MODE.get((kd, ev), mode)
    key = EV_KEY.get((kd, ev), key)
    if key and "%s" in key:
        key = (key.replace("%s", LINE_KIND.get(kd, kd or "frame")), key.replace("%s", "frame"))
    thought = _event_thought(H, n, kd, key, cm, now, fmt)
    if m_ and _force(rt, kd, m_, secs, now):
        _set_mode(H, n, kd, ah, rt, cm, m_, now, think=not thought)
    if not key:
        return False
    if c["fog"] and ev != "wake":
        return False                                          # (the pod's fog: nothing she says reaches anyone)
    if _can_say(cm, now, EVENT_GAP):
        return _say(H, n, _line(H, key, n, **fmt), now=now, cm=cm)
    k0 = key[0] if isinstance(key, tuple) else key
    _queue(cm, k0, now, now + 5.0, fmt)
    return False


def _event_thought(H, n, kd, key, cm, now, fmt):
    """The thought written for an event's own word (THOUGHTS under its line key), in place of its mode's - as rarely as an
    event's line may be said (EVENT_GAP).  True when she thought it."""
    k = key[0] if isinstance(key, tuple) else key
    if not k or not (k.startswith(LINE_KIND.get(kd, kd or "frame") + ".") or "." not in k):
        return False                                          # (none written, or another machine's)
    if k not in (getattr(_cl(), "THOUGHTS", None) or {}) or 0.0 <= now - cm.get("ev_think_t", -1e9) < EVENT_GAP:
        return False
    cm["ev_think_t"] = now
    _think(H, n, k, now, **fmt)
    return True


def _heard(H, n, kd, ah, rt, cm, c, ev, key, now):
    """The player's fixed words (ev "phrase") or a tap on the plate (ev "tap") reaching her on her tick (integration
    G-11; panel_text.PHRASES, TAPS): the effect by key from PHRASE_FX / TAP_FX, halved for each time she heard the same
    key in the last HEARD_H game hours, softened by the haze; the kind's own event row for the word, when it has one (its forced
    mode, its line - consoler.phrase, inmost.phrase, ganglion.tap -, its feelings, a memory once), else a thought.  The
    words "help is coming" and "your people are looking for you" are a help rumour to her; a tap may pass on along the
    trunk as a strike's sign (social.py).  True when she spoke."""
    fx = (PHRASE_FX if ev == "phrase" else TAP_FX).get(key)
    if not fx:
        return False
    heard = cm.get("heard")
    if not isinstance(heard, list):
        heard = cm["heard"] = []
    heard[:] = [h for h in heard if isinstance(h, list) and len(h) == 3 and now - h[0] < HEARD_H * GAME_HOUR][-12:]
    rep = sum(1 for h in heard if h[1] == ev and h[2] == key)
    heard.append([now, ev, key])
    f = 0.5 ** rep * (1.0 - c["quell"] * 0.5)
    m = n.mind
    e = m.emotions
    w = n.d.get("hollow_where")
    hope = _hopev(cm)
    for k, v in fx.items():
        x = v * f
        if k == "hope":
            hope = clamp(hope + x)
            m.feel("hope", clamp(x * 2.0), None, "a voice from outside reached me" if ev == "phrase" else "someone out there tapped",
                   w, now)
        elif k == "fear":
            if "fear" in e:
                e["fear"] = clamp(e["fear"] + x)
        elif k == "will":
            cm["will_b"] = [round(min(WILL_BOOST, _will_boost(cm, now) + x), 4), round(now, 1)]
        elif k == "calm":
            cm["calm_b"] = [round(x, 4), round(now + CALM_S, 1)]
    cm["hope"] = hope
    rt["re"] = min(rt.get("re", now), now + 1.0)
    said = thought = False
    spec = KEVENTS.get((kd, ev))
    if spec:
        mode, secs, lkey, feels, mem = spec
        for fe in feels:
            m.feel(fe[0], fe[1] * f, None, fe[2] if len(fe) > 2 else "the words from outside", w, now)
        if mem and _flag(ah, "ev:" + ev):
            _remember(m, n.d, now, "hollow", _fill(mem[0], noun=_noun(kd), town="my town", kin="my mother"), None, _where(n),
                      mem[1], mem[2], tags=["hollow", kd or "device", ev], ah=ah)
        if mode and _force(rt, kd, mode, secs, now):
            _set_mode(H, n, kd, ah, rt, cm, mode, now, think=False)
        if lkey and "%s" in lkey:
            lkey = (lkey.replace("%s", LINE_KIND.get(kd, kd or "frame")), lkey.replace("%s", "frame"))   # (as _event)
        thought = random.random() < 0.5 and _event_thought(H, n, kd, lkey, cm, now, _fmt(H, n, cm, ah))
        if lkey and not c["fog"] and _can_say(cm, now, EVENT_GAP):
            said = _say(H, n, _line(H, lkey, n, **_fmt(H, n, cm, ah)), now=now, cm=cm)
    if not thought:
        _think(H, n, "%s.%s" % (ev, key), now)                # (half the time these very words, half what they are to her here)
    try:
        from . import social as SOC
        hive = _hive(H, n, ah)
        dev = None
        try:
            dev = H.devices.get(ah.get("dev"))[1]
        except Exception:
            dev = None
        deck = None
        if dev is not None:
            from . import kindspec as KS
            deck = KS.deck_index(dev) + 1
        if ev == "phrase" and key in HELP_WORDS:
            SOC.learn(H, hive, n.id, "help", s=0.8, now=now, src="player")
        elif ev == "tap" and random.random() < TAP_STRIKE_P:
            SOC.learn(H, hive, n.id, "strike", deck=deck, s=0.7, sign=key, now=now, src="player")
    except Exception:
        errors.report("the Hollow: words from outside (social)", who=getattr(n, "id", None))
    return said


def _limp_will(kd, ah):
    """Unconscious she wills nothing: every flag of hers the device reads (kindspec.will) is 0 - and stays 0 in her
    record should she leave the world so."""
    for flag in WILL_OF.get(kd, ()):
        if ah.get(flag):
            ah[flag] = 0.0


# what is left of what reached her while she was out: the most human thing of it, once (_dim)
DIM = {"phrase": ("Somebody spoke to me while I was gone, and I could not come up far enough to answer", 0.1),
       "tap": ("Something knocked while I was gone, slow, the way a person knocks", 0.1),
       "done": ("The machine went on without me while I was gone, and all I kept of it is the noise", -0.2)}


def _out_cold(H, n, kd, ah, rt, cm, evs, now):
    """Unconscious: nothing reaches her whole; what the device did still happened (a memory of fainting, a gem she never
    saw), and the best of what was said or done meanwhile waits in her hold (ah["dim"]) for the moment she wakes."""
    rt["cm"] = "limp"
    rt["mode"] = "limp"
    ah["m"] = "limp"
    rt.pop("force", None)
    cm["uncon"] = True
    _limp_will(kd, ah)
    for ev in evs:
        word = ev[0] if isinstance(ev, tuple) else ev
        spec = KEVENTS.get((kd, word)) or EVENTS.get(word)
        mem = spec[4] if spec else None
        if ev in ("faint", "collapse"):
            if mem and _flag(ah, "ev:" + ev):
                _remember(n.mind, n.d, now, "hollow", _fill(mem[0], noun=_held_in(kd), town=_town_name(H, n) or "my town",
                                                            kin=_kin(H, n)[1] or "my mother"),
                          ah.get("by"), _where(n), mem[1], mem[2], tags=["hollow", kd or "device", ev], ah=ah)
        elif word in ("phrase", "tap"):
            if ah.get("dim") != "phrase":
                ah["dim"] = word
        elif mem and not ah.get("dim"):
            ah["dim"] = "done"
        if ev == "gem" and (kd, ev) not in KEVENTS:
            cm["gems"] = cm.get("gems", 0) + 1


def _dim(mind, d, now, where, kd, ah):
    """She has come round (or is let go before she has): one dim memory of what reached her while she was out."""
    got = DIM.get((ah or {}).pop("dim", None))
    if got:
        _remember(mind, d, now, "hollow", got[0], None, where, got[1], 0.35, tags=["hollow", kd or "device", "dim"], ah=ah)


# ====================================================================== once a second, in a device
def tick(H, n, hive, dev, kind, ah, rt, dtc, now, events):
    """About once a real second while held in a device in the world (devices.Devices._update_held): her feelings, who is
    about, what the device did (events from Kind.tick, and rt["ev"] from the body), the mode, her will against the
    device, a line now and then."""
    try:
        _tick(H, n, hive, dev, kind, ah, rt, dtc, now, events)
    except Exception:
        errors.report("the Hollow: a captive's feelings", who=getattr(n, "id", None))


def _tick(H, n, hive, dev, kind, ah, rt, dtc, now, events):
    kd = getattr(kind, "kind", None) or ah.get("kind")
    cm = _cm(n)
    evs = list(events or ())
    if rt.get("ev"):
        evs.extend(rt["ev"])
        rt["ev"] = []
    for k, ev in (("phrase_ev", "phrase"), ("tap_ev", "tap")):
        key = ah.pop(k, None)                                 # (the player's fixed words or a tap: heard now - G-11)
        if isinstance(key, str):
            evs.append((ev, key))
    dt = min(5.0, max(0.0, now - rt.get("tk", now - 1.0)))
    rt["tk"] = now
    if n.body.unconscious:
        _out_cold(H, n, kd, ah, rt, cm, evs, now)
        return
    cm["vhold"] = _voice_hold(n, kd, hive, dev, ah, now)
    if cm.get("uncon") or rt.get("cm") == "limp":
        cm["uncon"] = False                                   # come round: a fresh look at once
        rt["re"] = 0.0
        rt.pop("force", None)
        rt["cm"] = None
    if ah.get("dim"):                                         # (awake again, here or while she was out of the world)
        _dim(n.mind, n.d, now, _where(n), kd, ah)
    if hive is not None and not n.d.get("hollow_where"):
        n.d["hollow_where"] = hive.get("name")
    c = _context(H, n, hive, dev, kind, kd, ah, rt, cm, now)
    _feelings(H, n, kd, ah, rt, cm, c, now, dt)
    said = _people(H, n, kd, ah, rt, cm, c, now)
    for ev in evs:
        said = _event(H, n, kd, ah, rt, cm, c, ev, now) or said
    said = _ambient(H, n, hive, dev, kd, ah, rt, cm, c, now) or said
    _pick_mode(H, n, kd, ah, rt, cm, c, now)
    _will(kd, ah, rt, c)
    wk = None
    try:
        from . import social as SOC
        wk = SOC.held_tick(H, n, hive, dev, kd, ah, rt, cm, c, now)
    except Exception:
        errors.report("the Hollow: a captive's social life", who=getattr(n, "id", None))
    if not said:
        said = _flush(H, n, cm, now, fog=c["fog"])
    if not said and wk:
        said = whispered(H, n, wk, now, cm, ah)
    if not said:
        _mode_line(H, n, kd, ah, rt, cm, c, now)
    if now - cm.get("scar_t", -1e9) > 30.0:
        cm["scar_t"] = now
        _scar_note(n.d, hive, kd, now)
        _fold_memories(n.mind, n.d, now, ah)


def _ambient(H, n, hive, dev, kd, ah, rt, cm, c, now):
    """The factory as she hears it (economy_minds.md 7.5): the one ambient word due for her now (ambient.word) - its
    feelings and hope, its forced mode when her kind has it (the dark watched, not panicked at, by the brave), a first
    sight remembered once, its line when one is written for it.  True when she spoke."""
    try:
        from . import ambient as AMB
        got = AMB.word(H, n, hive, dev, kd, ah, cm, c, now)
    except Exception:
        errors.report("the Hollow: a captive hearing the factory", who=getattr(n, "id", None))
        return False
    if not got:
        return False
    name, row, extra = got
    win, mode, secs, feels, dh, lkey, mem = row
    m = n.mind
    w = n.d.get("hollow_where")
    knows = name == "strike" and _knows(H, n, hive, "strike")
    for f in feels:
        if name == "strike" and knows:
            continue                                          # (those who know it is theirs feel hope, not fear)
        m.feel(f[0], f[1] * (1.0 - c["quell"] * 0.5), None, f[2], w, now)
    hope = _hopev(cm) + dh + (0.1 if knows else 0.0)
    cm["hope"] = clamp(hope)
    if name == "scream":
        cm["scream_heard"] = round(now, 1)                    # (a crowned woman's crown may slip once: holds.py reads it)
    if name == "sight" and extra:
        _flag(ah, "sight:%s" % extra)
        lkey = lkey % extra
        if mem:
            _remember(m, n.d, now, "hollow", _fill(mem[0], noun=_noun(extra)), None, _where(n), mem[1], mem[2],
                      tags=["hollow", "sight", extra], ah=ah)
    if mode == "panic" and c["courage"] >= 0.6:
        mode = "watch"                                        # (the brave watch the dark)
    if mode and _force(rt, kd, mode, secs, now):
        _set_mode(H, n, kd, ah, rt, cm, mode, now, think=False)
    _think(H, n, lkey, now)
    if c["fog"] or not lkey:
        return False
    CL = _cl()
    if CL is None or lkey not in (getattr(CL, "LINES", None) or {}):
        return False
    if not _can_say(cm, now, EVENT_GAP):
        _queue(cm, lkey, now, now + 5.0, _fmt(H, n, cm, ah))
        return False
    return _say(H, n, _line(H, lkey, n, **_fmt(H, n, cm, ah)), now=now, cm=cm)


def _knows(H, n, hive, k, smin=0.3):
    try:
        from . import social as SOC
        return SOC.knows(H, n.id, k, smin, hive) > 0.0
    except Exception:
        return False


def _pick_mode(H, n, kd, ah, rt, cm, c, now):
    """Hold the mode, or choose afresh: when it is due, at a sharp change (fear leaping, one of them suddenly close,
    someone from outside), when an event's hold runs out; talking with the player while that lasts."""
    mgr = _mgr(H)
    sharp = bool(rt.pop("sharp", False)) or c["F"] - rt.get("F0", c["F"]) > 0.2
    rt["F0"] = c["F"]
    f = rt.get("force")
    if f:
        if now < f[1] and _forceable(kd, f[0]):
            if rt.get("cm") != f[0]:
                _set_mode(H, n, kd, ah, rt, cm, f[0], now)
            return
        rt.pop("force", None)
        rt["re"] = 0.0
    eng = mgr is not None and (getattr(mgr, "engaged", None) or {}).get(n.id, 0) > now
    if eng and not (c["fog"] or kd == "maw"):
        if not rt.get("engaged") or rt.get("cm") != "talk":
            rt["engaged"] = True                              # (the framework's own talk: known by this, never by its name)
            _set_mode(H, n, kd, ah, rt, cm, "talk", now, think=False)
            rt["re"] = now + 3.0
        return
    if rt.pop("engaged", None) and not eng:
        rt["re"] = 0.0
    cur = rt.get("cm")
    if cur in _modes(kd) and now < rt.get("re", 0.0) and not sharp:
        return
    due = cur in _modes(kd) and now >= rt.get("re", 0.0)
    best, _ = _choose(kd, c, rt, cm, now, due=due)
    if best != cur:
        rt["ext"] = 0
        rt["re"] = now + random.uniform(6.0, 20.0) * (1.0 + (0.3 * c["will"] if _resisting(kd, best) else 0.0))
    elif due:
        rt["ext"] = rt.get("ext", 0) + 1
        rt["re"] = now + random.uniform(6.0, 14.0)
    _set_mode(H, n, kd, ah, rt, cm, best, now)


def _will(kd, ah, rt, c):
    """What her will does against the device, for the device to read (0..1; economy_minds.md 7.4): the loom's hands
    slowed, the memory loom shielded, the chord broken, the voice held back - and each factory kind's flags (its row's
    will table: mode -> flag; the device reads them through kindspec.will, always to lower the hive's yield).  One
    formula for every kind (v1's); it eases off (x0.6 a tick) when she stops."""
    m = rt.get("cm")
    for k, modes in WILL_OF.get(kd, {}).items():
        if m in modes:
            v = clamp(0.25 + c["will"] * 0.4 + c["courage"] * 0.15 + c["stub"] * 0.2 - c["quell"] * 0.4 - c["tired"] * 0.3 - c["ex"] * 0.2)
        else:
            try:
                v = float(ah.get(k, 0.0) or 0.0) * 0.6
            except (TypeError, ValueError):
                v = 0.0
        ah[k] = round(clamp(v), 2) if v > 0.02 else 0.0


_VOICE = {"t": -1e9}                            # the last routine line said by anyone held, anywhere


def _mode_line(H, n, kd, ah, rt, cm, c, now):
    m = rt.get("cm")
    spec = KSPEC.get((kd, m)) or SPEC.get(m)
    if spec is None or not spec[4] or now < rt.get("next_line", 0.0):
        return False
    if m in EV_MODES.get(kd, ()):
        return False                                          # (an event's mode for its seconds: the event's line speaks)
    if c["fog"] and m != "muffled":
        rt["next_line"] = now + 3.0
        return False
    if not _can_say(cm, now, LINE_GAP_URGENT if _urgent(kd, m) else LINE_GAP):
        rt["next_line"] = now + 1.0
        return False
    if 0.0 <= now - _VOICE["t"] < VOICE_GAP and not _urgent(kd, m):
        rt["next_line"] = now + random.uniform(1.0, 3.0)
        return False
    lo, hi = spec[4]
    rt["next_line"] = now + random.uniform(lo, hi) * _far_factor(H, n)
    fmt = _fmt(H, n, cm, ah)
    key = _mode_key(kd, m)
    if m in ("despair", "weep") and random.random() < 0.35:
        key = (random.choice(("home_longing", "despair_general")), key)
    line = _line(H, key, n, silence=(m == "silence"), **fmt)
    if not line:
        return False
    _VOICE["t"] = now
    return _say(H, n, line, shout=spec[6], now=now, cm=cm)


# ====================================================================== every tick, in a device
def step(H, n, ah, rt, dt):
    """Each step of the Held action: the body's live signs for the browser (struggle, sag, eyes) and the gaze.  Nothing
    here moves the body: the device holds it."""
    try:
        _step(H, n, ah, rt, dt)
    except Exception:
        errors.report("the Hollow: a captive in her device", who=getattr(n, "id", None))


def _step(H, n, ah, rt, dt):
    m = rt.get("cm") or "endure"
    kd = ah.get("kind")
    spec = _spec(kd, m)
    n.anim = "walk" if (kd == "dynamo" or WALKS.get(kd)) and not _quiet(kd, m) else "idle"
    cm = getattr(n, "hollow_cm", None) or {}
    tired, sed = cm.get("tired", 0.0), cm.get("sed", 0.0)
    now = _now(H)
    ph = rt.get("ph")
    if ph is None:
        ph = rt["ph"] = random.uniform(0.0, math.tau)
    burst = 1.0
    if _resisting(kd, m) or m in ("claustro", "wake", "wake_panic", "terror", "stumble"):
        burst = 1.0 if math.sin(now * 1.7 + ph) > -0.2 else 0.3
    elif m == "panic" or (kd in MINDS and spec[0] == "panic"):
        burst = 0.75 + 0.25 * math.sin(now * 6.0 + ph)
    elif m == "cold":
        burst = 0.6 + 0.4 * math.sin(now * 9.0 + ph)          # shivering
    sgt = spec[1] * burst * (1.0 - 0.5 * tired)
    if kd == "berth":
        sgt *= 0.5                                            # slow motion inside the stasis field
    if now - rt.get("flinch_t", -1e9) < 0.4:
        sgt = max(sgt, 0.9)
    sg = float(rt.get("sg", 0.0) or 0.0)
    sg = _toward(sg, sgt, (6.0 if sgt > sg else 2.0) * dt)
    sat = min(1.0, spec[2] + tired * 0.4 + sed * 0.3)
    eyt = spec[3] * (1.0 - sed * 0.5) * (1.0 - tired * 0.3)
    if _urgent(kd, m):
        eyt = 1.0                                             # wide
    if kd == "memory":
        eyt = max(eyt, 0.9)                                   # the lens ring holds them open
    elif kd == "cradle":
        eyt = min(eyt, 0.5)                                   # half shut in the sweet air
    rt["sg"] = round(clamp(sg), 3)
    rt["sa"] = round(clamp(_toward(float(rt.get("sa", 0.0) or 0.0), sat, 0.5 * dt)), 3)
    rt["ey"] = round(clamp(_toward(float(rt.get("ey", 1.0) or 0.0), eyt, 3.0 * dt)), 3)
    if now - rt.get("look_t", -1e9) >= 0.5:
        rt["look_t"] = now
        _gaze(H, n, kd, rt, m, spec, now)


def _gaze(H, n, kd, rt, m, spec, now):
    """Where her eyes go: whoever she is talking to, someone from outside (for a while after they came), then her
    mode's gaze (SPEC: alien, human, dart, down, up, fellow, player)."""
    mgr = _mgr(H)
    try:
        pid = H.s.player.id
    except Exception:
        pid = None
    if mgr is not None and (getattr(mgr, "engaged", None) or {}).get(n.id, 0) > now and pid:
        n.look = ("ent", pid)
        return
    pol = spec[5]
    al, hu = rt.get("al"), rt.get("hu")
    if hu and pol is not None and not _quiet(kd, m) and now - rt.get("hope_t", -1e9) < 30.0:
        n.look = ("ent", hu[0])                               # someone from outside: her eyes go to them
        return
    if pol is None:
        n.look = None
        return
    fx, fz = -math.sin(n.yaw), -math.cos(n.yaw)
    if pol == "alien":
        n.look = ("ent", al[0]) if al and al[1] < 14.0 else None
    elif pol == "human":
        n.look = ("ent", hu[0]) if hu else ("yaw", n.yaw + math.sin(now * 0.9 + rt.get("ph", 0.0)) * 1.0)
    elif pol == "dart":
        if now >= rt.get("dart_t", -1e9):
            rt["dart_t"] = now + random.uniform(0.5, 1.2)
            near = [x for x in (al, hu) if x]
            n.look = ("ent", random.choice(near)[0]) if near and random.random() < 0.5 else ("yaw", n.yaw + random.uniform(-1.2, 1.2))
    elif pol == "down":
        n.look = ("pos", (n.pos[0] + fx * 0.7, n.pos[1] + 0.1, n.pos[2] + fz * 0.7))
    elif pol == "up":
        n.look = ("pos", (n.pos[0] + fx * 0.4, n.pos[1] + 3.0, n.pos[2] + fz * 0.4))
    elif pol == "fellow":
        n.look = ("ent", rt["fe"]) if rt.get("fe") else None
    elif pol == "player" and pid:
        n.look = ("ent", pid)
    else:
        n.look = None


# ====================================================================== the face
NO_FACE = ("smitten", "blushing", "dreamy", "playful")     # never on a captive's face


def face(H, n, ah, rt):
    """After n.expression = n.mind.expression(): the face the mode shows (frightened, weeping, furious, blank in the haze,
    eyes half shut in the cradle)."""
    try:
        _face(n, ah, rt)
    except Exception:
        errors.report("the Hollow: a captive's face", who=getattr(n, "id", None))


def _face(n, ah, rt):
    if n.body.unconscious:
        if ah:
            _limp_will(ah.get("kind"), ah)                    # (at once: before her device's next second reads it)
        return                                                # (the browser closes the eyes)
    m = (rt or {}).get("cm")
    kd = (ah or {}).get("kind")
    if kd in MINDS and m:
        h = _hm(kd, m)                                        # (a factory kind's own mode: its documented hold.m's face)
        m = {"defiant": "struggle", "sag": "slump", "engaged": "talk"}.get(h, h)
    e = n.mind.emotions
    F, Ag = e.get("fear", 0.0), e.get("anger", 0.0)
    pain = float(getattr(n.body, "pain", 0.0) or 0.0)
    x = None
    if m in QUIET or m is None:
        x = None
    elif m in URGENT:
        x = ("scared", round(max(0.7, F), 2))
    elif m in ("despair", "weep"):
        x = ("crying", 1.0)
    elif m in ("struggle", "resist", "break", "rage", "silence", "shield", "stumble"):
        x = ("angry", round(max(0.5, Ag), 2)) if Ag >= F * 0.8 else (("pain" if pain > 0.4 else "scared"), round(max(0.5, F, pain), 2))
    elif m == "relive":
        x = ("sad", 0.75)
    elif m in ("plead", "call", "muffled"):
        x = ("worried", round(max(0.55, F), 2))
    elif m in ("dizzy", "breathless", "cold", "slump"):
        x = ("pain", 0.5) if pain > 0.3 or m == "cold" else ("uneasy", 0.6)
    elif m in ("drift", "numb", "calm"):
        x = ("bored", 0.45)                                   # blank in the haze
    elif m in ("work", "walk", "hum", "speak"):
        x = ("sad", 0.5) if e.get("sadness", 0.0) > F else ("worried", 0.5)
    elif m in ("watch", "watch_gems", "count", "listen"):
        x = ("uneasy", 0.5)
    elif m == "endure":
        x = ("pain", 0.45) if pain > 0.3 else ("worried", 0.45)
    elif m == "haze":
        x = ("sleepy", 0.5)
    if kd == "cradle" and m in ("drift", "calm", "doze", "haze"):
        x = ("sleepy", 0.7)                                   # eyes half shut
    if x is not None:
        n.expression = x
    if n.expression and n.expression[0] in NO_FACE:
        n.expression = ("worried", 0.4)


# ====================================================================== going in, moving, coming back
def on_enter(H, n, hive, dev, kind, by, how):
    """Just put into a device (devices.Devices._put, after the strip and the kind's own set-up): fear and what she makes
    of the thing, a memory, the belief that she is held, the first words (a moment later if she was only just moved or
    stripped), the first mode at once."""
    try:
        _on_enter(H, n, hive, dev, kind, by, how)
    except Exception:
        errors.report("the Hollow: a captive put in", who=getattr(n, "id", None))


def _on_enter(H, n, hive, dev, kind, by, how):
    now = _now(H)
    kd = getattr(kind, "kind", None) or (n.d.get("ahold") or {}).get("kind")
    ah = n.d.get("ahold") or {}
    rt = _rt(H, n, now)
    cm = _cm(n)
    m = n.mind
    courage = n.stats.get("courage", 0.5)
    noun, held = getattr(kind, "noun", None) or _noun(kd), _held_in(kd, kind)
    hid = (hive or {}).get("id")
    if hive is not None:
        n.d["hollow_where"] = hive.get("name")
    w = n.d.get("hollow_where")
    m.feel("fear", 0.45 + 0.35 * (1.0 - courage), by, "they put me in %s" % held, w, now)
    m.feel("anxiety", 0.35, None, "what is it going to do to me?", w, now)
    m.feel("disgust", 0.2, None, "%s - it's grown, not built" % noun, w, now)
    if n.tags.get("proud", 0.0) + n.tags.get("aggressive", 0.0) > 0.5:
        m.feel("anger", 0.35, by, "they put me in %s" % held, w, now)
    if by:
        m.adjust(by, like=-0.25, trust=-0.3, fear=0.2)
    if hid:
        m.adjust("hive:" + hid, like=-0.2, fear=0.15)
    sc = n.d.get("hollow_scar") or {}
    again = kd in (sc.get("kinds") or ())
    _remember(m, n.d, now, "hollow", "They put me in %s%s%s" % (held, (" in " + w) if w else "", " again" if again else ""), by, _where(n),
              -0.85 if not again else -0.7, 0.9 if not again else 0.6, tags=["hollow", "captive", kd or "device"], ah=ah)
    cap = SIT.record(n)
    cap["b"] = max(float(cap.get("b", 0.0) or 0.0), 0.9)
    cap["kind"] = "captive"
    cap["by"] = by or (("hive:" + hid) if hid else cap.get("by"))
    cap["realised"] = True                                   # (no dawning of it later: she knows)
    cap["since"] = cap.get("since") or round(now, 1)
    cap["in_since"] = None
    try:
        SIT.mark(n)
    except Exception:
        pass
    _scar_note(n.d, hive, kd, now)
    try:
        from . import social as SOC
        SOC.on_enter(H, n, hive, dev)                         # (her ties: kin, friends and townswomen held here)
    except Exception:
        errors.report("the Hollow: a captive's ties", who=getattr(n, "id", None))
    # the first words: at once, or a moment later if she was only just moved or stripped (she is still taking it in)
    fmt = _fmt(H, n, cm, {"by": by, "kind": kd})
    if kd != "maw":
        recent = now - cm.get("xfer_t", -1e9) < 6.0 or now - cm.get("line_t", -1e9) < EVENT_GAP
        key = _mode_key(kd, "enter")
        if recent or not _say(H, n, _line(H, key, n, **fmt), shout=("help" if m.emotions.get("fear", 0.0) > 0.7 else None), now=now, cm=cm):
            _queue(cm, key, now + random.uniform(3.0, 5.0), now + 15.0, fmt)
    _think(H, n, _mode_key(kd, "enter") if kd != "maw" else "maw_search", now, **fmt)
    if hive is not None and _flag(ah, "hive") and not n.d.get("hollow_seen_hive"):
        n.d["hollow_seen_hive"] = hid
        _think(H, n, "hive", now)
    # the first mode, at once (the browser shows "enter" for no longer than it must)
    rt.pop("force", None)
    rt["cm"] = None
    rt["re"] = 0.0
    try:
        c = _context(H, n, hive, dev, kind, kd, ah, rt, cm, now)
        _pick_mode(H, n, kd, ah, rt, cm, c, now)
    except Exception:
        errors.report("the Hollow: a captive's first mode", who=n.id)
        _set_mode(H, n, kd, ah, rt, cm, _modes(kd)[0], now, think=False)
    rt["next_line"] = max(rt.get("next_line", now), now + random.uniform(5.0, 9.0))


def on_transfer(H, n, old_ah, dev, by):
    """Moved from one device to another (a Keeper's rotation): dread, a line about where now, a memory of it.  The new
    device's on_enter follows at once (its first words a moment later)."""
    try:
        now = _now(H)
        cm = _cm(n)
        m = n.mind
        old = (old_ah or {}).get("kind")
        if isinstance(old_ah, dict) and old_ah.get("dim"):
            _dim(m, n.d, now, _where(n), old, old_ah)
        new = (dev or {}).get("kind")
        w = n.d.get("hollow_where")
        m.feel("fear", 0.25, by, "they're taking me somewhere else", w, now)
        m.feel("anxiety", 0.3, None, "where now?", w, now)
        if old != new:
            _remember(m, n.d, now, "hollow", "They took me out of %s and put me in %s" % (_held_in(old), _held_in(new)), by, _where(n), -0.6, 0.55,
                      tags=["hollow", "transfer", new or "device"], ah=old_ah)
        fmt = _fmt(H, n, cm, {"by": by, "kind": new})
        if _can_say(cm, now, EVENT_GAP):
            _say(H, n, _line(H, "transfer", n, **fmt), now=now, cm=cm)
        cm["xfer_t"] = now
    except Exception:
        errors.report("the Hollow: a captive moved", who=getattr(n, "id", None))


def on_return(H, n, hive, dev, kind, ah, away):
    """Back in the world after `away` clock seconds in the background (more than half a game hour): the time lost -
    the stasis pod's stolen hours, or the long grind nobody saw - in a memory and in her mood."""
    try:
        now = _now(H)
        cm = _cm(n)
        m = n.mind
        kd = getattr(kind, "kind", None) or (ah or {}).get("kind")
        held = _held_in(kd, kind)
        stasis = bool(getattr(kind, "stasis", False))
        cm["hope"] = clamp(_hopev(cm) - min(0.3, away / GAME_DAY * 0.15))
        if stasis:
            m.feel("surprise", 0.3, None, "time went by without me", None, now)
            txt = "Time went by without me in %s - %s gone, and I never felt it pass" % (held, _span(away))
        else:
            m.approach("sadness", min(0.6, 0.2 + away / GAME_DAY * 0.2), 0.5, None, "so long, and nobody came", None, now)
            m.approach("loneliness", min(0.5, away / 1200.0 * 0.3), 0.5, None, "nobody came for so long", None, now)
            txt = "%s in %s, and nobody came" % (_span(away)[:1].upper() + _span(away)[1:], held)
        if away > GAME_HOUR * 2:
            _remember(m, n.d, now, "hollow", txt, (ah or {}).get("by"), _where(n), -0.6, 0.6, tags=["hollow", "time", kd or "device"], ah=ah)
        _fold_memories(m, n.d, now, ah)
        try:
            from . import ambient as AMB
            AMB.on_return(H, n, hive, dev, away, now)         # (a heart that stopped while she was away: a memory)
        except Exception:
            errors.report("the Hollow: a captive back in the world (what she slept through)", who=getattr(n, "id", None))
        _think(H, n, "despair" if _hopev(cm) < 0.35 else "hive", now)
        rt = getattr(n, "ahold_rt", None)
        if rt is not None:
            rt["re"] = 0.0
    except Exception:
        errors.report("the Hollow: a captive back in the world", who=getattr(n, "id", None))


def _span(secs):
    h = secs / GAME_HOUR
    if h < 2:
        return "an hour"
    if h < 20:
        return "hours"
    if h < 40:
        return "a day"
    return "days"


def on_stripped(H, n, by, k, money):
    """Everything she carried taken (manager.strip: at the grab, at a device): it dawns on her a little later - every
    pocket and her purse empty."""
    try:
        if not k and not money:
            return
        now = _now(H)
        cm = _cm(n)
        m = n.mind
        m.feel("fear", 0.15, by, "everything I carried, gone", None, now)
        m.feel("sadness", 0.2, None, "everything I carried, gone", None, now)
        if n.tags.get("proud", 0.0) + n.tags.get("aggressive", 0.0) > 0.5:
            m.feel("anger", 0.2, by, "they took everything I had", None, now)
        last = n.d.get("hollow_stripped")
        if not isinstance(last, (int, float)) or now - last > GAME_DAY:
            n.d["hollow_stripped"] = round(now, 1)
            _remember(m, n.d, now, "hollow", "They took everything I carried%s - every pocket emptied in a moment"
                      % (" and my purse" if money else ""), by, _where(n), -0.6, 0.6, tags=["hollow", "stripped"])
        _queue(cm, "items_gone", now + random.uniform(6.0, 14.0), now + 60.0, _fmt(H, n, cm))
        _think(H, n, "items_gone", now)
    except Exception:
        errors.report("the Hollow: a captive stripped", who=getattr(n, "id", None))


def on_touch(H, n, ev, ah, rt):
    """A touch while held (after NPCManager._feel; its own reactions cannot pull her out): one of the Hollow - fear and
    revulsion, a flinch; anyone else - surprise, and if they are human, hope.  Never anything else."""
    try:
        _on_touch(H, n, ev, ah, rt)
    except Exception:
        errors.report("the Hollow: a captive touched", who=getattr(n, "id", None))


def _flinch(kd, afraid):
    """The mode one of their hands throws her into: panic for the frightened, a struggle for the brave.  A kind with modes
    of its own is asked what they are, not what they are called: their class (the row's), then their struggle (sg)."""
    modes = _modes(kd)
    mode = "panic" if afraid else "struggle"
    if mode in modes:
        return mode
    if kd not in MINDS:
        return next((x for x in ("struggle", "resist", "claustro", "terror", "break") if x in modes), None)
    for cls in (("urgent", "resisting") if afraid else ("resisting", "urgent")):
        got = [x for x in modes if _cls(kd, x) == cls]
        if got:
            return max(got, key=lambda x: _spec(kd, x)[1])
    best = max(modes, key=lambda x: _spec(kd, x)[1])
    return best if _spec(kd, best)[1] >= FLINCH_SG else None


def _on_touch(H, n, ev, ah, rt):
    if n.body.unconscious or not isinstance(ev, dict):
        return
    src = ev.get("source")
    if not src:
        return
    now = _now(H)
    cm = _cm(n)
    m = n.mind
    e = m.emotions
    rt = rt if rt is not None else _rt(H, n, now)
    w = n.d.get("hollow_where")
    pain = ev.get("kind") in ("pain", "impact", "hit")
    kd = (ah or {}).get("kind")
    r = m.rel.get(src) or {}
    if (n.debug.get("last_touch") or {}).get("reaction") == "welcome" and not (r.get("kin") or r.get("romance", 0.0) > 0.4):
        # (the ordinary appraisal took a stranger's hand for a kindness; held here, it is not that)
        for k_, x in (("affection", 0.25), ("joy", 0.1)):
            if k_ in e:
                e[k_] = max(0.0, e[k_] - x)
    rt["flinch_t"] = now
    if _is_alien(H, src):
        m.feel("fear", 0.25 + (0.2 if pain else 0.0), src, "one of them touched me", w, now)
        m.feel("disgust", 0.35, src, "its cold hand on me", w, now)
        m.adjust(src, fear=0.05, like=-0.05)
        F = e.get("fear", 0.0)
        mode = _flinch(kd, F > n.stats.get("courage", 0.5))
        if mode and _force(rt, kd, mode, 4.0, now):
            rt["re"] = 0.0
        if _can_say(cm, now, 5.0) and random.random() < 0.5 and not (kd == "berth"):
            _say(H, n, _line(H, "alien_near", n, cat="afraid", **_fmt(H, n, cm, ah)), now=now, cm=cm)
        return
    mgr = _mgr(H)
    pid = getattr(getattr(getattr(H, "s", None), "player", None), "id", None)
    human = src == pid or src in (getattr(mgr, "active", None) or {})
    m.feel("surprise", 0.35, src, "a hand - a human hand" if human else "something touched me", w, now)
    if not human:
        return                                                # (an animal, a thing: a start, nothing more)
    if pain:
        m.feel("fear", 0.2, src, "why are they hurting me?", w, now)
        m.adjust(src, like=-0.15, trust=-0.15)
        return
    m.feel("hope", 0.3, src, "someone is here - someone human", w, now)
    cm["hope"] = min(1.0, _hopev(cm) + 0.15)
    rt["hope_t"] = now
    rt["re"] = 0.0


# ====================================================================== let go
def on_release(H, n, ah, why, by):
    """Let go (devices.Devices._release: the hold is gone, she is set down beside the device, Brain.switch passes again).
    why: freed (the player), rescued (someone else), power (the hive's power failed: she finds herself loose), gone (the
    device broke), escape, admin, capture.  Relief and how she takes it, her words, memories, the lasting harm - and
    what she does now, started through br.switch."""
    try:
        _on_release(H, n, ah, why, by)
    except Exception:
        errors.report("the Hollow: a captive let go", who=getattr(n, "id", None))


def _on_release(H, n, ah, why, by):
    if why in ("death", "transfer"):
        return
    ah = ah or {}
    now = _now(H)
    cm = _cm(n)
    m = n.mind
    e = m.emotions
    kd = ah.get("kind")
    noun = _held_in(kd)
    hive = _hive(H, n, ah)
    captor = ah.get("by")
    held = max(0.0, now - float(ah.get("t", now) or now))
    _scar_note(n.d, hive, kd, now)
    cap = SIT.record(n)
    cap["frantic"] = 0.0
    cap["tries"] = 0
    cap["realised"] = True
    if why == "capture":
        cap["b"] = min(float(cap.get("b", 0.0) or 0.0), 0.3)
        return                                                # (drawn into a capsule: nothing more happens here)
    try:
        from . import social as SOC
        SOC.on_release(H, hive, n.id, why, now)               # (out of her device: a plan of hers may find its window)
    except Exception:
        errors.report("the Hollow: a captive let go (her plans)", who=getattr(n, "id", None))
    cap["b"] = clamp(float(cap.get("b", 0.0) or 0.0), 0.45, 0.6)   # out of the machine - not out of their hive
    w = n.d.get("hollow_where")
    pid = getattr(getattr(H.s, "player", None), "id", None)
    rescuer = by if why in ("freed", "rescued") and by and not _is_alien(H, by) else None
    rname = _name(H, rescuer) if rescuer else None
    t, s = n.tags, n.stats
    courage = s.get("courage", 0.5)
    if rescuer:
        m.feel("joy", 0.45, rescuer, "%s got me out of %s" % (rname or "someone", noun), w, now)
        m.feel("gratitude", 0.6, rescuer, "%s got me out of %s" % (rname or "someone", noun), w, now)
        m.feel("hope", 0.5, rescuer, "I'm out - I might get home", w, now)
        m.adjust(rescuer, like=0.4, trust=0.35, familiarity=0.1)
        cm["hope"] = min(1.0, _hopev(cm) + 0.3)
        for k, f in (("fear", 0.75), ("anxiety", 0.75), ("discomfort", 0.5)):
            if k in e:
                e[k] *= f
    elif why == "power":
        m.feel("surprise", 0.6, None, "the machine let go of me", w, now)
        m.feel("fear", 0.3, None, "the light went out and it let me go", w, now)
        m.feel("hope", 0.25, None, "it let go - now, while it's dark", w, now)
    elif why in ("gone", "escape"):
        m.feel("surprise", 0.5, None, "the thing holding me broke", w, now)
        m.feel("hope", 0.2, None, "I'm loose", w, now)
    else:
        m.feel("surprise", 0.3, None, "it let me go", w, now)
    F, Ag = e.get("fear", 0.0), e.get("anger", 0.0)
    S = max(e.get("sadness", 0.0), e.get("grief", 0.0))
    sev = scar_level(n.d, now)
    b = n.body
    weak = clamp((1.0 - float(getattr(b, "energy", 1.0))) * 0.6 + _loss(b) * 1.5 + (1.0 - float(getattr(b, "consciousness", 1.0))) * 0.8)
    al, hu, fel = _scan(H, n)
    sc = {"flee": F * 1.1 + t.get("anxious", 0.0) * 0.5 + (1.0 - courage) * 0.4 + (0.3 if al and al[1] < 14.0 else 0.0),
          "relief": 0.35 + t.get("kind", 0.0) * 0.4 + t.get("cheerful", 0.0) * 0.3 + (0.3 if rescuer else 0.0),
          "rage": Ag * 1.1 + t.get("aggressive", 0.0) * 0.6 + t.get("proud", 0.0) * 0.4 + courage * 0.3 - 0.35,
          "shaken": sev * 0.7 + S * 0.6 + t.get("anxious", 0.0) * 0.3 - s.get("willpower", 0.5) * 0.3 + weak * 0.5}
    for k in sc:
        sc[k] += random.uniform(0.0, 0.2)
    how = max(sc, key=sc.get)
    n.d["hollow_off"] = {"t": round(now, 1), "how": how, "why": why, "kind": kd, "held": round(held, 1), "by": captor}
    fmt = _fmt(H, n, cm, ah)
    if rescuer:
        line = _line(H, "rescued_thanks", n, name=rname, **fmt)
    else:
        line = _line(H, "freed_" + how, n, **fmt)
    _say(H, n, line, now=now, cm=cm)
    _fold_memories(m, n.d, now, ah)
    _dim(m, n.d, now, _where(n), kd, ah)                      # (let go before she came round: what reached her under it)
    _remember(m, n.d, now, "hollow", "The Hollow held me in %s%s %s" % (noun, (" in " + w) if w else "", _held_words(held)), captor, _where(n),
              -0.85, 0.9, tags=["hollow", "captive", kd or "device"], ah=ah)
    if rescuer:
        m.remember(now, "escape", "%s got me out of %s" % (rname or "Someone", noun), rescuer, _where(n), 0.6, 0.85, tags=["hollow", "escape"])
        ro = (getattr(_mgr(H), "active", None) or {}).get(rescuer)
        if ro is not None and ro.alive and rescuer != pid:
            ro.mind.remember(now, "rescue", "I freed %s from one of the Hollow's machines" % n.d.get("first", n.name), n.id, _where(ro),
                             0.6, 0.8, tags=["rescue", "hollow"])
            ro.mind.feel("pride", 0.4, n.id, "I got %s out of that thing" % n.d.get("first", n.name), None, now)
            ro.mind.adjust(n.id, like=0.1)
    _think(H, n, "hope" if rescuer or why == "power" else "hive", now)
    _after_release(H, n, why, how, rescuer, al, weak, now)


def _loss(b):
    bm = max(1.0, float(getattr(b, "blood_max", 4200.0) or 4200.0))
    return clamp(1.0 - float(getattr(b, "blood", bm)) / bm)


def _after_release(H, n, why, how, rescuer, al, weak, now):
    """What she does now: dazed, or away from one of them, or for the gate (she cannot know it is sealed), or overcome.
    Each is offered to the gate first (a crown still on her head leaves her to the crown)."""
    mgr = _mgr(H)
    br = (getattr(mgr, "brains", None) or {}).get(n.id)
    if br is None:
        return
    from . import hooks as HK
    acts = []
    pl = None
    if why not in ("admin",) and weak <= 0.55:
        try:
            from . import social as SOC
            pl = SOC.plan_for(H, _hive(H, n), n.id, now)
        except Exception:
            pl = None
    if pl is not None:
        goal, lead, pid = pl                                  # (the moment they waited for: the way they planned)
        if lead:
            acts.append(HollowStayWith(target=lead, until=STAY_S, plan=pid))
        acts.append(HollowEscape(mode="plan", goal=goal, plan=pid))
    if why in ("gone", "admin") or weak > 0.55:
        acts.append(A.Disoriented(dur=random.uniform(4.0, 8.0)))
    elif how == "flee" or why in ("power", "escape"):
        if al and al[1] < 14.0:
            acts.append(HollowFlee(threat=al[0]))
        acts.append(HollowEscape(mode="away"))
    elif how == "rage":
        n.last_emote_t = -1e9
        acts.append(A.Emote(kind="rage", line=None))
        acts.append(HollowEscape(mode="away"))
    elif how == "shaken":
        n.last_emote_t = -1e9
        acts.append(A.Emote(kind="despair", line=None))
    elif random.random() < 0.65:
        acts.append(HollowEscape(mode="away"))                # relief - and then out, toward the gate and home
    acts.append(A.Disoriented(dur=random.uniform(3.0, 5.0)))
    for act in acts:
        if not HK.switch_ok(n, act):
            continue
        try:
            if br.switch(act, mgr):
                return
        except Exception:
            errors.report("the Hollow: a captive's first steps free", who=n.id)


def on_release_record(H, rec, ah, why, by):
    """Someone out of the world let out of her device (the device is gone, the power failed far away): a memory in her
    record, the lasting harm, the belief she is still in their hive; the rest happens when she comes into the world."""
    try:
        _on_release_record(H, rec, ah, why, by)
    except Exception:
        errors.report("the Hollow: a captive let go (background)", who=(rec or {}).get("id"))


def _on_release_record(H, rec, ah, why, by):
    if why in ("death", "transfer", "capture") or not isinstance(rec, dict):
        return
    from ..life.mind import Mind
    ah = ah or {}
    now = _now(H)
    kd = ah.get("kind")
    noun = _held_in(kd)
    hid = ah.get("hive") or (rec.get("taken") or {}).get("hive")
    hive = H.hives.get(hid) if hid and getattr(H, "hives", None) is not None else None
    held = max(0.0, now - float(ah.get("t", now) or now))
    mj = rec.get("mind") if isinstance(rec.get("mind"), dict) else {}
    mind = Mind.from_json(mj)
    w = (hive or {}).get("name")
    where = [round(v) for v in (rec.get("pos") or [0, 0, 0])]
    rescuer = by if why in ("freed", "rescued") and by and not _is_alien(H, by) else None
    _fold_memories(mind, rec, now, ah)
    _dim(mind, rec, now, where, kd, ah)
    _remember(mind, rec, now, "hollow", "The Hollow held me in %s%s %s" % (noun, (" in " + w) if w else "", _held_words(held)), ah.get("by"),
              where, -0.85, 0.9, tags=["hollow", "captive", kd or "device"], ah=ah)
    if rescuer:
        mind.remember(now, "escape", "%s got me out of %s" % (_name(H, rescuer) or "Someone", noun), rescuer, where, 0.6, 0.85,
                      tags=["hollow", "escape"])
        mind.adjust(rescuer, like=0.35, trust=0.3)
    elif why == "power":
        _remember(mind, rec, now, "hollow", "The light went out and %s let go of me" % noun, None, where, -0.3, 0.7,
                  tags=["hollow", "power"], ah=ah)
    out = mind.to_json()
    mj.update(out)
    rec["mind"] = mj
    _scar_note(rec, hive, kd, now)
    cap = rec.get("captive") if isinstance(rec.get("captive"), dict) else {}
    cap.update({"b": 0.55, "kind": "captive", "realised": True, "frantic": 0.0, "tries": 0,
                "by": cap.get("by") or ah.get("by") or (("hive:" + hid) if hid else None)})
    cap.setdefault("since", round(now, 1))
    rec["captive"] = cap
    rec["hollow_off"] = {"t": round(now, 1), "how": "far", "why": why, "kind": kd, "held": round(held, 1), "by": ah.get("by")}
    try:
        from . import social as SOC
        SOC.on_release(H, hive, rec.get("id"), why, now)      # (as in the world: a plan of hers may find its window)
    except Exception:
        errors.report("the Hollow: a captive let go (her plans, background)", who=rec.get("id"))


# ====================================================================== the lasting harm
def _glyph(d, now):
    """A hive glyph still glowing on her hand (dev_cradle.mark_glows: it fades within three game days of her release)."""
    try:
        from .dev_cradle import mark_glows
        return mark_glows(d, now)
    except Exception:
        return False


def _gaps_now(med, now):
    """The names the Memory Loom took that she still cannot recall (dev_memory.gaps_now: bounded, they come back)."""
    try:
        from .dev_memory import gaps_now
        return gaps_now(med, now)
    except Exception:
        return []


def scar_level(n_or_d, now):
    """How strongly the hive still holds her (0..1): the harm as it was, fading by half every five game days."""
    d = n_or_d if isinstance(n_or_d, dict) else getattr(n_or_d, "d", None) or {}
    sc = d.get("hollow_scar") if "hollow_scar" in d or "sev" not in d else d
    if not isinstance(sc, dict):
        return 0.0
    try:
        sev = float(sc.get("sev", 0.0) or 0.0)
        t = float(sc.get("t", now) or now)
    except (TypeError, ValueError):
        return 0.0
    return clamp(sev * 0.5 ** (max(0.0, now - t) / SCAR_HALF))


def _distressing(k):
    """Does a kind count toward the lasting harm (audit D8)?  Its KindSpec row's distressing flag - never the Lavage,
    the Drover, the Orchard, the Somnarium or the Consoler, nor the hive's own furniture; a kind with no row counts."""
    try:
        from . import kindspec as KS
        row = KS.SPECS.get(k)
    except Exception:
        row = None
    return True if row is None else bool(row.get("distressing"))


def _scar_note(d, hive, kd, now):
    """While she is held (and as she leaves): the harm the hive does her - from the time held, the distressing devices
    she was held in (audit D8: a pass through the Lavage or a night in the Somnarium is no procedure on her) and the
    worst of her fear.  Kept fresh while held, it fades by half every SCAR_HALF (five game days) once she is out."""
    if not isinstance(d, dict):
        return
    sc = d.get("hollow_scar")
    if not isinstance(sc, dict):
        sc = d["hollow_scar"] = {"sev": 0.0, "t": round(now, 1), "hive": None, "kinds": [], "pk": 0.0}
    kinds = sc.get("kinds")
    if not isinstance(kinds, list):
        kinds = sc["kinds"] = []
    if kd and kd not in kinds:
        kinds.append(kd)
        if len(kinds) > 12:
            del kinds[0]
    tk = d.get("taken") or {}
    try:
        t0 = float(tk["t"]) if tk.get("t") is not None else float(sc.get("since", now))
    except (TypeError, ValueError):
        t0 = now
    sc["since"] = round(min(t0, now), 1)
    held = max(0.0, now - sc["since"])
    pk = clamp(float(sc.get("pk", 0.0) or 0.0))
    target = clamp(0.2 + min(0.35, held / (GAME_DAY * 4.0) * 0.35) + 0.06 * sum(1 for k in kinds if _distressing(k)) + pk * 0.25)
    sc["sev"] = round(max(scar_level(sc, now), target), 3)
    sc["t"] = round(now, 1)
    if hive is not None:
        sc["hive"] = hive.get("id")


def flashback(H, n, trigger, src=None):
    """Something brings it back to a woman the hive once held (the town watch calls this: one of them in sight again, a
    Mask's face, the green light, the chord, lights in the sky, the hive itself; src: whatever it was, if it has an id).
    Not every time - more often the deeper the harm: fear, a memory, a line, and away from one of them.  True when it
    happened."""
    try:
        return _flashback(H, n, trigger, src)
    except Exception:
        errors.report("the Hollow: a flashback", who=getattr(n, "id", None))
        return False


def _flashback(H, n, trigger, src):
    if not n.alive or n.body.unconscious or is_hollow(n) or n.d.get("ahold"):
        return False
    sc = n.d.get("hollow_scar")
    if not isinstance(sc, dict):
        return False
    now = _now(H)
    lvl = scar_level(sc, now)
    if lvl < 0.08 or now - float(sc.get("fb", -1e9) or -1e9) < FLASH_GAP:
        return False
    trig = trigger if trigger in FLASH else "_"
    wt = FLASH_W.get(trigger, 0.6)
    if random.random() > clamp(lvl * 1.5 * wt + 0.15):
        return False
    sc["fb"] = round(now, 1)
    sc["n"] = int(sc.get("n", 0) or 0) + 1
    m = n.mind
    cm = _cm(n)
    why = FLASH_MEM.get(trig, FLASH_MEM["_"])
    m.feel("fear", 0.3 + lvl * 0.5 * wt, src, why, None, now)
    m.feel("anxiety", 0.25 + lvl * 0.3, None, why, None, now)
    if now - float(sc.get("fb_m", -1e9) or -1e9) > GAME_DAY:
        sc["fb_m"] = round(now, 1)
        m.remember(now, "hollow", why, src, _where(n), -0.6, clamp(0.5 + lvl * 0.3), tags=["hollow", "flashback", str(trigger)])
    try:
        on = R.mature(_mgr(H))
    except Exception:
        on = False
    line = R.choose(random, random.choice(FLASH[trig]), on)
    _say(H, n, line, shout=("scream" if lvl > 0.6 and trigger in ("alien", "ship") else None), now=now, cm=cm)
    n.mind.think(now, random.choice(("I'm out. I got out. I got out.", "Not again. Never again.", "Breathe. It's over. It's over.")))
    if src and trigger in ("alien", "mask") and lvl > 0.35:
        br = (getattr(_mgr(H), "brains", None) or {}).get(n.id)
        if br is not None:
            from . import hooks as HK
            act = A.Flee(threat=src)
            if HK.switch_ok(n, act):
                try:
                    br.switch(act, _mgr(H))
                except Exception:
                    pass
    return True


# ====================================================================== words for the panel
def _words_as(words, who):
    """The panel's words about her, as she would say them ("my") or as she is told them ("your")."""
    return re.sub(r"\bher\b", who, words)


def mode_words(n, mode):
    """Plain words for the device panel (devices.panel_spec hands the snapshot's mode; the mind's own is finer)."""
    try:
        rt = getattr(n, "ahold_rt", None) or {}
        ah = (getattr(n, "d", None) or {}).get("ahold") or {}
        kd = ah.get("kind")
        m = rt.get("cm") if rt.get("cm") and rt.get("mode") == mode else mode
        return WORDS.get((kd, m)) or PLAIN_WORDS.get(m) or PLAIN_WORDS.get(mode) or str(mode)
    except Exception:
        return str(mode)


# ====================================================================== the language model's view of her
P_DEVICE = {
    "berth": ("You lie in a stasis pod of the Hollow's Transport Rack: a coffin of ribbed resin under a smoky green glass lid, soft"
              " resin bands at your wrists and ankles, a ribbed mask over your nose and mouth that breathes for you. Amber mist drifts"
              " over the glass and time barely moves for your body. Through the mask you can only make muffled sounds."),
    "frame": ("You stand clamped upright in a Harvest Frame, black chitin ribs opened round you like a ribcage, cuffs at your wrists"
              " and ankles. Two barbed lines sit in the veins of your inner forearms: they draw your blood up into the Lumen Gland"
              " above you, where the plasma is separated and slowly sets into a gem, and the rest flows back into you."),
    "cocoon": ("You stand held before a Lithic Cocoon, an upright back-shell of ribbed amber resin rooted to the floor behind you,"
               " its spine of bone arching up behind your head to a crown of chitin spurs. Cold bands of its resin hold you still, low"
               " round your hips, round your shins and round each upper arm, your arms crossed; your face and your front are free, and"
               " you can speak. The resin creaks as it leaches the minerals out of your bones and grows them into crystals on its"
               " flanks and crown."),
    "loom": ("You sit at a Labor Loom with a Thrall Crown gripping your skull. Your forearms are sunk to the elbows in graft sleeves"
             " of tendrils that move your fingers for you, making parts for the hive; when your hands slow, the crown punishes you"
             " with a white pulse of pain. You can only whisper."),
    "memory": ("You lie reclined in the Memory Loom, a halo of fine contact filaments resting on your hair and a lens ring holding"
               " your eyes open. It is reading out what you know - your town, your roads, your people - as pictures in a cloud of"
               " light above you. You can try to shield a memory for a while."),
    "cradle": ("You hang curled on your side inside a Hush Cradle, a grey-green membrane that breathes a sweet vapour into you. It"
               " dulls your fear and your will; your thoughts come slow and thick."),
    "organ": ("You stand with your back fused to the Choir Organ by a ribbed plate, a resonator sac at your throat. It makes you hum,"
              " and your voice joins the other women's in a low, wrong chord that carries the hive's will. You can fight the chord,"
              " but it hurts."),
    "dynamo": ("You walk inside the rim of the Lumen Dynamo, a great wheel of black ribs and membrane, a Thrall Crown on your head"
               " driving your legs step after step to make the hive's power."),
    "maw": ("You stand still inside the Sorting Maw, an arch of fused ribs like a jaw: what was in your pockets goes into its tray,"
            " a pale light passes over you, and a band of black chitin closes round your left wrist - the hive's tally of you."),
    "echo": ("You sit upright on a low bone seat under the Echo Cistern, a tall bell of dark glass; a cold resonator plate rests at"
             " the side of your jaw. It makes you speak, call and weep, and it keeps your voice - so that they can call your people"
             " with it. You can try to hold your voice back."),
}
P_HOW = {"grab": "seized you", "raid": "took you in the night", "lure": "lured you away with a lie and then took you",
         "ufo": "lifted you into their ship in a beam of light", "beam": "lifted you into their ship in a beam of light",
         "road": "took you on the road", "keeper": "took you", "stun": "struck you senseless and took you"}
P_KNOW = (" You can talk, plead, warn whoever you are talking to about the Hollow and tell what you know of them: they empty"
          " every pocket of the people they take, they never eat or sleep, they hum to each other through the walls, and the"
          " one that sings commands the rest.")
P_COLD = " What they do to you is a procedure, cold and mechanical - they handle you like stock - and that is its horror."
P_GALLERY = ("You are held on one of the display stands in the gallery of the Hollow's hive: you float upright above a metal"
             " plate in a column of cold light, held fast at the wrists and ankles by glowing cuffs, unable to move a limb or"
             " reach anything, while the things that took you come and study you - how you breathe, where your eyes go - and"
             " change the light.")


def persona_clause(n, ctx):
    """What the language model is told of her situation (social.persona_prompt; '' for anyone the Hollow never held):
    the restraint, the procedure on her body, the fear and the helplessness, who took her and when, far from which
    town, the other women, what she can and cannot do.  Plain and dreadful; no rating rule is appended."""
    try:
        return _persona(n, ctx)
    except Exception:
        errors.report("the Hollow: a captive's persona", who=getattr(n, "id", None))
        return ""


def _persona(n, ctx):
    d = n.d
    if is_hollow(n):
        return ""
    ah, tk, cr, tt, bm = d.get("ahold"), d.get("taken"), d.get("crown"), d.get("tether"), d.get("beam")
    sc = d.get("hollow_scar")
    if not (ah or tk or cr or tt or bm or d.get("was_taken") or isinstance(sc, dict)):
        return ""
    try:
        now = float(ctx.now())
    except Exception:
        now = 0.0
    H = getattr(getattr(ctx, "s", None), "hollow", None)
    tk = tk if isinstance(tk, dict) else {}
    out = []
    held = bool(ah or tt or cr or bm or tk)
    if held and n.body.unconscious:
        return " Right now you are a prisoner of the Hollow and out cold: you cannot answer - reply only with \"...\"."
    if ah:
        kd = ah.get("kind")
        out.append(P_DEVICE.get(PERSONA_KEY.get(kd, kd)) or ("You are held fast in one of the Hollow's machines (%s); you cannot move."
                                                             % _noun(kd)))
        out.append(_p_body(n, kd, now))
        rt = getattr(n, "ahold_rt", None) or {}
        if rt.get("cm") and rt.get("cm") not in ("talk", "limp"):
            out.append("Right now you are %s." % _words_as(mode_words(n, rt.get("mode")), "your"))
    elif tt:
        holder = _p_name(ctx, tt.get("by")) or "one of them"
        if tt.get("sling"):
            out.append("A clamp of black chitin is shut round your throat and a cord of ribbed sinew runs from it to %s, one of the"
                       " Hollow; you hang limp in a pale field behind it, unable to move a limb, being carried away." % holder)
        else:
            out.append("A clamp of black chitin is shut round your throat and a cord of ribbed sinew, segmented like a spine, runs"
                       " from it to the claw of %s, one of the Hollow, who is leading you away. If you pull, it drags you." % holder)
    elif cr:
        task = ((cr.get("task") or {}).get("k") or "").replace("_", " ")
        out.append("A Thrall Crown of black chitin spines grips your skull, a ribbed plate down your nape with needle-cables into"
                   " your spine; green light runs along the spines when it commands. It moves your body for you with a puppet's"
                   " precision%s, and your own will breaks through only for a moment at a time. While it commands you, you can"
                   " only whisper." % ((" (%s)" % task) if task and task not in ("idle", "device") else ""))
    elif d.get("display") or tk.get("stage") == "gallery":
        out.append(P_GALLERY)
    elif bm or tk.get("stage") == "ufo":
        if bm:
            out.append("A cone of cold light from a ship hanging over you is lifting you off the ground; there is nothing to hold.")
        else:
            out.append("You are inside a harrow-ship of the Hollow: warm ribbed walls that pulse, a hum you feel in your teeth, the"
                       " floor moving under you like a boat, every turn carrying you further from home.")
    elif tk:
        hive = H.hives.get(tk.get("hive")) if H is not None else None
        pen = None
        opened = False
        if H is not None and hive is not None:
            pen = _pen(H, hive, n)
            if pen is None and tk.get("stage") == "pen":
                was = _her_pen(hive, n)                       # (in it still, or a step out of its door)
                opened = was is not None and _pen_open(H, was)
        if opened:
            out.append("You are in a pen of ribbed black bars in the Hollow's hive, and its seal-door does not hold you any more:"
                       " the way into their halls is open.")
        elif pen is not None or tk.get("stage") == "pen":
            out.append("You are shut in a pen of ribbed black bars in the Hollow's hive, with a seal-door that opens only for them;"
                       " a bowl of grey-green gel that tastes of copper is pushed in for food.")
            if pen is not None and pen.get("surface"):
                out.append("The pen is open to the sky: the rain and the night's cold come in.")
            else:
                out.append("It is deep underground, lit a sickly green, and the machines never stop humming.")
        else:
            inside = False
            if H is not None and hive is not None:
                try:
                    inside = H.inside(hive, n.pos, pad=6.0)
                except Exception:
                    inside = False
            if inside:
                out.append("You are loose inside the Hollow's hive - halls of black chitin and pale bone, pipes and green light -"
                           " where their machines hum and their kind walk the halls. The seal-doors open only for them. You are"
                           " trying to find a way out without being caught again.")
            else:
                out.append("The Hollow have just taken you: everything you carried is gone, and they mean to bring you to their"
                           " hive. You do not know where it is, or whether anyone saw.")
    else:
        # once held: what still haunts her
        wt = d.get("was_taken") if isinstance(d.get("was_taken"), dict) else {}
        lvl = scar_level(d, now)
        back = wt.get("back")
        ago = _ago_words(max(0.0, now - float(back))) if isinstance(back, (int, float)) else "some time ago"
        kinds = [_device_word(k) for k in ((sc or {}).get("kinds") or [])][:3]
        out.append("Some time ago the Hollow took you and held you in their hive%s; you got away %s."
                   % ((" (%s)" % ", ".join(kinds)) if kinds else "", ago))
        if _glyph(d, now):
            out.append("The glyph they set on the back of your hand still glows faintly; it is fading, and will soon be gone.")
        if _gaps_now(d.get("med") or {}, now):
            out.append("A few names the Memory Loom took are still lost to you; they are coming back, one by one.")
        if lvl > 0.4:
            out.append("It still haunts you: you wake from it at night, and a green light, a low hum or a faceless black shape"
                       " brings it all back.")
        elif lvl > 0.1:
            out.append("It is fading, slowly, but a green light or a low hum can still bring it back.")
        else:
            out.append("You have mostly made your peace with it.")
        return " " + " ".join(x for x in out if x)
    # who took her, when, how far from home
    by = tk.get("by") or (ah or {}).get("by")
    how = P_HOW.get(tk.get("how"), "took you")
    who = _p_name(ctx, by)
    t0 = tk.get("t")
    ago = _ago_words(max(0.0, now - float(t0))) if isinstance(t0, (int, float)) else "not long ago"
    out.append("The Hollow - faceless black things that hum to each other - %s %s%s." % (how, ago,
                                                                                   (" (the one that did it: %s)" % who) if who else ""))
    town = _p_town(ctx, n)
    if town:
        out.append("Your home is %s; you do not know if anyone there knows where you are." % town)
    others = _p_others(n, ctx)
    if others:
        out.append(others)
    feel = _p_feel(n)
    if feel:
        out.append(feel)
    if ah or tt or cr or bm or d.get("display"):
        out.append("You cannot free yourself." + P_KNOW + P_COLD + " The only actions you can take are none, cry or nod.")
    else:
        out.append(P_KNOW + P_COLD)
    if ah and ah.get("kind") == "berth":
        out.append("Through the mask you can only answer in a few muffled, broken words.")
    elif cr:
        out.append("Answer in a whisper, a few words at a time.")
    return " " + " ".join(x for x in out if x)


def _p_name(ctx, oid):
    """Whoever of the Hollow it was, as she knows it: its designation (ctx.name_of for one in the world - a Mask's face
    name if it wore one) - never the human pattern its mask is grown from."""
    if not oid:
        return None
    if oid in (getattr(ctx, "active", None) or {}):
        try:
            nm = ctx.name_of(oid)
        except Exception:
            nm = None
    else:
        sm = (getattr(ctx, "index", None) or {}).get(oid) or {}
        nm = sm.get("desig")
        if not nm and not sm.get("hcaste"):
            try:
                nm = ctx.name_of(oid)
            except Exception:
                nm = None
    return nm if nm and nm != "someone" else None


def _p_town(ctx, n):
    try:
        nm = ctx.town_name(n)
    except Exception:
        nm = None
    return nm if nm and nm != "these lands" else None


def _p_body(n, kd, now=None):
    """What the device is doing to her body now, plainly."""
    b = n.body
    med = n.d.get("med") or {}

    def mf(k, dflt):
        try:
            return float(med.get(k, dflt) if med.get(k) is not None else dflt)
        except (TypeError, ValueError):
            return dflt
    out = []
    if kd == "frame":
        if mf("plasma", 0.0) > 0.35 or _loss(b) > 0.15:
            out.append("They have drawn a great deal from you: you are dizzy, cold and pale, your lips and fingertips tingle, and"
                       " the floor seems to tilt.")
        else:
            out.append("The draw goes on, slow and steady.")
    elif kd == "cocoon" and mf("bone", 1.0) < 0.9:
        out.append("Your bones ache from deep inside, you are stiff, thirsty and sick to your stomach.")
    elif kd in ("loom", "dynamo") and mf("strain", 0.0) > 0.35:
        out.append("Your arms ache and your hands are numb." if kd == "loom" else "Your feet are raw and your legs shake; you are exhausted.")
    elif kd == "organ" and mf("hoarse", 0.0) > 0.35:
        out.append("Your throat is raw and you are short of breath between the notes.")
    elif kd == "memory" and now is not None and _gaps_now(med, now):
        out.append("There are gaps in your memory now - names you reach for and cannot find.")
    elif kd == "berth":
        out.append("Nothing changes in the pod: no hunger, no thirst, no tiredness - only the fog and your own thoughts.")
    elif kd in BODY_TEXT:
        k = _kinds().get(kd)
        fn = getattr(k, BODY_TEXT[kd], None) if k is not None else None
        if callable(fn):
            try:
                txt = fn(n, now)
            except Exception:
                errors.report("the Hollow: a kind's body text (%s)" % kd, who=getattr(n, "id", None))
                txt = None
            if isinstance(txt, str) and txt.strip():
                out.append(txt.strip())
    if float(getattr(b, "sedation", 0.0) or 0.0) > 0.4 or mf("hush", 0.0) > 0.5:
        out.append("You are drugged and slow; it is hard to be as afraid as you know you should be.")
    return " ".join(out)


def _p_others(n, ctx):
    active = getattr(ctx, "active", None) or {}
    kin = []
    k = 0
    for pc in getattr(n, "percepts", None) or ():
        if pc.get("kind") != "person" or not (pc.get("held") or pc.get("taken")):
            continue
        k += 1
        r = n.mind.rel.get(pc.get("id")) or {}
        if r.get("kin") or r.get("romance", 0.0) > 0.4 or r.get("like", 0.0) > 0.45:
            o = active.get(pc.get("id"))
            if o is not None:
                kin.append(o.d.get("first", o.name))
    if kin:
        return "%s, whom you love, is held here too - you can see her." % kin[0]
    if k:
        return "Other women are held near you; you can see %s of them." % ("one" if k == 1 else "several")
    return ""


def _p_feel(n):
    dom = n.mind.dominant(2)
    if not dom:
        return ""
    words = {"fear": "afraid", "anxiety": "anxious", "anger": "angry", "sadness": "full of grief", "grief": "grieving",
             "disgust": "sickened", "discomfort": "in pain", "hope": "hopeful", "loneliness": "lonely", "surprise": "shaken",
             "guilt": "guilty", "joy": "relieved", "gratitude": "grateful"}
    ws = [words[k] for k, v in dom if k in words]
    if not ws:
        return ""
    why = n.mind.explain(dom[0][0])
    return "You feel %s%s." % (" and ".join(ws), (" - " + why[0]) if why else "")


# ====================================================================== template answers
Q_INTENTS = [
    ("help", ("help you", "get you out", "free you", "set you free", "rescue", "save you", "let you out", "break you out", "i'll help",
              "i will help", "here to help", "get you home", "take you home")),
    ("who", ("who took", "who did this", "who brought", "who caught", "who put you", "who are they", "who has you", "who did")),
    ("long", ("how long", "how many days", "since when", "when were you", "when did they")),
    ("where", ("where are you from", "where do you live", "your town", "your home", "where are we", "where am i", "where is this",
               "this place", "where is home")),
    ("alien", ("what are they", "what are those", "the hollow", "alien", "monster", "creature", "what do they want", "these things",
               "what is this place", "what is that thing", "what's that thing")),
]


def _q_intent(text):
    t = " " + (text or "").lower() + " "
    for intent, keys in Q_INTENTS:
        if any(k in t for k in keys):
            return intent
    return None


def reply(rng, n, text, ctx, player):
    """A template answer (social.template_reply hands anyone the Hollow hold here): by what was asked - a greeting, her
    name, where she is from, who took her, how long, help (hope, or bitterness), what they are, an insult - from a
    device, a pen, a tether or a crown, or loose in their halls.  The social reply's shape: {"say", "emotion", "action",
    "like"}; the action is 'none', or 'follow' for a captive loose in a hive who will go with someone from outside."""
    try:
        return _reply(rng, n, text, ctx, player)
    except Exception:
        errors.report("the Hollow: a captive's answer", who=getattr(n, "id", None))
        return {"say": "Please... get me out of here.", "emotion": "fear", "action": "none", "like": 0.0}


def _spoken_to(cm, now):
    """Somebody says something to her, whatever it is: the conversation goes on, or after TALK_GAP of silence a new one
    begins (in which no help has been promised yet)."""
    p = cm.setdefault("promise", {"n": 0, "t": -1e9, "said": False})
    if not 0.0 <= now - p["t"] < TALK_GAP:
        p["said"] = False
    p["t"] = now


def _promise(cm):
    """What a promise of help is worth to her: once a conversation (_spoken_to), half as much each time."""
    p = cm["promise"]
    if p["said"]:
        return 0.0
    p["said"] = True
    p["n"] += 1
    return 0.5 ** (p["n"] - 1)


def _reply(rng, n, text, ctx, player):
    d = n.d
    if is_hollow(n):
        return None
    ah, tk, cr, tt, bm = d.get("ahold"), d.get("taken"), d.get("crown"), d.get("tether"), d.get("beam")
    if not (ah or tk or cr or tt or bm):
        return None
    rng = rng or random
    out = {"say": "", "emotion": None, "action": "none", "like": 0.0}
    if n.body.unconscious:
        out["say"] = "..."
        return out
    H = getattr(getattr(ctx, "s", None), "hollow", None)
    cm = _cm(n)
    try:
        now = float(ctx.now())
    except Exception:
        now = 0.0
    _spoken_to(cm, now)
    fmt = _fmt(H, n, cm, ah) if H is not None else {}
    pname = getattr(player, "name", None)
    if pname:
        fmt["name"] = pname
    e = n.mind.emotions
    F, Ag = e.get("fear", 0.0), e.get("anger", 0.0)
    hope = cm.get("hope")
    if hope is None:
        hope = (SIT.state(n) or {}).get("hope", 0.5)
    tone = "despair" if hope < 0.2 else None
    kd = (ah or {}).get("kind")
    rt = getattr(n, "ahold_rt", None) or {}
    hive = H.hives.get((tk or {}).get("hive")) if (H is not None and isinstance(tk, dict)) else None
    fog = kd == "berth" and (hive or {}).get("power", 1.0) > 0.05
    if fog:
        out["say"] = _line(H, "berth.muffled", n, **fmt)
        out["emotion"] = "fear"
        return out
    pen = None
    if H is not None and hive is not None and not (ah or tt or cr or bm):
        pen = _pen(H, hive, n)
    loose = False
    if not (ah or tt or cr or bm) and pen is None and hive is not None and (tk or {}).get("stage") != "ufo":
        try:
            loose = bool(H.inside(hive, n.pos, pad=3.0))
        except Exception:
            loose = False
    pid = getattr(player, "id", None)
    intent = _q_intent(text)
    if intent is None:
        from ..ai import social as SOC
        intent = SOC.classify(text or "")
    if intent == "help":
        if hope < 0.2 and rng.random() < 0.6:
            try:
                on = R.mature(ctx)
            except Exception:
                on = False
            out["say"] = R.choose(rng, rng.choice(BITTER), on)
            out["emotion"] = "sadness"
        else:
            out["say"] = _line(H, "reply_help", n, **fmt)
            out["emotion"] = "trust"
            out["like"] = 0.04
            f = _promise(cm)
            cm["hope"] = min(1.0, hope + 0.2 * f)
            if f:
                n.mind.feel("hope", 0.3 * f, pid, "someone said they'd get me out", None, now)
            if rt:
                rt["hope_t"] = now
    elif intent == "greet":
        out["say"] = _line(H, "greet", n, cat=tone, **fmt)
        out["emotion"] = "fear" if F > 0.4 else None
    elif intent == "name":
        out["say"] = _line(H, "reply_name", n, **fmt)
        out["like"] = 0.02
    elif intent in ("where", "town"):
        out["say"] = _line(H, "reply_where", n, **fmt)
    elif intent == "who":
        out["say"] = _line(H, "reply_who", n, **fmt)
        out["emotion"] = "anger" if Ag > F else "fear"
    elif intent == "long":
        out["say"] = _line(H, "reply_how_long", n, **fmt)
        out["emotion"] = "sadness"
    elif intent == "alien":
        out["say"] = _line(H, "reply_alien", n, **fmt)
        out["emotion"] = "fear"
    elif intent == "insult":
        out["say"] = _line(H, "reply_insult", n, **fmt)
        out["emotion"] = "anger"
        out["like"] = -0.08
    elif intent in ("flirt", "compliment"):
        out["say"] = _line(H, "reply_default", n, **fmt)
        out["emotion"] = "anger" if intent == "flirt" else "sadness"
        out["like"] = -0.05 if intent == "flirt" else 0.0
    elif intent == "follow":
        if loose and pid and n.mind.rel_of(pid).get("like", 0.0) > -0.3 and F < 0.9:
            out["say"] = rng.choice(("Yes - yes, take me out of here. I'll stay right behind you.",
                                     "Lead the way. Please. Don't lose me in these halls.",
                                     "Out? Yes. Go - I'm with you."))
            out["action"] = "follow"
            out["emotion"] = "trust"
            out["like"] = 0.05
        elif pen is not None:
            out["say"] = rng.choice(("I can't - the door opens only for them. Open it and I'll follow you anywhere.",
                                     "Get this door open first. Please."))
            out["emotion"] = "fear"
        else:
            out["say"] = rng.choice(("I can't move. Get me out of this first - please.", "Go where? I can't even move my arms."))
            out["emotion"] = "sadness"
    elif intent in ("stay", "bye"):
        out["say"] = rng.choice(("Don't leave me here. Please don't leave me here.", "Come back. Promise me you'll come back.",
                                 "Wait - please - don't go."))
        out["emotion"] = "fear"
    elif intent == "thanks":
        out["say"] = rng.choice(("Don't thank me. Just get me out.", "Please - just get me out of here."))
    elif intent == "feel":
        words = _words_as(mode_words(n, rt.get("mode")), "my") if ah else \
            ("shut in their cage" if pen is not None else "lost in their halls" if loose else "held")
        out["say"] = "How do you think? I'm %s, and I can't stop any of it." % words if ah else \
            "Afraid. I'm %s, and they could come back any moment." % words
        out["emotion"] = "fear" if F >= Ag else "anger"
    elif intent in ("wave", "dance", "hug", "sit", "home", "gift", "trade", "job", "rumor", "legend"):
        out["say"] = _line(H, "reply_default", n, **fmt)
        out["emotion"] = "sadness"
    else:
        out["say"] = _line(H, "reply_default", n, **fmt)
    if not _clean(out["say"]):
        out["say"] = _fallback("reply_default")
    return out


# ====================================================================== a captive not in a device: her candidates
_GEL = {"tick": -999999, "sid": None, "list": []}


def _gels(s):
    """The bowls of Nutrient Gel lying anywhere (item entities 'hollow_gel'), looked up at most once a second."""
    tn = int(getattr(s, "tick_n", 0) or 0)
    if _GEL["sid"] != id(s) or tn - _GEL["tick"] >= 20 or tn < _GEL["tick"]:
        _GEL["sid"] = id(s)
        _GEL["tick"] = tn
        items = getattr(getattr(s, "entities", None), "items", None) or {}
        _GEL["list"] = [e for e in list(items.values()) if (getattr(e, "item", None) or {}).get("k") == "hollow_gel"]
    return _GEL["list"]


def _gel_near(s, n, pen, r=7.0):
    best = None
    cells = {(int(c[0]), int(c[2])) for c in (pen or {}).get("cells") or () if c}
    for e in _gels(s):
        p = e.pos
        dd = math.dist(p, n.pos)
        if dd > r or abs(p[1] - n.pos[1]) > 2.0:
            continue
        if cells and (int(math.floor(p[0])), int(math.floor(p[2]))) not in cells:
            continue                                          # (the bowl in the next cell is not hers)
        if best is None or dd < best[0]:
            best = (dd, e)
    return best[1] if best else None


def _gel_want(n, g, tk, now):
    """How far hunger has got past disgust (> 0: she eats).  The first bowl is always refused unless she is starving;
    each refusal, each day held and the haze wear the disgust down; once she has eaten, the next comes easier."""
    b = n.body
    t = n.tags
    hungry = float(getattr(b, "hunger", 0.0)) * 1.3 + float(getattr(b, "thirst", 0.0)) * 0.9 + (0.35 if g.get("ate") else 0.0)
    try:
        days = max(0.0, now - float(tk.get("t", now))) / GAME_DAY
    except (TypeError, ValueError):
        days = 0.0
    disgust = 1.0 + t.get("proud", 0.0) * 0.2 + t.get("refined", 0.0) * 0.2 + t.get("aristocratic", 0.0) * 0.15 \
        - t.get("rough", 0.0) * 0.2 - t.get("destitute", 0.0) * 0.2 - min(0.45, g.get("refused", 0) * 0.12) - min(0.3, days * 0.1) \
        - float((n.d.get("med") or {}).get("hush", 0.0) or 0.0) * 0.3
    if not g.get("refused") and not g.get("ate"):
        disgust += 0.5
    return hungry - disgust


_DAMP = None


def _town_bound():
    """Candidates that would walk her off to her own town's bed, work, shops and wells - from inside a hive."""
    global _DAMP
    if _DAMP is None:
        names = ("Sleep", "Work", "Vend", "BuyAt", "FetchFood", "DrinkAt", "UseFixture", "WarmUp", "SitAt", "ChangeClothes", "Travel",
                 "Visit", "GoTo", "Patrol", "Farm", "Gather", "Build", "UpgradeStation", "StoreItems", "SeekCompany")
        _DAMP = tuple(c for c in (getattr(A, x, None) for x in names) if c is not None)
    return _DAMP


def candidates(br, ctx, n, out, add, sch):
    """Brain candidates for one of the hive's captives not in a device (hooks.human, for anyone with n.d["taken"]): loose
    in its halls or shut in its pens.  The game's captivity gives its own (ai/situation.py, Brain._captive: the search,
    the calls, pleading, breaking out); these are hers: the gate, the gel, the woman in the next cell, pacing, lying down
    in the cold, despair, hiding from them, hailing someone from outside."""
    try:
        _candidates(br, ctx, n, out, add, sch)
    except Exception:
        errors.report("the Hollow: a captive's choices", who=getattr(n, "id", None))


def _candidates(br, ctx, n, out, add, sch):
    d = n.d
    if _held(n) or is_hollow(n) or not n.alive or n.body.unconscious:
        return
    tk = d.get("taken")
    if not isinstance(tk, dict):
        return
    s = getattr(ctx, "s", None)
    H = getattr(s, "hollow", None)
    if H is None:
        return
    hive = H.hives.get(tk.get("hive"))
    if hive is None or hive.get("dead"):
        return
    if not H.inside(hive, n.pos, pad=3.0):
        return                                                # out of the walls: on her own now (140 m out she is free)
    now = ctx.now()
    cm = _cm(n)
    if hive.get("name") and not d.get("hollow_where"):
        d["hollow_where"] = hive["name"]
    _flush(H, n, cm, now)
    _loose_ambient(H, n, hive, cm, now)
    for c_ in out:
        if c_[1] in _town_bound():
            c_[0] *= 0.08                                     # (her bed, her work, her well are a long way from here)
    pen = _pen(H, hive, n)
    if pen is None and tk.get("stage") == "pen":
        _left_pen(H, hive, n, cm, now)
    al, hu, fel = _scan(H, n)
    m = n.mind
    e = m.emotions
    t = n.tags
    F = e.get("fear", 0.0)
    S = max(e.get("sadness", 0.0), e.get("grief", 0.0))
    courage = n.stats.get("courage", 0.5)
    st = SIT.state(n)
    b_ = st.get("b", 0.5)
    sh = st.get("hope")
    hope = min(1.0 if sh is None else float(sh), _loose_hope(n, cm, tk, now))
    body = n.body
    w = d.get("hollow_where")
    if al is not None and al[1] < 10.0:
        m.approach("fear", (0.3 + 0.35 * (1.0 - courage)) * (1.0 - al[1] / 10.0), 0.2, al[0], "one of them is coming", w, now)
        if now - cm.get("al_adj", -1e9) > 20.0:
            cm["al_adj"] = now
            m.adjust(al[0], fear=0.05, like=-0.05)
    if cm.get("stage") != ("pen" if pen is not None else "loose"):
        if pen is not None and cm.get("stage") is not None and _can_say(cm, now, EVENT_GAP):
            _say(H, n, _line(H, "cage.enter", n, **_fmt(H, n, cm)), now=now, cm=cm)
        cm["stage"] = "pen" if pen is not None else "loose"
    # the gel: refused at first (a feeling, a word), eaten once hunger wins
    bowl = _gel_near(s, n, pen)
    if bowl is not None:
        g = d.get("hollow_gel")
        if not isinstance(g, dict):
            g = d["hollow_gel"] = {"refused": 0, "ate": 0, "t": -1e9}
        want = _gel_want(n, g, tk, now)
        if want > 0:
            add(0.9 + min(0.8, want), HollowEatGel, "I have to eat something", item=bowl.id)
        elif now - float(g.get("t", -1e9) or -1e9) > 90.0:
            add(0.75 + min(0.4, -want * 0.3), HollowRefuseGel, "I won't eat their muck", item=bowl.id)
    # the woman in the next cell (or any captive near) who is afraid or grieving
    if fel and F < 0.8 and now - cm.get("comfort_t", -1e9) > 60.0:
        for fid, fdist, kin, town in fel:
            o = (getattr(ctx, "active", None) or {}).get(fid)
            if o is None or not o.alive or o.body.unconscious or fdist > 7.0:
                continue
            oe = o.mind.emotions
            need = oe.get("fear", 0.0) + max(oe.get("sadness", 0.0), oe.get("grief", 0.0)) * 0.8 + (0.3 if o.d.get("ahold") else 0.0)
            if need < 0.35:
                continue
            kindly = max(t.get("kind", 0.0), t.get("empathetic", 0.0))
            add(0.6 + kindly * 0.6 + min(0.4, need * 0.3) + (0.4 if kin else 0.0) - F * 0.5, HollowComfort,
                "She needs someone", other=fid)
            break
    if pen is not None:
        if F < 0.85:
            restless = t.get("impulsive", 0.0) * 0.3 + t.get("anxious", 0.0) * 0.3 + n.stats.get("willpower", 0.5) * 0.2 \
                + e.get("anxiety", 0.0) * 0.4
            add(0.45 + restless + (0.15 if hope > 0.4 else 0.0) - (1.0 - body.energy) * 0.6, HollowPace, "I can't sit still")
    # the night, the cold, the rain on the surface pens, the exhaustion
    night = bool(getattr(ctx, "is_night", lambda: False)())
    tired = 1.0 - float(getattr(body, "energy", 1.0))
    try:
        wx = ctx.weather_here(n) or {}
    except Exception:
        wx = {}
    rain = bool(pen is not None and pen.get("surface") and wx.get("raining"))
    cold = float(getattr(body, "cold_stress", 0.0) or 0.0) > 0.3 or float(wx.get("temp_c", 18.0) or 18.0) < 8.0
    if night or tired > 0.55 or rain or cold:
        add((0.5 if night else 0.15) + tired * 0.8 + (0.3 if rain else 0.0) + (0.25 if cold else 0.0) - F * 0.6, HollowLieDown,
            "Curl up and keep warm", rain=rain)
    if hope < 0.4:
        add(0.45 + (0.4 - hope) * 1.5 + S * 0.4, HollowGrieve, "Nobody is coming", pen=pen is not None)
    # social life: her ties with the women about her; a plan of hers whose window is open
    try:
        from . import social as SOC
        SOC.loose_tick(H, n, hive, cm, fel, now, pen=_pen_at(H, hive, n))    # (its women's own pass, shut or not)
        cur = getattr(br, "current", None)
        pl = SOC.plan_for(H, hive, n.id, now, beside=cur.kw.get("target") if isinstance(cur, HollowStayWith) else None) \
            if pen is None else None
    except Exception:
        errors.report("the Hollow: a loose captive's social life", who=getattr(n, "id", None))
        pl = None
    # loose in their halls: the gate (she cannot know until she tries), away from them, to anyone from outside
    if pen is None:
        tried = now - float(d.get("hollow_gate", -1e9) or -1e9)
        if (hive.get("a") or {}).get("gate_in"):
            sc = 1.25 + b_ * 0.4 + F * 0.3 - (0.9 if tried < 300.0 else 0.0)
            near = 0.5 if al and al[1] < 6.0 else 0.0         # (one of them close: not the moment to break for the gate)
            cur = getattr(br, "current", None)
            if isinstance(cur, HollowEscape) and getattr(cur, "gate", False) and not getattr(cur, "tried", False):
                # (routed from WP-02, finding G) her run for the gate is under way.  Brain._captive offers the game's own
                # away-escape as well - the same wish, by a plain search that cannot find its way through a hive's decks
                # - and an interrupt's forced decision (a cry, a noise, one of them coming close) could swap it in for
                # hers.  While she runs inside the walls her own run holds against it: offered at no less than that
                # escape scores, plus the margin a forced decision's noise needs (ESC_HOLD) - one of them close included,
                # for the plain search takes nothing off for it: the closeness lowers her run's own score only, before
                # the hold (a run not yet begun takes it as ever).
                sc = max(sc - near, _hold_over(n))
            else:
                sc -= near
            add(sc, HollowEscape, "The gate - I have to get out", mode="away")
        with_her = isinstance(getattr(br, "current", None), HollowStayWith)
        lead = None
        if pl is not None:
            goal, lead, pid = pl                              # (the moment they waited for: the way they planned)
            base = 1.25 + b_ * 0.4 + F * 0.3 + SOC.PLAN_BOOST
            if lead:
                add(max(base, _hold_over(n)) if with_her else base, HollowStayWith, "Stay with her - like we planned",
                    target=lead, until=STAY_S, plan=pid)
            # (by herself when nobody went first - or when she cannot keep up with the one who did)
            add(base - (0.3 if lead else 0.0), HollowEscape, "Now - the way we planned", mode="plan", goal=goal, plan=pid)
        _own_feet(br, out, now)
        if not lead and courage < 0.6:
            # another captive beside her making her escape: the timid keep with her (Brain._captive's own wish, "together if
            # others are going", at its own score - on her own feet: _own_feet)
            fn = getattr(ctx, "escape_leader", None)
            got = fn(n) if fn is not None else None
            if got and got[1] is None and got[0] != n.id:
                sc = 1.05 + b_ * 0.6
                add(max(sc, _hold_over(n)) if with_her else sc, HollowStayWith, "Stay with her", target=got[0], until=STAY_S)
        cur = getattr(br, "current", None)
        hiding = getattr(cur, "name", None) in ("cower", "hollow_flee", "hide")
        if al is not None and (al[1] < 10.0 or (hiding and al[1] < 16.0)):
            # (and stays hidden while it is still about, rather than darting out whenever it turns away)
            if courage < 0.5 or F > 0.6:
                add(1.35 + F * 0.5 + (0.2 if hiding else 0.0), A.Cower, "Don't let it see me", threat=al[0])
            else:
                add(1.3 + F * 0.4 + (0.2 if hiding else 0.0), HollowFlee, "Get away from it", threat=al[0])
        elif al is not None and al[1] < 22.0 and F > 0.35:
            add(1.1 + F * 0.4, A.Hide, "Hide - before it sees me", reason="fear")
    if hu is not None and hu[1] < 30.0 and not (al is not None and al[1] < 6.0) and now - cm.get("hail_t", -1e9) > 40.0:
        add(1.4 + hope * 0.3 + F * 0.2, HollowHail, "Someone from outside!", target=hu[0])
    # her thoughts now and then, and the harm the hive does her
    if now - cm.get("loose_t", -1e9) > 45.0:
        cm["loose_t"] = now
        _think(H, n, "hope" if hope > 0.5 else "despair" if hope < 0.25 else "hive", now)
        _scar_note(d, hive, None, now)
        sc = d.get("hollow_scar")
        if isinstance(sc, dict):
            sc["pk"] = round(max(float(sc.get("pk", 0.0) or 0.0), F), 3)


def _hold_over(n):
    """What her own way out scores while she is on it: over the game's own away-escape (Brain._captive), a plain search that
    cannot find its way through a hive's decks, by the margin a forced decision's noise needs."""
    st = SIT.state(n)
    return 0.95 + float(st.get("b", 0.5) or 0.0) * 0.8 + float(st.get("frantic", 0.0) or 0.0) * 0.4 + ESC_HOLD


def _own_feet(br, out, now):
    """Brain._captive offers the game's Follow toward a fellow captive making her escape, and Follow sets a body down
    beside the one it follows once she has fallen behind.  Inside a hive nobody is set down anywhere: keeping with her is
    HollowStayWith's, step by step, and that Follow is put off (the brain's own cooldown) - unless she goes with somebody
    who took her along (the party's Follow, offered already)."""
    cd = getattr(br, "cooldown", None)
    if not isinstance(cd, dict):
        return
    t = float(cd.get("follow", 0.0) or 0.0)
    if any(c_[1] is A.Follow for c_ in out):
        if t <= now + 3.0:
            cd.pop("follow", None)
    elif t < now + 3.0:
        cd["follow"] = now + 3.0


def _loose_ambient(H, n, hive, cm, now):
    """The factory as a loose or penned woman hears it (economy_minds.md 7.5: the same record as the held, "for hope and
    fear only"): the one word due (ambient.loose_word - a stopped heart, the dark, the light back, a strike, a scream, the
    bells near her) moves her fear and her hope - those who know of a strike feel hope, not fear - and a thought; no
    forced mode and no line."""
    try:
        from . import ambient as AMB
        got = AMB.loose_word(H, n, hive, cm, now)
    except Exception:
        errors.report("the Hollow: a loose captive hearing the factory", who=getattr(n, "id", None))
        return
    if not got:
        return
    name, row, extra = got
    win, mode, secs, feels, dh, lkey, mem = row
    knows = name == "strike" and _knows(H, n, hive, "strike")
    med = n.d.get("med") or {}
    try:
        quell = clamp(float(med.get("hush", 0.0) or 0.0) * 0.8 + float(getattr(n.body, "sedation", 0.0) or 0.0))
    except (TypeError, ValueError):
        quell = 0.0
    w = n.d.get("hollow_where")
    for f in feels:
        if f[0] not in ("fear", "anxiety") or knows:
            continue                                          # (hope and fear only; those who know of it, hope)
        n.mind.feel(f[0], f[1] * (1.0 - quell * 0.5), None, f[2], w, now)
    cm["hope"] = clamp(_hopev(cm) + dh + (0.1 if knows else 0.0))
    if lkey and "%" not in lkey:
        _think(H, n, lkey, now)


def _loose_hope(n, cm, tk, now):
    """Hope for a captive not in a device: it ebbs with the days held and with the haze."""
    try:
        days = max(0.0, now - float(tk.get("t", now))) / GAME_DAY
    except (TypeError, ValueError):
        days = 0.0
    hush = float((n.d.get("med") or {}).get("hush", 0.0) or 0.0)
    base = clamp(0.75 - days * 0.1 - hush * 0.35 + n.tags.get("cheerful", 0.0) * 0.1 + n.stats.get("willpower", 0.5) * 0.15, 0.05, 0.95)
    h = cm.get("hope")
    cm["hope"] = base if h is None else h + (base - h) * 0.05
    return cm["hope"]


# ====================================================================== her own small actions
def _ent(ctx, eid):
    ents = getattr(getattr(getattr(ctx, "s", None), "entities", None), "items", None) or {}
    return ents.get(eid) if eid else None


def _cell(p):
    return (int(math.floor(p[0])), int(math.floor(p[1] + 0.05)), int(math.floor(p[2])))


def _H(ctx):
    return getattr(getattr(ctx, "s", None), "hollow", None)


def _on_way(act):
    """Is a walk of hers under way: a path, a search for one, or a leg of her route still before her?  (On a stair she stands
    within reach of two or three of their ends at once, and ticks them off one a step with no path in between: a route
    planned anew each time would never leave the first, one given up there would end half-way.)"""
    return act.mover is not None or act.search is not None or getattr(act, "leg_cur", None) is not None


def _halt(act):
    """The way she was on given up, its last legs too: the next one is looked for from where she stands."""
    act._doors_keep()
    act.mover = act.search = act.leg_cur = None
    act.legs = []


@A.register
class HollowEatGel(ROUTE.LegWalk, A.Action):
    """Eat the Nutrient Gel pushed into her pen - kneeling over the bowl on the floor, because hunger won."""
    name = "hollow_eat_gel"
    label = "eating the grey gel"
    group = "eat"

    def start(self, npc, ctx):
        if _held(npc):
            return False
        e = _ent(ctx, self.kw.get("item"))
        if e is None:
            return False
        self.ate = False
        if math.dist(e.pos, npc.pos) > 1.5:
            return self.go_short(npc, ctx, _cell(e.pos), near=1.0, max_nodes=700)
        self.phase = "do"
        return True

    def step(self, npc, ctx, dt):
        e = _ent(ctx, self.kw.get("item"))
        if e is None and not self.ate:
            return "done"                                     # (taken away, or someone else ate it)
        if self.phase == "go":
            r = self.move(npc, ctx, dt)
            if r == "stuck":
                return "fail"
            if r == "moving" and math.dist(e.pos, npc.pos) > 1.5:
                npc.anim = "walk" if self.mover is not None else "idle"
                return "run"
            if math.dist(e.pos, npc.pos) > 2.4:
                return "fail"                                 # (it is out of her reach: through the bars)
            self.phase = "do"
            self.mover = self.search = None
            self.t = 0.0
        self.t += dt
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "kneel" if self.t < 1.2 else "eat"
        if e is not None:
            npc.look = ("pos", (e.pos[0], e.pos[1], e.pos[2]))
        if not self.ate and self.t >= 1.2:
            self.ate = True
            self._eat(npc, ctx, e)
        return "done" if self.t > 5.5 else "run"

    def _eat(self, npc, ctx, e):
        it = e.item or {}
        if int(it.get("n", 1) or 1) > 1:
            it["n"] = int(it["n"]) - 1
        else:
            ctx.s.entities.remove(e.id)
        food = (I.get(it.get("k")) or {}).get("food") or {"nutrition": 5, "hydration": 7}
        try:
            npc.body.consume(food)
        except Exception:
            errors.report("the Hollow: a captive eating", who=npc.id)
        now = ctx.now()
        g = npc.d.get("hollow_gel")
        if not isinstance(g, dict):
            g = npc.d["hollow_gel"] = {"refused": 0, "ate": 0, "t": -1e9}
        first = not g.get("ate")
        g["ate"] = int(g.get("ate", 0) or 0) + 1
        g["t"] = round(now, 1)
        m = npc.mind
        m.feel("disgust", 0.3 if first else 0.12, None, "grey gel that tastes of copper", None, now)
        m.feel("shame", 0.15 if first else 0.05, None, "I swore I wouldn't eat their food", None, now)
        if first:
            _remember(m, npc.d, now, "hollow", "I gave in and ate their grey gel off the floor of the cage", None, _where(npc), -0.5, 0.55,
                      tags=["hollow", "gel"])
        H = _H(ctx)
        cm = _cm(npc)
        if H is not None and _can_say(cm, now, EVENT_GAP):
            _say(H, npc, _line(H, "cage.gel_eat", npc, **_fmt(H, npc, cm)), now=now, cm=cm)
        if H is not None:
            _think(H, npc, "cage.gel_eat", now)


@A.register
class HollowRefuseGel(A.Action):
    """A bowl of their gel in the cage: she will not touch it - she turns her back on it."""
    name = "hollow_refuse_gel"
    label = "refusing the gel"
    group = "eat"

    def start(self, npc, ctx):
        if _held(npc):
            return False
        e = _ent(ctx, self.kw.get("item"))
        if e is None:
            return False
        now = ctx.now()
        self.at = (e.pos[0], e.pos[1], e.pos[2])
        self.d = random.uniform(4.0, 7.0)
        npc.vel[0] = npc.vel[2] = 0.0
        g = npc.d.get("hollow_gel")
        if not isinstance(g, dict):
            g = npc.d["hollow_gel"] = {"refused": 0, "ate": 0, "t": -1e9}
        g["refused"] = int(g.get("refused", 0) or 0) + 1
        g["t"] = round(now, 1)
        npc.mind.feel("disgust", 0.35, None, "a bowl of grey gel like frogspawn", None, now)
        H = _H(ctx)
        cm = _cm(npc)
        if H is not None:
            if _can_say(cm, now, EVENT_GAP):
                _say(H, npc, _line(H, "cage.gel_refuse", npc, **_fmt(H, npc, cm)), now=now, cm=cm)
            _think(H, npc, "cage.gel_refuse", now)
        return True

    def step(self, npc, ctx, dt):
        self.t += dt
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "idle"
        if self.t < 1.5:
            npc.look = ("pos", self.at)
        else:
            npc.pose = "arms_crossed"
            npc.look = ("yaw", npc.yaw + 1.3)                 # her back to it
        return "done" if self.t > self.d else "run"


@A.register
class HollowComfort(ROUTE.LegWalk, A.Action):
    """The woman in the next cell (or any captive near) is frightened or grieving: to the bars beside her, a hand through
    them, a few words - and they both hold on a little longer."""
    name = "hollow_comfort"
    label = "comforting another prisoner"
    group = "safety"

    def start(self, npc, ctx):
        if _held(npc):
            return False
        self.other = self.kw.get("other")
        o = (getattr(ctx, "active", None) or {}).get(self.other)
        if o is None or not o.alive:
            return False
        self.d = random.uniform(10.0, 16.0)
        self.next_line = 0.4
        self.lines = 0
        self.helped = False
        if math.dist(o.pos, npc.pos) > 2.2:
            self.go_short(npc, ctx, _cell(o.pos), near=1.6, max_nodes=500)
        _cm(npc)["comfort_t"] = ctx.now()
        return True

    def step(self, npc, ctx, dt):
        self.t += dt
        o = (getattr(ctx, "active", None) or {}).get(self.other)
        if o is None or not o.alive or math.dist(o.pos, npc.pos) > 9.0:
            return "done"
        if _on_way(self):
            r = self.move(npc, ctx, dt)
            if r == "moving" and self.t < 6.0:
                npc.anim = "walk" if self.mover is not None else "idle"
                return "run"
            _halt(self)                                       # as close as the bars let her
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "talk"
        npc.pose = "hands_clasped"
        npc.look = ("ent", self.other)
        npc.yaw = math.atan2(-(o.pos[0] - npc.pos[0]), -(o.pos[2] - npc.pos[2]))
        self.next_line -= dt
        H = _H(ctx)
        if self.next_line <= 0 and self.lines < 2 and H is not None:
            self.next_line = random.uniform(4.0, 6.0)
            self.lines += 1
            now = ctx.now()
            cm = _cm(npc)
            if _can_say(cm, now, EVENT_GAP):
                _say(H, npc, _line(H, "cage.comfort", npc, **_fmt(H, npc, cm)), now=now, cm=cm)
            if not self.helped:
                self.helped = True
                self._help(npc, o, H, now)
        return "done" if self.t > self.d else "run"

    def _help(self, npc, o, H, now):
        om = o.mind
        for k in ("fear", "anxiety", "loneliness"):
            if k in om.emotions:
                om.emotions[k] *= 0.85
        om.feel("hope", 0.12, npc.id, "%s is looking after me" % npc.d.get("first", npc.name), None, now)
        om.adjust(npc.id, like=0.08, trust=0.06, familiarity=0.05)
        ocm = _cm(o)
        ocm["hope"] = min(1.0, _hopev(ocm, 0.4) + 0.05)
        npc.mind.feel("hope", 0.06, o.id, "if I'm brave for her, I'm brave", None, now)
        npc.mind.adjust(o.id, like=0.05, familiarity=0.05)
        try:
            from . import social as SOC
            SOC.comforted(H, npc, o, now)                     # (their tie grows; comfort is a whisper too)
        except Exception:
            errors.report("the Hollow: a comfort given (social)", who=npc.id)
        if not o.body.unconscious and random.random() < 0.6 and _can_say(ocm, now, EVENT_GAP) \
                and not ((o.d.get("ahold") or {}).get("kind") == "berth"):
            _say(H, o, random.choice(COMFORT_REPLY), now=now, cm=ocm)


@A.register
class HollowPace(A.Action):
    """Shut in a pen: from one end to the other and back, again and again - looking for a weak bar, keeping the blood
    moving, not going still."""
    name = "hollow_pace"
    label = "pacing the cage"
    group = "safety"

    def start(self, npc, ctx):
        if _held(npc):
            return False
        H = _H(ctx)
        tk = npc.d.get("taken") or {}
        hive = H.hives.get(tk.get("hive")) if H is not None else None
        pen = _pen(H, hive, npc) if hive is not None else None
        self.cells = [tuple(int(v) for v in c) for c in (pen or {}).get("cells") or () if c]
        if len(self.cells) < 2:
            return False
        self.legs = random.randint(2, 4)
        self.d = random.uniform(20.0, 40.0)
        self.turn = 0.0
        now = ctx.now()
        cm = _cm(npc)
        if random.random() < 0.4 and _can_say(cm, now, LINE_GAP):
            _say(H, npc, _line(H, "cage.pace", npc, **_fmt(H, npc, cm)), now=now, cm=cm)
        return self._next(npc, ctx)

    def _next(self, npc, ctx):
        far = max(self.cells, key=lambda c: math.dist((c[0] + 0.5, c[2] + 0.5), (npc.pos[0], npc.pos[2])))
        return self.go(npc, ctx, far, near=0.5, max_nodes=300)

    def step(self, npc, ctx, dt):
        self.t += dt
        if self.turn > 0:
            self.turn -= dt
            npc.vel[0] = npc.vel[2] = 0.0
            npc.anim = "look_around"
            if self.turn <= 0 and not self._next(npc, ctx):
                return "done"
            return "run"
        r = self.move(npc, ctx, dt)
        npc.anim = "walk" if self.mover is not None else "idle"
        if r in ("arrived", "stuck"):
            self.legs -= 1
            if self.legs <= 0:
                return "done"
            self.turn = random.uniform(0.6, 1.4)              # at the bars: a look, a turn
        return "done" if self.t > self.d else "run"


@A.register
class HollowLieDown(A.Action):
    """Night, the cold, the rain coming in on a surface pen, or no strength left: down on the floor, curled up small to
    keep what warmth she has - asleep if she can."""
    name = "hollow_lie_down"
    label = "curled up on the floor"
    group = "sleep"

    def start(self, npc, ctx):
        if _held(npc):
            return False
        now = ctx.now()
        b = npc.body
        night = bool(getattr(ctx, "is_night", lambda: False)())
        self.asleep = night or b.energy < 0.45
        self.d = random.uniform(120.0, 400.0) if self.asleep else random.uniform(30.0, 70.0)
        npc.vel = [0.0, 0.0, 0.0]
        self._lie(npc)
        H = _H(ctx)
        cm = _cm(npc)
        key = "cage.rain" if self.kw.get("rain") else "cage.night" if night else None
        if key and H is not None and random.random() < 0.5 and _can_say(cm, now, LINE_GAP):
            _say(H, npc, _line(H, key, npc, **_fmt(H, npc, cm)), now=now, cm=cm)
        return True

    def _lie(self, npc):
        if self.asleep:
            npc.sleeping = True
            npc.anim = "sleep"
        else:
            npc.anim = "idle"
            npc.pose = "hug_self"

    def step(self, npc, ctx, dt):
        self.t += dt
        npc.vel[0] = npc.vel[2] = 0.0
        self._lie(npc)
        b = npc.body
        if self.asleep:
            b.energy = min(1.0, b.energy + dt * 0.0025 * float(getattr(ctx, "time_scale", 1.0) or 1.0))
        night = bool(getattr(ctx, "is_night", lambda: False)())
        if (b.energy > 0.75 and not night) or self.t > self.d or b.thirst > 0.85 or b.hunger > 0.9:
            return "done"
        for pc in getattr(npc, "percepts", None) or ():
            if pc.get("kind") == "person" and pc.get("hollow") and pc.get("dist", 99.0) < 3.0:
                return "done"                                 # one of them, right there: awake at once
        return "run"


@A.register
class HollowGrieve(A.Action):
    """Nobody is coming: down on her knees in the cage or a corner of the halls, weeping - for home, for whoever she was."""
    name = "hollow_grieve"
    label = "in despair"
    group = "safety"

    def start(self, npc, ctx):
        if _held(npc):
            return False
        now = ctx.now()
        self.d = random.uniform(15.0, 28.0)
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "despair"
        H = _H(ctx)
        cm = _cm(npc)
        if H is not None and _can_say(cm, now, LINE_GAP):
            keys = ["cage.despair"] if self.kw.get("pen") else []
            key = random.choice(keys + ["despair_general", "home_longing"])
            _say(H, npc, _line(H, key, npc, **_fmt(H, npc, cm)), now=now, cm=cm)
        if H is not None:
            _think(H, npc, "despair", now)
        return True

    def step(self, npc, ctx, dt):
        self.t += dt
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "despair" if self.t < self.d * 0.6 else "cry"
        npc.pose = None
        m = npc.mind
        for k in ("sadness", "grief", "loneliness"):
            if k in m.emotions:
                m.emotions[k] = max(0.0, m.emotions[k] - dt * 0.003)  # (crying is a release, a little)
        return "done" if self.t > self.d else "run"


def _pen(H, hive, n):
    """The pen she is shut in (_pen_at), or None: out of one, or in one that shuts nobody in (_pen_open)."""
    try:
        pen = _pen_at(H, hive, n)
    except Exception:
        return None
    return None if pen is not None and _pen_open(H, pen) else pen


def _pen_at(H, hive, n):
    """The pen she stands in: H.pen_at - or, pressed to its bars, the one she is in on record (her feet are in the bars' own
    cell then, a hand's breadth past the pen's floor; whoever stands outside at them is a body's width farther off)."""
    pen = H.pen_at(hive, n.pos)
    if pen is None:
        was = _her_pen(hive, n)
        if was is not None and any(c and abs(c[1] - n.pos[1]) <= 1.0 and abs(c[0] + 0.5 - n.pos[0]) <= 0.75
                                   and abs(c[2] + 0.5 - n.pos[2]) <= 0.75 for c in was.get("cells") or ()):
            pen = was
    return pen


def _pen_open(H, pen):
    """Does a pen shut nobody in - its seal-door fallen, unlocked or standing open, and none of theirs about it (a Keeper in
    the doorway is no way out)?"""
    door = pen.get("door")
    if not door:
        return False
    try:
        w = H.s.world
        c = tuple(int(v) for v in door)
        if w.get(*c) is None or not way_open(w, [c]):
            return False                                      # (shut - or its chunk not loaded: as the record has it)
        return not any(is_hollow(o) and o.alive and abs(o.pos[1] - c[1]) < 3.0
                       and math.hypot(o.pos[0] - c[0] - 0.5, o.pos[2] - c[2] - 0.5) < PEN_KEPT
                       for o in list(_mgr(H).active.values()))
    except Exception:
        return False


def _her_pen(hive, n):
    """The pen on her record, or the one that has her on its list."""
    tk = n.d.get("taken") or {}
    return next((p for p in hive.get("pens") or () if p.get("id") == tk.get("pen") or n.id in (p.get("occ") or ())), None)


def _left_pen(H, hive, n, cm, now):
    """She walks clear of the pen she was shut in: from here on she is loose in their halls - on record too, so that they
    look for her there, and so that she is free once she is far enough away."""
    tk = n.d["taken"]
    pen = _her_pen(hive, n)
    if pen is not None:
        if any(c and abs(c[1] - n.pos[1]) < 2.0 and math.hypot(c[0] + 0.5 - n.pos[0], c[2] + 0.5 - n.pos[2]) < 1.5
               for c in list(pen.get("cells") or ()) + [pen.get("door")]):
            return
        if n.id in (pen.get("occ") or ()):
            pen["occ"].remove(n.id)
    tk["stage"] = "loose"
    tk.pop("pen", None)
    sm = _mgr(H).index.get(n.id)
    if sm is not None:
        t2 = dict(sm.get("taken") or {"hive": hive["id"]})
        t2["stage"] = "loose"
        t2.pop("pen", None)
        sm["taken"] = t2
        sm.pop("pinned", None)
    w = n.d.get("hollow_where")
    n.mind.feel("hope", 0.3, None, "the cage stood open and I walked out", w, now)
    _remember(n.mind, n.d, now, "hollow", "The cage they kept me in stood open, and I walked out of it", None, _where(n), 0.3, 0.6,
              tags=["hollow", "escape", "pen"])
    cm["hope"] = min(1.0, _hopev(cm) + 0.1)
    try:
        from . import social as SOC
        SOC.on_release(H, hive, n.id, "opened", now)
    except Exception:
        errors.report("the Hollow: out of an open pen (social)", who=n.id)


def _gate_goal(ctx, npc):
    H = _H(ctx)
    if H is None:
        return None
    hive = _hive(H, npc)
    if hive is None or not H.inside(hive, npc.pos, pad=3.0):
        return None
    g = (hive.get("a") or {}).get("gate_in")
    return [int(g[0]), int(g[1]), int(g[2])] if g else None


def _shut_door(w, x, y, z):
    """Does a seal-door of theirs stand shut and locked in this cell?  (Unlocked, or standing open, anybody walks through.)"""
    from . import hooks as HK
    if not HK.hive_door(w, x, y, z):
        return False
    m = w.get_meta(x, y, z)
    return bool(m & B.DOOR_LOCKED) and not m & 4


def _leaf_shut(w, c):
    """... the leaf whose lower half stands at c, in either half of it."""
    return _shut_door(w, c[0], c[1], c[2]) or _shut_door(w, c[0], c[1] + 1, c[2])


def door_leaves(hive, w, x, y, z):
    """The leaves (their lower halves' cells) of the seal-door with one at (x, y, z): as the hive has its doors and its
    gate, else the row of them across the way this one faces."""
    from . import hooks as HK
    a = (hive or {}).get("a") or {}
    for cells in [d.get("cells") for d in a.get("doors") or ()] + [a.get("gate_doors")]:
        if any(c and c[0] == x and c[2] == z and c[1] in (y, y - 1) for c in cells or ()):
            return [tuple(int(v) for v in c) for c in cells if c]
    if not HK.hive_door(w, x, y, z):
        return [(x, y, z)]                                    # (nothing of theirs stands there: the place itself)
    m = w.get_meta(x, y, z)
    if m & 16 and HK.hive_door(w, x, y - 1, z):
        y -= 1
    nx, nz = B.DIRS[m & 3]
    row = [(x, y, z)]
    for sg in (1, -1):
        for k in range(1, 5):
            c = (x + nz * sg * k, y, z + nx * sg * k)
            if not HK.hive_door(w, *c):
                break
            row.append(c)
    return row


def way_open(w, cells):
    """Does one of a door's leaves let anybody through - unlocked, standing open, or gone and nothing in its place?"""
    return any(not _leaf_shut(w, c) and A.nav.node_ok(w, *c) is not None for c in cells)


def _slack_door(hive, x, y, z):
    """The hive's record of the seal-door with a leaf at (x, y, z) when its rams have gone slack - a door the sap holds, and
    its sap gone (the settle's word for it, hive["doors"], or the line itself: social.sap_out) - else None: it holds."""
    from . import social as SOC
    for d in ((hive or {}).get("a") or {}).get("doors") or ():
        if d.get("sap") and any(c and c[0] == x and c[2] == z and c[1] in (y, y - 1) for c in d.get("cells") or ()):
            st = (hive.get("doors") or {}).get(d.get("id"))
            return d if (isinstance(st, dict) and st.get("slack")) or SOC.sap_out(hive) else None
    return None


def _force_open(npc, ctx, hive, d, leaf):
    """A slack door gives: the leaf she is at stands open, its lock gone.  No key opened it, so nobody shuts it behind her
    (once its sap is back, the hive's own round does); the hive has it on record that it was forced."""
    w = ctx.world
    x, y, z = leaf
    for yy in (y, y + 1):
        bid = w.get(x, yy, z)
        if bid and B.SHAPE[bid] == "door":
            w.set(x, yy, z, bid, (w.get_meta(x, yy, z) & ~B.DOOR_LOCKED) | 4, ("npc", npc.id))
    ctx.on_door(x, y, z, True)
    doors = hive.get("doors")
    if not isinstance(doors, dict):
        doors = hive["doors"] = {}
    if not isinstance(doors.get(d["id"]), dict):
        doors[d["id"]] = {}
    doors[d["id"]]["forced"] = round(ctx.now(), 1)
    ROUTE.doors_changed(_H(ctx), hive)


def _door_place(ctx, npc, door):
    """(leaf, spot) of the seal-door at `door`: of its shut leaves the one she can get at - the place before it, on her
    side, free and nearest her - and that place.  (door, None) when there is none."""
    w = ctx.world
    x, y, z = (int(v) for v in door)
    nx, nz = B.DIRS[w.get_meta(x, y, z) & 3]                  # (the way it faces: its leaves stand in a row across it)
    H = _H(ctx)
    leaves = door_leaves(_hive(H, npc) if H is not None else None, w, x, y, z)
    side = 1 if (npc.pos[0] - x - 0.5) * nx + (npc.pos[2] - z - 0.5) * nz >= 0.0 else -1
    taken = {_cell(o.pos) for o in (getattr(ctx, "active", None) or {}).values()
             if o is not npc and o.alive and abs(o.pos[0] - x) < 6.0 and abs(o.pos[2] - z) < 6.0}
    best = None
    for c in leaves:
        q = (c[0] + nx * side, c[1], c[2] + nz * side)
        if q in taken or not _leaf_shut(w, c) or A.nav.node_ok(w, *q) is None:
            continue
        d = math.hypot(q[0] + 0.5 - npc.pos[0], q[2] + 0.5 - npc.pos[2])
        if best is None or d < best[0]:
            best = (d, c, q)
    return (best[1], best[2]) if best is not None else ((x, y, z), None)


def _plan_shut(npc, ctx, pid, at):
    """The way was shut to her (at: the door that held, or the gate): the plan she ran, or one that goes there, is not run
    again for a while - nor by those of it who stood there with her (social.shut)."""
    H = _H(ctx)
    if H is None:
        return
    try:
        from . import social as SOC
        SOC.shut(H, _hive(H, npc), npc.id, ctx.now(), pid=pid, at=at)
    except Exception:
        errors.report("the Hollow: a plan's way found shut", who=npc.id)


def _door_held(npc, ctx, door, pid=None):
    """She has tried a door and it held: she knows now that it opens only for them (None: she found no way through at all).
    Her nerve and her hope pay for it, the gate is no way out for a while (n.d["hollow_gate"]: _candidates), nor is a plan
    that goes there."""
    now = ctx.now()
    cm = _cm(npc)
    cm["gate_n"] = 0
    npc.d["hollow_gate"] = round(now, 1)
    _plan_shut(npc, ctx, pid, door)
    try:
        ctx.captive_try(npc, "door")
    except Exception:
        pass
    npc.mind.feel("fear", 0.15, None, "the doors open only for them" if door is not None else "there is no way through",
                  npc.d.get("hollow_where"), now)
    cm["hope"] = max(0.05, _hopev(cm) - 0.1)
    if door is not None and not npc.d.get("hollow_gate_m"):
        npc.d["hollow_gate_m"] = True
        _remember(npc.mind, npc.d, now, "hollow", "I got to their gate and it would not open - their doors open only for them",
                          None, _where(npc), -0.6, 0.6, tags=["hollow", "escape", "gate"])


class AtDoor(ROUTE.LegWalk):
    """A captive at a seal-door shut to her: up to it - to a leaf of her own when others are at it - and her fists on it,
    or, its rams gone slack for want of sap, her weight against it until it gives.  (HollowEscape, and HollowStayWith
    beside her.)"""
    ARM = 1.25                      # m: near enough to reach it
    FORCE_S = 3.0                   # s: what a slack door takes of one rested woman of ordinary strength
    FORCE_MAX = 25.0                # s: this long against it at most
    slack = False                   # its rams have no strength left in them ...
    pushed = False                  # ... and she has had her hands on it
    said = False                    # she has called out at it

    def _door(self, npc, ctx):
        """The seal-door shut to her that she has come to - the one her route says is hers to force, else the nearest within
        reach (no pen's but the one she stands in: they lead nowhere) - its leaf nearest her (the lower half).  None: a door
        that lets her through by any of its leaves (unlocked, open, broken) is no door."""
        w = ctx.world
        x0, y0, z0 = _cell(npc.pos)
        H = _H(ctx)
        try:
            hive = _hive(H, npc) if H is not None else None
            leg = getattr(self, "leg_cur", None)
            g = ROUTE.graph(H, hive) if leg is not None and leg.kind == "door" and leg.pair else None
            if g is not None:
                near = g.dcells.get(leg.pair[1][len(ROUTE.DOOR_SEG):]) or ()
            else:
                mine = _pen_at(H, hive, npc) if hive is not None else None
                pens = {(p["door"][0], p["door"][1] + k, p["door"][2]) for p in (hive or {}).get("pens") or ()
                        if p.get("door") and p is not mine for k in (0, 1)}
                near = [c for c in ((x0 + dx, y0 + dy, z0 + dz) for dx in range(-3, 4) for dz in range(-3, 4) for dy in (0, 1))
                        if c not in pens and _shut_door(w, *c)]
            for x, y, z in sorted(near, key=lambda c: (abs(c[0] - x0) + abs(c[2] - z0), c)):
                leaves = door_leaves(hive, w, x, y, z)
                if not way_open(w, leaves):
                    return min(leaves, key=lambda c: (abs(c[0] - x) + abs(c[2] - z), c))
        except Exception:
            errors.report("the Hollow: a captive looking at a door", who=npc.id)
        return None

    def _go_up(self, npc, ctx, door):
        """Up to the door: she sets off for her place before it (within arm's length of it already, she stays).  Returns
        the leaf she takes."""
        self.ct = 0.0
        self.up = self.slack = self.pushed = False
        self._doors_keep()
        self.mover = self.search = None
        npc.vel[0] = npc.vel[2] = 0.0
        try:
            leaf, spot = _door_place(ctx, npc, door)
        except Exception:
            errors.report("the Hollow: a captive up to a door", who=npc.id)
            return door
        if spot is not None and math.hypot(leaf[0] + 0.5 - npc.pos[0], leaf[2] + 0.5 - npc.pos[2]) > self.ARM:
            self.up = bool(A.Action.go(self, npc, ctx, spot, near=0.3, run=True, max_nodes=400))
        return leaf

    def _going_up(self, npc, ctx, dt):
        """Is she still on her way up to it?"""
        if not self.up:
            return False
        if A.Action.move(self, npc, ctx, dt) == "moving":
            npc.anim = "run" if self.mover is not None else "idle"
            return True
        self.up = False
        self.mover = self.search = None
        npc.vel[0] = npc.vel[2] = 0.0
        return False

    def _work(self, npc, ctx, door, dt):
        """A moment more at the door (self.ct: how long she has been at it): her fists on it, a blow every 0.8 s - or, slack
        (self.slack), pushed.  True: there is a way through it - it gave to her, or to somebody at it beside her, or one of
        theirs has opened it."""
        w = ctx.world
        H = _H(ctx)
        hive = _hive(H, npc) if H is not None else None
        self.ct += dt
        if way_open(w, door_leaves(hive, w, *door)):
            return True
        npc.vel[0] = npc.vel[2] = 0.0
        npc.yaw = math.atan2(-(door[0] + 0.5 - npc.pos[0]), -(door[2] + 0.5 - npc.pos[2]))
        npc.look = ("pos", (door[0] + 0.5, door[1] + 1.2, door[2] + 0.5))
        d = _slack_door(hive, *door)
        self.slack = d is not None
        if math.hypot(door[0] + 0.5 - npc.pos[0], door[2] + 0.5 - npc.pos[2]) > self.ARM + 0.35:
            npc.anim = "idle"                                   # (no room at it: over the shoulders of those who are)
            return False
        if d is not None:
            return self._push(npc, ctx, hive, d, door, dt)
        npc.anim = "hammer"
        if int(self.ct / 0.8) != int((self.ct - dt) / 0.8):
            ctx.pound(npc, door[0], door[1], door[2], 1.0)
        return False

    def _words(self, npc, ctx, door):
        """At it for half a moment: what she calls out, once."""
        if self.said or self.ct <= 0.5:
            return
        self.said = True
        if door is not None and self.slack:
            H, cm, now = _H(ctx), _cm(npc), ctx.now()
            if H is not None and _can_say(cm, now, EVENT_GAP):
                _say(H, npc, _line(H, "plan.push", npc, **_fmt(H, npc, cm)), shout="help", now=now, cm=cm)
        elif door is not None:
            ctx.shout(npc, random.choice(("It won't open! There's no handle - nothing!", "Open! OPEN! Why won't it open?!",
                                          "It's sealed - it only opens for them!", "Somebody - the door won't open!")), "help")
        else:
            ctx.say(npc, random.choice(("There's no way through... there has to be a way out!", "Which way? Which way is out?",
                                        "Walls. Bone and walls. Where's the way out?")))

    def _long_enough(self, door):
        """Has she been at it as long as she will - her fists on it, or her weight against a slack one?"""
        return self.ct > (self.FORCE_MAX if door is not None and self.slack else 3.5)

    def _saw_door(self, npc, ctx, door):
        """A door she found standing open (the gate's, one of theirs that gave to her): a door rumour she carries, by the
        door itself - true for as long as it lets anybody through."""
        H = _H(ctx)
        hive = _hive(H, npc) if H is not None else None
        if hive is None or door is None:
            return
        try:
            from . import social as SOC
            at = door_leaves(hive, ctx.world, *(int(v) for v in door))[0]
            deck = ROUTE.deck_of(hive, at) if int(hive.get("gen", 1) or 1) >= 2 else 1
            SOC.learn(H, hive, npc.id, "door", at=at, deck=deck, s=0.9, now=ctx.now())
        except Exception:
            errors.report("the Hollow: a door seen open", who=npc.id)

    def _push(self, npc, ctx, hive, d, leaf, dt):
        """Both hands and her weight against a slack door: by her strength, her fear and what she has left in her
        (situation.break_time's measure), and by everyone who is at it with her (the damage is the door's).  True: it has
        given."""
        b = npc.body
        self.pushed = True
        npc.anim = "press"
        power = (0.55 + float(npc.stats.get("strength", 0.5)) * 0.9) * (0.4 + 0.6 * clamp(b.energy)) \
            * (1.0 + float(SIT.state(npc).get("frantic", 0.0) or 0.0) * 0.3)
        b.energy = max(0.0, b.energy - dt * 0.0015)
        if int(self.ct / 1.2) != int((self.ct - dt) / 1.2):
            ctx.pound(npc, leaf[0], leaf[1], leaf[2], 0.5)      # (it grinds a hand's breadth along its track)
        at = next(tuple(int(v) for v in c) for c in d["cells"] if c)
        done = ctx.block_damage(at, dt * power)
        if done < self.FORCE_S:
            return False
        ctx.block_damage(at, -done)
        _force_open(npc, ctx, hive, d, leaf)
        return True


@A.register
class HollowEscape(AtDoor, A.Escape):
    """Loose in a hive: for the gate.  She cannot know that its seal-doors open only to the hive's own sigil until she
    tries them - then she pounds on them, shouts, and her hope falls (the gate is not a way out today).  Outside the
    walls, as anyone escaping: home, or anywhere away from them.  In a v2 hive's decks the way to the gate goes leg by
    leg (route.py), and a seal-door gone slack for want of sap is hers to force (AtDoor); with them all shut she runs to
    the first one between her and the gate - the ramp's foot, the Masks' Stair, a tower's door - and pounds on that
    instead.

    mode "plan" (social.py): the moment a plan waited for - first to the plan's place (the door the rumour named), then on
    for the gate as above (straight for the gate when their place lies behind her already: _behind); the others of the plan
    keep with the one who went first (HollowStayWith).  A door she finds standing open, or that gives to her, she knows (a
    door rumour, for the women she will whisper to if she is caught again)."""
    name = "hollow_escape"
    label = "running for the gate"
    group = "safety"

    def _away(self, npc, ctx):
        plan = self.kw.get("mode") == "plan"
        pgoal = self.kw.get("goal") if plan and not getattr(self, "plan_done", False) else None
        pgoal = [int(v) for v in pgoal] if isinstance(pgoal, (list, tuple)) and len(pgoal) == 3 else None
        if pgoal and self._behind(npc, ctx, pgoal):
            pgoal, self.plan_done = None, True
        goal = pgoal or _gate_goal(ctx, npc)
        self.gate = goal is not None
        if not self.gate:
            return A.Escape._away(self, npc, ctx)
        self.at_plan = bool(pgoal)
        self.mode = "away"
        self.label = "running for the door they planned" if pgoal else "running for the gate"
        self.run = True
        self.phase = "go"
        self.cur = None
        self.mover = self.search = None
        self.said = False
        ok = self._go_for(npc, ctx, goal)
        if ok and plan and not getattr(self, "plan_on", False):
            # (she goes first once her way is found: a start that finds none leaves no leader, and the plan's window closes
            #  with its cause)
            self.plan_on = True
            self._plan_started(npc, ctx, bool(pgoal))
        return ok

    def _behind(self, npc, ctx, place):
        """Does the place they planned lie behind her - does the way from it to the gate lead past where she stands (she has
        come through it already, or was let out beyond it)?  Then it is straight on.  (A v2 hive's decks, by the lengths of
        the halls between, doors or no doors.)"""
        H = _H(ctx)
        hive = _hive(H, npc) if H is not None else None
        gate = _gate_goal(ctx, npc)
        if hive is None or gate is None or int(hive.get("gen", 1) or 1) < 2:
            return False
        try:
            def far(a, b):
                t = ROUTE.route_time(H, hive, a, b, who=ROUTE.KEEPER)
                if t is None and not ROUTE.deck_of(hive, a) and not ROUTE.deck_of(hive, b):
                    t = math.dist(a, b) * 1.1 / ROUTE.WALK_MPS    # (both on the surface: no route of the decks')
                return t
            back, on, whole = far(place, npc.pos), far(npc.pos, gate), far(place, gate)
            return None not in (back, on, whole) and back > 3.0 and back + on <= whole * 1.15 + 2.0
        except Exception:
            errors.report("the Hollow: a captive's way out", who=npc.id)
            return False

    def _go_for(self, npc, ctx, goal):
        """On her way to goal (the plan's door or the gate): leg by leg through a v2 hive's decks, else a plain walk."""
        H = _H(ctx)
        hive = _hive(H, npc) if H is not None else None
        if hive is not None and int(hive.get("gen", 1) or 1) >= 2:
            try:
                way = ROUTE.plan_route(H, hive, npc.pos, goal, who=ROUTE.CAPTIVE, near=1.5, first_nodes=6000)
                if way is None and ROUTE.deck_of(hive, npc.pos) >= 1:      # (on the surface: her own search, as v1)
                    nd = ROUTE.nearest_door(H, hive, npc.pos, ROUTE.CAPTIVE, to=goal)
                    if nd is not None:
                        return self.go_route(npc, ctx, list(nd[0]), near=1.2, run=True, who=ROUTE.CAPTIVE, fallback_nodes=6000)
            except Exception:
                errors.report("the Hollow: a captive's way out", who=npc.id)
            return self.go_route(npc, ctx, goal, near=1.5, run=True, who=ROUTE.CAPTIVE, fallback_nodes=6000)
        return self.go(npc, ctx, goal, near=1.5, run=True, max_nodes=6000)

    def step(self, npc, ctx, dt):
        if not getattr(self, "gate", False):
            return A.Escape.step(self, npc, ctx, dt)
        self.t += dt
        if self.phase == "go":
            r = self.move(npc, ctx, dt)
            npc.anim = "run" if self.mover is not None else "idle"
            lh = getattr(self, "leg_hive", None)
            if r == "stuck" and lh and getattr(self, "replans", 0) < 2 and ROUTE.deck_of(lh[1], npc.pos) >= 1:
                # (a v2 hive: one of her route's thirty legs lost - someone in a doorway, a search cut short - is no
                # reason to stop and look round where she stands: the way planned again from here, twice at most)
                self.replans = getattr(self, "replans", 0) + 1
                if self._away(npc, ctx) and self.gate:
                    return "run"
            if r in ("arrived", "stuck", "door", "capsule"):
                self.phase = "door"
                self.ct = 0.0
                self.up = False
                npc.vel[0] = npc.vel[2] = 0.0
                self.door = self._door(npc, ctx)
                if getattr(self, "at_plan", False) and r == "arrived":
                    # (the plan's place reached: on for the gate if nothing is shut there - or at it)
                    self.plan_done = True
                    if self.door is None:
                        self._saw_place(npc, ctx)
                        self.phase = "go"
                        return "run" if self._away(npc, ctx) else "done"
                if self.door is None and not self._sealed(npc, ctx):
                    # the gate stands open: out, then on as anyone escaping does - and she knows it stood open
                    self._saw_door(npc, ctx, next((c for c in ((_hive(_H(ctx), npc) or {}).get("a") or {}).get("gate_doors")
                                                   or () if c), None))
                    self.gate = False
                    return "run" if A.Escape._away(self, npc, ctx) else "done"
                if self.door is not None:
                    self.door = self._go_up(npc, ctx, self.door)
            return "run" if self.t < 240.0 else "done"
        return self._try_door(npc, ctx, dt)

    def _sealed(self, npc, ctx):
        """Is the gate shut to her?  (Broken, unlocked, standing open, or never there: the way out is open.)  Below a v2
        hive's surface, a seal-door shut between her and the gate holds her whatever the gate does."""
        H = _H(ctx)
        hive = _hive(H, npc) if H is not None else None
        if hive is not None and int(hive.get("gen", 1) or 1) >= 2 and ROUTE.deck_of(hive, npc.pos) >= 1:
            try:
                goal = _gate_goal(ctx, npc)
                if goal is not None and ROUTE.graph(H, hive) is not None and \
                        ROUTE.plan_route(H, hive, npc.pos, goal, who=ROUTE.CAPTIVE, near=1.5) is None:
                    return True
            except Exception:
                errors.report("the Hollow: a captive's way out", who=npc.id)
        cells = [tuple(int(v) for v in c) for c in ((hive or {}).get("a") or {}).get("gate_doors") or () if c]
        if any(_leaf_shut(ctx.world, c) for c in cells) and not way_open(ctx.world, cells):
            return True
        return hive is None

    def start(self, npc, ctx):
        if _held(npc):
            return False
        self.tried = False
        return A.Escape.start(self, npc, ctx)

    def stop(self, npc, ctx):
        if getattr(self, "gate", False) and not getattr(self, "tried", False):
            # turned back again before ever reaching the doors: after a few of those she knows they guard the gate
            cm = _cm(npc)
            cm["gate_n"] = cm.get("gate_n", 0) + 1
            if cm["gate_n"] >= 3:
                cm["gate_n"] = 0
                npc.d["hollow_gate"] = round(ctx.now(), 1)
                npc.mind.think(ctx.now(), "They guard the gate. There has to be another way out.")
                _plan_shut(npc, ctx, self.kw.get("plan"), _gate_goal(ctx, npc))
        super().stop(npc, ctx)

    def _plan_started(self, npc, ctx, words=True):
        """She goes first (or with them): the plan's leader if nobody went before her, and the words of it (not when she is
        under way already, their door behind her)."""
        H = _H(ctx)
        if H is None:
            return
        try:
            from . import social as SOC
            SOC.started(H, _hive(H, npc), self.kw.get("plan"), npc.id, ctx.now())
        except Exception:
            errors.report("the Hollow: a plan begun", who=npc.id)
        if not words:
            return
        cm = _cm(npc)
        now = ctx.now()
        if _can_say(cm, now, EVENT_GAP):
            _say(H, npc, _line(H, "plan.go", npc, **_fmt(H, npc, cm)), shout="help", now=now, cm=cm)
        _think(H, npc, "plan.go", now)

    def _saw_place(self, npc, ctx):
        """The place their plan named, and nothing shut there: what they went by was true."""
        H = _H(ctx)
        hive = _hive(H, npc) if H is not None else None
        if hive is None:
            return
        try:
            from . import social as SOC
            SOC.proved(H, hive, self.kw.get("plan"), npc.id, ctx.now())
        except Exception:
            errors.report("the Hollow: a plan's place found open", who=npc.id)

    def _through(self, npc, ctx):
        """The door lets her through: on along the way she was on, or the way planned again from here."""
        self._saw_door(npc, ctx, self.door)
        if self.pushed:
            _think(_H(ctx), npc, "plan.push", ctx.now())
        self.phase = "go"
        self.door = None
        self.said = False
        leg = getattr(self, "leg_cur", None)
        if leg is not None and leg.kind == "door" and self.next_leg(npc, ctx):
            return True
        return bool(self._away(npc, ctx))

    def _try_door(self, npc, ctx, dt):
        door = getattr(self, "door", None)
        if door is not None and self._going_up(npc, ctx, dt):
            return "run"
        if door is None:
            self.ct += dt
            npc.vel[0] = npc.vel[2] = 0.0
            npc.anim = "look_around"
        elif self._work(npc, ctx, door, dt):
            return "run" if self._through(npc, ctx) else "done"
        self._words(npc, ctx, door)
        if self._long_enough(door):
            self.tried = True
            _door_held(npc, ctx, door, self.kw.get("plan"))
            return "done"
        return "run"


@A.register
class HollowStayWith(AtDoor, A.Action):
    """With the one who went first - the leader of their plan, or another captive making her escape: after her on her own
    feet, along the way she has seen her go, running while she runs, close beside her when she stops; at a door shut to them
    she is at it with her, her fists beside hers, or her weight - and at one that has shut between them, by herself.  She
    loses her (nobody is ever set down beside anybody) when there is no way after her or she is too far off, and then goes
    her own way."""
    name = "hollow_stay_with"
    label = "keeping with her"
    group = "safety"

    def start(self, npc, ctx):
        o = None if _held(npc) else self._other(npc, ctx)
        if o is None:
            return False
        self.trail = [_cell(o.pos)]                           # (the way the other goes, cell by cell, from where she is now)
        self.along = False                                    # (she is on it - else on her way to where it begins)
        self.cell = None                                      # (hers when she last looked for it)
        self.nowhere = 0                                      # (ways looked for that took her nowhere, one after another)
        self.from_ = None                                     # (where she stood when the bit of the way she is on began)
        self.wait = 0.0
        self.door = None
        self.alone = False                                    # (at a door that has shut between them)
        self.up = False
        self.ct = 0.0
        return True

    def _other(self, npc, ctx):
        """The one she keeps with, while she is on her own feet and out (None: taken again, fallen, gone)."""
        o = (getattr(ctx, "active", None) or {}).get(self.kw.get("target"))
        if o is None or o is npc or not o.alive or _held(o) or o.d.get("display") or o.body.unconscious \
                or getattr(o, "sleeping", False):
            return None
        if (o.d.get("taken") or {}).get("stage") == "pen":
            H = _H(ctx)
            hive = _hive(H, o) if H is not None else None
            if hive is None or _pen(H, hive, o) is not None:
                return None                                   # (shut in again - not on her way out through a door that fell)
        return o

    def step(self, npc, ctx, dt):
        self.t += dt
        o = None if _held(npc) else self._other(npc, ctx)
        if o is None or self.t > float(self.kw.get("until") or STAY_S):
            return "done"
        d = math.dist(o.pos, npc.pos)
        if d > STAY_LOST:
            return "fail"
        npc.look = ("ent", o.id)
        at = _cell(o.pos)
        if at != self.trail[-1]:
            self.trail.append(at)
            del self.trail[:-TRAIL_MAX]
        r = self._at_door(npc, ctx, dt, o)
        if r is not None:
            return r
        going = _on_way(self)
        if d <= STAY_R + (0.0 if going else 0.8) and abs(o.pos[1] - npc.pos[1]) <= 1.6:
            _halt(self)
            k = self._upon(npc)
            self.trail = self.trail[k:] if k is not None else [at]    # (what is left of it lies between them)
            self.nowhere = 0
            self.wait = 0.0
            return self._stand(npc)
        if self.wait > 0.0:                                   # (she looks after her a moment before she tries again)
            self.wait -= dt
            return self._stand(npc)
        hurry = d > 4.0 or math.hypot(o.vel[0], o.vel[2]) > 1.8
        r = self.move(npc, ctx, dt) if going else "arrived"
        if r == "moving":
            c = _cell(npc.pos)
            if c != self.cell:
                self.cell = c
                if self._upon(npc) if not self.along else self._nearly(ctx):
                    self._on(npc, ctx, hurry)                 # (come upon the way she went, or near the end of a bit of it: on)
        elif r == "arrived" and (not going or math.dist(self.from_, npc.pos) >= 0.7
                                 or (not self.along and self._upon(npc) is not None)):
            self.nowhere = 0 if going else self.nowhere
            if not self._on(npc, ctx, hurry):
                self._lost_way()
        elif r == "door":
            self._go_at(npc, ctx, self._door(npc, ctx))       # (slack, on the way to where she saw her: hers to force)
        else:
            self._lost_way()                                  # (as near as the way goes, or none at all)
        if self.nowhere >= STAY_TRIES:
            return "fail"
        if self.mover is None and self.door is None:
            return self._stand(npc)
        npc.anim = "run" if self.run else "walk"
        return "run"

    def _stand(self, npc):
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "idle"
        return "run"

    def _lost_way(self):
        self.nowhere += 1
        self.wait = 1.0
        _halt(self)

    def _upon(self, npc):
        """The last cell of the way the other went that she stands by (its place in self.trail), or None."""
        x, y, z = npc.pos
        return next((k for k in range(len(self.trail) - 1, -1, -1) if abs(self.trail[k][0] + 0.5 - x) <= 1.3
                     and abs(self.trail[k][2] + 0.5 - z) <= 1.3 and abs(self.trail[k][1] - y) <= 1.1), None)

    def _nearly(self, ctx):
        """Is she near the end of the bit she is on, the other gone on from there?  (The next one is looked for while she
        still walks: she does not stop at every few steps.)"""
        m = self.mover
        return m is not None and self.search is None and len(m.path) - m.i <= 3 and self.goal != self.trail[-1]

    def _on(self, npc, ctx, hurry):
        """The next bit of her way: along the way the other went, once she is by it - she has just seen her walk it -, a few
        cells at a time; until then to where it begins, as the halls go.  Where a door of theirs has shut across it, up to
        that.  False: no way."""
        self.from_ = list(npc.pos)
        k = self._upon(npc)
        self.along = k is not None
        if k is None:
            return self.go_short(npc, ctx, self.trail[0], near=1.0, run=hurry, max_nodes=3000, who=ROUTE.CAPTIVE)
        del self.trail[:k]
        bit = self.trail[:TRAIL_STEP + 1]
        w = ctx.world
        H = _H(ctx)
        hive = _hive(H, npc) if H is not None else None
        for c in bit:
            if _leaf_shut(w, c) and not way_open(w, door_leaves(hive, w, *c)):
                self._go_at(npc, ctx, c)
                return True
        return self.go(npc, ctx, bit[-1], near=1.2 if len(bit) == len(self.trail) else 0.6, run=hurry, max_nodes=400)

    def _go_at(self, npc, ctx, door):
        """A door shut between them: up to it, by herself."""
        _halt(self)
        self.said = False
        self.alone = door is not None
        self.door = self._go_up(npc, ctx, door) if door is not None else None
        if door is None:
            self._lost_way()

    def _at_door(self, npc, ctx, dt, o):
        """The one she is with stands at a door that will not open: up to it beside her, her own fists on it too - and when
        the other gives it up, she knows as much of it as she does.  Or one has shut between them: at it by herself, until
        it gives, or holds.  None: nothing of the kind."""
        if not self.alone:
            her = getattr((getattr(ctx, "brains", None) or {}).get(o.id), "current", None)
            door = getattr(her, "door", None) if isinstance(her, HollowEscape) and her.phase == "door" else None
            if door is None:
                return self._left_door(npc, ctx, o) if self.door is not None else None
            if self.door is None:
                if math.hypot(door[0] + 0.5 - npc.pos[0], door[2] + 0.5 - npc.pos[2]) > 4.5 or abs(door[1] - npc.pos[1]) > 2.0:
                    return None                               # (not there yet: after her)
                _halt(self)
                self.door = self._go_up(npc, ctx, door)
        if self._going_up(npc, ctx, dt):
            return "run"
        gave = self._work(npc, ctx, self.door, dt)
        if not self.alone:
            return "run"                                      # (it gives to one of them: the other is through it first)
        door = self.door
        if gave:
            if self.pushed:
                self._saw_door(npc, ctx, door)
            self.alone, self.door = False, None               # (through it, and on the way she went)
            return "run"
        self._words(npc, ctx, door)
        if self._long_enough(door):
            self.alone, self.door = False, None
            _door_held(npc, ctx, door, self.kw.get("plan"))
            return "fail"
        return "run"

    def _left_door(self, npc, ctx, o):
        """The other is at their door no longer.  None: on after her."""
        was, self.door, self.up = self.door, None, False
        _halt(self)
        H = _H(ctx)
        if way_open(ctx.world, door_leaves(_hive(H, npc) if H is not None else None, ctx.world, *was)):
            if self.pushed:
                self._saw_door(npc, ctx, was)                 # (it gave to the two of them: she knows it for one that does)
            return None                                       # (on with her)
        saw = ctx.now() - float(o.d.get("hollow_gate", -1e9) or -1e9) < 3.0
        if self.ct < 1.5 and not saw:
            return None                                       # (she had hardly laid a hand on it, and something else drew the
            #                                                   other off: on with her)
        _door_held(npc, ctx, was, self.kw.get("plan"))        # (it held under her own fists, or she saw her give it up)
        return "done"


@A.register
class HollowFlee(ROUTE.LegWalk, A.Flee):
    """Away from one of them, loose in its hive: straight away from it as far as the halls allow (her home is a long way
    off), crying out the way a captive does - nobody down here calls for the guards."""
    name = "hollow_flee"
    label = "running from one of them"

    def start(self, npc, ctx):
        if _held(npc):
            return False
        self.threat = self.kw.get("threat")
        tp = ctx.known_pos(npc, self.threat, 30.0) or ctx.entity_pos(self.threat) if self.threat else None
        if tp is None:
            return False
        c = A.feet_cell(npc)
        dx, dz = npc.pos[0] - tp[0], npc.pos[2] - tp[2]
        d = math.hypot(dx, dz) or 1.0
        goal = A.nav.nearest_standable(ctx.world, int(c[0] + dx / d * 16), c[1], int(c[2] + dz / d * 16), 4)
        H = _H(ctx)
        if H is not None:
            cm = _cm(npc)
            now = ctx.now()
            if _can_say(cm, now, EVENT_GAP):
                _say(H, npc, _line(H, "alien_near", npc, cat="afraid", **_fmt(H, npc, cm)), shout="scream", now=now, cm=cm)
        ok = bool(goal) and self.go_short(npc, ctx, goal, near=1.5, run=True, max_nodes=2000)
        if not ok:
            npc.d["flee_fail"] = ctx.now()                    # cornered (ai/situation.py)
        return ok


@A.register
class HollowHail(ROUTE.LegWalk, A.Action):
    """Someone from outside, here in the hive: to them (as far as the bars and the halls let her), begging them to get
    her out - quietly if one of the Hollow is near, shouting if they are far."""
    name = "hollow_hail"
    label = "begging someone for help"
    group = "safety"

    def start(self, npc, ctx):
        if _held(npc):
            return False
        self.who = self.kw.get("target")
        p = ctx.known_pos(npc, self.who, 10.0) if self.who else None
        if p is None:
            p = ctx.entity_pos(self.who) if self.who else None
        if p is None:
            return False
        self.d = random.uniform(10.0, 16.0)
        self.next_line = 0.2
        self.n_lines = 0
        if math.dist(p, npc.pos) > 3.5:
            self.go_short(npc, ctx, _cell(p), near=2.5, max_nodes=900)
        return True

    def stop(self, npc, ctx):
        _cm(npc)["hail_t"] = ctx.now()
        super().stop(npc, ctx)

    def step(self, npc, ctx, dt):
        self.t += dt
        p = ctx.entity_pos(self.who)
        if p is None or math.dist(p, npc.pos) > 40.0:
            return "done"
        if _on_way(self):
            r = self.move(npc, ctx, dt)
            if r == "moving" and math.dist(p, npc.pos) > 3.0:
                npc.anim = "run" if self.mover is not None else "idle"
            else:
                _halt(self)                                   # there, or as close as the bars let her
        if self.mover is None and self.search is None:
            npc.vel[0] = npc.vel[2] = 0.0
        dd = math.dist(p, npc.pos)
        npc.look = ("ent", self.who)
        if not _on_way(self):
            npc.yaw = math.atan2(-(p[0] - npc.pos[0]), -(p[2] - npc.pos[2]))
            npc.anim = "pray" if dd < 4.0 else "idle"
            npc.pose = None if dd < 4.0 else "wave"
        self.next_line -= dt
        H = _H(ctx)
        if self.next_line <= 0 and H is not None:
            self.next_line = random.uniform(4.0, 6.0)
            now = ctx.now()
            cm = _cm(npc)
            if _can_say(cm, now, EVENT_GAP):
                key = "rescuer_seen" if self.n_lines == 0 else "rescuer_plea"
                self.n_lines += 1
                fmt = _fmt(H, npc, cm)
                nm = _name(H, self.who)
                if nm:
                    fmt["name"] = nm
                _say(H, npc, _line(H, key, npc, **fmt), shout=("help" if dd > 6.0 else None), now=now, cm=cm)
                npc.mind.feel("hope", 0.15, self.who, "someone from outside is here", None, now)
        return "done" if self.t > self.d else "run"


# ====================================================================== at import: the factory kinds' tables and words
def _load_all():
    """Each kind's tables on their own: one that fails costs only itself."""
    from . import kindspec as KS
    for k in KS.SPECS:
        try:
            load_minds((k,))
        except Exception as e:
            why = "%s: %s" % (type(e).__name__, e)
            errors.note(("mind", k, why), "[hollow] the kind %r goes without its own mind (its row's MindSpec): %s" % (k, why))
    _cl()                                                     # (here, so that every later import finds the lines loaded)
    _each_kind(load_klines)


_load_all()
