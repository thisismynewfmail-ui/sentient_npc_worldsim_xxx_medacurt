"""The browser's own modules, copied to a folder where Node.js can run them (shared by the tests that do)."""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THREE = os.path.join(ROOT, "web", "lib", "three.module.min.js").replace("\\", "/")


def mjs(txt):
    """A module's imports of its neighbours, pointed at the copies ending in .mjs."""
    return re.sub(r"\b(from|import) '(\.\.?/(?:[a-z_]+/)*[a-z_0-9]+)\.js'", r"\1 '\2.mjs'", txt)


def top(tmp):
    """Every module lying in web/js itself, as .mjs files in tmp."""
    src = os.path.join(ROOT, "web", "js")
    for fn in sorted(os.listdir(src)):
        if fn.endswith(".js"):
            with open(os.path.join(src, fn), "r", encoding="utf-8") as f:
                txt = mjs(f.read())
            with open(os.path.join(tmp, fn[:-3] + ".mjs"), "w", encoding="utf-8") as f:
                f.write(txt.replace("from 'three'", "from 'file://%s'" % THREE))


def folder(tmp, sub="kit"):
    """One of web/js's folders (the furniture and buildings' models unless said otherwise) as .mjs files in tmp/<sub>."""
    src = os.path.join(ROOT, "web", "js", sub)
    os.makedirs(os.path.join(tmp, sub), exist_ok=True)
    for fn in sorted(os.listdir(src)):
        if fn.endswith(".js"):
            with open(os.path.join(src, fn), "r", encoding="utf-8") as f:
                txt = mjs(f.read())
            with open(os.path.join(tmp, sub, fn[:-3] + ".mjs"), "w", encoding="utf-8") as f:
                f.write(txt.replace("from 'three'", "from 'file://%s'" % THREE))
