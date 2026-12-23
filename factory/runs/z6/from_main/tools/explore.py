"""explore.py <out dir> <sizes> <pair>...: builds each "D2/D3[;form=value...]" in each size; prints strict errors, rooms missing or new,
contacts and links that differ from today's plan, columns where two decks are not apart, extents; sheets of decks 2 and 3 (and 1 on demand)."""
import json, os, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vtool as V
out, sizes, pairs = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]
decks = [int(c) for c in os.environ.get("DECKS", "23")]
px = int(os.environ.get("PX", "5"))
doctrine = os.environ.get("DOC", "harvest")
os.makedirs(out, exist_ok=True)
base = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "base_contacts.json")))
def norm(n):
    return "ring_alcove" if n.startswith("ring_alcove") else n
def auto(n):
    return n[:3] in ("d1_", "d2_", "d3_")
for pr in pairs:
    head, *fs = pr.split(";")
    d2, d3 = head.split("/")
    forms = {}
    for f in fs:
        k, v = f.split("=", 1)
        forms[k] = eval(v) if v[:1] in "{[0123456789T" else v
    var = V.spec(d2, d3, **forms)
    items = []
    for size in sizes:
        t0 = time.time()
        tag = "%s %s" % (pr, size)
        try:
            h, plan, spans = V.build(var, size, doctrine)
        except Exception as e:
            print("ERR ", tag, type(e).__name__, str(e)[:300])
            if not isinstance(e, AssertionError):
                traceback.print_exc(limit=-4, file=sys.stdout)
            try:
                h, plan, spans = V.build(var, size, doctrine, strict=False)
            except Exception as e2:
                print("ERR2", tag, type(e2).__name__, str(e2)[:300])
                continue
        b = base[size]
        c = {k for k in V.contacts(plan, spans) if not auto(k[0]) and not auto(k[1])}
        c = {tuple(sorted((norm(a), norm(q)))) for a, q in c}
        c0 = {tuple(sorted((norm(a), norm(q)))) for a, q in b["contacts"] if not auto(a) and not auto(q)}
        l = {tuple(sorted((norm(a), norm(q)))) for a, q, _ in plan["links"] if not auto(a) and not auto(q)}
        l0 = {tuple(sorted((norm(a), norm(q)))) for a, q in b["links"] if not auto(a) and not auto(q)}
        r, r0 = set(plan["rooms"]), set(b["rooms"])
        sep = V.separation(plan)
        ex, box = plan["extent"], V.G2.EXTENT_BOX[size]
        inside = box[0] <= ex[0] and box[1] <= ex[1] and ex[2] <= box[2] and ex[3] <= box[3]
        print("%s %-34s %.1fs ext %s%s sep %d%s doors %d tanks %d alcoves %d stations %d tubes %d reach %d" % (
            "ok  " if inside and not sep else "BAD ", tag, time.time() - t0, ex, "" if inside else " OUTSIDE " + str(box), len(sep), sep[:3] if sep else "",
            len(plan["doors"]), len(plan["tanks"]), sum(1 for a in plan["alcoves"] if a["spec"] is None), len(plan["stations"]), len(plan["tubes"]), len(h.reach)))
        for what, s in (("contacts new", c - c0), ("contacts gone", c0 - c), ("links new", l - l0), ("links gone", l0 - l), ("rooms new", r - r0), ("rooms gone", r0 - r)):
            s = [q for q in s if not (isinstance(q, str) and auto(q))]
            if s:
                print("       %-13s %s" % (what, sorted(s)))
        items.append((tag, h, plan))
    for dk in decks:
        if items:
            fn = os.path.join(out, "%s_d%d.png" % (pr.replace("/", "_").replace(";", "+").replace("=", "-").replace("{", "").replace("}", "").replace("'", "").replace(":", "").replace(" ", ""), dk))
            V.sheet(items, fn, deck=dk, px=px)
    sys.stdout.flush()
