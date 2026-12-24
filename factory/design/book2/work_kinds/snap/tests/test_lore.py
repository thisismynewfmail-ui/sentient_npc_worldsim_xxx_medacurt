"""The world's lore (sentient/world/lore.py, docs/lore.md) and the world option that has the language model write it.

    python tests/test_lore.py            (about a minute)

  * the option: "llm_lore" is off by default, normalize() cleans it, the New World screen describes it (and asks the LLM
    probe), and it is neither a map nor a history option: a world made with it is exactly the world made without it;
  * the built-in lore is complete - every people (the hidden one too) has an origin myth, a founding epic, values and
    taboos, gods and spirits, customs and festivals, architecture and dress, heroes who are real people of the chronicle
    and sayings; every pair of peoples that met has the story of their dealings, naming the wars they really fought;
    every town has a founding legend, a legend and a landmark; every site and every people of the lost age a legend -
    and it is deterministic: the same seed and history (reloaded too) give the same lore, and writing it changes nothing
    in the history;
  * it never contradicts the chronicle (towns named as they were called then, heroes' deeds in their own years) and keeps
    a hidden people's names out of every text anyone may read before they are found; the Lore tab's view shows only what
    is known; a world of the first generation gets lore too;
  * the language model (a fake OpenAI-compatible server on 127.0.0.1 answering with tool calls - and once with JSON in
    plain text) writes new lore that is cleaned (no markup), checked (a hidden people's name in a public text is refused)
    and merged over the built-in lore, marked by source, within its caps of requests and seconds; an unreachable
    endpoint, or one switched off in Settings, leaves the built-in lore at once;
  * a world created through the App with the option gets the model's lore (and the progress bar only ever grows),
    saves it in lore.json and reloads with it; a world made without it never asks the model; people's personas carry
    a line of their people's lore, and asked for a legend without a model they tell one; the Lore tab hides a hidden
    people until one of its towns is found; a world saved before lore existed (no lore.json, or a broken one) loads and
    gets the built-in lore.
"""
import hashlib
import json
import os
import random
import re
import shutil
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

FAILS = []
SEED = 1234
SIZE = 2048


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)


def dig(obj):
    return hashlib.sha1(json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode()).hexdigest()


def texts_of(e):
    """Every string in a lore entry (recursively)."""
    out = []
    if isinstance(e, str):
        out.append(e)
    elif isinstance(e, dict):
        for k, v in e.items():
            if k not in ("id", "a", "b", "culture", "llm", "pid", "role", "key", "heirs"):
                out += texts_of(v)
    elif isinstance(e, list):
        for v in e:
            out += texts_of(v)
    return out


# ================================================================================================ a fake language model
MARK = "Zephyrine"


