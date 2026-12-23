"""The per-kind text modules (plan.md 0.3): sentient/hollow/klines/<key>.py holds one factory kind's words.

    LINES       {"<key>.<mode>" | "<line_kind>.<mode>" | "sight.<key>": [(plain, strong), ...]}   what she says
    THOUGHTS    {the same keys: ["...", ...]}                                                     what she thinks
    PERSONA     "You ..."     what the language model is told of her in the kind (captive_mind.P_DEVICE[mind.persona])
    WORDS       {mode: "..."}  the device panel's words for each of the kind's modes (captive_mind.WORDS)
    PAINS       "..."          what the restraint and the procedure feel like (captive_mind.PAINS[mind.pains])
    DONE, LOG   {(key, verb): "..."}, {(key, log key): "..."}   the panel's answers and log templates (panel_text)

KINDS lists the modules the loaders merge, at import: captive_lines.load_klines (LINES, THOUGHTS), captive_mind.load_klines
(PERSONA, WORDS, PAINS) and panel_text.load_klines (DONE, LOG).  Each loader checks a module before it merges it (its
own kind's keys only, plain one-line strings) and refuses it with a ValueError naming it.  A stub's module is empty: each
device package fills its own.

Of the Works' nine only the litters have a module: somebody stands in them.  The eight machines hold nobody, so nobody
speaks from them, and what their panels answer goes with their code: a verb's `do` returns Done("..."), a dial has its
effect line, and a controls table its telemetry templates (panel.Controls(logs=...)).  What the captives say of them is the
ways' (the transport's own words).
"""

KINDS = ("carousel", "tally", "shelfward", "censer", "carillon", "lavage", "drover", "consoler", "mimic", "lexicon",
         "ignition", "lung", "orrery", "spinneret", "thorn", "bellows", "bloom", "orchard", "arbour", "inmost",
         "lattice", "murmur", "galvanic", "stepmill", "galley", "yoke", "palate", "somnarium", "mindseye",
         "mirrorhands", "throatway", "vigil", "ganglion",
         # the Works
         "litter")
