import json
D="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-tally/"
P="/tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-rv2/"
f=lambda k,p,e,x:{"kind":k,"problem":p,"evidence":e,"fix":x}
o={"verdict":"FAIL","findings":[
f("bug","Creative mode (F-6), findings 1 and 2 of the first verdict are not fixed at the root. The hush is written only by a beat in which the drum turns while the player is still hidden. If the hidden player tangles the drum first (a verb on the same panel) or the deck is dark, then frees a banded woman and goes back to survival, the thawed drum raises 'missing' and tells the minds where she was. The same happens without a tangle if the player leaves creative before the drum's next beat. The page promises 'not then, and not later for what was done then'.",
  "dev_tally.py work(): _quiet and _strays, the only places that set r['hush'], run only under `if turning(...)`. runs/d3-tally/verify/rv2/attack.py A1: tangle, dark and no-beat each give raised [('missing', 0.05, None, 'w0', [9.5, 40.5, 63.5])] and the minds told; only 'plain-beat' is silent. Real session, verify/rv2/world2.py seed 5: PLAIN raised []; TANGLED raised [('missing', 0.05, None, 'n1021', True)], record dim True, hush None. By reading, a band dropped in creative under a stopped drum has the same hole (_strays sets the hush in the same branch). The package's check covers only a turning drum with a beat in between.",
  "Remember the hiding apart from the count: on every beat, turning or not, and in the kind's own verbs, stamp proc['hid_t'] = now while player_hidden(H.s). In _quiet and _strays hush every unread vial whose last reading r['t'] is not later than that stamp. For a change of mode between two beats, take the stamp also where the hidden player's act passes (the release path, or a request to its owner in needs.md) or say plainly on the page that this case remains. Add checks: tangled, dark deck, and back in survival before the next beat; and the dropped band under a tangle."),
f("minor","Finding 9 is only partly fixed: the colour, reason and time now show, but the hall is still cut and the deck is lost for a woman held in a device. The sub-line starts with her town and CSS clips it, so 'each row says her hall and deck' (the page) is untrue for the rows that matter.",
  P+"g_find/panel_tally_seq.png (rows from real hdev_find answers): 'Alder Fold - The Recovery Win...' and 'Alder Fold - The Transport Rac...', no deck in either. The second is the berth row the first verdict asked to have checked. widgets.js mkFind joins town, place and ', deck N' in .hv-fsub (nowrap, ellipsis). Longer titles exist: 'The Atelier of Faces' / 'The Atelier of Hands', 'The Long Throat (third deck)'. The repairer's populated picture (out/d3-tally/fix_find/panel_tally_seq.png) shows hall and deck whole only because its women have no home town; there 'The Tally\'s Count-Room, deck 1' already fills the line.",
  "In dev_tally.find keep the line short: leave out the town unless the search was by town, and drop the leading 'The' of the hall; or put hall and deck in the note and the time in the sub-line. Look at a berth row and the longest hall title in the picture."),
f("minor","Finding 7 (junk in a save) is healed for the shapes the first probe tried, but a census row whose `stray` is a list still makes every beat raise while a lone band lies in the hive, and a row whose `kind` is a list makes the finder raise until she is read again.",
  "attack.py A11: {'nid': .., 'stray': ['a']} with a band on the floor: TypeError unhashable type 'list' in _strays, on the first beat and on later ones; {'why': 'hungry', 'col': 1, 'kind': ['x'], 'dev': [1]}: TypeError in find (through panel.census_rows, D.get(did)).",
  "Let _row_ok, or a small clean step in census(), also drop `stray`, `dev`, `kind`, `hall` that are neither None nor a string. Add both rows to the junk check."),
],
"checked_ok":[
 "Findings 3 and 4: Keepers are sent after a carried band and one beside the carrier ends the trick, the band stays in the pack; a dead woman's vial is hung blank in every state tried (held, loose, gone from the index), with a lone band lying there",
 "Findings 1 and 2 in their plain form: silent then and later, also after a JSON round trip; a true loss after she was heard again is told",
 "Finding 5: hollow_missing reached; dim and silence need the runner's find page: recorded in needs.md 12 with a patch, as the first verdict allowed. With the patch and fp/wp23's files the runner passes on seeds 1, 2, 3",
 "Findings 6 and 10: recorded in needs.md 9 and 10; the state is said in words in every finder row",
 "Finding 8: collar with raked lobes, held by ribs and talons; no smooth dome, no phallic form from the front, from another side or close up",
 "Findings 11 and 12: no tooth at pw 0 and 0.04; a broken drum's lights sink in the browser too (workaround marked, needs.md 8)",
 "Findings 13, 14, 15: the anchor cube is gone under the root, thorns and uneven vials in place of the cups, the spine stands in its foot; read by day and night, crown, foot and drum close up, ember and frost",
 "Findings 16, 17, 18: coloured lectern columns, a bracelet for each spare band, bars in percent and 'Heard, of those held'",
 "The package's checks bite: ten mutants (both hushes, the dead-record drop, the carried band, fooled, the note, st.bd, the power gate, the broken lights, the columns) each turned the runner red",
 "Merges with factory-next c838d9c without conflict; budgets 9 draws and 13558 triangles near, 4 and 2650 far; light step 0.200",
 "Every branch commit signed, attribution present, owncheck CLEAN (6 files); pose_tally.js removed because the registry suite refuses one for a fixture",
 "Content boundaries: strings, page and pictures read; nothing found"],
"tests":[{"name":n,"result":r} for n,r in [
 ("test_hollow_kind --kind tally, merged with factory-next c838d9c","FAIL: 3 (U6 dim, U6 silence, U-C service), all outside the package: no find page in the runner, chores.py not merged"),
 ("the same with runner_find.patch.py and fp/wp23's files, seeds 1, 2, 3","pass"),
 ("test_hollow_castes2 --kind tally --unit (fp/wp23 files)","pass"),
 ("registry, words, lines, panel --unit, chores, minds2, captive_mind --no-world, devices, factory_client, standins, people --no-browser (merged tree)","pass"),
 ("test_hollow_creative, test_hollow_saves (heavy)","pass"),
 ("test_hollow_shaders --kinds tally (browser)","pass"),
 ("test_hollow_economy","FAIL: only its 3 s limit (4.49 s); factory-next 3.48 s"),
 ("test_hollow_safety --unit","FAIL: 2, the same two on factory-next"),
 ("test_hollow_controls_fuzz --kinds tally","FAIL: 3, the same three on factory-next with berth; S4 therefore did not run for tally"),
 ("test_hollow_ground","FAIL: 3, the same three on factory-next"),
 ("test_hollow_cantor2 (timed)","branch: 3, timing only. Merged tree: 5, of which A6 and 'finding 4' also fail on factory-next c838d9c, the rest timing"),
 ("first verifier's probe.py P1-P8","pass"),
 ("verify/rv2/attack.py","FAIL: A1 (three of four cases), A11 (two census rows)"),
 ("verify/rv2/world2.py seed 5 (heavy, real session)","FAIL: alarm raised after a creative tangle and free; the plain case is silent; no error logged"),
 ("hollow_devices_gallery --sheets all, plus private renders of crown, foot, drum, tangle, broken, ember, frost, populated finder","rc 0; pictures read"),
 ("devkit client gate run.py --kind tally (its newest version)","FAIL: 1, a new rule: with st.on false the drum still turns and shines. Not a finding: no verb or path sets st.on false on a tally except the break, which is handled"),
]],
"notes":"14 of the 18 findings are fixed or correctly handed to other owners; 1 and 2 share one remaining hole, 9 and 7 are partly open. Not run: test_hollow_kind --world (does not exist yet), floor2, the machine inside a real count-room. factory-next moved to 46b0af4b while I worked; that merge was not tested. attack.py A11 also shows eco {'freeze': 'z'} (a string) raising in _tangled; the ledger belongs to the economy, so it is only noted. One band in the pack with a Keeper beside the carrier is 'found' once for each lost woman (three lost: +0.3 in three beats); this follows from 'once per vial' and is a matter of taste. live=True stays ahead of definition-of-done line 2 until the runner's patch and fp/wp23 land."}
json.dump(o,open(D+"reverdict.json","w"),indent=1,ensure_ascii=False)
L=["# Re-verdict (round 2): d3-tally at 73a508e5: "+o["verdict"],""]
for i,x in enumerate(o["findings"],1): L+=["## %d. (%s) %s"%(i,x["kind"],x["problem"]),"","Evidence: "+x["evidence"],"","Fix: "+x["fix"],""]
L+=["## Checked and right",""]+["- "+x for x in o["checked_ok"]]+["","## Tests",""]+["- %s: %s"%(t["name"],t["result"]) for t in o["tests"]]+["","## Notes","",o["notes"],""]
open(D+"reverdict.md","w").write("\n".join(L))
