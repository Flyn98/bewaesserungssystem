"""
Gehäuse für die Trägerplatine (100 x 80 mm), zum 3D-Drucken.

Unterteil: Wanne mit 4 Abstandshaltern für die Platine. Oben in den Wänden sind offene
Aussparungen, durch die die Kabel locker herauskommen (12 V + Pumpen hinten, Sensoren vorne,
USB rechts). Kein Spritzwasserschutz, einfach ein Gehäuse.
Deckel: wird aufgesteckt (umlaufender Rand), mit Fenster und Halterahmen für das
Waveshare-2,9"-Display (Modul 89,5 x 38 mm).

Erzeugt unterteil.stl, deckel.stl und vorschau.png in diesem Ordner.
Läuft mit dem Python von KiCad (braucht nur numpy und PIL):

    & "$env:LOCALAPPDATA\\Programs\\KiCad\\10.0\\bin\\python.exe" hardware\\gehaeuse\\gehaeuse.py

Koordinaten: x nach rechts, y nach hinten (zur Pumpen-Seite der Platine), z nach oben, in mm.
Ein Platinenpunkt (px, py) aus KiCad liegt bei x = OFS + px, y = OFS + (80 - py).
"""
import os
import struct
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))

# --- Maße (hier anpassen) -----------------------------------------------------------------
PCB_W, PCB_H, PCB_T = 100.0, 80.0, 1.6
WALL = 2.0          # Wandstärke
FLOOR = 2.0         # Bodenstärke
GAP = 1.0           # Luft zwischen Platine und Wand
STANDOFF_H = 5.0    # Platine liegt so hoch über dem Boden (Platz für Lötstellen)
STANDOFF_D = 6.0    # Außendurchmesser Abstandshalter
SCREW_D = 2.5       # Bohrung für Blechschraube M3 (Platine festschrauben)
HEADROOM = 28.0     # Platz über der Platine bis Wandoberkante (ESP32 + Display-Stecker)
MOUNT_D = 4.5       # 2 Löcher im Boden, um das Gehäuse an eine Wand zu schrauben

LID_T = 2.0         # Deckelstärke
LIP_W, LIP_H = 1.6, 4.0   # Steckrand am Deckel
LIP_CLEAR = 0.3     # Spiel zwischen Steckrand und Wand (Deckel klemmt leicht)

EPD_W, EPD_H = 89.5, 38.0  # Waveshare 2,9" Modul
EPD_CLEAR = 0.4            # Spiel im Halterahmen
EPD_RIB_W, EPD_RIB_H = 1.2, 3.0
WIN_W, WIN_H = 80.0, 33.0  # Sichtfenster (großzügig, Anzeigefläche ist 66,9 x 29,1 mm)
EPD_CX, EPD_CY = None, 60.0  # Mitte des Displays im Deckel (x = None: Mitte)

STEP = 0.3          # Auflösung der Rundungen (Bohrungen, Abstandshalter)

OFS = WALL + GAP
OX = PCB_W + 2 * OFS
OY = PCB_H + 2 * OFS
Z_PCB_BOT = FLOOR + STANDOFF_H
Z_PCB_TOP = Z_PCB_BOT + PCB_T
OZ = round(Z_PCB_TOP + HEADROOM, 1)


def pcb(px, py):
    """KiCad-Platinenkoordinate -> Gehäusekoordinate (x, y)."""
    return OFS + px, OFS + (PCB_H - py)


HOLES = [pcb(x, y) for (x, y) in [(3.5, 3.5), (96.5, 3.5), (3.5, 76.5), (96.5, 76.5)]]

