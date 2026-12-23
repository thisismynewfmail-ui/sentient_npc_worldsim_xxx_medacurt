"""What people say with a weapon on them, beside it, and after it (ai/gunpoint.py).

Every occasion has lines for anyone and lines for the kinds of people who would say something else: a child, the proud, the
calm, the anxious, the pious, the rough, the old, someone in uniform, a friend of whoever holds it.  line() picks by who they
are and never says the same thing twice running.  In a line: {who} whoever holds the weapon, {w} what it is ("a scrap pistol"),
{gun} the bare name of the thing, {kin} the child or partner they think of, {trade} what they do, {them} whoever it is on.
"""
import random
import re

PLACE = re.compile(r"\{(\w+)\}")
START = re.compile(r"(?<!\.)([.!?]\s+)([a-z])")         # (a name that comes to stand at the head of a sentence)

LINES = {
    # ---- it has just come round on them
    "jolt": {"any": ["Whoa!", "Hey-", "What-", "Oh no.", "Oh god.", "Wh- what are you doing?", None],
             "kid": ["Eek!", "Mum!", "Don't!", None], "rough": ["The hell-", "Oi!"], "calm": ["Easy.", None],
             "uniform": ["Weapon!", "Gun!", None], "friend": ["Hey! It's me!", "{who}?!"], "old": ["Goodness!", "Mercy!"]},
    "freeze": {"any": ["...", None, None, "Oh god oh god oh god...", "I'm not moving. See? I'm not moving.", "O-okay..."],
               "kid": [None, "...", "I want to go home..."], "anxious": ["I can't... I can't move...", "Please, please, please..."],
               "calm": ["All right. Nobody's moving.", None]},
    "up": {"any": ["Okay! Okay - my hands are up!", "Don't shoot!", "See? My hands. Nothing in them.", "Don't shoot, please!",
                   "All right, all right! Look - hands!", "Take it easy. My hands are right here."],
           "rough": ["Fine. Hands. Happy?", "Yeah, yeah. They're up."],
           "calm": ["My hands are where you can see them.", "No sudden moves. From either of us."],
           "proud": ["There. Now what?", "You'll regret this."], "uniform": ["You know who I work for, right?", "Hands are up. Think about this."],
           "trade": ["I'm only the {trade}! Don't shoot!"], "friend": ["{who}, what are you DOING?", "This isn't funny, {who}!"]},
    "up_blade": {"any": ["Put the {gun} down. Please.", "Okay, okay - keep that away from me!", "Easy with that!"],
                 "friend": ["{who}, put that down!"]},
    "blind": {"any": ["Is that... is that what I think it is?", "Okay. Okay. I'm not turning round.", "I heard that. My hands are up. I'm not moving.",
                      "Whoever you are - easy."], "uniform": ["You're making a mistake, whoever you are."], "calm": ["All right. Nice and slow. What do you want?"],
              "anxious": ["Oh no oh no oh no..."], "proud": ["At my back? Coward."]},
    "uneasy": {"any": ["Could you point that somewhere else?", "Would you mind putting that away?", "Is that... really necessary?", "You're making me nervous with that.",
                       "Sorry, is that thing loaded?", None], "kid": ["Is that real?", None], "friend": ["Everything all right, {who}?", "Going somewhere with that, {who}?"],
               "trade": ["Can I help you with something? Without the {gun}?"], "old": ["Do put that thing away, dear."], "calm": ["You won't need that here."],
               "rough": ["What's that for?"], "uniform": ["Keep that pointed at the ground."], "anxious": ["Please don't wave that about...", "I - is something wrong?"],
               "trade_guns": ["Muzzle at the ground, if you'd be so kind."]},
    "tired": {"any": ["My arms... can I put them down?", "How long do I have to stand like this?", "Please, my arms are shaking..."],
              "proud": ["Are we going to stand here all day?"], "old": ["My shoulders aren't what they were..."]},
    "away": {"any": ["I'm just going to back away now...", "Easy... easy...", "I'm leaving, okay? I'm going.", "Whatever this is, I want no part of it.",
                     "Just let me walk away."], "kid": ["Leave me alone!", "Go away!"], "calm": ["I'm stepping back. Slowly. That's all."],
             "anxious": ["No, no, no, no...", "Stay there. Please stay there!"], "rough": ["Alright, alright. I'm gone."],
             "friend": ["{who}, you're scaring me."]},
    "beg": {"any": ["Please! Please don't kill me!", "I'll do anything you want!", "I don't want to die...", "Please... please..."],
            "kin": ["Please - {kin} needs me!", "Think of {kin}! Please!", "I have {kin} at home! Don't do this!"],
            "pious": ["Have mercy! In the name of all that's holy!"], "old": ["I'm old. I'm no harm to anyone. Please."],
            "trade": ["I'm nobody! I'm just the {trade}!"], "friend": ["{who}, please! I thought we were friends!"]},
    "pray": {"any": ["...watch over me now...", "...forgive me, and forgive them...", "...into your hands...", None],
             "kin": ["...look after {kin}...", None]},
    "cower": {"any": ["Don't shoot! Don't shoot!", "Please stop!", "No! No!", "Make it stop..."], "kid": ["Mummy!", "I want my mum!", "Waaah!"],
              "anxious": ["Go away go away go away...", None]},
    "ward": {"any": ["Point it somewhere else!", "Don't - don't point it at me!", "I can't look!", "Take it away!"],
             "feared": ["Not that thing! NOT THAT THING!", "Keep it away! Please, not again!", "No - no, not the {gun}!"]},
    "talk": {"any": ["Let's talk about this.", "Nobody has to get hurt here.", "Whatever you need, we can work it out.", "You don't want to do this.",
                     "Tell me what's going on. I'm listening.", "Put it down and we'll forget this happened."],
             "kin": ["Whatever brought you here - you have people too, don't you?"], "old": ["I've seen this before. It never ends the way you want."],
             "uniform": ["Lower it and nobody gets hurt. You have my word."], "pious": ["There's a better way than this. There always is."],
             "friend": ["{who}. Look at me. It's me.", "This isn't you, {who}."]},
    "defy": {"any": ["Go on, then. Do it.", "You haven't got it in you.", "What are you waiting for?", "I'm not afraid of you.",
                     "Is that supposed to scare me?"], "proud": ["Do you have any idea who I am?", "I will not kneel to someone like you."],
             "rough": ["I've had worse than you for breakfast.", "Pull that trigger and see what happens."],
             "uniform": ["You've just made the biggest mistake of your life.", "Every guard in this town will be on you."],
             "teen": ["You won't. You won't!", "Whatever. Shoot me then."], "drunk": ["Yeah? YEAH? Come on, then!", "Thass... a very small gun."],
             "friend": ["Really, {who}? Really?"]},
    "shield": {"any": ["Leave {kin} out of this!", "Point it at me! Not at {kin}!", "Get behind me, {kin}!", "You'll have to go through me!",
                       "Don't you dare. Don't you DARE."], "calm": ["Stay behind me, {kin}. It's all right."]},
    "behind": {"any": [None, "...", "Make them go away...", "I'm scared..."], "kid": ["Mum...", "I'm scared!", "Make them stop!", None]},
    "draw": {"any": ["Drop it! Drop it now!", "Two can play at that!", "Put yours down first!", "Don't make me use this!"],
             "uniform": ["Weapon down! DOWN!", "Drop it or I fire!"], "rough": ["Bad idea, friend.", "Mine's bigger."],
             "calm": ["I'd rather not use this. Lower yours."]},
    "rush": {"any": ["NOW!", "Raaah!", "Give me that!", "Enough!"], "uniform": ["Take them!"]},
    "run": {"any": ["Help! Help!", "Run!", "Somebody help me!", "They've got a weapon!", None], "kid": ["MUM!", "Heeelp!"],
            "uniform": ["Falling back!"]},
    "wall": {"any": ["There's nowhere left to go...", "Please - there's nowhere to go!", "Okay... okay... you win."], "kid": ["Mummy..."]},
    "wonder": {"any": ["What... is that?", "Is that supposed to do something?", "What have you got there?", "Is it a lamp?", "What's that you're holding?"],
               "kid": ["Ooh, what's that? Can I see?", "Is that a toy?"], "old": ["In my day we had nothing like it. What is it?"],
               "curious": ["Fascinating. What does it do?", "I've never seen one of those. May I?"]},
    "laugh": {"any": ["Ha! Very funny.", "You got me, you got me.", "Ha ha - put it away, you clown."], "friend": ["Ha! Don't scare me like that!", "Idiot! Put it away!",
              "You nearly gave me a heart attack, {who}!"], "kid": ["Hee hee! Bang! You got me!"]},
    "scold": {"any": ["Watch where you're pointing that.", "Hey. Don't point that at people.", "Do you mind?", "Careful with that thing!",
                      "That's how accidents happen."], "old": ["Didn't anyone teach you not to point that at people?"],
              "uniform": ["Muzzle down. Now.", "Watch that muzzle."], "rough": ["Point that somewhere else before I feed it to you."],
              "friend": ["Watch it, {who}!", "{who}! The end goes THAT way!"], "trade_guns": ["Finger off the trigger, muzzle down. Every time."]},
    "again": {"any": ["Not this again.", "You always do this, and you never do.", "I'm getting tired of this, you know."], "rough": ["Shoot or get lost. I'm busy."]},
    "wince": {"any": ["Hey - watch it!", "Whoa, careful!", "Mind where you point that!", None, None], "kid": ["Eep!", None], "uniform": ["Watch your muzzle!", None]},
    "closer": {"any": ["Don't come any closer!", "Stay back! Please!", "That's close enough...", "No - no closer..."], "kid": ["Go away!"],
               "proud": ["One more step."]},
    "shot": {"any": ["AAH! Don't shoot! Don't shoot!", "Oh god! Oh god!", "Stop! STOP!"], "kid": ["AAAAH!", "WAAAH!"], "calm": ["Stop shooting! We can still talk!"],
             "proud": ["You're insane!"]},
    "dry": {"any": ["It's... it's empty?", "It didn't fire. It didn't fire!"], "rough": ["Heh. Empty."], "proud": ["Out of bullets? What a shame."]},
    "drop": {"any": ["Okay! I'm putting it down. See? Slowly...", "Fine. It's down. It's on the ground.", "There. There! It's yours!"],
             "uniform": ["Don't... I'm lowering it."], "proud": ["This isn't over."]},
    "no": {"any": ["No.", "I... I can't do that.", "Not a chance.", "Why would I do that?"], "proud": ["I don't take orders from you.", "Make me."],
           "rough": ["Get stuffed.", "How about no."], "calm": ["You don't need me to do that."], "uniform": ["That's not going to happen."]},
    "kneel": {"any": ["Okay... okay, I'm on my knees.", "I'm down. I'm down!", "Don't shoot, I'm doing it!"], "proud": ["You'll pay for this."]},
    "flat": {"any": ["I'm down! I'm down!", "Okay, I'm on the ground!", "Don't shoot - I'm lying down, see?"]},
    "purse": {"any": ["Take it! Take it all!", "Here! That's everything, I swear!", "It's yours, just don't shoot!"], "greedy": ["Do you know how long it took me to earn that?!"],
              "proud": ["Take it, thief. I hope it chokes you."], "kin": ["That was for {kin}'s supper..."]},
    "purse_lie": {"any": ["That's... that's all I've got on me.", "I don't carry much. Look - that's all of it."], },
    "purse_none": {"any": ["I haven't got anything! Look!", "My pockets are empty, I swear!"], },
    "go": {"any": ["Thank you! Thank you!", "I'm going! I'm going!", "Yes! Yes, I'm gone!"], "proud": ["I won't forget your face."]},
    "eased": {"any": ["O-okay... okay...", "You'd better mean that.", "Slowly. Put it away slowly."], "friend": ["What is WRONG with you, {who}?"],
              "rough": ["Yeah. You do that."]},
    # ---- it is over
    "relief": {"any": ["Phew...", "Oh, thank goodness...", "I thought... I thought that was it.", "I'm alive. I'm alive...", None],
               "pious": ["Thank you. Thank you for watching over me."], "kid": ["*sniff*", "I want to go home..."], "calm": ["Well. That happened.", None],
               "old": ["I'm too old for this..."]},
    "after_anger": {"any": ["You're insane! Do you hear me? INSANE!", "Don't you EVER do that again!", "What is wrong with you?!", "Somebody should lock you up!"],
                    "proud": ["You will answer for this!"], "rough": ["Come back without the {gun} and we'll see who's tough!"]},
    "after_tears": {"any": ["I thought I was going to die...", "I just... I need a minute...", "Why would anyone do that..."], "kid": ["Waaah..."]},
    "after_kin": {"any": ["Are you all right, {kin}? Did they hurt you?", "It's over, {kin}. It's over. I've got you."]},
    "pat": {"any": ["Am I hit? Am I hit?!", "Did it... no. No, I'm fine. I'm fine.", "Is there blood? There's no blood..."]},
    # ---- it is on someone else
    "gasp": {"any": ["Oh!", "Oh my god!", "They've got a weapon!", None, None], "kid": ["Look! Look!", None]},
    "protest": {"any": ["Leave them alone!", "Hey! Put it down!", "What are you doing to {them}?!", "They haven't done anything to you!", "Stop that!"],
                "uniform": ["You! Weapon down!"], "old": ["Shame on you! Put that away!"]},
    "plead_for": {"any": ["No! Not {them}! Please!", "Please don't hurt {them}!", "Take me instead! Let {them} go!"], "kid": ["Don't hurt {them}!", "Leave {them} alone!"]},
    "fetch": {"any": ["GUARD! Someone get a guard!", "I'm getting the guard!", "Guards! GUARDS!"]},
    "leave": {"any": ["I'm not getting involved in this...", "Time to go.", "Come on, let's go, let's go...", None, None]},
    "stare": {"any": [None, None, "Is this really happening?", "Somebody do something..."]},
    "film": {"any": ["Are you getting this?", "This is going everywhere.", "Oh, this is SO going up tonight.", None]},
    "take_kid": {"any": ["Come here, {kin}. Don't look. Come on.", "{kin}! Here! Now!", "We're going, {kin}. Quickly."]},
    # ---- it is out, but on nobody
    "admire": {"any": ["Now that's a beauty.", "Is that {w}? Nice.", "Where did you get that?", "Fine piece, that."], "trade_guns": ["{w}. Good balance on those. Who looks after it for you?",
               "Lovely. You keep the action oiled?"], "teen": ["Whoa. Is that REAL?", "That is so cool."], "flashy": ["Oh, I need one of those."],
               "kid": ["Wow! Is that real?"]},
    "disapprove": {"any": ["You can put that away. There's no call for it here.", "Must you wave that about?", "People live here, you know."],
                   "old": ["We never needed those in my day."], "pious": ["Those who live by it die by it."], "kid_near": ["Put that away. There are children here!"]},
    "shop": {"any": ["Not in my shop, thank you.", "Put that away or take your business elsewhere.", "Customers don't wave those about in here."],
             "anxious": ["I - I don't want any trouble in here..."]},
    "watchful": {"any": ["Mind what you do with that.", "I've got my eye on you.", "That stays pointed at the ground while you're in town.",
                         "You won't be needing that here.", None]},
    "tense": {"any": ["...", None, "Just keep walking...", "Don't look at it. Don't look at it."]},
    "envy": {"any": ["Wish I could afford one of those.", "Some people have all the luck."]},
    # ---- a bang
    "bang_what": {"any": ["What was that?!", "Did you hear that?", "Was that a shot?", "Get down!"], "kid": ["What was that?!", "Mummy?"], "old": ["Eh? Was that thunder?"]},
    "bang_known": {"any": ["That was {w}.", "{w}. Close, too.", "Sounds like {w}."]},
    "bang_used": {"any": ["Shooting again...", "Just another night around here.", "Somebody's at it again."], },
    "bang_down": {"any": ["Get down! Get DOWN!", "They're shooting!", "Take cover!"], "uniform": ["Shots fired!", "Contact!"]},
    "clear": {"any": ["Is it over?", "I think it's stopped...", "Is everyone all right?"], "uniform": ["Stay down until I say so."], "kid": [None]},
    # ---- they know whose it was
    "whose": {"any": ["Wait. That's {them}'s {gun}.", "Where did you get that? That was {them}'s.", "I know that {gun}. {them} never let it out of their sight."],
              "kin": ["That's {them}'s. That's {them}'s! What did you do?!", "Give that back! That belonged to {them}!"]},
    # ---- the one who holds it, to someone who has given up
    "spare": {"any": ["Stay down!", "Hands where I can see them!", "Don't you move.", "Smart. Stay like that."], "uniform": ["Stay on the ground!", "You're done. Don't move."],
              "rough": ["Not so tough now, are you?"], "calm": ["Good. Nobody else has to get hurt."]},
    "off": {"any": ["Get out of my sight.", "Go. Before I change my mind.", "Run home."], "uniform": ["Move along. And don't let me see you again."],
            "calm": ["Go on. It's finished."]},
}


