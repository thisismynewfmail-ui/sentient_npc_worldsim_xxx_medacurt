"""What other people do about somebody who has been hurt, once whoever did it has done with them.

Nobody gets over a blow alone here unless there is nobody about.  Whoever sees somebody on the ground, bleeding, or holding an
arm that has just had a current through it goes to them, if they are the kind who would: family and friends first, the kind, a
priest, a guard, and a doctor before any of them.  They ask, look at it, press on it, bind it, rub some warmth back into it, give
them a hand up, hear what happened and who did it, and stay a moment.  Some will not have it: they have just been hurt, and do not
want to be touched.  Nobody goes near while whoever did it still stands there with the thing in their hand, but the brave and
those who love them.

A guard who comes running to a scream looks for whoever has something in their hand, and has them put it away; then for whoever
was hurt, and asks; then for whoever saw it.  What they are told they act on (ai/law.py).  When it is more than a neighbour can
do anything about, somebody shouts for a doctor, and a doctor who hears it comes, and whoever was at it makes room.  The dead are
knelt down by and felt for a pulse, and stood over a moment.

    need(mgr, v, now)          what is the matter with somebody, as anybody can see it, or None
    care(mgr, n, vid, how)     how far this one would put themselves out for them
    candidates(mgr, n, add)    (ai/brain.py) somebody here needs seeing to
    come(mgr, n, act, dt)      (ai/actions.py Investigate) on the way to a noise, and there: who is it?
    Aid, Tended                the two sides of it
    treat(...)                 what it does for them, in the body and in the mind

The Hollow are nobody this is for, nor is anyone held in one of their devices or in a Display Stand.  A child does not tend
anybody: a child whose mother lies there kneels by her, cries, and calls for somebody.
"""
import math
import random

from ..core.rng import clamp
from ..items import weapongen as WG
from ..life import anatomy as AN
from . import actions as A
from . import gunpoint as GP
from . import handling as HD
from . import nav
from . import perception as P
from . import society as SOCIETY
from . import trauma as TR
from . import gunpoint_lines as GL

UNIFORM = GP.UNIFORM
MEDIC = ("doctor", "nurse", "medic", "surgeon", "healer")
ADULT = 14                                              # (younger than that: nobody's nurse)
LONG = 150.0                                            # for how long after a blow it is anybody's business (s)
# what a blow of that kind leaves behind, as far as whoever looks at it is concerned
SORT = {"bullet_lo": "shot", "bullet_hi": "shot", "pellet": "shot", "kinetic": "shot", "pierce": "cut", "cut": "cut", "chop": "cut", "bite": "cut",
        "whip": "whip", "shock": "shock", "neural": "neural", "burn": "burn", "plasma": "burn", "cryo": "cold", "toxin": "toxin",
        "blunt": "blow", "fist": "blow", "fall": "blow"}
SPOT = {"head": "head", "neck": "neck", "chest": "chest", "back": "back", "abdomen": "stomach", "pelvis": "hip", "buttocks": "hip", "l_upper_arm": "arm",
        "r_upper_arm": "arm", "l_forearm": "arm", "r_forearm": "arm", "l_hand": "hand", "r_hand": "hand", "l_thigh": "leg", "r_thigh": "leg",
        "l_shin": "leg", "r_shin": "leg", "l_foot": "foot", "r_foot": "foot"}

