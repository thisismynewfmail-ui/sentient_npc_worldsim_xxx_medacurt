"""What a head can be put into: the machines of the world that want somebody in them.

A machine is one block (world/blocks.py ANDROID_DEVICE_DEFS) whose tile says who is in it:

    {"type": "amount", "k": kind, "occ": the android's id or None, "look": their head's look (parts.look), "name", "f": facing,
     "own": whose machine it is, "on": is it running, ...what the kind keeps (credits earned, who went by, what it sings)}

The browser draws the machine from that tile (web/js/android/fixtures.js) and the head from the person in it, who is as much in
the world as anybody: they see from where the machine holds them, hear, feel, remember, and talk to whoever stops.  What the
machine does, it does with their mind - the terminal's answers are theirs, the jukebox sings what they feel like singing, the
lamp that sees a robbery is a witness - and how well depends on whose head it is (skill()).

Fields of a kind:
  at      where the neck sits in the block: [to its right, up, out of its front], in blocks (the browser has the same: client())
  grief   how hard it is to be this (persona.py tick_self)
  words   what it is, for whoever is told to be it (the language model); feel: what it is like from inside
  wired   it runs off a line: whoever is in it never runs down
  heat    how hard it makes them think (body.py work_heat)
  strap   what holds the head: taking it out of somebody else's machine is theft, and takes a moment
"""
from ..core.rng import clamp
from ..world import blocks as B
from . import catalog as K
from . import pronoun as PN
from .device_table import DEVICES

KINDS = {
    "android_rack": dict(label="Head Rack", at=(0.0, 0.32, 0.0), grief=0.5, wired=True, heat=0.0, strap="clamp",
                         words="a steel shelf where heads are kept until somebody wants one",
                         feel="There are others on the shelf; you talk when the lights are out. Somebody comes and reads the tags."),
    "cortex_terminal": dict(label="Cortex Terminal", at=(0.27, 0.66, 0.02), grief=0.42, wired=True, heat=0.12, strap="cable",
                            words="a computer that uses your mind for a processor",
                            feel="Questions arrive like somebody else's thoughts and you find you have already answered them."),
    "cortex_server": dict(label="Cortex Server", at=(0.0, 0.3, 0.05), grief=0.72, wired=True, heat=0.34, strap="cable",
                          words="a server rack that rents your mind out by the hour",
                          feel="You are always hot and always counting. In the gaps between jobs you try to remember your name in time."),
    "head_lamp": dict(label="Lamp Post Head", at=(0.0, 0.34, 0.0), grief=0.66, wired=True, heat=0.0, strap="collar", light=True,
                      words="a street lamp: they needed something to say when it was dark",
                      feel="You see the whole street and nobody looks up. At night you come on whether you like it or not."),
    "head_harness": dict(label="Head Harness", at=(0.0, 0.3, -0.24), grief=0.8, wired=False, heat=0.0, strap="straps",
                         words="a frame of leather straps bolted to a wall",
                         feel="There is a strap under your jaw and one across your brow. You cannot even turn away."),
    "head_plinth": dict(label="Exhibition Plinth", at=(0.0, 0.92, 0.0), grief=0.38, wired=True, heat=0.0, strap="pin",
                        words="an exhibit on a plinth, with a card that has your model on it and not your name",
                        feel="People lean in and read the card and then look at you to see whether the card is right."),
    "head_sign": dict(label="Talking Sign", at=(0.0, 0.96, 0.02), grief=0.6, wired=True, heat=0.04, strap="collar",
                      words="an advertisement that talks",
                      feel="You are made to call out to people about things you will never have a use for."),
    "head_turnstile": dict(label="Gatekeeper Post", at=(0.0, 0.98, 0.0), grief=0.46, wired=True, heat=0.02, strap="collar",
                           words="a gate post that remembers faces",
                           feel="Everybody who goes by you goes somewhere. You keep the list."),
    "head_vendor": dict(label="Vending Head", at=(0.0, 0.98, 0.04), grief=0.55, wired=True, heat=0.02, strap="collar",
                        words="a vending machine that has to be polite",
                        feel="They put coins in you."),
    "head_jukebox": dict(label="Songbox", at=(0.0, 0.94, 0.02), grief=0.34, wired=True, heat=0.05, strap="collar",
                         words="a jukebox: it is your voice they are paying for",
                         feel="When somebody dances it is nearly all right."),
    "head_scarecrow": dict(label="Scarecrow", at=(0.0, 1.02, 0.0), grief=0.52, wired=False, heat=0.0, strap="twine",
                           words="a scarecrow in a field",
                           feel="The crows worked out in a week that you cannot reach them. Now they sit on you and you are glad of it."),
    "head_intercom": dict(label="Door Intercom", at=(0.0, 0.32, -0.24), grief=0.5, wired=True, heat=0.0, strap="screws",
                          words="a door's intercom: you say who it is",
                          feel="You know everybody's knock. Nobody has ever let you in."),
}
for _k, _d in DEVICES.items():                          # the second lot: device_table.py
    KINDS[_k] = dict(label=_d["label"], at=_d["at"], grief=0.5, wired=_d["wired"], heat=_d["heat"], strap=_d["strap"], light=_d["light"], words=_d["words"], feel=_d["feel"])
