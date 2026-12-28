"""
Gehäuse-Variante E "einfache Box": Wanne + glatter, geschlossener Deckel, zum 3D-Drucken.

- Unterteil: Wanne mit 4 Abstandshaltern. Die Kabelöffnungen sind nach oben offen (keine Brücken beim Druck).
- Deckel: geschlossene Platte ohne Displayfenster. Drei Laschen füllen die Kabelöffnungen von oben,
  sodass nur flache Schlitze für die Kabel bleiben.
- Verschluss: 4 Rastnasen außen am Steckrand (2 links, 2 rechts) rasten in Mulden in der Wand ein. Beim
  Zudrücken gibt die Wand nach. Zum Öffnen in der Griffkerbe links hebeln.
- Keine Stützen: Nasen und Mulden haben 45-Grad-Schrägen (Stufen von einer Druckschicht).

Erzeugt in diesem Ordner: unterteil.step, deckel.step, unterteil.stl, deckel.stl (alle in Drucklage),
vorschau.png, vorschau_mit_platine.png.

    & "$env:LOCALAPPDATA\\Programs\\KiCad\\10.0\\bin\\python.exe" -X utf8 hardware\\gehaeuse_varianten\\e_einfach\\box.py

Koordinaten wie im ersten Gehäuse: x nach rechts, y nach hinten (Pumpen-Seite), z nach oben, in mm.
"""
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "gehaeuse"))
import gehaeuse as G                       # noqa: E402
import vorschau_platine as VP              # noqa: E402
from step_export import schreibe_step      # noqa: E402

# --- Maße (hier anpassen) -----------------------------------------------------------------
WALL = 2.0          # Wandstärke
FLOOR = 2.0         # Bodenstärke
GAP = 1.0           # Luft zwischen Platine und Wand
STANDOFF_H = 5.0    # Platine liegt so hoch über dem Boden
STANDOFF_D = 6.0
SCREW_D = 2.5       # Bohrung (5 mm tief) für Blechschraube 2,9 x 6,5 mm
HEADROOM = 22.0     # Platine-Oberseite bis Deckel (Dupont-Stecker auf J10: 17 mm)
DRAIN_D = 4.0       # 4 Ablauflöcher im Boden (Kondenswasser)

LID_T = 2.0         # Deckelplatte
LIP_W, LIP_H = 1.6, 5.0   # Steckrand innen
LIP_CLEAR = 0.3     # Spiel Steckrand - Wand
SNAP = 0.8          # Rastnase steht so weit vor (greift SNAP - LIP_CLEAR = 0,5 mm in die Wand); Vielfaches von 0,2
SNAP_W = 10.0       # Breite einer Nase
SNAP_Y = (18.0, 64.0)     # Mitten der Nasen an der linken und rechten Wand
SNAP_PLAY = 0.1     # Luft in der Mulde
LAYER = 0.2         # Stufenhöhe der Schrägen = eine Druckschicht
GRIP_W, GRIP_D, GRIP_H = 14.0, 1.2, 1.6   # Griffkerbe außen oben in der linken Wand
TONGUE_CLEAR = 0.4  # seitliches Spiel der Laschen in den Öffnungen
CABLE_H = 10.0      # Höhe der Kabelschlitze vorne und hinten (Kabel bis 8 mm)

OFS = WALL + GAP
OX, OY = G.PCB_W + 2 * OFS, G.PCB_H + 2 * OFS
Z_PCB_BOT = FLOOR + STANDOFF_H
Z_PCB_TOP = Z_PCB_BOT + G.PCB_T
OZ = round(Z_PCB_TOP + HEADROOM, 2)


def pcb(px, py):
    return OFS + px, OFS + (G.PCB_H - py)


HOLES = [pcb(x, y) for x, y in ((3.5, 3.5), (96.5, 3.5), (3.5, 76.5), (96.5, 76.5))]
DRAINS = [pcb(x, y) for x, y in ((20, 20), (80, 20), (20, 60), (80, 60))]
USB_Y = pcb(0, 42.7)[1]
Z_SLOT = Z_PCB_TOP + 1.5
# (Wand, von, bis, Unterkante, Oberkante des fertigen Schlitzes)
SLOTS = [
    ("hinten", OFS + 7.5, OFS + 89.0, Z_SLOT, Z_SLOT + CABLE_H),              # 12 V + 4 Pumpen
    ("vorne", OFS + 7.0, OFS + 93.0, Z_SLOT, Z_SLOT + CABLE_H),               # 4 Sensoren + Displaykabel
    ("rechts", USB_Y - 7.0, USB_Y + 7.0, Z_PCB_TOP + 5.0, Z_PCB_TOP + 18.0),  # USB
]


