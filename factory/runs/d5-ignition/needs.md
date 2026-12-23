# WP-D5.5 ignition: what I need from other packages' files (first builder, main machine, Dec 23)

All five come from READING the code at factory-next f43b66c. None was reproduced by running anything: confirm each before anyone changes code for it.

## For everyone
- A kind whose row `makes` a LINE must not put it in work(): economy.made_over already does at the settle. Give your own formula through the hook `eco_units`; it replaces workers(), so repeat the `running(dev)`
  and `failing` tests yourself.
- tools/hollow_devices_gallery.mjs never puts `g` on its tiles (tileOf, ~345-352): kinds whose seats come from tile.g.sc (N-5b) are pictured only on their default seats. See 3.
- A care verb that raises a published st key is put back by Devices._act_kept unless the row's `harsh` calls that key "down".

## Lines
1. **The launch does not ask the spire** - sentient/hollow/cantor.py `_launch_plan` (~2292-2326), WP-22. At dusk, with charge >= 0.6, it calls H.ships.launch and then ECO.draw_line(hive, "charge", 0.6). Audit E3 / the plan:
   no discharge while anyone on the pedestals is over 130 bpm, one in 90 s. The kind can only see the charge fall afterwards. ECO.black_start (economy.py) has no such gate either.
   Proposed: before drawing, ask every running `ignition` device for an optional `may_arc(H, hive, dev, now)`; if one says no, try again at the next beat. Work-round: the kind sees the fall and holds back the VISIBLE arc
   (light, crack, flinch, log) until hearts are calm and 90 s have passed; the ship may then be gone before the bolt is seen.
2. **"Not shed while a launch is planned within 6 gh"** (economy_minds row) - economy.py `eff_shed` knows only the doctrine's +1. Proposed: +1 (or never) for `ignition` while eco.missions_v2.launch_plan["t"] is within
   6 gh. Work-round: none in the kind; the gallery may go dark just before a planned launch.
3. **The gallery cannot show a kind's real layouts** - tools/hollow_devices_gallery.mjs tileOf, WP-27. Proposed: spread `demo.g` into the tile, and for `demo.variants: [{name, g, f}]` one extra occupied cell each.
   For ignition: inner and outer seats, ax, var, sp 13 (numbers in notes.md). The spire's 13 m and the outer gallery are otherwise never looked at.
4. **One service table for two layouts** - web/js/hollow/index.js `serviceTarget`: rows turn round the anchor cell and cannot vary with g.var; units work at dev["stand"], ~5 m from the inner spire, so column points are only
   watched. Proposed: let `service` be a function of dev, or let the unit walk to within reach of the point (WP-23). Work-round: a console limb toward the inner stand.
5. **One arc, two galleries, one flinch** - index.js `kickAt` matches hold.at with the fx's pos, so with an inner and an outer gallery on one spire one `hollow_arc` moves only one gallery's women, and two fx play the crack
   twice. Proposed: an optional `also: [[x,y,z], ...]` on the fx for further anchors.
