"""Fill in the devices gallery's review.md as its reader: LEAVE keeps a box open with its reason; everything else read is ticked."""
import re,sys
p=sys.argv[1]; out=[]; kind=None; sect=''
GATE={
 'no gestation image':'NOT MET: cocoon.png - the woman stands inside a closed translucent amber ovoid with a window for her face (every occupied cell, rows_cocoon.png, together.png). V1IMG\'s back-shell replaces it; not on this tree.',
 'no hatching image':'NOT MET: cocoon.png (a smooth ovoid; hollow_crack bursts on it), and vine.png (a cluster of clear egg-like bulbs with lights inside).',
 'attachments only':'met but for a line to look at: frame.png - the bone arm swings across in front of her chest without touching it (the art owner\'s).',
 'nothing sexual':'OPEN: the pictures are clean; two v1 panel texts are not neutral about it - the cradle\'s "A chrysalis", the berth\'s "pod" (texts\' owner).',
}
LEAVE={
 ('berth','the occupant in place'):'her head and a hand go through the head-end cap (cells 1, 3; rows_berth.png): the clip package.',
 ('berth','occupied - night, another side'):'the same: her head outside the cap.',
 ('berth','working state, close'):'her body with her head out of the picture (flagged by the tool): the kind\'s `detail`.',
 ('berth','close look'):'the same.',
 ('cocoon','occupied'):'the closed pod (above).',('cocoon','close look'):'the closed pod (above).',('cocoon','working state'):'the closed pod (above).',
 ('cocoon','one organism'):'the shell is a smooth capsule standing on its ring, not grown out of the floor.',
 ('cocoon','Giger-grade'):'a smooth amber capsule.',
 ('cradle','seat pad'):'a glossy pink quilted mattress.',
 ('loom','one organism'):'the stool block stands apart from the table, a plain cube of painted tiles.',
 ('loom','Giger-grade'):'the seat is a square block.',
 ('memory','one organism'):'a square block chair with the halo\'s ribs passing through it.',
 ('memory','Giger-grade'):'the seat is a square block with a slot in its front.',
 ('memory','the occupant in place'):'her shins are inside the chair block.',
 ('loom','the occupant in place'):'her thighs start inside the stool block; to the clip package.',
 ('skinvat','one organism'):'a glass cylinder on a square block, its pipes ending in the air.',
 ('organ','one organism'):'the pipes float before the wall, their pump bar not joined to it.',
 ('maw','working state'):'the camera looks over her head at an empty arch: the kind\'s `detail`.',
 ('maw','close look'):'the same.',
}
bl=open(p,encoding='utf-8').read().split('\n')
open_=0;t=0
for l in bl:
    m=re.match(r'## (\w+) - ',l)
    if l.startswith('## '): kind=m.group(1) if m else None
    if l.startswith('- [ ] '):
        why=None
        if kind is None: why=next((v for k,v in GATE.items() if l[6:].startswith(k)),None)
        else: why=next((v for (k,s),v in LEAVE.items() if k==kind and s in l),None)
        if why and not why.startswith('met but'): out+= [l,'  - note: '+why]; open_+=1
        else:
            out.append(l.replace('- [ ]','- [x]',1)); t+=1
            if why: out.append('  - note: '+why)
    else: out.append(l)
open(p,'w',encoding='utf-8').write('\n'.join(out)); print(t,'ticked',open_,'open')