GL.LINES.update({
    # ---- what is hurt inside, and who can do something about it (life/anatomy.py)
    # (on the ground, wide awake: the legs do nothing)
    "h_legs": {"any": ["I can't feel my legs!", "My legs! Why won't my legs move?", "Somebody! I can't get up!", "I can't move them! Help me!", "Don't leave me lying here! Please!"],
               "kid": ["My legs are gone to sleep! They won't wake up!", "I can't get up! I can't get up!"], "old": ["My legs... I've no legs under me. Somebody!"],
               "proud": ["I... I can't stand. Somebody. Please."], "uniform": ["Man down! I can't feel my legs!"]},
    "h_ill": {"any": ["Help me... somebody...", "Something's wrong inside...", "I'm so cold. Why am I so cold?", "Please... a doctor...", "It won't stop."],
              "kid": ["It hurts inside!", "I feel all funny..."], "old": ["This is it, then, is it? Somebody...", "Fetch a doctor, would you. Quick, now."], "pious": ["Watch over me. Please. Not yet."]},
    # (with somebody beside them)
    "h_by": {"any": ["Don't go. Don't go away.", "Is it bad? Tell me it isn't bad.", "Am I dying?", "Talk to me. Say something. Anything.", "I'm cold."],
             "legs": ["I can't feel them. I can't feel them at all.", "Will I walk again?", "Pinch it. Go on. ... Nothing."], "kid": ["Don't go away.", "Is it bad?"],
             "kin": ["{who}... I'm sorry. I'm so sorry.", "Stay here, {who}."], "proud": ["Don't look at me like that."]},
    # (on their way to a doctor; and there)
    "s_off": {"any": ["I need a doctor.", "Doctor. I have to get to the doctor.", "Just as far as the doctor. One foot. Then the other."], "rough": ["Damn it. Doctor. Now."]},
    "s_doc": {"any": ["Doctor! Help me!", "Doctor... I need you to look at this.", "Doctor! Have you got a minute? I'm bleeding to death."],
              "shot": ["Doctor! I've been shot!", "Doctor - it went right in. It's still in there."], "cut": ["Doctor! They cut me!", "It's deep, doctor. It's really deep."],
              "blow": ["Doctor, something's broken. I felt it go.", "Doctor... I can't see straight."], "proud": ["Doctor. I would not trouble you for nothing."],
              "rough": ["Hey! Doctor! Over here!"], "calm": ["Doctor? I think I ought to sit down."]},
    # (what a doctor says it is)
    "a_in": {"lungs": ["The lung's gone down. Sit up. Small breaths. Small ones.", "Hear that? It's sucking air. I need to seal it."],
             "heart": ["That's the heart. Nobody talk to me.", "The pulse is all over the place. Hold on. Hold on."],
             "brain": ["Look at me. Follow my finger. ... No.", "One pupil's wide. That's pressure. I have to let it out."],
             "throat": ["Don't talk. It's the windpipe. Breathe slowly.", "Head back. I have to keep this open."],
             "spine": ["Don't move. Can you feel this? And this? ... No.", "Nobody lift them! It's the back."],
             "liver": ["The belly's hard as a board. They're bleeding inside.", "That's the liver. It bleeds like nothing else."],
             "gut": ["It's been through the bowel. I can smell it.", "Nothing to eat, nothing to drink. Do you hear me?"],
             "bleeding": ["White as a sheet, and hardly any blood on the floor. It's inside.", "The pulse is running away from me. It's bleeding in there."],
             "eyes": ["Don't touch it. Don't rub it. Let me see.", "Close the other one. How many fingers?"],
             "knock": ["Follow my finger. ... And the other way. ... Hm.", "What day is it? ... No. Try again."],
             "jaw": ["That's the jaw. Don't talk. Nod.", "Don't open it. I can see from here."]},
    "a_in_done": {"lungs": ["There. Hear that? That's you, breathing.", "It's sealed. It'll come up again by itself."],
                  "heart": ["It's beating. Don't ask me how.", "Still going. Stubborn thing."],
                  "brain": ["I've let the pressure off. Now we wait.", "No sleeping alone tonight. Somebody wakes them every hour."],
                  "throat": ["There. And no talking for three days. That's an order."],
                  "spine": ["It's swollen, not cut. The legs will come back. Not today.", "You'll walk. Slowly. Ask me again tomorrow."],
                  "liver": ["Tied off. You'll be white as milk for a week.", "It's stopped. You were lucky it's a big one."],
                  "gut": ["Sewn up. If there's a fever tomorrow, you come to me. Tomorrow, not the day after."],
                  "bleeding": ["Tied off. There. Your colour's coming back.", "Found it. It's stopped."],
                  "eyes": ["Keep the patch on. We'll see what it sees next week."],
                  "knock": ["A knock on the brain. Dark room, no work, no drink.", "You'll be sick, and you'll be cross. Both will pass."],
                  "jaw": ["Tied up. It's soup for a month, I'm afraid."]},
    # (somebody else has done what they can, and it is not enough)
    "a_notme": {"any": ["That's all I can do. It's inside. We need a doctor!", "Why are they so white? There's hardly any blood! Get a doctor!", "This isn't something I can tie up. Doctor! We need a doctor!"],
                "kin": ["{who}'s getting worse! Somebody get a doctor!"], "uniform": ["Doctor! On the double!"]},
    "a_lie": {"any": ["Don't. Don't try to stand.", "Lie still. Just lie still.", "You stay down there. I've got you.", "Don't move your back. Look at me."], "medic": ["You don't move until I say so. Not a finger."]},
    # ---- on the way
    "a_coming": {"any": ["Hold on! I'm coming!", "Stay there! Don't move!", "I've got you! Hold on!", "Somebody's hurt!"],
                 "medic": ["Let me through! I'm a doctor!", "Doctor coming through!", "I'm a doctor! I'm on my way!"], "uniform": ["Stay where you are! I'm coming to you!"],
                 "lying": ["Stay down! I'm coming to you!", "Don't get up! Don't move!", "Somebody's down!"], "lying_medic": ["Don't move them! I'm on my way!", "Nobody move them! I'm a doctor!"],
                 "kin": ["{who}! {who}, I'm coming!", "No, no, no - {who}!"], "friend": ["{who}! Hold on!"], "teen": ["Oh no. Oh no. Hang on!"]},
    "a_wait": {"any": ["Wait! You're hurt!", "Come back! Let me look at it!", "I only want to help!", "It's all right! They've gone!"], "bleed": ["Stop - you're bleeding!", "You're leaving a trail! Stop!"],
               "medic": ["Stop! I'm a doctor! Let me see that!"], "kin": ["{who}! It's me! Stop!"], "friend": ["{who}, wait! It's only me!"]},
    # ---- there
    "a_out": {"any": ["Can you hear me? Hey! Can you hear me?", "Wake up. Come on, wake up.", "They're breathing. They're still breathing.", "Open your eyes. Look at me."],
              "medic": ["Out cold. Breathing. Good.", "Pupils... yes. Still in there."], "uniform": ["Come on, up. Open your eyes."], "kin": ["{who}? {who}, please. Please.", "Don't you do this to me, {who}."],
              "friend": ["{who}! Come on, {who}!"], "pious": ["Not today. Please, not today."], "anxious": ["Oh, I don't know what to do. I don't know what to do."], "teen": ["Are they... they're not...?"]},
    "a_down": {"any": ["Don't get up yet. Let me look.", "Easy. Stay down a moment.", "Easy, easy. Can you move your legs?", "Did you hit your head?"],
               "medic": ["Lie still. I'll tell you when.", "Nothing sudden. Lie still."], "kin": ["{who}! Are you all right? Say something!"], "uniform": ["Stay down. You're safe now."],
               "old": ["Slowly, slowly. The ground's not going anywhere."]},
    "a_look": {"any": ["Let me see that.", "Hold still. Let me look.", "Are you all right?", "You're hurt. Show me.", "Where did it get you?"],
               "medic": ["Right. Let's have a look at you.", "Sit still, please. I'm a doctor."], "kin": ["{who}! Show me. Show me!", "What have they done to you?"],
               "friend": ["{who}, let me see it.", "Hey. Hey. Look at me. Where is it?"], "uniform": ["Let me see. Are you badly hurt?"], "old": ["Come here, dear. Let an old hand look at that."],
               "anxious": ["Oh dear. Oh dear, that's... let me see."], "rough": ["That looks nasty. Hold still."], "teen": ["Whoa. Are you okay?"],
               "shock": ["Your hair's standing on end. Hold still.", "You're still twitching. Easy."], "burn": ["That's burnt. Don't touch it."], "shot": ["You've been shot. All right. All right."]},
    "a_let": {"any": ["Here. Let me do that.", "You can't tie that with one hand. Here.", "Give me the end of it.", "Let me."]},
    # ---- at it
    "a_tend": {"any": ["Nearly there.", "Hold still.", "You're doing fine.", "Almost done."],
               "shot": ["Keep the pressure on it.", "It's gone right through. That's good. That's... good.", "Breathe. In, and out.", "I can feel it in there. Don't look."],
               "cut": ["It's not as deep as it looks.", "This will sting.", "That wants a clean cloth on it.", "Just a bit tighter. There."],
               "whip": ["Who does that to a person?", "That will smart for days.", "Don't let it dry to your shirt."],
               "shock": ["It's only the current leaving you. Breathe.", "It'll stop shaking in a minute. It will.", "You smell like a blown fuse.", "Squeeze my fingers. Good. Again."],
               "neural": ["Look at me. How many fingers?", "Say your name. Go on, say it.", "It's in your head, not in your bones. It passes."],
               "burn": ["Let the air get to it.", "Don't pick at it. Whatever you do.", "I wish I had some cold water.", "It looks worse than it is. I think."],
               "cold": ["You're like ice. Give me your hands.", "Keep moving. Rub it. Like this.", "Come on, get some blood back in there."],
               "toxin": ["Spit it out. Don't swallow.", "Don't rub your eyes.", "It's on your clothes. Don't touch it."],
               "blow": ["Can you move it?", "Nothing broken, I think.", "That's going to be a fine colour tomorrow.", "Follow my finger."],
               "broken": ["It's broken. Don't move it.", "Keep it straight. Bite on something if you have to.", "This needs a splint."]},
    "a_tend_out": {"any": ["Still breathing. Good.", "Let me get something under your head.", "No blood from the ears. That's something.", "Come on. Come back."],
                   "medic": ["Airway's clear. Good.", "Nobody move them until I say so."], "cold": ["They're like ice. Rub their hands."], "shock": ["Their heart's going like a hammer."]},
    "a_doctor": {"any": ["Somebody fetch a doctor!", "We need a doctor over here!", "Is there a doctor? Anybody?", "Get a doctor! Now!"]},
    "a_stay": {"any": ["Stay with me.", "I'm right here. I'm not going anywhere.", "Help's coming.", "Come on. Come on back."], "pious": ["Watch over them. Please."],
               "kin": ["I'm here, {who}. I'm here.", "Don't you dare leave me."], "medic": ["Pulse is steady. They'll wake up with a headache.", "Give it a minute."]},
    "a_wait_law": {"any": ["Wait! I only want to know what happened!", "Stop a moment! Who did this?", "Hold on! You're not in trouble!"]},
    # (bound up; and when there was nothing to bind)
    "a_done": {"any": ["There. That'll hold.", "That's the best I can do.", "Keep it clean.", "There you are."], "medic": ["Change that tomorrow. And rest it.", "You'll live. Come and see me in the morning."],
               "old": ["There. Good as new, or near enough."], "rough": ["There. Quit bleeding on things."]},
    "a_eased": {"any": ["There. Better?", "It'll pass. Give it a while.", "You've got some colour back."], "medic": ["Nothing that won't mend by itself.", "Rest. Water. No heroics."],
                "shock": ["There. Has it stopped?", "It'll tingle until tonight.", "See? Steady as a rock. Nearly."], "cold": ["There. You're pink again.", "Keep it in your armpit for a bit."],
                "blow": ["You'll be black and blue tomorrow.", "Put something cold on that."], "neural": ["There you are. Back with us.", "Sit down before you fall down."], "old": ["You'll dine out on this one, one day."]},
    "a_up": {"any": ["Up you get. Slowly.", "Give me your hand.", "Come on. On your feet.", "Lean on me."], "old": ["Up we go. Both of us, if my knees allow."]},
    "a_room": {"any": ["Oh, thank goodness. Here.", "They're all yours, doctor.", "I did what I could."]},
    "a_takeover": {"any": ["I'll take it from here.", "Let me in. Thank you. You did well.", "Move aside, please."]},
    # ---- they won't have it
    "v_no": {"any": ["Don't touch me!", "No! No, don't. Please.", "Get off! Just... don't.", "I'm fine! Leave me alone!"], "proud": ["I can manage by myself, thank you."], "rough": ["Hands off."],
             "anxious": ["Please don't touch me. Please don't."]},
    "a_letbe": {"any": ["All right. All right. I'm only here if you want me.", "Easy. I won't touch you.", "Fine. I'll just stand here.", "Nobody's going to touch you. Breathe."]},
    # ---- where, and who
    "v_where": {"any": ["It's my {part}.", "My {part}... it's my {part}.", "Here. My {part}."], "shock": ["I can't feel my {part}.", "My {part} won't stop shaking."],
                "shot": ["My {part}! It's in my {part}!"], "burn": ["My {part}, it's still burning."], "cold": ["I can't feel my {part}. I can't feel it at all."],
                "blow": ["My {part}. I heard something crack.", "Ow! My {part}!"], "proud": ["It's nothing. A scratch. Ow."], "kid": ["It hurts... my {part} hurts..."]},
    "a_who": {"any": ["Who did this to you?", "What happened?", "Who was it?"], "uniform": ["What happened here? Who did this?", "Tell me who it was.", "Did you see who it was?"], "kin": ["Who did this? Who?"]},
    "a_who_you": {"any": ["Was that you? Did you do this?"]},
    "v_who": {"any": ["{them}. It was {them}.", "{them} did it. Out of nowhere.", "It was {them}. I didn't do anything!"], "with": ["{them} did. With {w}.", "It was {them} - with {w}!"],
              "there": ["{them}! Right there!", "That one! Over there!"], "anxious": ["{them}. Don't tell them I said so. Please."], "rough": ["{them}. And they'll get it back."],
              "calm": ["It was {them}. I saw it quite clearly."], "proud": ["{them}. They'll answer for it."]},
    "v_stranger": {"any": ["I don't know. I never saw them before.", "Somebody. I don't know their name.", "I don't know who that was!"]},
    "v_nobody": {"any": ["I don't know. I didn't see them.", "It came out of nowhere.", "Somebody. I never saw a face."]},
    "v_accident": {"any": ["Nobody did. I fell.", "It was my own fault.", "I wasn't looking where I was going."]},
    "a_told": {"any": ["{them}? You can't mean it.", "Somebody ought to do something about that one.", "That's a wicked thing to do.", "You should tell a guard."],
               "rough": ["Want me to have a word with them?"], "kin": ["I'll kill them. I swear I will."], "pious": ["There's a reckoning for that. There always is."],
               "old": ["What is this town coming to?"], "anxious": ["Are they still about? Are they coming back?"], "calm": ["Then we'll tell a guard. Together."],
               "friend": ["I'm going with you to the guardhouse. Come on."], "feared": ["Keep your voice down. They might hear you."]},
    "a_oh": {"any": ["Well. These things happen.", "You gave me a fright.", "Mind how you go."]},
    "a_ask": {"any": ["Did anybody see what happened here?", "Who saw this? Speak up.", "Somebody must have seen something."]},
    "a_noone": {"any": ["Nobody saw anything. Of course not.", "Right. Nobody. As usual.", "Somebody knows. They always do."]},
    "v_thanks": {"any": ["Thank you.", "Thank you. Really.", "I don't know what I'd have done.", "I owe you one."], "proud": ["That was... decent of you."], "rough": ["Yeah. Thanks."],
                 "pious": ["Bless you."], "kin": ["I'm all right. I'm all right. Thank you."], "kid": ["Thank you..."], "anxious": ["Thank you. Don't go yet. Please."]},
    "a_bye": {"any": ["Look after yourself.", "Go home and lie down.", "Take it easy today.", None, None], "uniform": ["Go home. I'll see to it."], "friend": ["I'll walk with you if you like."]},
    # ---- nothing more to be done
    "a_pulse": {"any": ["Hey. Hey... come on.", "Please be alive.", "Let me feel... let me feel.", None], "medic": ["Quiet, everybody. I'm listening."], "kin": ["{who}? {who}!"], "uniform": ["Don't touch anything."]},
    "a_dead": {"any": ["They're gone.", "Nothing. There's nothing.", "It's too late.", "They're cold already."], "medic": ["No pulse. I'm sorry.", "There's nothing I can do here."],
               "uniform": ["Dead. All right. Nobody leaves."], "kin": ["No. No! No, no, no...", "Come back. Please come back."], "friend": ["Not {who}. Not {who}."], "anxious": ["Oh no. Oh no, oh no."]},
    "a_rest": {"any": ["Rest now.", "I'm sorry.", "Somebody will have to tell the family.", None], "pious": ["May the light keep you.", "Go gently."], "old": ["Too young. They're always too young."],
               "uniform": ["I'll find who did this."]},
    "k_up": {"any": ["Get up! Please get up!", "Wake up! Wake up!", "Somebody help! Please!", "Why won't they get up?"]},
    # ---- a guard, come running
    "s_halt": {"any": ["What's going on here? Put that away!", "I heard a scream. Put it down. Now.", "Was that you? Weapon away! Now!", "Whatever that was, it stops. Put it away."],
               "gun": ["Who fired that? Put it away! Now!", "That shot was you, was it? Weapon down!"]},
    "s_friend": {"any": ["Was that you? What did you do?", "I heard screaming. Tell me that wasn't you.", "What are you doing? Put that away before somebody else sees."]},
    "s_quiet": {"any": ["Nobody here.", "Whoever it was, they've gone.", "Hm. I could have sworn...", "All quiet.", None], "uniform": ["Clear.", "Nothing. Eyes open all the same.", None],
                "anxious": ["Hello? Is somebody there? ...No? Good."], "curious": ["Something happened here. I know it did."]},
})


def _state(mgr):
    """{who is hurt: who is seeing to them, and what has been done}"""
    d = getattr(mgr, "aid", None)
    if d is None:
        d = mgr.aid = {}
    return d


def rec(mgr, vid):
    d = _state(mgr)
    r = d.get(vid)
    if r is None:
        r = d[vid] = {"by": None, "t": -1e9, "done": -1e9, "side": None, "side_t": -1e9, "found": False, "asked": -1e9, "medic": False}
        if len(d) > 40:
            for k in sorted(d, key=lambda k: max(d[k]["t"], d[k]["done"]))[:20]:
                if k != vid:
                    d.pop(k)
    return r


def someone(mgr, vid):
    return mgr.s.player if vid == mgr.s.player.id else mgr.active.get(vid)


def low(v):
    """On the ground?"""
    d = getattr(v, "d", None)
    return v.body.unconscious or not v.body.alive or (d is not None and (not getattr(v, "alive", True) or d.get("kd") is not None))


# how somebody lies: which way a body falls the server says (sim/struck.py), how it comes to rest only the browser knows, which
# lets it fall (web/js/weapons/fall.js) - and tells: where each end of them is
ENDS = ("hips", "neck", "head", "l_elbow", "r_elbow", "l_hand", "r_hand", "l_knee", "r_knee", "l_foot", "r_foot")
# (a part of the body is between two of those: so far from the one to the other)
BETWEEN = {"head": ("head", "neck", 0.0), "neck": ("neck", "head", 0.2), "chest": ("neck", "hips", 0.3), "back": ("neck", "hips", 0.35), "abdomen": ("neck", "hips", 0.7),
           "pelvis": ("hips", "neck", 0.0), "buttocks": ("hips", "neck", 0.0)}
for _s in "lr":
    BETWEEN.update({_s + "_upper_arm": ("neck", _s + "_elbow", 0.65), _s + "_forearm": (_s + "_elbow", _s + "_hand", 0.5), _s + "_hand": (_s + "_hand", _s + "_elbow", 0.0),
                    _s + "_thigh": ("hips", _s + "_knee", 0.5), _s + "_shin": (_s + "_knee", _s + "_foot", 0.5), _s + "_foot": (_s + "_foot", _s + "_knee", 0.0)})


def lies(mgr, vid, at):
    """The browser's word for it: x, z of each of ENDS."""
    v = mgr.active.get(vid)
    if v is None or not low(v) or not isinstance(at, (list, tuple)) or len(at) != 2 * len(ENDS):
        return
    try:
        xs = [float(x) for x in at]
    except (TypeError, ValueError):
        return
    if any(not math.isfinite(x) or abs(x - v.pos[2 * (i % 2)]) > 3.5 for i, x in enumerate(xs)):
        return
    v.lain = (mgr.now(), {k: (xs[2 * i], xs[2 * i + 1]) for i, k in enumerate(ENDS)})


