# needs: d1-lung

## For everyone
- The hive's socket block is 0.625 m high and the anchor's chair has a back at its +z side, drawn by the chunk mesher: a seat stands at 0.63 or more, and the model must swallow both.
- A number passed from one non-inlined function to another in frame() is boxed (I had 611 bytes a frame): objects only, or tables of ready numbers.
- `panel_text.LOG` needs a template for every key your module logs; a missing one reads as "unknown" and no shared suite says so. Check it in tests/kinds.
- A face with an open mouth (scared, surprised, crying ...) reaches registered poses: `shut` covers only the crowd's figure.
- The gallery's device tile carries no `g`: a service point in the anchor's frame looks wrong there.

## Shared code
1. tests/test_hollow_registry.py dump_roundtrip / panel.py: once a kind with a panel is live, panel.py adds ov_open, ov_push, override to the
   row's verbs and effects in memory, so dump() in the suite differs from the tool's fresh dump. Seen: live lung, the registry suite. Fix: fold into a copy, or have the tool import the panel.
2. tests/test_hollow_factory_client.py line 196 imports poses.js only: `await import(JS + '/hollow/poses_all.js')` after it. Tried in a copy: rc 0.
3. tests/test_hollow_controls_fuzz.py S4 calls `economy._fail`, which does not exist (on base too).
4. sentient/hollow/kindspec.py `_event` (new in edca05b) does `from ..life.mind import EMOTIONS` while a row is checked: with any live row that has mind.events, `import sentient.hollow.kindspec` in a clean interpreter loads sentient.core and sentient.life, and test_hollow_registry.py clean_import fails. Fix: a copied tuple of the names, kept equal by the suite, as MIND_SIGNS is.
5. sentient/hollow/economy.py: rhythm in the settle knows neither fear, masks nor the ease dial. Proposed: a hook `Kind.eco_rhythm(hive, dev)`; until then dev_lung.hand_on writes the line after the settle, never over a sabotage's hold.
6. tests/test_hollow_kind.py: U5 takes any `hollow_*` literal for an fx; --world is in the help text but not in the parser; U-W compares a factor without the line's floor (rhythm 0.3).
7. poses.js: let `shut: true` close the live figure's face too; then CLOSED in pose_lung.js can go.
