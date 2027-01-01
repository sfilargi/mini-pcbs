"""Read symbol definitions and compute pin positions for placement."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from sexp import parse, find, findall, walk


class Pin:
    def __init__(self, num, name, etype, x, y, ang, length, unit):
        self.num, self.name, self.etype = num, name, etype
        self.x, self.y, self.ang, self.length, self.unit = x, y, ang, length, unit


class SymDef:
    def __init__(self, sexp):
        self.sexp = sexp
        self.name = sexp[1]
        self.pins = []
        self.power = find(sexp, "power") is not None
        xs, ys = [], []
        for sub in findall(sexp, "symbol"):
            # sub name like NAME_<unit>_<style>
            unit = int(sub[1].rsplit("_", 2)[-2])
            for e in sub:
                if not isinstance(e, list):
                    continue
                if e[0] == "pin":
                    at = find(e, "at")
                    ln = find(e, "length")
                    p = Pin(str(find(e, "number")[1]), str(find(e, "name")[1]), str(e[1]),
                            float(at[1]), float(at[2]), int(float(at[3])) if len(at) > 3 else 0,
                            float(ln[1]), unit)
                    self.pins.append(p)
                    xs.append(p.x); ys.append(p.y)
                for g in walk(e):
                    if isinstance(g, list) and g and g[0] in ("start", "end", "xy", "center"):
                        try:
                            xs.append(float(g[1])); ys.append(float(g[2]))
                        except (ValueError, IndexError):
                            pass
        self.bbox = (min(xs), min(ys), max(xs), max(ys)) if xs else (0, 0, 0, 0)

    def pin(self, key):
        for p in self.pins:
            if p.num == key:
                return p
        for p in self.pins:
            if p.name == key:
                return p
        raise KeyError(f"{self.name}: pin {key}")


def load(path):
    lib = parse(open(path).read())
    return {s[1]: SymDef(s) for s in findall(lib, "symbol")}


def xform(px, py, X, Y, rot, mirror_y=False):
    """lib (y-up) -> schematic (y-down) for symbol at (X,Y) rotated rot (CCW, degrees)."""
    if mirror_y:
        px = -px
    r = math.radians(rot)
    rx = px * math.cos(r) - py * math.sin(r)
    ry = px * math.sin(r) + py * math.cos(r)
    return (round(X + rx, 4), round(Y - ry, 4))


def outward(ang, rot, mirror_y=False):
    """Unit vector (schematic coords) pointing away from the body for a pin with lib angle `ang`."""
    a = math.radians(ang + 180)
    dx, dy = math.cos(a), math.sin(a)
    if mirror_y:
        dx = -dx
    r = math.radians(rot)
    rx = dx * math.cos(r) - dy * math.sin(r)
    ry = dx * math.sin(r) + dy * math.cos(r)
    return (round(rx), round(-ry))


if __name__ == "__main__":
    lib = load(sys.argv[1])
    for n, s in lib.items():
        x0, y0, x1, y1 = s.bbox
        print(f"{n:22s} pins={len(s.pins):3d} bbox x[{x0:.2f},{x1:.2f}] y[{y0:.2f},{y1:.2f}] "
              f"size {x1-x0:.1f}x{y1-y0:.1f}")