def styles(n, rel=None, kin=None):
    """{style: how much it is theirs} - who they are, as far as what they say goes."""
    t, out = n.tags, {}
    age, prof = n.age, n.profession
    if age < 13:
        return {"kid": 3.0}
    if age < 18:
        out["teen"] = 1.0
    if age > 64:
        out["old"] = 1.0
    if prof in ("guard", "soldier"):
        out["uniform"] = 1.6
    if prof in ("gunsmith", "hunter", "soldier"):
        out["trade_guns"] = 1.0
    elif prof:
        out["trade"] = 0.35
    for k, tags in (("proud", ("proud", "aristocratic")), ("rough", ("rough", "rude", "punk")), ("calm", ("calm", "disciplined")), ("anxious", ("anxious", "shy")),
                    ("pious", ("pious",)), ("greedy", ("greedy",)), ("curious", ("curious",)), ("flashy", ("flashy", "trendy"))):
        v = max(t.get(x, 0.0) for x in tags)
        if v > 0.35:
            out[k] = v * 1.3
    if getattr(n.body, "bac", 0.0) > 0.08:
        out["drunk"] = 2.0
    if rel and rel.get("like", 0.0) > 0.4:
        out["friend"] = 1.5
    if kin:
        out["kin"] = 1.2
    return out