def lain(v):
    """Where each end of them lies: {end: (x, z)}, or None (nobody has said: no browser looks on, or they are still falling)."""
    l, t = getattr(v, "lain", None), getattr(v, "fell_t", None)
    return l[1] if l is not None and low(v) and (t is None or l[0] >= t) else None


# ================================================================== what is the matter
def need(mgr, v, now):
    """(how bad, 0..1, and what: "dead", "out" cold, "down", "bleed", "hurt"), as anyone can see it - or None: nothing, or nothing
    they need anybody for any more."""
    b = v.body
    if v is mgr.s.player:
        if not b.alive or getattr(v, "fly", False):
            return None
    else:
        d = v.d
        if d.get("species") or d.get("display") or d.get("breeder") or d.get("ahold") or d.get("beam") or d.get("tether") or d.get("fire"):
            return None
        if not v.alive:
            c = d.get("corpse") or {}
            return (0.9, "dead") if now - float(c.get("t", -1e9)) < 300.0 and not c.get("bed") else None
        if v.sleeping:
            return None
    s = getattr(v, "struck", None)
    seen = _state(mgr).get(v.id)
    done = seen["done"] if seen is not None else -1e9
    # (hurt inside: they go white, they can't get their breath - it goes on being somebody's business until a doctor has been)
    inside = AN.grave(b) if b.inner else 0.0
    ill = (min(0.9, 0.45 + inside * 0.5), "ill") if inside > 0.25 and not (seen is not None and seen["medic"] and (s is None or done > s[0])) else None
    if s is None or now - s[0] > LONG:
        return ill if ill is None or not b.unconscious else (1.0, "out")
    if b.unconscious:
        return (1.0, "out")
    bleed = b.bleeding()
    if done > s[0]:
        if v is not mgr.s.player and v.d.get("kd") is not None and not b.inner:
            return (0.75, "down")
        return (0.6, "bleed") if bleed > 0.6 and now - done > 20.0 else ill
    if v is not mgr.s.player and v.d.get("kd") is not None:
        return (0.75, "down")
    if ill is not None and bleed <= 0.12:
        return ill
    if bleed > 0.12:
        return (min(0.9, 0.45 + bleed * 0.25), "bleed")
    if now - s[0] < 75.0 and (s[2] > 0.22 or s[1] in ("shock", "neural", "burn", "plasma", "whip")):
        return (0.15 + 0.45 * min(1.0, s[2]), "hurt")
    return None


def wound(v):
    """Where it is, for whoever looks at it: (part, face, u, v, sort)."""
    b = v.body
    s = getattr(v, "struck", None)
    ms = getattr(b, "marks", None) or ()
    best = None
    for i, m in enumerate(ms):
        p = b.parts.get(m.get("p"))
        if p is None or m.get("k", "").startswith("scar"):
            continue
        k = (0.0 if p["dressed"] else p["bleed"] * 1.2) + float(m.get("s", 0.2)) + float(m.get("t", 0.0)) * 0.002 + (0.4 if s is not None and m.get("p") == s[3] else 0.0)
        if best is None or k > best[0]:
            best = (k, m)
    sort = SORT.get(s[1], "blow") if s is not None else "blow"
    if best is not None:
        m = best[1]
        return m["p"], int(m.get("f", 0)), float(m.get("u", 0.5)), float(m.get("v", 0.5)), sort
    part = s[3] if s is not None and s[3] in SPOT else "chest"
    return part, 0, 0.5, 0.5, sort


def broken(v, part):
    p = v.body.parts.get(part)
    return bool(p and p["frac"])


# ================================================================== who goes
def care(mgr, n, vid, how):
    """How far this one would put themselves out for them: about .45 and more, and they go."""
    T = GP.lean
    r = n.mind.rel.get(vid) or {}
    like = r.get("like", 0.0)
    k = 0.12 + T(n, "kind", "empathetic", "gentle") * 0.55 + T(n, "community", "lawful") * 0.2 + T(n, "pious", "spiritual") * 0.1 \
        - T(n, "rude", "menacing", "greedy") * 0.25 - T(n, "aggressive") * 0.15
    k += (0.8 if r.get("kin") else 0.0) + like * (0.8 if like > 0.0 else 1.2)
    k += 0.9 if n.profession in MEDIC else 0.5 if n.profession in UNIFORM else 0.35 if n.profession == "priest" else 0.0
    if how in ("out", "down", "dead"):
        k += 0.15
    if how in ("bleed", "dead"):
        k -= T(n, "anxious") * 0.2                      # (the sight of it)
    return k * GP.steady(n, "aid")


def danger(mgr, n, vid, pos, now):
    """Who stands there still, with the thing in their hand that they have just used: or None."""
    for h in GP._state(mgr).values():
        if h.id == n.id or h.id == vid or not h.out or math.dist(h.pos, pos) > 12.0:
            continue
        if h.n is not None and h.n.profession in UNIFORM and h.n.town == n.town:
            continue
        if now - h.hurt < 30.0 or h.at is not None or h.on or (h.ads and h.gun):
            if (n.mind.rel.get(h.id) or {}).get("like", 0.0) > 0.45:
                continue                                 # (a friend of theirs: that is another matter)
            return h
    return None


def beast(mgr, n):
    """Is there a dangerous animal about, and this one not somebody who stands up to it?"""
    return bool(hasattr(mgr, "beast_near") and mgr.beast_near(n) is not None and not mgr.protector(n))


def fit(mgr, n, now):
    """Are they in a state to look after somebody else?"""
    if n.d.get("species") or n.sleeping or not GP._can(n) or getattr(n, "gp", None) is not None or n.body.health() < 0.55 or n.body.bleeding() > 0.25:
        return False
    return now - getattr(n, "struck_t", -1e9) > 25.0


def voice(mgr, n, src, now):
    """A scream, or somebody calling for help, round the corner or behind their back: their own they know by the voice."""
    r = n.mind.rel.get(src)
    if src != n.id and r and (r.get("kin") or r.get("like", 0.0) >= 0.3 or r.get("romance", 0.0) > 0.4) and src in mgr.active:
        n.cry = (src, now)


def candidates(mgr, n, add):
    """Somebody here needs seeing to."""
    now = mgr.now()
    if n.body.parts and n.age >= ADULT:
        k = sick(n, now)
        doc = doctor(mgr, n) if k > 0.2 else None
        if doc is not None:
            add(1.15 + 0.5 * k, Seek, "I need a doctor", doc=doc.id)
        elif not n.d.get("species"):
            k = weak(n) if now - getattr(n, "laid_t", -1e9) > 400.0 else 0.0
            bed = mgr.my_bed(n) if k > 0.18 else None
            if bed is not None:
                add(1.05 + 0.5 * k, LaidUp, "I have to lie down", anchor=bed)
    if n.age < 4 or not fit(mgr, n, now):
        return
    best = None
    pid = mgr.s.player.id
    wild = None
    pcs = n.percepts or ()
    cry = getattr(n, "cry", None)
    if cry is not None and now - cry[1] < 6.0 and cry[0] in mgr.active and not any(pc["id"] == cry[0] for pc in pcs):
        at = mgr.active[cry[0]].pos
        pcs = [*pcs, {"kind": "person", "id": cry[0], "pos": tuple(at), "dist": math.dist(at, n.pos)}]
    for pc in pcs:
        if pc.get("kind") not in ("person", "corpse") or pc.get("dist", 99.0) > 24.0:
            continue
        vid = pc["id"]
        v = someone(mgr, vid)
        if v is None:
            continue
        w = need(mgr, v, now)
        if w is None:
            continue
        bad, how = w
        s = getattr(v, "struck", None)
        if s is not None and s[4] == n.id:
            continue                                    # (whoever did it does not come back to bind it)
        r = rec(mgr, vid)
        rel = n.mind.rel.get(vid) or {}
        if n.age < ADULT:
            # a child, and their own lying there
            if rel.get("kin") and how in ("out", "dead", "down") and vid not in n.__dict__.setdefault("af_wept", {}):
                add(2.0, Aid, "%s won't get up" % mgr.name_of(vid), target=vid, role="child")
            continue
        medic, uni = n.profession in MEDIC, n.profession in UNIFORM and n.age >= 18
        role, was = "tend", n.__dict__.setdefault("af_was", {}).get(vid, -1e9)
        near = rel.get("kin") or rel.get("romance", 0.0) > 0.4
        if wild is None:
            wild = beast(mgr, n)
        if wild and not (near and bad > 0.7):
            continue                                    # (whatever bit them is about still: those who stand up to such things, and their own)
        busy = r["by"] not in (None, n.id) and now - r["t"] < 3.0
        if busy or (how == "out" and (s is None or s[0] < r["done"]) and now - r["done"] < 90.0):
            # somebody is at it, or has done what there was to do
            o = mgr.active.get(r["by"]) if busy else None
            if medic and how != "dead" and not r["medic"] and (o is None or o.profession not in MEDIC):
                pass                                    # (a doctor takes over)
            elif near and how in ("out", "dead") and (r["side"] in (None, n.id) or now - r["side_t"] > 3.0) and now - was > 90.0:
                role = "side"                           # (at their side)
            elif uni and now - r["asked"] > 60.0 and how != "dead":
                role = "ask"
            else:
                continue
        elif now - was < 45.0 and (bad < 0.6 or how == "ill") and not (medic and not r["medic"]):
            continue
        elif how == "ill" and not medic and r["done"] > (s[0] if s is not None else -1e9):
            continue                                    # (somebody has bound it; the rest is a doctor's business)
        elif how == "dead" and r["found"] and not (near and vid not in n.__dict__.setdefault("af_wept", {})):
            continue
        k = care(mgr, n, vid, how)
        if vid == pid:
            # the player: only somebody who knows them, or whose work it is
            if (rel.get("like", 0.0) < 0.15 and not medic and not uni) or rel.get("like", 0.0) < -0.1 or v.body.health() > 0.85 and how == "hurt" or s is not None and now - s[0] < 1.2:
                continue
        if k < 0.45:
            continue
        if k < 1.1 and not uni and danger(mgr, n, vid, pc["pos"], now) is not None:
            continue
        sc = 0.55 + min(1.4, k) * 0.7 + bad * 0.55 - pc["dist"] * 0.012
        if role == "tend" and not uni and (near or rel.get("like", 0.0) > 0.4):
            sc += 0.2                                   # (one of their own: to them first, and to the guard after that)
        if best is None or sc > best[0]:
            best = (sc, vid, role, how)
    if best is not None:
        why = {"dead": "Is that... %s?", "out": "%s isn't moving", "down": "%s is down", "bleed": "%s is bleeding", "ill": "%s has gone white"}.get(best[3], "%s is hurt") % mgr.name_of(best[1])
        add(best[0], Aid, why, target=best[1], role=best[2])


# ================================================================== what they do for them
def _call(mgr, n, eid):
    """What this one calls them: by their first name, if they know them at all."""
    if eid is None or eid == n.id:
        return None
    if eid == mgr.s.player.id:
        return mgr.s.player.name
    o, r = mgr.active.get(eid), n.mind.rel.get(eid)
    return o.d["first"] if o is not None and r and (r.get("kin") or r.get("familiarity", 0.0) > 0.05 or abs(r.get("like", 0.0)) > 0.1) else None


def _word(mgr, n, key, by=None, sort=None, loud=False, now=None, them=None, **f):
    """Something they say about it (always said: this is what they came for).  by: whom they say it to; sort: what kind of hurt."""
    now = mgr.now() if now is None else now
    GP._state(mgr)
    r = n.mind.rel.get(by) if by else None
    who = _call(mgr, n, by)
    also = [sort] if sort else []
    if n.profession in MEDIC:
        also += ["medic", "%s_medic" % sort]
    text = GL.line(n, key, r, also=also, kin=who if r and r.get("kin") else None, who=who, them=_call(mgr, n, them) or (mgr.name_of(them) if them else None), **f)
    if not text:
        return False
    n.gp_spoke = mgr.gp_said = now
    (mgr.shout if loud else mgr.say)(n, text)
    return True


def _later(mgr, secs, n, what, **kw):
    """(said, or done, a moment from now)"""
    GP._state(mgr)
    if n is not mgr.s.player:
        mgr.gp_q.append((mgr.now() + secs, n.id, what, dict(kw, lying=True)))


