P='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon/docs/hollow-kinds/lexicon.md'
s=open(P,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
rep("""A lectern-chair in the crook of one long spine of bone, under the chute of the Vault Hall. Stolen things come down the
chute into a hopper. Three tendrils set them before a seated woman, one at a time, on a small tray, and a bone ear at her
left cheek keeps""","""A scuted saddle in the crook of one long spine of bone, under the chute of the Vault Hall. Stolen things drop down the
chute into a hopper. Three tendrils set them before a seated woman, one at a time, on a small tray, and an ear on a long
bent horn beside her left cheek keeps""")
rep("""   | `silence` | the town's lexicon grows x (1 - 0.7 silence) |""","""   | `silence` | the town's lexicon grows x (1 - 0.7 silence); a thing she gave no name shows "nothing" in the answers |""")
rep("""5. **What it is worth in town.**""","""   Two sorts have no throat of their own and leave by the last one (`rt` 4) or the first that fits: the hive's own goods go
   to its stores, and what is worth keeping stays in the vault. The panel names both.

5. **What it is worth in town.**""")
rep("""* **Cost:** hoarse + 0.08""","""* **Only somebody awake is asked.** Unconscious, eased or alone in the hall, there is no answer, no wear and nothing learned;
  and water is refused to someone who cannot swallow.
* **Cost:** hoarse + 0.08""")
rep("""* **Events:**""","""* **What she is good for:** the hive notes the Well as her best place only if at least half of what it asked her came back
  true.
* **Events:**""")
rep("the ear goes grey for a minute |","the ear goes grey for a minute; once a game hour, since one hour can only be spoiled once |")
i=s.index("* One spine from a root behind her"); j=s.index("The tile's state (`tile.st`):")
s=s[:i]+"""* One spine from a root behind her, over her head, to the hopper; the chute's end is held in its crook. A thread of light
  runs on its inner side while the Well runs, and goes out when it stops.
* Her seat is a narrow saddle on a banded tail of the same root, pointed scutes round it and a ribbed hide on it, open below;
  seven overlapping scutes stand at her back, and a rail carries her feet. Skirts hang free of all of it.
* A load drops down the throat one thing at a time and the hopper shudders; when the tendrils take the lowest, the others
  settle. The thing on the tray is the item's own picture (without one, a wrapped parcel), and is not counted in the hopper.
* A small spine before her carries the tray; two roots join it to the great one round the seat. Wedged, the tray stands
  halfway with the thing askew.
* Five throats at five heights, ringed with cartilage, each with a pointed lid and, on a brow outside its rim, the glyph of
  the `plaques` lock. The machine lights them in the lock's order, 0.8 s each and then 1.6 s dark, while it is not routing.
  Swapped, every glyph hangs one throat on.
* The ear, a webbed fan of seven spokes on a coiled root, stands at her left cheek, never before her face. It brightens as
  she speaks, turns away and goes dark when her voice is rested or she is eased, and goes grey when its record is salted.
* A unit works only at the hopper's tendrils and on the outer throat (its lid's hinge, its neck), out before her knees;
  never on her.

"""+s[j:]
rep("| `q` | things on the tray and waiting, 0..9 |","| `q` | things on the tray and waiting, 0..9 (the hopper shows one less while one is on the tray) |")
rep("| `salt` | 1 while a salted record greys the ear |","""| `salt` | 1 while a salted record greys the ear |
| `swap` | 1 while the plaques are swapped: `rt` is 4 for everything |
| `jam` | the tray is wedged |

Her hold carries `ask`: 0 while the ear lets her be.""")
open(P,'w',encoding='utf-8').write(s)
