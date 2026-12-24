"""Chunks as they were when worlds were 128 blocks high (generations 1 to 3), whatever chunk.H is now: what the golden
fingerprints of the frozen generations hash.  Shared by tests/golden_v1.py, golden_v2.py and golden_v3.py."""
OLD_H = 128


def old_layers(ch):
    """(ids, meta, tiles) of a chunk laid out as a 128-high world stored it.  Raises if anything stands above that height:
    a frozen generation must never build there."""
    from sentient.world.chunk import H
    if H == OLD_H:
        return ch.ids.tobytes(), bytes(ch.meta), ch.tiles
    ids, meta = [], []
    for c in range(256):
        base = c * H
        if any(ch.ids[base + OLD_H:base + H]):
            raise AssertionError("a block above the old top of the world in chunk %d,%d" % (ch.cx, ch.cz))
        ids.append(ch.ids[base:base + OLD_H].tobytes())
        meta.append(bytes(ch.meta[base:base + OLD_H]))
    return b"".join(ids), b"".join(meta), {(i // H) * OLD_H + i % H: t for i, t in ch.tiles.items()}
