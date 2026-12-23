p = '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-v1img/tests/test_hollow_people.py'
s = open(p, encoding='utf-8').read()
def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)
one("    check(len(Gz) >= 50 and not gbad and not still", "    check(len(Gz) >= 58 and sum(1 for c in Gz if \"cold and pain\" in (c[\"em\"] or \"\")) >= 6 and not gbad and not still")
one("""with braids, tails and long loose hair, the widest hats' "
          "brims, a hooded cloak and the fullest dress on the broadest build, 1.50 and 1.92 m, every geode grown (%d cases; %d triangles near "
          "it, %d samples; %s)\"""", """with braids, tails and long loose hair, the widest hats' "
          "brims - on a woman grief, cold and pain have sunk back, too, looking up from under them - a hooded cloak and the fullest dress on the "
          "broadest build, 1.50 to 1.92 m, every geode grown (%d cases; %d triangles near it, %d samples; %s)\"""")
one("    check(len(Gz) >= 50 and not gband,", "    check(len(Gz) >= 58 and not gband,")
one("    check(len(B) >= 27 and len(Gz) >= 50 and not hd,", "    check(len(B) >= 27 and len(Gz) >= 58 and not hd,")
one("""    feelings that move her body at their strongest, and with her head following someone who walks round behind her (long
    hair, the widest brims, a cloak, the fullest dress, every geode grown); nothing of it is inside her head; an empty
    cocoon draws its bands back into its tracks;
""", """    feelings that move her body at their strongest, and with her head following someone who walks round behind her (long
    hair, the widest brims - sunk back in grief, cold and pain, too - a cloak, the fullest dress, every geode grown);
    nothing of it is inside her head; her feelings changing while it holds her, the bands go with her, never through her,
    as close as before, and are fitted anew only as she moves; an empty cocoon draws its bands back into its tracks;
""")
open(p, 'w', encoding='utf-8').write(s)
