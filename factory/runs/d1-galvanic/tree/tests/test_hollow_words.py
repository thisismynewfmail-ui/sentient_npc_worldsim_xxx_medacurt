"""The words suite: every word an implementer can write for the Hollow, everywhere (plan WP-01; audit A2, A3, A5-A7, B1).

    python tests/test_hollow_words.py               (a few seconds; writes nothing into the repository)
    python tests/test_hollow_words.py --self-test   (only the self-test)
    python tests/test_hollow_words.py --list        (also every hit the allow-list lets through, with its entry)

What is scanned (whatever exists - the per-kind folders appear later):
  * every .py under sentient/hollow/, recursively: string literals (docstrings too) and comments;
  * every string literal of web/js/hollow/**/*.js and of the Hollow section of web/js/textures.js;
  * docs/hollow.md, docs/hollow-kinds/*.md and every file under docs/factory-design/, line by line.

What is looked for:
  * the content rules' three lists, imported from the suites that own them (never copied): the prefixes of
    tests/test_hollow.py (FORBIDDEN; its ALLOW contexts excuse the attribute `sex` in code), the whole words of
    tests/test_hollow_lines.py (SEXUAL) and the pattern of tests/test_hollow_captive_mind.py (FORBIDDEN);
  * the childbirth phrases (audit A6: childbirth, gave birth, birthing, bore a child, the child she bore, midwife);
  * `caul` and `womb` anywhere - comments and code names included (audit A3, A5);
  * any form of `strip` in a string a player can read (audit A2; code names and lowercase keys stay allowed);
  * the Lavage's wetness list (mist, damp, wet, soak, sheen, drip, rinse, in any form) over every Lavage string and
    section - a string or a docs line that names the Lavage, a Lavage file, a Lavage key's value, a docs section under
    a Lavage heading, a Lavage object of a design JSON: the Lavage is entirely dry (decisions, amendments; audit B1).

A hit fails unless tests/data/words_allow.txt allows it: one entry a line, `<path> | <word or *> | <fragment>`, which
lets that word through only on lines of that file that contain the fragment (statements of the rules, superseded text
that docs/factory-design/design/errata.md overrides, and v1 residue its owning package removes). An entry nothing
matches any more is reported as stale (a note, never a failure, so the package that fixes a line need not edit it).

The self-test writes forbidden samples into a temporary folder outside the repository, scans it as a repository, and
checks that exactly the planted words are reported, where they were put, and that the allow-list works.
"""
import ast
import bisect
import fnmatch
import io
import os
import re
import shutil
import sys
import tempfile
import time
import tokenize

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

import test_hollow as TH                    # noqa: E402  FORBIDDEN (prefixes), ALLOW (code contexts of "sex")
import test_hollow_lines as TL              # noqa: E402  SEXUAL (whole words)
import test_hollow_captive_mind as TC       # noqa: E402  FORBIDDEN (a pattern)

FAILS = []
ALLOW_FILE = os.path.join("tests", "data", "words_allow.txt")


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


# ====================================================================== the lists
PREFIX = re.compile(r"\b(?:%s)\w*" % "|".join(re.escape(w) for w in sorted(TH.FORBIDDEN, key=len, reverse=True)), re.I)
WHOLE = re.compile(r"\b(?:%s)\b" % "|".join(re.escape(w) for w in sorted(TL.SEXUAL, key=len, reverse=True)), re.I)
CAPTIVE = TC.FORBIDDEN
BIRTH = re.compile(r"\bchildbirths?\b|\b(?:gave|give|gives|giving|given) birth\b|\bbirthing\b"
                   r"|\bbore (?:a|her|his|their|my|your|the) (?:child|children|baby|babies|son|sons|daughter|daughters)\b"
                   r"|\b(?:child|children|baby|babies|son|sons|daughter|daughters) (?:she|i|you|we|they|he) bore\b"
                   r"|\bmidwi(?:fe|ves|fery)\b", re.I)
CAUL_WOMB = re.compile(r"caul(?!dron|k)|womb(?!at)", re.I)           # anywhere: inside code names too
STRIP = re.compile(r"\bstrip(?:s|ped|ping|per|pers)?\b", re.I)       # never "stripe", "striped", "stripes"
WET = re.compile(r"\b(?:mist(?:s|y|ed|ing)?|damp(?:s|ed|en|ens|ened|ening|ness|er|ly)?|wet(?:s|ted|ting|ness|ter)?"
                 r"|soak(?:s|ed|ing)?|sheen(?:s)?|drip(?:s|ped|ping|py)?|rins(?:e|es|ed|ing))\b", re.I)
