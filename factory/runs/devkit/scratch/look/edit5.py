p = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/06_look.md"
s = open(p, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100])
    s = s.replace(a, b)

# header: which commit
rep("Read on `factory-next` f43b66c; every number below was read (`file:line`) or run.",
    "Read on `factory-next` f43b66c, the stubs' merge 4bf2378 looked at after it; every number below was read (`file:line`) or run.")

# 1: what was proven with which numbers
rep("`test_hollow_people.py --no-browser` with it registered: 0 failures. Picture",
    "`test_hollow_people.py --no-browser` with it registered on f43b66c: 0 failures (run before the palm's thickness went in; not run again since). Picture")

# 1.1: the stubs landed with the bare form
i = s.index("`poses_all.js` lists every pose module; the hub and the suites import that file."); j = s.index("### 1.2 From the design's `case` to your module")
s = s[:i] + """`poses_all.js` lists every pose module; the hub and the suites import that file. The stubs (in `factory-next` since 4bf2378) already hold your line, a bare `import './pose_<key>.js';`: leave the file alone, fill `pose_<key>.js`.
**Known red, not yours**: `test_hollow_people.py`'s module copier rewrites only `from '...js'` (77-90), so that form stops it with `ERR_MODULE_NOT_FOUND ... pose_carousel.js` (reproduced at 4bf2378 with the suite's own `copy_modules`; the browser is fine).
Until the copier is mended, prove your pose with `check_pose.py`, which reads both forms.

""" + s[j:]

# 2.5: the seat, as measured
i = s.index("* **`seatGeo`'s pan reaches .25 m forward: 6-9 cm INTO her calves.**"); j = s.index("* **Her feet hang .20-.35 m over the floor")
s = s[:i] + """* **`seatGeo` as it comes stands in an upright (`seat()`) woman**: `seatN` 9 cm in her calves, 5 cm in a broad back, 7.5 cm in a head thrown back, and through a long skirt behind and at both sides. Measured cures, best first:
  (a) *the pan alone on your own spine*: `seatGeo('stool').pad.scale(1, 1, .76).translate(0, 0, .022)` (z -.155..+.20) and your own rest, its face at z .25, y .375-.545 over the seat: nothing touches anybody (`kind_look.js`);
  (b) *the library seat* with `.translate(0, 0, .085)` and `{arm: [h, .5]}`: calves, back and the skirt's sides clear; left over: the pan's rear edge in a long skirt's back (about 175 cm²) and a tall back's top 2-4 cm in a head thrown back.
  Under a reclined woman (`recline` .45) the `couch` clears the calves unshifted. A back rest that touches every woman does not exist: backs lie between z .10 (1.50 m, slim) and .24 (1.92 m, broad).
""" + s[j:]
rep("give her a ribbed foot rail, its top .235 m under the seat's surface,", "give her a ribbed foot rail, its top .24 m under the seat's surface,")

# 2.5a: what it forgives
rep("`v.att` parts are listed, not judged; movement made only in a shader is not seen: leave 2 cm.",
    "`v.att` parts are listed, not judged; movement made only in a shader is not seen: leave 2 cm. Forgiven and listed: thighs 5.5 cm in the pan, soles 5.5 cm in the rail, a hand 10 cm round what it holds, hair 10 cm at a rest; everything else 2 cm.")

# 2.6: the blocks under the model
rep("The seat's height, the `seats: [[x, y, z, yaw]]` row and the server's `body_at` must be one number.",
    "The seat's height, the `seats: [[x, y, z, yaw]]` row and the server's `body_at` must be one number. **The anchor's `stool` block and `hollow_socket` are drawn .625 m high**: over such an anchor a seat at .48 has a grey slab across her hips (seen in `DK/sheets/look1/mirrorhands.png`): seat her at ≥ .63 there (LESSONS 17; `kitc` settles it).")