# Offene Aussparungen in den Wänden: (Wand, von, bis, Unterkante z)
NOTCH_Z = Z_PCB_TOP + 1.5
NOTCHES = [
    # hinten (Platinenrand oben): J1 12 V, J2-J5 Pumpen
    ("hinten", OFS + 8.0, OFS + 19.0, NOTCH_Z),
    *[("hinten", OFS + x0 - 3.0, OFS + x0 + 8.0, NOTCH_Z) for x0 in (26, 44, 62, 80)],
    # vorne (Platinenrand unten): Sensoren J6-J9 in einer langen Aussparung
    ("vorne", OFS + 8.0, OFS + 77.0, NOTCH_Z),
    # rechts: USB-Buchse des ESP32 (Mitte zwischen den Buchsenleisten, py = 42,7)
    ("rechts", pcb(0, 42.7)[1] - 7.0, pcb(0, 42.7)[1] + 7.0, Z_PCB_TOP + 7.0),
]
MOUNTS = [(OX / 2, OY * 0.3), (OX / 2, OY * 0.7)]


# --- Rechtwinkliges Gitter: Körper aus Quadern und Zylindern ------------------------------
class Solid:
    def __init__(self):
        self.ops = []                    # ("add"/"sub", "box"/"cyl", params)
        self.xs, self.ys, self.zs = set(), set(), set()

    def box(self, x0, y0, z0, x1, y1, z1, sub=False):
        self.ops.append(("sub" if sub else "add", "box", (x0, y0, z0, x1, y1, z1)))
        self.xs |= {x0, x1}; self.ys |= {y0, y1}; self.zs |= {z0, z1}

    def cyl(self, cx, cy, r, z0, z1, sub=False):
        self.ops.append(("sub" if sub else "add", "cyl", (cx, cy, r, z0, z1)))
        n = int(np.ceil(r / STEP)) + 1
        self.xs |= {round(cx + k * STEP, 4) for k in range(-n, n + 1)}
        self.ys |= {round(cy + k * STEP, 4) for k in range(-n, n + 1)}
        self.zs |= {z0, z1}

    def mesh(self):
        xs, ys, zs = (np.array(sorted(s)) for s in (self.xs, self.ys, self.zs))
        cx, cy, cz = (0.5 * (a[1:] + a[:-1]) for a in (xs, ys, zs))
        X, Y, Z = np.meshgrid(cx, cy, cz, indexing="ij")
        occ = np.zeros(X.shape, bool)
        for mode, kind, p in self.ops:
            if kind == "box":
                x0, y0, z0, x1, y1, z1 = p
                m = (X > x0) & (X < x1) & (Y > y0) & (Y < y1) & (Z > z0) & (Z < z1)
            else:
                ccx, ccy, r, z0, z1 = p
                m = ((X - ccx) ** 2 + (Y - ccy) ** 2 < r * r) & (Z > z0) & (Z < z1)
            occ = occ | m if mode == "add" else occ & ~m
        return surface(occ, xs, ys, zs)


def surface(occ, xs, ys, zs):
    """Außenhaut des Zellkörpers als Vierecke (geschlossen, Normalen nach außen)."""
    quads = []
    axes = (xs, ys, zs)
    for ax in range(3):
        pad = [(0, 0)] * 3; pad[ax] = (1, 1)
        o = np.pad(occ, pad)
        a = np.take(o, range(0, o.shape[ax] - 1), axis=ax)
        b = np.take(o, range(1, o.shape[ax]), axis=ax)
        for sign, mask in ((+1, a & ~b), (-1, ~a & b)):
            idx = np.argwhere(mask)
            if len(idx) == 0:
                continue
            u, v = [k for k in range(3) if k != ax]
            plane = axes[ax][idx[:, ax]]
            u0, u1 = axes[u][idx[:, u]], axes[u][idx[:, u] + 1]
            v0, v1 = axes[v][idx[:, v]], axes[v][idx[:, v] + 1]
            def P(uu, vv):
                pts = np.zeros((len(idx), 3)); pts[:, ax] = plane; pts[:, u] = uu; pts[:, v] = vv
                return pts
            c = [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]
            # Umlaufsinn so, dass die Normale +ax (sign=+1) bzw. -ax zeigt
            if (sign > 0) != ((u, v) in ((1, 2), (2, 0), (0, 1))):
                c = c[::-1]
            quads.append(np.stack(c, axis=1))
    return np.concatenate(quads)


