"""
Gehäuse-Variante D "robust, verschraubt, beschriftet" für die Trägerplatine (100 x 80 mm).

Unterteil: Wanne mit 4 Abstandshaltern für die Platine und 4 Ecksäulen (links und rechts NEBEN
der Platine), in die der Deckel mit 4 Schrauben geschraubt wird. Jedes Kabel hat einen eigenen
Schlitz in der Wand (Kamm). Unter jedem Schlitz sitzt außen ein Kabelbinder-Steg: ein Block mit
einem Tunnel, durch den ein Kabelbinder um das Kabel gezogen wird (Zugentlastung).
Beschriftung (vertieft, Pixelschrift): auf der Stirnseite jedes Stegs ("12V", "P1"-"P4",
"S1"-"S4"), "USB" an der rechten Wand und dieselben Namen am Rand des Deckels.
Deckel: flache Platte mit Fenster und Halterahmen für das Waveshare-2,9"-Display; Zungen
greifen von oben in die Schlitze und schließen sie bis auf die Kabelöffnung.

Erzeugt in diesem Ordner: unterteil.stl, deckel.stl (Drucklage), vorschau.png,
vorschau_mit_platine.png. Läuft mit dem Python von KiCad (nur numpy und PIL):

    & "$env:LOCALAPPDATA\\Programs\\KiCad\\10.0\\bin\\python.exe" -X utf8 gehaeuse.py

Koordinaten: x nach rechts, y nach hinten (Pumpen-Seite), z nach oben, mm.
Platinenpunkt (px, py) aus KiCad liegt bei x = X0 + px, y = Y0 + (80 - py).
"""
import os
import struct
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.normpath(os.path.join(HERE, "..", "..", "gehaeuse"))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))


