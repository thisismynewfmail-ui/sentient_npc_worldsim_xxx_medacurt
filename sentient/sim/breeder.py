"""The Breeder, on the server: a large placeable machine that makes babies (a player-only device).

A male NPC stands sealed in a glass canister on the machine (the canister starts open and closes when he is put in with
the J capsule key), and a female NPC is held in a mechanical frame on the outside right - legs spread and bent, held by
the frame so her crotch faces out toward whoever is standing there, and able to be changed out easily.  When the machine
is switched on and both are in, it makes her pregnant using him as the other parent, carries the child for Fertility
Time (the default 30 seconds; a faster time is more painful), births it through the real birthing mechanics, rests a few
moments, and starts again - an NPC creation machine.  The whole thing is unwanted and humiliating for the woman in it.

Three places say who is in which machine, kept in step here:
  * the person's record n.d["breeder"] (authoritative; mirrored in the index as sm["breeder"], with sm["pinned"]),
  * the machine's tile (a "breeder" tile entity: owner, settings, male, female - always replaced, never edited in place,
    because the HTTP thread serialises tiles for chunk payloads while the game thread runs),
  * the registry breeders.json (machines by cell: male, female, settings, phase) - the only record that a cell *was* a
    machine once its block is gone, and of machines in chunks that are not loaded.

Breeders is a session subsystem: step(dt), save(), restore(), on_join(conn), on_message(conn, msg),
on_block_placed(...), on_block_broken(...).  Every public entry point catches its own errors (errors.report), so the
machine never stops the game loop - and a held person's body is pinned first and again in a finally, so a failing mind
never lets them move.  This is a player-only device: nothing here touches the Hollow.  Adult content - including sexual
content - is allowed: the game carries an 18+ startup notice, and the people in the machine are real bodies with real
feelings, and they do not want to be here.
"""
import json
import math
import os
import random

from ..core.rng import clamp
from ..core import errors
from ..world import blocks as B
from ..world.chunk import H as CHUNK_H
from ..items import items as I
from ..ai import nav
from ..ai import perception as P
from ..ai import situation as SIT
from ..ai import society as SOCIETY
from ..ai import actions as A
from ..life.npc import NPC
from ..life.genome import Genome, human_phenotype
from ..life.memory import GAME_HOUR, GAME_DAY
from ..persist import writer
from .world import untracked
from . import breeder_cfg as BC
from .breeder_cfg import (DEFAULTS, KEYS, PANEL_KEYS, FEMALE_POSE, MALE_POSE, PHASES, CHILD_AGE, MENU_REACH, PLACE_REACH,
                          IMPREGNATE_S, BIRTH_S, pain_for, comfort_word, comfort_band, clean_cfg)

MSGS = ("breeder_cfg", "breeder_run", "breeder_release", "breeder_close")
BUCKET_RATE, BUCKET_BURST = 12.0, 6.0     # settings messages per machine: a token bucket (per real second, burst)

# where each person sits/stands relative to the machine's cell, in the machine's own frame (x = forward, z = right),
# rotated by the machine's facing.  The canister is at the machine; the frame is out to the right.
CANISTER = (0.0, 0.0)        # the man, inside the machine (feet on the plate top, the glass tube around him)
FRAME = (0.0, 1.35)          # the woman, on the outside right, held in the frame
PLATE_H = 3.0 / 16.0         # the machine's plate top above its cell's floor (the man stands on it, in the canister)
FEMALE_FEET_LIFT = 0.0       # her feet stay on the ground; the frame pose bends the legs up from there

# the cycle's feelings (the experience is unwanted and humiliating from the start)
HUMILIATION = -0.7
ENTRAPMENT = -0.55


def cell_of(d):
    """The machine's cell from a record (None if it has none).  The registry key is the machine's own cell; a body's
    standing cell (d["at"]) is the frame cell for the woman, so the two are kept apart."""
    d = d or {}
    at = d.get("cell") or d.get("at")
    if not isinstance(at, (list, tuple)) or len(at) != 3:
        return None
    try:
        return (int(at[0]), int(at[1]), int(at[2]))
    except (TypeError, ValueError):
        return None


def _fnum(v, lo, hi, dflt):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return dflt
    if not math.isfinite(v):
        return dflt
    return lo if v < lo else hi if v > hi else v


def sane_record(d, now):
    """A held record usable to pin someone with: a real cell and a sane time.  Repaired in place; False if hopeless."""
    if not isinstance(d, dict):
        return False
    if cell_of(d) is None:
        return False
    d["t"] = _fnum(d.get("t"), -1e12, 1e12, now)
    return True


