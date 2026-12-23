"""What there is to be carried with a head in it (rigs.py says what each does): the thing itself, what being one is like, what it is made of.

  use    how far there is each thing in it that they mind or are glad of (station.py MEASURES)
  fit    the work it is like: whoever was made for that minds it less
  make   what it takes, at the assembly cradle (items/crafting.py), and at what tier
  fn     what it can be asked to do: (key, words)
  sits   does it go on working where it is set down?

Nothing is imported here: the items, the recipes and the shops read it as well.
"""


def _r(label, words, use, fit, make, tier, fn=(), value=60.0, sits=False, sprite=("gear", "#888888", "#555555")):
    return dict(label=label, words=words, use=use, fit=fit, make=make, tier=tier, fn=tuple(fn), value=value, sits=sits, sprite=sprite)


RIGS = {
    "lantern": _r("Storm Lantern", "a storm lantern with somebody's face behind the glass", dict(tool=.4, care=.45, show=.2, serve=.3), ("road", "guard", "escort"),
                  {"b:glass": 2, "brass_ingot": 1, "candle": 1}, 1, (("hood", "Shutter it"),), 70.0, True, sprite=("lantern", "#6a4a2a", "#ffcf6a")),
    "staff": _r("Pilgrim's Staff", "a walking staff that knows everybody", dict(tool=.35, wit=.5, serve=.3, care=.2, joke=.2), ("escort", "hotel", "library"),
                {"stick": 3, "brass_ingot": 1, "rope": 1}, 1, (("where:clinic", "Where is a doctor?"), ("where:store", "Where is a shop?"), ("where:tavern", "Where is it warm?"), ("where:home", "Which way is home?"), ("where:town", "Where is the next town?")), 60.0, sprite=("rig_staff", "#8a5c34", "#d9b85a")),
    "frame": _r("Rear-Watch Frame", "a pack frame, facing backwards", dict(tool=.4, care=.4, serve=.3, still=.2), ("guard", "soldier", "porter"),
                {"iron_ingot": 2, "leather": 2, "rope": 1}, 1, (("behind", "What is behind us?"),), 90.0, sprite=("rig_frame", "#7a5a3a", "#9aa2a8")),
    "horn": _r("Crier's Horn", "a speaking-horn", dict(tool=.4, say=.9, show=.55), ("station", "stage", "guard"), {"brass_ingot": 3, "leather": 1}, 1, (("call", "Call mine to me"), ("order", "Tell them to stop it")), 80.0, sprite=("rig_horn", "#c99a45", "#7a4c2a")),
    "fork": _r("Dowsing Fork", "a dowsing fork", dict(tool=.55, wit=.25, dirt=.4, hurt=.25), ("miner", "scrap"), {"copper_ingot": 2, "wire": 2, "stick": 1}, 1, (("seek", "Listen for something else"),), 90.0, sprite=("rig_fork", "#b87333", "#8a5c34")),
    "kite": _r("Weather Kite", "a kite", dict(joke=.5, show=.3, hurt=.25, art=.25, alone=.3, tool=.3), ("park", "nursery"), {"cloth_canvas": 2, "stick": 3, "thread": 3}, 1, (("up", "Let [im] up"),), 45.0, sprite=("rig_kite", "#c8433a", "#f0e4c6")),
    "ledger": _r("Reckoner", "a reckoner on a chain", dict(wit=.8, coin=.35, serve=.3, tool=.3), ("clerk", "shop"), {"brass_ingot": 2, "gear": 3, "paper": 2}, 2, (("count", "What is all this worth?"),), 140.0, sprite=("rig_ledger", "#b98f45", "#2f5a4a")),
    "censer": _r("Swinging Censer", "a censer", dict(care=.5, art=.3, dirt=.3, tool=.4, hurt=.2), ("temple", "clinic"), {"brass_ingot": 2, "charcoal": 2, "rope": 1}, 1, (("smoke", "Light it"),), 85.0, True, sprite=("rig_censer", "#c3a14c", "#8a8a90")),
    "whisper": _r("Shoulder Whisperer", "something sewn to the shoulder of somebody's coat", dict(tool=.5, harm=.4, wit=.3, joke=.2, mind=.2), (), {"leather": 2, "thread": 3, "wire": 2}, 2, (("hear", "What are they thinking?"),), 170.0, sprite=("rig_whisper", "#3a3440", "#8a3a44")),
    "shield": _r("Hostage Shield", "a shield with somebody's face on the front of it", dict(tool=.9, hurt=1, care=.35, show=.4), ("soldier", "guard"), {"steel_ingot": 3, "leather": 2, "nails": 6}, 2, (), 160.0, sprite=("rig_shield", "#6a727a", "#a8322e")),
    "drip": _r("Drip Frame", "a drip on a hook, with a line in and a line out", dict(tool=.55, care=.95, hurt=.3), ("clinic",), {"b:glass": 1, "iron_ingot": 2, "wire": 1, "coolant": 1}, 2, (), 150.0, True, sprite=("rig_drip", "#cfd3d8", "#a8322e")),
    "trap": _r("Man-Trap", "a man-trap, with a tongue for the trigger", dict(tool=1, harm=1, alone=.7, dirt=.5, still=.6), (), {"iron_ingot": 4, "spring": 2, "rope": 1}, 2, (("set", "Set it"), ("caught", "What have you caught?")), 110.0, True, sprite=("rig_trap", "#6a6a6e", "#3a2a24")),
    "puppet": _r("Hand Puppet", "a puppet on somebody's hand", dict(tool=.7, joke=.9, show=.8, art=.5, care=.2), ("stage", "nursery"), {"cloth_canvas": 2, "thread": 2, "b:planks_oak": 1}, 1, (("show", "Make them laugh"), ("ask", "Ask them something they would not tell me")), 65.0, sprite=("rig_puppet", "#5a7a9a", "#d9a441")),
}
