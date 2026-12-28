"""
Schreibt einen Körper aus achsparallelen Quadern plus senkrechten Zylindern als STEP-Datei (AP214, mm).

Die ebenen Flächen werden zu großen Polygonen zusammengefasst, Zylinder sind echte Zylinderflächen.
Das Ergebnis ist ein geschlossener Volumenkörper (MANIFOLD_SOLID_BREP), den CAD-Programme und Slicer lesen.

zylinder: Liste aus
  ("loch", x, y, r, z0, z1)              durchgehendes Loch zwischen den Flächen z0 (unten) und z1 (oben)
  ("dom", x, y, r_aussen, r_innen, z0, z1)   Abstandshalter auf der Fläche z0 mit Sackloch bis z0
Zylinder dürfen keine Wand und keinen anderen Zylinder berühren.
"""
import collections

import numpy as np


def flaechen(solid):
    """Quader-Körper -> Liste (Achse, Vorzeichen, Schleifen); Schleifen = Eckpunkte, außen gegen den Uhrzeigersinn."""
    assert all(k == "box" for _, k, _ in solid.ops)
    ax = [np.unique(np.round(sorted(s), 4)) for s in (solid.xs, solid.ys, solid.zs)]
    mid = [0.5 * (a[1:] + a[:-1]) for a in ax]
    X, Y, Z = np.meshgrid(*mid, indexing="ij")
    occ = np.zeros(X.shape, bool)
    for mode, _, p in solid.ops:
        m = (X > p[0]) & (X < p[3]) & (Y > p[1]) & (Y < p[4]) & (Z > p[2]) & (Z < p[5])
        occ = occ | m if mode == "add" else occ & ~m
    occ = np.pad(occ, 1)

    comps = []
    for a in range(3):
        u, v = (a + 1) % 3, (a + 2) % 3                 # u x v = +a
        for sign in (1, -1):
            nb = np.roll(occ, -sign, axis=a)
            cells = {tuple(c - 1) for c in np.argwhere(occ & ~nb)}
            while cells:                                # zusammenhängende, ebene Zellflächen sammeln
                stack, comp = [cells.pop()], set()
                while stack:
                    c = stack.pop(); comp.add(c)
                    for k in (u, v):
                        for s in (1, -1):
                            n = list(c); n[k] += s; n = tuple(n)
                            if n in cells:
                                cells.remove(n); stack.append(n)
                half = set()
                for c in comp:
                    o = list(c); o[a] += sign > 0
                    q = []
                    for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        w = list(o); w[u] += du; w[v] += dv; q.append(tuple(w))
                    if sign < 0:
                        q.reverse()
                    for i in range(4):
                        e = (q[i], q[(i + 1) % 4])
                        if (e[1], e[0]) in half:
                            half.remove((e[1], e[0]))
                        else:
                            half.add(e)
                comps.append((a, sign, half))

    use = collections.Counter(tuple(sorted(e)) for _, _, h in comps for e in h)
    assert set(use.values()) == {2}, "Kante gehört nicht zu genau 2 Flächen"
    nachbarn = collections.defaultdict(set)
    for p, q in use:
        nachbarn[p].add(q); nachbarn[q].add(p)

    def ecke(p):                                        # echte Ecke oder nur Gitterpunkt auf einer geraden Kante
        n = list(nachbarn[p])
        return len(n) != 2 or sum(n[0][k] != n[1][k] for k in range(3)) != 1

    out = []
    for a, sign, half in comps:
        nxt = dict(half)
        assert len(nxt) == len(half), "Fläche berührt sich selbst in einem Punkt"
        loops = []
        while nxt:
            start = next(iter(nxt)); loop, p = [], start
            while p in nxt:
                loop.append(p); p = nxt.pop(p)
            loops.append([tuple(float(ax[k][w[k]]) for k in range(3)) for w in loop if ecke(w)])
        out.append((a, sign, loops))
    return out


