MD = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/04_mind.md"
s = open(MD, encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:100])
    s = s.replace(a, b)
rep('''Emotion names are not checked, a wrong one is a feeling nobody reads: the 23 of `life/mind.py:19` (joy sadness anger fear disgust surprise shame affection trust boredom curiosity pride guilt loneliness contentment discomfort anxiety grief gratitude hope ...). **There is no `relief`** (two drafts use it): `contentment`, or `("fear", -0.1, why)` |''',
'''Emotion names are not checked, a wrong one is a feeling nobody reads. They are (`life/mind.py:19`): `joy sadness anger fear disgust surprise shame embarrassment affection trust boredom curiosity pride guilt loneliness contentment discomfort anxiety grief gratitude hope` (`jealousy` and `attraction` have no place here). **There is no `relief`, `defiance`, `amusement`** (five drafts had one): `contentment` or `("fear", -0.1, why)`, `anger` or `pride`, `joy` |''')
rep('''(2) `check_mind.py` until it is green: 3 s, the only way to run the
words, lines and mind rules on ONE kind (the suites have no option for it);''', '''(2) `check_mind.py` until it is green: 1 s of CPU, the only way to run the
words, lines and mind rules on ONE kind (the suites have no option for it; a fixture that holds nobody gets its texts and words checked);''')
open(MD, "w", encoding="utf-8").write(s)
print(s.count("\n") + 1)