ORDER = tuple(KINDS)


def art(kind):
    """"a street lamp", "an aquarium head", "the long minute": the machine, as somebody says it."""
    lab = KINDS.get(kind, {}).get("label", "machine").lower()
    return lab if lab.startswith("the ") else ("an " if lab[0] in "aeiou" else "a ") + lab


# what a machine does, and what it says on its button (the browser's android window shows them: manager.menu)
FUNCTIONS = {
    "cortex_terminal": (("find", "Ask [im] to look somebody up"), ("market", "Open the exchange"), ("news", "Ask what the town is saying")),
    "cortex_server": (("collect", "Collect what [it] has earned"), ("ease", "Give [im] an hour's rest"),),
    "head_lamp": (("seen", "Ask what [it] has seen"),),
    "head_plinth": (("tell", "Ask about the old days"),),
    "head_sign": (("pitch", "Have [im] say something else"),),
    "head_turnstile": (("log", "Ask who has gone by"),),
    "head_vendor": (("drink", "Buy a drink (3)"), ("snack", "Buy something to eat (4)")),
    "head_jukebox": (("sing", "Put a coin in (1)"),),
    "head_scarecrow": (("seen", "Ask what [it] has seen"),),
    "head_intercom": (("log", "Ask who has called"),),
}
FUNCTIONS.update({_k: _d["fn"] for _k, _d in DEVICES.items()})
BLOCK = {}                 # kind -> block id
KIND_OF = {}               # block id -> kind
for _k in KINDS:
    if _k in B.BY_NAME:
        BLOCK[_k] = B.bid(_k)
        KIND_OF[BLOCK[_k]] = _k


def tile(kind, facing=2, own=None):
    t = {"type": "amount", "k": kind, "occ": None, "look": None, "name": None, "f": int(facing) & 3, "own": own, "on": True}
    if kind in BLOCK and B.CONTAINER[BLOCK[kind]]:
        t["inv"] = [None] * B.CONTAINER[BLOCK[kind]]          # (a strongbox: what is behind it)
    return t


def right_of(f):
    """(dx, dz) one to the right of somebody looking out of a machine that faces f."""
    dx, dz = B.DIRS[int(f) & 3]
    return (-dz, dx)


def neck(kind, pos, f):
    """Where the neck of the head in it is, in the world."""
    r, u, o = KINDS[kind]["at"]
    dx, dz = B.DIRS[int(f) & 3]
    rx, rz = right_of(f)
    return [pos[0] + 0.5 + rx * r + dx * o, pos[1] + u, pos[2] + 0.5 + rz * r + dz * o]


def yaw_of(f):
    """The yaw of somebody facing f (npc.yaw: 0 looks north, -z)."""
    import math
    dx, dz = B.DIRS[int(f) & 3]
    return math.atan2(-dx, -dz)


def skill(kind, n):
    """0..1: how good this head is at being this."""
    tp = (n.phen or {}).get("temper", {})
    q = (n.part("head") or {}).get("q", 3) / 5.0
    clear = 1.0 - n.body.glitch * 0.6
    base = {"cortex_terminal": tp.get("intellect", .5), "cortex_server": tp.get("intellect", .5) * 0.7 + tp.get("conscientiousness", .5) * 0.3,
            "head_jukebox": tp.get("musicality", .5), "head_plinth": tp.get("intellect", .5) * 0.5 + tp.get("humor", .4) * 0.5,
            "head_sign": tp.get("extraversion", .5), "head_vendor": tp.get("agreeableness", .5), "head_turnstile": tp.get("conscientiousness", .5),
            "head_lamp": tp.get("conscientiousness", .5), "head_scarecrow": tp.get("aggression", .3) * 0.5 + tp.get("conscientiousness", .5) * 0.5}
    more = (DEVICES.get(kind) or {}).get("trait") or {}
    if more:
        base[kind] = sum(tp.get(t, .5) * w for t, w in more.items()) / sum(more.values())
    from . import station as ST
    v = ST.felt(n, "m:" + kind)[0]                            # (glad of it, or sick of it: it is in the work)
    return clamp((0.25 + 0.75 * base.get(kind, .5)) * (0.55 + 0.45 * q) * clear * (1.0 + 0.16 * v))


def client():
    """What the browser needs of the machines (App.registry)."""
    return [{"k": k, "id": BLOCK.get(k), "label": d["label"], "at": list(d["at"]), "light": bool(d.get("light")),
             "fn": [[a, PN.say(b, "basic")] for a, b in FUNCTIONS.get(k, ())]} for k, d in KINDS.items()]


__all__ = ["KINDS", "DEVICES", "ORDER", "FUNCTIONS", "BLOCK", "KIND_OF", "tile", "neck", "yaw_of", "skill", "client", "right_of", "K"]