LAVAGE = re.compile(r"lavage", re.I)
RULE_LISTS = (("prefix", PREFIX), ("words", WHOLE), ("captive", CAPTIVE), ("birth", BIRTH))
KEY = re.compile(r"^(?:[a-z_][a-z0-9_]*(?:[.:][a-z0-9_]+)*|[a-z][A-Za-z0-9]*)$")   # a key or a code name, never a label


def is_key(text):
    """A lowercase key or code name ("frame.dizzy", "choir_strip", "thighLen"): no one reads it as words."""
    return bool(KEY.match(text))


def sex_in_code(line, start, end):
    """The attribute `sex` in code (sex == "f", "sex", .sex, target_sex ...): test_hollow.ALLOW's contexts."""
    for ctx in TH.ALLOW:
        i = line.find(ctx)
        while i >= 0:
            if i <= start and end <= i + len(ctx):
                return True
            i = line.find(ctx, i + 1)
    return False


# ====================================================================== where a hit is
class Source:
    """One file's text, a map from offsets to lines, and its Lavage scopes (offset ranges)."""
    def __init__(self, root, rel):
        self.rel = rel.replace(os.sep, "/")
        with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as f:
            self.text = f.read()
        self.lines = self.text.split("\n")
        self.starts = [0]
        for ln in self.lines[:-1]:
            self.starts.append(self.starts[-1] + len(ln) + 1)
        self.lavage = []                                       # (start, end) offsets of Lavage scopes
        self.whole_lavage = "lavage" in self.rel.lower()      # a Lavage file: every string in it is the Lavage's

    def line_of(self, offset):
        return bisect.bisect_right(self.starts, offset)       # 1-based

    def offset(self, line, col=0):
        return self.starts[line - 1] + col

    def add_lines(self, a, b):
        self.lavage.append((self.offset(a), self.offset(b) + len(self.lines[b - 1])))

    def in_lavage(self, off):
        return self.whole_lavage or any(a <= off < b for a, b in self.lavage)


def blank_escapes(raw):
    """A string's raw text with every backslash escape blanked, its length kept (so offsets stay exact)."""
    return re.sub(r"\\(?:u\{[0-9a-fA-F]+\}|u[0-9a-fA-F]{4}|x[0-9a-fA-F]{2}|[\s\S])", lambda m: " " * len(m.group(0)),
                  raw)


def find_hits(src, start, text, what):
    """Every hit in one unit of text (a string's raw text, a comment, a code name, a docs line) at offset `start`.

    what: the checks - 'rules' (the three lists and the childbirth phrases), 'caul', 'strip', 'wet' (only where the
    unit is the Lavage's), and 'code' (the unit is code: test_hollow.ALLOW's contexts excuse the attribute `sex`)."""
    out = []
    if "rules" in what:
        for name, rx in RULE_LISTS:
            for m in rx.finditer(text):
                if m.group(0).lower() == "sex" and "code" in what:
                    ln = src.line_of(start + m.start())
                    col = start + m.start() - src.starts[ln - 1]
                    if sex_in_code(src.lines[ln - 1], col, col + 3):
                        continue
                out.append((start + m.start(), name, m.group(0)))
    if "caul" in what:
        out += [(start + m.start(), "caul/womb", m.group(0)) for m in CAUL_WOMB.finditer(text)]
    if "strip" in what:
        out += [(start + m.start(), "strip", m.group(0)) for m in STRIP.finditer(text)]
    if "wet" in what:
        unit_names_it = bool(LAVAGE.search(text))
        for m in WET.finditer(text):
            if unit_names_it or src.in_lavage(start + m.start()):
                out.append((start + m.start(), "lavage-wet", m.group(0)))
    return out


# ====================================================================== Python: strings, comments, names
DEV_CALLS = {"report", "print", "debug", "info", "warning", "error", "exception", "critical", "log"}


def _span(src, n):
    end_line = getattr(n, "end_lineno", None) or n.lineno
    end_col = getattr(n, "end_col_offset", None)
    return (src.offset(n.lineno, n.col_offset),
            src.offset(end_line, end_col) if end_col is not None else src.offset(end_line) + len(src.lines[end_line - 1]))


