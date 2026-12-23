p = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/06_look.md"
s = open(p, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)
rep("(3) build the machine round the ROOM table (2.5), her feet and her skirt included; (4) one small picture (5.1), look, change, again; (5) all sheets once, `review.md` read box by box; (6) section 7.",
    "(3) build the machine round the ROOM table (2.5) and run `check_fit.py` on it (is any part inside her body, through her skirt; do hands and soles rest on something); (4) one small picture (5.1), look, change, again; (5) all sheets once, `review.md` read box by box; (6) section 7.")
rep("""export const PLATE = Object.freeze({ x: 0.25, y: 0.34, z: -0.27, rise: 0.06 });          // HER SEAT'S frame, m. The model draws its plates from these numbers
""", """export const PLATE = Object.freeze({ x: 0.27, y: 0.34, z: -0.3, rise: 0.06 });           // the plates' TOP, HER SEAT'S frame, m. The model draws them from these numbers
""")
rep("""    const y = PLATE.y + PLATE.rise * c01(h.pu);                                          // 3 the hands last, on a moving part: hx gives pu (0..1), missing = 0
""", """    const y = PLATE.y + PLATE.rise * c01(h.pu) + (C.B.armD * 0.5 + PALM) * C.S;          // 3 the hands last, on a moving part: hx gives pu (0..1), missing = 0.
                                                                                         //   A palm lies .13-.17 m UNDER the grip (PALM = .7 px + half the hand's thickness)
""")
rep("Proven: 834,960 swept targets inside the envelope; hand to plate 1-2 mm at 1.50, 1.67 and 1.92 m; live woman and crowd figure 0.0 mm apart; no bytes of its own per call; `test_hollow_people.py --no-browser` with it registered: 0 failures. Picture: `DK/sheets/people_demo/hollow_holds.png`, last two rows.",
    "Proven: 834,960 swept targets inside the envelope; palm within 16 mm of the plate's surface at six heights and two builds; live woman and crowd figure 0.0 mm apart; no bytes of its own per call; `test_hollow_people.py --no-browser` with it registered: 0 failures. Picture (hands 13 cm lower, before the palm's thickness was counted): `DK/sheets/people_demo/hollow_holds.png`, last two rows.")
rep("| forearms on a plate at x .25, z -.27 | ±.46 / .52 / .60 | | -.40 / -.43 / -.47 .. +.10 |",
    "| forearms, palms on a plate at (.27, .34, -.30) | ±.47 / .53 / .60 | .26 / .28 / .30 .. .75 / .80 / .84 | -.45 / -.47 / -.50 .. +.03 / .09 / .14 |")
rep("| shins and feet | as the thighs | down to **-.22 / -.25 / -.29** | -.40 .. |",
    "| shins and feet | as the thighs | down to **-.22 / -.25 / -.29** | -.40 / -.45 / -.52 .. **-.17 / -.19 / -.22** (the calves' back) |")
rep("""* **Her feet hang .20-.35 m over the floor on any seat of .42-.62 m.** `seatGeo` draws no foot rest (only `bench` has a stretcher, `biomech.js:946`): give her a ribbed foot rail or step .22-.29 m under the seat's surface, z -.30...-.45, or a low seat with `seatLow`.
""", """* **`seatGeo`'s pan reaches .25 m forward: 6-9 cm INTO her calves.** Shift every library seat back, `seatGeo(...)` parts `.translate(0, 0, .085)`: front edge at z -.165, back plate at +.31, clear of her hips (+.21) and most hair. Nothing solid at |x| < .25, z < -.17 between the floor and the seat but the foot rest.
* **Her feet hang .20-.35 m over the floor on any seat of .42-.62 m.** `seatGeo` draws no foot rest (only `bench` has a stretcher, `biomech.js:946`): give her a ribbed foot rail, its top .235 m under the seat's surface, z -.25...-.42, x ±.2 (the soles come to .20-.27 under it), or a low seat with `seatLow`.
* **A hand is a box .16-.2 m thick**: a plate, bar or key under a palm lies .13-.17 m under the grip point, and above her thighs (they reach +.28): plate tops at y ≥ .32 over the seat. The first demo had hands through her own thighs; no test saw it, `check_fit.py` and a picture did.
""")
rep("(`fp/clip` writes the same checks for the v1 kinds.)", "Prove it: 2.5a. (`fp/clip` writes such checks for the v1 kinds.)")
rep("""### 2.6 `SEATS` (`poses.js:111`;""", """**2.5a The fit check** (Node, 10 s of CPU; your files may still be drafts; it registers them in a copy):

    cd $DK/demo/look && PYTHONDONTWRITEBYTECODE=1 python3 -B check_fit.py $W/web/js/hollow/kind_<key>.js $W/web/js/hollow/pose_<key>.js --repo $W [--slot 0] [--modes endure,struggle:1,despair:0:1]

Builds your real device round real women (three heights; slim, broad with long hair, long skirt, dress; calm, fighting, kicked; `demo.st` and `st2`) and tests every solid point of it, moving parts, instances and `SKIN` pieces included, against her boxes and her skirt's cloth; prints part, body part, depth, place, who; then how far hands, back and soles are from what carries them. `v.att` parts are listed, not judged; movement made only in a shader is not seen: leave 2 cm.

### 2.6 `SEATS` (`poses.js:111`;""")
rep("12. *Skirt, coat or hair through the rests, the back, the ribs*: table 2.5, checked at 1.50, 1.67, 1.92 m, calm AND fighting, long skirt, long hair, a kick.",
    "12. *Skirt, coat or hair through the rests, the back, the ribs; a wheel through a tall woman's forearm; the seat's edge in her calves*: table 2.5 and `check_fit.py`. A sheet with one woman of 1.67 m looks fine while a broad one of 1.92 m has 11 cm of machine in her arm.")
rep("13. *Feet in the air*: a foot rail (2.5).", "13. *Feet in the air, hands in the air*: a foot rail (2.5); draw the part where the hand is (`check_fit.py` prints the gaps).")
rep("1. `check_pose.py` (seconds). 2. Your kind in Node:", "1. `check_pose.py`, `check_fit.py` (seconds). 2. Your kind in Node:")
rep("- [ ] table 2.5 held at 1.50, 1.67, 1.92 m: long skirt, long hair, calm, fighting, kicked, every moving part at both ends",
    "- [ ] `check_fit.py` green for every seat (`--slot n`), every moving part driven to both ends by `demo.st` and `st2`")
rep("everything it wrote is reset, she stands still, `m.poseBroken = k` (442-475)", "everything it wrote is reset, she stands still, `m.poseBroken = k` (449-476)")
open(p, "w", encoding="utf-8").write(s)
print(len(s.splitlines()), "lines", len(s), "chars")