def write_stl(path, quads, name):
    tris = np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]])
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    with open(path, "wb") as f:
        f.write(name.encode("ascii").ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        rec = np.zeros(len(tris), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        rec["n"] = n; rec["v"] = tris
        f.write(rec.tobytes())
    return len(tris)


# --- Unterteil ------------------------------------------------------------------------------
def unterteil():
    s = Solid()
    s.box(0, 0, 0, OX, OY, OZ)                                   # Vollkörper
    s.box(WALL, WALL, FLOOR, OX - WALL, OY - WALL, OZ + 1, sub=True)   # Innenraum
    for (x, y) in HOLES:                                         # Abstandshalter mit Bohrung
        s.cyl(x, y, STANDOFF_D / 2, FLOOR - 0.01, Z_PCB_BOT)
        s.cyl(x, y, SCREW_D / 2, FLOOR, Z_PCB_BOT + 1, sub=True)
    for (x, y) in MOUNTS:                                        # Wandbefestigung
        s.cyl(x, y, MOUNT_D / 2, -1, FLOOR + 1, sub=True)
    for wall, a, b, z in NOTCHES:                                # Kabelaussparungen
        if wall == "hinten":
            s.box(a, OY - WALL - 1, z, b, OY + 1, OZ + 1, sub=True)
        elif wall == "vorne":
            s.box(a, -1, z, b, WALL + 1, OZ + 1, sub=True)
        elif wall == "rechts":
            s.box(OX - WALL - 1, a, z, OX + 1, b, OZ + 1, sub=True)
    return s.mesh()


# --- Deckel (eingebaute Lage: Platte oben bei z = OZ ... OZ + LID_T) ----------------------
def deckel():
    s = Solid()
    s.box(0, 0, 0, OX, OY, LID_T)                                # Platte (z=0 ist Unterseite)
    i0 = WALL + LIP_CLEAR                                        # Steckrand innen an der Wand
    s.box(i0, i0, -LIP_H, OX - i0, OY - i0, 0.01)
    s.box(i0 + LIP_W, i0 + LIP_W, -LIP_H - 1, OX - i0 - LIP_W, OY - i0 - LIP_W, 0.01, sub=True)
    cx = OX / 2 if EPD_CX is None else EPD_CX
    cy = EPD_CY
    fw, fh = EPD_W + 2 * EPD_CLEAR, EPD_H + 2 * EPD_CLEAR        # Halterahmen für das Display
    s.box(cx - fw / 2 - EPD_RIB_W, cy - fh / 2 - EPD_RIB_W, -EPD_RIB_H, cx + fw / 2 + EPD_RIB_W, cy + fh / 2 + EPD_RIB_W, 0.01)
    s.box(cx - fw / 2, cy - fh / 2, -EPD_RIB_H - 1, cx + fw / 2, cy + fh / 2, 0.01, sub=True)
    s.box(cx - WIN_W / 2, cy - WIN_H / 2, -1, cx + WIN_W / 2, cy + WIN_H / 2, LID_T + 1, sub=True)  # Fenster
    q = s.mesh()
    q[:, :, 2] += OZ                                             # eingebaute Lage
    return q


def druckLage_deckel(q):
    """Deckel umdrehen (Außenseite aufs Druckbett): 180° um die x-Achse."""
    r = q.copy()
    r[:, :, 1] = OY - q[:, :, 1]
    r[:, :, 2] = (OZ + LID_T) - q[:, :, 2]
    return r


# --- Vorschau ---------------------------------------------------------------------------------
def render(parts, path, size=(1600, 900), az=-35, el=35):
    """Einfache Schrägansicht mit Tiefenpuffer und flacher Schattierung."""
    W, H = size
    az, el = np.radians(az), np.radians(el)
    Rz = np.array([[np.cos(az), -np.sin(az), 0], [np.sin(az), np.cos(az), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(el), -np.sin(el)], [0, np.sin(el), np.cos(el)]])
    R = Rx @ Rz
    allq, cols = [], []
    for q, col in parts:
        allq.append(q); cols.append(np.repeat([col], len(q), axis=0))
    q = np.concatenate(allq); col = np.concatenate(cols).astype(float)
    n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True)
    p = q @ R.T                                       # Kamera: x rechts, z oben, Tiefe = y
    vis = (n @ R.T)[:, 1] < 0                         # nur Flächen, die zur Kamera zeigen
    light = R.T @ np.array([0.35, -0.75, 0.55]); light /= np.linalg.norm(light)
    shade = 0.30 + 0.70 * np.clip(n @ light, 0, 1)
    p, col, shade = p[vis], col[vis], shade[vis]
    sx, sy, dz = p[:, :, 0], -p[:, :, 2], p[:, :, 1]
    sc = 0.92 * min(W / np.ptp(sx), H / np.ptp(sy))
    sx = (sx - sx.min()) * sc + (W - sc * np.ptp(sx)) / 2
    sy = (sy - sy.min()) * sc + (H - sc * np.ptp(sy)) / 2
    zbuf = np.full((H, W), np.inf); img = np.full((H, W, 3), 255.0)
    for i in range(len(p)):
        for tri in ((0, 1, 2), (0, 2, 3)):
            x, y, z = sx[i, tri], sy[i, tri], dz[i, tri]
            x0, x1 = int(max(np.floor(x.min()), 0)), int(min(np.ceil(x.max()), W - 1))
            y0, y1 = int(max(np.floor(y.min()), 0)), int(min(np.ceil(y.max()), H - 1))
            if x1 < x0 or y1 < y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if abs(den) < 1e-9:
                continue
            a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / den
            b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / den
            c = 1 - a - b
            m = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6)
            zz = a * z[0] + b * z[1] + c * z[2]
            sub = zbuf[y0:y1 + 1, x0:x1 + 1]
            m &= zz < sub
            sub[m] = zz[m]
            img[y0:y1 + 1, x0:x1 + 1][m] = col[i] * shade[i]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(path)