def _py_scopes(src):
    """Lavage scopes (values of a Lavage key in a dict literal; defs, classes and assignments named for the Lavage) and
    the developer's text no player reads (docstrings; the arguments of errors.report, print and the log calls), as
    offset ranges. Returns the developer's ranges."""
    dev = []
    try:
        tree = ast.parse(src.text)
    except SyntaxError:
        return dev
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                dev.append(_span(src, first.value))
        if isinstance(node, ast.Call):
            f = node.func
            name = f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else "")
            if name in DEV_CALLS:
                dev += [_span(src, a) for a in list(node.args) + [k.value for k in node.keywords]]
        spans = []
        if isinstance(node, ast.Dict):
            for k, v in zip(node.keys, node.values):
                if _names_lavage(k):
                    spans.append(v)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and LAVAGE.search(node.name):
            spans.append(node)
        elif isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and LAVAGE.search(t.id) for t in node.targets):
            spans.append(node.value)
        elif isinstance(node, ast.Call) and any(_names_lavage(a) for a in node.args):
            spans.append(node)                                 # Kind("lavage", describe=...), LINE("lavage.x", ...)
        elif isinstance(node, (ast.Constant, ast.JoinedStr)) and _names_lavage(node):
            spans.append(node)                                 # one string naming it, its implicit parts included
        src.lavage += [_span(src, n) for n in spans]
    return dev