# 4: traps
rep("20. *\"Port in use\" or a hang*:", "20. *Every cell an empty floor, `tier ?`, still exit 0*: the checkout has no server row and block for that key: merge the stubs first.\n21. *\"Port in use\" or a hang*:")

# 6.2: the worked example
rep("### 6.3 Value, material, light", """**Worked example, all nine moves in 160 lines: `DK/demo/look/kind_look.js`**, "the Brooding Press", a beetle crouched behind her whose forelimbs carry the plates under her palms. Draw it with `sketch.py kind_look.js pose_demo.js --out x.png`; in the real gallery: `DK/sheets/look1/mirrorhands.png` (under a stub's key).
* mass: `carapace(BACK, R, {n: 12, keel: .22, flare: .17})`, an arch from floor to floor, .15 m thick at the feet, .56 at a hump off the middle; under it a second `carapace` in `sinew`, turned to her: the belly. That one part brought the middle values from 0 to 20 %.
* `on(t, a, d)` / `skin(...)` give a point ON the mass; ribs, spine, light and feet are all written with them, so nothing can stand apart. Write that helper first.
* spine: `spineColumn` along the ridge, thickest at the hump; seven `ribBand`s of seven lengths from it round to the belly, none behind her head, the sixth broken and bound with `tendonWrap`; `rootFlare` at both feet, one with seven roots, one with five.
* feeds: two `conduit`s from the feet round her at floor level to a `boneKnot` each; there the uprights of the plates slide in sleeves. Seat: a tail of the same spine under the pan, then up behind her; its vertebrae are threaded on a `sinew` cord (without it they hung in the air).
* one clock, `dev.ph`: plates and light from the same number, her hands from it through `hx`. **`on` is on the tile only after the first stop: missing means running. Write `st.on !== false`, never `st.on ? ...`.**
* cost 7 draws, 13,750 triangles near, 4 and 4,440 far; `check_fit.py` 0 failures; every gate of the sheet green. It took five sketches (25 s each) and one render. What went wrong on the way: ribs led to the floor read as stilts, flat webs between them as boards, two ribs closing to a point as a shape to avoid.
* still weak, do better: the seams of light can hardly be seen at 30 m; the plates' uprights stand before her knees from `view`; the spine's side processes look like twigs.

### 6.3 Value, material, light""")

# 6.3: sinew is a middle value
rep("* Values: 60-70 % dark (chitin, sinew, throat), 20-30 % middle (cartilage, membrane, shaded bone), ≤ 10 % light bone, ≤ 3 % glow.",
    "* Values: 60-70 % dark (chitin, metal, throat), 20-30 % middle (sinew, cartilage, membrane), ≤ 10-15 % bone, ≤ 3 % glow; `sketch.py` prints yours.")

# 7 and 8
rep("- [ ] imports `./poses.js` only; registered through `export {} from`; the name is the server's `hold.k`",
    "- [ ] imports `./poses.js` only; `poses_all.js` untouched; the name is the server's `hold.k`")
rep("- [ ] three clocks of motion, driven by `st`; dead, dim, faulty and empty states looked at",
    "- [ ] three clocks of motion, driven by `st`, running when `on` is missing; dead, dim, faulty and empty states looked at")
rep("* `web/js/hollow/poses_all.js` and `pose_<key>.js` stubs: WP-31s; the import form (1.1). `tests/test_hollow_people.py`: no `--kind`, no sweep over registered poses, the copier's regex: nobody owns it yet;",
    "* `tests/test_hollow_people.py`: its copier cannot load the stubs' `poses_all.js` (1.1); no `--kind`, no sweep over registered poses: nobody owns it yet;")
rep("`fp/pads`: the pad's material and form.", "`fp/pads`: `seatGeo`'s pads become hide on ribs, maybe with other edges: run `check_fit.py` again when it lands.")
open(p, "w", encoding="utf-8").write(s)
print(len(s.splitlines()), "lines", len(s), "chars")
