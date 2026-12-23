import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
sub('''the right-hand side says how to put it right. "0.0 + needs" = write 0.0 in the row and let a chore's `needs` or `ECO.draw` pay at the event.''',
'''the right-hand side says how to put it right. "0.0 + needs" = write 0.0 in the row and let a chore's `needs` or `ECO.draw` pay at the event. **A number that is not 0.0 must be a PLACE's share**: `U-E` asks row x places (`v_places.py`: a beam as `8.0` with `eco_units` 1 fails by 51 %; `4.0` with `eco_units` 0 unless both work, else None, makes the same water and passes).''')
sub('''salt .02 and water .1 are a running STRING's: `eco_units` 1 for both; the string's own power curve in `eco_power`;''','''salt .02 and water .1 are a running STRING's: .0025 and .0125 a place, `eco_units` 0 while the ring is open; the string's own power curve in `eco_power`;''')
sub('''8 and .08 are a BEAM's with both ends worked: `eco_units` 1 a full beam, else 0 |''','''8 and .08 are a BEAM's with both ends worked: 4.0 and .04 a place, `eco_units` 0 unless both work |''')
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
L=s.split("\n"); print(len(L),"lines, longest",max(map(len,L)))
