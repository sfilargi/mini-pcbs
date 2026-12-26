"""Compare kicad-cli exported netlist (kicadsexpr) with design.py."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from sexp import parse, find, findall
import design


def load_netlist(path):
    nl = parse(open(path).read())
    comps = {}
    for c in findall(find(nl, "components"), "comp"):
        ref = find(c, "ref")[1]
        comps[ref] = {
            "value": find(c, "value")[1],
            "footprint": (find(c, "footprint") or [None, ""])[1],
            "tstamp": [x[1] for x in findall(c, "tstamps")] or [None],
            "fields": {f[1][1]: (f[2] if len(f) > 2 else "") for f in findall(find(c, "fields") or [], "field")},
        }
    nets = {}
    for n in findall(find(nl, "nets"), "net"):
        name = find(n, "name")[1].lstrip("/")
        nodes = sorted((find(x, "ref")[1], find(x, "pin")[1]) for x in findall(n, "node"))
        nets[name] = nodes
    return comps, nets


def main(path):
    comps, nets = load_netlist(path)
    want = {k: sorted(v) for k, v in design.nets().items()}
    ok = True
    real = {k: v for k, v in nets.items() if not k.startswith("unconnected-") and not k.startswith("Net-(")}
    for k in sorted(set(want) | set(real)):
        if want.get(k) != real.get(k):
            ok = False
            print("MISMATCH", k, "\n  want", want.get(k), "\n  got ", real.get(k))
    stray = {k: v for k, v in nets.items() if k.startswith("Net-(")}
    if stray:
        ok = False
        print("unexpected auto-named nets:", stray)
    refs = {c["ref"] for c in design.COMPONENTS}
    missing = refs - set(comps)
    if missing:
        ok = False
        print("missing components:", missing)
    print("NETLIST OK" if ok else "NETLIST DIFFERS", f"({len(real)} nets, {len(comps)} components)")
    return ok


if __name__ == "__main__":
    import proj
    ok = main(sys.argv[1] if len(sys.argv) > 1 else f"{proj.OUT}/{proj.PROJ}.net")
    sys.exit(0 if ok else 1)
