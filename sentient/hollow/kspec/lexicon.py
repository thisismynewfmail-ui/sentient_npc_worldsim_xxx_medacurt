"""KindSpec row: the Lexicon Well, a stub until WP-D6.3 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="lexicon", name="Lexicon Well", label="Lexicon Well", noun="the lexicon well",
    describe="A lectern-chair under a horn of bone. Stolen things are set before her one at a time and the horn keeps "
             "what she calls them: streets, mills, tools, the greeting at the baker's - so that a Mask can talk like "
             "her neighbours.",
    alien=("Ithaex-Venn", "the well of words"), gen=(2,), tier="C", module="dev_lexicon", hooks=(),
    deck=(1,), hall=("atelier",),
    block={"id": 572, "label": "Lexicon Well", "shape": "chair", "rgb": (170, 160, 140), "light": 4},
    slots=1, holds=True, capacity=True, pose="lexicon", crowned=False, care=False, free_label="Open the cuffs",
    draw=0.01, idle=0.0, shed=1,
    # things sorted a game hour: food, tools, medicine and coin go where the tray sends them, by their number
    makes={"lexicon": 0.08, "food": 0.0, "tools": 0.0, "medicine": 0.0, "money": 0.0},
    eats={"hoard": 10.0}, stores={}, heat=0.0,
    mult=(), tray={},
    st={"it": 0, "rt": 0, "q": 0, "salt": 0},
    body={"posture": "seated"},
    doctrine={"wants": {"archive": 1.3}, "gate": None},
    live=False, distressing=True,
)
