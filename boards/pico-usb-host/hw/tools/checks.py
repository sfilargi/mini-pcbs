"""Voltage drop and current density in the real copper at full load, in every power net. In the container from hw/.
Each net: 0.1 mm grid (ground and VBUS: 0.2) over the filled areas of both layers, pads and vias join the layers, currents enter and leave at the pads."""
import os, sys
os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"      # build.sh runs the cases side by side
import numpy as np, pcbnew
sys.path.insert(0, os.path.dirname(__file__))
import proj
b = pcbnew.LoadBoard(proj.PROJ + ".kicad_pcb"); OX, OY, W, H = 100.0, 60.0, 30.0, 77.0
RS = 1.72e-8 * 1.2 / 35e-6                      # ohm per square: 1 oz copper at about 75 C (own calculation)
LAY = (pcbnew.F_Cu, pcbnew.B_Cu)
pads = {(f.GetReference(), p.GetNumber(), i): p for f in b.GetFootprints() for i, p in enumerate(f.Pads())}
def solve(net, src, dst):
    """Largest drop between any source and any sink hole. src / dst: {(ref, pad): ampere}. Current of a pad number is shared by its holes."""
    G = 0.2 if net in ("GND", "VBUS") else 0.1; nx, ny = round(W/G), round(H/G)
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
    for t in b.GetTracks():
        if isinstance(t, pcbnew.PCB_VIA) or t.GetNetname() != "/" + net: continue
        (ax, ay), (bx, by) = ((q.x/1e6, q.y/1e6) for q in (t.GetStart(), t.GetEnd())); dx, dy = bx-ax, by-ay; PX, PY = np.meshgrid(X, Y)
        s = np.clip(((PX-ax)*dx + (PY-ay)*dy)/(dx*dx + dy*dy), 0, 1); cu[LAY.index(t.GetLayer())] |= np.hypot(PX-ax-s*dx, PY-ay-s*dy) <= t.GetWidth()/2e6
    group = -np.ones((2, ny, nx), int); ng = 0; at = {}
    items = [(k, p) for k, p in pads.items() if p.GetNetname() == "/" + net] + [(("via", str(n), n), t) for n, t in enumerate(b.GetTracks()) if isinstance(t, pcbnew.PCB_VIA) and t.GetNetname() == "/" + net]
    for k, p in items:
        c = p.GetPosition(); r = (min(p.GetSize().x, p.GetSize().y) if k[0] != "via" else p.GetWidth(pcbnew.F_Cu))/2e6
        disc = (X[None, :] - c.x/1e6)**2 + (Y[:, None] - c.y/1e6)**2 <= r*r; lay = slice(None)
        if k[0] != "via" and p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD:                # reflowed pad: its rectangle, top only
            q = p.GetBoundingBox(); lay = slice(0, 1); disc = (X[None, :] >= q.GetLeft()/1e6) & (X[None, :] <= q.GetRight()/1e6) & (Y[:, None] >= q.GetTop()/1e6) & (Y[:, None] <= q.GetBottom()/1e6)
        cu[lay, disc] = True; m = np.zeros(cu.shape, bool); m[lay, disc] = True
        for o in np.unique(group[m]):                                                   # touching pads and vias in pads: one node
            if o >= 0: group[group == o] = ng
        group[m] = ng
        at.setdefault(k[:2], []).append((c.x/1e6, c.y/1e6)); ng += 1
    idx = -np.ones(cu.shape, int); idx[group >= 0] = group[group >= 0]; free = cu & (group < 0); idx[free] = ng + np.arange(free.sum()); n = ng + int(free.sum())
    I = np.zeros(n)
    for v in at.values(): v[:] = sorted({group[0].ravel()[np.argmin(np.hypot(*(np.meshgrid(X, Y)[0]-x, np.meshgrid(X, Y)[1]-y)).ravel())] for x, y in v})
    used = at.__getitem__
    for spec, s in ((src, 1), (dst, -1)):
        for k, a in spec.items():
            for g in used(k): I[g] += s*a/len(used(k))
    e = [(idx[:, :, :-1], idx[:, :, 1:]), (idx[:, :-1, :], idx[:, 1:, :])]
    a = np.concatenate([x.ravel() for x, _ in e]); c = np.concatenate([y.ravel() for _, y in e]); ok = (a >= 0) & (c >= 0) & (a != c); a, c = a[ok], c[ok]
    deg = np.bincount(a, minlength=n) + np.bincount(c, minlength=n); live = deg > 0
    L = lambda v: deg*v - np.bincount(a, v[c], n) - np.bincount(c, v[a], n)
    M = np.where(live, 1/np.maximum(deg, 1), 0); v = np.zeros(n); r = I.copy(); z = M*r; p = z.copy(); rz = r@z       # conjugate gradient, Jacobi
    for it in range(12000):
        Ap = L(p); al = rz/(p@Ap); v += al*p; r -= al*Ap
        if np.abs(r).max() < 1e-7: break
        z = M*r; rn = r@z; p = z + rn/rz*p; rz = rn
    assert np.abs(r).max() < 1e-4, (net, "not solved, open copper?", np.abs(r).max())
    J = np.abs(v[a]-v[c])/G                                          # A per mm width
    far = np.ones(len(a), bool); far[(a < ng) | (c < ng)] = False
    vs, vd = ([v[g] for k in spec for g in used(k)] for spec in (src, dst))
    return (max(vs) - min(vd))*RS*1000, np.percentile(J[far], 99.9), n