class Breeders:
    def __init__(self, session):
        self.s = session
        self.path = os.path.join(session.dir, "breeders.json")
        self.machines = {}          # (x, y, z) -> {"male", "female", "by", "t", "cfg", "phase", "phase_t", "cycles"}
        self.held_ids = set()       # the people the machines are holding (active ones)
        self.pending = {}           # (x, y, z) -> {"patch": {...}, "final": bool, "by": id}  rate-limited settings
        self.bucket = {}            # (x, y, z) -> [tokens, last tick time]
        self.menu_at = None         # the machine whose panel the player has open
        self._lost = {}             # (x, y, z) -> (tick, cause): a machine removed other than by break_block (item owed)
        self._tp = -1e9
        session.world.listeners.append(self._on_block)
        session.chunk_hooks.append(self._on_chunk)

    # ================================================================== small helpers
    def _now(self):
        return self.s.clock.t

    def _tt(self):
        """Real (tick) seconds: the cycle runs on this (a time-scale change doesn't speed the machine up)."""
        return self.s.tick_n * 0.05

    def _notify(self, conn, text, kind="info"):
        if conn is not None:
            self.s.send(conn, {"t": "notify", "kind": kind, "text": text})
        else:
            self.s.notify(kind, text)

    @staticmethod
    def _cell(msg):
        try:
            return int(msg["x"]), int(msg["y"]), int(msg["z"])
        except (KeyError, TypeError, ValueError, OverflowError):
            return None

    def is_breeder(self, cell):
        return self.s.world.get(cell[0], cell[1], cell[2]) == B.BREEDER

    def _facing(self, cell, tile=None):
        t = tile if tile is not None else self.tile(cell, create=False)
        return clean_cfg((t or {}).get("cfg"))[0]["face"]

    def _spot(self, cell, off, tile=None, lift=0.0):
        """A machine-relative offset (x forward, z right) turned to the machine's facing, as a world position with the
        feet on the machine's floor level (plus `lift`: the man stands on the plate, the woman on the ground)."""
        x, y, z = cell
        face = math.radians(self._facing(cell, tile))
        # the machine's forward is -z at face 0 (it faces the compass bearing); right is +x at face 0
        fx, fz = -math.sin(face), -math.cos(face)        # forward
        rx, rz = math.cos(face), -math.sin(face)         # right
        ox, oz = off
        return [x + 0.5 + fx * ox + rx * oz, y + lift + 0.01, z + 0.5 + fz * ox + rz * oz]

    def _yaw(self, cell, tile=None):
        return -math.radians(self._facing(cell, tile))

    def _yaw_right(self, cell, tile=None):
        """The yaw that faces the machine's right (the woman in the frame: her back to the male at the centre, her
        crotch out).  The model's forward at yaw y is (-sin y, -cos y); the machine's right is (cos f, -sin f)."""
        face = math.radians(self._facing(cell, tile))
        return math.atan2(-math.cos(face), math.sin(face))

    def _slot_spot(self, cell, slot, tile=None):
        """Where a body's feet go for a slot: the man on the plate top (inside the canister), the woman on the ground
        of her frame cell."""
        return self._spot(cell, CANISTER if slot == "male" else FRAME, tile, lift=PLATE_H if slot == "male" else 0.0)

    def _stand_cell(self, cell, slot, tile=None):
        """The cell a body stands in: the man in the canister stands on the machine itself; the woman in the frame
        stands in the real cell to the machine's right (her own cell, so she can be changed out easily)."""
        x, y, z = cell
        if slot != "female":
            return [x, y, z]
        face = math.radians(self._facing(cell, tile))
        rx, rz = math.cos(face), -math.sin(face)         # the machine's right (same as _spot)
        return [x + int(round(rx)), y, z + int(round(rz))]

    # ================================================================== tiles and the registry
    def new_tile(self, actor, x, y, z):
        """The tile of a machine just placed: default settings, facing whoever put it there (the player)."""
        cfg = dict(DEFAULTS)
        by = actor[1] if actor and len(actor) > 1 else None
        if actor and actor[0] == "player":
            p = self.s.player
            dx, dz = p.pos[0] - (x + 0.5), p.pos[2] - (z + 0.5)
            if dx * dx + dz * dz > 1e-6:
                yaw = math.atan2(-dx, -dz)
                cfg = clean_cfg({"face": (-math.degrees(yaw)) % 360.0}, base=cfg)[0]
        return {"type": "breeder", "v": 1, "by": by, "t": round(self._now(), 1), "male": None, "female": None,
                "name": None, "cfg": cfg}

    def tile(self, cell, create=True):
        x, y, z = cell
        w = self.s.world
        if w.get(x, y, z) != B.BREEDER:
            return None
        t = w.get_tile(x, y, z)
        if t is not None and t.get("type") == "breeder":
            return t
        if not create:
            return None
        t = self.new_tile(None, x, y, z)
        w.update_tile(x, y, z, t, notify=False)
        self._register((x, y, z), t)
        return t

    def _set_tile(self, cell, nt, broadcast=True):
        x, y, z = cell
        self.s.world.update_tile(x, y, z, nt, notify=False)
        st = self.machines.get((x, y, z))
        if st is not None:
            st["male"] = nt.get("male")
            st["female"] = nt.get("female")
            # the settings ride with the tile: without this the panel's switch never reaches the registry state, so a
            # running machine keeps reading its stale (off) cfg and never starts until a re-register re-reads it
            st["cfg"] = clean_cfg(nt.get("cfg"))[0]
        if broadcast:
            self._broadcast_state((x, y, z), nt)

    def _bump(self, tile, **kw):
        nt = dict(tile)
        nt.update(kw)
        nt["v"] = int(tile.get("v") or 0) + 1
        return nt

    def _register(self, cell, tile=None):
        cell = tuple(cell)
        st = self.machines.get(cell)
        if st is None:
            st = self.machines[cell] = {"male": None, "female": None, "by": None, "t": None, "cfg": dict(DEFAULTS),
                                        "phase": "idle", "phase_t": 0.0, "cycles": 0}
        if tile is not None:
            st["male"] = tile.get("male")
            st["female"] = tile.get("female")
            st["by"] = tile.get("by")
            st["t"] = tile.get("t")
            st["cfg"] = clean_cfg(tile.get("cfg"))[0]
        return st

    def _state_msg(self, cell, t):
        cfg = clean_cfg(t.get("cfg"))[0]
        st = self.machines.get(tuple(cell), {})
        mgr = self.s.npcs
        male, female = t.get("male"), t.get("female")
        return {"t": "breeder_state", "pos": list(cell), "cfg": cfg, "v": int(t.get("v") or 0),
                "male": male, "female": female,
                "male_name": (mgr.index.get(male) or {}).get("name") if male else None,
                "female_name": (mgr.index.get(female) or {}).get("name") if female else None,
                "phase": st.get("phase", "idle"), "cycles": st.get("cycles", 0),
                "preg": round(self._preg_of(female), 3) if female else 0.0,
                "pain": round(pain_for(cfg["fertility"]), 3), "comfort": comfort_word(pain_for(cfg["fertility"])),
                "gone": False}

    def _preg_of(self, nid):
        n = self.s.npcs.active.get(nid) if nid else None
        return round(getattr(n, "preg", 0.0), 3) if n is not None else 0.0

    def _broadcast_state(self, cell, tile=None):
        t = tile if tile is not None else self.tile(cell, create=False)
        if t is None:
            return
        self.s.app.broadcast(self._state_msg(tuple(cell), t))

    # ================================================================== persistence
    def save(self):
        machines = {"%d,%d,%d" % c: {"male": st.get("male"), "female": st.get("female"), "by": st.get("by"),
                                     "t": st.get("t"), "cfg": st.get("cfg"), "phase": st.get("phase"),
                                     "cycles": st.get("cycles")}
                    for c, st in self.machines.items()}
        writer.write_json(self.path, {"v": 1, "machines": machines})

    def restore(self):
        writer.flush()
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                d = json.load(f)
        except (OSError, ValueError):
            d = None
        self.machines = {}
        for k, v in ((d or {}).get("machines") or {}).items() if isinstance(d, dict) else ():
            try:
                c = tuple(int(p) for p in str(k).split(","))
            except ValueError:
                continue
            if len(c) != 3 or not isinstance(v, dict):
                continue
            self.machines[c] = {"male": v.get("male") if isinstance(v.get("male"), str) else None,
                                "female": v.get("female") if isinstance(v.get("female"), str) else None,
                                "by": v.get("by"), "t": v.get("t"), "cfg": clean_cfg(v.get("cfg"))[0],
                                "phase": v.get("phase") if v.get("phase") in PHASES else "idle",
                                "phase_t": 0.0, "cycles": int(v.get("cycles") or 0)}
        try:
            self.check()
        except Exception:
            errors.report("checking the breeders")

    def check(self):
        """Bring records, tiles and the registry into step (each join, and after a load).  The records say who is in
        which machine; a loaded cell that is no machine lets its people go; the registry and every loaded tile follow."""
        mgr = self.s.npcs
        w = self.s.world
        cands = []
        for nid, n in list(mgr.active.items()):
            if n.alive and n.d.get("breeder"):
                cands.append((nid, cell_of(n.d["breeder"])))
        held_here = {nid for nid, _ in cands}
        for nid, sm in list(mgr.index.items()):
            if not sm.get("breeder") or nid in held_here:
                continue
            if not sm.get("alive") or nid in mgr.active:
                sm.pop("breeder", None)
                continue
            cell = cell_of({"at": sm["breeder"]})
            cands.append((nid, cell))
        claimed = {}        # cell -> {"male": nid, "female": nid}
        for nid, cell in cands:
            if cell is None:
                self._let_go(nid, "gone")
                sm = mgr.index.get(nid)
                if sm is not None:
                    sm.pop("breeder", None)
                continue
            bid = w.get(*cell)
            if bid is not None and bid != B.BREEDER:
                self._let_go(nid, "gone")
                continue
            role = (mgr.active[nid].d["breeder"].get("role") if nid in mgr.active
                    else (mgr.load_record(nid) or {}).get("breeder", {}).get("role"))
            slot = "male" if role == "male" else "female"
            claimed.setdefault(cell, {})[slot] = nid
        for cell in claimed:
            if cell not in self.machines:
                self._register(cell)
            self.machines[cell]["male"] = claimed[cell].get("male")
            self.machines[cell]["female"] = claimed[cell].get("female")
        for cell, st in list(self.machines.items()):
            t = self.tile(cell, create=False)
            if t is not None and (t.get("male") != st["male"] or t.get("female") != st["female"]):
                self._set_tile(cell, self._bump(t, male=st["male"], female=st["female"]))

    def _let_go(self, nid, why):
        n = self.s.npcs.active.get(nid)
        if n is not None:
            if n.d.get("breeder"):
                self.release(n, why)
            else:
                sm = self.s.npcs.index.get(nid)
                if sm is not None:
                    sm.pop("breeder", None)
        else:
            self.release_record(nid, why)

    # ================================================================== the world: placing, chunks, removal
    def on_block_placed(self, x, y, z, bid, meta, actor):
        if bid != B.BREEDER:
            return
        try:
            t = self.tile((x, y, z))
            self._register((x, y, z), t)
        except Exception:
            errors.report("placing a breeder")

    def on_block_broken(self, x, y, z, bid, meta, tile, cause):
        if bid == B.BREEDER:
            self._lost.pop((x, y, z), None)

    def _on_block(self, x, y, z, bid, meta, cause):
        """A world listener: a machine set down is registered; a registered machine's cell changed to anything else
        lets its people go and owes its item unless break_block drops it."""
        try:
            if bid == B.BREEDER:
                if (x, y, z) not in self.machines:
                    t = self.s.world.get_tile(x, y, z)
                    self._register((x, y, z), t if t is not None and t.get("type") == "breeder" else None)
                return
            st = self.machines.get((x, y, z))
            if st is None:
                return
            self.machines.pop((x, y, z), None)
            w = self.s.world
            t = w.get_tile(x, y, z)
            if t is not None and t.get("type") == "breeder":
                w.set_tile(x, y, z, None)
            why = "broken" if (isinstance(cause, (tuple, list)) and cause and cause[0] == "player") else "gone"
            for slot in ("male", "female"):
                occ = st.get(slot)
                if not occ:
                    continue
                n = self.s.npcs.active.get(occ)
                if n is not None and n.d.get("breeder") and cell_of(n.d["breeder"]) == (x, y, z):
                    self.release(n, why)
                else:
                    self.release_record(occ, why, cell=(x, y, z))
            self._lost[(x, y, z)] = (self.s.tick_n, cause)
            self.pending.pop((x, y, z), None)
            self.bucket.pop((x, y, z), None)
            if self.menu_at == (x, y, z):
                self.menu_at = None
            self.s.app.broadcast({"t": "breeder_state", "pos": [x, y, z], "gone": True})
        except Exception:
            errors.report("a breeder's block changing")

    def _on_chunk(self, ch):
        try:
            tiles = [(i, t) for i, t in list(ch.tiles.items()) if isinstance(t, dict) and t.get("type") == "breeder"]
            if not tiles:
                return
            holders = self._holders()
            changed = False
            for i, t in tiles:
                col, y = divmod(i, CHUNK_H)
                x = ch.cx * 16 + (col >> 4)
                z = ch.cz * 16 + (col & 15)
                cell = (x, y, z)
                if ch.ids[i] != B.BREEDER:
                    ch.tiles.pop(i, None)
                    changed = True
                    continue
                who = holders.get(cell, {})
                nt = None
                if who.get("male") != t.get("male") or who.get("female") != t.get("female"):
                    nt = self._bump(t, male=who.get("male"), female=who.get("female"))
                if nt is not None:
                    ch.tiles[i] = nt
                    t = nt
                    changed = True
                self._register(cell, t)
            if changed:
                ch.dirty = True
                ch.touched = True
                ch.version += 1
        except Exception:
            errors.report("a chunk's breeders")

    def _holders(self):
        """Who the records say is in which machine: {cell: {"male": nid, "female": nid}} of the living."""
        out = {}
        mgr = self.s.npcs
        for nid, n in mgr.active.items():
            if n.alive and n.d.get("breeder"):
                c = cell_of(n.d["breeder"])
                if c is not None:
                    out.setdefault(c, {})[n.d["breeder"].get("role", "female")] = nid
        for nid, sm in mgr.index.items():
            at = sm.get("breeder")
            if not at or not sm.get("alive") or nid in mgr.active:
                continue
            c = cell_of({"at": at})
            if c is not None:
                out.setdefault(c, {})
        return out

    # ================================================================== putting someone in (the J capsule door)
    def place_from_capsule(self, conn, cell, nid=None):
        """J at the machine with a capsule chosen (Session._m_capsule op "breeder", creative only): that person into
        the slot their sex fits - the man into the canister, the woman into the frame.  The caller sends the canister."""
        try:
            return self._place_from_capsule(conn, cell, nid)
        except Exception:
            errors.report("putting someone into a breeder")
            return None

    def _place_from_capsule(self, conn, cell, nid):
        p = self.s.player
        mgr = self.s.npcs
        w = self.s.world
        x, y, z = (int(v) for v in cell)
        if w.get(x, y, z) != B.BREEDER:
            return None
        cell = (x, y, z)
        if not p.capsules:
            return self._notify(conn, "Your canister is empty: catch someone with J first.")
        if math.dist((x + 0.5, y, z + 0.5), p.pos) > PLACE_REACH:
            return self._notify(conn, "Too far away to reach the machine.")
        tile = self.tile(cell)
        if tile is None:
            return None
        entry = next((c for c in p.capsules if c.get("id") == nid), None) if nid else None
        entry = entry or p.capsules[-1]
        sm = mgr.index.get(entry.get("id"))
        if sm is None or not sm.get("alive"):
            if entry in p.capsules:
                p.capsules.remove(entry)
            return self._notify(conn, "Nobody in that capsule any more.")
        if (sm.get("age") or 0.0) < CHILD_AGE:
            return self._notify(conn, "The machine won't take a child.")
        sex = sm.get("sex")
        slot = "male" if sex == "m" else "female"
        if tile.get(slot):
            who = tile[slot]
            name = (mgr.index.get(who) or {}).get("name") or mgr.name_of(who)
            return self._notify(conn, "The %s already holds %s. (J on them takes them out.)" % (slot, name))
        n = self.enter(cell, entry, slot, by=p.id)
        if n is None:
            return self._notify(conn, "Couldn't bring them out here - try again.")
        if n.d.get("breeder"):
            self._notify(conn, "%s is in the %s. Right-click the machine for its controls." % (n.d.get("first", n.name), slot), "system")
        return n

    def enter(self, cell, entry, slot, by):
        """Bring the capsule's person out into the machine's slot.  All-or-nothing about where they end up: the moment
        activate() has brought them into the world they leave the capsule; if anything after that fails they are set
        down beside the machine - never in the world and the capsule both.  Returns the NPC, or None."""
        mgr = self.s.npcs
        p = self.s.player
        nid = entry["id"]
        sm = mgr.index[nid]
        x, y, z = cell
        tile = self.tile(cell)
        sm["state"] = "background"
        spot = self._slot_spot(cell, slot, tile)
        n = mgr.activate(nid, at=spot)
        if n is None:
            sm["state"] = "capsule"
            return None
        if entry in p.capsules:
            p.capsules.remove(entry)
        try:
            return self._take(n, cell, tile, slot, by)
        except Exception:
            errors.report("the breeder taking someone", who=nid)
            if not n.d.get("breeder"):
                self._set_down_plain(n, cell)
            return n

    def _take(self, n, cell, tile, slot, by, how="capsule"):
        mgr = self.s.npcs
        nid = n.id
        sm = mgr.index[nid]
        now = mgr.now()
        caught = n.d.pop("capsule", None) or {}
        rb = n.d.get("body") or {}
        for k in ("hunger", "thirst", "energy"):
            if k in rb:
                setattr(n.body, k, rb[k])
        for k, v in ((n.d.get("mind") or {}).get("needs") or {}).items():
            if k in n.mind.needs:
                n.mind.needs[k] = v
        n.body.unconscious = False
        n.body.collapsed = False
        n.body.consciousness = max(n.body.consciousness, 0.7)
        n.sleeping = False
        n.sitting = None
        spot = self._slot_spot(cell, slot, tile)
        stand = self._stand_cell(cell, slot, tile)
        d = {"at": list(stand), "cell": list(cell), "by": by, "t": round(now, 1), "how": how,
             "from": caught.get("from"), "town": caught.get("town"), "role": slot,
             "pos": [round(v, 3) for v in spot],
             "yaw": round(self._yaw_right(cell, tile) if slot == "female" else self._yaw(cell, tile), 3),
             "preg0": 0.0, "peak": 0.0, "flags": []}
        n.d["breeder"] = d
        n.yaw = d["yaw"]
        n.anim = "idle"
        self._pin(n, d)
        n.d["loc"] = {"kind": "street", "key": None}
        n.breed_rt = None
        # the machine, the index, the registry
        nt = self._bump(tile, **{slot: nid})
        nt["name"] = n.d.get("first")
        self._set_tile(cell, nt)
        st = self._register(cell, nt)
        st["by"], st["t"] = tile.get("by"), tile.get("t")
        sm["breeder"] = list(cell)
        sm["pinned"] = True
        sm["pos"] = [round(v, 3) for v in n.pos]
        sm["pos_valid"] = True
        sm.pop("exp", None)
        n.d.pop("exp", None)
        self.held_ids.add(nid)
        n.d["app_v"] = n.d.get("app_v", 0) + 1
        # what it does to them: the mind, the witnesses, the action - each on its own
        for what, fn in (("the machine's first moments", lambda: self._on_enter(n, by, slot, caught)),
                         ("witnesses", lambda: mgr.witness(n.pos, "kidnapping", by, nid)),
                         ("the action", lambda: self._start_action(n, list(cell)))):
            try:
                fn()
            except Exception:
                errors.report("the breeder: " + what, who=nid)
        self.s.app.broadcast({"t": "fx", "kind": "breeder_in", "id": nid, "at": list(cell),
                              "pos": [round(v, 2) for v in n.pos], "color": clean_cfg(tile.get("cfg"))[0]["color"]})
        return n

    def _on_enter(self, n, by, slot, caught):
        """The mind's first moments in the machine: she does not want to be here."""
        now = self.s.npcs.now()
        who = self.s.npcs.name_of(by) if by else "the machine"
        n.mind.feel("fear", 0.4, by, "locked in a machine by %s" % who, None, now)
        n.mind.feel("shame", 0.4, by, "held up in a machine for anyone to see", None, now)
        n.mind.remember(now, "captive", "%s put me in a machine - a Breeder - and it is running" % who, by,
                        [round(v) for v in n.pos], HUMILIATION, 0.9, tags=["captive", "breeder"])

    def _start_action(self, n, at, first=False):
        br = self.s.npcs.brains.get(n.id)
        if br is not None and n.d.get("breeder"):
            br.switch(A.BreederHeld(machine=list(at), first=bool(first)), self.s.npcs)

    def _set_down_plain(self, n, cell):
        """The machine never took them (an error on the way in): set down beside it like a capsule release."""
        try:
            mgr = self.s.npcs
            now = mgr.now()
            n.d.pop("breeder", None)
            n.pos = self._set_down_spot(cell, n.yaw, exclude=n)
            n.vel = [0.0, 0.0, 0.0]
            n.on_ground = True
            n.fall_start = None
            n.d["placed"] = {"t": now, "by": None, "how": "capsule", "from": (n.d.pop("capsule", None) or {}).get("from")}
            SIT.mark(n)
            sm = mgr.index.get(n.id)
            if sm is not None:
                sm.pop("breeder", None)
                sm.pop("pinned", None)
            self.held_ids.discard(n.id)
            br = mgr.brains.get(n.id)
            if br is not None:
                br.switch(A.Disoriented(dur=mgr.rng.uniform(8.0, 14.0)), mgr)
        except Exception:
            errors.report("setting someone down beside a breeder", who=n.id)

    # ================================================================== holding (the per-person update)
    def _rt(self, n, now):
        rt = getattr(n, "breed_rt", None)
        if rt is None:
            rt = n.breed_rt = {"mode": None, "sg": 0.0, "sa": 0.05, "fl": 0.0, "dz": 0.0, "ey": 1.0, "w": 0.0,
                               "raw": 0.0, "felt": 0.0, "acc": 0.0, "line_t": -1e9, "next_line": 4.0,
                               "cur": dict(FEMALE_POSE if n.d["breeder"].get("role") == "female" else MALE_POSE)}
        return rt

    def update_held(self, n, dt, gh, now):
        try:
            self._update_held(n, dt, now)
        except Exception:
            errors.report("someone held in a breeder", who=n.id)
            d = n.d.get("breeder")
            if d:
                self._pin(n, d)

    def _update_held(self, n, dt, now):
        mgr = self.s.npcs
        d = n.d["breeder"]
        if not sane_record(d, now):
            return self._drop_damaged(n)
        rt = self._rt(n, now)
        at = cell_of(d)
        if at is None:
            return self._drop_damaged(n)
        if self.s.world.get(*at) != B.BREEDER:
            return self.release(n, "gone")
        # the body: pinned, conscious, the mind going on (she is not in stasis - she feels all of it)
        self._pin(n, d)
        n.body.unconscious = False
        n.body.consciousness = max(n.body.consciousness, 0.7)
        n.sleeping = False
        n.sitting = None
        n.anim = "idle"
        # the pregnancy clock (the woman only): it runs on the machine's Fertility Time
        if d.get("role") == "female":
            bp = n.body.pregnant
            if bp and bp.get("t0") is not None and bp.get("due") and bp["due"] > bp["t0"]:
                n.preg = clamp((now - bp["t0"]) / (bp["due"] - bp["t0"]))
                if now >= bp["due"]:
                    mgr.birth_q.append({"mother": n.id, "father": bp.get("father"), "t": now})
                    n.body.pregnant = None
                    self._on_birth(n, now)
            else:
                n.preg = 0.0
        else:
            n.preg = 0.0
        # the mind
        try:
            n.mind.decay(dt)
            if int(now) % 5 == 0 and int(now - dt) % 5 != 0:
                flags = mgr._need_ctx(n)
                flags.update(threat=True, ordered=True, sitting=False, sleeping=False, private=False, leisure=False,
                             working=False, cold=False, wet=False)
                n.mind.tick_needs(5 * self.s.clock.scale / 50.0, flags)
                n.mind.intents.tick(now, 5 * self.s.clock.scale / 50.0)
            if now >= n.next_perceive:
                n.next_perceive = now + SIT.perceive_mod(n)[2]
                mgr._perceive(n, now)
                try:
                    SIT.update(mgr, n, now)
                except Exception:
                    errors.report("situation awareness", who=n.id)
                last = getattr(n, "soc_last", now)
                n.soc_last = now
                SOCIETY.update_company(mgr, n, max(0.0, min(5.0, now - last)))
            if n.body.sensations:
                sens, n.body.sensations = n.body.sensations, []
                for ev in sens:
                    mgr._feel(n, ev, now)
            rt["acc"] += dt
            if rt["acc"] >= 1.0:
                rt["acc"] = 0.0
                self._feel_tick(n, rt, now)
            br = mgr.brains.get(n.id)
            if br is not None and not n.body.unconscious:
                if now >= n.next_think or br.interrupt:
                    n.next_think = now + mgr.rng.uniform(1.2, 2.5)
                    br.decide(mgr, force=bool(br.interrupt))
                    br.interrupt = None
                if not isinstance(br.current, A.BreederHeld) and n.d.get("breeder"):
                    self._start_action(n, list(at))
                br.step(mgr, dt)
            n.expression = n.mind.expression()
        finally:
            if n.d.get("breeder") is d:
                self._pin(n, d)
        if n.speech and now - n.speech_t > 6:
            n.speech = None

    def _feel_tick(self, n, rt, now):
        """Once a second: the machine's steady hum of dread, and the words when they come."""
        mgr = self.s.npcs
        if n.d["breeder"].get("role") != "female":
            return
        rt["felt"] = pain_for(self._cfg_of(n)["fertility"])
        if rt["felt"] > n.d["breeder"].get("peak", 0.0):
            n.d["breeder"]["peak"] = round(rt["felt"], 3)
        if now - rt.get("line_t", -1e9) >= rt.get("next_line", 4.0) and not n.speech:
            rt["line_t"] = now
            rt["next_line"] = mgr.rng.uniform(6.0, 14.0)
            mgr.say(n, self._line(n, rt))

    def _line(self, n, rt):
        mgr = self.s.npcs
        pool = ["Please, let me out of this thing.", "I did not agree to this.", "It's looking at me like I'm an animal.",
                "I can feel it working.", "This is undignified.", "When does it stop?", "Don't just stand there, turn it off.",
                "I'm not a broodmare.", "Someone help me, please."]
        return mgr.rng.choice(pool)

    def _cfg_of(self, n):
        d = n.d.get("breeder") or {}
        cell = cell_of(d)
        t = self.tile(cell, create=False) if cell else None
        return clean_cfg((t or {}).get("cfg"))[0]

    def _on_birth(self, n, now):
        """The machine's woman has just given birth (the real _birth runs from birth_q).  The frame holds her through
        it; the cycle's step() moves to the pause phase."""
        cell = cell_of(n.d["breeder"])
        self.s.app.broadcast({"t": "fx", "kind": "breeder_birth", "id": n.id, "at": list(cell or [0, 0, 0]),
                              "pos": [round(v, 2) for v in n.pos], "color": self._cfg_of(n)["color"]})
        try:
            n.body.sense("pelvis", "pain", pain_for(self._cfg_of(n)["fertility"]), source=self.s.player.id, data={"birth": True})
        except Exception:
            errors.report("the breeder: a birth", who=n.id)

    def _pin(self, n, d):
        pos = d.get("pos")
        if not pos:
            return
        n.pos = [pos[0], pos[1], pos[2]]
        # the machine holds them facing its front (the Display Stand pins its own held yaw the same way, display.py);
        # without this her conscious mind turns her in the frame.  The woman in the frame faces the machine's right -
        # her back to the male at the centre - so hers is recomputed from the machine (old records keep the old yaw)
        if d.get("role") == "female":
            cell = cell_of(d)
            if cell is not None:
                n.yaw = self._yaw_right(cell)
        else:
            n.yaw = d.get("yaw", n.yaw)
        n.vel = [0.0, 0.0, 0.0]
        n.on_ground = True
        n.fall_start = None
        n.crouch = n.duck = False
        n.sitting = None
        n.sleeping = False

    def _drop_damaged(self, n):
        try:
            self._let_go_common(n, n.d.get("breeder") or {}, "gone")
        except Exception:
            errors.report("letting go of a damaged breeder record", who=n.id)
            n.d.pop("breeder", None)
            self.held_ids.discard(n.id)
        n.breed_rt = None
        n.pose = None
        br = self.s.npcs.brains.get(n.id)
        if br is not None and isinstance(br.current, A.BreederHeld):
            br.finish(self.s.npcs, interrupted=True)
        try:
            self.s.npcs.sync_record(n)
        except Exception:
            errors.report("letting go of a damaged breeder record", who=n.id)
        return None

    # ================================================================== the cycle (the machine's own step)
    def step(self, dt):
        try:
            self._step(dt)
        except Exception:
            errors.report("the breeders")

    def _step(self, dt):
        mgr = self.s.npcs
        tt = self._tt()
        # settings waiting behind the rate limit
        if self.pending and tt - self._tp >= 0.1:
            self._tp = tt
            for cell, pend in list(self.pending.items()):
                self.pending.pop(cell, None)
                try:
                    self._apply_cfg(cell, pend["patch"], pend["final"], pend.get("by"))
                except Exception:
                    errors.report("a breeder's settings")
        # machines removed without break_block: their item is owed
        if self._lost:
            for cell, (tick, cause) in list(self._lost.items()):
                if tick >= self.s.tick_n:
                    continue
                self._lost.pop(cell, None)
                if not untracked(cause):
                    self.s.entities.drop(I.make("b:breeder"), (cell[0] + 0.5, cell[1] + 0.3, cell[2] + 0.5))
        # the cycle: every machine that is running, has both a man and a woman, and is an adult pair
        if not self.machines:
            return
        for cell, st in list(self.machines.items()):
            try:
                self._cycle(cell, st, tt)
            except Exception:
                errors.report("a breeder's cycle")

    def _cycle(self, cell, st, tt):
        cfg = clean_cfg(st.get("cfg"))[0]
        if not cfg.get("running"):
            st["phase"] = "idle"
            return
        male, female = st.get("male"), st.get("female")
        if not male or not female:
            st["phase"] = "idle"
            return
        m = self.s.npcs.active.get(male)
        f = self.s.npcs.active.get(female)
        if m is None or f is None or not m.alive or not f.alive:
            st["phase"] = "idle"
            return
        if m.sex != "m" or f.sex != "f":
            st["phase"] = "idle"
            return
        phase = st.get("phase", "idle")
        if phase == "idle":
            self._begin_impregnate(cell, st, m, f)
            return
        if phase == "impregnate":
            if tt >= st.get("phase_t", 0.0):
                self._impregnate(cell, st, m, f)
            return
        if phase == "pregnant":
            # the woman's own update drives the pregnancy clock and fires the birth; we watch for it
            if f.body.pregnant is None and getattr(f, "preg", 0.0) <= 0.0:
                st["phase"] = "birth"
                st["phase_t"] = self._tt() + BIRTH_S
            return
        if phase == "birth":
            if tt >= st.get("phase_t", 0.0):
                st["phase"] = "pause"
                st["phase_t"] = self._tt() + cfg["pause"]
            return
        if phase == "pause":
            if tt >= st.get("phase_t", 0.0):
                st["cycles"] = int(st.get("cycles", 0)) + 1
                self._begin_impregnate(cell, st, m, f)
            return

    def _begin_impregnate(self, cell, st, m, f):
        st["phase"] = "impregnate"
        st["phase_t"] = self._tt() + IMPREGNATE_S
        self.s.app.broadcast({"t": "fx", "kind": "breeder_act", "id": f.id, "at": list(cell),
                              "pos": [round(v, 2) for v in f.pos], "color": clean_cfg(st.get("cfg"))[0]["color"]})
        try:
            pain = pain_for(clean_cfg(st.get("cfg"))[0]["fertility"])
            f.body.sense("pelvis", "pain", pain, source=m.id, data={"breeder": True})
            f.mind.feel("shame", 0.3, m.id, "the machine is using me", None, self.s.npcs.now())
        except Exception:
            errors.report("the breeder: the act", who=f.id)

    def _impregnate(self, cell, st, m, f):
        """The act is done: she is set pregnant using him as the other parent, with the remaining time the Fertility
        Time (the real mechanics: body.pregnant = {father, t0, due})."""
        cfg = clean_cfg(st.get("cfg"))[0]
        now = self.s.npcs.now()
        fert = float(cfg["fertility"])
        f.body.pregnant = {"father": m.id, "t0": round(now, 1), "due": round(now + fert, 1)}
        f.preg = 0.0
        sm = self.s.npcs.index.get(f.id)
        if sm is not None:
            sm["preg"] = f.body.pregnant
        st["phase"] = "pregnant"
        st["phase_t"] = 0.0
        try:
            f.mind.remember(now, "breeder", "the machine made me carry %s's child" % self.s.npcs.name_of(m.id), m.id,
                            [round(v) for v in f.pos], ENTRAPMENT, 0.85, tags=["breeder", "family"])
        except Exception:
            errors.report("the breeder: the memory", who=f.id)

    # ================================================================== the snapshot block (the woman's pose)
    def snap(self, n):
        """The pose block for a held woman (NPCManager.snapshots): the frame's fixed pose, her live state.  The man
        stands normally (no pose block)."""
        d = n.d.get("breeder") or {}
        rt = getattr(n, "breed_rt", None) or {}
        cur = rt.get("cur") or dict(FEMALE_POSE)
        return {"at": list(d.get("at") or [0, 0, 0]), "m": rt.get("mode") or "ashamed", "st": round(rt.get("felt", 0.0), 3),
                "sg": round(rt.get("sg", 0.0), 3), "sa": round(rt.get("sa", 0.05), 3), "fl": round(rt.get("fl", 0.0), 3),
                "dz": round(rt.get("dz", 0.0), 3), "ey": round(rt.get("ey", 1.0), 3), "w": round(rt.get("w", 0.0), 3),
                "v": 0, "cur": [cur["arm"], cur["leg"], cur["hip"], cur["tilt"]],
                "fr": round(n.mind.emotions.get("fear", 0.0), 3), "sj": 0.0}

    # ================================================================== letting go
    def _let_go_common(self, n, d, why, by=None):
        mgr = self.s.npcs
        now = mgr.now()
        n.d.pop("breeder", None)
        cell = cell_of(d)
        if cell is not None:
            w = self.s.world
            if w.get(*cell) == B.BREEDER:
                t = w.get_tile(*cell)
                if t is not None and t.get("type") == "breeder" and t.get(d.get("role")) == n.id:
                    self._set_tile(cell, self._bump(t, **{d.get("role"): None}))
            st = self.machines.get(cell)
            if st is not None and st.get(d.get("role")) == n.id:
                st[d.get("role")] = None
        sm = mgr.index.get(n.id)
        if sm is not None:
            sm.pop("breeder", None)
            sm.pop("pinned", None)
        self.held_ids.discard(n.id)
        # the pregnancy picks up exactly where it was (it never paused in the machine, but be safe)
        bp = n.body.pregnant
        if bp and bp.get("t0") is not None and bp.get("due"):
            if sm is not None:
                sm["preg"] = bp
        rt = getattr(n, "breed_rt", None)
        if rt:
            pass
        return cell

    def release(self, n, why, by=None, conn=None):
        """Let an active person go: why "menu" (the panel), "broken" (the machine broke), "gone" (removed some other
        way), "admin".  They are set down beside the machine, awake, and react."""
        d = n.d.get("breeder")
        if not d:
            return False
        cell = cell_of(d)
        if cell is None:
            self._drop_damaged(n)
            return True
        mgr = self.s.npcs
        now = mgr.now()
        try:
            self._let_go_common(n, d, why, by)
        except Exception:
            errors.report("the breeder letting go", who=n.id)
            n.d.pop("breeder", None)
            self.held_ids.discard(n.id)
        try:
            n.pos = self._set_down_spot(cell, n.yaw, exclude=n)
        except Exception:
            errors.report("the breeder setting someone down", who=n.id)
            n.pos = [cell[0] + 0.5, cell[1] + 0.01, cell[2] + 0.5]
        n.vel = [0.0, 0.0, 0.0]
        n.on_ground = True
        n.fall_start = None
        n.body.unconscious = False
        n.body.consciousness = max(n.body.consciousness, 0.6)
        n.sleeping = False
        n.sitting = None
        n.pose = None
        n.anim = "idle"
        try:
            br = mgr.brains.get(n.id)
            if br is not None and br.current is not None:
                br.finish(mgr, interrupted=True)
            n.d["placed"] = {"t": now, "by": d.get("by"), "how": "breeder", "from": d.get("from")}
            SIT.mark(n)
            n.d["loc"] = {"kind": "street", "key": None}
            mgr.sync_record(n)
        except Exception:
            errors.report("the breeder letting go", who=n.id)
        try:
            self._on_release(n, why, by, now)
        except Exception:
            errors.report("the breeder: after release", who=n.id)
        self.s.app.broadcast({"t": "fx", "kind": "breeder_out", "id": n.id, "at": list(cell),
                              "pos": [round(v, 2) for v in n.pos], "color": self._cfg_of_cell(cell), "why": why})
        first = n.d.get("first") or n.name
        if why == "menu":
            self._notify(conn, "You let %s down." % first, "system")
        elif why == "broken":
            self._notify(conn, "The machine breaks - %s drops free." % first, "system")
        return True

    def _on_release(self, n, why, by, now):
        mgr = self.s.npcs
        try:
            n.mind.feel("relief", 0.5, by, "out of that machine at last", None, now)
            n.mind.feel("shame", 0.2, by, "what it did to me", None, now)
        except Exception:
            errors.report("the breeder: release feelings", who=n.id)

    def release_record(self, nid, why, cell=None):
        mgr = self.s.npcs
        if nid in mgr.active:
            n = mgr.active[nid]
            if n.d.get("breeder") and (cell is None or cell_of(n.d["breeder"]) == tuple(int(v) for v in cell)):
                return self.release(n, why)
            return False
        try:
            sm = mgr.index.get(nid)
            rec = mgr.load_record(nid)
            d = (rec or {}).get("breeder")
            if not d:
                if sm is not None:
                    sm.pop("breeder", None)
                    sm.pop("pinned", None)
                return False
            now = mgr.now()
            ok = sane_record(d, now)
            if cell is not None and (not ok or cell_of(d) != tuple(int(v) for v in cell)):
                return False
            n = NPC(rec)
            at = self._let_go_common(n, d, why, None)
            n.d.pop("ctx", None)
            if at is not None:
                loaded = self.s.world.get(*at) is not None
                n.pos = self._set_down_spot(at, n.yaw) if loaded else [at[0] + 0.5, at[1] + 0.01, at[2] + 0.5]
                n.d["placed"] = {"t": now, "by": d.get("by"), "how": "breeder", "from": d.get("from")}
                n.d["loc"] = {"kind": "street", "key": None}
                n.mind.remember(now, "captive", "a machine held me and used me", d.get("by"), [round(v) for v in n.pos],
                                HUMILIATION, 0.9, tags=["captive", "breeder"])
            n.state = "background"
            mgr._write(n.to_json())
            if sm is not None:
                sm["pos"] = [round(v, 3) for v in n.pos]
                sm["pos_valid"] = True
                sm["loc"] = {"kind": "street", "key": None}
                sm.pop("resume", None)
                mgr._note_loose(nid, sm["pos"])
            return True
        except Exception:
            errors.report("letting go of someone held in a breeder while away", who=nid)
            return False

    def _set_down_spot(self, at, yaw, exclude=None):
        """Where someone let go is set down: a standable cell round the machine, the one nearest the point 1.2 m out the
        way they face - the machine's own cell only if nothing else."""
        w = self.s.world
        mgr = self.s.npcs
        x, y, z = (int(v) for v in at)
        fx, fz = x + 0.5 - math.sin(yaw) * 1.2, z + 0.5 - math.cos(yaw) * 1.2

        def taken(c):
            for o in mgr.active.values():
                if o is exclude or not o.alive or o.d.get("breeder"):
                    continue
                if abs(o.pos[0] - (c[0] + 0.5)) < 0.8 and abs(o.pos[2] - (c[2] + 0.5)) < 0.8 and o.pos[1] - 0.1 < c[1] + 1 \
                        and o.pos[1] + 1.8 > c[1]:
                    return True
            return False
        for r in (1, 2):
            best = None
            for dy in (0, 1, -1):
                for dx in range(-r, r + 1):
                    for dz in range(-r, r + 1):
                        if max(abs(dx), abs(dz)) != r:
                            continue
                        c = (x + dx, y + dy, z + dz)
                        ok = nav.node_ok(w, *c)
                        if not ok or ok[1] < nav.STAND_H or taken(c):
                            continue
                        dd = (c[0] + 0.5 - fx) ** 2 + (c[2] + 0.5 - fz) ** 2 + abs(dy) * 0.5
                        if best is None or dd < best[0]:
                            best = (dd, c, ok[0])
            if best is not None:
                c = best[1]
                return [c[0] + 0.5, best[2] + 0.01, c[2] + 0.5]
        return [x + 0.5, y + 0.01, z + 0.5]

    def _cfg_of_cell(self, cell):
        t = self.tile(cell, create=False)
        return clean_cfg((t or {}).get("cfg"))[0]["color"]

    # ================================================================== the panel
    def open_menu(self, conn, x, y, z):
        """Right-click (E, X) on the machine: the control panel."""
        try:
            cell = (int(x), int(y), int(z))
            tile = self.tile(cell)
            if tile is None:
                return
            mgr = self.s.npcs
            p = self.s.player
            m = self._state_msg(cell, tile)
            m["t"] = "breeder_open"
            m["creative"] = p.gamemode == "creative"
            m["can_release"] = bool(tile.get("male") or tile.get("female"))
            self.s.send(conn, m)
            self.menu_at = cell
        except Exception:
            errors.report("opening a breeder's panel")

    def on_message(self, conn, msg):
        t = msg.get("t")
        if t not in MSGS:
            return False
        try:
            if self.s.player.body.alive:
                self._message(conn, t, msg)
        except Exception:
            errors.report("a %s message" % t)
        return True

    def _message(self, conn, t, msg):
        p = self.s.player
        mgr = self.s.npcs
        if t == "breeder_close":
            self.menu_at = None
            return
        cell = self._cell(msg)
        if cell is None or not self.is_breeder(cell) or not self._reach(cell):
            return
        if t == "breeder_cfg":
            patch = msg.get("cfg")
            if not isinstance(patch, dict) or len(patch) > 16:
                return
            final = bool(msg.get("final"))
            tt = self._tt()
            b = self.bucket.get(cell)
            if b is None:
                b = self.bucket[cell] = [BUCKET_BURST, tt]
            b[0] = min(BUCKET_BURST, b[0] + (tt - b[1]) * BUCKET_RATE)
            b[1] = tt
            pend = self.pending.get(cell)
            if b[0] >= 1.0 and pend is None:
                b[0] -= 1.0
                self._apply_cfg(cell, patch, final, p.id)
            else:
                if pend is None:
                    pend = self.pending[cell] = {"patch": {}, "final": False, "by": p.id}
                pend["patch"].update({k: patch[k] for k in PANEL_KEYS if k in patch})
                pend["final"] = pend["final"] or final
            return
        if t == "breeder_run":
            # the panel's "Run cycle now": start the cycle at once (needs both a man and a woman)
            st = self.machines.get(cell)
            if st is None:
                return
            cfg = clean_cfg(st.get("cfg"))[0]
            m = mgr.active.get(st.get("male"))
            f = mgr.active.get(st.get("female"))
            if not (cfg.get("running") and m and f and m.alive and f.alive and m.sex == "m" and f.sex == "f"):
                return self._notify(conn, "It needs a man in the canister and a woman in the frame, and to be switched on.")
            self._begin_impregnate(cell, st, m, f)
            self._broadcast_state(cell)
            return
        if t == "breeder_release":
            tile = self.tile(cell)
            if tile is None:
                return
            slot = msg.get("slot")
            occ = tile.get(slot) if slot in ("male", "female") else None
            if not occ:
                return self._notify(conn, "Nobody is in that slot.")
            n = mgr.active.get(occ)
            if n is not None and n.d.get("breeder"):
                return self.release(n, "menu", by=p.id, conn=conn)
            return self.release_record(occ, "menu", cell=cell)

    def _reach(self, cell, r=MENU_REACH):
        return self.s._reach_ok(cell[0], cell[1], cell[2], r)

    def _apply_cfg(self, cell, patch, final, by=None):
        tile = self.tile(cell)
        if tile is None:
            return False
        old = clean_cfg(tile.get("cfg"))[0]
        cfg, changed = clean_cfg(patch, base=old)
        if not changed:
            return False
        self._set_tile(cell, self._bump(tile, cfg=cfg))
        return True

    # ================================================================== joining
    def on_join(self, conn):
        try:
            self.check()
        except Exception:
            errors.report("checking the breeders")
        p = self.s.player
        if getattr(p, "granted_breeder", False):
            p.granted_breeder = False
            self.s.send(conn, {"t": "notify", "kind": "system", "text": "A new device has turned up in your pack: a Breeder."})