def _load(name, path):
    """Modul aus Datei laden (das Referenzskript heißt auch gehaeuse.py)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


G = _load("gehaeuse_ref", os.path.join(REF, "gehaeuse.py"))  # Referenz: Solid, surface, render, check_closed

# --- Maße (hier anpassen) -----------------------------------------------------------------
PCB_W, PCB_H, PCB_T = G.PCB_W, G.PCB_H, G.PCB_T
WALL = 2.4          # Wandstärke (2,4 mm, damit unter 0,6 mm tiefer Schrift noch 1,8 mm bleiben)
FLOOR = 2.0         # Bodenstärke
GAP_Y = 1.0         # Luft Platine <-> Wand vorne/hinten
MX = 7.5            # Rand links/rechts neben der Platine (Platz für die Ecksäulen)
STANDOFF_H = 5.0    # Platine liegt so hoch über dem Boden (Lötstellen ca. 2 mm)
STANDOFF_D = 6.0
SCREW_D = 2.5       # Vorbohrung für Platinenschrauben (Blechschraube 2,9 / Kunststoffschraube M3)
HEADROOM = 28.0     # Platz über der Platine bis Oberkante Unterteil

COL_R = 3.5         # Ecksäule: Radius
COL_C = 3.0         # Mitte der Säule ab Wandinnenseite (x und y)
COL_PILOT = 2.5     # Vorbohrung Deckelschraube (3 x 12 mm selbstschneidend)
COL_DEPTH = 14.0    # Tiefe der Vorbohrung

LID_T = 2.4         # Deckelstärke
LID_HOLE = 3.4      # Durchgangsloch Deckelschraube
TOL = 0.3           # Spiel Zunge <-> Schlitz je Seite

NOTCH_Z = None      # Unterkante der Kabelschlitze (None: 1,5 mm über Platinenoberseite)
NW_BACK, OPEN_BACK = 11.0, 10.0    # Schlitz hinten (12 V, Pumpen; Kabel 6-8 mm): Breite, Öffnungshöhe
NW_FRONT, OPEN_FRONT = 9.0, 8.0    # Schlitz vorne (Sensoren; Kabel 5-6 mm)
USB_W, USB_DZ, USB_OPEN = 14.0, 5.5, 13.0  # USB-Schlitz rechts: Breite, Unterkante über Platine, Höhe

LUG_D = 7.0         # Kabelbinder-Steg: Tiefe nach außen
T_IN, T_W = 1.2, 4.2  # Tunnel für Kabelbinder (bis 3,6 mm breit): Abstand von der Wand, Breite
T_BAR = 1.6         # Material über dem Tunnel (darauf liegt das Kabel)
# Tunnelquerschnitt: Rechteck + 45°-Treppe als Dach (druckt ohne Brücke)
T_STEPS = [(4.2, 0.0, 1.6), (3.4, 1.6, 2.0), (2.6, 2.0, 2.4), (1.8, 2.4, 2.8), (1.0, 2.8, 3.2)]

TXT_DEPTH = 0.6     # Schrifttiefe
TXT_PX_LUG = 0.8    # Pixelgröße Schrift auf den Stegen (Zeichen 3 x 5 Pixel)
TXT_PX_WALL = 1.0   # "USB" an der Wand
TXT_PX_LID = 1.0    # Schrift auf dem Deckel
TXT_GROW = 0.1      # Pixel je Seite etwas größer: schräg benachbarte Pixel überlappen (sonst Kante mit 4 Flächen)

EPD_W, EPD_H = 89.5, 38.0     # Waveshare 2,9" Modul
EPD_CLEAR = 0.4
EPD_RIB_W, EPD_RIB_H = 1.2, 3.5
WIN_W, WIN_H = 80.0, 33.0     # Sichtfenster (Anzeigefläche 66,9 x 29,1, Lage auf dem Modul unbekannt)
EPD_CX, EPD_CY = None, None   # Mitte des Displays (None: Mitte des Deckels)
WIN_DX, WIN_DY = 0.0, 0.0     # Versatz des Fensters gegenüber der Modulmitte
EPD_STACK = 8.8               # Display: Glas + Platine + Stecker hinten (ca. 1,2 + 1,6 + 6)

MOUNT_D = 4.5       # 2 Löcher zum Anschrauben (im Rand links/rechts, auch mit Platine erreichbar)
DRAIN_D = 3.0       # 4 Ablauflöcher für Kondenswasser

STEP = 0.3          # Auflösung der Rundungen

# --- abgeleitete Größen -------------------------------------------------------------------
X0 = WALL + MX
Y0 = WALL + GAP_Y
OX = round(PCB_W + 2 * X0, 3)
OY = round(PCB_H + 2 * Y0, 3)
Z_PCB_BOT = FLOOR + STANDOFF_H
Z_PCB_TOP = Z_PCB_BOT + PCB_T
OZ = round(Z_PCB_TOP + HEADROOM, 3)
ZN = round(Z_PCB_TOP + 1.5, 3) if NOTCH_Z is None else NOTCH_Z
EPD_X = OX / 2 if EPD_CX is None else EPD_CX
EPD_Y = OY / 2 if EPD_CY is None else EPD_CY


def pcb(px, py):
    """KiCad-Platinenkoordinate -> Gehäusekoordinate (x, y)."""
    return X0 + px, Y0 + (PCB_H - py)


HOLES = [pcb(x, y) for (x, y) in [(3.5, 3.5), (96.5, 3.5), (3.5, 76.5), (96.5, 76.5)]]
COLS = [(WALL + COL_C, WALL + COL_C, -1, -1), (OX - WALL - COL_C, WALL + COL_C, 1, -1),
        (WALL + COL_C, OY - WALL - COL_C, -1, 1), (OX - WALL - COL_C, OY - WALL - COL_C, 1, 1)]

# Kabelschlitze: (Name, Mitte x, Breite, Öffnungshöhe)
BACK = [("12V", X0 + 13.75, NW_BACK, OPEN_BACK)] + \
       [(f"P{i + 1}", X0 + x0 + 2.75, NW_BACK, OPEN_BACK) for i, x0 in enumerate((26, 44, 62, 80))]
FRONT = [(f"S{i + 1}", X0 + x0 + 4.75, NW_FRONT, OPEN_FRONT) for i, x0 in enumerate((11, 28.5, 46, 63.5))]
USB_Y = pcb(0, 42.7)[1]
USB_Z0 = Z_PCB_TOP + USB_DZ
MOUNTS = [(WALL + MX / 2, OY / 2), (OX - WALL - MX / 2, OY / 2)]
DRAINS = [(x, OY / 2 + d) for x in (WALL + MX / 2, OX - WALL - MX / 2) for d in (-20, 20)]


# --- Körper aus Quadern und Zylindern (wie im Referenzgehäuse, aber nur lokal ausgewertet) ---
def r4(v):
    return round(float(v), 4)


class Solid(G.Solid):
    """Wie G.Solid, wertet jeden Quader/Zylinder aber nur in seinem Bereich aus (schnell
    bei vielen kleinen Schrift-Quadern) und rundet Koordinaten (keine Haarzellen)."""

    def box(self, x0, y0, z0, x1, y1, z1, sub=False):
        super().box(*(r4(v) for v in (min(x0, x1), min(y0, y1), min(z0, z1),
                                      max(x0, x1), max(y0, y1), max(z0, z1))), sub=sub)

    def cyl(self, cx, cy, r, z0, z1, sub=False):
        cx, cy, r, z0, z1 = (r4(v) for v in (cx, cy, r, z0, z1))
        self.ops.append(("sub" if sub else "add", "cyl", (cx, cy, r, z0, z1)))
        n = int(np.ceil(r / STEP)) + 1
        self.xs |= {r4(cx + k * STEP) for k in range(-n, n + 1)}
        self.ys |= {r4(cy + k * STEP) for k in range(-n, n + 1)}
        self.zs |= {z0, z1}

    def grid(self):
        xs, ys, zs = (np.array(sorted(s)) for s in (self.xs, self.ys, self.zs))
        cx, cy, cz = (0.5 * (a[1:] + a[:-1]) for a in (xs, ys, zs))
        occ = np.zeros((len(cx), len(cy), len(cz)), bool)

        def rng(c, a, b):
            return np.searchsorted(c, a, "right"), np.searchsorted(c, b, "left")

        for mode, kind, p in self.ops:
            if kind == "box":
                x0, y0, z0, x1, y1, z1 = p
                i0, i1 = rng(cx, x0, x1); j0, j1 = rng(cy, y0, y1); k0, k1 = rng(cz, z0, z1)
                m = np.ones((i1 - i0, j1 - j0, k1 - k0), bool)
            else:
                ccx, ccy, r, z0, z1 = p
                i0, i1 = rng(cx, ccx - r, ccx + r); j0, j1 = rng(cy, ccy - r, ccy + r); k0, k1 = rng(cz, z0, z1)
                d2 = (cx[i0:i1, None] - ccx) ** 2 + (cy[None, j0:j1] - ccy) ** 2 < r * r
                m = np.repeat(d2[:, :, None], k1 - k0, axis=2)
            v = occ[i0:i1, j0:j1, k0:k1]
            if mode == "add":
                v |= m
            else:
                v &= ~m
        return occ, xs, ys, zs

    def mesh(self):
        """Dreiecke (N, 3, 3). Gleiche Oberfläche wie G.surface, aber zu großen Rechtecken
        zusammengefasst (kleinere STL)."""
        occ, xs, ys, zs = self.grid()
        return surface_merged(occ, xs, ys, zs)


def surface_merged(occ, xs, ys, zs):
    """Außenhaut des Zellkörpers. Gleiche Zellflächen wie G.surface, aber je Ebene gierig zu
    Rechtecken zusammengefasst. Damit keine T-Stöße entstehen (offene Kanten), bekommt jedes
    Rechteck alle Ecken anderer Rechtecke, die auf seinem Rand liegen, als Zusatzpunkte und
    wird als Fächer um seine Mitte trianguliert. Ergebnis: geschlossen, Normalen nach außen."""
    rects = []                                   # (ax, plane_idx, u, v, u0, u1, v0, v1, flip)
    for ax in range(3):
        pad = [(0, 0)] * 3; pad[ax] = (1, 1)
        o = np.pad(occ, pad)
        a = np.take(o, range(0, o.shape[ax] - 1), axis=ax)
        b = np.take(o, range(1, o.shape[ax]), axis=ax)
        u, v = [k for k in range(3) if k != ax]
        for sign, mask in ((+1, a & ~b), (-1, ~a & b)):
            flip = (sign > 0) != ((u, v) in ((1, 2), (2, 0), (0, 1)))
            mk = np.moveaxis(mask, ax, 0)         # [plane, u, v]
            for pl in np.nonzero(mk.any(axis=(1, 2)))[0]:
                M = mk[pl].copy()
                for i, j in np.argwhere(M):
                    if not M[i, j]:
                        continue
                    j1 = j
                    while j1 < M.shape[1] and M[i, j1]:
                        j1 += 1
                    i1 = i + 1
                    while i1 < M.shape[0] and M[i1, j:j1].all():
                        i1 += 1
                    M[i:i1, j:j1] = False
                    rects.append((ax, pl, u, v, i, i1, j, j1, flip))
    # Ecken aller Rechtecke (in Gitterindizes) je Gitterlinie sammeln
    lines = {}
    corners = []
    for (ax, pl, u, v, u0, u1, v0, v1, flip) in rects:
        cs = []
        for uu, vv in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
            p = [0, 0, 0]; p[ax] = pl; p[u] = uu; p[v] = vv
            cs.append(tuple(p))
        if flip:
            cs = cs[::-1]
        corners.append(cs)
        for p in cs:
            for d in range(3):
                key = (d,) + tuple(p[k] for k in range(3) if k != d)
                lines.setdefault(key, set()).add(p[d])
    lines = {k: np.array(sorted(s)) for k, s in lines.items()}
    axes = (xs, ys, zs)
    tris = []
    for cs in corners:
        poly = []
        for n in range(4):
            p, q = cs[n], cs[(n + 1) % 4]
            d = next(k for k in range(3) if p[k] != q[k])
            key = (d,) + tuple(p[k] for k in range(3) if k != d)
            arr = lines[key]
            lo, hi = sorted((p[d], q[d]))
            mid = arr[(arr > lo) & (arr < hi)]
            if q[d] < p[d]:
                mid = mid[::-1]
            poly.append(p)
            for m in mid:
                r = list(p); r[d] = int(m); poly.append(tuple(r))
        P = np.array([[axes[k][pt[k]] for k in range(3)] for pt in poly])
        c = 0.5 * (P[0] + P[[i for i, pt in enumerate(poly) if pt == cs[2]][0]])
        Q = np.roll(P, -1, axis=0)
        tris.append(np.stack([np.repeat(c[None], len(P), 0), P, Q], axis=1))
    return np.concatenate(tris)


def as_quads(tris):
    """Dreiecke als entartete Vierecke (für G.render)."""
    return np.concatenate([tris, tris[:, 2:3]], axis=1)


def write_stl(path, tris, name):
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    with open(path, "wb") as f:
        f.write(name.encode("ascii").ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        rec = np.zeros(len(tris), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        rec["n"] = n; rec["v"] = tris
        f.write(rec.tobytes())
    return len(tris)


def read_stl(path):
    data = open(path, "rb").read()
    n = struct.unpack_from("<I", data, 80)[0]
    rec = np.frombuffer(data, dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")], count=n, offset=84)
    return rec["v"].astype(float)


def check_closed(tris):
    """Wie G.check_closed, für Dreiecke und strenger: jede gerichtete Kante genau einmal und
    ihre Gegenrichtung genau einmal. Gibt die Zahl der Kanten zurück, für die das nicht gilt."""
    v = np.round(tris.reshape(-1, 3), 3)
    _, idx = np.unique(v, axis=0, return_inverse=True)
    t = idx.reshape(-1, 3)
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    from collections import Counter
    cnt = Counter(map(tuple, e))
    return sum(1 for (a, b), k in cnt.items() if k != 1 or cnt.get((b, a), 0) != 1)


# --- Pixelschrift 3 x 5 -------------------------------------------------------------------
FONT = {
    "1": [".#.", "##.", ".#.", ".#.", "###"],
    "2": ["##.", "..#", ".#.", "#..", "###"],
    "3": ["##.", "..#", ".#.", "..#", "##."],
    "4": ["#.#", "#.#", "###", "..#", "..#"],
    "B": ["##.", "#.#", "##.", "#.#", "##."],
    "P": ["##.", "#.#", "##.", "#..", "#.."],
    "S": [".##", "#..", ".#.", "..#", "##."],
    "U": ["#.#", "#.#", "#.#", "#.#", "###"],
    "V": ["#.#", "#.#", "#.#", "#.#", ".#."],
}


def text_size(text, px):
    return (4 * len(text) - 1) * px, 5 * px


def engrave(s, text, center, right, up, normal, px, depth=TXT_DEPTH, sub=True, out=1.0):
    """Schrift als Quader (je Pixelzeile ein Quader pro zusammenhängendem Lauf).
    center: Punkt auf der Fläche; right/up: Leserichtung; normal: Flächennormale nach außen.
    sub=True: vertieft (Quader reicht 'out' mm über die Fläche hinaus)."""
    c, R, U, N = (np.array(v, float) for v in (center, right, up, normal))
    w, h = text_size(text, px)
    o = c - R * w / 2 - U * h / 2
    for ci, ch in enumerate(text):
        for r, row in enumerate(FONT[ch]):
            col = 0
            while col < 3:
                if row[col] != "#":
                    col += 1; continue
                c1 = col
                while c1 < 3 and row[c1] == "#":
                    c1 += 1
                u0, u1 = (ci * 4 + col) * px, (ci * 4 + c1) * px
                v0, v1 = (4 - r) * px, (5 - r) * px
                g = TXT_GROW
                a = o + R * (u0 - g) + U * (v0 - g) - N * depth
                b = o + R * (u1 + g) + U * (v1 + g) + N * out
                s.box(*np.minimum(a, b), *np.maximum(a, b), sub=sub)
                col = c1


def labels(s, sub=True, out=1.0, depth=TXT_DEPTH):
    """Alle Beschriftungen des Unterteils (auch für die dunkle Füllung in der Vorschau)."""
    for name, xc, w, _ in FRONT:
        engrave(s, name, (xc, -LUG_D, ZN / 2), (1, 0, 0), (0, 0, 1), (0, -1, 0), TXT_PX_LUG, depth, sub, out)
    for name, xc, w, _ in BACK:   # Rückseite: von hinten gelesen läuft die Schrift nach -x
        engrave(s, name, (xc, OY + LUG_D, ZN / 2), (-1, 0, 0), (0, 0, 1), (0, 1, 0), TXT_PX_LUG, depth, sub, out)
    engrave(s, "USB", (OX, USB_Y, (FLOOR + USB_Z0) / 2 + 0.5), (0, 1, 0), (0, 0, 1), (1, 0, 0),
            TXT_PX_WALL, depth, sub, out)


def lid_labels(s, sub=True, out=1.0, depth=TXT_DEPTH, ztop=LID_T):
    for name, xc, w, _ in BACK:
        engrave(s, name, (xc, OY - 7.0, ztop), (1, 0, 0), (0, 1, 0), (0, 0, 1), TXT_PX_LID, depth, sub, out)
    for name, xc, w, _ in FRONT:
        engrave(s, name, (xc, 7.0, ztop), (1, 0, 0), (0, 1, 0), (0, 0, 1), TXT_PX_LID, depth, sub, out)
    engrave(s, "USB", (OX - 6.5, USB_Y, ztop), (1, 0, 0), (0, 1, 0), (0, 0, 1), 0.9, depth, sub, out)


# --- Unterteil ------------------------------------------------------------------------------
def lug(s, xc, w, back):
    """Kabelbinder-Steg unter einem Schlitz: Block vom Boden bis zur Schlitzunterkante, darin ein
    Tunnel parallel zur Wand mit 45°-Treppendach. Das Kabel liegt oben auf dem Steg."""
    sgn = 1 if back else -1
    yw = OY if back else 0.0                       # Außenfläche der Wand
    s.box(xc - w / 2, yw, 0, xc + w / 2, yw + sgn * LUG_D, ZN)
    yc = yw + sgn * (T_IN + T_W / 2)
    zb = ZN - T_BAR - T_STEPS[-1][2]
    for tw, z0, z1 in T_STEPS:
        s.box(xc - w / 2 - 0.5, yc - tw / 2, zb + z0, xc + w / 2 + 0.5, yc + tw / 2, zb + z1, sub=True)


def unterteil():
    s = Solid()
    s.box(0, 0, 0, OX, OY, OZ)
    s.box(WALL, WALL, FLOOR, OX - WALL, OY - WALL, OZ + 1, sub=True)
    for (cx, cy, sx, sy) in COLS:                                   # Ecksäulen für die Deckelschrauben
        s.cyl(cx, cy, COL_R, 0, OZ)
        wx = WALL if sx < 0 else OX - WALL                          # Wandinnenseiten der Ecke
        wy = WALL if sy < 0 else OY - WALL
        s.box(wx, wy, 0, cx, cy - sy * COL_R, OZ)
        s.box(wx, wy, 0, cx - sx * COL_R, cy, OZ)
        s.cyl(cx, cy, COL_PILOT / 2, OZ - COL_DEPTH, OZ + 1, sub=True)
    for (x, y) in HOLES:                                            # Abstandshalter
        s.cyl(x, y, STANDOFF_D / 2, FLOOR - 0.5, Z_PCB_BOT)
        s.cyl(x, y, SCREW_D / 2, FLOOR - 1.0, Z_PCB_BOT + 1, sub=True)
    for (x, y) in MOUNTS:
        s.cyl(x, y, MOUNT_D / 2, -1, FLOOR + 1, sub=True)
    for (x, y) in DRAINS:
        s.cyl(x, y, DRAIN_D / 2, -1, FLOOR + 1, sub=True)
    for _, xc, w, _ in FRONT:
        lug(s, xc, w, back=False)
        s.box(xc - w / 2, -1, ZN, xc + w / 2, WALL + 0.5, OZ + 1, sub=True)
    for _, xc, w, _ in BACK:
        lug(s, xc, w, back=True)
        s.box(xc - w / 2, OY - WALL - 0.5, ZN, xc + w / 2, OY + 1, OZ + 1, sub=True)
    s.box(OX - WALL - 0.5, USB_Y - USB_W / 2, USB_Z0, OX + 1, USB_Y + USB_W / 2, OZ + 1, sub=True)
    labels(s)
    return s


# --- Deckel (lokal: Unterseite z = 0, Oberseite z = LID_T) ----------------------------------
def deckel():
    s = Solid()
    s.box(0, 0, 0, OX, OY, LID_T)
    for (cx, cy, _, _) in COLS:
        s.cyl(cx, cy, LID_HOLE / 2, -1, LID_T + 1, sub=True)
    fw, fh = EPD_W + 2 * EPD_CLEAR, EPD_H + 2 * EPD_CLEAR           # Halterahmen Display
    s.box(EPD_X - fw / 2 - EPD_RIB_W, EPD_Y - fh / 2 - EPD_RIB_W, -EPD_RIB_H,
          EPD_X + fw / 2 + EPD_RIB_W, EPD_Y + fh / 2 + EPD_RIB_W, 0)
    s.box(EPD_X - fw / 2, EPD_Y - fh / 2, -EPD_RIB_H - 1, EPD_X + fw / 2, EPD_Y + fh / 2, 0, sub=True)
    wx, wy = EPD_X + WIN_DX, EPD_Y + WIN_DY
    s.box(wx - WIN_W / 2, wy - WIN_H / 2, -1, wx + WIN_W / 2, wy + WIN_H / 2, LID_T + 1, sub=True)
    for _, xc, w, op in FRONT:                                      # Zungen schließen die Schlitze
        s.box(xc - w / 2 + TOL, 0, -(OZ - ZN - op), xc + w / 2 - TOL, WALL, 0)
    for _, xc, w, op in BACK:
        s.box(xc - w / 2 + TOL, OY - WALL, -(OZ - ZN - op), xc + w / 2 - TOL, OY, 0)
    s.box(OX - WALL, USB_Y - USB_W / 2 + TOL, -(OZ - USB_Z0 - USB_OPEN), OX, USB_Y + USB_W / 2 - TOL, 0)
    lid_labels(s)
    return s


def eingebaut(q):
    r = q.copy(); r[:, :, 2] += OZ; return r


def drucklage(q):
    """Deckel (eingebaut) umdrehen, Außenseite aufs Bett: 180° um die x-Achse."""
    r = q.copy()
    r[:, :, 1] = OY - q[:, :, 1]
    r[:, :, 2] = (OZ + LID_T) - q[:, :, 2]
    return r


# --- Prüfungen ------------------------------------------------------------------------------
def overhangs(solid, zbed):
    """Nach unten zeigende Flächen über dem Druckbett: je zusammenhängender Fläche die kleinere
    Seite des umschließenden Rechtecks (= Brücken-/Überhangweite). Gibt die größte zurück."""
    occ, xs, ys, zs = solid.grid()
    worst = 0.0
    for k in range(1, occ.shape[2]):
        z = zs[k]
        m = occ[:, :, k] & ~occ[:, :, k - 1]
        if not m.any() or abs(z - zbed) < 1e-6:
            continue
        seen = np.zeros_like(m)
        for i, j in np.argwhere(m):
            if seen[i, j]:
                continue
            st = [(i, j)]; seen[i, j] = True; cells = []
            while st:
                a, b = st.pop(); cells.append((a, b))
                for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    p, q = a + da, b + db
                    if 0 <= p < m.shape[0] and 0 <= q < m.shape[1] and m[p, q] and not seen[p, q]:
                        seen[p, q] = True; st.append((p, q))
            c = np.array(cells)
            wx = xs[c[:, 0].max() + 1] - xs[c[:, 0].min()]
            wy = ys[c[:, 1].max() + 1] - ys[c[:, 1].min()]
            worst = max(worst, min(wx, wy))
    return worst


def overhangs_flipped(solid):
    """Deckel liegt kopfüber: nach unten zeigend heißt in Drucklage 'oben im lokalen System'."""
    occ, xs, ys, zs = solid.grid()
    f = Solid(); f.xs, f.ys = solid.xs, solid.ys
    f.zs = {r4(LID_T - z) for z in solid.zs}
    f.grid = lambda: (occ[:, :, ::-1], xs, ys, np.array(sorted(f.zs)))
    return overhangs(f, 0.0)


def freiraeume():
    """Abstände zu den Bauteilen (mm)."""
    zt = Z_PCB_TOP
    res = []
    res.append(("Platinenkante <-> Ecksäule (x)", MX - COL_C - COL_R))
    res.append(("Platinenkante <-> Wand vorne/hinten", GAP_Y))
    j1 = (8.5, 19.0); notch = (13.75 - NW_BACK / 2, 13.75 + NW_BACK / 2)
    res.append(("Klemme J1 Körper <-> Schlitzkante (je Seite)", min(j1[0] - notch[0], notch[1] - j1[1])))
    res.append(("Kabel 8 mm im Schlitz hinten (seitlich je Seite)", (NW_BACK - 8) / 2))
    res.append(("Kabel 8 mm im Schlitz hinten (oben, mit Deckel)", OPEN_BACK - 8))
    res.append(("Kabel 6 mm im Schlitz vorne (seitlich je Seite)", (NW_FRONT - 6) / 2))
    res.append(("Kabel 6 mm im Schlitz vorne (oben, mit Deckel)", OPEN_FRONT - 6))
    res.append(("Kabeleinführung Klemme (3 mm ü. Platine) <-> Schlitzunterkante", 3.0 - (ZN - zt)))
    res.append(("Klemmen-Oberkante <-> Deckelunterseite", OZ - (zt + 10)))
    esp_top = zt + 13.5
    res.append(("ESP32-Oberkante <-> Rahmenrippen Deckel", OZ - EPD_RIB_H - esp_top))
    res.append(("ESP32-Oberkante <-> Display-Rückseite inkl. Stecker", OZ - EPD_STACK - esp_top))
    res.append(("Dupont-Stecker J10 (17 mm) <-> Deckelunterseite", OZ - (zt + 17)))
    fy0 = EPD_Y - (EPD_H / 2 + EPD_CLEAR + EPD_RIB_W)
    res.append(("Dupont J10 (y) <-> Display-Rahmen (y), seitlich", fy0 - (pcb(0, 66)[1] + 1.3)))
    res.append(("USB-Buchse (z 10-13) <-> Schlitz unten / oben", min(zt + 10 - USB_Z0, USB_Z0 + USB_OPEN - (zt + 13))))
    res.append(("USB-Stecker 11 x 8 mm <-> Schlitz seitlich je Seite", (USB_W - 11) / 2))
    res.append(("USB-Buchse (px 99,5) -> Außenwand", OX - pcb(99.5, 0)[0]))
    fx1 = EPD_X + EPD_W / 2 + EPD_CLEAR + EPD_RIB_W
    res.append(("Display-Rahmen <-> Ecksäule (x)", (OX - WALL - COL_C - COL_R) - fx1))
    return res


# --- Vorschau -------------------------------------------------------------------------------
def boxq(x0, y0, z0, x1, y1, z1):
    s = Solid(); s.box(x0, y0, z0, x1, y1, z1); return as_quads(s.mesh())


def text_fill_base():
    s = Solid(); labels(s, sub=False, out=-0.08, depth=TXT_DEPTH - 0.02); return as_quads(s.mesh())


def text_fill_lid(ztop):
    s = Solid(); lid_labels(s, sub=False, out=-0.08, depth=TXT_DEPTH - 0.02, ztop=ztop); return as_quads(s.mesh())


def title(img, txt):
    d = ImageDraw.Draw(img); d.text((14, 10), txt, fill=(40, 40, 40)); return img


def vorschau(u, d_local):
    tmp = tempfile.mkdtemp(prefix="bew_d_")
    grey, lidc, dark = (225, 225, 220), (200, 212, 235), (40, 40, 45)
    tb = text_fill_base()
    views = []
    for az, t in ((-35, "Unterteil von vorne rechts (Sensoren S1-S4, USB)"), (145, "Unterteil von hinten links (12V, P1-P4)")):
        p = os.path.join(tmp, f"u{az}.png")
        G.render([(as_quads(u), grey), (tb, dark)], p, size=(1100, 700), az=az, el=32)
        views.append(title(Image.open(p).convert("RGB"), t))
    di = as_quads(eingebaut(d_local))
    p = os.path.join(tmp, "d_top.png")
    G.render([(di, lidc), (text_fill_lid(OZ + LID_T), dark)], p, size=(1100, 700), az=-20, el=55)
    views.append(title(Image.open(p).convert("RGB"), "Deckel von oben (eingebaut)"))
    p = os.path.join(tmp, "d_druck.png")
    G.render([(drucklage(di), lidc)], p, size=(1100, 700), az=-30, el=40)
    views.append(title(Image.open(p).convert("RGB"), "Deckel in Drucklage (Außenseite aufs Bett)"))
    out = Image.new("RGB", (2200, 1400), "white")
    for i, im in enumerate(views):
        out.paste(im, ((i % 2) * 1100, (i // 2) * 700))
    out.save(os.path.join(HERE, "vorschau.png"))


def vorschau_platine(u):
    """Unterteil mit Platine (GLB aus KiCad), Platzhaltern für Klemmen/ESP32/Dupont und Kabeln."""
    saved = sys.modules.get("gehaeuse")
    sys.modules["gehaeuse"] = G                                     # vorschau_platine importiert 'gehaeuse'
    try:
        VP = _load("vorschau_platine_ref", os.path.join(REF, "vorschau_platine.py"))
    finally:
        if saved is None:
            sys.modules.pop("gehaeuse", None)
        else:
            sys.modules["gehaeuse"] = saved
    cli = os.path.join(os.path.dirname(sys.executable), "kicad-cli.exe")
    pcbf = os.path.join(ROOT, "hardware", "kicad", "bewaesserung.kicad_pcb")
    tmp = tempfile.mkdtemp(prefix="bew_d_glb_")
    glb = os.path.join(tmp, "platine.glb")
    subprocess.run([cli, "pcb", "export", "glb", "--force", "--subst-models", "--include-pads",
                    "--include-silkscreen", "--include-soldermask", "--drill-origin", "-o", glb, pcbf],
                   check=True, capture_output=True)
    T, C = VP.load_glb(glb)
    T = T * 1000.0
    T = np.stack([X0 + T[:, :, 0], Y0 - T[:, :, 2], Z_PCB_TOP + T[:, :, 1]], axis=2)
    quads = np.concatenate([T, T[:, 2:3]], axis=1)
    zt = Z_PCB_TOP
    green, black, metal, cable = (40, 140, 90), (30, 30, 35), (175, 175, 180), (70, 70, 80)
    parts = [(as_quads(u), (225, 225, 220)), (text_fill_base(), (40, 40, 45))]
    for x0 in (8.5, 23.5, 41.5, 59.5, 77.5):                       # J1-J5
        (xa, ya), (xb, yb) = pcb(x0, 11.0), pcb(x0 + 10.5, 3.2)
        parts.append((boxq(xa, ya, zt, xb, yb, zt + 10), green))
    for x0 in (11, 28.5, 46, 63.5):                                 # J6-J9
        (xa, ya), (xb, yb) = pcb(x0 - 3.0, 76.8), pcb(x0 + 12.5, 69.0)
        parts.append((boxq(xa, ya, zt, xb, yb, zt + 10), green))
    zd = zt + 8.5                                                   # ESP32 auf Buchsenleisten
    (xa, ya), (xb, yb) = pcb(72.78 - 25.75, 42.7 + 14.15), pcb(72.78 + 25.75, 42.7 - 14.15)
    parts.append((boxq(xa, ya, zd, xb, yb, zd + 1.6), black))
    (xa, ya), (xb, yb) = pcb(72.78 - 24.75, 42.7 + 9), pcb(72.78 - 6.75, 42.7 - 9)
    parts.append((boxq(xa, ya, zd + 1.6, xb, yb, zd + 4.7), metal))
    (xa, ya), (xb, yb) = pcb(97.0, 42.7 + 4), pcb(99.5, 42.7 - 4)
    parts.append((boxq(xa, ya, zt + 10, xb, yb, zt + 13), metal))
    (xa, ya), (xb, yb) = pcb(76.5 - 1.27, 66 + 1.27), pcb(96.8 + 1.27, 66 - 1.27)   # Dupont an J10
    parts.append((boxq(xa, ya, zt + 2.5, xb, yb, zt + 17), black))
    # Kabel (als Vierkant) durch die Schlitze auf die Stege, USB-Stecker rechts
    for _, xc, w, _ in BACK:
        parts.append((boxq(xc - 3.5, pcb(0, 3.2)[1], ZN, xc + 3.5, OY + LUG_D + 12, ZN + 7), cable))
    for _, xc, w, _ in FRONT:
        parts.append((boxq(xc - 2.75, -LUG_D - 12, ZN, xc + 2.75, pcb(0, 76.8)[1], ZN + 5.5), cable))
    xu = pcb(99.5, 0)[0]
    parts.append((boxq(xu, USB_Y - 5.5, zt + 11.5 - 4, OX + 14, USB_Y + 5.5, zt + 11.5 + 4), cable))
    groups = {}
    for i, c in enumerate(map(tuple, np.round(C).astype(int))):
        groups.setdefault(c, []).append(i)
    pp = parts + [(quads[np.array(ix)], c) for c, ix in groups.items()]
    imgs = []
    for az, t in ((-35, "von vorne rechts (Sensoren S1-S4, USB)"), (145, "von hinten links (12 V, Pumpen P1-P4)")):
        p = os.path.join(tmp, f"v{az}.png")
        G.render(pp, p, size=(1200, 820), az=az, el=40)
        imgs.append(title(Image.open(p).convert("RGB"), t))
    out = Image.new("RGB", (2400, 820), "white")
    out.paste(imgs[0], (0, 0)); out.paste(imgs[1], (1200, 0))
    out.save(os.path.join(HERE, "vorschau_mit_platine.png"))


if __name__ == "__main__":
    su, sd = unterteil(), deckel()
    u, dl = su.mesh(), sd.mesh()
    d_print = drucklage(eingebaut(dl))
    nu = write_stl(os.path.join(HERE, "unterteil.stl"), u, "Bewaesserung D Unterteil")
    nd = write_stl(os.path.join(HERE, "deckel.stl"), d_print, "Bewaesserung D Deckel")
    for fn, s_, n_ in (("unterteil.stl", su, nu), ("deckel.stl", sd, nd)):
        t = read_stl(os.path.join(HERE, fn))                        # aus der Datei zurückgelesen
        vox = G.check_closed(G.surface(*s_.grid()))                 # Zellkörper, Prüfung wie Referenz
        print(f"{fn:14s} {n_} Dreiecke, offene Kanten = {check_closed(t)} "
              f"(Zellkörper laut G.check_closed: {vox})")
    vol = lambda t: np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6000.0
    print(f"Volumen: Unterteil {vol(u):.1f} cm³, Deckel {vol(d_print):.1f} cm³ (PETG ca. 1,27 g/cm³ bei 100 %)")
    print(f"Unterteil liegt auf z = {u[:, :, 2].min():.2f}, Deckel (Drucklage) auf z = {d_print[:, :, 2].min():.2f}")
    print(f"größte Überhang-/Brückenweite: Unterteil {overhangs(su, 0.0):.2f} mm, "
          f"Deckel (Drucklage) {overhangs_flipped(sd):.2f} mm")
    print(f"Außenmaß: {OX:.1f} x {OY:.1f} mm (mit Kabelbinder-Stegen {OY + 2 * LUG_D:.1f}), "
          f"Höhe {OZ:.1f} mm, mit Deckel {OZ + LID_T:.1f} mm")
    print("Freiräume:")
    for k, v in freiraeume():
        print(f"  {k:62s} {v:6.2f} mm")
    if "--ohne-bilder" not in sys.argv:
        vorschau(u, dl)
        print("vorschau.png geschrieben")
        vorschau_platine(u)
        print("vorschau_mit_platine.png geschrieben")