def wall_box(wall, a, b, d0, d1, z0, z1):
    """Quader an einer Wand; d0/d1 = Tiefe von der Außenseite nach innen."""
    if wall == "vorne":
        return a, d0, z0, b, d1, z1
    if wall == "hinten":
        return a, OY - d1, z0, b, OY - d0, z1
    return OX - d1, a, z0, OX - d0, b, z1


def nase():
    """{Schicht k: Vorsprung}, Schicht k reicht von OZ - (k+1)*LAYER bis OZ - k*LAYER; 45 Grad auf und ab."""
    n = round(SNAP / LAYER)
    prof = [LAYER * i for i in range(1, n)] + [SNAP, SNAP] + [LAYER * i for i in range(n - 1, 0, -1)]
    k0 = round(LIP_H / LAYER) - 2 - len(prof)                    # endet 0,4 mm über dem unteren Rand
    return {k0 + i: round(v, 3) for i, v in enumerate(prof)}


def schicht(k):
    return round(OZ - (k + 1) * LAYER, 3), round(OZ - k * LAYER, 3)


def unterteil():
    s = G.Solid()
    s.box(0, 0, 0, OX, OY, OZ)
    s.box(WALL, WALL, FLOOR, OX - WALL, OY - WALL, OZ + 1, sub=True)
    for x, y in HOLES:
        s.cyl(x, y, STANDOFF_D / 2, FLOOR - 0.01, Z_PCB_BOT)
        s.cyl(x, y, SCREW_D / 2, FLOOR, Z_PCB_BOT + 1, sub=True)
    for x, y in DRAINS:
        s.cyl(x, y, DRAIN_D / 2, -1, FLOOR + 1, sub=True)
    for wall, a, b, z0, _ in SLOTS:
        s.box(*wall_box(wall, a, b, -1, WALL + 0.5, z0, OZ + 1), sub=True)
    prof = nase()
    for k in range(min(prof) - 1, max(prof) + 2):                # Mulden: Nase + Spiel, auch 1 Schicht nach oben/unten
        t = round(max(prof.get(j, 0) for j in (k - 1, k, k + 1)) - LIP_CLEAR + SNAP_PLAY, 3)
        if t <= 0.01:
            continue
        z0, z1 = schicht(k)
        for y in SNAP_Y:
            a, b = y - SNAP_W / 2 - 0.4, y + SNAP_W / 2 + 0.4
            s.box(WALL - t, a, z0, WALL + 0.5, b, z1, sub=True)
            s.box(OX - WALL - 0.5, a, z0, OX - WALL + t, b, z1, sub=True)
    s.box(-1, OY / 2 - GRIP_W / 2, OZ - GRIP_H, GRIP_D, OY / 2 + GRIP_W / 2, OZ + 1, sub=True)   # Griffkerbe
    return s


def deckel():
    """Eingebaute Lage: Platte von OZ bis OZ + LID_T, Steckrand und Laschen darunter."""
    s = G.Solid()
    s.box(0, 0, OZ, OX, OY, OZ + LID_T)
    i, k = WALL + LIP_CLEAR, WALL + LIP_CLEAR + LIP_W
    s.box(i, i, OZ - LIP_H, OX - i, OY - i, OZ)
    s.box(k, k, OZ - LIP_H - 1, OX - k, OY - k, OZ, sub=True)
    for wall, a, b, _, z1 in SLOTS:
        s.box(*wall_box(wall, a + TONGUE_CLEAR, b - TONGUE_CLEAR, 0, k, z1, OZ))
    for j, v in nase().items():
        z0, z1 = schicht(j)
        for y in SNAP_Y:
            s.box(i - v, y - SNAP_W / 2, z0, i, y + SNAP_W / 2, z1)
            s.box(OX - i, y - SNAP_W / 2, z0, OX - i + v, y + SNAP_W / 2, z1)
    return s


def drucklage(q):
    """Deckel um 180 Grad um die x-Achse drehen: Außenseite aufs Druckbett."""
    r = q.copy()
    r[:, :, 1] = OY - q[:, :, 1]
    r[:, :, 2] = OZ + LID_T - q[:, :, 2]
    return r


