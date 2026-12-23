"""make_seeded - a scratch copy of tools/hollow_devices_gallery.mjs whose page has a seeded Math.random (for WP-07's
before/after pixel comparison: the stock tool draws people, the loom's claws, the dynamo's arcs, the vine's drops and the
belts with Math.random, so two runs of the same code differ). Only two changes: ROOT from $GALLERY_ROOT, and
page.addInitScript(<mulberry32 seeded 20261214>) before the page loads. Writes the copy beside this script (scratch).

    PYTHONDONTWRITEBYTECODE=1 python3 -B make_seeded.py <tools/hollow_devices_gallery.mjs> <out .mjs>
"""
import sys
src, dst = sys.argv[1], sys.argv[2]
txt = open(src, encoding="utf-8").read()
a = "const ROOT = path.dirname(path.dirname(new URL(import.meta.url).pathname));"
b = "  const page = await browser.newPage({ viewport: { width: 1280, height: 860 } });\n"
assert txt.count(a) == 1 and txt.count(b) == 1, "the tool changed: re-check the anchors"
txt = txt.replace(a, "const ROOT = process.env.GALLERY_ROOT || path.dirname(path.dirname(new URL(import.meta.url).pathname));")
seed = ("  await page.addInitScript(() => { let s = 20261214 >>> 0; Math.random = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; "
        "t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; });\n")
txt = txt.replace(b, b + seed)
open(dst, "w", encoding="utf-8").write(txt)
print("wrote", dst)
