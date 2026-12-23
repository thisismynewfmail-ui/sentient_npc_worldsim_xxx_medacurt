"""WP-V1IMG hand-offs, applicable: every string elsewhere that still describes the retired pod, with the text proposed for it.

    python3 -B handoff_text.py <tree>            show each entry's place in the tree (each old text must be there exactly once)
    python3 -B handoff_text.py <tree> --write    apply them all to that tree (used on a scratch export of factory-next, to run
                                                 the lines, words, captive-mind and registry suites on the proposals)

Nothing here belongs to WP-V1IMG's files: the owners (v1txt, wp21b, the docs closer) take or better them. The picture they
must match: an upright back-shell of ribbed amber resin and chitin behind her, low at the middle and rising beyond each arm into
a pointed tower with a horn, a spine of bone on a chitin core arching up behind her head to a crown of spurs, rooted to the floor
behind her; she
stands in the open in front of it, clothed, face and front free, held by four resin bands (round her hips, round her shins, a
clamp round each upper arm); nothing touches her neck, her thighs or her back; a crack dims the shell's light for a moment
(nothing shakes)."""
import sys

LINES = "sentient/hollow/captive_lines.py"
MIND = "sentient/hollow/captive_mind.py"
ROW = "sentient/hollow/kspec/cocoon.py"