def gedreht(sd):
    """Deckel als Quader-Körper in Drucklage, wie drucklage(): 180 Grad um die x-Achse."""
    lid, H = G.Solid(), OZ + LID_T
    r = lambda v: round(v, 4)
    for mode, _, (x0, y0, z0, x1, y1, z1) in sd.ops:
        lid.box(x0, r(OY - y1), r(H - z1), x1, r(OY - y0), r(H - z0), sub=mode == "sub")
    return lid


def step_dateien(su, sd):
    """Beide Teile einzeln als STEP, in Drucklage, mit echten runden Bohrungen."""
    wanne = G.Solid()
    for mode, kind, p in su.ops:
        if kind == "box":
            wanne.box(*p, sub=mode == "sub")
    zyl = [("dom", x, y, STANDOFF_D / 2, SCREW_D / 2, FLOOR, Z_PCB_BOT) for x, y in HOLES]
    zyl += [("loch", x, y, DRAIN_D / 2, 0.0, FLOOR) for x, y in DRAINS]
    lid = gedreht(sd)
    for datei, name, s, z in (("unterteil.step", "Bewaesserung_Box_Unterteil", wanne, zyl),
                              ("deckel.step", "Bewaesserung_Box_Deckel", lid, [])):
        print(f"{datei}: {schreibe_step(os.path.join(HERE, datei), name, s, z)} Flächen")


def bauteile(extra=0.0):
    """Hüllquader der Bauteile; extra = ESP32 sitzt so viel höher als erwartet."""
    zt, out = Z_PCB_TOP, []

    def add(name, px0, py0, px1, py1, z0, z1, col):
        (xa, ya), (xb, yb) = pcb(px0, py1), pcb(px1, py0)
        out.append((name, (xa, ya, zt + z0, xb, yb, zt + z1), col))
    green, dark = (40, 140, 90), (35, 35, 42)
    for a in (8.5, 23.5, 41.5, 59.5, 77.5):
        add("Klemme hinten", a, 3.2, a + 10.5, 11, 0, 10, green)
    for a in (8, 25.5, 43, 60.5):
        add("Klemme vorne", a, 69, a + 15.5, 76.8, 0, 10, green)
    add("ESP32", 47.03, 28.55, 98.53, 56.85, 8.5, 10.1 + extra, dark)
    add("ESP32-Modul", 48.0, 33.7, 66.0, 51.7, 10.1, 13.5 + extra, (190, 190, 195))
    add("USB-Buchse", 92.5, 38.7, 99.5, 46.7, 10.0, 13.0 + extra, (160, 160, 165))
    add("Dupont J10", 75.2, 64.7, 98.1, 67.3, 0, 17, (60, 60, 60))
    return out


def kabel():
    """Gerade Kabelstücke von den Klemmen nach außen (hinten 8 mm, vorne 6 mm) und ein USB-Stecker."""
    zt, out = Z_PCB_TOP, []
    for c in (13.75, 28.75, 46.75, 64.75, 82.75):
        x = OFS + c
        out.append(("Kabel hinten", (x - 4, OY - 6, zt + 2, x + 4, OY + 22, zt + 10), (50, 50, 58)))
    for c in (15.75, 33.25, 50.75, 68.25):
        x = OFS + c
        out.append(("Kabel vorne", (x - 3, -22, zt + 2, x + 3, 6, zt + 8), (50, 50, 58)))
    out.append(("USB-Stecker", (OX - 3.4, USB_Y - 5.5, zt + 7.5, OX + 22, USB_Y + 5.5, zt + 15.5), (50, 50, 58)))
    return out


# --- Prüfungen ------------------------------------------------------------------------------
def belegt(solid, xs, ys, zs):
    """Belegung der Gitterzellen mit den Mitten xs, ys, zs."""
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    occ = np.zeros(X.shape, bool)
    for mode, kind, p in solid.ops:
        if kind == "box":
            m = (X > p[0]) & (X < p[3]) & (Y > p[1]) & (Y < p[4]) & (Z > p[2]) & (Z < p[5])
        else:
            m = ((X - p[0]) ** 2 + (Y - p[1]) ** 2 < p[2] ** 2) & (Z > p[3]) & (Z < p[4])
        occ = occ | m if mode == "add" else occ & ~m
    return occ


