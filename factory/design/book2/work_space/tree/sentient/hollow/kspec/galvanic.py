"""KindSpec row: the Galvanic String, a stub until WP-D1.3 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="galvanic", name="Galvanic String", label="Galvanic String", noun="the galvanic string",
    describe="Eight stools in eight ribbed shells, wired one to the next. Forearms on warm sealed cushions, palms on "
             "resin plates: each woman is a cell, too faint a current to feel, and one empty shell drops the whole "
             "string.",
    alien=("Khaessa-Iru", "the strung"), gen=(2,), tier="A", module="dev_galvanic", hooks=(),
    deck=(3,), hall=("coil_hall",),
    block={"id": 507, "label": "Galvanic String", "shape": "stool", "rgb": (40, 60, 50), "light": 5},
    slots=8, holds=True, capacity=True, pose="galvanic", crowned=False, care=False, free_label="Unstrap her",
    draw=0.0, idle=0.0, shed=None,
    # a closed cell; lumen from what the decks leave over; salt and water a running string, the charge a restart
    makes={"power": 0.075, "heat": 0.05, "lumen": 0.0},
    eats={"salt": 0.02, "water": 0.1, "charge": 0.2}, stores={"lumen": 20.0}, heat=0.0,
    mult=("rhythm", "grip"), tray={},
    st={"cur": 0.05, "cells": 0, "br": 0, "open": 0, "pile": 0.1, "q": 0.1},
    body={"posture": "seated"},
    doctrine={"wants": {"labor": 1.3}, "gate": None},
    live=False, distressing=True,
)