E = [
    # ---- what a player hears: captive_lines.py, the lines (plain, strong)
    (LINES, '("It\'s closing round me - it\'s warm - it\'s setting hard!", "It\'s setting hard round me - gods, it\'s setting!")',
     '("The bands are growing round me - they\'re warm - they\'re setting hard!", "They\'re setting hard round me - gods, they\'re setting!")'),
    (LINES, '("I can\'t move my arms! It\'s like being poured into a mould!", "They\'ve poured me into a bloody mould!")',
     '("I can\'t move my arms! It\'s grown right round them!", "It\'s got my arms - it\'s grown right round my bloody arms!")'),
    (LINES, '("Only my face - only my face is free -", "Only my face is free - only my damned face -")',
     '("There\'s a spine behind me - a great spine - it goes up over my head -", "There\'s a damned spine standing behind me - what is this thing?!")'),
    (LINES, '("Roots - there are roots growing round my feet -", "There are roots growing round my feet - gods, it\'s rooting me down!")',
     '("Roots - it has roots, gripping the floor behind me -", "It\'s got roots in the floor - gods, it\'s alive, it\'s rooted!")'),
    (LINES, '("Amber. I\'m in amber. Like a fly in a necklace bead.", "I\'m a fly in amber. A damned fly in a bead.")',
     '("Amber. It\'s set round my arms like amber round a fly\'s legs.", "Amber round my arms - caught like a damned fly by the legs.")'),
    (LINES, '("Too close - it\'s too close to my face - I can\'t -", "Too close - it\'s too close - I can\'t, I can\'t, I CAN\'T -")',
     '("It won\'t give - I can\'t move - I can\'t, I can\'t -", "It won\'t give - I can\'t, I can\'t, I CAN\'T -")'),
    (LINES, '("It presses round me like packed earth. I can\'t move a finger.", "I can\'t move a single finger - it\'s packed round me like earth - let me OUT!")',
     '("It\'s cold and it\'s tight and I can\'t lift my arms.", "I can\'t lift my arms - it\'s shut on them like iron - let me GO!")'),
    (LINES, '("Breathe. There\'s air at the hole. There\'s air.", "There\'s air at the hole - breathe, damn you, breathe!")',
     '("Breathe. There\'s air. There\'s all the air in the world.", "There\'s air, there\'s plenty of air - breathe, damn you, breathe!")'),
    (LINES, '("Like being buried standing up.", "I\'m buried standing up - gods, I\'m buried!")',
     '("Hung up like a coat on a peg. Hung up and left.", "Hung up like a coat on a peg - gods, somebody take me down!")'),
    (LINES, '("It\'s only a shell. I\'m still inside it. Still me.", "It\'s only a shell. I\'m still in here. Still me, damn it.")',
     '("It\'s only stone and glue. It has my arms, not me. Still me.", "It\'s only bloody glue. It\'s got my arms. It hasn\'t got me.")'),
    (LINES, '("Hello? Can anyone hear me through this?", "Can anyone hear me through this damned shell?!")',
     '("Hello? Can anyone hear me?", "Can anyone hear me in this damned hall?!")'),
    (LINES, '("Help! I\'m inside the amber - help!", "I\'m inside the amber! Help, gods damn it, HELP!")',
     '("Help! It\'s got me by the arms - help!", "It\'s got me by the arms! Help, gods damn it, HELP!")'),
    (LINES, '("My voice just... sinks into it. Hello? HELLO?", ', '("This place just... swallows my voice. Hello? HELLO?", '),
    (LINES, '("Here! In the shell! The one by the wall!", "Here! In the shell by the wall! For gods\' sake, here!")',
     '("Here! By the amber! The one with the spikes!", "Here! By the amber with the spikes! For gods\' sake, here!")'),
    (LINES, '("Knock on it! Somebody knock on the shell! I\'ll hear it!", "Knock on the shell - anybody - knock, so I know you\'re there!")',
     '("Say something! Somebody say one word! I\'ll hear it!", "Say something - anybody - one word, so I know you\'re there!")'),
    (LINES, '("Please, crack it open. I won\'t fight. Please.", "Crack it open - please, I won\'t fight, I swear it!")',
     '("Please, cut me loose. I won\'t fight. Please.", "Cut me loose - please, I won\'t fight, I swear it!")'),
    (LINES, '("Don\'t leave me in here another night. Please.", "Not another night in here. Please. Please, damn you.")',
     '("Don\'t leave me standing here another night. Please.", "Not another night stood here. Please. Please, damn you.")'),
    (LINES, '("Nobody looks at the stone and sees a woman.", ', '("They look at the stones. Nobody sees the woman.", '),
    (LINES, '("The whole shell shook. My teeth rattled.", "The whole damned shell shook - my teeth rattled in my head!")',
     '("I felt it come up through the bands. My teeth rattled.", "I felt it right through the bands - my teeth rattled in my head!")'),
    # ---- what the R key shows: her short thoughts
    (LINES, '["Only my face is free.", "It\'s setting hard.", "A fly in amber."]',
     '["I can\'t move my arms.", "It\'s setting hard.", "There\'s a spine behind me."]'),
    (LINES, '["Too close. Too close.", "I can\'t scratch my nose. I\'ll go mad.", "Breathe. There\'s air at the hole."]',
     '["It won\'t give. It won\'t give.", "I can\'t scratch my nose. I\'ll go mad.", "Breathe. Just breathe."]'),
    (LINES, '["Be stone.", "A day. I can do a day.", "Still me inside."]', '["Be stone.", "A day. I can do a day.", "It has my arms. Not me."]'),
    (LINES, '["My voice sinks into it.", "Shout louder.", "Can anyone hear?"]', '["This hall swallows my voice.", "Shout louder.", "Can anyone hear?"]'),
    (LINES, '["My bones ache.", "Water. Please.", "Let me out before I\'m stone."]',
     '["My bones ache.", "Water. Please.", "Cut me loose before I\'m stone."]'),
    (LINES, '["I\'ll be a statue.", "They\'re stealing my bones.", "No one sees the woman in the stone."]',
     '["I\'ll be a statue.", "They\'re stealing my bones.", "They see the stones. Not me."]'),
    # ---- what she is doing, what hurts, what she is told she is in: captive_mind.py
    (MIND, '("cocoon", "claustro"): "panicking in the shell"', '("cocoon", "claustro"): "panicking in the bands"'),
    (MIND, '("cocoon", "endure"): "enduring the shell"', '("cocoon", "endure"): "enduring the bands"'),
    (MIND, '("cocoon", "muffled"): "calling through the resin"', '("cocoon", "muffled"): "calling out to anyone"'),
    (MIND, '("cocoon", "despair"): "weeping in the resin"', '("cocoon", "despair"): "weeping in the bands"'),
    (MIND, '"cocoon": "the resin presses on every part of me"', '"cocoon": "the bands set hard round my arms and my shins"'),
    (MIND, '("You are sealed upright inside a Lithic Cocoon, a man-high shell of amber resin rooted to the floor; only your face"\n'
           '               " is free, through an oval opening. The resin leaches the minerals out of your bones and grows crystals on its skin."),',
     '("You stand held before a Lithic Cocoon, a man-high back-shell of ribbed amber resin and chitin rooted to the floor behind"\n'
     '               " you, its spine arching up over your head. Bands of its resin have set round your hips, your shins and your upper arms;"\n'
     '               " your arms are crossed and held, your face and your front are free. The resin leaches the minerals out of your bones"\n'
     '               " and grows crystals on its skin."),'),
    # ---- the kind's row: kspec/cocoon.py
    (ROW, 'describe="A shell of amber resin rooted by tendrils; it leaches minerals from her bones and grows geodes on its skin.",',
     'describe="A back-shell of amber resin and chitin rooted by tendrils, its spine arching up behind her head; bands of its"\n'
     '             " resin hold her before it, leach minerals from her bones and grow geodes on its flanks and crown.",'),
    (ROW, '"touches": (("back", "pressure", 0.5), ("l_upper_arm", "pressure", 0.4), ("r_upper_arm", "pressure", 0.4),\n'
          '                      ("l_thigh", "pressure", 0.4), ("r_thigh", "pressure", 0.4), ("neck", "pressure", 0.35),\n'
          '                      ("abdomen", "cold", 0.3)),',
     '"touches": (("l_upper_arm", "pressure", 0.4), ("r_upper_arm", "pressure", 0.4), ("l_shin", "pressure", 0.4),\n'
     '                      ("r_shin", "pressure", 0.4), ("abdomen", "pressure", 0.3)),'),
    # ---- comments and the panel's line
    ("sentient/hollow/dev_basic.py", '"""The Lithic Cocoon: upright in its shell (Kind.body_at); it holds without power (its row\'s needs_power)."""',
     '"""The Lithic Cocoon: upright before its back-shell, held by its resin bands (Kind.body_at); it holds without power (its\n'
     '    row\'s needs_power)."""'),
    ("web/js/hollow/poses.js", '// sealed upright in resin, arms crossed over the chest: only the head moves',
     '// upright before the back-shell, its resin bands round her hips, shins and upper arms, arms crossed over the chest: only\n'
     '      // the head moves'),
    ("web/js/hollow/devpanel.js", "cocoon: 'Seals her in amber resin to the face. The resin leaches minerals from her bones and grows crystal geodes on its shell over days.',",
     "cocoon: 'Holds her upright before a ribbed back-shell of amber resin, banded at the hips, the shins and the upper arms - her face and front free. The resin leaches minerals from her bones and grows crystal geodes on the shell over days.',"),
    # ---- the design documents (or one line in docs/factory-design/design/errata.md)
    ("docs/factory-design/design/client_arch.md", "the cocoon's face opening follows a stand-in's head point.",
     "the cocoon's resin bands are fitted to the stand-in's boxes."),
    ("docs/factory-design/design/controls.md", "- **Holds** 1 (sealed (cocoon));", "- **Holds** 1 (banded upright (cocoon));"),
    ("docs/factory-design/design/controls.md", "| machine | `resin` | lamp | Resin | sealed / scored |  |", "| machine | `resin` | lamp | Resin | set / scored |  |"),
    ("docs/factory-design/design/controls.md", "| `score` | release | slot | Score the shell | occ, not scored | the shell scored round her | - | 2 |",
     "| `score` | release | slot | Score the bands | occ, not scored | the bands scored at her hips, shins and arms | - | 2 |"),
    ("docs/factory-design/design/controls.md", '| `free` | release | slot | Prise the shell open | scored (else: "Score the shell first.") |',
     '| `free` | release | slot | Snap the bands | scored (else: "Score the bands first.") |'),
    ("docs/factory-design/design/controls.md", '- **Log keys**: `crack` "A shell cracked: {n} geodes".', '- **Log keys**: `crack` "Geodes cracked off the shell: {n}".'),
]


def main(root, write):
    bad = 0
    for rel, old, new in E:
        with open(root + "/" + rel, encoding="utf-8") as f:
            text = f.read()
        n = text.count(old)
        ln = text[:text.index(old)].count("\n") + 1 if n else 0
        print("%s %s:%d %s" % ("ok  " if n == 1 else "MISS(%d)" % n, rel, ln, old.replace("\n", " ")[:90]))
        bad += n != 1
        if write and n == 1:
            with open(root + "/" + rel, "w", encoding="utf-8") as f:
                f.write(text.replace(old, new))
    print("%d entries, %d not found exactly once" % (len(E), bad))
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1], "--write" in sys.argv[2:]) else 0)
