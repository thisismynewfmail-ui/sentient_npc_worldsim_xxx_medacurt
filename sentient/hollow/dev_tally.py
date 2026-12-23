"""The Tally Spindle (docs/hollow-kinds/tally.md; WP-D3.2): a stub.  Its row, kspec/tally.py, is not live, so no hive
builds one; this module only registers the bones every kind starts from, so that the devices and the registry name
the same kinds.  The package writes the kind here and sets its row live."""
from .dev_basic import from_spec
from .devices import Kind, register


@register
@from_spec
class Tally(Kind):
    kind = "tally"
