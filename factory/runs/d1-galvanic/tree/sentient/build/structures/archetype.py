"""Archetypes: what a kind of building is (generation 3).

An archetype says what a building is FOR and how it is organised, never what it looks like - its culture's design
language (style.py) decides that.  A guard station is a front desk with the guard post, holding cells behind bars, an
armoury and a briefing room, bunks upstairs, a flag and lamps at the door; in the Neon Prefectures it is a koban under a
kawara eave with a red lamp, among the Aurelians a colonnaded watch-house, in the Meridian a glass-and-concrete precinct.

Fields
  id, label            key and the default name (labels: per culture, e.g. {"meridian": "Police Station"})
  kind                 the legacy building kind every system of the simulation understands (house, shop, guardhouse,
                       townhall, apartment, ...): homes, stores and services keep working unchanged
  role                 home | shop | craft | civic | temple | industry | tower | hall | open - picks roofs and finishes
  store, stations      the store it is (city_engine.STORES key) and its profession blocks (first = the owner's trade)
  rooms                {0: ground floor rooms, 1: first floor, "up": every floor above} - room kinds of rooms.py
  massing              massing kinds it may take, in preference order (the culture reorders them)
  floors               {tier: (lo, hi)} or (lo, hi); None: the culture's palette
  tall                 a single tall storey (halls, naves, barns, gyms, factories): True for the main wing, "all" for all
  features             exterior features (style.feature names) it always gets
  size, min_size       ((w lo, w hi), (d lo, d hi)) the planner prefers; the smallest lot it can stand on
  districts            where the planner puts it; tech (lo, hi) the technology window; cultures / exclude
  residents            people living there (int, or (lo, hi)); inn_beds: beds for guests
  builder              megastructures (stadium, castle, biodome, grand_arch, sky_needle): the builder of megas3.py that
                       raises it instead of the massing grammar
"""


class Archetype:
    __slots__ = ("id", "label", "labels", "kind", "role", "store", "stations", "public", "residents", "floors", "massing",
                 "massing_opts", "rooms", "filler", "tall", "features", "size", "min_size", "districts", "tech", "cultures",
                 "exclude", "era_no", "single_room", "inn_beds", "max_floors", "weight", "tags", "group", "units", "builder")

    def __init__(self, id, label, kind, role, store=None, stations=(), public=None, residents=None, floors=None,
                 massing=("rect",), massing_opts=None, rooms=None, filler=None, tall=False, features=(), size=None,
                 min_size=(7, 7), districts=("residential",), tech=(0.0, 1.0), cultures=None, exclude=(), era_no=(),
                 labels=None, single_room=False, inn_beds=0, max_floors=6, weight=1.0, tags=(), group=None, units=False,
                 builder=None):
        self.id = id
        self.label = label
        self.labels = dict(labels or {})
        self.kind = kind
        self.role = role
        self.store = store
        self.stations = list(stations)
        self.public = bool(public) if public is not None else role not in ("home",)
        self.residents = residents
        self.floors = floors
        self.massing = tuple(massing)
        self.massing_opts = dict(massing_opts or {})
        self.rooms = dict(rooms or {0: ["living"]})
        self.filler = list(filler or [])
        self.tall = tall
        self.features = tuple(features)
        self.size = size or ((min_size[0], min_size[0] + 4), (min_size[1], min_size[1] + 3))
        self.min_size = tuple(min_size)
        self.districts = tuple(districts)
        self.tech = tuple(tech)
        self.cultures = set(cultures) if cultures else None
        self.exclude = set(exclude)
        self.era_no = set(era_no)
        self.single_room = single_room
        self.inn_beds = inn_beds
        self.max_floors = max_floors
        self.weight = weight
        self.tags = set(tags)
        self.group = group or role
        self.units = units                 # flats: every upper floor is a corridor with homes of their own off it
        self.builder = builder             # a megastructure with a builder of its own (megas3.py), not the massing grammar

    # -------------------------------------------------------------------------------------------------------------
    def allowed(self, culture, tech=0.5, era=None):
        if self.cultures is not None and culture not in self.cultures:
            return False
        if culture in self.exclude:
            return False
        if era and era in self.era_no:
            return False
        return True

    def in_tech(self, tech):
        return self.tech[0] <= tech <= self.tech[1]

    def label_for(self, culture, tech=0.5):
        v = self.labels.get(culture)
        if v is None and tech >= 0.72:
            v = self.labels.get("modern")
        if v is None and tech < 0.3:
            v = self.labels.get("old")
        return v or self.label

    def default_residents(self):
        r = self.residents
        if r is None:
            return 2 if self.role == "home" else (1 if self.role in ("shop", "craft") else 0)
        if isinstance(r, (tuple, list)):
            return int(round((r[0] + r[1]) / 2.0))
        return int(r)

    def floors_for(self, tier, tech, culture, palette_floors=(1, 2)):
        f = self.floors
        if f is None:
            lo, hi = palette_floors
        elif isinstance(f, dict):
            lo, hi = f.get(tier, f.get("default", palette_floors))
        else:
            lo, hi = f
        lo, hi = int(lo), int(hi)
        return max(1, min(lo, hi)), max(1, hi)

    def rooms_for(self, k, eng=None):
        r = self.rooms.get(k)
        if r is None:
            r = self.rooms.get("up") if k > 0 else None
        if r is None:
            r = self.rooms.get(1) if k > 1 else None
        return list(r or [])

    def filler_for(self, k, j, eng=None):
        if self.filler:
            return self.filler[(k + j) % len(self.filler)]
        if self.role == "home":
            return ("living", "bedroom", "storage")[(k + j) % 3] if k == 0 else ("bedroom", "bath", "bedroom")[(k + j) % 3]
        if self.role in ("shop", "craft"):
            return "storage" if k == 0 else ("bedroom", "living")[(j) % 2]
        if self.role in ("industry",):
            return "warehouse"
        if self.role in ("temple",):
            return "chapel"
        return ("office", "archive", "lounge")[(k + j) % 3]

    def __repr__(self):
        return "Archetype(%s)" % self.id
