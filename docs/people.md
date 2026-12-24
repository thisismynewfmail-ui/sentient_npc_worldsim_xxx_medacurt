# People: their genes, their bodies, their clothes, their peoples

How a person comes to look the way they do, from the alleles to the pixels, and what makes one of the Hearthfolk another sort
of person than one of the Ironbound. (Androids are not people and none of this draws them: `androids.md`, `web/js/android/`. Nor
are the Hollow: `hollow.md`.)

| File | What is in it |
|------|---------------|
| `sentient/life/genome.py` | the loci, `ANCESTRY` (what each people hands down), `body_form`, `human_phenotype`, `Genome.cross` |
| `sentient/life/culture.py` | `PEOPLES`: essence, manner, greetings, gestures, hair and beards of the eleven peoples |
| `sentient/items/clothing.py` | every garment; `FOLK` and `dress_own`: what a people makes itself, and who has it on |
| `sentient/life/skinfile.py` | skin files: kept, served, worn in the genes |
| `web/js/folk/` | the people as they are drawn (the table further down) |
| `tests/test_peoples.py`, `test_people_client.py`, `test_culture_clothing.py` | what is held to |

## Genes

A person is two sets of alleles. `human_phenotype(genome, age, ...)` makes a body and a face of them: height, build, fat, skin, eyes,
hair and its curl, the features (`face`: 24 numbers around 0), a temperament, a health - and the **form**, the frame it is all on:

| Form | What it is |
|------|------------|
| `classic` | broad arms (4 px on a skin), a straight strong frame |
| `slim` | narrow arms (3 px), the usual woman's build |
| `skinny` | fine-boned, long and narrow everywhere |
| `thin_skin` | narrow arms and ribs, a small waist, full hips over legs that taper to the ankle |
| `sturdy` | thickset: a deep chest, short strong limbs |

`frame` says how fine the bones are, `fine` whether the form is the thin-skinned one, `build` how thickset. Every gene moves the measure it is
named for one way and by enough to be seen (`web/js/folk/measure.js`, held by `test_people_client.py`).

`ANCESTRY` gives each people the means its first alleles are drawn around: the Deepstone are short and broad, the Frosthold tall, the
Remnant long-eared, the Sunward long-lashed. It is an average, not a uniform; children of two peoples are something in between.

**Adding a locus.** Worlds must come out as they always did, so nothing may take from the dice the rest is drawn with. `LATE_LOCI` (the `fine`
loci, the roundness of the eye, the lashes, the arch of the brow, the width of the mouth) are drawn, crossed and mutated by dice of their own,
seeded by the rest of the genome; whoever was saved before they existed has them all the same (`Genome.late`). Put new ones there, and
not under a name another one begins with (`additive("f_brow")` sums every locus that starts so).

## Clothes

A garment is a template in `CLOTHES`: a slot, a cut (`shape`), a palette, tags, trades, warmth, what it covers. `make_outfit` picks what
suits somebody; `wardrobe_for` gives them work clothes, everyday clothes, a winter layer and nightwear. Quality 1-5 is painted on as wear, dirt and
holes, and falls by one with every trade.

`FOLK` is what one people makes and nobody else wears - 91 pieces, from the Hearthfolk's harvest dress with three iron nails at the breast to
the Prefectures' jacket with a lit spine. They are left out of the ordinary choice and put on **over** it by `dress_own`, whose dice are seeded by the
outfit itself: whoever is dressed twice is dressed the same, and the older peoples' ordinary tailoring is still exactly what it was
(`tests/golden_clothes.json`). More of it is worn by the traditional and the proud, less by the rebellious; the clothes of a trade stay on at
work. Clothiers stock it (`own_stock`). Older saves find some of theirs in the wardrobe the first time they are loaded (`refresh_wardrobe`, version 3).

*To add one:* an entry in `FOLK` with a cut the browser knows, and `deco` (a list of trims) and `hem` from `web/js/folk/deco.js` - or a new trim there:
a function `(C, o)` that puts pieces on the body with `on`, `onLimb`, `hoop`, `ring`, `tie`. Androids can wear it too: they draw the cut and leave the trims.

## A people

`PEOPLES` holds what is neither gene nor cloth. `greet` is what one of them says to a stranger or a friend, `hands` the gesture that goes with
it (a pose in `web/js/weapons/poses.js`), `hair_of` puts their hair and beards on as many as keep to such things, `words` tells a language model whose
child it speaks for. Their bearing is `BEAR` in `web/js/folk/ways.js`; their jewellery and paint are in `adorn.js`.

## How they are drawn

| File | |
|------|---|
| `measure.js` | genes, age and form to a figure's measures, in skin pixels |
| `mesh.js` | the sculptor: profiles, lofted rings, boxes, quads - blocks and facets, not a smooth skin |
| `body.js` | the body and its skin; the base layer that is always there (`smallclothes`) |
| `face.js`, `gaze.js` | the face in layers - whites, irises that move, lids, lashes, brows, mouth -, expressions, injuries; where the eyes are |
| `hair.js`, `chains.js` | hair in blocks; what hangs and swings: tails, braids, sashes, a cape |
| `wear.js`, `deco.js`, `hats.js`, `skirt.js`, `adorn.js` | clothes as shells over the very rings of the body; the peoples' trims; hats; cloth that hangs |
| `suit.js` | a skin file, taken apart and worn; looking at somebody layer by layer |
| `ways.js`, `hands.js` | walking as their people do, crawling, climbing, swimming; hands that close on things |
| `model.js` | all of it on one skeleton: one skinned mesh, two materials, and what the rest of the game asks of a model |

A person is one mesh and about 5000 corners, made in some ten milliseconds. The atlas keeps the old skins' layout (`skin.js partLayout`), so wounds,
blood and dirt are painted where they always were. The eyes sit where the genes put them: `face.js toPlace` / `fromPlace` carry a hit to the place
`life/anatomy.py` has for an eye and back, so whoever is shot in the eye that is seen is shot in the eye.

**Always dressed underneath.** `smallclothes` puts a plain base layer on whoever has none of their own. No garment taken off, no switch and no skin file
gets past it, at any age; and nobody under eighteen is looked at without their clothes (`suit.js worn`, `layered`). The one exception is the adult female form: `underskin` paints her body as herself (breasts, vulva, anus) and the plain layer steps back from those regions (`body.js femaleAnatomy`).

## Skin files

A 64 x 64 (or 64 x 32) PNG in the usual layout can be worn by anybody: F6, *Look*, *Skin file...*; for the player, Settings > Appearance.
`takeApart` finds the skin's tone, the eyes, the hair and where the outfit ends; what is under it is a body of ours in that tone, with that face, so it
blinks, looks about, grows old. What is painted on the first sheet is a layer over the body, the second sheet stands off that, and either comes off -
in F2 by the switches beside the figure, in the game when they take the garment off. A head that is bare under its hat has hair of its own when the hat is
off. Narrow arms make it the `thin_skin` form, broad ones `classic`, in the genes, so their children have it from them.

## Looking at them

`node tools/npc_gallery.mjs --sheet peoples` (or `heads`, `hair`, `forms`, `ages`, `poses`, `gaits`; `--cells file.json` for your own) makes a photo sheet.
F2 in the game shows one person, with every layer that can be left out.