class FakeLLM(BaseHTTPRequestHandler):
    """An OpenAI-compatible endpoint: GET /v1/models, POST /v1/chat/completions answering every lore request with tool
    calls (the sites' requests with JSON written in plain text instead)."""
    def log_message(self, *a):
        pass

    def _json(self, obj, code=200):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.rstrip("/").endswith("/models"):
            return self._json({"object": "list", "data": [{"id": "fake-lorekeeper", "object": "model"}]})
        self._json({"error": "not found"}, 404)

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n) or b"{}")
        if not self.path.rstrip("/").endswith("/chat/completions"):
            return self._json({"error": "not found"}, 404)
        srv = self.server
        with srv.lock:
            srv.requests.append(body)
        if srv.delay:
            time.sleep(srv.delay)
        tool = ((body.get("tools") or [{}])[0].get("function") or {}).get("name")
        user = body["messages"][-1]["content"]
        calls = []
        if tool == "record_civilization_lore":
            for cid in re.findall(r"SUBJECT: (c\d+)", user):
                names = re.findall(r"Notable people \(use these exact names\): ([^(]+?) \(", user)
                calls.append({"civ_id": cid,
                              "origin_myth": "<b>In the %s dawn</b> the **first** of the %s people woke beside a singing river." % (MARK, cid),
                              "founding_epic": "The %s epic tells how the founders crossed seven rivers to their seat." % MARK,
                              "values": "They prize patience above all, and despise %s haste." % MARK,
                              "taboos": ["naming the river at night", "* stepping on a shadow *"],
                              "gods": [{"name": "the %s Weaver" % MARK, "domain": "fate and thread"}],
                              "customs": "Every guest is given a %s thread to wear. Also %s." % (MARK, srv.hidden_town or "nothing"),
                              "festival": {"name": "the %s Night" % MARK, "description": "Lanterns are floated on the river until dawn."},
                              "architecture": "Their towns are %s spirals of pale stone." % MARK,
                              "dress": "They dress in %s blue." % MARK,
                              "hero_tales": [{"name": names[0], "tale": "%s is sung of in every %s hall." % (names[0], MARK)}] if names else [],
                              "sayings": ["%s waters run deep." % MARK, "Thread by thread, the cloth is woven."]})
        elif tool == "record_relation_lore":
            for i, (a, b) in enumerate(re.findall(r"PAIR (c\d+) and (c\d+)", user)):
                story = "The %s chronicle says %s and %s once shared one well." % (MARK, a, b)
                if i == 0 and srv.hidden_name:
                    story += " Some say %s watched it all." % srv.hidden_name          # (a hidden people's name: refused)
                calls.append({"civ_a": a, "civ_b": b, "title": "The %s Well" % MARK, "story": story})
        elif tool == "record_town_legend":
            # (one call for every town of the request, as a server answering with a single tool call does)
            calls.append({"towns": [{"town_id": tid, "founding_legend": "The %s founders followed a white heron here." % MARK,
                                     "local_legend": "A %s bell rings under the square at midnight." % MARK, "landmark": "the %s Bell" % MARK}
                                    for tid in re.findall(r"TOWN (t\d+):", user)]})
        elif tool == "record_site_legend":
            sites = [{"site_id": sid, "legend": "The %s builders sealed it with a song that still echoes." % MARK}
                     for sid in re.findall(r"SITE (a\d+):", user)]
            return self._json({"choices": [{"message": {"role": "assistant", "content": "Here they are:\n```json\n%s\n```" % json.dumps({"sites": sites})}}]})
        msg = {"role": "assistant", "content": "", "tool_calls": [
            {"id": "call_%d" % k, "type": "function", "function": {"name": tool, "arguments": json.dumps(a)}} for k, a in enumerate(calls)]}
        self._json({"choices": [{"message": msg, "finish_reason": "tool_calls"}], "usage": {"total_tokens": 100}})


def start_fake():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), FakeLLM)
    srv.daemon_threads = True
    srv.requests = []
    srv.lock = threading.Lock()
    srv.delay = 0.0
    srv.hidden_name = None
    srv.hidden_town = None
    threading.Thread(target=srv.serve_forever, name="fake-llm", daemon=True).start()
    return srv, "http://127.0.0.1:%d/v1" % srv.server_address[1]


def client(endpoint, **kw):
    from sentient.app import DEFAULT_SETTINGS
    from sentient.ai.llm import LLMClient

    class _App:
        pass
    a = _App()
    a.settings = {"llm": dict(DEFAULT_SETTINGS["llm"], endpoint=endpoint, timeout=10, concurrency=2, **kw)}
    return LLMClient(a)