def bandage(n):
    """Something to tie it up with, out of their own things: how good it is."""
    for i, it in enumerate(n.inv.slots):
        if it and it["k"] in ("medkit", "bandage", "cloth_strip"):
            n.inv.take_slot(i, 1)
            return 0.2 if it["k"] != "cloth_strip" else 0.3
    return 0.0


def treat(mgr, n, v, part, sort, now):
    """Bound, splinted, rubbed warm: what it does for them - the bleeding, the pain, the fright; and what stays of it with both."""
    b = v.body
    medic = n.profession in MEDIC
    rec(mgr, v.id)["medic"] |= medic
    q = bandage(n)
    worst = sorted(b.parts.items(), key=lambda kv: -kv[1]["bleed"])
    did = False
    for name, p in worst[:3 if medic else 2 if q else 1]:
        if p["bleed"] > 0.0:
            p["dressed"], did = True, True
            p["bleed"] *= 0.15 if medic else q or 0.45
    p = b.parts.get(part)
    if p is not None and (sort in ("cut", "shot", "burn", "whip") or did):
        p["dressed"] = p["dressed"] or q > 0.0 or medic or p["bleed"] > 0.0
    if p is not None and p["frac"] and (medic or n.inv.count("splint")):
        if not medic:
            n.inv.remove("splint", 1) if hasattr(n.inv, "remove") else None
        p["frac"] = False
        p["pain"] *= 0.7
    for p in b.parts.values():
        p["pain"] *= 0.6 if medic else 0.8
    if medic and b.inner:
        AN.cared(b)                                     # (and what is going on inside: tied off, drained, kept open)
    if hasattr(b, "mark_v"):
        b.mark_v = int(b.mark_v or 0) + 1               # (a dressing is on it: the browser is told)
    who = mgr.name_of(n.id)
    if v is mgr.s.player:
        mgr.s.notify("aid", "%s has seen to your %s." % (who, SPOT.get(part, "wounds")))
        n.mind.adjust(v.id, like=0.03, trust=0.03)
        n.mind.remember(now, "helped", "I looked after %s when they were hurt" % mgr.name_of(v.id), v.id, [round(x) for x in n.pos], 0.25, 0.45, tags=["kindness"])
        return
    m = v.mind
    if m.emotions.get("fear", 0.0) > 0.05:
        m.emotions["fear"] *= 0.6
    if m.emotions.get("anxiety", 0.0) > 0.05:
        m.emotions["anxiety"] *= 0.7
    m.feel("gratitude", 0.45, n.id, "%s looked after me" % who, None, now)
    v.bound = now                                       # (they leave it alone for a while: brain.py)
    m.adjust(n.id, like=0.12, trust=0.16)
    m.remember(now, "helped", "%s %s when I was hurt - my %s" % (who, "saw to me" if medic else "looked after me", SPOT.get(part, "body")), n.id, [round(x) for x in v.pos], 0.45, 0.55,
               tags=["kindness", "hurt"])
    TR.kindness(v, n.id, 3.0 if medic else 2.0)
    n.mind.feel("contentment", 0.2, v.id, "I could do something for %s" % mgr.name_of(v.id), None, now)
    n.mind.adjust(v.id, like=0.05, trust=0.04)
    n.mind.remember(now, "helped", "I looked after %s when they were hurt" % mgr.name_of(v.id), v.id, [round(x) for x in n.pos], 0.3, 0.45, tags=["kindness"])


def heeds(mgr, v, now, to=None):
    """Somebody is running after them, and calls out that they only want to help: do they stop for it?"""
    n, br = mgr.active.get(to), mgr.brains.get(v.id)
    cur = br.current if br is not None else None
    if n is None or cur is None or cur.name not in ("flee", "hide") or low(v) or danger(mgr, v, v.id, v.pos, now) is not None:
        return
    r = v.mind.rel.get(n.id) or {}
    k = 0.3 + (0.35 if n.profession in MEDIC else 0.2 if n.profession in UNIFORM else 0.0) + (0.5 if r.get("kin") else 0.0) + r.get("like", 0.0) * 0.6 \
        - v.mind.emotions.get("fear", 0.0) * 0.3 - GP.lean(v, "anxious", "shy") * 0.15 - r.get("fear", 0.0) * 0.5
    if random.random() < k:
        v.af_heeds = (n.id, now)
        br.switch(Tended(by=n.id, part=wound(v)[0], wait=True), mgr)


def won_t(mgr, v, n):
    """Some will not be touched, just now."""
    if v is mgr.s.player or getattr(v, "af_heeds", (None, 0.0))[0] == n.id and mgr.now() - v.af_heeds[1] < 30.0:
        return False
    r = v.mind.rel.get(n.id) or {}
    like = r.get("like", 0.0)
    if r.get("kin") or like > 0.35 or low(v):
        return False
    if like < -0.25 or r.get("fear", 0.0) > 0.45:
        return True
    k = 0.03 + GP.lean(v, "anxious", "shy") * 0.16 + GP.lean(v, "proud") * 0.08 + min(0.25, TR.level(v) * 0.35) + max(0.0, v.mind.emotions.get("fear", 0.0) - 0.4) * 0.35
    return random.random() < k * (0.3 if n.profession in MEDIC else 1.0)


# ================================================================== hurt inside (life/anatomy.py)
def sick(n, now):
    """0..1: how much they want a doctor, for something in there, or a broken bone."""
    if now - getattr(n, "cared_t", -1e9) < 150.0 or n.d.get("species") or n.d.get("android"):         # (a doctor is no use to an android)
        return 0.0
    k = AN.grave(n.body) if n.body.inner else 0.0
    if k < 0.35 and getattr(n, "struck", None) is not None and n.body.pain > 0.12 and any(p["frac"] and not p["dressed"] for p in n.body.parts.values()):
        k = 0.35
    return k


def doctor(mgr, n):
    """The doctor they would go to: awake, about, and nobody they have a quarrel with."""
    if n.profession in MEDIC:
        return None                                     # (physician, heal thyself)
    best = None
    for o in mgr.active.values():
        if o is n or o.profession not in MEDIC or o.age < 16 or o.town != n.town or not GP._can(o) or o.sleeping or o.d.get("species") or getattr(o, "thing", False):
            continue
        if (n.mind.rel.get(o.id) or {}).get("like", 0.0) < -0.4 or getattr(o, "struck", None) is not None and mgr.now() - o.struck[0] < 30.0:
            continue
        d = math.dist(o.pos, n.pos)
        if d < 95.0 and (best is None or d < best[0]):
            best = (d, o)
    return best[1] if best else None


@A.register
class Seek(A.Action):
    """Somebody hurt inside, or with a broken bone, who goes to the doctor on their own feet: slowly, a hand on it; they call out
    when they see them, and stand there until the doctor has come (Aid, from the other side)."""
    name = "seek_care"
    label = "going to the doctor"
    group = "safety"

    def start(self, npc, ctx):
        self.doc = self.kw.get("doc")
        o = getattr(ctx, "active", {}).get(self.doc)
        if o is None or not hasattr(ctx, "gp_covering"):
            return False
        self.called = self.lost = self.there = 0.0
        self.sort = wound(npc)[4]
        npc.held = npc.pose = None
        npc.wdrawn = False
        if math.dist(o.pos, npc.pos) > 7.0:
            _word(ctx, npc, "s_off", now=ctx.now())
        return self._way(npc, ctx, o)

    def _way(self, npc, ctx, o):
        self.at = tuple(o.pos)
        self.plan_t = self.t
        return self.go(npc, ctx, A._cell_of(o.pos), near=1.5, max_nodes=4000)

    def step(self, npc, ctx, dt):
        self.t += dt
        now = ctx.now()
        o = ctx.active.get(self.doc)
        if o is None or not GP._can(o) or o.sleeping or self.t > 180.0:
            npc.cared_t = now - 100.0                   # (no doctor to be had: they try again in a while)
            return "done"
        d = math.dist(o.pos, npc.pos)
        if d < 9.0 and now - self.called > 9.0 and P.raycast_visibility(ctx.world, (npc.pos[0], npc.pos[1] + 1.5, npc.pos[2]), (o.pos[0], o.pos[1] + 1.5, o.pos[2])) > 0.4:
            first, self.called = self.called == 0.0, now
            _word(ctx, npc, "s_doc", by=o.id, sort=self.sort, loud=first, now=now)
            if first:
                ctx.hear_noise(npc.pos, 0.9, "help", npc.id)
            o.d.setdefault("aware", {})[npc.id] = 1.0
            if o.look is None:
                o.look, o.look_t = ("ent", npc.id), now
        if d < 2.3:
            # there: they stand and wait, or go down on their knees
            self.there += dt
            self.mover = self.search = None
            npc.vel[0] = npc.vel[2] = 0.0
            npc.anim, npc.look = "idle", ("ent", o.id)
            GP._turn(npc, math.atan2(-(o.pos[0] - npc.pos[0]), -(o.pos[2] - npc.pos[2])), min(1.0, dt * 5.0))
            if self.there > 24.0:
                npc.cared_t = now - 60.0
                return "done"
            return "run"
        if math.dist(o.pos, self.at) > 2.5 and self.t - self.plan_t > 1.5 and not self._way(npc, ctx, o):
            return "fail"
        r = self.move(npc, ctx, dt)
        npc.anim = "walk"
        if r in ("stuck", "arrived"):
            self.lost += 1.0
            if self.lost > 5.0 or not self._way(npc, ctx, o):
                npc.cared_t = now - 90.0
                return "fail"
        return "run"


def weak(n):
    """0..1: how little they are fit for, with what they have been through."""
    b = n.body
    # (a wound that is more than a scratch, a broken bone, blood lost)
    w = max([(1.0 - p["hp"] / p["max"]) * 0.9 - 0.1 for p in b.parts.values() if p["dressed"] or p["bleed"] > 0.05 or p["frac"]] or (0.0,))
    return max(AN.grave(b) if b.inner else 0.0, (0.7 - b.health()) * 1.5, (b.pain - 0.25) * 0.9, w, (b.blood_loss - 0.05) * 2.0)


class LaidUp(A.Sleep):
    """Badly hurt, and bound up as well as may be: home, and to bed, until it is better."""
    label = "laid up in bed"

    def perform(self, npc, ctx, dt):
        b = npc.body
        b.energy = min(1.0, b.energy + dt * 0.0035 * ctx.time_scale)
        for p in b.parts.values():
            p["pain"] = max(0.0, p["pain"] - dt * 0.0006)
        if weak(npc) < 0.1 and not ctx.is_night() or self.t > 420.0 or b.thirst > 0.85 or b.hunger > 0.9:
            npc.laid_t = ctx.now()
            dress = getattr(ctx, "get_dressed", None)
            if dress is not None:
                dress(npc)
            return "done"
        return "run"


def helpless(mgr, n, now):
    """On the ground and wide awake, and the legs do nothing - or they feel the rest of it going: they say so, loud enough for
    somebody to come; and quietly, once there is somebody."""
    b = n.body
    legs = AN.legs_back(b) > 0.0
    if n.age < 4 or not legs and AN.grave(b) < 0.5 or getattr(n, "gp", None) is not None:
        return
    t = getattr(n, "helpless_t", None)
    if t is None or now - t[0] > 200.0:
        n.helpless_t = [now + random.uniform(1.0, 2.2), 0]
        return
    if now < t[0]:
        return
    if n.speech and now - getattr(n, "speech_t", -1e9) < 3.0:
        t[0] = now + 1.0
        return
    r = _state(mgr).get(n.id)
    by = r["by"] if r is not None and r["by"] in mgr.active and now - r["t"] < 3.0 and math.dist(mgr.active[r["by"]].pos, n.pos) < 2.4 else None
    if by is not None:
        _word(mgr, n, "h_by", by=by, sort="legs" if legs else None, now=now)
    else:
        _word(mgr, n, "h_legs" if legs else "h_ill", loud=t[1] < 6, now=now)
        mgr.hear_noise(n.pos, 1.0, "help", n.id)
    t[1] += 1
    t[0] = now + random.uniform(7.0, 11.0) * (1.0 + 0.3 * min(8, t[1]))


