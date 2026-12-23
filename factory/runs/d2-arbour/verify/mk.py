import json
B="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-arbour/"
f=[]
def a(k,p,e,x): f.append(dict(kind=k,problem=p,evidence=e,fix=x))
a("bug","A break mended while she is out of the world comes back broken. bg() drops a finished break from med.inj, and only the arbour's own catch_up writes frac=False. Once she leaves the board out of the world (its own normal exit, _ask_out 'replaced', or a release), nothing remembers the mend; a dressing done out of the world is lost the same way.",
"verify/probe1.py P1: patient with l_shin broken and r_forearm bleeding, out of the world, 20 gh: record l_shin [False,..,0.8]; put_record into a rest niche, back in the world: frac True, forearm dressed False, med.inj None. P1b: release_record after the mend: frac True. Same with fp/wp28 merged. dev_arbour.py bg(): keep_inj(med, {... if v[0]}). wp28/interface.md section 5 says the framework ends a break when med.inj reaches 0.8, so the key must reach 0.8 and stay for it to see.",
"Keep the finished part in med.inj at KNIT_OK until a loaded body has taken it (frac False), then drop it; have _read finish a part whose med.inj is >= 0.8. Until wp28 section 5 lands, put in needs.md that whoever loads her must apply it, or do not ask her out before the result can be kept. Carry the dressings too. Add a check: far mend, moved far, back in the world, whole.")
a("boundary","The arbour treats wounds of the trunk, head and neck. The plan's binding override is 'only the patient's limb parts', economy_minds says 'limbs only (never the chest or hips)', and its own page says 'Injuries of the trunk are never touched'. _read filters LIMB only for breaks; bleeding and infection are taken from every part body_parts yields. (chest, pelvis and buttocks stay refused by the framework filter.)",
"verify/probe3.py TR: a wound on head, neck, abdomen or back is dressed within 8 s ('dress' event, one clot-silk spent, infection falling), while the panel says limb 'none'.",
"In _read (and so advance, _write, _hurt, vals' wounds) take only names in LIMB. Let a woman with only trunk wounds rest or go to a cradle. Add a check for abdomen and back.")
a("bug","The closed form out of the world depends on the step when a healer stands by. rate() uses study.medicine as it is at the start of the step, and the healer's teaching raises it only afterwards, so one long step knits less than many short ones. U8 allows 0.01 over 1200 s.",
"verify/probe3.py U8: four breaks, a healer, 1200 s: r_forearm 0.263 in one step, 0.4187 in 1200 steps. probe2.py S (600 s): 0.3046 / 0.3334 / 0.3417 / 0.3432 for 1/4/24/1200 steps. Without a healer the two agree. The runner's U8 passes, and the package's own check 6 has no healer.",
"Integrate the rise of study.medicine over the step in advance(), or split bg into bounded sub-steps that alternate teaching and mending. Add a healer to own check 6.")
a("bug","The Drone's chore 'carry' also takes a stolen medicine from the bank, which its needs do not name. The per-kind runner is red on it; the report names U-W as the only failure.",
"test_hollow_kind.py --kind arbour (fp/wp31r, live=True, on a merge with factory-next c838d9c7, nopreg, wp28), seeds 11, 7741, 90210, 31: 'FAIL U-C carry: 1 of medicine went, which its needs do not name'. dev_arbour.py stock_silk: ECO.draw(hive, 'medicine', 1.0).",
"Give splints a chore of their own with needs {'medicine': 1} and a when on dev.tray.medicine, and take the draw out of stock_silk.")
a("minor","'Guide the set' always answers as if the player had matched the rings, even for the worst answer.",
"probe2.py G: clue [0.54, 0.36]; [0,0], [1,1] and [0.5,0.5] all answer ok 'The light and the ring meet; the fingers move a hair, and slow.' with q 0.0. LESSONS, binding: a player must be able to trust every sentence.",
"Return panel.Done(text) from do_guide by quality (met, near, not met).")
a("minor","A captive with no healing skill at the stool teaches the hive as much medicine as a healer, while the panel shows 'Healer's skill 0'. The Cantor can place such a woman: the row's entry lets in anyone rested. Only the arbour's own _call asks for skill >= 0.35.",
"probe1.py P10: skills.medicine 0.0, one game hour in resin: study.medicine +0.0165, the full rate. teach() never reads her skills.",
"Scale or gate teach() by healing(skills), near and far; say in needs.md what the per-place entry gate must ask.")
a("minor","The page says things the code does not do: 'Status: built, live=True' (the row says False); 'With no silk the wound waits' (it is dressed at once and a debt booked); 'the worst first' (_next takes the break nearest done, then legs); 'the worst hurt captive the hive holds' (_call takes the first active captive with a broken limb); 'her care mends faster' with a healer (rate() does not depend on one).",
"docs/hollow-kinds/arbour.md against dev_arbour.py _next, _call, rate, _dressing; probe1.py P4: no silk anywhere, dressed True, debt {'clotsilk': 1.0}.",
"Correct the page, or change the code where the page is the design.")
a("minor","tests/test_hollow_chores.py is green on the base and red with this package (2 fails), and neither report nor needs.md mentions it. The arbour is the only filled kind there with a catch-all service row '_', which the suite does not expect ('33 named'), and the wand's tip lies 0.122 m over the footprint (0.05 allowed) for inspect, collect and cut. The suite's check of distance to her body stays green.",
"hrun light on fp/d2-arbour: 2 FAIL; on d6a9bea and factory-next c838d9c7: 0. Text: \"['arbour', 0, 'inspect', 'probe', 1.3, 6, 0.122]\". Other device branches use '_' rows as well.",
"Move the '_' point out to the near face so that the tip stays within 0.05 m, and write a needs.md item for the suite's 'named == 0' assumption.")
a("minor","Junk in a saved record breaks the arbour's reading of it: a non-list proc.s, a non-hashable part, a non-number lim or h, an unknown ph, a non-dict tray raise in tick, work, bg or vals. The framework caught and logged the ones in bg; I called the other hooks directly.",
"probe1.py P6: 13 distinct crashes (hook, field, error) over 1,200 damaged records (dev_arbour.py lines 109, 110, 193, 306, 405, 535, 548, 569, 580).",
"Normalise the record once in rec() and look(): types, a known ph, part in LIMB or None, finite numbers.")
ok=["All 9 commits signed; owncheck CLEAN (7 files)",
"Release: bands > fingers > free, the healer directly, override; her half-made mend goes with her in the world",
"553 random panel acts on hurt women over 40 seeds: no body field worse at once, care verbs not worse 60 s later against a twin; sedation never above 0.3",
"Junk arguments refused; pour, cast, resin, restart, rekey not offered to the player",
"hide lowers the medicine learned to 0.3x and leaves the patient's knitting alone",
"exposure matches the set's ache at q 0, 0.5 and 1.0",
"Klines read: no sexual or reproductive words, nobody undressed; lines and words suites green",
"The safety suite's refusal count traced: devices.REFUSED stops at 500 distinct keys and this kind's verbs fill it; with the limit raised in a scratch copy the check is green. An infrastructure or suite limit, not this kind's fault",
"creative suite green; castes2 --unit green (48 checks)"]
def t(n,r): return dict(name=n,result=r)
ts=[t("test_hollow_kind --kind arbour, seeds 11 7741 90210 (scratch merge, live=True)","RED: U-W hide (the check seats no hurt patient) and U-C carry (this package's); 134 ok"),
t("test_hollow_kind --world","not run: the runner on fp/wp31r has no such option (rc 2)"),
t("registry","RED 2 (filled kind with live=False; dump tool); base green"),
t("lines, words, creative","green"),
t("minds2","RED 1 ('no factory kind is live yet'); base green"),
t("captive_mind --no-world","RED 1 (pain, tend, hide, chat: the suite plays place 0 unhurt); base green"),
t("safety","RED 5: 3 on the base too, 2 with this kind (st.clue written by the panel engine; the 500-key limit)"),
t("controls_fuzz --kinds arbour, 3 seeds, live=True","RED 2 (F-8 toy kinds, S4 needs ECO._fail); nothing against the arbour. S4 I-CARE did not complete. On the branch as committed (live=False) it judges 0 prefixes and 0 verbs"),
t("chores","RED 2; base green"),
t("panel","RED 1, a timing limit on toy kinds in the light lane; the base fails the same limit (orrery/held 0.317 ms against 0.3); not rerun as timed"),
t("economy, cantor2","RED on time limits only, as on the base; not rerun as timed"),
t("castes2 --kind arbour --unit (fp/wp23 files in the scratch merge)","green"),
t("floor2, balance","not run: not on fp/wp28, fp/wp29 or factory-next"),
t("own probes","runs/d2-arbour/verify/probe1.py to probe4.py")]
v=dict(verdict="FAIL",findings=f,checked_ok=ok,tests=ts,notes="live=False is right for now. Gates that need the runner, nopreg or live=True ran in a scratch merge (fp/d2-arbour + factory-next c838d9c7 + fp/wp31r + fp/nopreg + fp/wp28), since removed; nothing was committed to fp/d2-arbour. The floor gate, the world run and I-CARE stay open for the wave's closer. I did not judge pictures or the client beyond the chores suite.")
json.dump(v,open(B+"verdict_server.json","w"),indent=1)
o=["# WP-D2.5 arbour, server and mind: FAIL",""]
for i,x in enumerate(f,1): o+=["## %d. [%s] %s"%(i,x["kind"],x["problem"]),"","Evidence: "+x["evidence"],"","Fix: "+x["fix"],""]
o+=["## Held up",""]+["- "+x for x in ok]+["","## Tests",""]+["- **%s**: %s"%(x["name"],x["result"]) for x in ts]+["","## Notes","",v["notes"]]
open(B+"verdict_server.md","w").write("\n".join(o)+"\n"); print(json.dumps(v))
