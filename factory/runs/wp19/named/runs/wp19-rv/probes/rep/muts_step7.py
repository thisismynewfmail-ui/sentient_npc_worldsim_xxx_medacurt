S = "tests/test_hollow_standins.py"
MUTS = [
  ("F8 moods not staggered by the seed's offset (the verifier's m15)", [
    ("web/js/hollow/standins.js", "const epoch = Math.floor((num(t, 0) + (sd % 61)) / (40 + (sd % 50)));", "const epoch = Math.floor(num(t, 0) / (40 + (sd % 50)));"),
  ], S),
]