def schreibe_step(path, name, solid, zylinder=()):
    ent = []

    def E(text):
        ent.append(text); return f"#{len(ent)}"
    num = lambda v: f"{round(float(v), 6) + 0.0:.6f}".rstrip("0")
    vec = lambda p: "(" + ",".join(num(c) for c in p) + ")"
    lst = lambda ids: "(" + ",".join(ids) + ")"
    pts, vtx, edges, dirs = {}, {}, {}, {}

    def P(p):
        p = tuple(round(c, 6) for c in p)
        if p not in pts:
            pts[p] = E(f"CARTESIAN_POINT('',{vec(p)})")
        return pts[p]

    def D(d):
        d = tuple(float(c) for c in d)
        if d not in dirs:
            dirs[d] = E(f"DIRECTION('',{vec(d)})")
        return dirs[d]

    def V(p):
        i = P(p)
        if i not in vtx:
            vtx[i] = E(f"VERTEX_POINT('',{i})")
        return vtx[i]

    def achse(p, n, ref):
        return E(f"AXIS2_PLACEMENT_3D('',{P(p)},{D(n)},{D(ref)})")

    def gerade(p, q):
        """Orientierte Kante p -> q, die Kante selbst wird von beiden Nachbarflächen geteilt."""
        k = (p, q) if p < q else (q, p)
        if k not in edges:
            d = np.subtract(k[1], k[0]); d = d / np.linalg.norm(d)
            ln = E(f"LINE('',{P(k[0])},{E(f'VECTOR({chr(39)}{chr(39)},{D(d)},1.)')})")
            edges[k] = E(f"EDGE_CURVE('',{V(k[0])},{V(k[1])},{ln},.T.)")
        return E(f"ORIENTED_EDGE('',*,*,{edges[k]},{'.T.' if k == (p, q) else '.F.'})")

    def kreis(x, y, r, z, ccw):
        k = ("k", x, y, r, z)
        if k not in edges:
            c = E(f"CIRCLE('',{achse((x, y, z), (0, 0, 1), (1, 0, 0))},{num(r)})")
            v = V((x + r, y, z))
            edges[k] = E(f"EDGE_CURVE('',{v},{v},{c},.T.)")
        return E(f"ORIENTED_EDGE('',*,*,{edges[k]},{'.T.' if ccw else '.F.'})")

    def rand(oes, aussen):
        return E(f"{'FACE_OUTER_BOUND' if aussen else 'FACE_BOUND'}('',{E(f'EDGE_LOOP({chr(39)}{chr(39)},{lst(oes)})')},.T.)")

    def ebene(p, n, raender):
        ref = (0, 1, 0) if n[0] else (1, 0, 0)
        return E(f"ADVANCED_FACE('',{lst(raender)},{E(f'PLANE({chr(39)}{chr(39)},{achse(p, n, ref)})')},.T.)")

    def mantel(x, y, r, z0, z1, aussen):
        a, b = (x + r, y, z0), (x + r, y, z1)
        if aussen:
            oes = [kreis(x, y, r, z0, True), gerade(a, b), kreis(x, y, r, z1, False), gerade(b, a)]
        else:
            oes = [kreis(x, y, r, z0, False), gerade(a, b), kreis(x, y, r, z1, True), gerade(b, a)]
        srf = E(f"CYLINDRICAL_SURFACE('',{achse((x, y, z0), (0, 0, 1), (1, 0, 0))},{num(r)})")
        return E(f"ADVANCED_FACE('',({rand(oes, True)}),{srf},{'.T.' if aussen else '.F.'})")

    # Kreisränder, die in vorhandene waagerechte Flächen geschnitten werden: (Vorzeichen, z) -> Kreise
    ausschnitt, faces = collections.defaultdict(list), []
    for z in zylinder:
        if z[0] == "loch":
            _, x, y, r, z0, z1 = z
            ausschnitt[(1, z1)].append((x, y, r)); ausschnitt[(-1, z0)].append((x, y, r))
            faces.append(mantel(x, y, r, z0, z1, False))
        else:
            _, x, y, ra, ri, z0, z1 = z
            ausschnitt[(1, z0)].append((x, y, ra))
            faces.append(mantel(x, y, ra, z0, z1, True))
            faces.append(mantel(x, y, ri, z0, z1, False))
            faces.append(ebene((x, y, z1), (0, 0, 1), [rand([kreis(x, y, ra, z1, True)], True), rand([kreis(x, y, ri, z1, False)], False)]))
            faces.append(ebene((x, y, z0), (0, 0, 1), [rand([kreis(x, y, ri, z0, True)], True)]))

    offen = sum(len(v) for v in ausschnitt.values())
    for a, sign, loops in flaechen(solid):
        n = [0, 0, 0]; n[a] = sign
        u, v = (a + 1) % 3, (a + 2) % 3
        flaeche = lambda l: sign * 0.5 * sum(p[u] * q[v] - q[u] * p[v] for p, q in zip(l, l[1:] + l[:1]))
        loops = sorted(loops, key=flaeche, reverse=True)
        assert flaeche(loops[0]) > 0 and all(flaeche(l) < 0 for l in loops[1:])
        r_ = [rand([gerade(p, q) for p, q in zip(l, l[1:] + l[:1])], i == 0) for i, l in enumerate(loops)]
        if a == 2:
            L = loops[0]; xs, ys = [p[0] for p in L], [p[1] for p in L]
            for x, y, r in ausschnitt.get((sign, round(L[0][2], 4)), []):
                if min(xs) < x - r and x + r < max(xs) and min(ys) < y - r and y + r < max(ys):
                    r_.append(rand([kreis(x, y, r, L[0][2], sign < 0)], False)); offen -= 1
        faces.append(ebene(loops[0][0], n, r_))
    assert offen == 0, "Zylinder liegt nicht genau in einer Fläche"

    brep = E(f"MANIFOLD_SOLID_BREP('{name}',{E(f'CLOSED_SHELL({chr(39)}{chr(39)},{lst(faces)})')})")
    lu = E("(LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.))")
    au = E("(NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.))")
    su = E("(NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT())")
    unc = E(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-05),{lu},'distance_accuracy_value','')")
    ctx = E(f"(GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT(({unc})) "
            f"GLOBAL_UNIT_ASSIGNED_CONTEXT(({lu},{au},{su})) REPRESENTATION_CONTEXT('',''))")
    shape = E(f"ADVANCED_BREP_SHAPE_REPRESENTATION('{name}',({achse((0, 0, 0), (0, 0, 1), (1, 0, 0))},{brep}),{ctx})")
    app = E("APPLICATION_CONTEXT('automotive design')")
    E(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,{app})")
    prod = E(f"PRODUCT('{name}','{name}','',({E(f'PRODUCT_CONTEXT({chr(39)}{chr(39)},{app},{chr(39)}mechanical{chr(39)})')}))")
    E(f"PRODUCT_RELATED_PRODUCT_CATEGORY('part','',({prod}))")
    form = E(f"PRODUCT_DEFINITION_FORMATION('','',{prod})")
    pdc = E(f"PRODUCT_DEFINITION_CONTEXT('part definition',{app},'design')")
    pdef = E(f"PRODUCT_DEFINITION('design','',{form},{pdc})")
    E(f"SHAPE_DEFINITION_REPRESENTATION({E(f'PRODUCT_DEFINITION_SHAPE({chr(39)}{chr(39)},{chr(39)}{chr(39)},{pdef})')},{shape})")

    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION((''),'2;1');\n"
                f"FILE_NAME('{name}.step','2026-01-01T00:00:00',(''),(''),'step_export.py','','');\n"
                "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n")
        f.writelines(f"#{i + 1}={t};\n" for i, t in enumerate(ent))
        f.write("ENDSEC;\nEND-ISO-10303-21;\n")
    return len(faces)