# ================================================================== who did it
def who_did_it(mgr, v, now):
    """(who, the memory of it), as they remember it - (None, None): nobody they could name."""
    for m in reversed(v.mind.mem.items[-40:]):
        if now - m.get("t", -1e9) > 400.0:
            break
        if m.get("who") and m.get("src", "self") == "self" and m.get("kind") in ("assault", "threat"):
            return m["who"], m
    return None, None


def answers(mgr, v, now, to=None, sort=None):
    """They say who it was, to whoever has asked."""
    n = mgr.active.get(to)
    if n is None:
        return
    who, mem = who_did_it(mgr, v, now)
    s = getattr(v, "struck", None)
    if who is None:
        _word(mgr, v, "v_accident" if s is not None and s[1] == "fall" else "v_nobody", by=to, now=now)
        _later(mgr, 1.7, n, heard, v=v.id, who=None)
        return
    fam = (v.mind.rel.get(who) or {}).get("familiarity", 0.0) > 0.05 or who == mgr.s.player.id or who in v.mind.rel
    at = mgr.entity_pos(who)
    there = at is not None and math.dist(at, v.pos) < 18.0 and any(pc.get("id") == who for pc in v.percepts or ())
    h = GP._state(mgr).get(who)
    w = h.words() if h is not None and h.inst is not None else None
    if there:
        GP._turn(v, math.atan2(-(at[0] - v.pos[0]), -(at[2] - v.pos[2])), 0.8)
        GP.overlay(v, "point", 2.6, 0.45, now)
        v.look, v.look_t = ("ent", who), now
        n.look, n.look_t = ("ent", who), now + 0.6
    _word(mgr, v, "v_who" if fam else "v_stranger", by=to, sort="there" if there and random.random() < 0.7 else "with" if w else None, now=now, them=who, w=w)
    _later(mgr, 1.9, n, heard, v=v.id, who=who)


def heard(mgr, n, now, v=None, who=None):
    """Whoever asked has been told."""
    vic = mgr.active.get(v)
    if vic is None:
        return
    if who is None:
        _word(mgr, n, "a_oh", by=v, now=now)
        return
    if n.profession in UNIFORM and n.age >= 18 and n.id != who:
        _, mem = who_did_it(mgr, vic, now)
        report(mgr, vic, n, who, mem, now)
        return
    r = n.mind.rel.get(who) or {}
    if who == n.id:
        return
    crowd = danger(mgr, n, v, vic.pos, now)
    _word(mgr, n, "a_told", by=v, sort="feared" if crowd is not None else None, now=now, them=who)
    n.mind.adjust(who, like=-0.12, trust=-0.15, fear=0.06)
    n.mind.feel("anger", 0.2 + max(0.0, (n.mind.rel.get(v) or {}).get("like", 0.0)) * 0.4, who, "what %s did to %s" % (mgr.name_of(who), mgr.name_of(v)), None, now)
    mem = n.mind.remember(now, "told", "%s told me that %s hurt them" % (mgr.name_of(v), mgr.name_of(who)), who, [round(x) for x in n.pos], -0.4, 0.6,
                          tags=["crime", "assault"], about=v, src="told:" + v, conf=0.8)
    if GP.lean(n, "lawful", "community") > 0.35 and r.get("like", 0.0) < 0.3 and not (mgr.active.get(who) is not None and mgr.active[who].profession in UNIFORM):
        n.mind.intents.add("report", 0.75, now, target=who, about=mem["id"], data={"crime": "assault", "pos": [round(x) for x in vic.pos], "victim": v}, ttl=1200.0)


def report(mgr, v, guard, who, mem, now, crime="assault"):
    """Told to a guard, there and then."""
    if who is None or (mgr.active.get(who) is None and who != mgr.s.player.id):
        return False
    it = worst_of(v, who, None)
    # (robbed, or held up, or hurt: as they remember it)
    hurt = any(m.get("kind") == "assault" and m.get("who") == who and now - m.get("t", -1e9) < 400.0 for m in v.mind.mem.items[-40:])
    if it is not None and hurt and _grave(it) < _grave({"data": {"crime": "assault"}}):
        v.mind.intents.drop(it)
        it = None
    if it is None:
        tags = (mem or {}).get("tags") or ()
        for c in (SOCIETY.ROBBERY, SOCIETY.THREAT):
            if c in tags and not hurt:
                crime = c
        it = v.mind.intents.add("report", 1.0, now, target=who, about=(mem or {}).get("id"),
                                data={"crime": crime, "pos": [round(x) for x in v.pos], "victim": v.id}, ttl=1200.0)
    rec(mgr, v.id)["asked"] = now
    SOCIETY.deliver_report(mgr, v, guard, it, now)
    return True


def _grave(it):
    from .law import GRAVE
    c = (it.get("data") or {}).get("crime")
    return GRAVE.get(c, 0) + SOCIETY.FINES.get(c, 30.0) * 0.001


def worst_of(o, who, vid):
    """Of all somebody could tell of this one (and what was done to vid), the gravest: the lesser is said with it, and is not told
    all over again."""
    its = [x for x in o.mind.intents.of("report") if x.get("target") == who and (vid is None or (x.get("data") or {}).get("victim") == vid)]
    if not its:
        return None
    best = max(its, key=_grave)
    for x in its:
        if x is not best and (x.get("data") or {}).get("victim") == (best.get("data") or {}).get("victim"):
            o.mind.intents.drop(x)
    return best


def saw_it(mgr, g, v, now):
    """Somebody standing about here who saw it, and would say so: (them, what they would tell), or None."""
    best = None
    for o in mgr.active.values():
        if o is g or o is v or not GP._can(o) or o.age < 10 or math.dist(o.pos, g.pos) > 13.0:
            continue
        for it in o.mind.intents.of("report"):
            if (it.get("data") or {}).get("victim") == v.id and it.get("target") != g.id:
                d = math.dist(o.pos, g.pos) - 20.0 * _grave(it)
                if best is None or d < best[0]:
                    best = (d, o, it)
    return (best[1], worst_of(best[1], best[2].get("target"), v.id)) if best else None


def tells(mgr, o, now, g=None, it=None):
    """Somebody who saw it speaks up."""
    guard = mgr.active.get(g)
    if guard is None or it not in o.mind.intents.of("report"):
        return
    GP._turn(o, math.atan2(-(guard.pos[0] - o.pos[0]), -(guard.pos[2] - o.pos[2])), 1.0)
    GP.overlay(o, "point", 2.4, 0.3, now)
    mgr.say(o, "I saw it. %s - I saw %s %s." % (mgr.name_of(it["target"]).split(" ")[0], "them", mgr.crime_deed((it.get("data") or {}).get("crime"), (it.get("data") or {}).get("victim"), o.id)))
    SOCIETY.deliver_report(mgr, o, guard, it, now + 1.5)


# ================================================================== seeing to them
# (how long each thing they do lasts: seconds, from and to)
# how near they stand to somebody who is on their feet (an arm is held out to them; a shin they kneel before)
NEAR = {"upper_arm": 0.82, "forearm": 0.9, "hand": 0.96, "thigh": 0.74, "shin": 0.86, "foot": 0.92, "pelvis": 0.8, "buttocks": 0.8}
# ... and how far that one turns, to have the side that is hurt before them (radians)
TURN = {"upper_arm": 0.75, "forearm": 0.35, "hand": 0.3, "thigh": 0.3, "shin": 0.12, "foot": 0.1}


def bare(part):
    """(which arm, or which leg, left out)"""
    return part[2:] if part[1:2] == "_" else part


def turned(part, face=0):
    """How far round from facing them somebody stands who has that seen to (radians, on top of the way to whoever is at it)."""
    if part in ("back", "buttocks") or face == 1 and SPOT.get(part) not in ("arm", "hand"):
        return math.pi
    if part[1:2] == "_":
        return TURN.get(part[2:], 0.0) * (-1.0 if part[0] == "l" else 1.0)
    return {2: -1.0, 3: 1.0}.get(face, 0.0) * (0.5 if part in ("head", "neck") else 0.95)


SECS = {"press": (1.8, 2.8), "staunch": (1.8, 2.8), "bind": (3.6, 5.2), "dress": (3.6, 5.2), "rub": (3.4, 4.8), "chafe": (3.4, 4.8), "steadying": (3.0, 4.4),
        "letsee": (2.2, 3.4), "kneelby": (2.2, 3.4)}


