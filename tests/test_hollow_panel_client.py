"""The device panel v2 in the browser (web/js/hollow/devpanel.js + widgets.js; plan WP-12; CONTROLS 5, 6.3 and 7.3;
CLIENT 9 and 11.1 #14; integration P-3), run in Node.js on the browser's own modules in a tiny page with a fake clock,
driven by panel messages shaped exactly as the server's panel engine sends them (FIXTURES: hdev_open messages of WP-11's
engine on its stand-in kinds - the Haem Orrery, a laboratory kind with every widget type and lock, a census, a ten-place
ward - with the values of every tab):

  * built once: 100 refreshes with the same sig keep every element (identity) and make none; values change in place;
    100 live messages make none either; a new sig rebuilds what changed only (an unchanged widget, a section whose own
    structure is unchanged, stay the same objects) and keeps the tab, the place in focus and the scroll;
  * kept across refreshes: an armed key stays armed; a dial being dragged is not moved by an echo; a hold in progress
    survives a refresh that still offers it and ends ("The panel changed under your hand.") with one that does not;
  * one-way dials: pointer drags and keys (arrows, PageDown/Up, Home) never leave the safe sweep; the unsafe way does
    nothing but a clunk; a live update that shrinks the sweep moves the knob to the new value; one message on release,
    [p, value], with the slot of the dial's scope (a device's dial: null);
  * holds on the fake clock: down on press, up on release (early: the server's "You let go too soon." shown), the ring
    filling to 1, up once for a full hold, Escape cancels;
  * sequences: only ready steps respond; locks: rings, toggles, pins and arcs turn without a message and Submit sends
    one, the answer of each type; a wrong answer shakes it and counts a try; find: hdev_find, the rows, Mark as the map's
    map_marker, the row verbs, at most four a second; presets: load, save (a built-in name refused here), delete,
    reset; cosmetics: hdev_cfg once per 160 ms and a final one, an echo never moving the control in hand;
  * keys: [ and ] switch tabs and send hdev_focus (100 ms after the last change), digits focus places, / focuses the
    census query, Escape cancels a hold first; the tab order follows the reading order (header, tabs, body, foot);
  * robustness: malformed specs (missing fields, unknown widget types, bad ids, NaN, wrong value shapes for every
    widget) never throw and show a dash; a control of a class that is not one of the six is not drawn; an unknown
    result code shows its text; markup in a label stays literal text (innerHTML is never used);
  * the light rule: 300 frames of the animated widgets (a running step, a timing lock, an order lock's clue, waves, a
    faltering lamp, gauges re-lit by changing values): no element's opacity or filter brightness moves by more than
    0.25 between two frames;
  * cost: the largest spec builds in <= 60 ms and a live message applies in <= 2 ms (medians);
  * the DOM contract of CONTROLS 6.3 (#hdev-panel.hv2, [data-w], [data-a] with [data-slot], [data-tab] with .on,
    [data-step] with data-state, .hv-result, .hv-hold[data-prog], input[data-k="find"], [data-row], [data-k]);
  * the legacy path: a v1 spec renders today's layout, and a v2 spec arriving at an open v1 panel hands the window to
    the v2 renderer without telling the server the panel closed;
  * the NPC menu's free_panel: "free" opens her device's panel on her place, Held tab; game.js routes hdev_live,
    hdev_result, hdev_found and hdev_presets to the open panel;
  * the glyph script: anchors.js's GLYPHS is panel_math.js's, stroke for stroke, for all 224 tokens;
  * the Lithic Cocoon since its redraw (audit A3: an open back-shell behind her, four bands): what the panel says the
    device does and - followed live from her snapshot, for every mode her mind has there - what she is doing, in the
    server's words (captive_mind.WORDS); its interface icon (two bands across, two claws, nothing round) and its
    plate's sigil (from the notch before the shell the way out crosses no line of light) draw no pod.

    python tests/test_hollow_panel_client.py
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
from hollowstand import NODE_PACE   # noqa: E402
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


# hdev_open messages from the server's panel engine (WP-11, sentient/hollow/panel.py) on its stand-in kinds, each with
# the values of every tab merged into vals - copied in from a scratch dump, not generated here
FIXTURES_JSON = r'''
{"census":{"alien":null,"cfg":{"lk_hall":0.5,"lk_haze":0.5,"lk_hue":"#5dff8a","lk_hum":0.7,"lk_light":0.6,"lk_membrane
":0.5,"lk_pulse":0.5,"lk_sparks":0.5,"lk_vein":"#c0303a"},"cos":[{"def":"#5dff8a","k":"lk_hue","label":"Light hue","ti
p":"The colour of its lamps and glands - what you see.","type":"color"},{"def":0.6,"hi":1.0,"k":"lk_light","label":"Li
ght intensity","lo":0.0,"step":0.05,"tip":"How bright its lamps glow - what you see. Changes ease in; nothing flashes.
","type":"range"},{"def":0.5,"hi":2.0,"k":"lk_pulse","label":"Glow pulse rate","lo":0.0,"step":0.1,"tip":"How fast its
 glow swells and fades, at most twice a second and never a flash.","type":"range","unit":"Hz"},{"def":0.5,"hi":1.0,"k"
:"lk_haze","label":"Haze density","lo":0.0,"step":0.05,"tip":"How thick its haze looks to you, never more than the dev
ice's own.","type":"range"},{"def":0.5,"hi":1.0,"k":"lk_membrane","label":"Membrane translucency","lo":0.0,"step":0.05
,"tip":"How much its membranes let you see through them.","type":"range"},{"def":"#c0303a","k":"lk_vein","label":"Vein
 colour","tip":"The colour of the veins and conduits it shows you.","type":"color"},{"def":0.5,"hi":1.0,"k":"lk_sparks
","label":"Spark density","lo":0.0,"step":0.05,"tip":"How many sparks and motes drift about it - what you see.","type"
:"range"},{"def":0.7,"hi":1.0,"k":"lk_hum","label":"Machine sound (what you hear)","lo":0.0,"step":0.05,"tip":"How lou
d its machinery is to you; she hears what she hears.","type":"range"},{"def":0.5,"hi":1.0,"k":"lk_hall","label":"Hall 
lights from its console","lo":0.0,"step":0.05,"tip":"How brightly the hall lamps near it glow for you.","type":"range"
}],"describe":"A stand-in census of bands.","dev":"h1:tk_census:4","focus":null,"head":[{"label":"State","scope":"devi
ce","states":{"broken":["broken",3],"capped":["capped",1],"eased":["eased",1],"fault":["fault",2],"halted":["halted",1
],"idle":["idle",0],"jammed":["jammed",2],"run":["working",0],"stilled":["stilled",1]},"type":"lamp","w":"h.state"},{"
label":"Power","scope":"device","states":{"dim":["power dim",1],"failed":["power failed",3],"full":["power full",0],"r
elease":["power releasing",3],"shed":["power shed",2]},"type":"lamp","w":"h.power"}],"hive":"the test hive","kind":"tk
_census","label":"Test Census","pos":[6,60,0],"presets":[{"builtin":true,"cfg":{"lk_hall":0.5,"lk_haze":0.5,"lk_hue":"
#5dff8a","lk_hum":0.7,"lk_light":0.6,"lk_membrane":0.5,"lk_pulse":0.5,"lk_sparks":0.5,"lk_vein":"#c0303a"},"name":"Hiv
e"}],"pv":2,"refresh":false,"rt":50.0,"sig":"8d6643a4","slots":0,"t":"hdev_open","tab":"machine","tabs":[{"icon":"gear
s","id":"machine","kids":[],"label":"Machine"},{"icon":"hive","id":"hive","kids":[{"cols":[{"k":"res","label":"Line"},
{"k":"way","label":"Way"},{"k":"lv","label":"Level"}],"label":"Lines","max":12,"scope":"device","type":"list","w":"lin
es"},{"dec":2,"hi":1,"label":"Alarm","lo":0,"marks":[{"label":"a woman freed","tone":2,"v":0.35}],"scope":"device","ty
pe":"meter","unit":"","w":"alarm"},{"label":"Telemetry","max":16,"scope":"device","type":"log","w":"log"}],"label":"Hi
ve"},{"icon":"warn","id":"tamper","kids":[{"cls":"sabotage","label":"Overload it","s":"overload","scope":"device","ste
ps":[{"a":"ov_open","auto":false,"hold":1.0,"id":"ov_open","label":"Open the governor housing"},{"a":"ov_push","auto":
false,"hold":3.0,"id":"ov_push","label":"Push the governor past its stop"},{"a":null,"auto":true,"hold":0.0,"id":"fuse
","label":"Stand clear"}],"type":"seq","w":"seq.overload"}],"label":"Tamper"},{"icon":"appearance","id":"looks","kids"
:[],"label":"Looks"},{"icon":"search","id":"find","kids":[{"acts":["dim","silence"],"label":"Census","modes":["name","
town","kin"],"scope":"device","type":"find","w":"find"}],"label":"Find"}],"v":1,"vals":{"alarm":0.0,"h.power":"full","
h.state":"idle","lines":[],"log":{"all":[]},"seq.overload":{"st":[["ready",null,0.0],["locked","Open the governor hous
ing first.",0.0],["locked","Open the governor housing first.",0.0]]}}},"lab":{"alien":{"g":[24,118,97,31],"name":"Vesi
rn-Tesh","tr":"the test that counts"},"cfg":{"beat":0.5,"glow":"#5dff8a","lk_hall":0.5,"lk_haze":0.5,"lk_hue":"#2f7a52
","lk_hum":0.7,"lk_light":0.6,"lk_membrane":0.5,"lk_pulse":0.5,"lk_sparks":0.5,"lk_vein":"#c0303a","mode":"dim","on":t
rue,"sw":"#112233"},"cos":[{"def":"#2f7a52","k":"lk_hue","label":"Light hue","tip":"The colour of its lamps and glands
 - what you see.","type":"color"},{"def":0.6,"hi":1.0,"k":"lk_light","label":"Light intensity","lo":0.0,"step":0.05,"t
ip":"How bright its lamps glow - what you see. Changes ease in; nothing flashes.","type":"range"},{"def":0.5,"hi":2.0,
"k":"lk_pulse","label":"Glow pulse rate","lo":0.0,"step":0.1,"tip":"How fast its glow swells and fades, at most twice 
a second and never a flash.","type":"range","unit":"Hz"},{"def":0.5,"hi":1.0,"k":"lk_haze","label":"Haze density","lo"
:0.0,"step":0.05,"tip":"How thick its haze looks to you, never more than the device's own.","type":"range"},{"def":0.5
,"hi":1.0,"k":"lk_membrane","label":"Membrane translucency","lo":0.0,"step":0.05,"tip":"How much its membranes let you
 see through them.","type":"range"},{"def":"#c0303a","k":"lk_vein","label":"Vein colour","tip":"The colour of the vein
s and conduits it shows you.","type":"color"},{"def":0.5,"hi":1.0,"k":"lk_sparks","label":"Spark density","lo":0.0,"st
ep":0.05,"tip":"How many sparks and motes drift about it - what you see.","type":"range"},{"def":0.7,"hi":1.0,"k":"lk_
hum","label":"Machine sound (what you hear)","lo":0.0,"step":0.05,"tip":"How loud its machinery is to you; she hears w
hat she hears.","type":"range"},{"def":0.5,"hi":1.0,"k":"lk_hall","label":"Hall lights from its console","lo":0.0,"ste
p":0.05,"tip":"How brightly the hall lamps near it glow for you.","type":"range"},{"def":"#5dff8a","k":"glow","label":
"Glow","type":"color"},{"def":"dim","k":"mode","label":"Mode","list":["dim","bright"],"type":"enum"},{"def":"#112233",
"k":"sw","label":"Swatch","list":["#112233","#445566"],"type":"swatch"},{"def":true,"k":"on","label":"Lit","type":"che
ck"},{"def":0.5,"hi":1,"k":"beat","label":"Beat volume (what you hear)","lo":0,"step":0.1,"type":"range"}],"describe":
"A stand-in machine with every control the panel knows.","dev":"h1:tk_lab:2","focus":0,"head":[{"label":"State","scope
":"device","states":{"broken":["broken",3],"capped":["capped",1],"eased":["eased",1],"fault":["fault",2],"halted":["ha
lted",1],"idle":["idle",0],"jammed":["jammed",2],"run":["working",0],"stilled":["stilled",1]},"type":"lamp","w":"h.sta
te"},{"label":"Power","scope":"device","states":{"dim":["power dim",1],"failed":["power failed",3],"full":["power full
",0],"release":["power releasing",3],"shed":["power shed",2]},"type":"lamp","w":"h.power"},{"bands":[{"hi":1.0,"lo":0.
8,"tone":2}],"dec":2,"hi":1,"label":"Level","lo":0,"marks":[],"needles":1,"scope":"device","type":"gauge","unit":"","w
":"level"},{"label":"Held","rows":[{"k":"name","label":"Name"},{"k":"for","label":"Held for"},{"k":"doing","label":"Do
ing"}],"scope":"slot","type":"readout","w":"h.who"}],"hive":"the test hive","kind":"tk_lab","label":"Test Laboratory",
"pos":[2,60,0],"presets":[{"builtin":true,"cfg":{"beat":0.5,"glow":"#5dff8a","lk_hall":0.5,"lk_haze":0.5,"lk_hue":"#2f
7a52","lk_hum":0.7,"lk_light":0.6,"lk_membrane":0.5,"lk_pulse":0.5,"lk_sparks":0.5,"lk_vein":"#c0303a","mode":"dim","o
n":true,"sw":"#112233"},"name":"Hive"}],"pv":2,"refresh":false,"rt":50.0,"sig":"7db2d720","slots":3,"t":"hdev_open","t
ab":"held","tabs":[{"icon":"body","id":"held","kids":[{"fields":[{"fmt":"","k":"eased","label":"Eased"}],"label":"Plac
es","layout":"row3","n":3,"names":null,"scope":"device","type":"slotmap","w":"slots"},{"label":"Vitals","rows":["hr","
bp","spo2","temp","pain","stress","con"],"scope":"slot","type":"vitals","w":"vit"},{"label":"Doing","scope":"slot","ty
pe":"note","w":"mode"},{"g":[201,58,40,128],"kids":[{"dec":2,"hi":1.0,"label":"Grip","lo":0.3,"marks":[],"scope":"slot
","type":"meter","unit":"","w":"grip_m"},{"label":"Bones","parts":["l_arm","skull"],"scope":"device","type":"bones","w
":"bones"},{"label":"Face","regions":["brow","eyes","mouth"],"scope":"slot","type":"face","w":"face"}],"label":"Her pl
ace","open":true,"type":"section","w":"her"},{"a":"speak","cls":"care","items":[{"k":"help","label":"Help is coming."}
,{"k":"hold","label":"Hold on - not much longer."},{"k":"name","label":"Remember your name."}],"label":"Speak to her",
"scope":"slot","type":"phrases","w":"a.speak"},{"a":"tap","cls":"care","items":[{"k":"hope","label":"Long, short, long
: hope."},{"k":"wait","label":"Two long: wait."}],"label":"Tap the plate","scope":"slot","type":"phrases","w":"a.tap"}
,{"dec":1,"dir":-1,"hi":1.0,"hive":1.0,"label":"Grip","lim":0.3,"lo":0.3,"p":"grip","scope":"slot","step":0.1,"type":"
dial","unit":"x","w":"d.grip"},{"a":"soothe","cls":"care","confirm":"none","hold":0.0,"label":"Ease her place","scope"
:"slot","type":"button","w":"a.soothe"},{"a":"hum","cls":"care","confirm":"none","hold":0.0,"label":"Silence the hum",
"scope":"device","type":"button","w":"a.hum"},{"a":"feed","cls":"care","confirm":"none","hold":0.0,"label":"Feed the t
rough","scope":"device","type":"button","w":"a.feed"},{"a":"free","cls":"release","confirm":"arm","hold":0.0,"label":"
Let her go","scope":"slot","type":"button","w":"a.free"},{"a":"override","cls":"release","confirm":"hold","hold":3.0,"
label":"Spring the restraints","scope":"slot","type":"button","w":"a.override"}],"label":"Held"},{"icon":"gears","id":
"machine","kids":[{"dec":2,"hi":1.0,"items":[{"k":"a","label":"A"},{"k":"b","label":"B"}],"label":"Bars","lo":0.0,"sco
pe":"device","type":"bars","w":"bars"},{"hi":1.0,"label":"Breath","lo":0.0,"scope":"device","shape":"breath","type":"w
ave","w":"wave"},{"label":"Curve","marks":[],"scope":"device","type":"curve","w":"curve","xhi":12,"xlo":0.0,"xunit":""
,"yhi":1,"ylo":0.0,"yunit":""},{"edges":[{"a":"a","b":"b","id":"e","res":"haem"}],"label":"Flow","nodes":[{"id":"a","k
ind":"bone","label":"In","x":0,"y":0},{"id":"b","kind":"bone","label":"Out","x":1,"y":0}],"scope":"device","type":"flo
w","w":"flow"},{"decks":[1],"edges":[],"label":"Map","nodes":[],"scope":"device","type":"map","w":"map"},{"cols":[{"k"
:"k","label":"Key"}],"label":"List","max":12,"scope":"device","type":"list","w":"list"},{"label":"Lamp","scope":"devic
e","states":{"bad":["wrong",2],"ok":["fine",0]},"type":"lamp","w":"lamp"},{"cols":6,"label":"Drum","rows":3,"scope":"d
evice","type":"pins","w":"drumv"},{"label":"Cells","n":4,"scope":"device","type":"strip","w":"strip"},{"label":"Series
","n":8,"scope":"device","type":"series","w":"series"},{"label":"Ring","n":6,"scope":"device","type":"ring","w":"ring"
},{"label":"Note","scope":"device","type":"note","w":"note"},{"a":"take","cls":"loot","cols":[{"k":"label","label":"It
em"},{"k":"n","label":"Count"}],"label":"Rack","scope":"device","type":"tray","w":"tray.take"},{"a":"latch","cls":"sab
otage","label":"Latch","latch":true,"off":"Off","on":"On","scope":"device","type":"toggle","w":"a.latch"},{"dec":1,"di
r":-1,"hi":1.0,"hive":1.0,"label":"Pace","lim":0.5,"lo":0.5,"p":"pace","scope":"device","step":0.1,"type":"dial","unit
":"x","w":"d.pace"},{"dec":1,"dir":1,"hi":36.9,"hive":36.6,"label":"Warmth","lim":36.9,"lo":36.6,"p":"warm","scope":"d
evice","step":0.1,"type":"dial","unit":"C","w":"d.warm"},{"a":"cell","cls":"loot","confirm":"none","hold":0.0,"label":
"Take a lumen cell","scope":"device","type":"button","w":"a.cell"}],"label":"Machine"},{"icon":"hive","id":"hive","kid
s":[{"cols":[{"k":"res","label":"Line"},{"k":"way","label":"Way"},{"k":"lv","label":"Level"}],"label":"Lines","max":12
,"scope":"device","type":"list","w":"lines"},{"dec":2,"hi":1,"label":"Alarm","lo":0,"marks":[{"label":"a woman freed",
"tone":2,"v":0.35}],"scope":"device","type":"meter","unit":"","w":"alarm"},{"label":"Telemetry","max":16,"scope":"devi
ce","type":"log","w":"log"},{"dec":2,"hi":20,"label":"Gel","lo":0,"marks":[],"scope":"device","type":"meter","unit":""
,"w":"gel"}],"label":"Hive"},{"icon":"warn","id":"tamper","kids":[{"a":"sigil","cls":"release","confirm":"hold","hold"
:1.0,"label":"Show the sigil","scope":"device","type":"button","w":"a.sigil"},{"cls":"sabotage","label":"Tamper","s":"
tamp","scope":"device","steps":[{"a":"step1","auto":false,"hold":0.0,"id":"step1","label":"Crack the housing"},{"a":nu
ll,"auto":true,"hold":0.0,"id":"wait2","label":"Wait for the vent"},{"a":"step2","auto":false,"hold":2.0,"id":"step2",
"label":"Bleed the valve"}],"type":"seq","w":"seq.tamp"},{"a":"prise","cls":"sabotage","confirm":"hold","hold":1.0,"la
bel":"Prise the plate","scope":"device","type":"button","w":"a.prise"},{"a":"cap","cls":"sabotage","confirm":"none","h
old":0.0,"label":"Bridge the cell","scope":"device","type":"button","w":"a.cap"},{"a":"bleed","cls":"sabotage","confir
m":"none","hold":0.0,"label":"Bleed the line","scope":"device","type":"button","w":"a.bleed"},{"a":"pick","k":6,"l":"g
rille","label":"Grille","ltype":"match","n":3,"scope":"device","type":"lock","w":"lk.grille"},{"a":"seal","k":6,"l":"s
eal","label":"Seal","ltype":"order","n":3,"scope":"device","type":"lock","w":"lk.seal"},{"a":"catch","k":6,"l":"loop",
"label":"Loop","ltype":"timing","n":3,"scope":"device","type":"lock","w":"lk.loop"},{"a":"drum","cols":6,"k":6,"l":"dr
um","label":"Drum","ltype":"pins","n":3,"rows":3,"scope":"device","type":"lock","w":"lk.drum"},{"a":"set","k":6,"l":"s
et","label":"Set","ltype":"align","n":2,"scope":"slot","type":"lock","w":"lk.set"},{"cls":"sabotage","label":"Overload
 it","s":"overload","scope":"device","steps":[{"a":"ov_open","auto":false,"hold":1.0,"id":"ov_open","label":"Open the 
governor housing"},{"a":"ov_push","auto":false,"hold":3.0,"id":"ov_push","label":"Push the governor past its stop"},{"
a":null,"auto":true,"hold":0.0,"id":"fuse","label":"Stand clear"}],"type":"seq","w":"seq.overload"}],"label":"Tamper"}
,{"icon":"appearance","id":"looks","kids":[],"label":"Looks"}],"v":1,"vals":{"a.bleed":{"cd":0.0,"en":false,"why":"Onl
y with nobody on it."},"a.cap":{"cd":0.0,"en":true,"why":null},"a.cell":{"cd":0.0,"en":false,"why":"The hive keeps tha
t for its captives' care."},"a.feed":{"cd":0.0,"en":true,"why":null},"a.free":{"cd":0.0,"en":true,"why":null},"a.hum":
{"cd":0.0,"en":true,"why":null},"a.latch":{"cd":0.0,"en":true,"on":false,"why":null},"a.override":{"cd":0.0,"en":true,
"why":null},"a.prise":{"cd":0.0,"en":true,"why":null},"a.sigil":{"cd":0.0,"en":true,"why":null},"a.soothe":{"cd":0.0,"
en":true,"why":null},"a.speak":{"cd":0.0,"en":true,"why":null},"a.tap":{"cd":0.0,"en":true,"why":null},"alarm":0.0,"ba
rs":{"a":0.4,"b":0.5},"bones":{"l_arm":{"knit":0.5}},"curve":{"now":1,"pts":[[0,0.1],[3,0.9]]},"d.grip":{"cur":1.0,"en
":true,"range":[0.3,1.0],"why":null},"d.pace":{"cur":1.0,"en":true,"range":[0.5,1.0],"why":null},"d.warm":{"cur":36.6,
"en":true,"range":[36.6,36.9],"why":null},"drumv":[[true,false,true,false,true,false],[false,true,false,true,false,tru
e],[true,true,false,false,true,true]],"face":{"brow":0.2},"flow":{"e":{"e":0.5},"n":{}},"gel":null,"grip_m":1.0,"h.pow
er":"full","h.state":"run","h.who":{"doing":"enduring it","for":"2 h","name":"Eddan Ashwick"},"lamp":"ok","level":0.4,
"lines":[],"list":[{"k":"x"}],"lk.drum":{"clue":[[true,false,true,false,true,false],[false,true,false,true,false,true]
,[true,true,false,false,true,true]],"st":"shut","t0":null,"tries":0,"until":0.0},"lk.grille":{"clue":[3,5,3],"st":"shu
t","t0":null,"tries":0,"until":0.0},"lk.loop":{"clue":1.196,"st":"shut","t0":1.196,"tries":0,"until":0.0},"lk.seal":{"
clue":[1,2,0],"st":"shut","t0":null,"tries":0,"until":0.0},"lk.set":{"clue":[0.23,0.15],"st":"shut","t0":null,"tries":
0,"until":0.0},"log":{"all":[]},"map":{"e":{},"tok":[]},"mode":"enduring it","note":"steady","seq.overload":{"st":[["l
ocked","Only with nobody in it.",0.0],["locked","Open the governor housing first.",0.0],["locked","Open the governor h
ousing first.",0.0]]},"seq.tamp":{"st":[["ready",null,0.0],["locked","Crack the housing first.",0.0],["locked","Crack 
the housing first.",0.0]]},"slots":[{"f":{"eased":null},"fail":null,"kin":[],"name":"Eddan Ashwick","tone":0,"town":"A
shford"},{"f":{"eased":null},"fail":null,"kin":[],"name":"Elowen Underwick","tone":0,"town":"Briarwick"},{"f":{"eased"
:null},"fail":null,"kin":[],"name":"Edda Fenhill","tone":0,"town":"Ashford"}],"strip":[0.1,0.2,0.3,0.4],"tray.take":[{
"en":true,"i":0,"k":"chitin_plate","label":"Chitin Plate","n":3}],"vit":{"bp":[118.0,80.0],"con":1.0,"failing":null,"h
r":71.0,"pain":0.0,"spo2":98.0,"stress":0.1,"temp":37.0},"wave":{"amp":0.5,"hz":0.2,"ph0":0}}},"orrery":{"alien":{"g":
[103,18],"name":"Morauveth-Ulm","tr":"the turning red"},"cfg":{"lk_hall":0.5,"lk_haze":0.5,"lk_hue":"#5dff8a","lk_hum"
:0.7,"lk_light":0.6,"lk_membrane":0.5,"lk_pulse":0.5,"lk_sparks":0.5,"lk_vein":"#c0303a","ring":"#2f7a52","spoke":0.6}
,"cos":[{"def":"#5dff8a","k":"lk_hue","label":"Light hue","tip":"The colour of its lamps and glands - what you see.","
type":"color"},{"def":0.6,"hi":1.0,"k":"lk_light","label":"Light intensity","lo":0.0,"step":0.05,"tip":"How bright its
 lamps glow - what you see. Changes ease in; nothing flashes.","type":"range"},{"def":0.5,"hi":2.0,"k":"lk_pulse","lab
el":"Glow pulse rate","lo":0.0,"step":0.1,"tip":"How fast its glow swells and fades, at most twice a second and never 
a flash.","type":"range","unit":"Hz"},{"def":0.5,"hi":1.0,"k":"lk_haze","label":"Haze density","lo":0.0,"step":0.05,"t
ip":"How thick its haze looks to you, never more than the device's own.","type":"range"},{"def":0.5,"hi":1.0,"k":"lk_m
embrane","label":"Membrane translucency","lo":0.0,"step":0.05,"tip":"How much its membranes let you see through them."
,"type":"range"},{"def":"#c0303a","k":"lk_vein","label":"Vein colour","tip":"The colour of the veins and conduits it s
hows you.","type":"color"},{"def":0.5,"hi":1.0,"k":"lk_sparks","label":"Spark density","lo":0.0,"step":0.05,"tip":"How
 many sparks and motes drift about it - what you see.","type":"range"},{"def":0.7,"hi":1.0,"k":"lk_hum","label":"Machi
ne sound (what you hear)","lo":0.0,"step":0.05,"tip":"How loud its machinery is to you; she hears what she hears.","ty
pe":"range"},{"def":0.5,"hi":1.0,"k":"lk_hall","label":"Hall lights from its console","lo":0.0,"step":0.05,"tip":"How 
brightly the hall lamps near it glow for you.","type":"range"},{"def":"#2f7a52","k":"ring","label":"Ring tint","type":
"color"},{"def":0.6,"hi":1,"k":"spoke","label":"Spoke glow","lo":0,"step":0.05,"type":"range"}],"describe":"Three ring
s of dark glass turn over a reclined woman; her blood separates in them, the cells are kept, the rest goes back.","dev
":"h1:orrery:1","focus":0,"head":[{"label":"State","scope":"device","states":{"broken":["broken",3],"capped":["capped"
,1],"eased":["eased",1],"fault":["fault",2],"halted":["halted",1],"idle":["idle",0],"jammed":["jammed",2],"run":["work
ing",0],"stilled":["stilled",1]},"type":"lamp","w":"h.state"},{"label":"Power","scope":"device","states":{"dim":["powe
r dim",1],"failed":["power failed",3],"full":["power full",0],"release":["power releasing",3],"shed":["power shed",2]}
,"type":"lamp","w":"h.power"},{"bands":[],"dec":0,"hi":60,"label":"Draw","lo":0,"marks":[{"label":"the hive's rate","t
one":1,"v":58}],"needles":1,"proj":"orrery","scope":"device","type":"gauge","unit":"ml/h","w":"draw"},{"label":"Held",
"rows":[{"k":"name","label":"Name"},{"k":"for","label":"Held for"},{"k":"doing","label":"Doing"}],"scope":"slot","type
":"readout","w":"h.who"}],"hive":"the test hive","kind":"orrery","label":"Haem Orrery","pos":[0,60,0],"presets":[{"bui
ltin":true,"cfg":{"lk_hall":0.5,"lk_haze":0.5,"lk_hue":"#5dff8a","lk_hum":0.7,"lk_light":0.6,"lk_membrane":0.5,"lk_pul
se":0.5,"lk_sparks":0.5,"lk_vein":"#c0303a","ring":"#2f7a52","spoke":0.6},"name":"Hive"},{"builtin":true,"cfg":{"lk_ha
ll":0.5,"lk_haze":0.5,"lk_hue":"#5dff8a","lk_hum":0.7,"lk_light":0.6,"lk_membrane":0.5,"lk_pulse":0.5,"lk_sparks":0.5,
"lk_vein":"#c0303a","ring":"#6a2030","spoke":0.5},"name":"Garnet"},{"builtin":true,"cfg":{"lk_hall":0.5,"lk_haze":0.5,
"lk_hue":"#5dff8a","lk_hum":0.7,"lk_light":0.6,"lk_membrane":0.5,"lk_pulse":0.5,"lk_sparks":0.5,"lk_vein":"#c0303a","r
ing":"#303830","spoke":0.3},"name":"Smoked"}],"pv":2,"refresh":false,"rt":50.0,"sig":"baa2207c","slots":1,"t":"hdev_op
en","tab":"held","tabs":[{"icon":"body","id":"held","kids":[{"label":"Vitals","rows":["hr","bp","spo2","temp","pain","
stress","con"],"scope":"slot","type":"vitals","w":"vit"},{"bands":[],"dec":2,"hi":1,"label":"Load on her","lo":0,"mark
s":[],"needles":1,"proj":"orrery","scope":"slot","type":"gauge","unit":"","w":"toll","words":"load"},{"label":"Doing",
"scope":"slot","type":"note","w":"mode"},{"bands":[],"dec":1,"hi":15,"label":"Haemoglobin","lo":9,"marks":[{"label":"t
he floor","tone":2,"v":11.0}],"needles":1,"scope":"slot","type":"gauge","unit":"g/dL","w":"hb"},{"dec":0,"hi":250,"lab
el":"The bowl","lo":0,"marks":[],"scope":"slot","type":"meter","unit":"ml","w":"bowl"},{"dec":0,"hi":290,"label":"Sess
ion","lo":0,"marks":[],"scope":"slot","type":"meter","unit":"ml","w":"session"},{"label":"At this setting","scope":"sl
ot","type":"note","w":"proj"},{"dec":2,"dir":-1,"hi":1.0,"hive":1.0,"label":"Ring governor","lim":0.3,"lo":0.3,"p":"go
v","scope":"device","step":0.05,"type":"dial","unit":"x","w":"d.gov"},{"cls":"release","label":"Let her up","s":"out",
"scope":"slot","steps":[{"a":"clamp","auto":false,"hold":0.0,"id":"clamp","label":"Clamp the draw"},{"a":"ret","auto":
false,"hold":0.0,"id":"ret","label":"Return the bowl"},{"a":"withdraw","auto":false,"hold":1.0,"id":"withdraw","label"
:"Withdraw the lines"},{"a":"free","auto":false,"hold":0.0,"id":"free","label":"Open the bands"}],"type":"seq","w":"se
q.out"},{"a":"override","cls":"release","confirm":"hold","hold":3.0,"label":"Trip the bands","scope":"slot","type":"bu
tton","w":"a.override"}],"label":"Held"},{"icon":"gears","id":"machine","kids":[{"label":"Rings","rows":[{"k":"rpm","l
abel":"Spin"},{"k":"rack","label":"Flasks"}],"scope":"device","type":"readout","w":"rings"},{"dec":2,"every":1.0,"hi":
1.0,"label":"Spin","lo":0.0,"marks":[],"n":30,"scope":"device","type":"spark","w":"spin"},{"a":"flask","cls":"loot","c
onfirm":"none","hold":0.0,"label":"Take a Haem Flask","scope":"device","type":"button","w":"a.flask"}],"label":"Machin
e"},{"icon":"hive","id":"hive","kids":[{"cols":[{"k":"res","label":"Line"},{"k":"way","label":"Way"},{"k":"lv","label"
:"Level"}],"label":"Lines","max":12,"scope":"device","type":"list","w":"lines"},{"dec":2,"hi":1,"label":"Alarm","lo":0
,"marks":[{"label":"a woman freed","tone":2,"v":0.35}],"scope":"device","type":"meter","unit":"","w":"alarm"},{"label"
:"Telemetry","max":16,"scope":"device","type":"log","w":"log"},{"dec":1,"hi":6,"label":"Haem bank","lo":0,"marks":[],"
scope":"device","type":"meter","unit":"","w":"bank"}],"label":"Hive"},{"icon":"warn","id":"tamper","kids":[{"a":"weigh
t","cls":"sabotage","confirm":"none","hold":0.0,"label":"Shift the counterweight","scope":"device","type":"button","w"
:"a.weight"},{"cls":"sabotage","label":"Overload it","s":"overload","scope":"device","steps":[{"a":"ov_open","auto":fa
lse,"hold":1.0,"id":"ov_open","label":"Open the governor housing"},{"a":"ov_push","auto":false,"hold":3.0,"id":"ov_pus
h","label":"Push the governor past its stop"},{"a":null,"auto":true,"hold":0.0,"id":"fuse","label":"Stand clear"}],"ty
pe":"seq","w":"seq.overload"}],"label":"Tamper"},{"icon":"appearance","id":"looks","kids":[],"label":"Looks"}],"v":1,"
vals":{"a.flask":{"cd":0.0,"en":false,"why":"The hive keeps that for its captives' care."},"a.override":{"cd":0.0,"en"
:true,"why":null},"a.weight":{"cd":0.0,"en":false,"why":"Only with her circuit closed."},"alarm":0.0,"bank":null,"bowl
":40.0,"d.gov":{"cur":1.0,"en":true,"range":[0.3,1.0],"why":null},"draw":58.0,"h.power":"full","h.state":"run","h.who"
:{"doing":"enduring it","for":"2 h","name":"Rosalind Marshward"},"hb":13.6,"lines":[],"log":{"all":[]},"mode":"endurin
g it","proj":12.2,"rings":{"rack":"2","rpm":"0.50"},"seq.out":{"st":[["ready",null,0.0],["locked","Clamp the draw firs
t.",0.0],["locked","Return the bowl first.",0.0],["locked","Withdraw the lines first.",0.0]]},"seq.overload":{"st":[["
locked","Only with nobody in it.",0.0],["locked","Open the governor housing first.",0.0],["locked","Open the governor 
housing first.",0.0]]},"session":60.0,"spin":{"all":[0.5]},"toll":{"v":1.0,"x":{"cap":290.0,"clamped":false,"end_t":51
50.0,"gov":1.0,"hb":0.02,"ml":60.0,"now":5000.0,"power":1.0}},"vit":{"bp":[118.0,80.0],"con":1.0,"failing":null,"hr":7
2.0,"pain":0.0,"spo2":98.0,"stress":0.1,"temp":37.0}}},"ward":{"alien":null,"cfg":{"lk_hall":0.5,"lk_haze":0.5,"lk_hue
":"#5dff8a","lk_hum":0.7,"lk_light":0.6,"lk_membrane":0.5,"lk_pulse":0.5,"lk_sparks":0.5,"lk_vein":"#c0303a"},"cos":[{
"def":"#5dff8a","k":"lk_hue","label":"Light hue","tip":"The colour of its lamps and glands - what you see.","type":"co
lor"},{"def":0.6,"hi":1.0,"k":"lk_light","label":"Light intensity","lo":0.0,"step":0.05,"tip":"How bright its lamps gl
ow - what you see. Changes ease in; nothing flashes.","type":"range"},{"def":0.5,"hi":2.0,"k":"lk_pulse","label":"Glow
 pulse rate","lo":0.0,"step":0.1,"tip":"How fast its glow swells and fades, at most twice a second and never a flash."
,"type":"range","unit":"Hz"},{"def":0.5,"hi":1.0,"k":"lk_haze","label":"Haze density","lo":0.0,"step":0.05,"tip":"How 
thick its haze looks to you, never more than the device's own.","type":"range"},{"def":0.5,"hi":1.0,"k":"lk_membrane",
"label":"Membrane translucency","lo":0.0,"step":0.05,"tip":"How much its membranes let you see through them.","type":"
range"},{"def":"#c0303a","k":"lk_vein","label":"Vein colour","tip":"The colour of the veins and conduits it shows you.
","type":"color"},{"def":0.5,"hi":1.0,"k":"lk_sparks","label":"Spark density","lo":0.0,"step":0.05,"tip":"How many spa
rks and motes drift about it - what you see.","type":"range"},{"def":0.7,"hi":1.0,"k":"lk_hum","label":"Machine sound 
(what you hear)","lo":0.0,"step":0.05,"tip":"How loud its machinery is to you; she hears what she hears.","type":"rang
e"},{"def":0.5,"hi":1.0,"k":"lk_hall","label":"Hall lights from its console","lo":0.0,"step":0.05,"tip":"How brightly 
the hall lamps near it glow for you.","type":"range"}],"describe":"A stand-in gallery of ten niches.","dev":"h1:tk_war
d:5","focus":0,"head":[{"label":"State","scope":"device","states":{"broken":["broken",3],"capped":["capped",1],"eased"
:["eased",1],"fault":["fault",2],"halted":["halted",1],"idle":["idle",0],"jammed":["jammed",2],"run":["working",0],"st
illed":["stilled",1]},"type":"lamp","w":"h.state"},{"label":"Power","scope":"device","states":{"dim":["power dim",1],"
failed":["power failed",3],"full":["power full",0],"release":["power releasing",3],"shed":["power shed",2]},"type":"la
mp","w":"h.power"},{"label":"Held","rows":[{"k":"name","label":"Name"},{"k":"for","label":"Held for"},{"k":"doing","la
bel":"Doing"}],"scope":"slot","type":"readout","w":"h.who"}],"hive":"the test hive","kind":"tk_ward","label":"Test War
d","pos":[8,60,0],"presets":[{"builtin":true,"cfg":{"lk_hall":0.5,"lk_haze":0.5,"lk_hue":"#5dff8a","lk_hum":0.7,"lk_li
ght":0.6,"lk_membrane":0.5,"lk_pulse":0.5,"lk_sparks":0.5,"lk_vein":"#c0303a"},"name":"Hive"}],"pv":2,"refresh":false,
"rt":50.0,"sig":"bad65fa2","slots":10,"t":"hdev_open","tab":"held","tabs":[{"icon":"body","id":"held","kids":[{"fields
":[{"fmt":"C","k":"t","label":"Warmth"},{"fmt":"","k":"h","label":"Hunger"}],"label":"Places","layout":"tier10","n":10
,"names":null,"scope":"device","type":"slotmap","w":"slots"},{"label":"Vitals","rows":["hr","bp","spo2","temp","pain",
"stress","con"],"scope":"slot","type":"vitals","w":"vit"},{"label":"Doing","scope":"slot","type":"note","w":"mode"},{"
dec":2,"hi":40,"label":"Niche 0 warmth","lo":30,"marks":[],"scope":"slot","type":"meter","unit":"","w":"t0"},{"dec":2,
"hi":40,"label":"Niche 1 warmth","lo":30,"marks":[],"scope":"slot","type":"meter","unit":"","w":"t1"},{"dec":2,"hi":40
,"label":"Niche 2 warmth","lo":30,"marks":[],"scope":"slot","type":"meter","unit":"","w":"t2"},{"dec":2,"hi":40,"label
":"Niche 3 warmth","lo":30,"marks":[],"scope":"slot","type":"meter","unit":"","w":"t3"},{"dec":1,"dir":1,"hi":22.0,"hi
ve":18.0,"label":"Lamp","lim":22.0,"lo":18.0,"p":"lamp","scope":"slot","step":0.5,"type":"dial","unit":"C","w":"d.lamp
"},{"a":"spouts","cls":"care","confirm":"none","hold":0.0,"label":"Open the spouts","scope":"device","type":"button","
w":"a.spouts"},{"a":"tier0","cls":"release","confirm":"hold","hold":3.0,"label":"Open tier 0","scope":"device","type":
"button","w":"a.tier0"},{"a":"tier1","cls":"release","confirm":"hold","hold":3.0,"label":"Open tier 1","scope":"device
","type":"button","w":"a.tier1"},{"a":"tier2","cls":"release","confirm":"hold","hold":3.0,"label":"Open tier 2","scope
":"device","type":"button","w":"a.tier2"},{"a":"free","cls":"release","confirm":"arm","hold":0.0,"label":"Unfasten her
","scope":"slot","type":"button","w":"a.free"}],"label":"Held"},{"icon":"gears","id":"machine","kids":[{"bands":[],"de
c":2,"hi":1,"label":"Spring 0","lo":0,"marks":[{"label":"low","tone":2,"v":0.2}],"needles":1,"scope":"device","type":"
gauge","unit":"","w":"m0"},{"bands":[],"dec":2,"hi":1,"label":"Spring 1","lo":0,"marks":[{"label":"low","tone":2,"v":0
.2}],"needles":1,"scope":"device","type":"gauge","unit":"","w":"m1"},{"bands":[],"dec":2,"hi":1,"label":"Spring 2","lo
":0,"marks":[{"label":"low","tone":2,"v":0.2}],"needles":1,"scope":"device","type":"gauge","unit":"","w":"m2"},{"bands
":[],"dec":2,"hi":1,"label":"Spring 3","lo":0,"marks":[{"label":"low","tone":2,"v":0.2}],"needles":1,"scope":"device",
"type":"gauge","unit":"","w":"m3"},{"bands":[],"dec":2,"hi":1,"label":"Spring 4","lo":0,"marks":[{"label":"low","tone"
:2,"v":0.2}],"needles":1,"scope":"device","type":"gauge","unit":"","w":"m4"},{"bands":[],"dec":2,"hi":1,"label":"Sprin
g 5","lo":0,"marks":[{"label":"low","tone":2,"v":0.2}],"needles":1,"scope":"device","type":"gauge","unit":"","w":"m5"}
,{"bands":[],"dec":2,"hi":1,"label":"Spring 6","lo":0,"marks":[{"label":"low","tone":2,"v":0.2}],"needles":1,"scope":"
device","type":"gauge","unit":"","w":"m6"},{"bands":[],"dec":2,"hi":1,"label":"Spring 7","lo":0,"marks":[{"label":"low
","tone":2,"v":0.2}],"needles":1,"scope":"device","type":"gauge","unit":"","w":"m7"},{"bands":[],"dec":2,"hi":1,"label
":"Spring 8","lo":0,"marks":[{"label":"low","tone":2,"v":0.2}],"needles":1,"scope":"device","type":"gauge","unit":"","
w":"m8"},{"bands":[],"dec":2,"hi":1,"label":"Spring 9","lo":0,"marks":[{"label":"low","tone":2,"v":0.2}],"needles":1,"
scope":"device","type":"gauge","unit":"","w":"m9"},{"bands":[],"dec":2,"hi":1,"label":"Spring 10","lo":0,"marks":[{"la
bel":"low","tone":2,"v":0.2}],"needles":1,"scope":"device","type":"gauge","unit":"","w":"m10"},{"bands":[],"dec":2,"hi
":1,"label":"Spring 11","lo":0,"marks":[{"label":"low","tone":2,"v":0.2}],"needles":1,"scope":"device","type":"gauge",
"unit":"","w":"m11"}],"label":"Machine"},{"icon":"hive","id":"hive","kids":[{"cols":[{"k":"res","label":"Line"},{"k":"
way","label":"Way"},{"k":"lv","label":"Level"}],"label":"Lines","max":12,"scope":"device","type":"list","w":"lines"},{
"dec":2,"hi":1,"label":"Alarm","lo":0,"marks":[{"label":"a woman freed","tone":2,"v":0.35}],"scope":"device","type":"m
eter","unit":"","w":"alarm"},{"label":"Telemetry","max":16,"scope":"device","type":"log","w":"log"},{"label":"Tier 0",
"rows":[{"k":"a","label":"Wind"},{"k":"b","label":"Lamp"}],"scope":"device","type":"readout","w":"r0"},{"label":"Tier 
1","rows":[{"k":"a","label":"Wind"},{"k":"b","label":"Lamp"}],"scope":"device","type":"readout","w":"r1"},{"label":"Ti
er 2","rows":[{"k":"a","label":"Wind"},{"k":"b","label":"Lamp"}],"scope":"device","type":"readout","w":"r2"},{"label":
"Tier 3","rows":[{"k":"a","label":"Wind"},{"k":"b","label":"Lamp"}],"scope":"device","type":"readout","w":"r3"},{"labe
l":"Tier 4","rows":[{"k":"a","label":"Wind"},{"k":"b","label":"Lamp"}],"scope":"device","type":"readout","w":"r4"},{"l
abel":"Tier 5","rows":[{"k":"a","label":"Wind"},{"k":"b","label":"Lamp"}],"scope":"device","type":"readout","w":"r5"}]
,"label":"Hive"},{"icon":"warn","id":"tamper","kids":[{"a":"jam_open","cls":"sabotage","confirm":"none","hold":0.0,"la
bel":"Jam the grilles open","scope":"device","type":"button","w":"a.jam_open"}],"label":"Tamper"},{"icon":"appearance"
,"id":"looks","kids":[],"label":"Looks"}],"v":1,"vals":{"a.free":{"cd":0.0,"en":true,"why":null},"a.jam_open":{"cd":0.
0,"en":false,"why":"Only with nobody on it."},"a.spouts":{"cd":0.0,"en":false,"why":"The hive keeps that for its capti
ves' care."},"a.tier0":{"cd":0.0,"en":true,"why":null},"a.tier1":{"cd":0.0,"en":true,"why":null},"a.tier2":{"cd":0.0,"
en":true,"why":null},"alarm":0.0,"d.lamp":{"cur":18.0,"en":true,"range":[18.0,22.0],"why":null},"h.power":"full","h.st
ate":"run","h.who":{"doing":"enduring it","for":"2 h","name":"Ottile Millward"},"lines":[],"log":{"all":[]},"m0":0.8,"
m1":0.8,"m10":0.8,"m11":0.8,"m2":0.8,"m3":0.8,"m4":0.8,"m5":0.8,"m6":0.8,"m7":0.8,"m8":0.8,"m9":0.8,"mode":"enduring i
t","r0":{"a":"0.80","b":null},"r1":{"a":"0.80","b":null},"r2":{"a":"0.80","b":null},"r3":{"a":"0.80","b":null},"r4":{"
a":"0.80","b":null},"r5":{"a":"0.80","b":null},"slots":[{"f":{"h":0.15,"t":null},"fail":null,"kin":[],"name":"Ottile M
illward","tone":0,"town":"Ashford"},{"f":{"h":0.15,"t":null},"fail":null,"kin":[],"name":"Marigold Bramblewick","tone"
:0,"town":"Briarwick"},{"f":{"h":0.15,"t":null},"fail":null,"kin":[],"name":"Hazel Coldwood","tone":0,"town":"Ashford"
},{"f":{"h":0.15,"t":null},"fail":null,"kin":[],"name":"Tamsin Hearthwick","tone":0,"town":"Briarwick"},{"f":{"h":0.15
,"t":null},"fail":null,"kin":[],"name":"Marigold Wooler","tone":0,"town":"Ashford"},{"f":{"h":0.15,"t":null},"fail":nu
ll,"kin":[],"name":"Elspee Colder","tone":0,"town":"Briarwick"},{"f":{"h":0.15,"t":null},"fail":null,"kin":[],"name":"
Marigola Thatchdown","tone":0,"town":"Ashford"},{"f":{"h":0.15,"t":null},"fail":null,"kin":[],"name":"Hilde Copperwick
","tone":0,"town":"Briarwick"},{"f":{"h":0.15,"t":null},"fail":null,"kin":[],"name":"Isolde Undersmith","tone":0,"town
":"Ashford"},{"f":{"h":0.15,"t":null},"fail":null,"kin":[],"name":"Linnea Greenhay","tone":0,"town":"Briarwick"}],"t0"
:null,"t1":null,"t2":null,"t3":null,"vit":{"bp":[118.0,80.0],"con":1.0,"failing":null,"hr":72.0,"pain":0.0,"spo2":98.0
,"stress":0.1,"temp":37.0}}}}
'''


RUN_JS = r'''
import fs from 'node:fs';
// ---- a fake clock, timers driven by it
let NOW = 0;
Object.defineProperty(globalThis, 'performance', { value: { now: () => NOW * 1000 }, configurable: true, writable: true });
const timers = [];
let tid = 1;
globalThis.setTimeout = (fn, ms) => { const id = tid++; timers.push({ id, at: NOW + (ms || 0) / 1000, fn }); return id; };
globalThis.clearTimeout = (id) => { const i = timers.findIndex((t) => t.id === id); if (i >= 0) timers.splice(i, 1); };
const advance = (s) => {
  const end = NOW + s;
  for (;;) {
    timers.sort((a, b) => a.at - b.at);
    if (!timers.length || timers[0].at > end) break;
    const t = timers.shift(); NOW = t.at; t.fn();
  }
  NOW = end;
};
// ---- a small page: elements (and SVG elements) with children, classes, attributes, styles, listeners, focus, selectors
const counts = { el: 0, html: 0 };
class Node_ {}
globalThis.Node = Node_;
class Txt extends Node_ { constructor(t) { super(); this.data = String(t); this.parentNode = null; } get textContent() { return this.data; } set textContent(v) { this.data = String(v); } remove() { if (this.parentNode) this.parentNode.removeChild(this); } }
const PROPS = ['disabled', 'checked', 'value', 'type', 'title', 'id', 'min', 'max', 'step', 'name', 'hidden'];
let ACTIVE = null;
const WIN = { on: {}, addEventListener(t, fn) { (this.on[t] = this.on[t] || []).push(fn); }, removeEventListener(t, fn) { const a = this.on[t] || []; const i = a.indexOf(fn); if (i >= 0) a.splice(i, 1); } };
class El extends Node_ {
  constructor(tag) {
    super(); this.tagName = String(tag).toUpperCase(); this.childNodes = []; this.parentNode = null; this.attrs = {}; this.on = {};
    const st = {}; Object.defineProperty(st, 'setProperty', { value: (k, v) => { st[k] = String(v); }, enumerable: false }); this.style = st;
    this.disabled = false; this.checked = false; this.value = ''; this.type = ''; this.title = ''; this.id = ''; this.min = ''; this.max = ''; this.step = ''; this.name = ''; this.hidden = false;
    this.scrollTop = 0; this.rect = { top: 0, left: 0, width: 18, height: 110 };
    this._cls = new Set();
    const self = this;
    this.classList = { add: (...c) => c.forEach((x) => self._cls.add(x)), remove: (...c) => c.forEach((x) => self._cls.delete(x)), contains: (c) => self._cls.has(c),
      toggle: (c, on) => { const want = on === undefined ? !self._cls.has(c) : !!on; if (want) self._cls.add(c); else self._cls.delete(c); return want; } };
  }
  get className() { return [...this._cls].join(' '); }
  set className(v) { this._cls = new Set(String(v).split(/\s+/).filter(Boolean)); }
  get children() { return this.childNodes.filter((c) => c instanceof El); }
  get firstChild() { return this.childNodes[0] || null; }
  get lastChild() { return this.childNodes[this.childNodes.length - 1] || null; }
  appendChild(c) { if (c.parentNode) c.parentNode.removeChild(c); c.parentNode = this; this.childNodes.push(c); return c; }
  insertBefore(c, ref) { if (c.parentNode) c.parentNode.removeChild(c); const i = ref ? this.childNodes.indexOf(ref) : -1; c.parentNode = this; if (i < 0) this.childNodes.push(c); else this.childNodes.splice(i, 0, c); return c; }
  replaceChild(n, o) { const i = this.childNodes.indexOf(o); if (i < 0) return o; if (n.parentNode) n.parentNode.removeChild(n); this.childNodes[i] = n; n.parentNode = this; o.parentNode = null; return o; }
  append(...cs) { for (const c of cs) this.appendChild(c instanceof Node_ ? c : new Txt(c)); }
  removeChild(c) { const i = this.childNodes.indexOf(c); if (i >= 0) this.childNodes.splice(i, 1); c.parentNode = null; return c; }
  remove() { if (this.parentNode) this.parentNode.removeChild(this); }
  setAttribute(k, v) { v = String(v); this.attrs[k] = v; if (k === 'class') this.className = v; else if (PROPS.includes(k)) this[k] = k === 'disabled' || k === 'checked' || k === 'hidden' ? true : v; }
  getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; }
  removeAttribute(k) { delete this.attrs[k]; }
  hasAttribute(k) { return k in this.attrs; }
  addEventListener(t, fn) { (this.on[t] = this.on[t] || []).push(fn); }
  removeEventListener(t, fn) { const a = this.on[t] || []; const i = a.indexOf(fn); if (i >= 0) a.splice(i, 1); }
  // an event: capture listeners on the window first, then the target and up through its parents, then the window
  dispatchEvent(ev) {
    ev.target = ev.target || this; let stop = false;
    ev.stopPropagation = () => { stop = true; }; ev.stopImmediatePropagation = () => { stop = true; }; ev.preventDefault = () => { ev.defaultPrevented = true; };
    for (const fn of [...(WIN.on[ev.type + ':capture'] || [])]) { if (stop) break; fn(ev); }
    for (let n = this; n && !stop; n = n.parentNode) for (const fn of [...((n.on && n.on[ev.type]) || [])]) { if (stop) break; fn(ev); }
    if (!stop) for (const fn of [...(WIN.on[ev.type] || [])]) fn(ev);
    return !ev.defaultPrevented;
  }
  dispatch(t, extra = {}) { return this.dispatchEvent(Object.assign({ type: t }, extra)); }
  click() { if (!this.disabled) this.dispatch('click'); }
  focus() { const was = ACTIVE; ACTIVE = this; if (was && was !== this) was.dispatch('blur'); this.dispatch('focus'); }
  blur() { if (ACTIVE === this) { ACTIVE = null; this.dispatch('blur'); } }
  getBoundingClientRect() { return this.rect; }
  get textContent() { return this.childNodes.map((c) => c.textContent).join(''); }
  set textContent(v) { for (const c of this.childNodes) c.parentNode = null; this.childNodes = v === '' || v === null || v === undefined ? [] : [new Txt(v)]; }
  set innerHTML(v) { counts.html++; this.textContent = ''; }
  all() { const out = []; const walk = (n) => { for (const c of n.children) { out.push(c); walk(c); } }; walk(this); return out; }
  matches(sel) {
    const m = sel.match(/^([a-z]*)((?:\.[\w-]+)*)((?:\[[\w-]+(?:="[^"]*")?\])*)$/i);
    if (!m) return false;
    if (m[1] && this.tagName !== m[1].toUpperCase()) return false;
    for (const c of m[2].split('.').filter(Boolean)) if (!this._cls.has(c)) return false;
    for (const a of m[3].match(/\[[^\]]+\]/g) || []) {
      const [, k, v] = a.match(/^\[([\w-]+)(?:="([^"]*)")?\]$/);
      if (!(k in this.attrs)) return false;
      if (v !== undefined && this.attrs[k] !== v) return false;
    }
    return true;
  }
  querySelectorAll(sel) { const ss = sel.split(',').map((x) => x.trim()); return this.all().filter((e) => ss.some((s) => e.matches(s))); }
  querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
}
// (a window listener added with capture true is kept apart, so it runs first)
const winAdd = WIN.addEventListener.bind(WIN), winRm = WIN.removeEventListener.bind(WIN);
WIN.addEventListener = (t, fn, cap) => winAdd(cap === true ? t + ':capture' : t, fn);
WIN.removeEventListener = (t, fn, cap) => winRm(cap === true ? t + ':capture' : t, fn);
globalThis.window = WIN;
const head = new El('head'), body = new El('body');
// (a canvas draws nothing here but answers like one, so sprites.js can make an item's picture: a data URL)
const canvasOf = (e) => Object.assign(e, { getContext: () => ({ createImageData: (w, h) => ({ data: new Uint8ClampedArray(w * h * 4), width: w, height: h }),
  putImageData() {}, getImageData: (x, y, w, h) => ({ data: new Uint8ClampedArray(w * h * 4), width: w, height: h }), drawImage() {}, fillRect() {}, clearRect() {} }),
  toDataURL: () => 'data:image/png;base64,U1BSSVRF' });
globalThis.document = { createElement: (t) => { counts.el++; const e = new El(t); return String(t).toLowerCase() === 'canvas' ? canvasOf(e) : e; }, createElementNS: (ns, t) => { counts.el++; return new El(t); },
  createTextNode: (t) => new Txt(t), head, body, get activeElement() { return ACTIVE; }, getElementById: (id) => head.children.find((e) => e.id === id) || null };
const LS = new Map();
globalThis.localStorage = { getItem: (k) => (LS.has(k) ? LS.get(k) : null), setItem: (k, v) => LS.set(k, String(v)), removeItem: (k) => LS.delete(k) };
const consoleWarn = console.warn; const warned = []; console.warn = (...a) => warned.push(a.join(' '));
console.error = (...a) => warned.push('error: ' + a.join(' '));

const ROOTDIR = process.argv[2];
const { devicePanel, freePanel } = await import(ROOTDIR + '/js/hollow/devpanel.js');
const W = await import(ROOTDIR + '/js/hollow/widgets.js');
const PM = await import(ROOTDIR + '/js/hollow/panel_math.js');
const A = await import(ROOTDIR + '/js/hollow/anchors.js');
const F = JSON.parse(fs.readFileSync(new URL(ROOTDIR + '/fixtures.json'), 'utf8'));
const clone = (o) => JSON.parse(JSON.stringify(o));
const out = {};
function makeGame() {
  const sent = [];
  const previews = [];
  return { sent, previews, link: { send: (m) => sent.push(JSON.parse(JSON.stringify(m))) }, player: { pos: [0, 0, 0], dead: false },
    world: { get: () => -1 }, reg: { blocks: {} }, entities: { map: new Map() }, hollow: { devices: { preview: (pos, p) => previews.push(p) } }, audio: null,
    ui: { win: null, find(k) { return this.win && this.win.kind === k ? this.win : null; }, close(w) { if (this.win === w) { this.win = null; w.obj.dispose(); } }, top() { return this.win; } },
    opened: [], openWin(obj) { if (this.ui.win) { const o = this.ui.win; this.ui.win = null; o.obj.dispose(); } this.ui.win = { kind: obj.kind, obj, el: obj.el }; this.opened.push(obj); return this.ui.win; } };
}
const OPEN = [];
function openP(g, spec) {
  const m = clone(spec);
  g.player.pos = [m.pos[0] + 0.5, m.pos[1] + 1, m.pos[2] + 1.5];
  const P = devicePanel(g, m);
  g.ui.win = { kind: 'hdev', obj: P, el: P.el };
  OPEN.push(P);
  return P;
}
// (one panel open at a time, as in the game: the last section's panels closed - their keys let go of the window)
const closeAll = () => { for (const P of OPEN.splice(0)) P.dispose(); };
const frames = (P, n, dt = 1 / 60, each) => { for (let i = 0; i < n; i++) { advance(dt); P.tick(dt); if (each) each(i); } };
const acts = (g, t = 'hdev_act') => g.sent.filter((m) => m.t === t);
// the server's answer to every act sent and not yet answered (a control greys, inert, until its answer - CONTROLS 2.2
// step 4): a down is answered "holding", a cancel "cancelled", anything else with the code given (default ok)
const ANSWERED = new WeakMap();
const answerAll = (P, g, code = 'ok', ok = true) => {
  const done = ANSWERED.get(g) || new Set();
  ANSWERED.set(g, done);
  for (const m of acts(g)) {
    if (done.has(m.rid)) continue;
    done.add(m.rid);
    const c = m.ph === 'down' ? 'holding' : m.ph === 'cancel' ? 'cancelled' : code;
    P.onResult({ t: 'hdev_result', pos: P.pos.slice(), rid: m.rid, a: m.a, slot: m.slot, ok: c === 'holding' ? true : c === 'cancelled' ? false : ok, code: c, text: '', need: c === 'holding' ? 3 : undefined });
  }
};
const live = (P, vals, focus = P.focus, extra = {}) => P.onLive(Object.assign({ t: 'hdev_live', pos: P.pos.slice(), sig: P.sig, v: 2, rt: 60, focus, tab: P.tab, vals }, extra));
const key = (el, k, extra = {}) => el.dispatchEvent(Object.assign({ type: 'keydown', key: k }, extra));
const keyup = (el, k) => el.dispatchEvent({ type: 'keyup', key: k });
const findW = (spec, id) => { let f = null; const walk = (ws) => { for (const w of ws || []) { if (!w) continue; if (w.w === id) f = w; if (w.kids) walk(w.kids); } }; walk(spec.head); for (const t of spec.tabs) walk(t.kids); return f; };

// ---------------------------------------------------------------------------------------------- 1. built once
try {
  const g = makeGame();
  const P = openP(g, F.orrery);
  const before = P.el.all();
  const c0 = counts.el;
  for (let i = 0; i < 100; i++) {
    const m = clone(F.orrery);
    m.refresh = true;
    m.vals.draw = 40 + (i % 18); m.vals.hb = 12 + (i % 10) / 10; m.vals.vit.hr = 70 + (i % 30); m.vals['h.who'].for = i + ' min';
    P.refresh(m);
  }
  const madeRefresh = counts.el - c0;
  const c1 = counts.el;
  for (let i = 0; i < 100; i++) live(P, { draw: 30 + (i % 20), vit: { hr: 60 + i % 40, bp: [110, 75], spo2: 97, temp: 36.8, pain: 0.1, stress: 0.2, con: 1, failing: null }, toll: { v: (i % 10) / 10, x: {} } });
  frames(P, 30);
  const madeLive = counts.el - c1;
  const after = P.el.all();
  out.once = { n: before.length, same: before.length === after.length && before.every((e, i) => e === after[i]), madeRefresh, madeLive,
    draw: P.widgets.draw.el.querySelector('text.hv-gval').textContent, who: P.widgets['h.who'].el.textContent,
    focusSent: acts(g, 'hdev_focus').length, root: P.el.id + ':' + P.el.classList.contains('hv2') };
  // a new sig: rebuilt, keeping the tab, the place and the scroll; an unchanged widget and an unchanged section stay
  const L = openP(g, F.lab);
  L.setTab('machine', true); L.setFocus(1, true); L.scrollEl.scrollTop = 120;
  advance(0.2);
  const old = { bars: L.widgets.bars, her: L.widgets.her, grip: L.widgets.grip_m, face: L.widgets.face, wave: L.widgets.wave, vit: L.widgets.vit };
  g.sent.length = 0;
  const m2 = clone(F.lab);
  m2.sig = 'beef0001'; m2.refresh = true; m2.focus = 0; m2.tab = 'held';
  findW(m2, 'face').label = 'Her face';                      // (a widget inside a section)
  findW(m2, 'wave').shape = 'beat';                          // (a widget outside one)
  L.refresh(m2);
  advance(0.2);
  out.resig = { tab: L.tab, focus: L.focus, scroll: L.scrollEl.scrollTop, sig: L.sig, bars: L.widgets.bars === old.bars, her: L.widgets.her === old.her,
    grip: L.widgets.grip_m === old.grip, vit: L.widgets.vit === old.vit, faceNew: L.widgets.face !== old.face, waveNew: L.widgets.wave !== old.wave,
    faceLabel: L.widgets.face.el.textContent.includes('Her face'), faceInSection: old.her.kids.children.includes(L.widgets.face.el),
    focusSent: acts(g, 'hdev_focus') };
} catch (e) { out.err1 = String(e.stack || e); }

closeAll();
// ---------------------------------------------------------------------------------------------- 2. kept: armed, dragged, held
try {
  const g = makeGame();
  const L = openP(g, F.lab);
  L.setFocus(0, true);
  advance(0.2);
  g.sent.length = 0;
  const free = () => L.el.querySelector('button[data-a="free"]');
  free().click();
  const armed1 = { sent: acts(g).length, cls: free().classList.contains('armed'), text: free().textContent };
  for (let i = 0; i < 3; i++) { const m = clone(F.lab); m.refresh = true; L.refresh(m); }
  const m2 = clone(F.lab); m2.sig = 'beef0002'; m2.refresh = true; findW(m2, 'wave').shape = 'sine'; L.refresh(m2);
  frames(L, 30);
  const armed2 = { cls: free().classList.contains('armed'), text: free().textContent };
  free().click();
  const fired = acts(g).map((m) => [m.a, m.slot, m.arg, m.ph, Number.isInteger(m.rid)]);
  free().click();
  advance(3.2); L.tick(0.01);
  out.armed = { armed1, armed2, fired, lapsed: { cls: free().classList.contains('armed'), text: free().textContent } };
  // a dial dragged by the pointer: an echo never moves it; the message goes on release, once
  const g2 = makeGame();
  const O = openP(g2, F.orrery);
  const D = O.widgets['d.gov'];
  const track = D.el.querySelector('[data-a="dial"]');
  track.rect = { top: 0, left: 0, width: 18, height: 110 };
  const yOf = (v) => (1 - (v - 0.3) / 0.7) * 110;
  track.dispatch('pointerdown', { clientY: yOf(0.62) });
  track.dispatch('pointermove', { clientY: yOf(0.6) });
  const dragged = D.shown();
  live(O, { 'd.gov': { cur: 1.0, range: [0.3, 1.0], en: true, why: null } });
  frames(O, 10);
  const afterEcho = D.shown();
  const ghosts = { head: O.widgets.draw.el.querySelector('g.hv-ghost').style.display, toll: O.widgets.toll.el.querySelector('g.hv-ghost').style.display,
    note: D.el.querySelector('.hv-dprev').textContent };
  const sentBefore = acts(g2).length;
  track.dispatch('pointerup', {});
  const sentDial = acts(g2).map((m) => [m.a, m.slot, m.arg, m.ph]);
  out.dragEcho = { dragged, afterEcho, sentBefore, sentDial, ghosts, ghostAfter: O.widgets.draw.el.querySelector('g.hv-ghost').style.display };
} catch (e) { out.err2 = String(e.stack || e); }

closeAll();
// ---------------------------------------------------------------------------------------------- 3. one-way dials
try {
  const g = makeGame();
  const O = openP(g, F.orrery);
  const D = O.widgets['d.gov'];
  const track = D.el.querySelector('[data-a="dial"]');
  track.rect = { top: 0, left: 0, width: 18, height: 110 };
  const yOf = (v) => (1 - (v - 0.3) / 0.7) * 110;
  // the unsafe way: nothing but the clunk (from the middle of its sweep)
  live(O, { 'd.gov': { cur: 0.8, range: [0.3, 0.8], en: true, why: null } });
  track.dispatch('pointerdown', { clientY: yOf(0.95) });
  const up = { shown: D.shown(), bump: D.el.querySelector('.hv-dknob').classList.contains('bump'), tip: D.el.querySelector('.hv-dway').classList.contains('hv-warnnote') };
  track.dispatch('pointerup', {});
  const upSent = acts(g).length;
  frames(O, 30);
  // keys
  live(O, { 'd.gov': { cur: 1.0, range: [0.3, 1.0], en: true, why: null } });
  track.focus();
  key(track, 'ArrowUp'); const kUp = D.shown();
  key(track, 'ArrowRight'); const kRight = D.shown();
  key(track, 'ArrowDown'); const kDown = D.shown();
  key(track, 'ArrowLeft'); const kLeft = D.shown();
  key(track, 'PageDown'); const kPgDn = D.shown();
  key(track, 'PageUp'); const kPgUp = D.shown();
  key(track, 'Home'); const kHome = D.shown();
  const keySentBefore = acts(g).length;
  key(track, 'Enter');
  const keySent = acts(g).map((m) => [m.a, m.slot, m.arg]);
  // (while its act waits for the answer the dial is inert and keeps the value it sent: a drag or key does nothing)
  track.dispatch('pointerdown', { clientY: yOf(0.5) }); track.dispatch('pointerup', {}); key(track, 'ArrowDown');
  const waitingInert = { sent: acts(g).length, shown: D.shown() };
  answerAll(O, g);
  // a live update that shrinks the sweep moves the knob to the new value
  live(O, { 'd.gov': { cur: 0.6, range: [0.3, 0.6], en: true, why: null } });
  const shrunk = { shown: D.shown(), top: D.el.querySelector('.hv-dknob').style.top };
  // a hundred random drags and keys: never out of the sweep [0.3, 0.6]
  let worst = 0, n = 0;
  let seed = 7;
  const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
  g.sent.length = 0;
  for (let i = 0; i < 200; i++) {
    const r = rnd();
    if (r < 0.5) { track.dispatch('pointerdown', { clientY: rnd() * 160 - 25 }); track.dispatch('pointermove', { clientY: rnd() * 160 - 25 }); }
    else key(track, ['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'PageUp', 'PageDown', 'Home', 'End'][Math.floor(rnd() * 8)]);
    const v = D.shown();
    n++;
    worst = Math.max(worst, v > 0.6 + 1e-9 ? v - 0.6 : v < 0.3 - 1e-9 ? 0.3 - v : 0);
    if (r < 0.5) track.dispatch('pointerup', {});
    answerAll(O, g, 'nothing', false);
    live(O, { 'd.gov': { cur: 0.6, range: [0.3, 0.6], en: true, why: null } });
  }
  const randomSent = acts(g).filter((m) => m.a === 'dial').map((m) => m.arg);
  // a device-scoped dial goes with slot null; a place's dial (the laboratory's grip) with the place in focus
  const g2 = makeGame();
  const L = openP(g2, F.lab);
  L.setFocus(2, true);
  live(L, { 'd.grip': { cur: 1.0, range: [0.3, 1.0], en: true, why: null } }, 2);
  const G = L.widgets['d.grip'];
  const gt = G.el.querySelector('[data-a="dial"]');
  gt.rect = { top: 0, left: 0, width: 18, height: 110 };
  gt.dispatch('pointerdown', { clientY: 80 }); gt.dispatch('pointerup', {});
  const gripSent = acts(g2).map((m) => [m.a, m.slot, m.arg && m.arg[0]]);
  answerAll(L, g2, 'nothing', false);
  // disabled: nothing moves, nothing goes
  live(L, { 'd.grip': { cur: 1.0, range: [1.0, 1.0], en: false, why: 'It turns no further that way.' } }, 2);
  g2.sent.length = 0;
  gt.dispatch('pointerdown', { clientY: 80 }); gt.dispatch('pointerup', {});
  out.dials = { up, upSent, kUp, kRight, kDown, kLeft, kPgDn, kPgUp, kHome, keySentBefore, keySent, waitingInert, shrunk, worst, n, randomSent: randomSent.length,
    randomOk: randomSent.every((a) => Array.isArray(a) && a[0] === 'gov' && a[1] >= 0.3 - 1e-9 && a[1] <= 0.6 + 1e-9), gripSent,
    disabledSent: acts(g2).length, disabledWhy: G.el.textContent.includes('It turns no further that way.'),
    aria: [gt.getAttribute('role'), gt.getAttribute('aria-valuemin'), gt.getAttribute('aria-valuemax'), gt.getAttribute('aria-valuetext')] };
} catch (e) { out.err3 = String(e.stack || e); }

closeAll();
// ---------------------------------------------------------------------------------------------- 4. holds on the fake clock
try {
  const g = makeGame();
  const O = openP(g, F.orrery);
  const b = O.el.querySelector('button[data-a="override"]');
  const ring = b.querySelector('.hv-hold');
  b.dispatch('pointerdown', { button: 0 });
  const down = acts(g).map((m) => [m.a, m.slot, m.arg, m.ph]);
  const rid = acts(g)[0].rid;
  O.onResult({ t: 'hdev_result', pos: O.pos, rid, a: 'override', slot: 0, ok: true, code: 'holding', text: 'Hold it...', need: 3 });
  frames(O, 60);
  const prog1 = Number(ring.getAttribute('data-prog'));
  // a refresh that still offers it keeps the hold
  const m = clone(F.orrery); m.refresh = true; O.refresh(m);
  live(O, { 'a.override': { en: true, why: null, cd: 0 } });
  const kept = !!O.hold;
  frames(O, 30);
  const progAfter = Number(ring.getAttribute('data-prog'));
  b.dispatch('pointerup', {});
  const ups = acts(g).filter((x) => x.ph === 'up');
  O.onResult({ t: 'hdev_result', pos: O.pos, rid: ups[0] && ups[0].rid, a: 'override', slot: 0, ok: false, code: 'hold_short', text: 'You let go too soon.' });
  const shortText = O.resultEl.textContent;
  // a full hold: up once
  g.sent.length = 0;
  b.dispatch('pointerdown', { button: 0 });
  O.onResult({ t: 'hdev_result', pos: O.pos, rid: acts(g)[0].rid, a: 'override', slot: 0, ok: true, code: 'holding', need: 3 });
  frames(O, 190);
  const prog2 = Number(ring.getAttribute('data-prog'));
  b.dispatch('pointerup', {});
  b.dispatch('pointerleave', {});
  const fullUps = acts(g).filter((x) => x.ph === 'up').length;
  answerAll(O, g);
  // Escape cancels
  g.sent.length = 0;
  b.dispatch('pointerdown', { button: 0 });
  frames(O, 20);
  key(O.el, 'Escape');
  const esc = acts(g).map((x) => x.ph);
  const escHold = !!O.hold;
  answerAll(O, g);
  // a refresh that no longer offers it ends it
  g.sent.length = 0;
  b.dispatch('pointerdown', { button: 0 });
  frames(O, 20);
  live(O, { 'a.override': { en: false, why: 'Nobody is held there.', cd: 0 } });
  const gone = { hold: !!O.hold, text: O.resultEl.textContent, sentAfter: acts(g).map((x) => x.ph) };
  answerAll(O, g);
  // keys: Space held down, then up
  live(O, { 'a.override': { en: true, why: null, cd: 0 } });
  advance(1);
  O.tick(0.01);
  g.sent.length = 0;
  key(b, ' '); key(b, ' ', { repeat: true }); frames(O, 10); keyup(b, ' ');
  const spaceSent = acts(g).map((x) => x.ph);
  out.holds = { down, prog1, kept, progAfter, ups: ups.length, shortText, prog2, fullUps, esc, escHold, gone, spaceSent, ringClass: ring.className };
} catch (e) { out.err4 = String(e.stack || e); }

closeAll();
// ---------------------------------------------------------------------------------------------- 5. sequences, locks
try {
  const g = makeGame();
  const O = openP(g, F.orrery);
  const step = (i) => O.el.querySelector('[data-step="out.' + i + '"]');
  const stKey = (i) => step(i).querySelector('button');
  stKey(1).click();
  const lockedSent = acts(g).length;
  stKey(0).click();
  const readySent = acts(g).map((m) => [m.a, m.slot, m.ph]);
  answerAll(O, g);
  live(O, { 'seq.out': { st: [['done', null, 1], ['run', null, 0.4], ['locked', 'Return the bowl first.', 0], ['locked', 'Withdraw the lines first.', 0]] } });
  const states1 = [0, 1, 2, 3].map((i) => step(i).getAttribute('data-state'));
  const runKey = stKey(1).disabled;
  live(O, { 'seq.out': { st: [['done', null, 1], ['done', null, 1], ['ready', null, 0], ['locked', 'Withdraw the lines first.', 0]] } });
  g.sent.length = 0;
  stKey(2).dispatch('pointerdown', { button: 0 });
  const holdStep = acts(g).map((m) => [m.a, m.ph, m.slot]);
  stKey(2).dispatch('pointerup', {});
  out.seq = { lockedSent, readySent, states1, runKey, holdStep, label: stKey(2).textContent };
  // locks: turned here, sent once on submit
  const g2 = makeGame();
  const L = openP(g2, F.lab);
  L.setTab('tamper', true);
  advance(0.2);
  g2.sent.length = 0;
  const lk = (id) => L.widgets[id];
  const grille = lk('lk.grille');
  const turns = grille.el.querySelectorAll('button.hv-lturn');
  turns[1].click(); turns[1].click(); turns[3].click(); turns[4].click(); turns[5].click(); turns[5].click(); turns[5].click();
  const turnedSent = acts(g2).length;
  grille.el.querySelector('button.hv-lsubmit').click();
  const match = acts(g2).map((m) => [m.a, m.slot, m.arg]);
  // (a second Submit before the answer sends nothing: the lock greys until its answer)
  grille.el.querySelector('button.hv-lsubmit').click();
  const submitWaiting = acts(g2).length;
  answerAll(L, g2, 'stale', false);
  // keys on the lock: ring choice and turns
  g2.sent.length = 0;
  grille.el.focus();
  key(grille.el, 'ArrowRight'); key(grille.el, 'ArrowUp'); key(grille.el, 'Enter');
  const matchKeys = acts(g2).map((m) => m.arg);
  // a wrong answer: shaken, a try counted
  L.onResult({ t: 'hdev_result', pos: L.pos, rid: acts(g2)[0].rid, a: 'pick', slot: null, ok: false, code: 'wrong', text: 'The rings slip back.' });
  const wrong = { shake: grille.el.classList.contains('hv-shake'), status: grille.el.querySelector('.hv-lstatus').textContent, result: L.resultEl.textContent };
  frames(L, 30);
  const shakeAfter = grille.el.classList.contains('hv-shake');
  // order: toggles pressed (by key), then submit
  g2.sent.length = 0;
  const seal = lk('lk.seal');
  seal.el.querySelector('button.hv-lsubmit').click();
  const orderIncomplete = { sent: acts(g2).length, hint: seal.el.querySelector('.hv-lhint').textContent };
  key(seal.el, '2'); key(seal.el, '3'); key(seal.el, '1'); key(seal.el, '1');
  seal.el.querySelector('button.hv-lsubmit').click();
  const order = acts(g2).map((m) => m.arg);
  // timing, pins, align
  g2.sent.length = 0;
  lk('lk.loop').el.querySelector('button.hv-lsubmit').click();
  const pinsW = lk('lk.drum');
  pinsW.el.querySelector('button[data-r="0"][data-c="1"]').click();
  pinsW.el.querySelector('button.hv-lsubmit').click();
  const setW = lk('lk.set');
  setW.el.querySelectorAll('button.hv-lturn')[1].click();
  setW.el.querySelector('button.hv-lsubmit').click();
  const three = acts(g2).map((m) => [m.a, m.slot, m.arg]);
  // locked out: disabled, counting down; open: disabled
  live(L, { 'lk.loop': { st: 'out', tries: 3, until: 30, clue: 1.196, t0: 1.196 }, 'lk.seal': { st: 'open', tries: 0, until: 0, clue: [1, 2, 0], t0: null } });
  g2.sent.length = 0;
  lk('lk.loop').el.querySelector('button.hv-lsubmit').click();
  lk('lk.seal').el.querySelector('button.hv-lsubmit').click();
  frames(L, 60);
  // a latch: one press, then down for good with the hive's why
  L.setTab('machine', true);
  g2.sent.length = 0;
  const latch = L.el.querySelector('button[data-a="latch"]');
  latch.click();
  const latchSent = acts(g2).map((m) => [m.a, m.slot, m.arg, m.ph]);
  live(L, { 'a.latch': { on: true, en: false, why: 'The hive must reset it.', cd: 0 } });
  g2.sent.length = 0;
  latch.click();
  const latched = { sent: acts(g2).length, on: latch.classList.contains('on'), aria: latch.getAttribute('aria-checked'), why: L.widgets['a.latch'].el.textContent.includes('The hive must reset it.') };
  out.toggle = { latchSent, latched };
  out.locks = { turnedSent, match, submitWaiting, matchKeys, wrong, shakeAfter, orderIncomplete, order, three, outSent: acts(g2).length,
    outStatus: lk('lk.loop').el.querySelector('.hv-lstatus').textContent, openStatus: lk('lk.seal').el.querySelector('.hv-lstatus').textContent,
    clueDrawn: !!grille.el.querySelector('.hv-lclueg'), orderGlyphs: W.orderGlyphs('seal', 3) };
} catch (e) { out.err5 = String(e.stack || e); }

closeAll();
// ---------------------------------------------------------------------------------------------- 6. find, presets, cosmetics
try {
  const g = makeGame();
  const C = openP(g, F.census);
  C.setTab('find', true);
  const q = C.el.querySelector('input[data-k="find"]');
  q.value = 'R'; key(q, 'Enter');
  const tooShort = { sent: acts(g, 'hdev_find').length, status: C.el.querySelector('.hv-fstatus').textContent };
  q.value = 'Ros'; key(q, 'Enter');
  const f1 = acts(g, 'hdev_find').map((m) => [m.q, m.by, m.page, Number.isInteger(m.rid)]);
  const rid = acts(g, 'hdev_find')[0].rid;
  C.onFound({ t: 'hdev_found', pos: C.pos, rid, q: 'Ros', by: 'name', page: 0, pages: 2, total: 12, rows: [
    { acts: ['dim'], ago: 'seen 2 h 24 min ago', band: 'b1', deck: 2, id: 'b1', name: 'Rosalind Marshward', place: 'Haem Orrery', pos: [0.5, 0.5], tone: 0, town: 'Ashford' },
    { acts: ['silence', 'harm'], ago: 'seen 3 h ago', band: 'b2', deck: 1, id: 'b2', name: 'Rosa <i>Lane</i>', place: null, pos: [4.5, 3.5], tone: 1, town: 'Briarwick' }] });
  C.onResult({ t: 'hdev_result', pos: C.pos, rid, a: 'find', slot: null, ok: true, code: 'ok', text: 'Found 12.' });
  const rows = C.el.querySelectorAll('[data-row]').map((r) => r.getAttribute('data-row'));
  const rowWords = C.el.querySelectorAll('[data-row]').map((r) => [r.querySelector('.hv-fdot').getAttribute('title'), (r.getAttribute('aria-label') || '').split(', ')[1]]);
  g.sent.length = 0;
  C.el.querySelector('button[data-mark="b2"]').click();
  C.el.querySelector('button[data-a="dim"]').click();
  const marks = g.sent.map((m) => (m.t === 'map_marker' ? ['map_marker', m.x, m.z] : [m.t, m.a, m.slot, m.arg]));
  // a row verb the widget does not declare is not drawn; markup in a name stays text
  const harm = !!C.el.querySelector('button[data-a="harm"]');
  const literal = C.el.textContent.includes('Rosa <i>Lane</i>');
  // four a second at most
  g.sent.length = 0;
  for (let i = 0; i < 7; i++) { q.value = 'Ro' + i; key(q, 'Enter'); }
  const burst = acts(g, 'hdev_find').length;
  advance(1.5);
  const later = acts(g, 'hdev_find').length;
  const lastQ = acts(g, 'hdev_find').slice(-1)[0].q;
  // the kin switch; the next page
  g.sent.length = 0;
  C.el.querySelector('button[data-mode="kin"]').click();
  advance(0.5);
  const kin = acts(g, 'hdev_find').map((m) => m.by);
  out.find = { tooShort, f1, rows, rowWords, marks, harm, literal, burst, later, lastQ, kin, status: C.el.querySelector('.hv-fstatus').textContent };
  // presets
  const g2 = makeGame();
  const O = openP(g2, F.orrery);
  O.setTab('looks', true);
  const sel = O.el.querySelector('select[data-k="preset"]');
  const names = sel.children.map((o) => o.getAttribute('value'));
  sel.value = 'Garnet'; sel.dispatch('change');
  O.el.querySelector('button[data-op="load"]').click();
  const nameIn = O.el.querySelector('input[data-k="presetname"]');
  nameIn.value = 'Hive'; O.el.querySelector('button[data-op="save"]').click();
  const refusedText = O.resultEl.textContent;
  nameIn.value = 'Mine'; O.el.querySelector('button[data-op="save"]').click();
  O.onPresets({ t: 'hdev_presets', kind: 'orrery', list: F.orrery.presets.concat([{ name: 'Mine', builtin: false, cfg: { ring: '#123456', spoke: 0.2 } }]) });
  O.onPresets({ t: 'hdev_presets', kind: 'tk_lab', list: [] });
  const names2 = sel.children.map((o) => o.getAttribute('value'));
  sel.value = 'Mine'; sel.dispatch('change');
  const delOk = !O.el.querySelector('button[data-op="delete"]').disabled;
  O.el.querySelector('button[data-op="delete"]').click();
  sel.value = 'Hive'; sel.dispatch('change');
  const delBuiltin = O.el.querySelector('button[data-op="delete"]').disabled;
  O.el.querySelector('button[data-op="reset"]').click();
  const pre = g2.sent.filter((m) => m.t === 'hdev_preset').map((m) => [m.op, m.name, m.kind || null]);
  // cosmetics: a range dragged - at once, then at most every 160 ms, a final one; the echo never moves it
  g2.sent.length = 0;
  const r = O.el.querySelector('input[data-k="spoke"]');
  r.dispatch('pointerdown');
  for (let i = 1; i <= 6; i++) { r.value = String(0.6 - i * 0.05); r.dispatch('input'); advance(0.05); }
  O.onState({ t: 'hdev_state', pos: O.pos, tile: { type: 'hdev', kind: 'orrery', v: 9, cfg: { ring: '#ff0000', spoke: 0.9 } } });
  const draggedVal = r.value;
  const ringAfter = O.el.querySelector('input[data-k="ring"]').value;
  advance(0.3);
  r.value = '0.25'; r.dispatch('change');
  const cfgMsgs = g2.sent.filter((m) => m.t === 'hdev_cfg').map((m) => [m.cfg.spoke, m.final]);
  // a swatch, a colour picker
  g2.sent.length = 0;
  O.el.querySelector('button.hv-swatch[data-col="#ffb347"]').click();
  const sw = g2.sent.filter((m) => m.t === 'hdev_cfg').map((m) => m.cfg);
  out.presets = { names, refusedText, names2, delOk, delBuiltin, pre, cfgMsgs, draggedVal, ringAfter, sw, previews: g2.previews.length };
} catch (e) { out.err6 = String(e.stack || e); }

closeAll();
// ---------------------------------------------------------------------------------------------- 7. keys, the DOM contract, the tab order
try {
  const g = makeGame();
  const L = openP(g, F.lab);
  key(L.el, ']'); advance(0.05); key(L.el, ']');
  const tabs1 = L.tab;
  advance(0.06);
  const beforeDebounce = acts(g, 'hdev_focus').length;      // (60 ms after the last change: not yet)
  advance(0.06);
  const focusMsgs = acts(g, 'hdev_focus').map((m) => [m.slot, m.tab]);
  key(L.el, '[');
  advance(0.15);
  key(L.el, '3');
  advance(0.15);
  const focus3 = [L.focus, acts(g, 'hdev_focus').slice(-1)[0]];
  key(L.el, '9');
  const focus9 = L.focus;
  // a key reaching the window with nothing focused: the panel takes it (it is the top window)
  const bodyEl = document.body;
  bodyEl.dispatch('keydown', { key: ']' });
  const winTab = L.tab;
  // the DOM contract
  L.setTab('held', true);
  const on = L.el.querySelectorAll('[data-tab]').filter((t) => t.classList.contains('on')).map((t) => t.getAttribute('data-tab'));
  const contract = {
    root: L.el.id === 'hdev-panel' && L.el.classList.contains('hv2'),
    widgets: Object.keys(L.widgets).every((id) => L.widgets[id].el.getAttribute('data-w') === id),
    slotKeys: L.el.querySelectorAll('[data-a="soothe"]').map((b) => b.getAttribute('data-slot')),
    on, steps: L.el.querySelectorAll('[data-step]').map((s) => s.getAttribute('data-step') + '=' + s.getAttribute('data-state')),
    result: !!L.el.querySelector('.hv-result') && L.el.querySelector('.hv-result').getAttribute('aria-live'),
    hold: L.el.querySelectorAll('.hv-hold').every((x) => x.hasAttribute('data-prog')),
    cos: L.el.querySelectorAll('[data-k]').map((x) => x.getAttribute('data-k')).filter((k) => ['glow', 'mode', 'sw', 'on', 'beat', 'lk_hue'].includes(k)),
    tablist: L.el.querySelector('[role="tablist"]') !== null, tabpanels: L.el.querySelectorAll('[role="tabpanel"]').length,
    meters: L.el.querySelectorAll('[role="meter"]').length, sliders: L.el.querySelectorAll('[role="slider"]').length,
  };
  // the reading order: the header's, then the tabs, then the body's controls, then the foot
  const all = L.el.all();
  const ix = (el) => all.indexOf(el);
  const tabsIx = L.el.querySelectorAll('[data-tab]').map(ix);
  const bodyIx = L.el.querySelectorAll('[data-pane] button').map(ix);
  const footIx = L.el.querySelectorAll('button.hv-footbtn').map(ix);
  const headIx = [ix(L.el.querySelector('.hv-head'))];
  const order = Math.max(...headIx) < Math.min(...tabsIx) && Math.max(...tabsIx) < Math.min(...bodyIx) && Math.max(...bodyIx) < Math.min(...footIx);
  // / focuses the census query
  const g2 = makeGame();
  const C = openP(g2, F.census);
  key(C.el, '/');
  const slash = [C.tab, document.activeElement === C.el.querySelector('input[data-k="find"]')];
  out.keys = { tabs1, beforeDebounce, focusMsgs, focus3, focus9, winTab, contract, order, slash };
} catch (e) { out.err7 = String(e.stack || e); }

closeAll();
// ---------------------------------------------------------------------------------------------- 8. robustness
try {
  const g = makeGame();
  const errs = [];
  let P = null;
  const junkSpecs = [
    {},
    { pv: 2 },
    { pv: 2, pos: 'x', sig: 5, head: 'no', tabs: 'no', vals: 'no' },
    { pv: 2, pos: [1, 2, 3], sig: 'a', head: [null, 7, { w: 'BAD ID', type: 'gauge' }, { w: 'h.state', type: 'lamp', states: 'x' }], tabs: [null, { id: 'held', kids: [null, 'x',
      { w: 'g1', type: 'gauge', lo: 'a', hi: NaN, marks: 'x', bands: [null, { lo: 1 }] }, { w: 'x1', type: 'nosuch' }, { w: 'b1', type: 'button', a: 'cut', cls: 'harm', label: 'Cut' },
      { w: 't1', type: 'toggle', a: 'tg', cls: 'weird' }, { w: 'p1', type: 'phrases', a: 'p', cls: 'care', items: 'x' }, { w: 's1', type: 'seq', cls: 'release', steps: [null, { a: 3 }] },
      { w: 'l1', type: 'lock', ltype: 'nope' }, { w: 'l2', type: 'lock', ltype: 'match', n: 99, k: -1 }, { w: 'd1', type: 'dial', lo: 5, hi: 1, dir: 9 },
      { w: 'sec', type: 'section', label: '<b>Bold</b>', kids: [{ w: 'm1', type: 'meter', label: '<script>x</script>' }] }, { w: 'm1', type: 'meter' }] },
    { id: 'held', kids: [] }, { id: '../x', kids: [] }], cos: [null, { k: 'X Y', type: 'color' }, { k: 'r', type: 'range', lo: 'x' }], presets: 'no',
    vals: { g1: NaN, b1: { en: true }, p1: 'x', s1: { st: 'x' }, l2: { st: 'shut', clue: [9, 9, 9] }, d1: { cur: NaN, range: 'x' }, m1: Infinity } },
  ];
  for (const s of junkSpecs) { try { P = devicePanel(g, s); g.ui.win = { kind: 'hdev', obj: P, el: P.el }; frames(P, 5); P.dispose(); } catch (e) { errs.push(String(e.stack || e).slice(0, 300)); } }
  const J = devicePanel(g, junkSpecs[3]);
  const junk = { bad: J.el.querySelectorAll('.hv-bad').length, harmDrawn: !!J.el.querySelector('[data-a="cut"]'), weirdDrawn: !!J.el.querySelector('[data-a="tg"]'),
    gaugeDash: J.widgets.g1 ? J.widgets.g1.el.querySelector('text.hv-gval').textContent : null, literal: J.el.textContent.includes('<b>Bold</b>') && J.el.textContent.includes('<script>x</script>'),
    dupes: J.el.querySelectorAll('[data-w="m1"]').length };
  J.dispose();
  // wrong value shapes for every widget of the laboratory, the orrery, the ward, the census
  const JUNK = [NaN, 'str', {}, [], null, -1e309, { v: 1, h: true }, { v: 'x', t: 9 }, [[1, 2], 'a'], { all: 'x', add: [NaN] }, { st: [['run', 5, 'x']] }, true, 1e12];
  for (const fx of [F.lab, F.orrery, F.ward, F.census]) {
    const Q = openP(g, fx);
    for (const tab of Q.tabIds) {
      Q.setTab(tab, true);
      for (const j of JUNK) {
        const vals = {};
        for (const id of Object.keys(Q.widgets)) vals[id] = j;
        try { live(Q, vals, Q.focus); frames(Q, 2); } catch (e) { errs.push(tab + ' ' + JSON.stringify(j) + ': ' + String(e.stack || e).slice(0, 300)); }
      }
    }
    // junk messages of every kind
    for (const m of [null, 5, {}, { pos: 'x' }, { pos: Q.pos, sig: 7, vals: 'x' }, { pos: Q.pos, rid: 'x', code: 5 }, { pos: Q.pos, rows: 'x' }, { kind: 5, list: 'x' }, { pos: Q.pos, tile: 'x' }]) {
      try { Q.onLive(m); Q.onResult(m); Q.onFound(m); Q.onPresets(m); Q.onState(m); Q.refresh(m); } catch (e) { errs.push('msg ' + JSON.stringify(m) + ': ' + String(e.stack || e).slice(0, 300)); }
    }
    Q.dispose();
  }
  // an unknown result code shows its text
  const O = openP(g, F.orrery);
  O.onResult({ t: 'hdev_result', pos: O.pos, rid: 999, a: 'x', slot: null, ok: false, code: 'mystery', text: 'Something odd happens.' });
  const unknownText = O.resultEl.textContent;
  // an act with no answer: the control comes back after 2 s and says so
  O.el.querySelector('[data-step="out.0"]').querySelector('button').click();
  const pend = O.widgets['seq.out'].el.classList.contains('hv-pending');
  frames(O, 140);
  out.robust = { errs, junk, unknownText, pend, pendAfter: O.widgets['seq.out'].el.classList.contains('hv-pending'), noAnswer: O.resultEl.textContent, html: counts.html };
} catch (e) { out.err8 = String(e.stack || e); }

closeAll();
// ---------------------------------------------------------------------------------------------- 9. the light rule
try {
  const g = makeGame();
  const L = openP(g, F.lab);
  L.setTab('tamper', true);
  live(L, { 'seq.tamp': { st: [['done', null, 1], ['run', null, 0.5], ['locked', 'Wait for the vent first.', 0]] }, 'h.state': 'fault' });
  let worst = 0, watched = 0, worstWhat = '';
  const level = (el) => {
    let o = el.style.opacity === '' || el.style.opacity === undefined ? 1 : Number(el.style.opacity);
    const f = /brightness\(([\d.]+)\)/.exec(el.style.filter || '');
    if (f) o *= Number(f[1]);
    return o;
  };
  let prev = new Map();
  const sample = () => {
    const now = new Map();
    for (const el of L.el.all()) {
      const v = level(el);
      now.set(el, v);
      if (prev.has(el)) { const d = Math.abs(v - prev.get(el)); if (d > worst) { worst = d; worstWhat = el.tagName + '.' + el.className; } }
    }
    watched = Math.max(watched, [...now.values()].filter((v) => v !== 1).length);
    prev = now;
  };
  sample();
  for (let i = 0; i < 300; i++) {
    advance(1 / 60);
    L.tick(1 / 60);
    if (i === 100) L.setTab('machine', true);
    if (i === 150) L.setTab('held', true);
    if (i % 30 === 0) live(L, { level: (i % 60) ? 0.95 : 0.05, lamp: (i % 60) ? 'bad' : 'ok', flow: { e: { e: (i % 60) ? 1 : 0 }, n: {} }, face: { brow: (i % 60) ? 1 : 0 } });
    sample();
  }
  out.light = { worst: +worst.toFixed(3), worstWhat, watched };
} catch (e) { out.err9 = String(e.stack || e); }

closeAll();
// ---------------------------------------------------------------------------------------------- 10. cost
try {
  const g = makeGame();
  /*NODE_PACE*/
  const yt = [], ms = (fn) => { yt.push(yard()); const t0 = cpu(); fn(); return cpu() - t0; };
  const builds = {};
  for (const [name, fx] of Object.entries({ ward: F.ward, lab: F.lab })) {
    const xs = [];
    for (let i = 0; i < 7; i++) { let P; xs.push(ms(() => { P = devicePanel(g, clone(fx)); })); P.dispose(); }
    xs.sort((a, b) => a - b);
    builds[name] = +xs[3].toFixed(2);
  }
  const L = openP(g, F.lab);
  const vals = clone(F.lab.vals);
  const xs = [];
  for (let i = 0; i < 200; i++) {
    vals.level = (i % 100) / 100; vals.vit.hr = 60 + i % 50; vals.bars = { a: (i % 10) / 10, b: 0.5 }; vals['h.who'].for = i + ' min';
    vals.slots[0].f.eased = i % 2 ? 1 : 0; vals.strip = [i % 3 / 3, 0.2, 0.3, 0.4];
    xs.push(ms(() => live(L, vals, 0)));
  }
  xs.sort((a, b) => a - b);
  out.cost = { builds, liveMedian: +xs[100].toFixed(3), live90: +xs[180].toFixed(3), liveKeys: Object.keys(vals).length, slow: slowOf(yt) };
} catch (e) { out.err10 = String(e.stack || e); }

closeAll();
// ---------------------------------------------------------------------------------------------- 11. the legacy path, free_panel, glyphs
try {
  const g = makeGame();
  const v1 = { t: 'hdev_open', pos: [10, 40, 10], kind: 'frame', label: 'Harvest Frame', v: 4, occ: [{ slot: 0, id: 'n7', name: 'Mara Velden', mode: 'endure', vit: { blood: 0.7 } }],
    st: { on: true }, cfg: {}, pw: 0.8, actions: [{ a: 'free', label: 'Unclamp her', slot: 0, enabled: true }], fields: [] };
  g.player.pos = [10.5, 41, 11];
  const P1 = devicePanel(g, v1);
  g.ui.win = { kind: 'hdev', obj: P1, el: P1.el };
  const legacy = { v2: P1.el.classList.contains('hv2'), desc: !!P1.el.querySelector('.hdp-desc'), free: !!P1.el.querySelector('button[data-a="free"]') };
  const m2 = clone(F.orrery); m2.pos = [10, 40, 10];
  P1.refresh(m2);
  const swapped = { opened: g.opened.length, isV2: g.opened[0] && g.opened[0].pv === 2, closeSent: g.sent.filter((m) => m.t === 'hdev_close').length, superseded: !!P1.superseded,
    win: g.ui.win && g.ui.win.obj === g.opened[0] };
  for (const o of g.opened) o.dispose();                    // (the hand-over's window closed: its keys let go of the page)
  // free_panel: "free" in her menu opens her device's panel on her place, Held tab
  const g2 = makeGame();
  g2.entities.map.set('n9', { last: { name: 'Ilsa', hold: { k: 'orrery', m: 'endure', at: [3, 60, -4], s: 1 } } });
  const calls = [];
  const menu = { obj: { act: (a) => calls.push(a) } };
  const wired = freePanel(g2, menu, { id: 'n9', menu: ['talk', 'free'], free_panel: true });
  menu.obj.act('free'); menu.obj.act('talk');
  const viaLabels = { obj: { act: (a) => calls.push('L' + a) } };
  freePanel(g2, viaLabels, { id: 'n9', labels: { free: 'Let her up', free_panel: { pos: [7, 61, 2], slot: 0 } } });
  viaLabels.obj.act('free');
  const plain = { obj: { act: (a) => calls.push('P' + a) } };
  const notWired = freePanel(g2, plain, { id: 'n9', menu: ['free'] });
  plain.obj.act('free');
  // the glyph script: anchors.js's table is panel_math.js's
  let glyphDiff = 0;
  for (let t = 0; t < 224; t++) if (JSON.stringify(A.glyphOf(t)) !== JSON.stringify(PM.glyphStrokes(t))) glyphDiff++;
  out.legacy = { legacy, swapped, free: { wired, notWired, calls, opens: g2.sent }, glyphs: { same: JSON.stringify(A.GLYPHS) === JSON.stringify(PM.GLYPHS), glyphDiff } };
} catch (e) { out.err11 = String(e.stack || e); }
closeAll();
// ---------------------------------------------------------------------------------------------- 12. the light rule through the stylesheet
// The page draws what the stylesheet says as well as what the code sets: a state class (a lock open, a latch set, an
// empty cell, a dimmed place, a lit pin) that changes opacity or a brightness filter must ease like an inline change.
// A small cascade of the panel's own stylesheet (selectors with classes, attributes, :disabled/:empty/:not(:empty)/
// :last-child, descendant/child/sibling combinators, ::before/::after boxes, specificity, !important and the
// prefers-reduced-motion block) and the transitions it declares (CSS 'ease' curve) give each visible element's and box's
// brightness - its opacity times its brightness() filter, times its ancestors' - frame by frame, as the browser shows it.
const CSSM = (() => {
  const splitTop = (s, sep) => { const out = []; let depth = 0, q = null, cur = ''; for (const ch of s) { if (q) { if (ch === q) q = null; cur += ch; continue; } if (ch === '"' || ch === "'") { q = ch; cur += ch; continue; } if (ch === '(') depth++; else if (ch === ')') depth--; if (ch === sep && depth === 0) { out.push(cur); cur = ''; } else cur += ch; } if (cur.trim()) out.push(cur); return out; };
  const time = (x) => { const m = /^(-?[\d.]+)(ms|s)$/.exec(String(x).trim()); return m ? Number(m[1]) / (m[2] === 'ms' ? 1000 : 1) : 0; };
  const parseTransition = (v) => {
    if (v.trim() === 'none') return { props: ['none'], durs: [0] };
    const props = [], durs = [];
    for (const item of splitTop(v, ',')) {
      let prop = 'all', dur = null;
      for (const t of item.trim().split(/\s+(?![^(]*\))/)) {
        if (/^-?[\d.]+m?s$/.test(t)) { if (dur === null) dur = time(t); }
        else if (!/^(ease|linear|ease-in|ease-out|ease-in-out|step-start|step-end|cubic-bezier\(.*\)|steps\(.*\))$/.test(t)) prop = t;
      }
      props.push(prop); durs.push(dur === null ? 0 : dur);
    }
    return { props, durs };
  };
  const compound = (s) => {
    const c = { tag: null, id: null, cls: [], attrs: [], pseudo: [], pel: null };
    const re = /^([a-zA-Z*][\w-]*)|#([\w-]+)|\.([\w-]+)|\[([\w-]+)(?:=(?:"([^"]*)"|'([^']*)'|([^\]]*)))?\]|::([\w-]+)|:([\w-]+(?:\([^)]*\))?)/g;
    let m, pos = 0;
    while (pos < s.length && (m = re.exec(s))) {
      if (m.index !== pos) return null;
      pos = re.lastIndex;
      if (m[1]) c.tag = m[1].toLowerCase(); else if (m[2]) c.id = m[2]; else if (m[3]) c.cls.push(m[3]);
      else if (m[4]) c.attrs.push([m[4], m[5] !== undefined ? m[5] : m[6] !== undefined ? m[6] : m[7] !== undefined ? m[7] : null]);
      else if (m[8]) c.pel = m[8]; else if (m[9]) c.pseudo.push(m[9]);
    }
    return pos === s.length ? c : null;
  };
  const parseSel = (sel) => {
    const toks = sel.trim().split(/\s*([>+~])\s*|\s+/).filter((x) => x !== undefined && x !== '');
    const parts = []; let comb = null;
    for (const t of toks) {
      if (t === '>' || t === '+' || t === '~') { comb = t; continue; }
      const c = compound(t); if (!c) return null;
      parts.push({ c, comb: parts.length ? (comb || ' ') : null }); comb = null;
    }
    if (!parts.length || parts.slice(0, -1).some((p) => p.c.pel)) return null;
    const spec = [0, 0, 0];
    for (const p of parts) { spec[0] += p.c.id ? 1 : 0; spec[1] += p.c.cls.length + p.c.attrs.length + p.c.pseudo.length; spec[2] += (p.c.tag && p.c.tag !== '*' ? 1 : 0) + (p.c.pel ? 1 : 0); }
    return { parts, pel: parts[parts.length - 1].c.pel, spec, last: parts[parts.length - 1].c };
  };
  const isEmpty = (el) => !el.childNodes.some((n) => n instanceof El || (n.data || '') !== '');
  const matchC = (el, c) => {
    if (!(el instanceof El)) return false;
    if (c.tag && c.tag !== '*' && el.tagName !== c.tag.toUpperCase()) return false;
    if (c.id && el.id !== c.id) return false;
    for (const k of c.cls) if (!el._cls.has(k)) return false;
    for (const [a, v] of c.attrs) {
      if (a === 'hidden') { if (!el.hidden && !('hidden' in el.attrs)) return false; continue; }
      const x = a === 'type' ? (el.type || el.getAttribute('type')) : el.getAttribute(a);
      if (x === null || x === undefined || x === '' && v === null && !(a in el.attrs)) return false;
      if (v !== null && String(x) !== v) return false;
    }
    for (const p of c.pseudo) {
      if (p === 'disabled') { if (!el.disabled) return false; }
      else if (p === 'checked') { if (!el.checked) return false; }
      else if (p === 'empty') { if (!isEmpty(el)) return false; }
      else if (p === 'not(:empty)') { if (isEmpty(el)) return false; }
      else if (p === 'last-child') { const ps = el.parentNode; if (!ps || ps.children[ps.children.length - 1] !== el) return false; }
      else return false;                                       // (:hover, :focus, :active ... - nobody points here)
    }
    return true;
  };
  const matchS = (el, ps, i = ps.parts.length - 1) => {
    if (!matchC(el, ps.parts[i].c)) return false;
    if (i === 0) return true;
    const comb = ps.parts[i].comb;
    if (comb === '>') return matchS(el.parentNode, ps, i - 1);
    if (comb === '+' || comb === '~') {
      const sib = el.parentNode ? el.parentNode.children : []; const k = sib.indexOf(el);
      if (comb === '+') return k > 0 && matchS(sib[k - 1], ps, i - 1);
      for (let j = k - 1; j >= 0; j--) if (matchS(sib[j], ps, i - 1)) return true;
      return false;
    }
    for (let n = el.parentNode; n instanceof El; n = n.parentNode) if (matchS(n, ps, i - 1)) return true;
    return false;
  };
  const parse = (src) => {
    src = src.replace(/\/\*[\s\S]*?\*\//g, '');
    const rules = [], unparsed = []; let order = 0;
    const walk = (s, media) => {
      let i = 0;
      while (i < s.length) {
        const open = s.indexOf('{', i); if (open < 0) return;
        const head = s.slice(i, open).trim();
        let depth = 1, k = open + 1, q = null;
        for (; k < s.length && depth; k++) { const ch = s[k]; if (q) { if (ch === q) q = null; continue; } if (ch === '"' || ch === "'") q = ch; else if (ch === '{') depth++; else if (ch === '}') depth--; }
        const body = s.slice(open + 1, k - 1);
        i = k;
        if (head.startsWith('@keyframes')) continue;
        if (head.startsWith('@media')) { walk(body, /prefers-reduced-motion:\s*reduce/.test(head) ? 'reduce' : 'other'); continue; }
        const decl = {};
        for (const d of splitTop(body, ';')) {
          const c = d.indexOf(':'); if (c < 0) continue;
          const p = d.slice(0, c).trim().toLowerCase(); let v = d.slice(c + 1).trim();
          const imp = /!important$/.test(v); v = v.replace(/\s*!important$/, '');
          if (p === 'transition') { const t = parseTransition(v); decl['transition-property'] = [t.props, imp]; decl['transition-duration'] = [t.durs, imp]; }
          else if (p === 'transition-property') decl[p] = [v.split(',').map((x) => x.trim()), imp];
          else if (p === 'transition-duration') decl[p] = [v.split(',').map(time), imp];
          else if (p === 'opacity' || p === 'filter' || p === 'content' || p === 'display') decl[p] = [v, imp];
        }
        if (!Object.keys(decl).length) continue;
        for (const sel of splitTop(head, ',')) { const ps = parseSel(sel); if (ps) rules.push({ ps, decl, media, order: order++ }); else unparsed.push(sel.trim()); }
      }
    };
    walk(src, null);
    return { rules, unparsed };
  };
  const cmp = (a, b) => { for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return a[i] - b[i]; return 0; };
  const bri = (f) => { let v = 1; const re = /brightness\(([\d.]+)\)/g; let m; while ((m = re.exec(String(f || '')))) v *= Number(m[1]); return v; };
  const ease = (x) => {
    if (x <= 0) return 0; if (x >= 1) return 1;
    const p1x = 0.25, p1y = 0.1, p2x = 0.25;
    let t = x;
    for (let i = 0; i < 10; i++) {
      const fx = 3 * p1x * t * (1 - t) ** 2 + 3 * p2x * t * t * (1 - t) + t ** 3 - x;
      const dx = 3 * p1x * (1 - t) ** 2 + 6 * (p2x - p1x) * t * (1 - t) + 3 * (1 - p2x) * t * t;
      if (Math.abs(fx) < 1e-7 || Math.abs(dx) < 1e-6) break;
      t = Math.min(1, Math.max(0, t - fx / dx));
    }
    return 3 * p1y * t * (1 - t) ** 2 + 3 * 1 * t * t * (1 - t) + t ** 3;
  };
  // a measuring eye on one panel: step(now) after each frame; worst = the largest brightness step of any element or box
  const eye = (root, sheet, reduce) => {
    const rules = sheet.rules.filter((r) => r.media !== 'other' && (r.media !== 'reduce' || reduce));
    const st = new Map();
    let prev = new Map(), worst = 0, what = '', n = 0;
    const cascade = (el, pel) => {
      const win = {};
      for (const r of rules) {
        if ((r.ps.pel || null) !== pel) continue;
        const L = r.ps.last;
        if (L.cls.length && !L.cls.every((k) => el._cls.has(k))) continue;
        if (!matchS(el, r.ps)) continue;
        const key = null;
        for (const p in r.decl) {
          const [v, imp] = r.decl[p];
          const k2 = [imp ? 1 : 0, r.ps.spec[0], r.ps.spec[1], r.ps.spec[2], r.order];
          if (!win[p] || cmp(k2, win[p].k) > 0) win[p] = { v, k: k2 };
        }
      }
      return win;
    };
    const dur = (win, prop) => {
      const props = win['transition-property'] ? win['transition-property'].v : ['all'];
      const durs = win['transition-duration'] ? win['transition-duration'].v : [0];
      let idx = -1;
      props.forEach((p, i) => { if (p === prop || p === 'all') idx = i; });
      return idx < 0 || props[0] === 'none' ? 0 : durs[idx % durs.length] || 0;
    };
    const prop = (key, which, target, D, now) => {
      let s = st.get(key + which);
      if (!s) { s = { from: target, to: target, t0: now, D: 0, last: target }; st.set(key + which, s); return target; }
      const at = s.D > 0 ? s.from + (s.to - s.from) * ease(Math.min(1, (now - s.t0) / s.D)) : s.to;
      if (Math.abs(target - s.last) > 1e-6) { s.from = at; s.to = target; s.t0 = now; s.D = D; s.last = target; }
      return s.D > 0 ? s.from + (s.to - s.from) * ease(Math.min(1, (now - s.t0) / s.D)) : s.to;
    };
    const ids = new Map(); let nid = 0;
    const idOf = (el) => { let i = ids.get(el); if (i === undefined) { i = 'n' + (nid++); ids.set(el, i); } return i; };
    const level = (el, win, now, pel) => {
      const key = idOf(el) + (pel || '');
      const io = !pel && el.style.opacity !== '' && el.style.opacity !== undefined ? Number(el.style.opacity) : NaN;
      const o = Number.isFinite(io) ? io : win.opacity ? Number(win.opacity.v) : 1;
      const ib = !pel && el.style.filter ? bri(el.style.filter) : null;
      const b = ib !== null ? ib : win.filter ? bri(win.filter.v) : 1;
      return prop(key, 'o', Number.isFinite(o) ? o : 1, dur(win, 'opacity'), now) * prop(key, 'b', b, dur(win, 'filter'), now);
    };
    return {
      step(now) {
        const cur = new Map();
        const walk = (el, up) => {
          if (el.style.display === 'none' || el.hidden) return;
          const win = cascade(el, null);
          if (win.display && win.display.v === 'none') return;
          const lv = up * level(el, win, now, null);
          cur.set(el, lv);
          for (const pel of ['before', 'after']) {
            const pw = cascade(el, pel);
            if (!pw.content || pw.content.v === 'none' || (pw.display && pw.display.v === 'none')) continue;
            cur.set(idOf(el) + pel, lv * level(el, pw, now, pel));
          }
          for (const c of el.children) walk(c, lv);
        };
        walk(root, 1);
        for (const [k, v] of cur) {
          if (!prev.has(k)) continue;
          const d = Math.abs(v - prev.get(k));
          if (d > worst) { worst = d; what = typeof k === 'string' ? '::' + k.replace(/^n\d+/, '') : k.tagName + '.' + k.className; }
        }
        n = Math.max(n, cur.size);
        prev = cur;
      },
      get worst() { return +worst.toFixed(3); }, get what() { return what; }, get n() { return n; },
    };
  };
  return { parse, eye };
})();
const MM = { on: false, ls: new Set() };
const mmStub = () => ({ get matches() { return MM.on; }, addEventListener: (t, fn) => MM.ls.add(fn), removeEventListener: (t, fn) => MM.ls.delete(fn) });
const lightScenario = (reduce) => {
  MM.on = reduce;
  globalThis.matchMedia = () => mmStub();
  const sheet = CSSM.parse(document.head.children.find((e) => e.id === W.STYLE_ID).textContent);
  const g = makeGame();
  const L = openP(g, F.lab);
  const E = CSSM.eye(L.el, sheet, reduce);
  const lk = (id) => L.widgets[id];
  const cells = (a) => ({ strip: [a, 0.5, a, 0.5], series: { cells: [a, 0.5, a, 0.5, a, 0.5, a, 0.5], V: 3, I: 0.2 }, ring: { angle: 1, cells: [a === null ? null : 1, null, 1, a, 1, null] },
    drumv: [[a === null, false, true, false, a !== null, false], [false, true, false, a === null, false, true], [true, true, false, false, a !== null, true]] });
  const acts12 = {
    1: () => L.setTab('tamper', false),
    5: () => live(L, { 'lk.grille': { st: 'open', tries: 0, until: 0, clue: [3, 5, 3], t0: null } }),
    35: () => live(L, { 'lk.grille': { st: 'shut', tries: 0, until: 0, clue: [3, 5, 3], t0: null } }),
    40: () => live(L, { 'lk.seal': { st: 'out', tries: 3, until: 30, clue: [1, 2, 0], t0: null } }),
    50: () => live(L, { 'a.bleed': { en: true, why: null, cd: 0 } }),
    60: () => { const b = L.el.querySelector('button[data-r="0"][data-c="1"]'); if (b) b.click(); },
    70: () => live(L, { 'lk.seal': { st: 'shut', tries: 0, until: 0, clue: [1, 2, 0], t0: null } }),
    75: () => key(lk('lk.seal').el, '2'),
    80: () => live(L, { 'a.bleed': { en: false, why: 'Only with nobody on it.', cd: 0 } }),
    90: () => { const b = L.el.querySelector('button[data-r="0"][data-c="1"]'); if (b) b.click(); },
    100: () => L.setTab('machine', false),
    105: () => live(L, { 'a.latch': { on: true, en: false, why: 'The hive must reset it.', cd: 0 } }),
    110: () => live(L, Object.assign(cells(null), { 'a.cell': { en: true, why: null, cd: 0 } })),
    140: () => live(L, Object.assign(cells(0.4), { 'a.cell': { en: false, why: 'Not now.', cd: 0 } })),
    170: () => live(L, cells(null)),
    200: () => live(L, cells(0.4)),
    210: () => L.setTab('held', false),
    215: () => live(L, { vit: { hr: 70, bp: [118, 80], spo2: 98, temp: 37, pain: 0.95, stress: 0.95, con: 1, failing: null } }, 0),
    230: () => { const b = L.el.querySelector('button[data-a="soothe"]'); if (b) b.click(); },
    245: () => live(L, { vit: { hr: 70, bp: [118, 80], spo2: 98, temp: 37, pain: 0.05, stress: 0.1, con: 1, failing: null } }, 0),
    275: () => live(L, { vit: { hr: 70, bp: [118, 80], spo2: 98, temp: 37, pain: 0.95, stress: 0.95, con: 1, failing: null } }, 0),
  };
  E.step(NOW);
  for (let i = 0; i < 300; i++) { if (acts12[i]) acts12[i](); advance(1 / 60); L.tick(1 / 60); E.step(NOW); }
  const lab = { worst: E.worst, what: E.what, n: E.n };
  L.dispose(); OPEN.splice(OPEN.indexOf(L), 1);
  // the ward's place filter, typed
  const Wd = openP(g, F.ward);
  const E2 = CSSM.eye(Wd.el, sheet, reduce);
  const f = Wd.el.querySelector('input.hv-filter');
  E2.step(NOW);
  for (let i = 0; i < 80; i++) {
    if (i === 10) { f.value = 'mari'; f.dispatch('input'); }
    if (i === 30) { f.value = ''; f.dispatch('input'); }
    if (i === 50) { f.value = 'ash'; f.dispatch('input'); }
    advance(1 / 60); Wd.tick(1 / 60); E2.step(NOW);
  }
  const ward = { worst: E2.worst, what: E2.what, n: E2.n };
  Wd.dispose(); OPEN.splice(OPEN.indexOf(Wd), 1);
  delete globalThis.matchMedia; MM.on = false;
  return { lab, ward, rules: sheet.rules.length, unparsed: sheet.unparsed.slice(0, 5) };
};
try {
  out.sheetLight = { normal: lightScenario(false), reduced: lightScenario(true) };
} catch (e) { out.err12 = String(e.stack || e); }

closeAll();
// ---------------------------------------------------------------------------------------------- 13. pulses: at most 2 Hz, +-22 %
// every pulsing element (a running step's swell, the order lock's clue, the timing ring) over 5 s of frames: its swing
// (half its range) at most 0.22 and its rate (crossings of its middle, with hysteresis) at most 2 a second; the vitals
// monitor draws at most 2 beats a second whatever her heart rate, and a wave at most 2 cycles a second
try {
  const g = makeGame();
  const L = openP(g, F.lab);
  L.setTab('tamper', true);
  live(L, { 'seq.tamp': { st: [['done', null, 1], ['run', null, 0.5], ['locked', 'Wait for the vent first.', 0]] } });
  frames(L, 30);
  const sel = { run: () => L.widgets['seq.tamp'].el.querySelector('[data-step="tamp.1"]').querySelector('.hv-vnode'),
    clue: () => L.widgets['lk.seal'].el.querySelector('.hv-lscell'), ring: () => L.widgets['lk.loop'].el.querySelector('circle.hv-ltring') };
  const series = { run: [], clue: [], ring: [] };
  const T = 300;
  for (let i = 0; i < T; i++) { advance(1 / 60); L.tick(1 / 60); for (const k in sel) { const e = sel[k](); series[k].push(e ? Number(e.style.opacity) : NaN); } }
  const stats = (xs) => {
    const lo = Math.min(...xs), hi = Math.max(...xs), mid = (lo + hi) / 2, band = (hi - lo) * 0.15;
    let side = 0, cross = 0;
    for (const x of xs) { const s = x > mid + band ? 1 : x < mid - band ? -1 : 0; if (s && side && s !== side) cross++; if (s) side = s; }
    return { swing: +((hi - lo) / 2).toFixed(3), hz: +(cross / 2 / (T / 60)).toFixed(2), lo: +lo.toFixed(3), hi: +hi.toFixed(3) };
  };
  const pulses = {};
  for (const k in series) pulses[k] = stats(series[k]);
  // a racing heart is drawn at 2 beats a second at most (the number says the rest); a fast wave at 2 cycles a second
  L.setTab('held', true);
  live(L, { vit: { hr: 150, bp: [118, 80], spo2: 98, temp: 37, pain: 0, stress: 0.1, con: 1, failing: null } }, 0);
  frames(L, 40);
  const beatHz = Number(L.widgets.vit.el.querySelector('svg.hv-monitor').getAttribute('data-hz'));
  L.setTab('machine', true);
  live(L, { wave: { hz: 3.5, amp: 1, ph0: 0 } });
  frames(L, 20);
  const wy = [].concat(...L.el.querySelectorAll('polyline.hv-wline').map((p) => (p.getAttribute('points') || '').split(' ').filter(Boolean).map((q) => q.split(',').map(Number))));
  wy.sort((a, b) => a[0] - b[0]);
  let peaks = 0; for (let i = 1; i < wy.length - 1; i++) if (wy[i][1] < wy[i - 1][1] && wy[i][1] <= wy[i + 1][1] && wy[i][1] < 12) peaks++;
  out.pulses = { pulses, beatHz, bpmText: L.widgets.vit.el.querySelector('.hv-bpm').textContent, wavePeaks: peaks, waveHz: Number(L.widgets.wave.el.querySelector('svg.hv-wglass').getAttribute('data-hz')),
    waveRate: L.widgets.wave.el.querySelector('.hv-slast').textContent };
} catch (e) { out.err13 = String(e.stack || e); }

closeAll();
// ---------------------------------------------------------------------------------------------- 14. less motion (prefers-reduced-motion)
try {
  MM.on = true; MM.ls.clear();
  globalThis.matchMedia = () => mmStub();
  const g = makeGame();
  const O = openP(g, F.orrery);
  const listenersOpen = MM.ls.size;
  live(O, { vit: { hr: 80, bp: [118, 80], spo2: 98, temp: 37, pain: 0, stress: 0.1, con: 1, failing: null } });
  frames(O, 5);
  const tr = () => O.el.querySelector('polyline.hv-trace').getAttribute('points');
  const sw = () => O.el.querySelector('line.hv-sweep').style.display;
  const a = tr();
  frames(O, 30);
  const b = tr();
  const swStill = sw();
  // the needle: set at once
  live(O, { toll: { v: 0.2, x: {} } });
  O.tick(1 / 60);
  const needle = O.widgets.toll.el.querySelector('g.hv-needle').getAttribute('transform');
  const want = 'rotate(' + (160 + 220 * 0.2).toFixed(2) + ' 60 48)';
  // motion asked for again (the setting changed while it was open): the trace sweeps
  MM.on = false; for (const fn of MM.ls) fn({ matches: false });
  frames(O, 20);
  const c = tr(); frames(O, 20); const d = tr();
  MM.on = true; for (const fn of MM.ls) fn({ matches: true });
  O.dispose(); OPEN.splice(OPEN.indexOf(O), 1);
  const listenersClosed = MM.ls.size;
  // the laboratory: waves, beads, a running step, the order clue, the timing ring, a faltering lamp
  const L = openP(g, F.lab);
  L.setTab('machine', true);
  live(L, { flow: { e: { e: 1 }, n: {} }, lamp: 'bad', 'h.state': 'fault', wave: { hz: 0.5, amp: 1, ph0: 0 } });
  frames(L, 90);
  const wl = () => L.el.querySelectorAll('polyline.hv-wline').map((p) => p.getAttribute('points')).join('|');
  const beads = () => L.el.querySelectorAll('circle.hv-bead').map((x) => x.getAttribute('cx') + '/' + x.style.opacity).join(',');
  const w1 = wl(), b1 = beads();
  frames(L, 30);
  const w2 = wl(), b2 = beads();
  const lampOps = []; for (let i = 0; i < 60; i++) { frames(L, 1); lampOps.push(Number(L.widgets['h.state'].el.querySelector('.hv-lampdot').style.opacity)); }
  L.setTab('tamper', true);
  live(L, { 'seq.tamp': { st: [['done', null, 1], ['run', null, 0.5], ['locked', 'Wait for the vent first.', 0]] } });
  frames(L, 30);
  const runOps = [], clueOps = [], ringOps = [], nowTexts = new Set();
  for (let i = 0; i < 160; i++) {
    frames(L, 1);
    runOps.push(Number(L.widgets['seq.tamp'].el.querySelector('[data-step="tamp.1"]').querySelector('.hv-vnode').style.opacity));
    clueOps.push(...L.widgets['lk.seal'].el.querySelectorAll('.hv-lscell').map((x) => Number(x.style.opacity)));
    ringOps.push(Number(L.widgets['lk.loop'].el.querySelector('circle.hv-ltring').style.opacity));
    nowTexts.add(L.widgets['lk.loop'].el.querySelector('.hv-ltnow').textContent);
  }
  const spread = (xs) => +(Math.max(...xs) - Math.min(...xs)).toFixed(3);
  out.calm = { a: !!a && a.length > 20, still: a === b, sweep: swStill, needle, want, resumed: c !== d, listenersOpen, listenersClosed,
    waveStill: w1 === w2 && w1.length > 20, beadsStill: b1 === b2, beadsHidden: L.el.querySelectorAll('circle.hv-bead').every((x) => Number(x.style.opacity) === 0),
    lamp: spread(lampOps), lampAt: lampOps[lampOps.length - 1], run: spread(runOps), clue: spread(clueOps), ring: spread(ringOps), nowTexts: [...nowTexts].sort(),
    ranks: L.widgets['lk.seal'].el.querySelectorAll('.hv-lsrank').map((x) => x.textContent), stillNote: L.widgets['lk.seal'].el.querySelector('.hv-lstill').textContent };
  L.dispose(); OPEN.splice(OPEN.indexOf(L), 1);
  delete globalThis.matchMedia; MM.on = false; MM.ls.clear();
} catch (e) { out.err14 = String(e.stack || e); delete globalThis.matchMedia; MM.on = false; }

closeAll();
// ---------------------------------------------------------------------------------------------- 15. a control waits for its answer; arms; the dial's echo
try {
  // three presses of Take before any answer: one act; after the answer, the next press acts
  const g = makeGame();
  const L = openP(g, F.lab);
  L.setTab('machine', true);
  const take = L.widgets['tray.take'].el.querySelector('button[data-a="take"]');
  take.click(); take.click(); take.click();
  const take3 = acts(g).length;
  const pendingCls = L.widgets['tray.take'].el.classList.contains('hv-pending');
  answerAll(L, g);
  take.click();
  const takeAfter = acts(g).length;
  answerAll(L, g);
  // a key pressed twice 150 ms apart with no answer: one act; 2 s without an answer and it may be pressed again
  const g2 = makeGame();
  const O = openP(g2, F.orrery);
  O.setTab('machine', true);
  live(O, { 'a.flask': { en: true, why: null, cd: 0 } });
  const flask = O.el.querySelector('button[data-a="flask"]');
  flask.click(); advance(0.15); O.tick(0.15); flask.click();
  const flask2 = acts(g2).length;
  frames(O, 130);
  flask.click();
  const flaskLater = acts(g2).length;
  // a hold let go before the server's "holding": its up still goes
  O.setTab('held', true);
  g2.sent.length = 0;
  const ov = O.el.querySelector('button[data-a="override"]');
  ov.dispatch('pointerdown', { button: 0 }); ov.dispatch('pointerup', {});
  const quickHold = acts(g2).map((m) => m.ph);
  answerAll(O, g2);
  // an armed key the server takes away is disarmed; offered again it asks again first
  const g3 = makeGame();
  const L3 = openP(g3, F.lab);
  const free = () => L3.el.querySelector('button[data-a="free"]');
  free().click();
  const armedA = free().classList.contains('armed');
  live(L3, { 'a.free': { en: false, why: 'Not now.', cd: 0 } }, 0);
  const armedOff = { cls: free().classList.contains('armed'), text: free().textContent };
  live(L3, { 'a.free': { en: true, why: null, cd: 0 } }, 0);
  free().click();
  const afterOne = acts(g3).length;
  free().click();
  const afterTwo = acts(g3).map((m) => m.a);
  // a dial let go with an echo of its old setting held back: it keeps the value it sent until the answer; done, the stale
  // echo is dropped and the server's setting follows; any other answer puts it back
  const g4 = makeGame();
  const O4 = openP(g4, F.orrery);
  const D = O4.widgets['d.gov'];
  D.dragTo(0.65);
  live(O4, { 'd.gov': { cur: 1.0, range: [0.3, 1.0], en: true, why: null } });
  D.release();
  frames(O4, 3);
  const afterRelease = D.shown();
  const sentArg = acts(g4).map((m) => m.arg);
  answerAll(O4, g4, 'ok', true);
  frames(O4, 2);
  const afterOk = D.shown();
  live(O4, { 'd.gov': { cur: 0.65, range: [0.3, 0.65], en: true, why: null } });
  frames(O4, 2);
  const afterLive = D.shown();
  const ghostGone = O4.widgets.draw.el.querySelector('g.hv-ghost').style.display;
  D.dragTo(0.5); D.release();
  answerAll(O4, g4, 'nothing', false);
  frames(O4, 2);
  const afterNothing = D.shown();
  out.waits = { take3, pendingCls, takeAfter, flask2, flaskLater, quickHold, armedA, armedOff, afterOne, afterTwo, afterRelease, sentArg, afterOk, afterLive, ghostGone, afterNothing };
} catch (e) { out.err15 = String(e.stack || e); }

closeAll();
// ---------------------------------------------------------------------------------------------- 16. routing and focus guards, keys kept to the panel
try {
  const g = makeGame();
  const capCount = () => (WIN.on['keydown:capture'] || []).length;
  const cap0 = capCount();
  const L = openP(g, F.lab);
  const who0 = L.widgets['h.who'].el.textContent, vit0 = L.widgets.vit.el.querySelector('.hv-bpm').textContent;
  // values for place 2 while place 1 (focus 0) is shown: her own (slot-scoped) are not applied, the device's are
  live(L, { 'h.who': { name: 'Someone Else', for: '9 h', doing: 'x' }, vit: { hr: 150, bp: [90, 60], spo2: 90, temp: 39, pain: 0.9, stress: 0.9, con: 0.5, failing: 'blood loss' }, level: 0.9 }, 1);
  const other = { who: L.widgets['h.who'].el.textContent === who0, vit: L.widgets.vit.el.querySelector('.hv-bpm').textContent === vit0, level: L.widgets.level.el.querySelector('text.hv-gval').textContent };
  // another device's live values and answers are not this panel's
  L.onLive({ t: 'hdev_live', pos: [L.pos[0] + 1, L.pos[1], L.pos[2]], sig: L.sig, v: 3, rt: 60, focus: 0, tab: L.tab, vals: { level: 0.1 } });
  const otherLive = L.widgets.level.el.querySelector('text.hv-gval').textContent;
  L.setTab('machine', true);
  L.widgets['tray.take'].el.querySelector('button[data-a="take"]').click();
  const rid = acts(g)[0].rid;
  L.onResult({ t: 'hdev_result', pos: [L.pos[0], L.pos[1] + 1, L.pos[2]], rid, a: 'take', slot: null, ok: true, code: 'ok', text: 'ANOTHER DEVICE' });
  const otherResult = { text: L.resultEl.textContent, pending: L.widgets['tray.take'].el.classList.contains('hv-pending') };
  answerAll(L, g);
  // the keys the panel takes stop there (the game never also acts on them); others go on
  const seen = [];
  const bubble = (e) => seen.push(e.key);
  WIN.addEventListener('keydown', bubble);
  const tabWas = L.tab;
  key(L.el, ']');
  const tabNow = L.tab;
  key(L.el, 'x');
  const track = L.widgets['d.pace'].el.querySelector('[data-a="dial"]');
  key(track, 'ArrowDown');
  WIN.removeEventListener('keydown', bubble);
  const capBefore = capCount() - cap0;
  L.dispose(); OPEN.splice(OPEN.indexOf(L), 1);
  const capAfter = capCount() - cap0;
  out.routing = { other, otherLive, otherResult, seen, handled: tabWas !== tabNow, capBefore, capAfter };
} catch (e) { out.err16 = String(e.stack || e); }

closeAll();
// ---------------------------------------------------------------------------------------------- 17. controls.md's forms, a11y, sprites, ids
try {
  const g = makeGame();
  const L = openP(g, F.lab);
  L.setTab('machine', true);
  // a tray row in CONTROLS 2.4's form (no en) can be taken; one that says en false cannot
  live(L, { 'tray.take': [{ i: 0, k: 'chitin_plate', label: 'Chitin Plate', n: 3 }, { i: 1, k: 'haem_flask', label: 'Haem Flask', n: 1, en: false, note: 'Not now.' }] });
  const rows = L.widgets['tray.take'].el.querySelectorAll('button[data-a="take"]').map((b) => b.disabled);
  // its item's sprite at once, when the panel opens (sprites.js loaded with the module)
  const pic = L.widgets['tray.take'].el.querySelector('.hv-tpic').style.backgroundImage || '';
  // a gauge's live marks {v, m}: drawn, moved in place
  L.setTab('held', true);
  const c0 = counts.el;
  live(L, { level: { v: 0.4, m: [{ v: 0.6, label: 'the hive', tone: 1 }, { v: 0.9, label: 'cap', tone: 3 }] } });
  const knuckles1 = L.widgets.level.el.querySelectorAll('circle.hv-liveknuckle').filter((c) => c.style.display !== 'none').length;
  live(L, { level: { v: 0.5, m: [{ v: 0.7, label: 'the hive', tone: 1 }] } });
  const knuckles2 = L.widgets.level.el.querySelectorAll('circle.hv-liveknuckle').filter((c) => c.style.display !== 'none').length;
  const madeOnce = counts.el - c0;
  live(L, { level: { v: 0.6, m: [{ v: 0.8, label: 'the hive', tone: 1 }] } });
  const madeAgain = counts.el - c0 - madeOnce;
  const markTitle = L.widgets.level.el.querySelector('circle.hv-liveknuckle').querySelector('title').textContent;
  // meters are meters to assistive tech
  const meters = L.el.querySelectorAll('.hv-meter');
  const meterRoles = meters.map((m) => m.getAttribute('role') + ':' + (m.hasAttribute('aria-valuenow') || m.getAttribute('aria-valuetext') === 'unknown'));
  // the spark's tooltip is an SVG <title>
  const O = openP(g, F.orrery);
  O.setTab('machine', true);
  live(O, { spin: { all: [0.2, 0.4, 0.6] } });
  const sg = O.widgets.spin.el.querySelector('svg.hv-sglass');
  sg.rect = { top: 0, left: 0, width: 200, height: 40 };
  sg.dispatch('mousemove', { clientX: 200 });
  const sparkTip = sg.querySelector('title') ? sg.querySelector('title').textContent : null;
  const sparkAttr = sg.getAttribute('title');
  // a map's tokens say their labels on hover (SVG <title>)
  const m = clone(F.census);
  m.tabs[0].kids.push({ w: 'mapx', type: 'map', label: 'Ways', scope: 'device', nodes: [{ id: 'a', x: 0, y: 0, label: 'A' }, { id: 'b', x: 1, y: 0, label: 'B' }], edges: [{ id: 'e', a: 'a', b: 'b' }] });
  m.sig = 'feed0001';
  const C = openP(g, m);
  live(C, { mapx: { tok: [{ id: 't1', e: 'e', t: 0.5, tone: 1, label: 'A capsule' }], e: { e: 0.5 } } });
  const tok = C.el.querySelector('circle.hv-token');
  const tokTitle = tok && tok.querySelector('title') ? tok.querySelector('title').textContent : null;
  // a map whose nodes carry the plan's x and z (no y) is drawn all the same
  const m3 = clone(F.census);
  m3.tabs[0].kids.push({ w: 'mapz', type: 'map', label: 'Ways', scope: 'device', nodes: [{ id: 'a', x: 0, z: 0, label: 'A' }, { id: 'b', x: 4, z: 3, label: 'B' }], edges: [{ id: 'e', a: 'a', b: 'b' }] });
  m3.sig = 'feed0003';
  const C3 = openP(g, m3);
  const mapXZ = C3.widgets.mapz.el.querySelectorAll('circle.hv-bonedisc').length;
  // a place's tone in words as well as colour
  const Wd = openP(g, F.ward);
  const slots = clone(F.ward.vals.slots); slots[1].tone = 2; slots[2].tone = 3;
  live(Wd, { slots }, 0);
  const places = Wd.el.querySelectorAll('button.hv-place').slice(0, 3).map((b, i) => [b.querySelector('.hv-ptone').textContent, (b.getAttribute('aria-label') || '').includes(['ok', 'bad', 'critical'][i])]);
  // ids that name Object.prototype's members are widgets like any other; a __proto__ key in vals is only a key
  const m2 = clone(F.census);
  m2.tabs[0].kids.push({ w: 'constructor', type: 'note', label: 'C' }, { w: 'tostring', type: 'note', label: 'T' });
  m2.sig = 'feed0002';
  const P2 = openP(g, m2);
  const warnedBefore = warned.length;
  live(P2, JSON.parse('{"constructor": "hello", "__proto__": {"toll": {"v": 1}}, "hasOwnProperty": 3}'));
  out.forms = { rows, pic: pic.slice(0, 26), knuckles1, knuckles2, madeOnce, madeAgain, markTitle, meterRoles, sparkTip, sparkAttr, tokTitle, mapXZ, places,
    cons: [Object.prototype.hasOwnProperty.call(P2.widgets, 'constructor'), P2.widgets.constructor && P2.widgets.constructor.el.textContent], protoOk: Object.getPrototypeOf(P2.vals) === null,
    newWarnings: warned.slice(warnedBefore).filter((w) => /is not a function|share the id/.test(w)) };
} catch (e) { out.err17 = String(e.stack || e); }
closeAll();
// ---------------------------------------------------------------------------------------------- 18. the Lithic Cocoon since its redraw
try {
  const g = makeGame();
  const { doingWords } = await import(ROOTDIR + '/js/hollow/devpanel.js');
  const { iconSvg } = await import(ROOTDIR + '/js/icons.js');
  const { paint, S } = await import(ROOTDIR + '/js/textures.js');
  const her = (m) => ({ last: { name: 'Mara Velden', hold: { k: 'cocoon', m, at: [10, 40, 10], s: 0 } } });
  g.entities.map.set('n7', her('claustro'));
  g.player.pos = [10.5, 41, 11];
  const P = devicePanel(g, { t: 'hdev_open', pos: [10, 40, 10], kind: 'cocoon', label: 'Lithic Cocoon', v: 1, st: { grow: 0.5, cr: 4 }, cfg: {}, pw: 1, fields: [],
    occ: [{ slot: 0, id: 'n7', name: 'Mara Velden', mode: 'claustro', vit: { bone: 0.9 } }], actions: [{ a: 'free', label: 'Cut her out', slot: 0, enabled: true }] });
  g.ui.win = { kind: 'hdev', obj: P, el: P.el };
  const desc = P.el.querySelector('.hdp-desc').textContent, words = {};
  for (const m of F.cocoonModes) {
    g.entities.map.set('n7', her(m));
    advance(0.6); P.tick(0.6);
    words[m] = [P.el.querySelector('.hdp-doing').textContent, doingWords('', m) || null];
  }
  P.dispose();
  // the plate: is the middle of the sigil's notch (beside the spine, over the hip band) open to the ring - a way out over pixels
  // that are no line of light? (a pod's outline shuts it in)
  const t = paint('hdev_top:cocoon'), lit = (x, y) => t.d[(y * S + x) * 4 + 1] > 235 && t.d[(y * S + x) * 4] < 215;
  const open = (x0, y0) => {
    const seen = new Set([y0 * S + x0]), q = lit(x0, y0) ? [] : [[x0, y0]];
    while (q.length) {
      const [x, y] = q.pop();
      if (Math.hypot(x + 0.5 - S / 2, y + 0.5 - S / 2) > 12) return true;
      for (const [a, b] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]]) if (!seen.has(b * S + a) && !lit(a, b)) { seen.add(b * S + a); q.push([a, b]); }
    }
    return false;
  };
  let n = 0;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) if (lit(x, y)) n++;
  out.cocoon = { desc, words, icon: iconSvg('cocoon'), sigil: { lit: n, left: open(12, 13), right: open(19, 13), spine: lit(15, 12) && lit(16, 12) } };
} catch (e) { out.err18 = String(e.stack || e); }
out.warned = warned.slice(0, 30);
console.log(JSON.stringify(out));
'''


def main():
    t0 = time.time()
    node = shutil.which("node") or ("/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else None)
    if not node:
        print("     (Node.js not installed: nothing to run)")
        return 0
    fixtures = json.loads(FIXTURES_JSON.replace("\n", ""))
    # the modes a cocoon captive's snapshot carries, with the server's words for each (captive_mind.WORDS)
    from sentient.hollow import captive_mind as CM
    cocoon_words = {CM._hm("cocoon", m): CM.WORDS[("cocoon", m)] for m in CM.KIND_MODES["cocoon"]}
    fixtures["cocoonModes"] = sorted(cocoon_words)
    tmp = tempfile.mkdtemp(prefix="hollow_panel_client_")
    try:
        for sub in [""] + sorted(d for d in os.listdir(os.path.join(ROOT, "web", "js")) if os.path.isdir(os.path.join(ROOT, "web", "js", d))):
            os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
            src = os.path.join(ROOT, "web", "js", sub)
            for name in os.listdir(src):
                if name.endswith(".js"):
                    shutil.copyfile(os.path.join(src, name), os.path.join(tmp, "js", sub, name))
        with open(os.path.join(tmp, "package.json"), "w") as f:
            f.write('{"type": "module"}')
        with open(os.path.join(tmp, "fixtures.json"), "w") as f:
            json.dump(fixtures, f)
        with open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8") as f:
            f.write(RUN_JS.replace("/*NODE_PACE*/", NODE_PACE))
        r = subprocess.run([node, os.path.join(tmp, "run.mjs"), "file://" + tmp.replace("\\", "/")], capture_output=True, text=True, timeout=120, cwd=tmp)
        try:
            res = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            check(False, "the panel code ran in Node (%s)" % (r.stderr.strip()[-1500:] or r.stdout.strip()[-1500:]))
            return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    def section(key, err):
        if res.get(err):
            check(False, "%s ran (%s)" % (key, res[err][:1500]))
            return None
        return res.get(key)

    # 1. built once, updated in place
    o = section("once", "err1")
    if o:
        check(o["root"] == "hdev-panel:true", "the panel docks as #hdev-panel.hv2 (%s)" % o["root"])
        check(o["same"] and o["madeRefresh"] == 0, "100 refreshes with the same sig keep every one of its %d elements and make none (%d made)"
              % (o["n"], o["madeRefresh"]))
        check(o["madeLive"] == 0, "100 live messages make no element either (%d made)" % o["madeLive"])
        check(o["draw"] == "49 ml/h" and "99 min" in o["who"], "... and the values change in place (%s; %s)" % (o["draw"], o["who"]))
        check(o["focusSent"] == 0, "a refresh of the view the server already has sends no hdev_focus (%s)" % o["focusSent"])
    s = res.get("resig")
    if s:
        check(s["sig"] == "beef0001" and s["tab"] == "machine" and s["focus"] == 1 and s["scroll"] == 120,
              "a new sig rebuilds, keeping the tab, the place in focus and the scroll (%s)" % {k: s[k] for k in ("sig", "tab", "focus", "scroll")})
        check(s["bars"] and s["grip"] and s["vit"] and s["her"], "widgets whose structure is unchanged stay the same objects - a section too (%s)"
              % {k: s[k] for k in ("bars", "grip", "vit", "her")})
        check(s["faceNew"] and s["waveNew"] and s["faceLabel"] and s["faceInSection"],
              "the changed ones are rebuilt, in place - inside their section too (%s)" % {k: s[k] for k in ("faceNew", "waveNew", "faceLabel", "faceInSection")})
        check(s["focusSent"] == [{"t": "hdev_focus", "pos": [2, 60, 0], "slot": 1, "tab": "machine"}],
              "... and tells the server the view it kept (%s)" % s["focusSent"])

    # 2. kept across refreshes
    a = section("armed", "err2")
    if a:
        check(a["armed1"] == {"sent": 0, "cls": True, "text": "Let her go?"}, "an arm key asks first and sends nothing (%s)" % a["armed1"])
        check(a["armed2"] == {"cls": True, "text": "Let her go?"}, "... and stays armed through refreshes, and through a new sig that keeps it (%s)" % a["armed2"])
        check(a["fired"] == [["free", 0, None, "tap", True]], "... the second press acts, on the place in focus, with a rid (%s)" % a["fired"])
        check(a["lapsed"] == {"cls": False, "text": "Let her go"}, "... and a first press is forgotten after 3 s (%s)" % a["lapsed"])
    d = res.get("dragEcho")
    if d:
        check(d["dragged"] == 0.6 and d["afterEcho"] == 0.6, "a dial being dragged is never moved by an echo (%s -> %s)" % (d["dragged"], d["afterEcho"]))
        check(d["ghosts"]["head"] == "" and d["ghosts"]["toll"] == "" and "35 ml/h" in d["ghosts"]["note"] and "load light" in d["ghosts"]["note"],
              "while dragged it previews: the header gauge's and the load's ghost needles, the draw and the load from panel_math (%s)" % d["ghosts"])
        check(d["sentBefore"] == 0 and d["sentDial"] == [["dial", None, ["gov", 0.6], "tap"]],
              "... and sends once, on release: [p, value], the device's dial with slot null (%s)" % d["sentDial"])
    # 3. one-way dials
    dl = section("dials", "err3")
    if dl:
        check(dl["up"] == {"shown": 0.8, "bump": True, "tip": True} and dl["upSent"] == 0,
              "dragged the unsafe way it does not move: the slider bumps and the tip says so, nothing sent (%s)" % dl["up"])
        check((dl["kUp"], dl["kRight"], dl["kDown"], dl["kLeft"], dl["kPgDn"], dl["kPgUp"], dl["kHome"]) == (1.0, 1.0, 0.95, 0.9, 0.65, 0.65, 0.3),
              "keys: Up/Right do nothing on a down dial, Down/Left one step, PageDown five, PageUp nothing, Home its floor (%s)"
              % [dl[k] for k in ("kUp", "kRight", "kDown", "kLeft", "kPgDn", "kPgUp", "kHome")])
        check(dl["keySentBefore"] == 0 and dl["keySent"] == [["dial", None, ["gov", 0.3]]], "... previewed until Enter, then sent once (%s)" % dl["keySent"])
        check(dl["waitingInert"] == {"sent": 1, "shown": 0.3},
              "until its answer the dial is inert and keeps the value it sent: a drag or key sends nothing more (%s)" % dl["waitingInert"])
        check(dl["shrunk"] == {"shown": 0.6, "top": "57.1%"}, "a live update that shrinks the sweep moves the knob to the new value (%s)" % dl["shrunk"])
        check(dl["worst"] == 0 and dl["randomOk"] and dl["randomSent"] > 5,
              "200 random drags and keys never leave the safe sweep, and every message stays in it (%d sent)" % dl["randomSent"])
        check(dl["gripSent"] == [["dial", 2, "grip"]], "a place's dial goes with the place in focus (%s)" % dl["gripSent"])
        check(dl["disabledSent"] == 0 and dl["disabledWhy"], "a dial at its limit sends nothing and says why")
        check(dl["aria"] == ["slider", "0.3", "1", "1.0 x, turns only down"], "a dial is a slider to assistive tech, its value and way in words (%s)" % dl["aria"])

    # 4. holds
    h = section("holds", "err4")
    if h:
        check(h["down"] == [["override", 0, None, "down"]], "a hold key sends down on press (%s)" % h["down"])
        check(abs(h["prog1"] - 0.33) < 0.03 and h["ringClass"] == "hv-hold", "the ring fills on this browser's clock (%.2f after 1 s of 3)" % h["prog1"])
        check(h["kept"] and h["progAfter"] > h["prog1"] + 0.1, "a hold survives a refresh that still offers it, and keeps filling (%.2f -> %.2f)" % (h["prog1"], h["progAfter"]))
        check(h["ups"] == 1 and h["shortText"] == "You let go too soon.", "an early release sends up, and the server's answer is shown (%s)" % h["shortText"])
        check(h["prog2"] == 1 and h["fullUps"] == 1, "a full hold fills its ring and sends up once (%s, %s)" % (h["prog2"], h["fullUps"]))
        check(h["esc"] == ["down", "cancel"] and not h["escHold"], "Escape cancels a hold first (%s)" % h["esc"])
        check(h["gone"] == {"hold": False, "text": "The panel changed under your hand.", "sentAfter": ["down"]},
              "a refresh that no longer offers it ends it, says so and sends nothing more (%s)" % h["gone"])
        check(h["spaceSent"] == ["down", "up"], "Space held down: down on the first keydown (repeats ignored), up on keyup (%s)" % h["spaceSent"])

    # 5. sequences and locks
    q = section("seq", "err5")
    if q:
        check(q["lockedSent"] == 0 and q["readySent"] == [["clamp", 0, "tap"]], "only a ready step responds (%s)" % q["readySent"])
        check(q["states1"] == ["done", "run", "locked", "locked"] and q["runKey"], "steps show their states; a running step has no key to press (%s)" % q["states1"])
        check(q["holdStep"] == [["withdraw", "down", 0]] and q["label"] == "Hold 1 s", "a step whose verb holds is held (%s, %s)" % (q["holdStep"], q["label"]))
    lk = res.get("locks")
    if lk:
        check(lk["turnedSent"] == 0 and lk["match"] == [["pick", None, [2, 1, 2]]], "a match lock's rings turn without a message; Submit sends the three (%s)" % lk["match"])
        check(lk["submitWaiting"] == 1, "a second Submit before the answer sends nothing (%s sent)" % lk["submitWaiting"])
        check(lk["matchKeys"] == [[3, 1, 2]], "... arrows choose and turn a ring, Enter submits (%s)" % lk["matchKeys"])
        check(lk["clueDrawn"], "the clue (the composite cut into the device) is drawn in the panel")
        check(lk["wrong"]["shake"] and "2 tries" in lk["wrong"]["status"] and lk["wrong"]["result"] == "The rings slip back." and not lk["shakeAfter"],
              "a wrong answer shakes it (0.3 s), counts a try and shows the lock's own line (%s)" % lk["wrong"])
        check(lk["orderIncomplete"] == {"sent": 0, "hint": "Press every one first."} and lk["order"] == [[1, 2, 0]],
              "an order lock sends the order pressed (keys 1-3), only when complete (%s)" % lk["order"])
        three = lk["three"]
        check(three[0] == ["catch", None, None] and three[1][0] == "drum" and three[1][2][0] == [True, True, True, False, True, False]
              and three[2][0] == "set" and three[2][1] == 0 and all(0 <= x <= 1 for x in three[2][2]),
              "timing sends the press alone, pins the grid as toggled, align its two rings (on the place in focus) (%s)" % three)
        check(lk["outSent"] == 0 and lk["outStatus"].startswith("It will not turn again yet") and lk["openStatus"] == "Open",
              "a lock locked out or open takes no answer and says so (%s / %s)" % (lk["outStatus"], lk["openStatus"]))
        check(len(set(lk["orderGlyphs"])) == 3, "an order lock's toggles are marked with three different glyphs (%s)" % lk["orderGlyphs"])
    tg = res.get("toggle")
    if tg:
        check(tg["latchSent"] == [["latch", None, None, "tap"]], "a latch sends its verb once (%s)" % tg["latchSent"])
        check(tg["latched"] == {"sent": 0, "on": True, "aria": "true", "why": True}, "... and once set stays down, dim, with the hive's why (%s)" % tg["latched"])

    # 6. find, presets, cosmetics
    f = section("find", "err6")
    if f:
        check(f["tooShort"]["sent"] == 0 and f["tooShort"]["status"] == "Type at least two letters.", "a one-letter name is not sent (%s)" % f["tooShort"])
        check(f["f1"] == [["Ros", "name", 0, True]], "Enter sends hdev_find {q, by, page, rid} (%s)" % f["f1"])
        check(f["rows"] == ["b1", "b2"] and f["literal"], "hdev_found's rows are drawn [data-row], their text literal")
        check(f["rowWords"] == [["ok", "ok"], ["warn", "warn"]], "a row says its vial's tone in a word as well as the dot's colour (%s)" % f["rowWords"])
        check(f["marks"] == [["map_marker", 4.5, 3.5], ["hdev_act", "dim", None, "b1"]],
              "Mark sends the map's own map_marker with the row's place; a row verb sends its act with the band (%s)" % f["marks"])
        check(not f["harm"], "a row verb the widget does not declare is not drawn")
        check(f["burst"] == 3 and f["later"] == 4 and f["lastQ"] == "Ro6", "at most four finds a second; the last query asked once it may be (%s, %s, %s)"
              % (f["burst"], f["later"], f["lastQ"]))
        check(f["kin"] == ["kin"], "the switch asks by kin (%s)" % f["kin"])
    p = res.get("presets")
    if p:
        check(p["names"] == ["Hive", "Garnet", "Smoked"] and p["names2"] == ["Hive", "Garnet", "Smoked", "Mine"],
              "presets listed from the spec and from hdev_presets of the kind (another kind's ignored) (%s)" % p["names2"])
        check(p["pre"] == [["load", "Garnet", None], ["save", "Mine", None], ["delete", "Mine", "orrery"], ["reset", "", None]],
              "load, save, delete (with the kind) and reset go as hdev_preset (%s)" % p["pre"])
        check(p["refusedText"] == "That name belongs to a built-in preset." and p["delOk"] and p["delBuiltin"],
              "a built-in name is refused here; a built-in preset cannot be deleted (%s)" % p["refusedText"])
        msgs = p["cfgMsgs"]
        check(len(msgs) == 4 and msgs[0] == [0.55, False] and msgs[-1] == [0.25, True] and all(not m[1] for m in msgs[:-1]),
              "a dragged look: sent at once, then at most every 160 ms, and a final one on release (%s)" % msgs)
        check(abs(float(p["draggedVal"]) - 0.3) < 1e-6 and p["ringAfter"] == "#ff0000", "an echo never moves the look being dragged; the rest follow it (%s)" % p["ringAfter"])
        check(p["sw"] == [{"ring": "#ffb347"}] and p["previews"] >= 6, "a swatch sets its colour at once; every change is previewed on the device (%s)" % p["sw"])

    # 7. keys, the DOM contract, the reading order
    k = section("keys", "err7")
    if k:
        check(k["tabs1"] == "hive" and k["beforeDebounce"] == 0 and k["focusMsgs"] == [[0, "hive"]],
              "] ] switch tabs; one hdev_focus, 100 ms after the last change - none 60 ms after it (%s, %s)" % (k["beforeDebounce"], k["focusMsgs"]))
        check(k["focus3"][0] == 2 and k["focus3"][1] == {"t": "hdev_focus", "pos": [2, 60, 0], "slot": 2, "tab": "machine"} and k["focus9"] == 2,
              "[ goes back; a digit focuses its place (one that does not exist is ignored) (%s)" % k["focus3"])
        check(k["winTab"] == "hive", "a key pressed with nothing focused reaches the panel while it is the top window")
        c = k["contract"]
        check(c["root"] and c["widgets"] and c["on"] == ["held"] and c["result"] == "polite" and c["hold"] and c["tablist"] and c["tabpanels"] == 5,
              "the DOM contract: [data-w] roots, [data-tab].on, .hv-result aria-live, .hv-hold[data-prog], tablist and panels (%s)" % c)
        check(c["slotKeys"] == ["2"] and c["steps"][0] == "tamp.0=ready", "a place's keys carry [data-slot]; steps [data-step] with data-state (%s)" % c["steps"][:2])
        check(set(c["cos"]) >= {"glow", "mode", "sw", "on", "beat", "lk_hue"} and c["sliders"] == 3 and c["meters"] >= 1,
              "the looks' inputs carry [data-k]; dials are sliders and gauges meters (%s)" % c)
        check(k["order"], "the tab order follows the reading order: header, tabs, body, foot")
        check(k["slash"] == ["find", True], "/ opens the census tab and focuses its query (%s)" % k["slash"])

    # 8. robustness
    r = section("robust", "err8")
    if r:
        check(not r["errs"], "malformed specs, junk values for every widget, junk messages: nothing throws (%s)" % r["errs"][:3])
        j = r["junk"]
        check(j["bad"] >= 4 and j["gaugeDash"] == "\u2013", "a malformed or unknown widget is a dash, a junk gauge value a dash (%s)" % j)
        check(not j["harmDrawn"] and not j["weirdDrawn"], "a control of a class that is not one of the six is not drawn")
        check(j["literal"] and r["html"] == 0, "markup in a label stays literal text; innerHTML is never used")
        check(r["unknownText"] == "Something odd happens.", "an unknown result code shows its text")
        check(r["pend"] and not r["pendAfter"] and r["noAnswer"] == "No answer.", "an act greys its control until the answer, 2 s at most, then says so")

    # 9. the light rule
    li = section("light", "err9")
    if li:
        check(li["worst"] <= 0.25 and li["watched"] >= 20,
              "the light rule: 300 frames of a running step, a timing lock, an order lock's clue, waves, a faltering lamp and gauges re-lit - "
              "no brightness moves more than 0.25 a frame (worst %.3f, %s; %d elements watched)" % (li["worst"], li["worstWhat"], li["watched"]))

    # 10. cost
    co = section("cost", "err10")
    if co:
        check(max(co["builds"].values()) <= 60 * co["slow"], "the largest specs build in <= 60 ms of the processor on a quiet machine, this one %.2f times "
              "as slow (medians %s ms)" % (co["slow"], co["builds"]))
        check(co["liveMedian"] <= 2 * co["slow"], "a live message (%d values) applies in <= 2 ms (median %.3f ms, 90th %.3f)" % (co["liveKeys"], co["liveMedian"], co["live90"]))

    # 11. the legacy path, free_panel, the glyph script; game.js's routing
    lg = section("legacy", "err11")
    if lg:
        check(lg["legacy"] == {"v2": False, "desc": True, "free": True}, "a v1 spec renders today's layout (%s)" % lg["legacy"])
        sw = lg["swapped"]
        check(sw["opened"] == 1 and sw["isV2"] and sw["superseded"] and sw["closeSent"] == 0 and sw["win"],
              "a v2 spec at an open v1 panel hands the window to the v2 renderer, telling the server nothing closed (%s)" % sw)
        fp = lg["free"]
        check(fp["wired"] and not fp["notWired"] and fp["calls"] == ["talk", "Pfree"]
              and fp["opens"] == [{"t": "hdev_open", "pos": [3, 60, -4], "focus": 1, "tab": "held"}, {"t": "hdev_open", "pos": [7, 61, 2], "focus": 0, "tab": "held"}],
              "free_panel: her menu's free opens her device's panel on her place, Held tab (from her snapshot, or as the menu names it); other entries unchanged (%s)" % fp)
        check(lg["glyphs"]["same"] and lg["glyphs"]["glyphDiff"] == 0, "anchors.js's GLYPHS is panel_math.js's, for all 224 tokens")
    with open(os.path.join(ROOT, "web", "js", "game.js"), encoding="utf-8") as fh:
        gjs = fh.read()
    lines = ["on('hdev_live', (m) => this._hdevPanel('onLive', m));", "on('hdev_result', (m) => this._hdevPanel('onResult', m));",
             "on('hdev_found', (m) => this._hdevPanel('onFound', m));", "on('hdev_presets', (m) => this._hdevPanel('onPresets', m));",
             "freePanel(this, w, m);"]
    check(all(x in gjs for x in lines), "game.js routes hdev_live, hdev_result, hdev_found and hdev_presets to the open panel, and wires free_panel")
    # 12. the light rule through the stylesheet (verifier finding 1)
    sl = section("sheetLight", "err12")
    if sl:
        for mode in ("normal", "reduced"):
            m = sl[mode]
            check(m["rules"] > 150 and not m["unparsed"], "the panel's stylesheet read rule by rule (%s: %d rules, unread %s)" % (mode, m["rules"], m["unparsed"]))
            check(m["lab"]["worst"] <= 0.25 and m["lab"]["n"] > 150,
                  "the light rule as the stylesheet draws it (%s motion): a lock opening and seizing, keys enabled and disabled, a latch set, "
                  "cells, stations and drum pins going empty and back twice a second, pins and toggles pressed, a vital going critical - no "
                  "element or box steps more than 0.25 a frame (worst %.3f, %s; %d watched)" % (mode, m["lab"]["worst"], m["lab"]["what"], m["lab"]["n"]))
            check(m["ward"]["worst"] <= 0.25, "... and the ward's places dimmed by the filter as it is typed (%s motion: worst %.3f, %s)" % (mode, m["ward"]["worst"], m["ward"]["what"]))

    # 13. pulses at most 2 Hz and +-22 % (verifier finding 2)
    pu = section("pulses", "err13")
    if pu:
        for k, s in pu["pulses"].items():
            check(s["swing"] <= 0.225 and s["hz"] <= 2.0 and s["swing"] > 0.05,
                  "a pulse swells at most +-22 %% and at most twice a second: %s (swing %.3f, %.2f Hz, %.2f-%.2f)" % (k, s["swing"], s["hz"], s["lo"], s["hi"]))
        check(pu["beatHz"] == 2 and pu["bpmText"] == "150 bpm",
              "a racing heart (150 bpm) is drawn at 2 beats a second at most - the number says the rest (%s Hz drawn; %s)" % (pu["beatHz"], pu["bpmText"]))
        check(pu["waveHz"] == 2 and pu["wavePeaks"] <= 7 and pu["waveRate"] == "210 /min",
              "a wave asked for 3.5 Hz is drawn at 2 cycles a second at most (%s Hz, %d peaks across 3 s; %s)" % (pu["waveHz"], pu["wavePeaks"], pu["waveRate"]))

    # 14. less motion (verifier finding 3)
    ca = section("calm", "err14")
    if ca:
        check(ca["a"] and ca["still"] and ca["sweep"] == "none", "asked for less motion, the vitals monitor draws her trace still, with no sweep (%s)" % {k: ca[k] for k in ("a", "still", "sweep")})
        check(ca["needle"] == ca["want"], "... a gauge's needle is set at once, not glided (%s)" % ca["needle"])
        check(ca["resumed"] and ca["listenersOpen"] == 1 and ca["listenersClosed"] == 0,
              "... the setting is followed while the panel is open (the trace sweeps again), and let go of on close (%s)" % {k: ca[k] for k in ("resumed", "listenersOpen", "listenersClosed")})
        check(ca["waveStill"] and ca["beadsStill"] and ca["beadsHidden"], "... waves are drawn still, the flow's beads stop and stay out (%s)" % {k: ca[k] for k in ("waveStill", "beadsStill", "beadsHidden")})
        check(ca["run"] == 0 and ca["lamp"] == 0 and abs(ca["lampAt"] - 0.6) < 1e-6, "... a running step and a faltering lamp hold steady (%s)" % {k: ca[k] for k in ("run", "lamp", "lampAt")})
        check(ca["clue"] == 0 and ca["ranks"] == ["3", "1", "2"] and "marked 1" in ca["stillNote"],
              "... the order lock's clue holds still and reads in numerals instead (%s, %s)" % (ca["ranks"], ca["stillNote"]))
        check(ca["ring"] == 0 and ca["nowTexts"] == ["Not yet: wait for it...", "Now - catch it."],
              "... the timing ring holds still and says when to catch it instead (%s)" % ca["nowTexts"])

    # 15. a control waits for its answer; arms; the dial's echo (verifier findings 4, 7, 8)
    wt = section("waits", "err15")
    if wt:
        check(wt["take3"] == 1 and wt["pendingCls"] and wt["takeAfter"] == 2,
              "three presses of Take before the answer send one act; after the answer the next press acts (%s)" % {k: wt[k] for k in ("take3", "pendingCls", "takeAfter")})
        check(wt["flask2"] == 1 and wt["flaskLater"] == 2, "a key pressed twice 150 ms apart with no answer acts once; 2 s later it is pressed again (%s, %s)" % (wt["flask2"], wt["flaskLater"]))
        check(wt["quickHold"] == ["down", "up"], "a hold let go before the server's 'holding' still sends its up (%s)" % wt["quickHold"])
        check(wt["armedA"] and wt["armedOff"] == {"cls": False, "text": "Let her go"} and wt["afterOne"] == 0 and wt["afterTwo"] == ["free"],
              "an armed key the server takes away is disarmed; offered again, it asks again before it acts (%s)" % {k: wt[k] for k in ("armedOff", "afterOne", "afterTwo")})
        check(wt["sentArg"] == [["gov", 0.65]] and wt["afterRelease"] == 0.65 and wt["afterOk"] == 0.65 and wt["afterLive"] == 0.65 and wt["ghostGone"] == "none",
              "a dial let go with an echo of its old setting held back keeps the value it sent until the answer, drops the stale echo when done, "
              "and its ghost needle goes when the server's setting comes (%s)" % {k: wt[k] for k in ("afterRelease", "afterOk", "afterLive", "ghostGone")})
        check(wt["afterNothing"] == 0.65, "... and any other answer puts it back on the server's setting (%s)" % wt["afterNothing"])

    # 16. routing and focus guards, keys kept to the panel (verifier finding 6)
    ro = section("routing", "err16")
    if ro:
        check(ro["other"] == {"who": True, "vit": True, "level": "0.90"},
              "values for another place than the one shown leave her own widgets (who, vitals) alone; the device's are applied (%s)" % ro["other"])
        check(ro["otherLive"] == "0.90", "another device's live values are not this panel's (%s)" % ro["otherLive"])
        check(ro["otherResult"] == {"text": "", "pending": True}, "another device's answer neither shows nor ends a wait (%s)" % ro["otherResult"])
        check(ro["seen"] == ["x"] and ro["handled"], "the keys the panel takes (] and a dial's arrows) stop there; a key it does not take goes on (%s, ] handled %s)" % (ro["seen"], ro["handled"]))
        check(ro["capBefore"] == 1 and ro["capAfter"] == 0, "its window key listener goes with it (%s -> %s)" % (ro["capBefore"], ro["capAfter"]))

    # 17. controls.md's forms, a11y, sprites, ids (verifier findings 5, 9, 10, 11)
    fo = section("forms", "err17")
    if fo:
        check(fo["rows"] == [False, True], "a tray row in CONTROLS 2.4's form (no en) can be taken; one that says en false cannot (%s)" % fo["rows"])
        check(fo["pic"] == "url(data:image/png;base64,", "the tray's rows have their item's sprite as soon as the panel opens (%s)" % fo["pic"])
        check(fo["knuckles1"] == 2 and fo["knuckles2"] == 1 and fo["madeAgain"] == 0 and fo["markTitle"] == "the hive 0.80",
              "a gauge draws its live marks {v, m}, moved in place (%s)" % {k: fo[k] for k in ("knuckles1", "knuckles2", "madeOnce", "madeAgain", "markTitle")})
        check(len(fo["meterRoles"]) >= 3 and all(r == "meter:true" for r in fo["meterRoles"]), "meters are meters to assistive tech, with their value (%s)" % fo["meterRoles"])
        check(fo["sparkTip"] == "Spin: 0.60" and fo["sparkAttr"] is None, "the spark's value under the pointer is an SVG <title> tooltip (%s)" % fo["sparkTip"])
        check(fo["tokTitle"] == "A capsule (warn)", "a map token says its label on hover (SVG <title>) (%s)" % fo["tokTitle"])
        check(fo["mapXZ"] == 2, "a map whose nodes carry the plan's x and z (no y) is drawn all the same (%s nodes)" % fo["mapXZ"])
        check(fo["places"] == [["", True], ["bad", True], ["critical", True]], "a place says its tone in words as well as colour (%s)" % fo["places"])
        check(fo["cons"][0] and "hello" in (fo["cons"][1] or "") and fo["protoOk"] and not fo["newWarnings"],
              "a widget named 'constructor' is a widget like any other, and a '__proto__' key in vals only a key (%s)" % fo)

    # 18. the Lithic Cocoon since its redraw (audit A3)
    co = section("cocoon", "err18")
    if co:
        pod = re.compile(r"\b(?:inside|sealed?|pods?|husks?|encas\w*|enclos\w*|openings?|holes?|(?:round|around|over) her|clos(?:es|ed|ing)|thighs?|neck|throat)\b", re.I)
        d = co["desc"]
        check(re.search(r"\bbefore an upright back-shell of ribbed amber resin\b.*\bcold bands\b.*\bher hips, her shins and her upper arms\b", d)
              and "her face and her front free" in d and not pod.search(d), "the cocoon's panel: she stands before a back-shell, held by its bands at her "
              "hips, her shins and her upper arms, her face and her front free - no shell round her: %r" % d)
        wrong = {m: got[0] for m, got in co["words"].items() if got[0] != cocoon_words[m][:1].upper() + cocoon_words[m][1:]}
        check(len(co["words"]) == 7 and not wrong, "... and what she is doing there follows her snapshot in the server's words, in every mode of hers (%s)%s"
              % (", ".join("%s: %s" % (m, got[0]) for m, got in sorted(co["words"].items())), (" - wrong: %s" % wrong) if wrong else ""))
        check(not any(pod.search(got[0]) for got in co["words"].values()) and co["words"]["claustro"][1] == "Panicking, held too tight",
              "... none of which shuts her in anything, nor does the plain word for the mode (%r)" % co["words"]["claustro"][1])
        svg = co["icon"]
        bands = [d.count("M") for d in re.findall(r'<path d="([^"]+)" fill="none" stroke="#ffc766"', svg)]
        claws = [d.count("M") for d in re.findall(r'<path d="([^"]+)" fill="#ffc766"', svg)]
        check("url(#am)" in svg and not re.search(r"<(?:ellipse|circle)\b", svg) and bands == [2] and claws == [2],
              "its icon: the amber back-shell with its four bands, two across and a claw for each upper arm - no pod, no opening for a face (%s across, "
              "%s claws)" % (bands, claws))
        sg = co["sigil"]
        check(sg["left"] and sg["right"] and sg["spine"] and 90 < sg["lit"] < 320,
              "its plate's sigil: the spine stands free in the notch, and from either side of it the way out crosses no line of light (%s)" % sg)

    check(not res.get("warned") or all(w.startswith("hollow panel:") for w in res["warned"]), "nothing else was logged (%s)" % res.get("warned", [])[:5])

    print(("\n%d FAILED" % len(FAILS) if FAILS else "\nALL OK") + " in %.1fs" % (time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
