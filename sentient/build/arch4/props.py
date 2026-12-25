"""The things of a room that people use (sim/townlife_actions.UseProp): an anchor of kind "prop" for each of a few of them - its use, its
cell, and a place to stand before it that one can walk to."""
from ...world import blocks as B, kit as K

# what they are for, and how many of one kind a house offers
USES = {"play_music": 1, "browse": 2, "read": 2, "news": 1, "write": 1, "paint": 1, "stargaze": 1, "globe": 1, "watch_fish": 1, "watch_bird": 1, "smell": 2, "play_game": 2, "throw_darts": 1, "pray": 1, "toys": 1,
        "mirror": 1, "mend": 1, "spin": 1, "train": 1, "brew": 1, "brew_coffee": 1, "tea": 1, "drink": 4, "eat": 4, "take_fruit": 1, "clear": 2, "look": 2, "cook": 1, "warm": 1, "time": 1,
        "organ": 1, "quorum": 1, "rail": 1, "gait": 1, "relief": 2}
MOST = 16
DIRS = ((0, -1), (1, 0), (0, 1), (-1, 0))


def add(bp, reach):
    """Give a finished blueprint its prop anchors (reach: the feet cells one can walk to from the door)."""
    if not reach:
        return
    left = dict(USES)
    n = 0
    for (x, y, z), v in sorted(bp.blocks.items()):
        kd = B.BLOCKS[v[0]].get("kit") if v[0] else None
        if kd is None:
            continue
        use = K.BY_KIND[kd]["use"]
        if left.get(use, 0) <= 0:
            continue
        f = v[1] & 3
        stand = None
        for k in (f, (f + 1) & 3, (f + 3) & 3, (f + 2) & 3):
            dx, dz = DIRS[k]
            for yy in (y, y - 1):                            # (from the floor beside it, or beside the table it stands on)
                if (x + dx, yy, z + dz) in reach:
                    stand = (x + dx, yy, z + dz)
                    break
            if stand:
                break
        if stand is None:
            continue
        left[use] -= 1
        bp.anchors.append({"kind": "prop", "use": use, "pos": (x, y, z), "stand": stand, "face": f})
        n += 1
        if n >= MOST:
            break