@A.register
class Aid(A.Action):
    """Somebody is hurt, and this one goes to them: see the top of the file."""
    name = "aid"
    label = "helping somebody who is hurt"
    group = "safety"
    interruptible = False
    apart = 0.0                             # (how far off somebody is who is on their feet: _hold)

    def start(self, npc, ctx):
        self.vid, self.role = self.kw.get("target"), self.kw.get("role") or "tend"
        v = someone(ctx, self.vid) if self.vid else None
        if v is None or not hasattr(ctx, "gp_covering"):
            return False
        now = ctx.now()
        w = need(ctx, v, now) or ((0.3, "hurt") if v.body.alive else (0.9, "dead"))
        self.bad, self.how = w
        self.me = v is ctx.s.player
        self.pt = self.repath = self.chase = 0.0
        self.said, self.plan, self.i = set(), [], 0
        self.spot = None
        self.label = "looking after %s" % ctx.name_of(self.vid) if self.how != "dead" else "kneeling by %s" % ctx.name_of(self.vid)
        npc.held = npc.pose = None
        npc.wdrawn = False
        self.part, self.f, self.u, self.v_, self.sort = wound(v)
        r = rec(ctx, self.vid)
        if self.role == "tend":
            o = ctx.active.get(r["by"]) if r["by"] not in (None, npc.id) and now - r["t"] < 3.0 else None
            r["by"], r["t"] = npc.id, now
            if o is not None:
                self.over = o.id                        # (somebody is at it already: they make room when this one gets there)
        d = math.dist(v.pos, npc.pos)
        self._to("go")
        if d > 5.0 and self.role != "ask":
            _word(ctx, npc, "a_coming" if self.role != "child" else "k_up", by=self.vid, sort="lying" if low(v) else None, loud=True, now=now)
        return self._walk(npc, ctx, v)

    over = None

    def _to(self, phase):
        self.phase, self.pt = phase, 0.0
        self.said = set()

    def _walk(self, npc, ctx, v):
        self.repath, self.goal0 = 1.6, tuple(v.pos)
        d = math.dist(v.pos, npc.pos)
        return self.go(npc, ctx, A._cell_of(v.pos), near=1.5, run=d > 4.0 and (self.bad > 0.5 or self.role == "child"), max_nodes=2200)

    def _once(self, key, at=0.0):
        """(the first step of a phase that is this far into it)"""
        if key in self.said or self.pt < at:
            return False
        self.said.add(key)
        return True

    def step(self, npc, ctx, dt):
        self.t += dt
        self.pt += dt
        now = ctx.now()
        v = someone(ctx, self.vid)
        if v is None or self.t > 80.0 or not GP._can(npc) or getattr(npc, "gp", None) is not None:
            return "done"
        if now - getattr(npc, "struck_t", -1e9) < 1.0:
            return "fail"
        r = rec(ctx, self.vid)
        if self.role == "tend":
            if r["by"] not in (npc.id, None) and now - r["t"] < 2.0:
                # a doctor has come, and is at it
                o = ctx.active.get(r["by"])
                if o is not None and math.dist(o.pos, v.pos) < 2.6 and self.phase != "go":
                    _word(ctx, npc, "a_room", by=o.id, now=now)
                    GP.overlay(npc, "relief", 2.4, 0.2, now)
                    npc.gp_step = None
                return "done"
            r["by"], r["t"] = npc.id, now
        elif self.role == "side":
            r["side"], r["side_t"] = npc.id, now
        if not v.body.alive and self.how != "dead":
            self.how = "dead"                           # (under their hands)
            self._to("pulse")
        return getattr(self, "_" + self.phase)(npc, ctx, v, dt, now)

    # ---- getting there
    def _go(self, npc, ctx, v, dt, now):
        d = math.dist(v.pos, npc.pos)
        up = not low(v)
        br = ctx.brains.get(self.vid)
        cur = br.current if br is not None else None
        # (running, or with it still on them: not yet.  Bent over getting their breath back: now)
        away = up and cur is not None and (cur.name in ("flee", "escape", "hide", "fight", "shelter") or (cur.name == "gunpoint" and getattr(v, "gp", None) is not None)
                                           or (cur.name == "tended" and cur.by != npc.id and self.role != "ask"))
        if away:
            self.chase += dt
            if self.chase > 14.0 or d > 30.0 or (cur.name == "fight" and self.chase > 3.0):
                return "done"
            for k in (2.0, 6.0, 10.0):
                if self.chase > k and d > 3.0 and self._once(k):
                    _word(ctx, npc, "a_wait" if self.role != "ask" else "a_wait_law", by=self.vid, sort="bleed" if v.body.bleeding() > 0.12 else None, loud=True, now=now)
                    if not self.me and self.role != "ask":
                        _later(ctx, random.uniform(0.5, 1.1), v, heeds, to=npc.id)
            if d < 3.2 and cur.name in ("gunpoint", "tended"):
                self.mover = self.search = None        # (a couple of steps off, until they can be got at)
                npc.vel[0] = npc.vel[2] = 0.0
                npc.anim, npc.look = "idle", ("ent", self.vid)
                return "run"
        self.repath -= dt
        if math.dist(v.pos, self.goal0) > 1.8 and self.repath <= 0.0 or (self.mover is None and self.search is None and d > 2.2):
            if self.repath <= 0.0 and not self._walk(npc, ctx, v):
                return "fail"
        res = self.move(npc, ctx, dt)
        npc.anim = "run" if self.run and self.mover is not None else "walk" if self.mover is not None else "idle"
        npc.look = ("ent", self.vid)
        if res == "stuck" and d > 2.4:
            return "fail"
        if (d < 2.0 or (d < 2.6 and self.mover is None and self.search is None)) and not away:
            self.mover = self.search = None
            return self._arrive(npc, ctx, v, now)
        return "run"

    def _arrive(self, npc, ctx, v, now):
        w = need(ctx, v, now)
        if w is not None:
            self.bad, self.how = w
        self.part, self.f, self.u, self.v_, self.sort = wound(v)
        self.lead = 1 if sum(map(ord, npc.id)) % 5 else -1
        npc.look, npc.look_t = ("ent", self.vid), now
        self._stand(npc, ctx, v)
        self._begin(npc, ctx, v, now)
        if self.spot is not None and self.phase in ("look", "stay", "pulse", "weep") and math.hypot(self.spot[0] - npc.pos[0], self.spot[2] - npc.pos[2]) > 0.55:
            said, self.then = self.said, self.phase
            self._to("round")
            self.held = said
        return "run"

    def _begin(self, npc, ctx, v, now):
        br = ctx.brains.get(self.vid)
        if self.over:
            _word(ctx, npc, "a_takeover", by=self.over, now=now)
        if self.role == "child":
            npc.__dict__.setdefault("af_wept", {})[self.vid] = now
            self._to("weep")
        elif self.role == "ask":
            self._to("ask")
        elif self.how == "dead":
            self._to("weep" if self.role == "side" else "pulse")
        elif self.role == "side":
            self._to("stay")
        else:
            if br is not None and not low(v):
                binding = br.current is not None and br.current.name == "treat_wounds"
                if won_t(ctx, v, npc):
                    _word(ctx, v, "v_no", by=npc.id, now=now)
                    GP.overlay(v, "ward" if v.mind.emotions.get("fear", 0.0) > 0.4 else "away", 1.8, 0.6, now)
                    self._to("letbe")
                    return
                br.switch(Tended(by=npc.id, part=self.part), ctx)
                if binding:
                    self.said.add("look")
                    self._to("look")
                    self.said.add("look")
                    _word(ctx, npc, "a_let", by=self.vid, now=now)
                    return
            self._to("look")

    # ---- round them, on their feet, to where they can get at it
    def _round(self, npc, ctx, v, dt, now):
        if not low(v) or self.spot is None or self.pt > 6.0 or math.dist(npc.pos, v.pos) > 5.0:
            return self._there()
        self._stand(npc, ctx, v)
        if self.spot is None:                              # (they were moved, and there is no room beside them now)
            return self._there()
        npc.wp_on = None
        npc.anim, npc.pose = "idle", None
        x, z = self.spot[0], self.spot[2]
        if self.line is not None:
            hx, hz, ux, uz, l, s = self.line
            dx, dz = npc.pos[0] - hx, npc.pos[2] - hz
            a, o = dx * ux + dz * uz, (dx * -uz + dz * ux) * s
            if o < 0.25:
                # (not over them: round by their head or by their feet, whichever is nearer)
                end = l + 0.75 if a > (l - 1.0) / 2.0 else -1.3
                past = a > l + 0.45 if end > 0.0 else a < -1.0
                o = 0.5 if past else min(o, -0.55)
                x, z = hx + ux * end - uz * o * s, hz + uz * end + ux * o * s
        dx, dz = x - npc.pos[0], z - npc.pos[2]
        d = math.hypot(dx, dz)
        if math.hypot(self.spot[0] - npc.pos[0], self.spot[2] - npc.pos[2]) < 0.22:
            return self._there()
        GP._slide(ctx, npc, dx / (d or 1.0), dz / (d or 1.0), min(2.0, 0.5 + d * 2.2))
        if d > 0.7:
            GP._turn(npc, math.atan2(-dx, -dz), min(1.0, dt * 8.0))
        else:
            GP._turn(npc, math.atan2(-(self.mid[0] - npc.pos[0]), -(self.mid[2] - npc.pos[2])), min(1.0, dt * 6.0))
        npc.look = ("ent", self.vid)
        self._keep(v, ctx)
        return "run"

    def _there(self):
        self._to(self.then)
        self.said = self.held
        return "run"

    # ---- something between them that cannot be stepped over: the last bit on foot, round it
    shut, tries = 0.0, 0

    def _barred(self, ok, off, dt):
        """The steps up to them don't go (ok False, and off m to go): after a moment, the way round.  True: that is what is done now."""
        self.shut = self.shut + dt if not ok and off > 0.5 else 0.0
        if self.shut < 0.35 or self.tries > 2 or self.phase not in ("look", "tend", "stay", "pulse", "weep"):
            return False
        self.shut, self.tries = 0.0, self.tries + 1
        said, self.then = self.said, self.phase
        self._to("closer")
        self.held = said
        return True

    def _closer(self, npc, ctx, v, dt, now):
        npc.wp_on = None
        npc.pose = None
        at = self.spot if low(v) and self.spot is not None else v.pos
        d = math.hypot(at[0] - npc.pos[0], at[2] - npc.pos[2])
        near = 0.35 if at is self.spot else 0.95
        if self._once("walk") and not self.go(npc, ctx, A._cell_of(at), near=near, max_nodes=900):
            return self._there() if d < 1.6 else self._lost()
        res = self.move(npc, ctx, dt)
        npc.anim = "walk" if self.mover is not None else "idle"
        npc.look = ("ent", self.vid)
        if low(v):
            self._keep(v, ctx)
        if d < near + 0.1 or res in ("arrived", "stuck") or self.pt > 6.0:
            self.mover = self.search = None
            npc.vel[0] = npc.vel[2] = 0.0
            return self._there() if math.dist(npc.pos, v.pos) < 1.9 else self._lost()
        return "run"

    def _keep(self, v, ctx):
        """(they don't get up yet: they are being seen to)"""
        kd = v.d.get("kd") if not self.me else None
        if kd is not None and self.t < 24.0:
            v.d["kd"] = max(float(kd), round(ctx.now() + 0.7, 2))

    # ---- where to be: beside somebody on the ground, before somebody on their feet
    line = None                  # (as they lie: their hips, which way their head is, how far off, and on which side of that this one is)

    def _place(self):
        """What of them this one kneels at, just now."""
        phase = self.then if self.phase == "round" else self.phase
        if self.how == "dead" or phase in ("pulse", "stay", "weep") or self.role != "tend" or (self.how == "out" and phase != "tend"):
            return "neck"
        return self.part

    def _stand(self, npc, ctx, v):
        self.stood, self.stood_for, self.line = ctx.now(), self._place(), None
        if not low(v):
            self.spot = None
            return
        r = rec(ctx, self.vid)
        o = ctx.active.get(r["by"]) if self.role in ("side", "child") else None         # (across from whoever is at it)
        lay = lain(v)
        if lay is not None and math.dist(lay["hips"], lay["neck"]) > 0.15:
            # as they really lie: square to them at the place that is hurt, and on the side of them where that is
            (hx, hz), (nx, nz) = lay["hips"], lay["neck"]
            l = math.hypot(nx - hx, nz - hz)
            ux, uz = (nx - hx) / l, (nz - hz) / l

            def at(part):
                a, b, k = BETWEEN.get(part, BETWEEN["chest"])
                x, z = lay[a][0] + (lay[b][0] - lay[a][0]) * k, lay[a][1] + (lay[b][1] - lay[a][1]) * k
                return x, z, (x - hx) * ux + (z - hz) * uz, (x - hx) * -uz + (z - hz) * ux

            def by(q):
                return 1.0 if (q[0] - hx) * -uz + (q[2] - hz) * ux >= 0.0 else -1.0
            px, pz, along, off = at(self._place())
            hurt = at(self.part)[3] if self.role == "tend" and self.how != "dead" else 0.0
            side = getattr(self, "side", None)
            if side is None or hurt * side < -0.36:         # (an arm has come to lie on the other side of them: round to it)
                side = -by(o.pos) if o is not None else (1.0 if hurt > 0.0 else -1.0) if abs(hurt) > 0.16 else by(npc.pos)
            self.mid = (px, v.pos[1] + 0.2, pz)
            for s, more in ((side, 0.0), (-side, 0.0), (side, -0.35), (side, 0.35), (-side, -0.35)):
                w = max(0.54, off * s + 0.4)
                x, z = hx + ux * (along + more) - uz * s * w, hz + uz * (along + more) + ux * s * w
                ok = nav.node_ok(ctx.s.world, int(math.floor(x)), int(math.floor(v.pos[1] + 0.05)), int(math.floor(z)))
                if ok and abs(ok[0] - v.pos[1]) < 0.6:
                    self.spot, self.side, self.line = (x, v.pos[1], z), s, (hx, hz, ux, uz, l, s)
                    return
            self.spot = None
            return
        h = getattr(v, "fell", None)
        h = v.yaw if h is None else h
        ux, uz = -math.sin(h), -math.cos(h)
        k = {"head": 0.95, "neck": 0.9, "chest": 0.75, "back": 0.75, "l_thigh": 0.25, "r_thigh": 0.25, "l_shin": 0.1, "r_shin": 0.1, "l_foot": 0.0, "r_foot": 0.0}.get(self.part, 0.55)
        if self.how in ("dead", "out"):
            k = 0.7
        side = 1.0 if (npc.pos[0] - v.pos[0]) * -uz + (npc.pos[2] - v.pos[2]) * ux >= 0.0 else -1.0
        if o is not None:
            side = -1.0 if (o.pos[0] - v.pos[0]) * -uz + (o.pos[2] - v.pos[2]) * ux >= 0.0 else 1.0
            k += 0.15
        self.mid = (v.pos[0] + ux * k, v.pos[1] + 0.2, v.pos[2] + uz * k)
        for s, kk in ((side, k), (-side, k), (side, k - 0.4), (side, k + 0.4), (-side, k - 0.4)):
            x, z = v.pos[0] + ux * kk - uz * s * 0.82, v.pos[2] + uz * kk + ux * s * 0.82
            ok = nav.node_ok(ctx.s.world, int(math.floor(x)), int(math.floor(v.pos[1] + 0.05)), int(math.floor(z)))
            if ok and abs(ok[0] - v.pos[1]) < 0.6:
                self.spot = (x, v.pos[1], z)
                return
        self.spot = None

    def _hold(self, npc, ctx, v, dt, reach=None):
        """Stay there, and face it: shuffled into place, not walked."""
        if reach is None:
            reach = NEAR.get(bare(self.part), 0.8)
        npc.anim, npc.pose = "idle", None
        npc.vel[0] = npc.vel[2] = 0.0
        self.apart = 0.0 if low(v) else math.hypot(v.pos[0] - npc.pos[0], v.pos[2] - npc.pos[2])
        if low(v):
            if self.spot is None or getattr(v, "lain", (0.0,))[0] > self.stood or self.stood_for != self._place():
                was = getattr(self, "side", None)
                self._stand(npc, ctx, v)
                if was is not None and self.spot is not None and self.side != was and self.phase in ("look", "tend", "stay"):
                    said, self.then = self.said, self.phase
                    self._to("round")
                    self.held = said
                    return True
            at = getattr(self, "mid", v.pos)
            to = self.spot
            if to is not None:
                dx, dz = to[0] - npc.pos[0], to[2] - npc.pos[2]
                d = math.hypot(dx, dz)
                if d > 0.12 and self._barred(GP._slide(ctx, npc, dx / d, dz / d, min(1.3, d * 2.5)), d, dt):
                    return True
        else:
            at = v.pos
            dx, dz = at[0] - npc.pos[0], at[2] - npc.pos[2]
            d = math.hypot(dx, dz) or 1.0
            if d > 3.2:
                return False
            if abs(d - reach) > 0.12:
                s = 1.0 if d > reach else -1.0
                if self._barred(GP._slide(ctx, npc, dx / d * s, dz / d * s, min(1.3, abs(d - reach) * 2.5)), d - reach, dt):
                    return True
        GP._turn(npc, math.atan2(-(at[0] - npc.pos[0]), -(at[2] - npc.pos[2])), min(1.0, dt * 7.0))
        npc.look = ("ent", self.vid)
        npc.gp_face = (("worried", 0.45 + 0.4 * self.bad), ctx.now() + 0.6)
        if self.phase in ("look", "tend"):
            self._keep(v, ctx)
        return True

    def _pose(self, npc, name, now, fear=0.15):
        if self.apart > 1.45 and name not in ("letsee", "kneelby", "rouse"):
            npc.wp = npc.wp_on = None                                 # (they have moved off: no hand stays in the air where they were)
            return
        GP.show(npc, name, fear, now, self.lead)
        npc.wp_on = (name, self.vid, self.part, self.f, round(self.u, 2), round(self.v_, 2))

    # ---- a look at it
    def _look(self, npc, ctx, v, dt, now):
        if not self._hold(npc, ctx, v, dt):
            return self._lost()
        lying = low(v)
        self._pose(npc, "rouse" if self.how == "out" else "kneelby" if lying else "letsee", now)
        if self._once("look", 0.25):
            _word(ctx, npc, {"out": "a_out", "down": "a_down"}.get(self.how, "a_look"), by=self.vid, sort=self.sort, now=now)
            if not self.me and not v.body.unconscious and random.random() < 0.75:
                _later(ctx, random.uniform(1.2, 1.7), v, _where, to=npc.id, part=SPOT.get(self.part, "body"), sort="broken" if broken(v, self.part) else self.sort)
        inside = AN.worst(v.body) if v.body.inner and npc.profession in MEDIC else None
        if inside and self._once("in", 2.4):
            _word(ctx, npc, "a_in", by=self.vid, sort=inside, now=now)
        if self.pt > (3.4 if self.how == "out" else 2.9) + (1.4 if inside else 0.0):
            self.inside = inside
            self._plans(npc, v)
            self._to("tend")
        return "run"

    def _plans(self, npc, v):
        """What there is to do about it."""
        lying = low(v)
        # (the same thing done kneeling by them, or standing before them: poses.js)
        press, bind, rub, see, by = ("press", "bind", "chafe", "kneelby", "kneelby") if lying else ("staunch", "dress", "rub", "letsee", "steadying")
        p = []
        if v.body.bleeding() > 0.12 or self.inside:
            p = [press, bind]
        elif broken(v, self.part):
            p = [bind]
        elif self.sort == "cold":
            p = [rub]
        elif self.sort in ("shock", "neural", "toxin"):
            p = [by]
            if self.sort == "shock" and SPOT.get(self.part) in ("arm", "hand", "leg", "foot"):
                p = [rub if random.random() < 0.6 else see] + ([by] if by != see or lying else [])
        elif self.sort in ("burn", "cut", "shot", "whip"):
            p = [bind]
        else:
            p = [see]
        self.plan = p
        k = 0.75 if npc.profession in MEDIC else 1.0
        self.durs = [random.uniform(*SECS.get(x, (2.5, 3.5))) * k for x in p]
        self.i = 0

    def _tend(self, npc, ctx, v, dt, now):
        if not self._hold(npc, ctx, v, dt):
            return self._lost()
        if self.i >= len(self.plan):
            medic = npc.profession in MEDIC
            inside = v.body.inner and AN.grave(v.body) > 0.25
            treat(ctx, npc, v, self.part, self.sort, now)
            if not self.me and v.body.unconscious:
                if inside and not medic:
                    self._fetch(npc, ctx, now)
                self._to("stay")
                return "run"
            if not self.me:
                v.cared_t = now if medic or not inside else -1e9
            lame = not self.me and low(v) and AN.legs_back(v.body) > 0.0
            if inside and not medic:
                self._fetch(npc, ctx, now)
            elif self.inside:
                _word(ctx, npc, "a_in_done", by=self.vid, sort=self.inside, now=now)
            else:
                _word(ctx, npc, "a_done" if self.plan[-1] in ("bind", "dress") else "a_eased", by=self.vid, sort=self.sort, now=now)
            self._to("stay" if lame else "up" if low(v) and not self.me else "after")
            return "run"
        self._pose(npc, self.plan[self.i], now)
        if self.i == len(self.plan) - 1 and self._once("tend", 0.9):
            _word(ctx, npc, "a_tend" if not v.body.unconscious else "a_tend_out", by=self.vid, sort="broken" if broken(v, self.part) else self.sort, now=now)
        if self.pt > self.durs[self.i]:
            self.i += 1
            self.pt = 0.0
        return "run"

    inside = None                # (what a doctor has found to be hurt in there: AN.worst)
    lead = 1

    def _fetch(self, npc, ctx, now):
        """They have done what they can, and it is not enough."""
        _word(ctx, npc, "a_notme", by=self.vid, loud=True, now=now)
        ctx.hear_noise(npc.pos, 1.0, "help", npc.id)

    # ---- a hand up
    def _up(self, npc, ctx, v, dt, now):
        if not self._hold(npc, ctx, v, dt):
            return self._lost()
        self._pose(npc, "helpup", now)
        if self._once("up", 0.1):
            _word(ctx, npc, "a_up", by=self.vid, now=now)
        if self._once("rise", 0.7) and v.d.get("kd") is not None:
            v.d["kd"] = round(now + 0.15, 2)
        if self.pt > 2.4:
            br = ctx.brains.get(self.vid)
            if br is not None and not low(v):
                br.switch(Tended(by=npc.id, part=self.part), ctx)
            self._to("after")
        return "run"

    # ---- and what happened?
    def _after(self, npc, ctx, v, dt, now):
        if not self._hold(npc, ctx, v, dt, reach=0.95):
            return self._lost()
        uni = npc.profession in UNIFORM and npc.age >= 18
        r = rec(ctx, self.vid)
        if self._once("first"):
            r["done"] = npc.__dict__.setdefault("af_was", {})[self.vid] = now
            who, _ = who_did_it(ctx, v, now) if not self.me else (None, None)
            saw = who is not None and any(m.get("who") == who and "crime" in (m.get("tags") or ()) and now - m.get("t", -1e9) < 200.0 for m in npc.mind.mem.items[-30:])
            self.asks = not self.me and not v.body.unconscious and v.age >= 5 and (uni or not saw) and now - r["asked"] > 45.0
            kin = (npc.mind.rel.get(self.vid) or {}).get("kin") or (npc.mind.rel.get(self.vid) or {}).get("like", 0.0) > 0.55
            self.last = "comfort" if kin and not self.me else "steadying" if random.random() < 0.6 else None
        if self.asks and self._once("who", 1.3):
            r["asked"] = now
            _word(ctx, npc, "a_who", by=self.vid, now=now)
            _later(ctx, random.uniform(1.4, 1.9), v, answers, to=npc.id, sort=self.sort)
        t = self.pt - (6.4 if self.asks else 1.2)
        if t < 0.0:
            if self.pt < 1.2 and self.last:
                self._pose(npc, "steadying", now)
            else:
                npc.wp = npc.wp_on = None
            return "run"
        if self.last:
            self._pose(npc, self.last, now)
        if not self.me and self._once("thanks", (7.4 if self.asks else 2.0)):
            _word(ctx, v, "v_thanks", by=npc.id, now=now)
        if self._once("bye", (9.4 if self.asks else 4.0)):
            _word(ctx, npc, "a_bye", by=self.vid, now=now)
            return "done"
        return "run"

    # ---- they would rather not
    def _letbe(self, npc, ctx, v, dt, now):
        if not self._hold(npc, ctx, v, dt, reach=1.9):
            return self._lost()
        GP.show(npc, "talk", 0.1, now, self.lead)
        npc.wp_on = None
        if self._once("letbe", 0.9):
            _word(ctx, npc, "a_letbe", by=self.vid, now=now)
        if self._once("who", 3.6) and v.age >= 5 and not low(v):
            _word(ctx, npc, "a_who", by=self.vid, now=now)
            rec(ctx, self.vid)["asked"] = now
            _later(ctx, random.uniform(1.4, 2.0), v, answers, to=npc.id, sort=self.sort)
        if self.pt > 8.5:
            rec(ctx, self.vid)["done"] = npc.__dict__.setdefault("af_was", {})[self.vid] = now
            v.mind.adjust(npc.id, like=0.04, trust=0.05)
            return "done"
        return "run"

    # ---- a guard, and somebody else is seeing to them
    def _ask(self, npc, ctx, v, dt, now):
        if not self._hold(npc, ctx, v, dt, reach=1.5):
            return self._lost()
        r = rec(ctx, self.vid)
        r["asked"] = max(r["asked"], now - 50.0)        # (not two of them)
        npc.wp_on = None
        GP.show(npc, "wary", 0.1, now, self.lead)
        if self._once("who", 0.8):
            if v.body.unconscious or not v.body.alive or self.me:
                return self._about(npc, ctx, v, now)
            _word(ctx, npc, "a_who", by=self.vid, now=now)
            r["asked"] = now
            _later(ctx, random.uniform(1.4, 1.9), v, answers, to=npc.id, sort=self.sort)
        return "run" if self.pt < 6.0 else "done"

    def _about(self, npc, ctx, v, now):
        """Whoever lies there cannot say: did anybody see it?"""
        self.saw = saw_it(ctx, npc, v, now) if not self.me else None
        self._to("crowd")
        return "run"

    def _crowd(self, npc, ctx, v, dt, now):
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim, npc.wp_on = "idle", None
        GP.show(npc, "lookout", 0.1, now, self.lead)
        if self._once("ask", 0.4):
            _word(ctx, npc, "a_ask", loud=True, now=now)
            rec(ctx, self.vid)["asked"] = now
        o, it = self.saw or (None, None)
        if o is not None:
            if self.pt > 1.4:
                npc.wp = None
                GP._turn(npc, math.atan2(-(o.pos[0] - npc.pos[0]), -(o.pos[2] - npc.pos[2])), min(1.0, dt * 6.0))
                npc.look = ("ent", o.id)
            if self._once("tells", 1.9):
                tells(ctx, o, now, g=npc.id, it=it)
            return "run" if self.pt < 5.5 else "done"
        if self._once("noone", 4.2):
            _word(ctx, npc, "a_noone", now=now)
        return "run" if self.pt < 5.8 else "done"

    # ---- with somebody who does not wake up
    def _stay(self, npc, ctx, v, dt, now):
        if not self._hold(npc, ctx, v, dt):
            return self._lost()
        r = rec(ctx, self.vid)
        self._pose(npc, "holdhand" if (npc.mind.rel.get(self.vid) or {}).get("like", 0.0) > 0.2 or self.role == "side" else "kneelby", now)
        medic = npc.profession in MEDIC
        npc.__dict__.setdefault("af_was", {})[self.vid] = now
        if self.role == "tend":
            r["done"] = now
            if self._once("doctor", 0.8) and not medic and not any(o.profession in MEDIC and math.dist(o.pos, npc.pos) < 5.0 for o in ctx.active.values() if o is not npc and o.alive):
                _word(ctx, npc, "a_doctor", now=now)
                ctx.hear_noise(npc.pos, 1.0, "help", npc.id)
        lame = not self.me and not v.body.unconscious and AN.legs_back(v.body) > 0.0
        if self._once("stay", 3.8):
            _word(ctx, npc, "a_lie" if lame else "a_stay", by=self.vid, now=now)
        if not v.body.unconscious and v.body.alive and not lame:
            self.how = "down"                           # (they have come round, or can get up again)
            self._to("up" if self.role == "tend" else "after")
            return "run"
        if self.pt > (14.0 if self.role == "tend" else 18.0):
            if npc.profession in UNIFORM and now - r["asked"] > 45.0:
                return self._about(npc, ctx, v, now)
            return "done"
        return "run"

    # ---- the dead
    def _pulse(self, npc, ctx, v, dt, now):
        if not self._hold(npc, ctx, v, dt):
            return self._lost()
        self._pose(npc, "pulse", now, 0.3)
        r = rec(ctx, self.vid)
        if self._once("pulse", 0.5):
            _word(ctx, npc, "a_pulse", by=self.vid, now=now)
        if self._once("dead", 3.0):
            r["found"] = True
            _word(ctx, npc, "a_dead", by=self.vid, now=now)
            npc.mind.feel("sadness", 0.3, self.vid, "%s is dead" % ctx.name_of(self.vid), None, now)
            npc.mind.remember(now, "found", "I found %s dead" % ctx.name_of(self.vid), self.vid, [round(x) for x in v.pos], -0.6, 0.75, tags=["death"])
        if self.pt > 4.6:
            rel = npc.mind.rel.get(self.vid) or {}
            if rel.get("kin") or rel.get("like", 0.0) > 0.6:
                npc.__dict__.setdefault("af_wept", {})[self.vid] = now
                self._to("weep")
            else:
                self._to("bow")
        return "run"

    def _bow(self, npc, ctx, v, dt, now):
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim, npc.wp_on = "idle", None
        GP.show(npc, "bowed", 0.1, now, self.lead)
        npc.gp_face = (("sad", 0.6), now + 0.6)
        if self._once("rest", 1.4):
            _word(ctx, npc, "a_rest", by=self.vid, now=now)
        if self.pt > 4.8:
            if npc.profession in UNIFORM and npc.age >= 18 and now - rec(ctx, self.vid)["asked"] > 45.0:
                return self._about(npc, ctx, v, now)
            return "done"
        return "run"

    def _weep(self, npc, ctx, v, dt, now):
        if not self._hold(npc, ctx, v, dt):
            return self._lost()
        kid = self.role == "child"
        if kid or self.pt > 5.0:
            npc.wp_on = None
            GP.show(npc, "sob", 0.9, now, self.lead)
        else:
            self._pose(npc, "holdhand", now, 0.6)
        npc.gp_face = (("crying", 1.0), now + 0.8)
        npc.__dict__.setdefault("af_wept", {})[self.vid] = now
        if self._once("weep", 0.8):
            _word(ctx, npc, "k_up" if kid else "a_dead" if self.how == "dead" else "a_stay", by=self.vid, loud=kid, now=now)
            if kid:
                ctx.hear_noise(npc.pos, 1.0, "help", npc.id)
        if self._once("again", 7.0):
            _word(ctx, npc, "k_up" if kid else "a_rest", by=self.vid, now=now)
        if kid and not low(v):
            return "done"
        return "run" if self.pt < 14.0 else "done"

    def _lost(self):
        """(they have got up and gone)"""
        if self.phase in ("look", "tend") and self.chase < 8.0 and self.role == "tend":
            self._to("go")
            self.chase += 1.0
            self.goal0, self.repath = (1e9, 0.0, 1e9), 0.0
            return "run"
        return "done"

    def stop(self, npc, ctx):
        npc.wp = npc.wp_on = None
        r = _state(ctx).get(self.vid) if hasattr(ctx, "gp_covering") else None
        if r is not None and r["by"] == npc.id:
            r["by"] = None
        super().stop(npc, ctx)


