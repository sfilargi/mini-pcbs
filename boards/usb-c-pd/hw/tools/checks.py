"""Voltage drop and current density in the real copper at full load, for J1 fitted as terminal and as JST. In the container from hw/.
Each net: 0.2 mm grid over the filled areas of both layers, pads and vias join the layers, currents enter and leave at the pads."""
import os, sys
os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"      # build.sh runs the cases side by side
import numpy as np, pcbnew
sys.path.insert(0, os.path.dirname(__file__))
import proj
b = pcbnew.LoadBoard(proj.PROJ + ".kicad_pcb"); G, OX, OY, W, H = 0.2, 100.0, 60.0, 34.0, 58.5
RS = 1.72e-8 * 1.2 / 35e-6                      # ohm per square: 1 oz copper at about 75 C (own calculation)
nx, ny = int(W/G), int(H/G); LAY = (pcbnew.F_Cu, pcbnew.B_Cu)
pads = {(f.GetReference(), p.GetNumber(), i): p for f in b.GetFootprints() for i, p in enumerate(f.Pads())}
def solve(net, src, dst, jst=False):
    pick = lambda hs: (min if jst else max)(hs, key=lambda h: h[1])
    """Largest drop between any source and any sink hole. src / dst: {(ref, pad): ampere}. Current of a pad number is shared by the holes of the module's row; J1: one hole pattern, terminal (T, larger pad) or JST."""
    cu = np.zeros((2, ny, nx), bool); zs = [[z.GetFilledPolysList(l) for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname() == "/" + net and z.GetLayer() == l] for l in LAY]
    X, Y = OX + (np.arange(nx)+.5)*G, OY + (np.arange(ny)+.5)*G
    for l in (0, 1):
        for poly in zs[l]:                                            # scanline fill, even-odd over outlines and holes
            es = []
            for o in range(poly.OutlineCount()):
                for ch in [poly.Outline(o)] + [poly.Hole(o, h) for h in range(poly.HoleCount(o))]:
                    q = np.array([(ch.CPoint(k).x/1e6, ch.CPoint(k).y/1e6) for k in range(ch.PointCount())]); es.append(np.hstack([q, np.roll(q, -1, 0)]))
            x0, y0, x1, y1 = np.vstack(es).T
            for j, y in enumerate(Y):
                m = (y0 > y) != (y1 > y); xs = np.sort(x0[m] + (y-y0[m])*(x1[m]-x0[m])/(y1[m]-y0[m]))
                cu[l, j] |= np.searchsorted(xs, X) % 2 == 1
    group = -np.ones((2, ny, nx), int); ng = 0; at = {}
    items = [(k, p) for k, p in pads.items() if p.GetNetname() == "/" + net] + [(("via", str(n), n), t) for n, t in enumerate(b.GetTracks()) if isinstance(t, pcbnew.PCB_VIA) and t.GetNetname() == "/" + net]
    for k, p in items:
        c = p.GetPosition(); r = (min(p.GetSize().x, p.GetSize().y) if k[0] != "via" else p.GetWidth(pcbnew.F_Cu))/2e6
        disc = (X[None, :] - c.x/1e6)**2 + (Y[:, None] - c.y/1e6)**2 <= r*r; cu[:, disc] = True; group[:, disc] = ng
        at.setdefault(k[:2], []).append((ng, r, c.y)); ng += 1
    idx = -np.ones(cu.shape, int); idx[group >= 0] = group[group >= 0]; free = cu & (group < 0); idx[free] = ng + np.arange(free.sum()); n = ng + int(free.sum())
    I = np.zeros(n)
    def used(k):                                                      # holes that carry the current: J1 one pattern, U1 the header pin only (larger y), without the optional wire
        return [pick(at[k])] if k[0] == "J1" else [max(at[k], key=lambda h: h[2])] if k[0] == "U1" else at[k]
    for spec, s in ((src, 1), (dst, -1)):
        for k, a in spec.items():
            for g, *_ in used(k): I[g] += s*a/len(used(k))
    e = [(idx[:, :, :-1], idx[:, :, 1:]), (idx[:, :-1, :], idx[:, 1:, :])]
    a = np.concatenate([x.ravel() for x, _ in e]); c = np.concatenate([y.ravel() for _, y in e]); ok = (a >= 0) & (c >= 0) & (a != c); a, c = a[ok], c[ok]
    deg = np.bincount(a, minlength=n) + np.bincount(c, minlength=n); live = deg > 0
    L = lambda v: deg*v - np.bincount(a, v[c], n) - np.bincount(c, v[a], n)
    M = np.where(live, 1/np.maximum(deg, 1), 0); v = np.zeros(n); r = I.copy(); z = M*r; p = z.copy(); rz = r@z       # conjugate gradient, Jacobi
    for it in range(6000):
        Ap = L(p); al = rz/(p@Ap); v += al*p; r -= al*Ap
        if np.abs(r).max() < 1e-7: break
        z = M*r; rn = r@z; p = z + rn/rz*p; rz = rn
    assert np.abs(r).max() < 1e-4, (net, "not solved, open copper?", np.abs(r).max())
    J = np.abs(v[a]-v[c])/G                                          # A per mm width
    far = np.ones(len(a), bool); far[(a < ng) | (c < ng)] = False
    vs, vd = ([v[g] for k in spec for g, *_ in used(k)] for spec in (src, dst))
    return (max(vs) - min(vd))*RS*1000, np.percentile(J[far], 99.9), n
Iin = 2.25
CASES = {"VIN": ("VIN", {("U1", "3"): Iin}, {("U2", "1"): Iin*.6, ("U3", "1"): Iin*.4}), "5V": ("5V", {("U2", "3"): 3}, {("J1", "1"): 3}), "3V3": ("3V3", {("U3", "3"): 3}, {("J1", "4"): 3}),
         "GND-IN": ("GND", {("U2", "2"): Iin*.6, ("U3", "2"): Iin*.4}, {("U1", "4"): Iin}), "GND-OUT": ("GND", {("J1", "2"): 3, ("J1", "3"): 3}, {("U2", "4"): 3, ("U3", "4"): 3}),
         "GND-ALL": ("GND", {("J1", "2"): 3, ("J1", "3"): 3, ("U2", "2"): Iin*.6, ("U3", "2"): Iin*.4}, {("U2", "4"): 3, ("U3", "4"): 3, ("U1", "4"): Iin})}
if __name__ == "__main__":
    k = sys.argv[1]; bad = 0
    for jst in ((False, True) if k in ("5V", "3V3", "GND-OUT", "GND-ALL") else (False,)):
        mv, j, n = solve(*CASES[k], jst); ok = mv < 30 and j < 4; bad += not ok
        print(f"{k:8s}{'JST ' if jst else '':5s}drop {mv:5.1f} mV, 99.9 % of the copper carries less than {j:4.2f} A per mm width  {'OK' if ok else 'FAIL'}")
    sys.exit(bool(bad))
