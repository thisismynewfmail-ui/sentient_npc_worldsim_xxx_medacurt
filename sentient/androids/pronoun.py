"""She, or it.

Every nandroid and every fembot is a she: in her window, in what is said of her and to her, in what a language model is told she is.
(`n.sex` stays "n": whatever pairs people off, breeds them or takes them asks that, and finds nobody here - person.py.)

Words that have to agree are written in square brackets - "[It] will not run from you", "[they've] been here all day" - and `say(text, n)`
makes them hers, or a machine's.  The browser has the same table (web/js/android/kit.js `she`).
"""
import re

from . import catalog as K

HERS = {"it": "she", "im": "her", "its": "her", "self": "herself", "it's": "she's", "it'll": "she'll", "it'd": "she'd", "they": "she", "them": "her", "their": "her", "theirs": "hers",
        "they're": "she's", "they've": "she's", "they'd": "she'd", "they'll": "she'll", "were": "was", "have": "has", "are": "is", "do": "does", "don't": "doesn't", "thing": "girl"}
OTHERS = {"im": "it", "self": "itself"}
_TOK = re.compile(r"\[([A-Za-z]+(?:'[a-z]+)?)\]")


def she(n):
    """Is that one a she?  (n: one of them, or its record, or a class.)"""
    if isinstance(n, str):
        c = n
    else:                                                   # (a record that is nobody yet - one for sale - carries only the record: works._Phen)
        d = n if isinstance(n, dict) else getattr(n, "d", None) or {}
        c = (d.get("android") or {}).get("cls")
    return K.CLASS.get(c, {}).get("sex") == "f"


def say(text, n):
    """The words in brackets, hers or its."""
    if not text or "[" not in text:
        return text
    f = she(n)

    def one(m):
        w = m.group(1)
        k = w.lower()
        if k not in HERS:
            return m.group(0)
        r = HERS[k] if f else OTHERS.get(k, k)
        return r[0].upper() + r[1:] if w[0].isupper() else r
    return _TOK.sub(one, text)


__all__ = ["she", "say"]
