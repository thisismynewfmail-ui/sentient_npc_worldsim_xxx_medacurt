def F(p,rs):
    t=open(p).read()
    for a,b in rs:
        assert t.count(a)==1,(p,t.count(a),a[:90]); t=t.replace(a,b)
    open(p,'w').write(t)
F('sentient/hollow/dev_galley.py',[
('''self.inboard[i] = bool(P._place(dev, i).get("ship") or spared(dev, i, ah))''','''p = P._place(dev, i)
            self.inboard[i] = bool(p.get("ship") or p.get("limp") or spared(dev, i, ah))'''),
('(shipped, or drawn in because the hull spares her)','(shipped, or drawn in: she has fainted, or the hull spares her)'),
('"limp in her hands" if p["limp"] else "run out")','"drawn in: she has fainted" if p["limp"] else "run out")'),
('"She has fainted over the oar. It moves without her."','"She has fainted. The oar has gone in, and nothing is asked of her."'),
('evs, s["ev"] = list(s.get("ev") or ()), []','evs, s["ev"] = list(s["ev"]), []'),
])
F('sentient/hollow/kspec/galley.py',[
('Crowned rowers pull eight bone oars through gaskets of flesh, and the crank "','Crowned rowers pull eight bone oars through oarlocks strung with sinew, and the crank "'),
('"modes": ("row", "resist", "slump",','"modes": ("row", "resist", "rest", "slump",'),
('"hm": {"row": "work", "resist": "resist", "slump"','"hm": {"row": "work", "resist": "resist", "rest": "listen", "slump"'),
('''                 "slump": (0.0, 0.8, 0.3,''','''                 "rest": (0.0, 0.2, 0.7, (15.0, 24.0), None, None),              # (the oar is in, or the crank stands)
                 "slump": (0.0, 0.8, 0.3,'''),
('"slump": "slumped over her shipped oar",\n                  "whisper": "whispering across the keel", "sing": "singing the stroke under her breath",','"rest": "sitting with her hands in her lap",\n                  "slump": "slumped over her knees", "whisper": "whispering across the keel", "sing": "singing under her breath",'),
('"class": {"resist": "resisting", "slump": "quiet"}','"class": {"resist": "resisting", "rest": "quiet", "slump": "quiet"}'),
('"lines": ("enter", "row", "resist", "slump",','"lines": ("enter", "row", "resist", "rest", "slump",'),
])
F('sentient/hollow/klines/galley.py',[
('''        ("Give me a minute. The oar's in. Let it lie.", "The oar's in. Let the damned thing lie, and let me lie with it."),
''','''        ("Give me a minute. Only a minute.", "Give me one damned minute. Is that so much?"),
'''),
('("Pull short on the third beat. I\'ll pull long. They can\'t see it.",\n         "Go short on the third beat, I\'ll go long. Those bastards can\'t count.")','("Short on the third beat, long on the fourth. Pass it on. They can\'t see it.",\n         "Short on the third beat, long on the fourth. Pass it on. Those bastards can\'t count.")'),
('''    "galley.slump": [
        (''','''    "galley.rest": [
        ("It's in. It's really in. I keep reaching for it.", "The damned oar's in, and I keep reaching for it."),
        ("Look at my hands. I'd forgotten what colour they are.", "Look at the state of my hands. Hell, I'd forgotten they were mine."),
        ("I can hear the others better when I'm not pulling.", "I can hear every one of you better without that bloody oar."),
        ("Seven rowing and one sitting. I don't like being the one sitting.",
         "I'm sat here like a duchess while the rest of you break your damned backs."),
        ("Somebody will come and put it back. Let me count till then.", "Some bastard'll come and put it back. Until then I'm counting."),
    ],
    "galley.slump": [
        (''' ),
('''    "galley.slump": ["Whose hands''','''    "galley.rest": ["Open. Close. Open. They still work.", "Which one of us tires first? Watch the oars, not the faces.",
                    "The lever at the stern. That's what they go to, every time.", "Use this. Don't sleep. Look at everything."],
    "galley.slump": ["Whose hands'''),
('through a gasket of living flesh in the hull\'s side, "','through an oarlock strung with sinew, "'),
('''"slump": "slumped over her shipped oar",
    "whisper": "whispering across the keel", "sing": "singing the stroke under her breath",''','''"rest": "sitting with her hands in her lap",
    "slump": "slumped over her knees", "whisper": "whispering across the keel", "sing": "singing under her breath",'''),
('"weeping between two strokes"','"weeping with her head down"'),
('"Eight oars come home, one after another, like a hand closing."','"Every oar comes home, one after another, like a hand closing."'),
('"Tallow, worked round the lip of the gasket. The oar runs quieter."','"Tallow, worked into the oarlock. The oar runs quieter."'),
('"Eight oars withdrawn. Cause not found."','"All oars withdrawn. Cause not found."'),
('to sing the stroke so the others can bear it','to sing so the others can bear it'),
])