# ================================================================================================ 1. the option
def option_checks():
    from sentient.world import options as O
    from sentient.world.genesis import create_world
    o = O.normalize({})
    check(o["llm_lore"] is False and O.DEFAULTS["llm_lore"] is False, "the language model's lore is off by default")
    check("llm_lore" not in O.MAP_KEYS and "llm_lore" not in O.HIST_KEYS, "... and is neither a map nor a history option")
    vals = {v: O.normalize({"llm_lore": v})["llm_lore"] for v in (True, False, "yes", "on", "1", 1, "no", "0", 0, "", None, "off")}
    check(all(isinstance(v, bool) for v in vals.values()) and vals[True] and vals["yes"] and vals["on"] and vals["1"] and vals[1]
          and not vals[False] and not vals["no"] and not vals["0"] and not vals[0] and not vals[""] and not vals[None] and not vals["off"],
          "normalize() turns whatever was sent into a flag (%s)" % vals)
    on = O.normalize({"llm_lore": True})
    check(O.map_opts(on) == {} and O.hist_opts(on) == {}, "with it on, the map and the history still get no options")
    sc = O.schema()
    opt = [x for sec in sc["sections"] for x in sec["options"] if x["key"] == "llm_lore"]
    check(len(opt) == 1 and opt[0]["type"] == "bool" and opt[0]["default"] is False and opt[0].get("probe") == "llm"
          and "language model" in opt[0]["label"].lower() and "Settings" in opt[0]["desc"] and "built-in" in opt[0]["desc"],
          "the New World screen shows the toggle, says it uses the endpoint of Settings and falls back, and probes it (%s)"
          % (opt[0]["label"] if opt else None))
    wm0, h0, _ = create_world(SEED, SIZE)
    wm1, h1, _ = create_world(SEED, SIZE, options=on)
    check(dig(wm0.to_features()) == dig(wm1.to_features()) and dig(h0.to_json()) == dig(h1.to_json()),
          "a world made with the option is exactly the world made without it (map and history)")
    return wm0, h0


