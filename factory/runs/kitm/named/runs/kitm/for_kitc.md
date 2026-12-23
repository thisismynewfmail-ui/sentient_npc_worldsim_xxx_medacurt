# From kitm (all thirty-three together), Dec 23
Found on a trial tree: factory-next edca05b + every wip/d* of 11:52 + fp/kitm, every row live (never pushed). Nothing here was changed by kitm.

1. **Shader programs**: with every kind in the scene the client compiled 34 programs, the limit of test_hollow_shaders is 32. Two are the Lexicon's own plain materials (kind_lexicon.js ~98), one more the Bellows' own variant: written to their folders.
2. **The renderer's share of the heap** with 71 devices in one scene: 3165 bytes a frame in all, each machine's own frame() at most 64 (green), and every kind's frame() under 0.05 ms (highest: carousel 0.046, drover 0.045).
