"""The Calling Carillon (docs/hollow-kinds/carillon.md; WP-D3.4): a stub.  Its row, kspec/carillon.py, is not live, so
no hive builds one; this module only registers the bones every kind starts from, so that the devices and the registry
name the same kinds.  The package writes the kind here and sets its row live."""
from .dev_basic import from_spec
from .devices import Kind, register


@register
@from_spec
class Carillon(Kind):
    kind = "carillon"