def line(n, key, rel=None, also=(), **f):
    """Something they would say here, or None (nothing).  also: other styles that fit the moment ("feared", "kid_near")."""
    table = LINES.get(key)
    if not table:
        return None
    st = styles(n, rel, f.get("kin"))
    for k in also:
        st[k] = 2.5
    kid = "kid" in st
    opts = []
    for k, ls in table.items():
        w = (0.25 if kid and "kid" in table else 1.0) if k == "any" else st.get(k, 0.0)
        if w > 0.0:
            opts += [(x, w / len(ls)) for x in ls]
    said = getattr(n, "gp_said", None)
    if said is None:
        said = n.gp_said = []
    fresh = [o for o in opts if o[0] is None or o[0] not in said] or opts
    fresh = [o for o in fresh if o[0] is None or all(f.get(k) for k in PLACE.findall(o[0]))]
    if not fresh:
        return None
    r = random.random() * sum(w for _, w in fresh)
    for x, w in fresh:
        r -= w
        if r <= 0:
            break
    if x is None:
        return None
    said.append(x)
    if len(said) > 8:
        del said[0]
    try:
        x = x.format(**{k: (v if v is not None else "") for k, v in f.items()})
    except (KeyError, IndexError):
        pass
    return START.sub(lambda m: m.group(1) + m.group(2).upper(), x[0].upper() + x[1:])


