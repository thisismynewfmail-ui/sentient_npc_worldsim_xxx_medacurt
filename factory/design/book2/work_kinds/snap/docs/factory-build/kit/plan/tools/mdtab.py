"""Extract pipe tables from a markdown file between two line numbers (1-based, inclusive)."""
import re

def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    # split on | not inside backticks
    out, cur, tick = [], "", False
    for ch in s:
        if ch == "`":
            tick = not tick
        if ch == "|" and not tick:
            out.append(cur.strip()); cur = ""
        else:
            cur += ch
    out.append(cur.strip())
    return out

def tables(path, lo, hi):
    lines = open(path, encoding="utf-8").read().split("\n")[lo - 1:hi]
    res, cur = [], None
    for i, ln in enumerate(lines):
        if ln.strip().startswith("|"):
            cells = split_row(ln)
            if cur is None:
                cur = {"head": cells, "rows": [], "line": lo + i}
            elif all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells if c):
                continue
            else:
                cur["rows"].append(cells)
        else:
            if cur is not None:
                res.append(cur); cur = None
    if cur is not None:
        res.append(cur)
    return res

def key_of(cell):
    m = re.match(r"`?([a-z_]+)`?", cell.strip())
    return m.group(1) if m else cell.strip()