def check_closed(quads):
    """Jede Kante muss genau zweimal vorkommen, einmal in jeder Richtung (dicht, druckbar)."""
    tris = np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]])
    v = np.round(tris.reshape(-1, 3), 4)
    _, idx = np.unique(v, axis=0, return_inverse=True)
    t = idx.reshape(-1, 3)
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    fwd = {tuple(x) for x in e}
    open_edges = sum(1 for (a, b) in fwd if (b, a) not in fwd)
    return open_edges


def pcb_dummy():
    """Platine als flacher Quader, nur für die Vorschau."""
    s = Solid()
    s.box(OFS, OFS, Z_PCB_BOT, OFS + PCB_W, OFS + PCB_H, Z_PCB_TOP)
    return s.mesh()


if __name__ == "__main__":
    u = unterteil()
    d = deckel()
    nu = write_stl(os.path.join(HERE, "unterteil.stl"), u, "Bewaesserung Unterteil")
    nd = write_stl(os.path.join(HERE, "deckel.stl"), druckLage_deckel(d), "Bewaesserung Deckel")
    for name, q in (("Unterteil", u), ("Deckel", d)):
        print(f"{name}: offene Kanten = {check_closed(q)}")
    # Vorschau: Unterteil mit Platine, daneben der Deckel in Drucklage (Innenseite oben)
    lid_side = druckLage_deckel(d); lid_side[:, :, 0] += OX + 25
    render([(u, (225, 225, 220)), (pcb_dummy(), (60, 130, 75)), (lid_side, (200, 212, 235))],
           os.path.join(HERE, "vorschau.png"))
    print(f"Außenmaß Unterteil: {OX:.1f} x {OY:.1f} x {OZ:.1f} mm, mit Deckel {OZ + LID_T:.1f} mm hoch")
    print(f"unterteil.stl: {nu} Dreiecke, deckel.stl: {nd} Dreiecke")