# ================================================================================================ 2. the built-in lore
def procedural_checks(wm, hist):
    from sentient.world import lore as L
    from sentient.world import names as N
    from sentient.world.history2 import History2
    from sentient.world.worldmap import WorldMap
    before = dig(hist.to_json())
    t0 = time.time()
    lore = L.build_lore(SEED, hist, wm)
    dt = time.time() - t0
    check(dig(hist.to_json()) == before, "writing the lore changes nothing in the history")
    check(dig(L.build_lore(SEED, hist, wm)) == dig(lore), "the same seed and history give the same lore (%.0f ms)" % (dt * 1000))
    wm2 = WorldMap.from_features(json.loads(json.dumps(wm.to_features())))
    h2 = History2.from_json(json.loads(json.dumps(hist.to_json())), wm2)
    check(dig(L.build_lore(SEED, h2, wm2)) == dig(lore), "... and so does the same history read back from its save")
    check(dig(L.build_lore(SEED + 1, hist, wm)) != dig(lore), "another seed tells other stories")
    persons = {p["id"]: p for p in hist.persons}
    # -- every people
    bad = []
    for c in hist.civs:
        e = lore["civs"].get(c["id"])
        if not e:
            bad.append("%s: none" % c["id"])
            continue
        need = [k for k in ("origin", "epic", "values", "faith", "customs", "architecture", "dress", "summary") if len(e.get(k) or "") < 20]
        if need or len(e.get("taboos") or []) < 2 or len(e.get("gods") or []) < 2 or not e.get("festivals") or len(e.get("sayings") or []) < 2:
            bad.append("%s: %s" % (c["id"], need or "lists"))
        if e["gods"][0]["name"] != N.CULTURES[c["culture"]]["deity"]:
            bad.append("%s: chief god %s" % (c["id"], e["gods"][0]["name"]))
        for h in e.get("heroes") or []:
            p = persons.get(h.get("pid"))
            if not p or p.get("civ") != c["id"] or h["name"] != "%s %s" % (p["first"], p["last"]) or h["name"] not in h["text"]:
                bad.append("%s: hero %s" % (c["id"], h))
            elif h.get("year") is not None and h["role"] not in ("ruler",) and str(h["year"]) not in h["text"] and h["role"] != "founder of a house":
                bad.append("%s: hero year %s" % (c["id"], h))
    hidden = [c for c in hist.civs if c.get("hidden")]
    check(not bad and hidden and all(lore["civs"][c["id"]]["hidden"] for c in hidden),
          "every people (%d, %d hidden) has its origin myth, founding epic, values and taboos, gods (its culture's god first), "
          "customs and festivals, architecture and dress, sayings, and heroes who are real people of its chronicle (%s)"
          % (len(hist.civs), len(hidden), bad[:4]))
    heroes = sum(len(e["heroes"]) for e in lore["civs"].values())
    check(heroes >= 3 * len(hist.civs), "... %d heroes and notable figures in all" % heroes)
    # -- every pair that met
    met = set()
    for a in hist.civs:
        for bid in a.get("known") or []:
            met.add(L.pair_key(a["id"], bid))
    missing = sorted(met - set(lore["relations"]))
    wrong = []
    for key, e in lore["relations"].items():
        a, b = key.split("|")
        evs = [x for x in hist.events if set(x.get("civs") or []) >= {a, b} and len(x.get("civs") or []) >= 2]
        wars = {L.war_name(x["text"]) for x in evs if x["type"] in ("war", "peace", "razing", "conquest")} - {None}
        if not set(e["wars"]) <= wars or len(e["story"]) < 60:
            wrong.append(key)
        for w in re.findall(r"War of the (?:[A-Z][a-z]+)(?: [A-Z][a-z]+)*", e["story"]):
            if w not in wars:
                wrong.append("%s: %s" % (key, w))
    check(met and not missing and not wrong, "every pair of peoples that met (%d) has the story of their dealings, and every war "
          "it names is one they fought (%s %s)" % (len(met), missing[:3], wrong[:3]))
    kinds = sorted({e["kind"] for e in lore["relations"].values()})
    check(len(kinds) >= 3, "... wars, feuds, trade, kinship and neighbours (%s)" % kinds)
    # -- every town, as it was called then
    tl = [t for t in hist.towns if not all(len(lore["towns"].get(t["id"], {}).get(k) or "") > n for k, n in (("founding", 30), ("legend", 30), ("landmark", 5)))]
    check(not tl, "every town (%d) has a founding legend, a legend and a landmark (%s)" % (len(hist.towns), [t["id"] for t in tl[:4]]))
    renamed = [t for t in hist.towns if t.get("old_names")]
    bad_names = []
    for t in renamed:
        for e in hist.events:
            if e["type"] == "founding" and t["id"] in e.get("towns", []) and e.get("persons"):
                m = re.search(r"found (.+?)\.$", e["text"])
                if m and ("founded %s " % m.group(1)) not in lore["towns"][t["id"]]["founding"]:
                    bad_names.append(t["id"])
    check(renamed and not bad_names, "a town raised again under a new name is founded under the name it had then (%d renamed; %s)"
          % (len(renamed), bad_names[:4]))
    # -- the lost age
    check(len(lore["sites"]) == len(wm.pois) and all(s["builder"] and s["builder"] in s["legend"].replace("the ", "The ", 1) or
                                                    s["builder"][4:] in s["legend"] for s in lore["sites"].values()),
          "every site of the lost age (%d) has a legend naming the people who built it" % len(wm.pois))
    check(len(lore["precursors"]) == len(hist.precursors) and any(p.get("heirs_note") for p in lore["precursors"].values()),
          "every people of the lost age (%d) has its legend, and the one with surviving heirs says who they are" % len(hist.precursors))
    # -- a hidden people's names stay out of everything anyone may read before they are found
    words = L._hidden_words(L._Index(hist, wm))
    leaks = []
    for kind, d in (("civs", lore["civs"]), ("relations", lore["relations"]), ("towns", lore["towns"]), ("sites", lore["sites"]),
                    ("precursors", {k: {kk: vv for kk, vv in v.items() if kk != "heirs_note"} for k, v in lore["precursors"].items()})):
        for k, e in d.items():
            if (kind == "civs" and e.get("hidden")) or (kind == "towns" and hist.towns[int(k[1:])].get("hidden")):
                continue
            if any(w in s.lower() for s in texts_of(e) for w in words):
                leaks.append("%s %s" % (kind, k))
    check(words and not leaks, "no public text names the hidden people or their towns (%s)" % leaks[:4])
    size = len(json.dumps(lore))
    longest = max(len(s) for s in texts_of(lore))
    check(size > 40000 and longest <= 1200, "an extensive corpus (%d KB) of short texts (the longest %d characters)" % (size // 1024, longest))
    return lore


def view_checks(wm, hist, lore):
    from sentient.world import lore as L
    hidden = {c["id"] for c in hist.civs if c.get("hidden")}
    vis = {c["id"] for c in hist.civs} - hidden
    known = {t["id"] for t in hist.towns if not t.get("hidden")}
    v = L.book_view(lore, hist, known, vis, set(), pos=(1024, 1024), limit=500, wm=wm)
    blob = json.dumps(v).lower()
    words = L._hidden_words(L._Index(hist, wm))
    check(not ({p["id"] for p in v["peoples"]} & hidden) and not any(t["id"] in {x["id"] for x in hist.towns if x.get("hidden")} for t in v["towns"])
          and not any(w in blob for w in words) and not any(p.get("heirs_note") for p in v["lost_age"]),
          "the Lore tab says nothing of the hidden people before they are found (%d peoples, %d towns)" % (len(v["peoples"]), len(v["towns"])))
    check(v["sites"] == [] and v["sites_unfound"] == len(lore["sites"]), "... nor of the sites of the lost age nobody has found")
    vis2 = vis | hidden
    first_hidden = next(t for t in hist.towns if t.get("hidden"))
    v2 = L.book_view(lore, hist, known | {first_hidden["id"]}, vis2, {next(iter(lore["sites"]))}, pos=(1024, 1024), limit=500, wm=wm)
    check(hidden <= {p["id"] for p in v2["peoples"]} and any(t["id"] == first_hidden["id"] for t in v2["towns"])
          and any(p.get("heirs_note") for p in v2["lost_age"]) and len(v2["sites"]) == 1,
          "once found, their lore, their town and the heirs of the lost age are told; a site found is told")
    vq = L.book_view(lore, hist, known, vis, set(), query=hist.towns[0]["name"][:4], wm=wm, parts=["towns"])
    check(vq["towns"] and all(hist.towns[0]["name"][:4].lower() in t["name"].lower() for t in vq["towns"]) and vq["peoples"] == []
          and vq["relations"] == [], "towns can be found by name, and a part of the book sent alone")
    town = next(t for t in hist.towns if t.get("civ") and not t.get("hidden") and not t.get("destroyed"))
    line = L.npc_line(lore, town, town["culture"])
    civ = lore["civs"][town["civ"]]
    check(line and line == civ["summary"] and len(line) <= 400 and civ["deity"] in line,
          "a person's one line of their people's lore names their people and god (%r...)" % line[:90])
    other = next((c for c in hist.civs if c["culture"] != town["culture"] and not c.get("hidden")), None)
    if other is not None:
        l2 = L.npc_line(lore, town, other["culture"])
        check(l2 and l2 != line, "... someone of another culture living there knows their own culture's line (%r)" % l2[:70])
    says = {L.legend_reply(random.Random(i), lore, town, town["culture"]) for i in range(12)}
    check(len(says) >= 3 and all(isinstance(s, str) and len(s) > 20 for s in says), "asked for a legend, people tell different ones (%d)" % len(says))


def v1_checks():
    from sentient.world.genesis import create_world
    from sentient.world import lore as L
    wm, hist, _ = create_world(77, SIZE, version=1)
    lore = L.build_lore(77, hist, wm)
    check(set(lore["civs"]) == {c["id"] for c in hist.civs} and set(lore["towns"]) == {t["id"] for t in hist.towns} and lore["relations"],
          "a world of the first generation gets its lore too (%d peoples, %d pairs, %d towns)" % (len(lore["civs"]), len(lore["relations"]), len(lore["towns"])))


# ================================================================================================ 3. the language model
def llm_checks(wm, hist, base, srv, url):
    from sentient.world import lore as L
    hidden = [c for c in hist.civs if c.get("hidden")]
    srv.hidden_name = hidden[0]["name"] if hidden else None
    srv.hidden_town = next((t["name"] for t in hist.towns if t.get("hidden")), None)
    base_d = dig(base)
    marks = []
    llm = client(url)
    n0 = len(srv.requests)
    t0 = time.time()
    lore = L.llm_lore(llm, SEED, hist, base, progress=lambda l, f: marks.append(f), budget_s=60, max_requests=24, wm=wm)
    dt = time.time() - t0
    info = lore["llm"]
    check(dig(base) == base_d, "the built-in lore it was given is left as it was")
    check(info["fields"] > 0 and lore["source"] == "procedural+llm" and info["model"] == "fake-lorekeeper" and info["stopped"] == "done",
          "the language model's lore is merged over the built-in lore (%s, %.1fs)" % ({k: info[k] for k in ("requests", "answered", "fields", "stopped")}, dt))
    reqs = srv.requests[n0:]
    check(reqs and all(r.get("tools") and r["tools"][0]["type"] == "function" and r["tools"][0]["function"]["parameters"]["type"] == "object"
                       and r["tools"][0]["function"]["parameters"]["required"] for r in reqs) and len(reqs) == info["requests"] <= 24,
          "it asks with OpenAI tool definitions (JSON-schema'd arguments), %d requests at most 24" % len(reqs))
    civs = [e for e in lore["civs"].values()]
    pub = [e for e in civs if not e.get("hidden")]
    check(all(MARK in e["origin"] and "<" not in e["origin"] and "**" not in e["origin"] and "origin" in e.get("llm", []) for e in civs),
          "every people's origin myth is the model's, cleaned of markup and marked as its (%r)" % civs[0]["origin"][:80])
    check(all(e["gods"][0]["name"] == base["civs"][e["id"]]["gods"][0]["name"] for e in civs) and all(any(MARK in g["name"] for g in e["gods"]) for e in civs),
          "the chief god keeps the name the rest of the game uses; the model's spirits join it")
    check(all("customs" not in e.get("llm", []) for e in pub) and all(e["customs"] == base["civs"][e["id"]]["customs"] for e in pub),
          "a text naming a hidden people's town is refused for a people anyone may read of (the built-in customs stay)")
    hl = [h for e in civs for h in e["heroes"] if h.get("llm")]
    check(hl and all(MARK in h["text"] for h in hl), "the tales of heroes it tells are of the real heroes, by name (%d)" % len(hl))
    check(all(t.strip() == t and not t.startswith("*") for e in civs for t in e["taboos"]), "lists are cleaned item by item")
    rel_llm = [k for k, e in lore["relations"].items() if "story" in e.get("llm", [])]
    rel_ref = [k for k, e in lore["relations"].items() if "title" in e.get("llm", []) and "story" not in e.get("llm", [])]
    check(len(rel_llm) >= 4 and rel_ref and all(lore["relations"][k]["story"] == base["relations"][k]["story"] for k in rel_ref)
          and not any(srv.hidden_name.lower() in lore["relations"][k]["story"].lower() for k in lore["relations"]),
          "relations: the model's stories merged (%d), one naming the hidden people refused and the built-in story kept (%d)"
          % (len(rel_llm), len(rel_ref)))
    tw = [k for k, e in lore["towns"].items() if "legend" in e.get("llm", [])]
    check(len(tw) >= 10 and all(MARK in lore["towns"][k]["legend"] and lore["towns"][k]["landmark"] == "the %s Bell" % MARK for k in tw),
          "the great towns' legends and landmarks, every town of a batch from one call (%d)" % len(tw))
    st = [k for k, e in lore["sites"].items() if "legend" in e.get("llm", [])]
    check(len(st) >= 4 and all(MARK in lore["sites"][k]["legend"] for k in st), "the sites' legends, from JSON written in plain text (%d)" % len(st))
    untouched = [k for k, e in lore["towns"].items() if not e.get("llm")]
    check(untouched and all(lore["towns"][k] == base["towns"][k] for k in untouched), "everything it did not write stays as the built-in lore had it")
    check(marks and marks == sorted(marks) and 0.0 <= marks[0] and marks[-1] <= 1.0, "its progress only grows (%d reports)" % len(marks))
    # -- caps: requests and seconds
    n0 = len(srv.requests)
    lo2 = L.llm_lore(client(url), SEED, hist, base, budget_s=60, max_requests=2, wm=wm)
    check(len(srv.requests) - n0 <= 2 and lo2["llm"]["requests"] <= 2, "at most max_requests requests (%d)" % (len(srv.requests) - n0))
    srv.delay = 1.5
    t0 = time.time()
    lo3 = L.llm_lore(client(url), SEED, hist, base, budget_s=5.0, max_requests=24, wm=wm)
    dt = time.time() - t0
    srv.delay = 0.0
    check(dt < 7.5 and lo3["llm"]["stopped"] == "budget" and 2 <= lo3["llm"]["requests"] < 24 and lo3["llm"]["fields"] > 0,
          "a slow model is cut off at its budget of seconds, keeping what it wrote in time (%.1fs, %s)"
          % (dt, {k: lo3["llm"][k] for k in ("requests", "answered", "fields", "stopped")}))
    # -- unreachable, or switched off: the built-in lore at once
    t0 = time.time()
    lo4 = L.llm_lore(client("http://127.0.0.1:9/v1"), SEED, hist, base, budget_s=120, wm=wm)
    dt = time.time() - t0
    same = {k: v for k, v in lo4.items() if k != "llm"} == {k: v for k, v in base.items() if k != "llm"}
    check(dt < 5.0 and lo4["llm"]["stopped"] == "unreachable" and lo4["source"] == "procedural" and same,
          "an unreachable endpoint: the built-in lore, at once (%.1fs, %s)" % (dt, lo4["llm"]["stopped"]))
    n0 = len(srv.requests)
    lo5 = L.llm_lore(client(url, enabled=False), SEED, hist, base, wm=wm)
    check(len(srv.requests) == n0 and lo5["source"] == "procedural" and "off" in lo5["llm"]["stopped"],
          "the language model switched off in Settings: not asked at all (%s)" % lo5["llm"]["stopped"])
    # -- cleaning
    c = L.clean_text
    check(c("<i>Hello</i> **brave** [world](http://x) ``now``", 200) == "Hello brave world now" and c("ok", 100) is None
          and c("As an AI language model I cannot do that.", 200) is None and len(c("Word. " * 200, 120) or "") <= 120
          and c("\"A whole quoted text here.\"", 100) == "A whole quoted text here." and c(42, 100) is None,
          "the model's strings: markup stripped, too short or out-of-character refused, long ones cut at a sentence, quotes unwrapped")


# ================================================================================================ 4. a world through the App
def wait_job(app, limit=240):
    t0 = time.time()
    while time.time() - t0 < limit:
        with app.lock:
            j = dict(app.job or {})
        if j.get("done") or j.get("error"):
            return j
        time.sleep(0.25)
    return {"error": "timeout"}


def app_checks(srv, url):
    from sentient.app import App
    from sentient.persist import writer
    from sentient.ai import social as SOC
    from sentient.world import lore as L
    data = tempfile.mkdtemp(prefix="lore_")
    app = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["endpoint"] = url
        app.settings["llm"]["timeout"] = 10
        app.llm.configure()
        marks = []
        orig = app.progress
        app.progress = lambda l, f: (marks.append((l, f)), orig(l, f))
        n0 = len(srv.requests)
        t0 = time.time()
        ok, d = app.new_world({"name": "Lore World", "seed": 99, "size": SIZE, "world": {"llm_lore": True}})
        j = wait_job(app)
        check(ok and not j.get("error") and app.session is not None, "a world is created with the option on (%.1fs, %s)" % (time.time() - t0, j.get("error")))
        s = app.session
        fr = [f for _, f in marks]
        lore_marks = [f for l, f in marks if "stor" in l.lower()]
        check(fr == sorted(fr) and lore_marks and 0.3 < min(lore_marks) and max(lore_marks) < 0.5,
              "the progress bar only grows, the lore written between the history and the towns (%.2f-%.2f)" % (min(lore_marks or [0]), max(lore_marks or [0])))
        check(len(srv.requests) > n0 and s.lore["source"] == "procedural+llm" and s.lore["llm"]["fields"] > 0,
              "the model wrote its lore while the world was made (%d requests, %d fields)" % (len(srv.requests) - n0, s.lore["llm"]["fields"]))
        check(s.meta.get("world_options", {}).get("llm_lore") is True, "world.json keeps the option")
        # the Lore tab
        code, book, _ = app.http_get("lore/book", {})
        hidden = {c["id"] for c in s.hist.civs if c.get("hidden")}
        check(code == 200 and book["peoples"] and not ({p["id"] for p in book["peoples"]} & hidden) and book["relations"] and book["towns"]
              and book["llm_asked"] and any(p.get("llm") for p in book["peoples"]),
              "GET /api/lore/book: the peoples (marked where the model wrote), their dealings, the nearest towns - no hidden people")
        ht = next((t for t in s.towns if t.get("hidden")), None)
        if ht is not None:
            with s.lock:
                s.discover_town(ht, by="you")
            code, book2, _ = app.http_get("lore/book", {})
            check(code == 200 and ht["civ"] in {p["id"] for p in book2["peoples"]} and any(p.get("heirs_note") for p in book2["lost_age"]),
                  "... a hidden people's lore is told once one of its towns is found")
        # people know their lore
        t1 = time.time()
        while not s.npcs.active and time.time() - t1 < 60:
            time.sleep(0.5)
        with s.lock:
            npcs = [n for n in s.npcs.active.values() if n.alive and not n.d.get("display")]
            n = npcs[0] if npcs else None
            per = SOC.persona_prompt(n, s.npcs, s.player.name, s.player.id) if n else ""
            leg = SOC.legend_say(random.Random(5), n, s.npcs) if n else None
            rep = SOC.template_reply(random.Random(5), n, "Tell me a legend of your people", s.npcs, s.player.id) if n else {}
        check(n is not None and "Your people's lore" in per and L.npc_line(s.lore, s.town_by_id.get(n.town), n.d.get("culture"), n.d.get("civ")) in per,
              "a person's persona carries one line of their people's lore (%s)" % (n.name if n else None))
        check(leg and rep.get("say") == leg, "asked for a legend with no model, they tell one (%r)" % (leg or "")[:90])
        # saved in lore.json, and back after a reload
        saved = json.loads(json.dumps(s.lore))
        app.unload()
        writer.flush()
        path = os.path.join(data, "saves", d, "lore.json")
        on_disk = json.load(open(path)) if os.path.exists(path) else None
        check(on_disk is not None and dig(on_disk) == dig(saved), "the lore is saved in lore.json")
        ok = app.load_world(d)
        j = wait_job(app)
        check(ok and not j.get("error") and app.session is not None and dig(app.session.lore) == dig(saved)
              and app.session.lore["source"] == "procedural+llm", "the world reloads with its lore, the model's included")
        # a world saved before lore existed: no lore.json (or a broken one) - it loads and gets the built-in lore
        built = L.build_lore(app.session.seed, app.session.hist, app.session.wm)
        app.unload()
        writer.flush()
        os.remove(path)
        ok = app.load_world(d)
        j = wait_job(app)
        check(ok and not j.get("error") and app.session is not None and app.session.lore and app.session.lore["source"] == "procedural"
              and dig(app.session.lore) == dig(built), "an older world without lore.json loads, and gets the built-in lore")
        app.unload()
        writer.flush()
        check(os.path.exists(path), "... which is saved for it from then on")
        with open(path, "w") as f:
            f.write("{not json")
        ok = app.load_world(d)
        j = wait_job(app)
        check(ok and not j.get("error") and app.session is not None and L.valid(app.session.lore), "a broken lore.json does not stop a world loading")
        app.unload()
        writer.flush()
        # a world made without the option never asks the model
        n0 = len(srv.requests)
        ok, d2 = app.new_world({"name": "Plain World", "seed": 99, "size": SIZE})
        j = wait_job(app)
        check(ok and not j.get("error") and len(srv.requests) == n0 and app.session.lore["source"] == "procedural"
              and app.session.lore["llm"] is None, "a world made without the option has the built-in lore and never asks the model")
        code, book, _ = app.http_get("lore/book", {})
        check(code == 200 and not book["llm_asked"] and not any(p.get("llm") for p in book["peoples"]), "... and its Lore tab says nothing of a storyteller")
    finally:
        if app is not None:
            try:
                app.unload()
            except Exception:
                pass
        writer.flush()
        shutil.rmtree(data, ignore_errors=True)


def main():
    t0 = time.time()
    srv, url = start_fake()
    try:
        wm, hist = option_checks()
        lore = procedural_checks(wm, hist)
        view_checks(wm, hist, lore)
        v1_checks()
        llm_checks(wm, hist, lore, srv, url)
        app_checks(srv, url)
    finally:
        srv.shutdown()
    print("\n%d failure(s)  (%.0f s)" % (len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(main())