def _where(mgr, v, now, to=None, part="body", sort=None):
    """Where it hurts."""
    _word(mgr, v, "v_where", by=to, sort=sort, now=now, part=part)


@A.register
class Tended(A.Action):
    """Somebody is looking at it, and they let them: they stand still for it, hold it out, look away, look again."""
    name = "tended"
    label = "being looked after"
    group = "safety"
    interruptible = False

    def start(self, npc, ctx):
        self.by, self.part = self.kw.get("by"), self.kw.get("part") or "chest"
        self.wait = bool(self.kw.get("wait"))           # (they have stopped running, and whoever it is is still on the way)
        npc.vel[0] = npc.vel[2] = 0.0
        npc.combat = None
        npc.pose = npc.held = None
        self.away = 0.0
        return self.by in getattr(ctx, "active", {})

    def step(self, npc, ctx, dt):
        self.t += dt
        now = ctx.now()
        h = ctx.active.get(self.by)
        br = ctx.brains.get(self.by)
        cur = br.current if br is not None else None
        d = math.dist(h.pos, npc.pos) if h is not None else 99.0
        if d < 2.6:
            self.wait = False
        if h is None or cur is None or cur.name != "aid" or cur.vid != npc.id or self.t > 45.0 or d > (32.0 if self.wait else 4.0):
            return "done"
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim, npc.pose = "idle", None
        at_it = cur.phase in ("look", "tend")
        # (turned to them - or their side, or their back, if that is where it is)
        way = turned(self.part, cur.f) if at_it else 0.0
        behind = way > 3.0
        GP._turn(npc, math.atan2(-(h.pos[0] - npc.pos[0]), -(h.pos[2] - npc.pos[2])) + way, min(1.0, dt * 5.0))
        if at_it:
            limb = SPOT.get(self.part) in ("arm", "hand")
            pose = "holdout" if limb else "beheld"
            GP.show(npc, pose, clamp(npc.mind.emotions.get("fear", 0.0) * 0.7), now, -1 if self.part.startswith("l_") else 1)
            npc.wp_on = (pose, self.by, self.part, cur.f, round(cur.u, 2), round(cur.v_, 2))
            npc.look = ("ent", self.by) if not behind else None
            npc.gp_face = (("pain", 0.6) if cur.phase == "tend" and cur.pt < 2.0 else ("worried", 0.6), now + 0.6)
        elif self.wait:
            GP.show(npc, "sag" if npc.d.get("energy", 1.0) < 0.5 or sum(map(ord, npc.id)) % 2 else "hunch", clamp(npc.mind.emotions.get("fear", 0.0)), now, 1)
            npc.wp_on = None
        elif getattr(npc, "wp", None) is not None and npc.wp[2] is None:
            npc.wp = npc.wp_on = None
        if not at_it:
            npc.look = ("ent", self.by)
        return "run"

    def stop(self, npc, ctx):
        if getattr(npc, "wp", None) is not None and npc.wp[2] is None:
            npc.wp = None
        npc.wp_on = None
        super().stop(npc, ctx)