def _names_lavage(node):
    """A str constant, an f-string or a tuple of them that names the Lavage."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return bool(LAVAGE.search(node.value))
    if isinstance(node, ast.JoinedStr):
        return any(_names_lavage(v) for v in node.values)
    if isinstance(node, ast.Tuple):
        return any(_names_lavage(e) for e in node.elts)
    return False


def scan_python(src):
    dev = _py_scopes(src)
    hits, counts = [], {"strings": 0, "comments": 0}
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(src.text).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        print("note %s does not tokenize: scanned as plain lines" % src.rel)
        for i, ln in enumerate(src.lines, 1):
            hits += find_hits(src, src.offset(i), ln, {"rules", "caul", "wet", "code"})
        return hits, counts
    fs_middle = getattr(tokenize, "FSTRING_MIDDLE", None)
    for tok in toks:
        off = src.offset(*tok.start)
        if tok.type == tokenize.STRING or (fs_middle is not None and tok.type == fs_middle):
            counts["strings"] += 1
            raw = tok.string
            content = raw
            if tok.type == tokenize.STRING:
                try:
                    content = ast.literal_eval(raw)
                except Exception:
                    content = raw
                if isinstance(content, bytes):
                    continue
            if is_key(content):
                hits += find_hits(src, off, blank_escapes(raw), {"caul", "wet"})
            elif any(a <= off < b for a, b in dev):              # a docstring, a log: `strip` is the developer's word
                hits += find_hits(src, off, blank_escapes(raw), {"rules", "caul", "wet", "code"})
            else:                                                # a string someone reads: no code excuses
                hits += find_hits(src, off, blank_escapes(raw), {"rules", "caul", "strip", "wet"})
        elif tok.type == tokenize.COMMENT:
            counts["comments"] += 1
            hits += find_hits(src, off, tok.string, {"rules", "caul", "wet", "code"})
        elif tok.type == tokenize.NAME:
            hits += find_hits(src, off, tok.string, {"caul"})
    return hits, counts


# ====================================================================== JavaScript: string literals (and caul anywhere)
JS_TOKEN = re.compile(r"""
   (?P<ws>\s+)
  |(?P<lc>//[^\n]*)
  |(?P<bc>/\*.*?\*/)
  |(?P<sq>'(?:[^'\\\n]|\\[\s\S])*')
  |(?P<dq>"(?:[^"\\\n]|\\[\s\S])*")
  |(?P<bt>`)
  |(?P<id>[A-Za-z_$][\w$]*)
  |(?P<num>(?:0[xXbBoO][\da-fA-F_]+n?|(?:\d[\d_]*\.?[\d_]*|\.\d[\d_]*)(?:[eE][+-]?\d+)?n?))
  |(?P<punc>\.\.\.|=>|\?\?=?|\?\.|\*\*=?|&&=?|\|\|=?|<<=?|>>>?=?|[=!]==?|[<>]=?|[-+*%&|^/]=?|[{}()\[\];,:?~.!=])
""", re.S | re.X)
JS_REGEX_AFTER = {"return", "typeof", "instanceof", "in", "of", "new", "delete", "void", "throw", "case", "do", "else",
                  "yield", "await", "export", "default", "extends"}


def _js_regex_end(text, i):
    """The end of a regular expression literal starting at text[i] == '/', or None (then it is a division)."""
    j, cls = i + 1, False
    while j < len(text):
        ch = text[j]
        if ch == "\n":
            return None
        if ch == "\\":
            j += 2
            continue
        if cls:
            cls = ch != "]"
        elif ch == "[":
            cls = True
        elif ch == "/":
            j += 1
            while j < len(text) and (text[j].isalnum() or text[j] in "_$"):
                j += 1
            return j
        j += 1
    return None


def js_tokens(text, pos=0, inner=False):
    """Tokens (kind, start, end[, the template's ${} spans]); kind: str, tpl, comment, id, num, punc, regex.

    inner: lexing a template's ${...}: stop at the brace that closes it and return (tokens, its offset)."""
    out, depth, prev, n = [], 0, None, len(text)
    while pos < n:
        m = JS_TOKEN.match(text, pos)
        if not m:
            pos += 1                                  # a character the lexer does not know (never in valid code)
            continue
        kind = m.lastgroup
        if kind == "ws":
            pos = m.end()
            continue
        if kind in ("lc", "bc"):
            out.append(("comment", m.start(), m.end()))
            pos = m.end()
            continue
        if kind in ("sq", "dq"):
            out.append(("str", m.start(), m.end()))
            prev, pos = ("str", None), m.end()
            continue
        if kind == "bt":
            j, parts = m.end(), []
            while j < n and text[j] != "`":
                if text[j] == "\\":
                    j += 2
                elif text.startswith("${", j):
                    sub, end = js_tokens(text, j + 2, inner=True)
                    out += sub
                    parts.append((j, end + 1))
                    j = end + 1
                else:
                    j += 1
            out.append(("tpl", m.start(), min(j + 1, n), parts))
            prev, pos = ("str", None), j + 1
            continue
        tok = m.group(0)
        if kind == "punc" and tok in ("/", "/="):
            if prev is None or (prev[0] == "punc" and prev[1] not in (")", "]", "}")) or \
                    (prev[0] == "id" and prev[1] in JS_REGEX_AFTER):
                end = _js_regex_end(text, m.start())
                if end:
                    out.append(("regex", m.start(), end))
                    prev, pos = ("regex", None), end
                    continue
        if kind == "punc":
            if tok == "{":
                depth += 1
            elif tok == "}":
                if inner and depth == 0:
                    return out, m.start()
                depth -= 1
        out.append((kind, m.start(), m.end()))
        prev, pos = (kind, tok), m.end()
    return (out, n) if inner else out


def _js_lavage_scopes(src, toks):
    """`lavage: <value>`, `x.lavage = <value>` and the branch of `case 'lavage':`, as offset ranges."""
    text = src.text
    sig = [t for t in toks if t[0] not in ("comment",)]
    for i, t in enumerate(sig):
        if t[0] not in ("id", "str") or not LAVAGE.search(text[t[1]:t[2]]) or i + 1 >= len(sig):
            continue
        op = text[sig[i + 1][1]:sig[i + 1][2]]
        is_case = i > 0 and sig[i - 1][0] == "id" and text[sig[i - 1][1]:sig[i - 1][2]] == "case"
        if op not in (":", "=") or (is_case and op != ":"):
            continue
        depth, j = 0, i + 2
        while j < len(sig):
            w = text[sig[j][1]:sig[j][2]] if sig[j][0] in ("punc", "id") else ""
            if w in ("{", "[", "("):
                depth += 1
            elif w in ("}", "]", ")"):
                depth -= 1
                if depth < 0:
                    break
            elif depth == 0 and not is_case and w in (",", ";"):
                break
            elif depth == 0 and is_case and w in ("case", "default"):
                break
            j += 1
        end = sig[j][1] if j < len(sig) else len(text)
        src.lavage.append((t[1], end))
    for i, t in enumerate(sig):                                # 'the Lavage ' + 'and on': the whole sum names it
        if t[0] in ("str", "tpl") and LAVAGE.search(text[t[1]:t[2]]):
            a = b = i
            while a >= 2 and text[sig[a - 1][1]:sig[a - 1][2]] == "+" and sig[a - 2][0] in ("str", "tpl"):
                a -= 2
            while b + 2 < len(sig) and text[sig[b + 1][1]:sig[b + 1][2]] == "+" and sig[b + 2][0] in ("str", "tpl"):
                b += 2
            if a != b:
                src.lavage.append((sig[a][1], sig[b][2]))


def scan_js(src, lo=0, hi=None):
    """Hits in the string literals of text[lo:hi] (a whole file, or the Hollow section of textures.js)."""
    text = src.text
    hi = len(text) if hi is None else hi
    toks = [t for t in js_tokens(text) if lo <= t[1] < hi]
    _js_lavage_scopes(src, toks)
    hits, counts = [], {"strings": 0, "comments": 0}
    for t in toks:
        kind, a, b = t[0], t[1], t[2]
        if kind in ("str", "tpl"):
            counts["strings"] += 1
            raw = text[a:b]
            if kind == "tpl":                                  # the template's ${...} parts are code, not text
                chars = list(raw)
                for (p, q) in t[3]:
                    chars[p - a:q - a] = " " * (q - p)
                raw = "".join(chars)
            if kind == "str" and is_key(raw[1:-1]):
                hits += find_hits(src, a, blank_escapes(raw), {"caul", "wet"})
            else:
                hits += find_hits(src, a, blank_escapes(raw), {"rules", "caul", "strip", "wet"})
        elif kind == "comment":
            counts["comments"] += 1
            hits += find_hits(src, a, text[a:b], {"caul"})
        elif kind == "id":
            hits += find_hits(src, a, text[a:b], {"caul"})
    return hits, counts


def hollow_section(src):
    """(lo, hi) of textures.js's Hollow section: from its banner to the next banner; None if there is none."""
    marks = [(m.start(), m.group(1).strip().lower()) for m in re.finditer(r"^// =+ (.*)$", src.text, re.M)]
    for i, (pos, title) in enumerate(marks):
        if "hollow" in title:
            return pos, (marks[i + 1][0] if i + 1 < len(marks) else len(src.text))
    return None


# ====================================================================== docs: line by line
def _doc_lavage_scopes(src):
    """Markdown sections under a heading that names the Lavage; the Lavage's object in a design JSON."""
    if src.rel.endswith(".md"):
        level, fence, first = None, False, None
        for i, ln in enumerate(src.lines, 1):
            if ln.lstrip().startswith("```"):
                fence = not fence
            m = None if fence else re.match(r"^(#{1,6})\s", ln)
            if m:
                lv = len(m.group(1))
                if level is not None and lv <= level:
                    src.add_lines(first, i - 1)
                    level = None
                if level is None and LAVAGE.search(ln):
                    level, first = lv, i
        if level is not None:
            src.add_lines(first, len(src.lines))
    elif src.rel.endswith(".json"):
        for i, ln in enumerate(src.lines, 1):
            if not re.match(r'^\s*"key":\s*"[^"]*lavage[^"]*"', ln, re.I):
                continue
            top = next((j for j in range(i - 1, 0, -1) if src.lines[j - 1].strip() == "{"), None)
            if top is None:
                continue
            ind = len(src.lines[top - 1]) - len(src.lines[top - 1].lstrip())
            for k in range(i, len(src.lines) + 1):
                s = src.lines[k - 1]
                if s.strip() in ("}", "},") and len(s) - len(s.lstrip()) == ind:
                    src.add_lines(top, k)
                    break


def scan_doc(src):
    _doc_lavage_scopes(src)
    code_file = src.rel.endswith((".py", ".js", ".mjs"))
    hits, fence = [], False
    for i, ln in enumerate(src.lines, 1):
        if ln.lstrip().startswith("```"):
            fence = not fence
            continue
        start = src.offset(i)
        what = {"rules", "caul", "wet"} | ({"code"} if code_file or fence else set())
        if src.rel.endswith(".json"):                          # a JSON string's \n-lines are lines of their own
            found, at = [], 0
            for seg in ln.split("\\n"):
                found += find_hits(src, start + at, seg, what)
                at += len(seg) + 2
        else:
            found = find_hits(src, start, ln, what)
        if not code_file and not fence:                        # `sex == "f"` quoted in prose is the attribute
            spans = [(m.start(), m.end()) for m in re.finditer(r"`+[^`]*`+", ln)]
            found = [h for h in found if not (h[2].lower() == "sex" and any(a <= h[0] - start < b for a, b in spans)
                                              and sex_in_code(ln, h[0] - start, h[0] - start + 3))]
        hits += found
    return hits


# ====================================================================== the allow-list
class Allow:
    def __init__(self, path):
        self.entries, self.problems, self.used = [], [], set()      # entries: (glob, word, fragment, section, line)
        if not os.path.exists(path):
            return
        section = ""
        with open(path, encoding="utf-8") as f:
            for no, ln in enumerate(f, 1):
                s = ln.rstrip("\n")
                if not s.strip() or s.lstrip().startswith("#"):
                    continue
                if re.match(r"^\[[a-z -]+\]$", s.strip()):
                    section = s.strip()[1:-1]
                    continue
                parts = s.split(" | ", 2)
                if len(parts) != 3 or not parts[0].strip() or not parts[1].strip():
                    self.problems.append("line %d: not '<path> | <word> | <fragment>': %r" % (no, s[:80]))
                elif len(parts[2].strip()) < 12:
                    self.problems.append("line %d: a fragment under 12 characters anchors no line: %r" % (no, parts[2]))
                else:
                    self.entries.append((parts[0].strip(), parts[1].strip().lower(), parts[2], section, no))

    def match(self, rel, word, line):
        for e in self.entries:
            if (e[1] == "*" or e[1] == word) and e[2] in line and fnmatch.fnmatchcase(rel, e[0]):
                self.used.add(e[4])
                return e
        return None


# ====================================================================== the scan
def collect(root):
    """[(scope, Source, hits or None)] for everything the suite scans under root, and the counts per scope."""
    out, counts = [], {}

    def add(scope, src, hits, c):
        out.append((scope, src, hits))
        d = counts.setdefault(scope, {"files": 0, "strings": 0, "comments": 0, "lines": 0})
        d["files"] += 1
        for k, v in c.items():
            d[k] += v

    def walk(top, exts):
        for d, dirs, files in os.walk(top):
            dirs[:] = sorted(x for x in dirs if x != "__pycache__")
            for fn in sorted(files):
                if fn.endswith(exts):
                    yield os.path.relpath(os.path.join(d, fn), root)

    for rel in walk(os.path.join(root, "sentient", "hollow"), (".py",)):
        src = Source(root, rel)
        add("server", src, *scan_python(src))
    for rel in walk(os.path.join(root, "web", "js", "hollow"), (".js", ".mjs")):
        src = Source(root, rel)
        add("client", src, *scan_js(src))
    tex = os.path.join("web", "js", "textures.js")
    if os.path.exists(os.path.join(root, tex)):
        src = Source(root, tex)
        sec = hollow_section(src)
        if sec is None:
            out.append(("textures", src, None))
        else:
            add("textures", src, *scan_js(src, *sec))
    docs = [os.path.join("docs", "hollow.md")] if os.path.exists(os.path.join(root, "docs", "hollow.md")) else []
    docs += list(walk(os.path.join(root, "docs", "hollow-kinds"), (".md",)))
    docs += [r for r in walk(os.path.join(root, "docs", "factory-design"), ("",))
             if not r.endswith((".pyc", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf"))]
    for rel in docs:
        src = Source(root, rel)
        add("docs", src, scan_doc(src), {"lines": len(src.lines)})
    return out, counts


def judge(root, allow):
    """Scan root. Returns (failures, allowed, counts, missing); a hit is (scope, path, line, lists, word, the line)."""
    found, counts = collect(root)
    fails, allowed, missing = [], [], []
    for scope, src, hits in found:
        if hits is None:
            missing.append(src.rel)
            continue
        merged = {}                                            # one hit a place: the lists that found it, the longest word
        for off, name, word in hits:
            m = merged.setdefault(off, [set(), ""])
            m[0].add(name)
            if len(word) > len(m[1]):
                m[1] = word
        for off in sorted(merged):
            names, word = merged[off]
            ln = src.line_of(off)
            line = src.lines[ln - 1]
            rec = (scope, src.rel, ln, "+".join(sorted(names)), word, line)
            e = allow.match(src.rel, re.sub(r"\s+", " ", word.lower()), line)
            if e:
                allowed.append(rec + (e,))
            else:
                fails.append(rec)
    return fails, allowed, counts, missing


def excerpt(line, word, width=120):
    line = line.strip()
    if len(line) <= width:
        return line
    i = max(0, line.lower().find(word.lower()))
    a = max(0, i - width // 2)
    return ("..." if a else "") + line[a:a + width] + ("..." if a + width < len(line) else "")


def report(fails, allowed, counts, missing, allow, show_allowed):
    names = {"server": "server (sentient/hollow/**/*.py: string literals and comments)",
             "client": "client (web/js/hollow: string literals)",
             "textures": "textures.js, its Hollow section (string literals)",
             "docs": "docs (hollow.md, hollow-kinds/*.md, factory-design/**)"}
    for scope in ("server", "client", "textures", "docs"):
        c = counts.get(scope)
        if c is None:
            check(scope == "textures", "%s: there is something to scan" % names[scope])
            continue
        bad = [f for f in fails if f[0] == scope]
        what = ", ".join("%d %s" % (v, k) for k, v in c.items() if v)
        check(not bad, "%s: no forbidden word (%s)%s" % (names[scope], what, (" - %d hits:" % len(bad)) if bad else ""))
        for _, rel, ln, lists, word, line in bad[:80]:
            print("       %s:%d [%s] %r: %s" % (rel, ln, lists, word, excerpt(line, word)))
        if len(bad) > 80:
            print("       ... and %d more" % (len(bad) - 80))
    check(not missing, "textures.js has its Hollow banner (without it its Hollow strings go unscanned)%s"
          % ((" - not found in %s" % missing) if missing else ""))
    check(not allow.problems, "the allow-list reads cleanly (%d entries)%s" % (
        len(allow.entries), (" - %s" % allow.problems[:3]) if allow.problems else ""))
    if show_allowed:
        for _, rel, ln, lists, word, line, e in allowed:
            print("     allowed [%s, entry line %d] %s:%d %r" % (e[3] or "-", e[4], rel, ln, word))
    by = {}
    for a in allowed:
        by[a[6][3] or "-"] = by.get(a[6][3] or "-", 0) + 1
    print("     %d hit(s) let through by %s: %s" % (len(allowed), ALLOW_FILE, ", ".join(
        "%s %d" % kv for kv in sorted(by.items())) or "none"))
    pend = sorted(set("%s:%d" % (a[1], a[2]) for a in allowed if a[6][3] == "pending"))
    if pend:
        print("note %d line(s) of v1 residue pass until the packages that own them fix them ([pending]): %s"
              % (len(pend), ", ".join(pend)))
    stale = [e for e in allow.entries if e[4] not in allow.used]
    if stale:
        print("note %d allow-list entr%s match nothing any more (remove when convenient): %s" % (
            len(stale), "y" if len(stale) == 1 else "ies", ", ".join("line %d (%s)" % (e[4], e[0]) for e in stale)))


# ====================================================================== the self-test
SAMPLES = {   # path: (content, the exact (line, word) hits expected)
    "sentient/hollow/dev_sample.py": (
        '"""A device. Nothing here is said: the docstring holds lust."""\n'
        'DESCRIBE = "a cold bench; she sits naked"  # a comment that says womb\n'
        'LABEL = "Strip her sleeves"\n'
        'KEYS = {"choir_strip": 1, "sex": "f", "frame.dizzy": 2, "thighLen": 3}\n'
        'LINE = "Grandmother bled for every child she bore."\n'
        'OTHER = "She gave birth in the spring."\n'
        'def draw_caul():\n'
        '    return "a striped cauldron and a mistake in midwinter"\n'
        'LAVAGE_DESCRIBE = "the arches breathe a fine mist"\n'
        'TABLE = {"lavage": ["a warm, dry vapour",\n'
        '                    "her sleeves damp"],\n'
        '         "thorn": "the leaves fan cool mist"}\n'
        'if n.sex == "f": pass\n'
        'NOTE = "the bowl is rinsed back"  # rinse: a blood circuit\'s word, never a wet walk\n'
        'def take(n):\n'
        '    """The strip reflex: what she carries, at once (never her clothes)."""\n'
        '    errors.report("the Hollow: a captive stripped", who=n.id)\n'
        '    return "its feelers strip whatever is left"\n'
        'WALK = ("a slow walk through the Lavage "\n'
        '        "and a fine mist over her")\n'
        'F = f"the Lavage {k} leaves her damp"\n'
        'DONE = {("lavage", "halt"): "the floor stops; nothing drips",\n'
        '        ("orrery", "free"): "the bowl drips back"}\n'
        'K = Kind("lavage", describe="a sheen on the arches")\n'
        'def pick(n):\n'
        '    """Only if target_ok(n.sex, n.age): `n.sex == "f"`."""\n'
        '    return "nothing about sex, ever"\n',
        {(1, "lust"), (2, "naked"), (2, "womb"), (3, "strip her"), (5, "child she bore"), (6, "gave birth"),
         (7, "caul"), (9, "mist"), (11, "damp"), (18, "strip"), (20, "mist"), (21, "damp"), (22, "drips"),
         (24, "sheen"), (27, "sex")}),
    "web/js/hollow/sample.js": (
        "// a comment about thighs and the caul (in comments only those two words count)\n"
        "const A = 'a lewd look', B = \"strip her\", C = `the ${x / 2} breast of it`;\n"
        "const R = /'not a string'/g, D = 'thighLen', E = 'a striped band';\n"
        "export const KIND = { lavage: { describe: 'soaked through', label: 'Halt' }, thorn: 'a mist' };\n"
        "switch (k) { case 'lavage': s = 'a damp floor'; break; case 'orrery': s = 'rinse the bowl'; }\n"
        "DESC.lavage = 'it drips'; DESC.thorn = 'a wet leaf';\n"
        "const T = 'the Lavage ' +\n  'and a mist', U = 'the Orrery ' + 'rinses';\n",
        {(1, "caul"), (2, "lewd"), (2, "strip her"), (2, "breast"), (4, "soaked"), (5, "damp"), (6, "drips"),
         (8, "mist")}),
    "web/js/textures.js": (
        "P.grass = (t) => { const s = 'a nude field'; };\n"
        "// ================================================================ the Hollow\n"
        "P.hollow_x = (t) => { const s = 'a pregnant pod'; };\n"
        "// ================================================================ build all layers\n"
        "const after = 'an erotic thing';\n",
        {(3, "pregnant")}),
    "docs/hollow.md": (
        "# The Hollow\n"
        "Adult women only: `sex == \"f\"` and age 18.\n"
        "A line about lingerie.\n"
        "## The Lavage Colonnade\n"
        "A warm vapour; nothing drips.\n"
        "## The Thorn\n"
        "Its leaves fan a cool mist.\n",
        {(3, "lingerie"), (5, "drips")}),
    "docs/hollow-kinds/lavage.md": ("The arches leave a sheen.\n", {(1, "sheen")}),
    "docs/factory-design/design/sample.json": (
        '{\n "kinds": [\n  {\n   "key": "lavage",\n   "concept": "a damp walk"\n  },\n'
        '  {\n   "key": "thorn",\n   "concept": "a wet leaf"\n  }\n ],\n'
        ' "water": "the Thorn\'s leaf mist\\n- the Lavage\'s warm arches\\n- the Lavage soaks them"\n}\n',
        {(5, "damp"), (12, "soaks")}),
    "docs/factory-design/ideas/sample.md": ("#63 Lustral Kidneys, and a woman in a caul.\n",
                                            {(1, "lustral"), (1, "caul")}),
}


def self_test():
    base = tempfile.mkdtemp(prefix="hollow_words_")
    outside = not (os.path.realpath(base) + os.sep).startswith(os.path.realpath(ROOT) + os.sep)
    check(outside, "self-test: the samples go to a folder outside the repository (%s)" % base)
    if not outside:
        shutil.rmtree(base, ignore_errors=True)
        return
    try:
        for rel, (content, _) in SAMPLES.items():
            p = os.path.join(base, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(content)
        fails, _, counts, missing = judge(base, Allow(os.path.join(base, "no_such_file")))
        for rel, (_, want) in SAMPLES.items():
            got = {(f[2], f[4].lower()) for f in fails if f[1] == rel}
            check(got == want, "self-test: %s: exactly its %d planted word(s) are reported%s" % (
                rel, len(want), "" if got == want else " - missed %s, extra %s" % (sorted(want - got),
                                                                                   sorted(got - want))))
        check(not missing and "textures" in counts, "self-test: the Hollow section of a textures.js is found")
        allow_path = os.path.join(base, "words_allow.txt")
        with open(allow_path, "w", encoding="utf-8") as f:
            f.write("# a test allow-list\n[rules]\n"
                    "docs/hollow.md | lingerie | A line about lingerie.\n"
                    "docs/hollow.md | * | a fragment that is on no line\n"
                    "docs/hollow.md | drips | short\n")
        allow = Allow(allow_path)
        fails2, allowed2, _, _ = judge(base, allow)
        check(len(fails2) == len(fails) - 1 and [a[4] for a in allowed2] == ["lingerie"],
              "self-test: an allow-list entry lets through exactly its line's word (%d of %d left)" % (
                  len(fails2), len(fails)))
        check([e[4] for e in allow.entries if e[4] not in allow.used] == [4],
              "self-test: an entry that matches nothing is found stale")
        check(len(allow.problems) == 1, "self-test: an entry too short to anchor a line is refused")
        before = sorted(os.listdir(base))
        judge(base, allow)
        check(sorted(os.listdir(base)) == before, "self-test: a scan writes nothing")
    finally:
        shutil.rmtree(base, ignore_errors=True)


# ====================================================================== main
def main():
    t0 = time.time()
    if "--self-test" not in sys.argv:
        allow = Allow(os.path.join(ROOT, ALLOW_FILE))
        report(*judge(ROOT, allow), allow, "--list" in sys.argv)
    self_test()
    print("\n%d failure(s)  (%.1f s)" % (len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