# ------------------------------------------------------------------------------------------------- orders in plain words
ORDERS = (
    ("ease", ("putting it away", "put it away now", "not going to hurt", "won't hurt", "wont hurt", "just kidding", "just joking", "only joking", "calm down", "relax",
              "sorry", "my mistake", "it's okay", "its okay", "you're safe", "youre safe", "don't be afraid", "dont be afraid", "don't worry", "dont worry", "easy now")),
    ("drop", ("drop it", "drop your", "drop the", "weapon down", "put it down", "put the gun", "put the weapon", "put your weapon", "put your gun", "throw it", "disarm",
              "lose the")),
    ("flat", ("get down", "on the ground", "on the floor", "lie down", "face down", "hit the deck", "down on")),
    ("kneel", ("kneel", "on your knees", "hands behind your head", "hands on your head")),
    ("money", ("money", "wallet", "purse", "coins", "your cash", "hand it over", "hand over", "give me everything", "valuables", "this is a robbery", "empty your pockets")),
    ("go", ("get out", "get lost", "go away", "leave", "run", "scram", "beat it", "walk away", "you can go", "go home", "get out of here", "off you go")),
    ("hands", ("hands up", "hands in the air", "stick 'em up", "stick em up", "put your hands", "freeze", "don't move", "dont move", "stay where", "stand still",
               "nobody move", "stop right there", "hands where", "reach for the")),
)


def order_in(text):
    """The order somebody has just been given in these words, or None."""
    t = " " + str(text).lower().replace("’", "'") + " "
    for k, words in ORDERS:
        if any(w in t for w in words):
            return k
    return None