def kollision(a, b):
    """Überschneidungsvolumen zweier Körper in mm³ (exakt auf dem gemeinsamen Gitter)."""
    ax = [np.unique(np.round(sorted(getattr(a, n) | getattr(b, n)), 4)) for n in ("xs", "ys", "zs")]
    mid = [0.5 * (v[1:] + v[:-1]) for v in ax]
    both = belegt(a, *mid) & belegt(b, *mid)
    dx, dy, dz = (np.diff(v) for v in ax)
    return float((both * dx[:, None, None] * dy[None, :, None] * dz[None, None, :]).sum())


def ueberhang(solid):
    """Größter freier Überstand in x über der Schicht darunter (mm); LAYER = 45 Grad."""
    ax = [np.unique(np.round(sorted(v), 4)) for v in (solid.xs, solid.ys, solid.zs)]
    occ = belegt(solid, *[0.5 * (a[1:] + a[:-1]) for a in ax])
    x, worst = ax[0], 0.0
    for i, j, k in np.argwhere(occ[:, :, 1:] & ~occ[:, :, :-1]):
        if not occ[:, :, :k + 1].any():
            continue                                             # unterste Schicht liegt auf dem Bett
        u = np.flatnonzero(occ[:, j, k])                         # Zellen darunter, gleiche y-Reihe
        worst = max(worst, np.maximum(x[i + 1] - x[u + 1], x[u] - x[i]).min() if len(u) else 99.0)
    return float(worst)


def gehoben(solid, dz):
    s = G.Solid()
    for mode, _, p in solid.ops:
        s.box(p[0], p[1], round(p[2] + dz, 4), p[3], p[4], round(p[5] + dz, 4), sub=mode == "sub")
    return s


def schnitt_bild(su, sd, path):
    """Schnitt durch eine Rastnase an der linken Wand, geschlossen."""
    S, X, Z = 60, (-1.0, 9.0), (OZ - 9.0, OZ + 3.0)
    xs = np.arange(X[0], X[1], 1 / S) + 0.5 / S; zs = np.arange(Z[0], Z[1], 1 / S) + 0.5 / S
    img = np.full((len(zs), len(xs), 3), 255, np.uint8)
    for s, c in ((su, (165, 165, 160)), (sd, (120, 150, 205))):
        img[belegt(s, xs, np.array([SNAP_Y[0]]), zs)[:, 0, :].T] = c
    im = Image.fromarray(img[::-1]).convert("RGB")
    d = ImageDraw.Draw(im)
    for t, x, z in (("Deckel", 4.5, OZ + 1.4), ("Nase rastet in die Wand", 4.1, OZ - 3.2), ("Wand", 0.45, OZ - 8.2)):
        d.text(((x - X[0]) * S, (Z[1] - z) * S), t, fill=(0, 0, 0), font_size=24)
    im.save(path)


def quader(b):
    s = G.Solid(); s.box(*b); return s


