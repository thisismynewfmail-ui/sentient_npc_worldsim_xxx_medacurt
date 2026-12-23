R='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-thorn/draft/'
def ed(f, reps):
    p=R+f; s=open(p).read()
    for a,b in reps:
        assert a in s,(f,a); s=s.replace(a,b)
    open(p,'w').write(s)
ed('sentient/hollow/klines/thorn.py',[
 ("a mill race, a hayloft, a mother's kitchen","a mill race, a hayloft, an aunt's kitchen"),
 ("I had the spotted fever at nine. I beat that one too.","I had the spotted fever once. I beat that one too."),
 ("I had the spotted fever at nine and I beat that bastard too.","I had the spotted fever once and I beat that bastard too."),
 ("Mother, the leaves are talking. No, I haven't touched the stove.","Aunt, the leaves are talking. No, I haven't touched the stove."),
 ("Mother, the leaves are talking. I never touched the bloody stove.","Aunt, the leaves are talking. I never touched the bloody stove."),
 ("My mother wove that.","My sister wove that."),
 ("Hit a moving mark","Hit something that moves"),
 ("Oh. Oh, that's better. Like a wet stone in August.","Oh. Oh, that's better. Like a cold stone in August."),
 ("Oh, thank the gods. Like a cold stone in August.","Oh, thank the gods. Like a cellar floor in August."),
 ("My arms. Look at my arms. It's all come up in welts!","My heart's running like a hare. Is that the thorn? Is that it?"),
 ("My arms! Hell, look at my arms, they're all welts!","My heart's running like a damned hare. What did you put in me?"),
 ("If I sleep I'll wake up nine years old with a cloth on my head.","If I sleep I'll wake up at home with a cloth on my head."),
 ("holds your weight without straps; two soft tendons lie across your wrists.","holds your weight by its own shape; two soft tendons lie across your wrists."),
])
ed('sentient/hollow/kspec/thorn.py',[("my arms came up in welts and it stopped dead","my heart began to run and the tree stopped dead"),
 ("%s.fever\"","%s.fever\"")])
