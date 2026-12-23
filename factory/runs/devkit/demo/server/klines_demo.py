"""The Pulse Bench's words.  -> klines/<key>.py (the mind section of this handbook has the rules: 4 pairs a mode and more)"""
_L = {"struggle": ("I pull against the loops.", "Let go of my wrists!"), "watch": ("I watch the loop fill.", "It is counting me."),
      "endure": ("I breathe and I wait.", "I will sit this out."), "plead": ("Please, my wrists.", "Please open them!"),
      "slump": ("I lean on the bar.", "I cannot hold my head up."), "despair": ("Nobody is coming.", "It never stops counting.")}
LINES = {"demo." + m: [(p, s), (p + " Again.", s + " Again!"), (p + " Still.", s + " Still!"), (p + " Now.", s + " Now!")]
         for m, (p, s) in _L.items()}
THOUGHTS = {"demo." + m: [p, p + " Slowly."] for m, (p, s) in _L.items()}
PERSONA = "You sit on a bone bench, your wrists in two warm loops that beat with your own pulse. You can turn your head and talk."
WORDS = {"struggle": "pulling at the loops", "watch": "watching the loops", "endure": "sitting it out", "plead": "asking to be let up",
         "slump": "slumped on the bar", "despair": "gone quiet"}
PAINS = "stiff wrists and a dull ache along the forearms"
DONE = {("demo", "halt"): "The loops go still."}
LOG = {("demo", "halt"): "The count stopped"}
