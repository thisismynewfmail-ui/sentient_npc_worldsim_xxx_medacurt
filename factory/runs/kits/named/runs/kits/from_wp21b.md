# From WP-21b (for KITS / integ): the factory's Cantor does not know who was read

Proved on factory-next itself (4d83f02), script `out/wp21b/idx_proof.py` (run it from a checkout's root):

- `cantor._cand` builds alloc's candidate without `idx` and `taken`, so every rule on `idx.*` / `taken.*` reads the DSL's default. In a factory hive
  - the Memory Loom's exit `idx.read` ("read") never holds: a woman read out leaves only as "done", never to where the doctrine wants her;
  - the berth's first exit (`idx.read is False` + the roll) holds for everybody: a woman already read is sent to the Memory Loom again and again ("needed": 33 of 200 decisions
    in the script), and her exit does not hold there either.
- The one hunk (cantor.py, `_cand`, the candidate dict): `"idx": tk, "taken": ((n.d.get("taken") if world else None) or None),`
  With it the same script gives ("read_in_the_chair", "read", ("loom", "dynamo")) in all 200 decisions, and the berth's second rule for the read one.
- My rows count on it (branch fp/wp21b): the echo's exit "heard" and the entry gates of memory and echo (a woman read, or heard out, is never put there a second time) read `idx.voice` / `idx.read`. My suite
  sets `c.setdefault("idx", ...)` on the snapshot, so it is green before and after your fix. I do not touch cantor.py.