# ================================================================== come running
SOUNDS = ("scream", "help", "gunshot", "fight", "shout", "bang")


def on_scene(n, h, now):
    """A guard who has come to a noise, and somebody there with something in their hand: that is reason enough."""
    s = getattr(n, "scene", None)
    return s is not None and now - s[1] < 25.0 and s[2] in SOUNDS and math.dist(h.pos, s[0]) < 9.5


def _sees(mgr, n, at, y=1.3):
    """(they have to look that way: whoever has their back to it turns round first)"""
    a = math.atan2(-(at[0] - n.pos[0]), -(at[2] - n.pos[2])) - mgr._view_yaw(n)
    if abs(math.atan2(math.sin(a), math.cos(a))) > 1.2:
        return False
    eye = (n.pos[0], n.pos[1] + 1.62, n.pos[2])
    return P.raycast_visibility(mgr.s.world, eye, (at[0], at[1] + y, at[2])) > 0.25


def come(mgr, n, act, dt):
    """On the way to where the noise was, and there: who is it?  True: there is somebody, and what to do about them has been
    settled (n.gp_want)."""
    act.eyes = getattr(act, "eyes", 0.45) - dt          # (nobody knows in the same moment)
    if act.eyes > 0.0 or n.d.get("species") or n.age < ADULT:
        return False
    act.eyes = 0.3
    now, pos, kind = mgr.now(), act.kw["pos"], act.kw.get("kind")
    if getattr(act, "scene", None) is None:
        act.scene = True
        n.scene = (tuple(pos), now, kind)
    if kind not in SOUNDS or math.dist(n.pos, pos) > 17.0 or not fit(mgr, n, now):
        return False
    n.scene = (tuple(pos), now, kind)
    uni = n.profession in UNIFORM and n.age >= 18
    if uni:
        best = None
        for h in GP._state(mgr).values():
            if not h.out or h.id == n.id or math.dist(h.pos, pos) > 9.5 or math.dist(h.pos, n.pos) > 18.0:
                continue
            if h.n is not None and (h.n.profession in UNIFORM or h.n.d.get("species") or h.n.age < ADULT or HD.at_ease(mgr, h.n, n)):
                continue
            if _sees(mgr, n, h.pos) and (best is None or math.dist(h.pos, pos) < best[0]):
                best = (math.dist(h.pos, pos), h)
        if best is not None:
            h = best[1]
            n.look, n.look_t = ("ent", h.id), now
            n.next_perceive = 0
            n.d.setdefault("aware", {})[h.id] = max(0.7, GP._aware(n, h.id))
            rel = n.mind.rel.get(h.id) or {}
            if rel.get("kin") or rel.get("like", 0.0) > 0.55 or (n.d.get("party") and h.id == mgr.s.player.id):
                if now - getattr(n, "scene_said", -1e9) > 40.0:
                    n.scene_said = now
                    _word(mgr, n, "s_friend", by=h.id, now=now)
                    GP.overlay(n, "disapprove", 2.6, 0.1, now)
            else:
                n.gp_want = ("halt", h.id)
                return True
    if beast(mgr, n):
        return False
    # whoever it was that cried out
    best = None
    for v in mgr.active.values():
        if v is n or math.dist(v.pos, pos) > 9.0 or math.dist(v.pos, n.pos) > 16.0:
            continue
        w = need(mgr, v, now)
        if w is None or (w[1] == "dead" and rec(mgr, v.id)["found"]) or not _sees(mgr, n, v.pos, 0.4 if low(v) else 1.3):
            continue
        if best is None or w[0] > best[0]:
            best = (w[0], v.id, w[1])
    if best is None:
        return False
    vid = best[1]
    n.look, n.look_t = ("ent", vid), now
    n.d.setdefault("aware", {})[vid] = max(0.7, GP._aware(n, vid))
    r = rec(mgr, vid)
    busy = r["by"] not in (None, n.id) and now - r["t"] < 3.0
    if uni or n.profession in MEDIC or (care(mgr, n, vid, best[2]) > 0.45 and not busy and danger(mgr, n, vid, mgr.active[vid].pos, now) is None):
        if busy and (not uni or now - r["asked"] < 60.0) and not (n.profession in MEDIC and mgr.active[r["by"]].profession not in MEDIC):
            return False
        n.gp_want = ("aid", (vid, "ask" if busy and uni else "tend"))
        return True
    return False


def about(mgr, n, act):
    """Nobody there: a proper look round, this way and that, and a word about it."""
    i = int(act.t / 1.05)
    if i != getattr(act, "turn", -1):
        act.turn = i
        n.look = ("yaw", act.__dict__.setdefault("yaw0", n.yaw) + (0.0, 1.25, -1.25, 2.6, 0.3)[i % 5])
    if act.t > 3.2 and not getattr(act, "spoke", False):
        act.spoke = True
        if random.random() < 0.5 and n.age >= ADULT:
            HD.say(mgr, n, "s_quiet")


def halt(mgr, n, hid, now):
    """A guard, come to a scream, and somebody standing there with something in their hand."""
    h = GP._state(mgr).get(hid)
    br = mgr.brains.get(n.id)
    if h is None or not h.out or br is None:
        return False
    if not br.switch(A.Brandish(target=hid, secs=60.0, holstered=True, say=False), mgr):
        return False
    s = getattr(n, "scene", None)
    _word(mgr, n, "s_halt", by=hid, sort="gun" if s is not None and s[2] == "gunshot" and h.gun else None, loud=True, now=now)
    return True
