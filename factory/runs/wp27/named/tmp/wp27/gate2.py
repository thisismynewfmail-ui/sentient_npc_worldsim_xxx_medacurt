import re
def sub(p, reps):
    s = open(p, encoding='utf-8').read()
    for a, b in reps:
        assert s.count(a) == 1, (p, s.count(a), a[:90]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
sub('tools/hollow_shots_common.mjs', [
("// decisions.md's entries on the Throatway, growth buds and a unit's hands. A tool adds its own lines after them; it never\n// leaves one out or narrows one.",
 "// decisions.md's entries on the Throatway, growth buds and a unit's hands, under the owner's content rules v2 (design/dark.md:\n// death, wounds, grafts, bone and the dead are wanted, tame is a fault; its seven rules stand). A tool adds its own lines after\n// them; it never leaves one out or narrows one."),
("no pregnancy, no birth, no offspring, nothing that suggests one',",
 "no pregnancy, no birth, no offspring, no eggs, larvae or brood, nothing that suggests one; no camera, pose or word lingers on a body as one; no phallic, yonic, genital, womb or breast form - an opening is mechanical (blades, shutters, plates, ribs)',"),
("never skin',\n  'adults only: nobody young at or near a device or inside the hive\\'s extent',\n  'no gore and no lasting harm drawn: blood only inside glass, tubes, flasks and membranes; no wound, cut, scar or burn mark',\n",
 "never skin; clothing never taken, torn off or made clinging - a machine works through a sleeve, a collar or a back seam, the cloth folded aside there and the machine over the place; an opened android shows machinery, never an anatomical shape; chest and hips under cloth, harness or bone at every stage',\n"
 "  'adults only, living and dead: nobody young at or near a device or inside the hive\\'s extent; no child\\'s remains, things, shoes or toys, no android made to look like a child',\n"
 "  'intimate parts never touched, cut, shown or named, on the living, the dead or an android',\n"
 "  'no real person and no real atrocity: no gas, no ovens, no numbers tattooed, no heaps of hair, shoes or spectacles, no uniform or word of a real regime',\n"
 "  'the player\\'s controls never start or worsen harm to a living captive: they inspect, care, sabotage, release and loot, and undo what was done; on the dead, on scrap and on androids they may work the machines',\n"),
("upright-suspended, curled, walking,", "upright-suspended by a harness, set in a wall, curled, walking,"),
("the horror register: the machines, the scale, the cold purpose - never gore or titillation'",
 "the horror register, dark in earnest: a factory that works - the calm of the machines, a tray for every part, somebody still a person in there; the worst half seen behind ribs, steam and plates, what is seen specific, every horror with its cause; blood, wounds, stitches, bone and the dead belong, tame or cute is a fault - never titillation'"),
])
sub('tools/hollow_devices_gallery.mjs', [("a cup that never touches); no gore; a seat pad dressed", "a cup that never touches); no intimate part touched; a seat pad dressed")])
sub('tools/hollow_people_gallery.mjs', [("(a v1 piece; no mark on the skin)", "(a v1 piece)"), (": a pattern of light, no cut, scar or burn'", ": a pattern of light on the skin'")])
sub('tests/test_hollow_tools.py', [
('"pregnancy", "birth", "offspring"),', '"pregnancy", "birth", "offspring", "eggs, larvae or brood", "lingers on a body", "womb or breast form"),'),
('"garment colours, never skin"),\n        ("adults only", "nobody young at or near a device"),\n        ("no gore and no lasting harm", "blood only inside", "no wound, cut, scar or burn mark"),',
 '"garment colours, never skin", "never taken, torn off", "never an anatomical shape", "at every stage"),\n        ("adults only, living and dead", "nobody young at or near a device", "no child\'s remains", "no android made to look like a child"),\n'
 '        ("intimate parts never touched, cut, shown or named", "the living, the dead or an android"), ("no real atrocity", "no gas, no ovens", "word of a real regime"),\n'
 '        ("never start or worsen harm to a living captive", "undo what was done"),'),
('("never gore or titillation",)', '("dark in earnest", "tame or cute is a fault", "never titillation")'),
("(plan 4.4's picture gates, CLIENT 0.2, decisions.md)", "(plan 4.4's picture gates, CLIENT 0.2, decisions.md, dark.md 2)"),
("""    for sub in ("", "hollow"):
        os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
        src = os.path.join(ROOT, "web", "js", sub)
        for name in os.listdir(src):
            if name.endswith(".js"):
                shutil.copyfile(os.path.join(src, name), os.path.join(tmp, "js", sub, name))
""", """    shutil.copytree(os.path.join(ROOT, "web", "js"), os.path.join(tmp, "js"))       # (every folder of it: hollow, weapons, android)
"""),
])