def pruefe_stl(path):
    """STL zurücklesen: jede gerichtete Kante genau einmal mit Gegenkante, Überhänge, Volumen, Maße."""
    raw = open(path, "rb").read()
    n = int.from_bytes(raw[80:84], "little")
    rec = np.frombuffer(raw[84:], dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")], count=n)
    t = rec["v"].astype(float)
    _, idx = np.unique(np.round(t.reshape(-1, 3), 3), axis=0, return_inverse=True)
    f = idx.reshape(-1, 3)
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    ue, cnt = np.unique(e, axis=0, return_counts=True)
    fwd = set(map(tuple, ue))
    fehler = int((cnt != 1).sum()) + sum((b, a) not in fwd for a, b in fwd)
    nrm = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    down = (nrm[:, 2] < -1e-9) & (t[:, :, 2].min(1) > 0.01)
    vol = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6000
    size = np.ptp(t.reshape(-1, 3), axis=0)
    print(f"{os.path.basename(path)}: Kantenfehler {fehler}, Fläche der Schrägenstufen {np.linalg.norm(nrm[down], axis=1).sum() / 2:.1f} mm², "
          f"{vol:.1f} cm³ (voll {vol * 1.27:.0f} g PETG), {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} mm, {n} Dreiecke")
    assert fehler == 0


# --- Vorschau -------------------------------------------------------------------------------
def panel(parts, size, az, el, text):
    path = os.path.join(tempfile.gettempdir(), "e_einfach_panel.png")
    G.render(parts, path, size=size, az=az, el=el)
    img = Image.open(path).copy()
    ImageDraw.Draw(img).text((14, 10), text, fill=(0, 0, 0), font_size=22)
    return img


def platine():
    tmp = os.path.join(tempfile.mkdtemp(prefix="bew_glb_"), "platine.glb")
    subprocess.run([VP.CLI, "pcb", "export", "glb", "--force", "--subst-models", "--include-pads", "--include-silkscreen",
                    "--include-soldermask", "--drill-origin", "-o", tmp, VP.PCB_FILE], check=True, capture_output=True)
    T, C = VP.load_glb(tmp)
    T = T * 1000.0
    T = np.stack([OFS + T[:, :, 0], OFS - T[:, :, 2], Z_PCB_TOP + T[:, :, 1]], axis=2)
    q = np.concatenate([T, T[:, 2:3]], axis=1)
    groups = {}
    for i, c in enumerate(map(tuple, np.round(C).astype(int))):
        groups.setdefault(c, []).append(i)
    return [(q[np.array(ix)], c) for c, ix in groups.items()]


def main():
    su, sd = unterteil(), deckel()
    u, d = su.mesh(), sd.mesh()
    dp = drucklage(d)
    G.write_stl(os.path.join(HERE, "unterteil.stl"), u, "Bewaesserung Box Unterteil")
    G.write_stl(os.path.join(HERE, "deckel.stl"), dp, "Bewaesserung Box Deckel")
    step_dateien(su, sd)
    for n in ("unterteil.stl", "deckel.stl"):
        pruefe_stl(os.path.join(HERE, n))
    print(f"Außenmaß geschlossen: {OX:.0f} x {OY:.0f} x {OZ + LID_T:.1f} mm")
    print(f"Deckel gegen Unterteil: {kollision(su, sd):.3f} mm³ Überschneidung")
    hub = {dz: kollision(su, gehoben(sd, dz)) for dz in (0.2, 0.6, 1.0, 2.0)}
    print("Rastung, Überschneidung beim Anheben um mm:", {k: round(v, 2) for k, v in hub.items()})
    assert kollision(su, sd) < 1e-6 and hub[0.6] > 0 and hub[1.0] > 0
    fest, lid_p = G.Solid(), gedreht(sd)                         # Unterteil ohne die senkrechten Zylinder
    for mode, kind, p in su.ops:
        if kind == "box":
            fest.box(*p, sub=mode == "sub")
    ue = ueberhang(fest), ueberhang(lid_p)
    print(f"größter Überhang je Schicht: Unterteil {ue[0]:.2f}, Deckel {ue[1]:.2f} mm (45 Grad = {LAYER})")
    assert max(ue) <= LAYER + 0.101
    schnitt_bild(su, sd, os.path.join(HERE, "schnitt_verschluss.png"))
    platte = ("Platine", (OFS, OFS, Z_PCB_BOT, OFS + G.PCB_W, OFS + G.PCB_H, Z_PCB_TOP), None)
    for name, b, _ in [platte] + bauteile(2.0) + kabel():
        ku, kd = kollision(su, quader(b)), kollision(sd, quader(b))
        print(f"  {name}: Unterteil {ku:.2f}, Deckel {kd:.2f} mm³")
        assert ku + kd < 1e-6, name

    grey, blue = (225, 225, 220), (200, 212, 235)
    cab = [(quader(b).mesh(), c) for _, b, c in kabel()]
    comp = [(quader(b).mesh(), c) for _, b, c in bauteile()]
    size = (1000, 640)
    pans = [
        panel([(u, grey)], size, -35, 35, "Unterteil (so drucken)"),
        panel([(dp, blue)], size, -35, 45, "Deckel (so drucken, glatte Seite aufs Bett)"),
        panel([(u, grey), (d, blue)] + cab, size, -35, 30, "Geschlossen, von vorne: Sensorkabel, USB rechts"),
        panel([(u, grey), (d, blue)] + cab, size, 145, 30, "Geschlossen, von hinten: 12 V und Pumpen"),
    ]
    out = Image.new("RGB", (2000, 1280), "white")
    for i, p in enumerate(pans):
        out.paste(p, ((i % 2) * 1000, (i // 2) * 640))
    out.save(os.path.join(HERE, "vorschau.png"))

    parts = [(u, grey)] + comp + platine()
    out = Image.new("RGB", (2400, 820), "white")
    out.paste(panel(parts, (1200, 820), -35, 38, "Ohne Deckel, von vorne"), (0, 0))
    out.paste(panel(parts, (1200, 820), 145, 38, "Ohne Deckel, von hinten"), (1200, 0))
    out.save(os.path.join(HERE, "vorschau_mit_platine.png"))


if __name__ == "__main__":
    main()
