"""The generation-4 architect (docs/generation4.md): StructureEngine's bones, its own skin and rooms."""
from ...world import blocks as B, kit as K
from ..blueprint import PH_FURNISH, PH_INTERIOR, PH_OPEN, PH_WALL
from ..structures import features as F3
from ..structures.engine import StructureEngine
from . import facade, interior, roofs4

b = B.bid
# features of generation 3 that facade.py and roofs4.py build in their own way now
OWN = {"sign", "lamps", "awning", "flower_boxes", "porch", "portico", "colonnade", "balconies", "chimney", "banners", "neon_blade", "paper_lanterns", "noren", "kawara_canopy",
       "rune_lamps", "timber"}


class Engine4(StructureEngine):
    plain = False

    def build(self):
        bp = self.bp
        self._choose_massing()
        self._shell()
        self._junctions()
        self._place_stairs()
        bp.phase = PH_OPEN
        self._court()
        self._main_door()
        bp.phase = PH_WALL
        self.style.shell_details(self)
        bp.phase = PH_OPEN
        facade.windows(self)
        self._main_door()                          # (the plinth and the panes keep clear of it)
        roofs4.roofs(self)
        if self.cult == "ashen":
            bp.phase = PH_WALL
            self.style.patch(self)
        bp.phase = PH_INTERIOR
        self._rooms()
        bp.phase = PH_FURNISH
        for feat in self.arch.features:
            fn = F3.FEATURES.get(feat)
            if fn and feat not in OWN:
                fn(self)
        facade.dress(self)
        roofs4.furnish_roofs(self)
        bp.phase = PH_FURNISH
        interior.furnish(self)
        if not self.plain:
            facade.clutter(self)
        if self.wear > 0.2:
            self.style.weather(self)
        roofs4.turn_stairs(bp)
        self._finish()
        bp.meta["gen"] = 4
        bp.meta["scheme"] = [self.scheme["dye"], self.scheme["trim"]]
        return bp

    def portico_h(self):
        """How high columns stand before the front (0: none do)."""
        return (getattr(self, "portico", None) or (0, 0, 0))[2]

    def _windows(self):
        """(facade.windows does this)"""

    def _roofs(self):
        """(roofs4.roofs does this)"""