# U1 gives 1.3 A typ. in boost (SLVSA92C 7.5). Input then 1.3 x 5.25 V / 85 % / 4.4 V = 1.8 A. Coil: average limit 2.5 A max.
O, N, S = 1.3, 1.9, 2.5
J3V, J3G = ("J3", "A9"), ("J3", "A12"); J3V2, J3G2 = ("J3", "B9"), ("J3", "B12"); P11 = ("U1", "11")
CASES = {"VIN": ("VIN", {J3V: N/2, J3V2: N/2}, {("U1", "2"): N}), "SW1": ("SW1", {("U1", "1"): S}, {("L1", "1"): S}), "SW2": ("SW2", {("L1", "2"): S}, {("U1", "10"): S}),
         "5V": ("5V", {("U1", "9"): O}, {("JP1", "1"): O}), "VBUS": ("VBUS", {("JP1", "2"): O}, {("U3", "40"): O}),
         "GND-IN": ("GND", {P11: N}, {J3G: N/2, J3G2: N/2}), "GND-OUT": ("GND", {("U3", "38"): O/2, ("U3", "3"): O/2}, {P11: O})}
def rules():
    """Layout rules of SLVSA92C 11.1 (capacitors and coil as close as possible) as distances between pad edges, mm."""
    f = {x.GetReference(): x for x in b.GetFootprints()}; bad = 0
    def edge(a, c):
        q, r = (next(p for p in f[x].Pads() if p.GetNumber() == n).GetBoundingBox() for x, n in (a, c))
        d = [max(0, max(getattr(q, l)(), getattr(r, l)()) - min(getattr(q, h)(), getattr(r, h)()))/1e6 for l, h in (("GetLeft", "GetRight"), ("GetTop", "GetBottom"))]; return (d[0]**2 + d[1]**2)**.5
    for name, a, c, lim in (("C1 to VIN pin", ("C1", "1"), ("U1", "2"), 1), ("C1 ground to pin 4", ("C1", "2"), ("U1", "4"), 1), ("C3 to VOUT pin", ("C3", "1"), ("U1", "9"), 1), 
                            ("coil to pin 1", ("L1", "1"), ("U1", "1"), 2), ("coil to pin 10", ("L1", "2"), ("U1", "10"), 2), ("C6 to VAUX pin", ("C6", "1"), ("U1", "6"), 3), ("D1 to socket", ("D1", "1"), ("J3", "B9"), 3)):
        d = edge(a, c); bad += d > lim; print(f"{name:22s} {d:4.2f} mm, limit {lim}  {'OK' if d <= lim else 'FAIL'}")
    g, v, e = f["C3"].FindPadByNumber("2").GetBoundingBox(), f["C3"].FindPadByNumber("1").GetBoundingBox(), f["C5"].FindPadByNumber("2").GetBoundingBox()
    n = sum(isinstance(t, pcbnew.PCB_VIA) and t.GetNetname() == "/GND" and g.GetRight() < t.GetPosition().x < v.GetLeft() and g.GetTop() < t.GetPosition().y < e.GetBottom() for t in b.GetTracks())
    bad += n < 3; print(f"ground vias between the pads of C3 and C5: {n}, at least 3  {'OK' if n >= 3 else 'FAIL'}")
    q = f["U1"].FindPadByNumber("7").GetBoundingBox(); z = next(z for z in b.Zones() if z.GetZoneName() == "GND top").GetFilledPolysList(pcbnew.F_Cu)
    ok = not any(z.Collide(pcbnew.VECTOR2I(x, q.GetBottom()), pcbnew.FromMM(0.2)) for x in (q.GetLeft(), q.GetCenter().x, q.GetRight())); bad += not ok
    print(f"pin 7 (control ground) 0.2 mm or more from the ground of C3  {'OK' if ok else 'FAIL'}")
    m = []                                                                              # solder mask strips between openings: DRC does not see them
    for x in b.GetFootprints():
        for p in x.Pads():
            if p.IsOnLayer(pcbnew.F_Mask): q = p.GetBoundingBox(); q.Inflate(p.GetSolderMaskExpansion(pcbnew.F_Cu)); m.append((q, x.GetReference() + "." + p.GetNumber()))
    w = []
    for i, (q, n) in enumerate(m):
        for r, o in m[:i]:
            dx = max(q.GetLeft(), r.GetLeft()) - min(q.GetRight(), r.GetRight()); dy = max(q.GetTop(), r.GetTop()) - min(q.GetBottom(), r.GetBottom()); e = (max(dx, 0)**2 + max(dy, 0)**2)**.5/1e6
            if e > 0.001: w.append((e, n, o))
    bad += min(w)[0] < .115; print(f"thinnest mask strip     {min(w)[0]:4.2f} mm ({min(w)[1]} {min(w)[2]}), limit 0.10 (JLCPCB, green)  {'OK' if min(w)[0] >= .115 else 'FAIL'}")
    c = f["U1"].GetPosition(); n = sum(isinstance(t, pcbnew.PCB_VIA) and abs(t.GetPosition().x-c.x) < 1.07e6 and abs(t.GetPosition().y-c.y) < .85e6 for t in b.GetTracks())
    bad += n < 5; print(f"vias in the centre pad   {n}, at least 5  {'OK' if n >= 5 else 'FAIL'}"); return bad
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    bad = rules(); ks = sys.argv[1:] or list(CASES)
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(solve, *zip(*(CASES[k] for k in ks))))
    for k, (mv, j, n) in zip(ks, res):
        a = sum(CASES[k][1].values()); ok = mv < 30; bad += not ok
        print(f"{k:8s} {a:.1f} A: drop {mv:5.1f} mV, loss {mv*a:5.1f} mW, 99.9 % of the copper carries less than {j:4.1f} A per mm width  {'OK' if ok else 'FAIL'}")
    sys.exit(bool(bad))
