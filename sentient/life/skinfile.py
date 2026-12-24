"""Skin files: a figure painted on one sheet of 64 x 64 (or 64 x 32, or either at a finer grain), in the layout everybody knows.

The browser takes one apart into what it shows - skin, eyes, hair, an outfit and the layer over it - and puts that on a body of ours
(web/js/folk/suit.js); here they are only kept, by what is in them: <data>/skins/<sha1>.png.  Whoever wears one is of the form it was
painted for, in their genes (wear): narrow arms are the thin-skinned form, broad ones the classic, and their children have it from them.
"""
import base64
import binascii
import hashlib
import os
import re
import struct

MOST = 400 * 1024
_ID = re.compile(r"^[0-9a-f]{40}$")


def store(data_dir, b64):
    """A file as the browser sends it (base64) -> its id.  ValueError: it is no skin."""
    try:
        raw = base64.b64decode(str(b64 or "").split(",", 1)[-1], validate=True)
    except (binascii.Error, ValueError):
        raise ValueError("That is not a picture.")
    if len(raw) > MOST or len(raw) < 60 or raw[:8] != b"\x89PNG\r\n\x1a\n" or raw[12:16] != b"IHDR":
        raise ValueError("A skin is a small PNG file.")
    w, h = struct.unpack(">II", raw[16:24])
    if w not in (64, 128, 256) or h not in (w, w // 2):
        raise ValueError("A skin is 64 x 64 or 64 x 32 pixels; this is %d x %d." % (w, h))
    k = hashlib.sha1(raw).hexdigest()
    d = os.path.join(data_dir, "skins")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, k + ".png")
    if not os.path.exists(p):
        with open(p + ".new", "wb") as f:
            f.write(raw)
        os.replace(p + ".new", p)
    return k


def read(data_dir, k):
    k = str(k or "")
    p = os.path.join(data_dir, "skins", k + ".png")
    if not _ID.match(k) or not os.path.isfile(p):
        return None
    with open(p, "rb") as f:
        return f.read()


def wear(n, k, slim=None):
    """Somebody is given a skin file to look like (None: their own looks again) - and, with one, the form it is made for, in their genes."""
    if k is not None and not _ID.match(str(k)):
        return False
    if k:
        n.d["skinfile"] = k
        L = n.genome.loci
        for name, narrow, broad in (("fine0", 0.6, -0.4), ("fine1", 0.6, -0.4), ("frame0", 0.16, -0.35), ("frame1", 0.16, -0.35)):
            if slim is not None and name in L:
                L[name] = [narrow if slim else broad] * 2
        if slim:
            for name in ("fat0", "fat1", "fat2"):
                L[name] = [min(0.1, v) if v is not None else v for v in L.get(name, [0.0, 0.0])]
        elif slim is not None:
            for i in range(4):
                L["build%d" % i] = [min(0.05, v) if v is not None else v for v in L.get("build%d" % i, [0.0, 0.0])]
        n.d["genome"] = n.genome.to_json()
        n.refresh_phenotype()
    else:
        n.d.pop("skinfile", None)
    n.d["app_v"] = n.d.get("app_v", 0) + 1
    return True
