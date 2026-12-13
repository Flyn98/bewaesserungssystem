"""
Gehäuse-Variante B: Wandmontage, alle Kabel nach unten.

Das Gehäuse hängt senkrecht an einer Wand oder einem Pfosten (2 Schlüssellöcher hinten, dazu
eine Schraube unten gegen Abheben). Die Platine steht senkrecht und ist um 180° gedreht:
  - J1-J5 (12 V + Pumpen, dicke Kabel 6-8 mm) sitzen UNTEN, ihre Kabel gehen gerade nach unten.
  - J6-J9 (Sensoren, dünne Kabel 5-6 mm) sitzen OBEN. Deren Kabel laufen nach oben in einen
    Kabelraum über der Platine, dort nach rechts um einen Umlenkpfosten und in einem Kabelkanal
    rechts neben der Platine nach unten.
  - Alle Kabel verlassen das Gehäuse durch Schlitze in der Unterseite; Zugentlastung mit
    Kabelbindern an Ösen-Klötzen innen über den Schlitzen.
  - USB-Buchse des ESP32 zeigt nach links, Aussparung in der linken Wand.
  - Display (Waveshare 2,9") im Deckel, vorne. Deckel wird aufgesteckt und mit 2 Schrauben
    gesichert. Die obere Wand steht als Tropfnase über den Deckel.

Koordinaten (eingebaut): x nach rechts, y nach oben (an der Wand entlang), z aus der Wand heraus
zum Betrachter. Die Rückwand liegt bei z = 0 – das ist zugleich die Drucklage des Unterteils.
Ein Platinenpunkt (px, py) aus KiCad liegt bei x = X0 + 100 - px, y = Y0 + py (180° gedreht).

Erzeugt im eigenen Ordner: unterteil.stl, deckel.stl, vorschau.png, vorschau_mit_platine.png
    & "$env:LOCALAPPDATA\\Programs\\KiCad\\10.0\\bin\\python.exe" -X utf8 gehaeuse.py
"""
import importlib.util
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
REF = os.path.join(ROOT, "hardware", "gehaeuse")


def _lade(name, datei):
    """Modul aus dem Referenzordner unter eigenem Namen laden (diese Datei heißt auch gehaeuse.py)."""
    spec = importlib.util.spec_from_file_location(name, os.path.join(REF, datei))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


G = _lade("gehaeuse_referenz", "gehaeuse.py")   # Solid, surface, write_stl, render, check_closed

PCB_FILE = os.path.join(ROOT, "hardware", "kicad", "bewaesserung.kicad_pcb")
CLI = os.path.join(os.path.dirname(sys.executable), "kicad-cli.exe")

# --- Maße (hier anpassen) -----------------------------------------------------------------
PCB_W, PCB_H, PCB_T = 100.0, 80.0, 1.6
WALL = 2.0          # Seitenwände
BACK = 2.4          # Rückwand (liegt beim Druck auf dem Bett)
GAP = 1.0           # Luft Platine <-> Wand / Trennwand
STANDOFF_H = 6.0    # Platine liegt so weit vor der Rückwand (Lötstellen ca. 2 mm)
STANDOFF_D = 6.5
PILOT_D = 2.5       # Kernloch für Blechschraube 2,9 mm
HEAD = 28.0         # Platz von der Platinenoberseite bis zur Deckel-Innenseite
H_BOT = 20.0        # Raum unter der Platine (Zugentlastung, Kabelschlitze)
H_TOP = 24.0        # Kabelraum über der Platine (Sensorkabel biegen nach rechts)
DIV_T = 2.0         # Trennwand zwischen Platine und Kabelkanal
CH_W = 16.0         # lichte Breite Kabelkanal rechts (4 Sensorkabel, je 5-6 mm)

LID_T = 2.0         # Deckelplatte
LIP_W, LIP_H = 1.6, 4.0     # Steckrand am Deckel
LIP_CLEAR = 0.3             # Spiel Steckrand <-> Wand
NOSE = 1.5          # so weit steht die obere Wand vor dem Deckel (Tropfnase)
LID_HOLE_D = 3.4    # Durchgang für Deckelschraube 2,9 mm
POST_D = 8.0        # Schraubpfosten für den Deckel

EPD_W, EPD_H, EPD_T = 89.5, 38.0, 3.0   # Waveshare 2,9" Modul (Dicke mit Panel geschätzt)
EPD_PLUG = 6.0                          # Stecker auf der Modulrückseite (Lage unbekannt)
EPD_CLEAR = 0.4
EPD_RIB_W, EPD_RIB_H = 1.2, 3.0
WIN_W, WIN_H = 80.0, 33.0               # Sichtfenster (Anzeigefläche 66,9 x 29,1 mm)
WIN_DX, WIN_DY = 0.0, 0.0               # Versatz Fenster gegen Modulmitte, falls nötig

NOTCH_W = 11.0      # Öffnung unten: so breit um die äußeren Kabel J5 und J1 herum (mm)
Z_SILL = 11.0       # Steg unten in der Unterseite bis zu dieser Höhe, darüber offen bis zum Deckel
DRAIN_W, DRAIN_H = 6.0, 2.0   # Ablauflöcher für Kondenswasser unten an der Rückwand
TIE_W, TIE_H = 5.5, 2.8     # Kanal für Kabelbinder bis 4,8 mm breit
TB_W, TB_Y0, TB_Y1, TB_Z = 7.0, 6.0, 14.0, 12.5   # Kabelbinder-Klötze (x-Breite, y, Höhe z)

KEY_HEAD_D = 9.0    # Schlüsselloch: Schraubenkopf bis ca. 8,5 mm
KEY_SLOT_W = 4.4    # Schlitz für den Schraubenschaft (3,5-4 mm)
KEY_TRAVEL = 9.0    # Weg vom großen Loch bis zum Schlitzende
KEY_POCKET = 3.5    # Platz für den Schraubenkopf hinter der Rückwand
KEY_SPACING = 70.0  # Abstand der beiden Schlüssellöcher (zum Bohren an der Wand)
WALL_SCREW_D = 4.5  # Schraube unten gegen Abheben

# --- abgeleitete Größen ---------------------------------------------------------------------
X0 = WALL + GAP                       # linke Platinenkante
Y0 = WALL + H_BOT                     # untere Platinenkante
DIV_X0 = X0 + PCB_W + GAP
DIV_X1 = DIV_X0 + DIV_T
CH_X1 = DIV_X1 + CH_W                 # Innenseite rechte Wand
OX = CH_X1 + WALL
OY = Y0 + PCB_H + H_TOP + WALL
Z_PCB_BOT = BACK + STANDOFF_H
Z_PCB_TOP = Z_PCB_BOT + PCB_T
OZ = Z_PCB_TOP + HEAD                 # Wandoberkante = Deckel-Innenseite

LID_Y1 = OY - WALL - LIP_CLEAR        # Deckel endet unter der Tropfnase
EPD_CX = X0 + PCB_W / 2 + 3.0         # Display-Mitte (nicht über der Trennwand)
EPD_CY = Y0 + 42.0
KEY_Y = Y0 + PCB_H + 8.0              # großes Loch; Schlitz geht von hier nach oben
KEY_XS = (OX / 2 - KEY_SPACING / 2, OX / 2 + KEY_SPACING / 2)
POST_A = (X0 + 5.5, OY - WALL - 6.5)              # Deckelschraube oben links
POST_B = (DIV_X0 + DIV_T / 2, Y0 + PCB_H + 5.0)   # Umlenk- und Schraubpfosten auf der Trennwand
WALL_SCREW = (X0 + 6.0, WALL + 10.0)


def pc(px, py):
    """KiCad-Platinenkoordinate -> Gehäusekoordinate (x, y), Platine 180° gedreht."""
    return X0 + PCB_W - px, Y0 + py


def pc_box(px0, px1, py0, py1, h0, h1):
    """Rechteck aus KiCad (px, py) und Höhe über Platine -> Quader (x0, y0, z0, x1, y1, z1)."""
    xa, ya = pc(px1, py0); xb, yb = pc(px0, py1)
    return (xa, ya, Z_PCB_TOP + h0, xb, yb, Z_PCB_TOP + h1)


HOLES = [pc(x, y) for (x, y) in [(3.5, 3.5), (96.5, 3.5), (3.5, 76.5), (96.5, 76.5)]]
J_LOW = [(8.5, 19.0)] + [(x0 - 2.5, x0 + 8.0) for x0 in (26, 44, 62, 80)]     # J1..J5 (px)
J_HIGH = [(x0 - 3.0, x0 + 12.5) for x0 in (11, 28.5, 46, 63.5)]               # J6..J9 (px)
CABLE_X_LOW = [pc((a + b) / 2, 0)[0] for a, b in J_LOW]                      # Kabelmitte J1..J5
CH_XC = (DIV_X1 + CH_X1) / 2
DRAINS = [WALL + 6.0] + [(a + b) / 2 for a, b in zip(CABLE_X_LOW[1:], CABLE_X_LOW[:-1])] + [CH_XC]
USB_Y = pc(0, 42.7)[1]
USB_FACE_X = pc(99.5, 0)[0]          # Steckseite der USB-Buchse
USB_ZC = Z_PCB_TOP + 11.5


# --- Körper mit Zugriff auf das Zellgitter (für die Freiraum-Prüfung) -------------------------
class Solid(G.Solid):
    def grid(self):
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
        return xs, ys, zs, occ

    def mesh(self):
        xs, ys, zs, occ = self.grid()
        self._grid = (xs, ys, zs, occ)
        return G.surface(occ, xs, ys, zs)


def clearance(grid, b, dz=0.0):
    """Kleinster Abstand (mm) zwischen Quader b und dem Zellkörper; 0 = berührt/schneidet."""
    xs, ys, zs, occ = grid
    i, j, k = np.nonzero(occ)
    lo = np.stack([xs[i], ys[j], zs[k] + dz], 1); hi = np.stack([xs[i + 1], ys[j + 1], zs[k + 1] + dz], 1)
    bl, bh = np.array(b[:3]), np.array(b[3:])
    d = np.maximum(0, np.maximum(lo - bh, bl - hi))
    return float(np.sqrt((d ** 2).sum(1)).min())


def box_dist(a, b):
    d = np.maximum(0, np.maximum(np.array(a[:3]) - np.array(b[3:]), np.array(b[:3]) - np.array(a[3:])))
    return float(np.sqrt((d ** 2).sum()))


# --- Unterteil (Drucklage = Einbaulage, Rückwand auf dem Bett) --------------------------------
def unterteil_solid(abstandshalter=True):
    s = Solid()
    s.box(0, 0, 0, OX, OY, OZ)                                            # Vollkörper
    s.box(WALL, WALL, BACK, OX - WALL, OY - WALL, OZ + 1, sub=True)       # Innenraum
    s.box(0, OY - WALL, OZ - 0.01, OX, OY, OZ + LID_T + NOSE)             # Tropfnase oben

    for (x, y) in HOLES if abstandshalter else []:                        # Abstandshalter
        s.cyl(x, y, STANDOFF_D / 2, BACK - 0.01, Z_PCB_BOT)
    s.box(DIV_X0, WALL + LIP_W + LIP_CLEAR + 0.6, BACK - 0.01, DIV_X1, POST_B[1], OZ - 0.3)  # Trennwand
    for (x, y) in (POST_A, POST_B):                                       # Deckel-Schraubpfosten
        s.cyl(x, y, POST_D / 2, BACK - 0.01, OZ)
    for kx in KEY_XS:                                                     # Schlüsselloch-Kappen
        r = KEY_HEAD_D / 2 + 1.8
        s.box(kx - r, KEY_Y - r, BACK - 0.01, kx + r, OY - WALL + 0.01, BACK + KEY_POCKET + 1.6)
    for x in CABLE_X_LOW + [CH_XC]:                                       # Kabelbinder-Klötze
        w = TB_W if x != CH_XC else TB_W + 2
        s.box(x - w / 2, TB_Y0, BACK - 0.01, x + w / 2, TB_Y1, TB_Z)

    # --- Bohrungen und Aussparungen ---
    for (x, y) in HOLES:
        s.cyl(x, y, PILOT_D / 2, -1, Z_PCB_BOT + 1, sub=True)
    for (x, y) in (POST_A, POST_B):
        s.cyl(x, y, PILOT_D / 2, OZ - 11, OZ + 1, sub=True)
    for kx in KEY_XS:
        hr = KEY_HEAD_D / 2
        s.cyl(kx, KEY_Y, hr, -1, BACK + KEY_POCKET, sub=True)                       # großes Loch
        s.box(kx - KEY_SLOT_W / 2, KEY_Y, -1, kx + KEY_SLOT_W / 2, KEY_Y + KEY_TRAVEL, BACK + 0.01, sub=True)
        s.cyl(kx, KEY_Y + KEY_TRAVEL, KEY_SLOT_W / 2, -1, BACK + 0.01, sub=True)    # Schlitz
        s.box(kx - hr, KEY_Y, BACK, kx + hr, KEY_Y + KEY_TRAVEL, BACK + KEY_POCKET, sub=True)
        s.cyl(kx, KEY_Y + KEY_TRAVEL, hr, BACK, BACK + KEY_POCKET, sub=True)        # Kopfweg
    s.cyl(*WALL_SCREW, WALL_SCREW_D / 2, -1, BACK + 1, sub=True)
    for x in CABLE_X_LOW + [CH_XC]:                                       # Kanal für Kabelbinder
        s.box(x - TB_W / 2 - 2, TB_Y0 + (TB_Y1 - TB_Y0 - TIE_W) / 2, BACK, x + TB_W / 2 + 2,
              TB_Y1 - (TB_Y1 - TB_Y0 - TIE_W) / 2, BACK + TIE_H, sub=True)
    # Kabelöffnungen unten: über einem Steg (z < Z_SILL) offen bis zur Oberkante, der Deckelrand
    # schließt sie oben ab. Kabel werden von vorne eingelegt.
    s.box(min(CABLE_X_LOW) - NOTCH_W / 2, -1, Z_SILL, max(CABLE_X_LOW) + NOTCH_W / 2, WALL + 1, OZ + 1, sub=True)
    s.box(DIV_X1, -1, Z_SILL, CH_X1, WALL + 1, OZ + 1, sub=True)          # Ausgang Kabelkanal
    for x in DRAINS:                                                      # Ablauflöcher
        s.box(x - DRAIN_W / 2, -1, BACK, x + DRAIN_W / 2, WALL + 1, BACK + DRAIN_H, sub=True)
    s.box(-1, USB_Y - 7.0, USB_ZC - 6.0, WALL + 1, USB_Y + 7.0, OZ + 1, sub=True)   # USB links
    return s


# --- Deckel (Einbaulage: Platte bei z = OZ ... OZ + LID_T) -----------------------------------
def deckel_solid():
    s = Solid()
    s.box(0, 0, OZ, OX, LID_Y1, OZ + LID_T)                              # Platte
    i0 = WALL + LIP_CLEAR
    s.box(i0, i0, OZ - LIP_H, OX - i0, OY - i0, OZ + 0.01)               # Steckrand
    s.box(i0 + LIP_W, i0 + LIP_W, OZ - LIP_H - 1, OX - i0 - LIP_W, OY - i0 - LIP_W, OZ, sub=True)
    fw, fh = EPD_W + 2 * EPD_CLEAR, EPD_H + 2 * EPD_CLEAR                # Halterahmen Display
    s.box(EPD_CX - fw / 2 - EPD_RIB_W, EPD_CY - fh / 2 - EPD_RIB_W, OZ - EPD_RIB_H,
          EPD_CX + fw / 2 + EPD_RIB_W, EPD_CY + fh / 2 + EPD_RIB_W, OZ + 0.01)
    s.box(EPD_CX - fw / 2, EPD_CY - fh / 2, OZ - EPD_RIB_H - 1, EPD_CX + fw / 2, EPD_CY + fh / 2, OZ, sub=True)
    wx, wy = EPD_CX + WIN_DX, EPD_CY + WIN_DY
    s.box(wx - WIN_W / 2, wy - WIN_H / 2, OZ - 1, wx + WIN_W / 2, wy + WIN_H / 2, OZ + LID_T + 1, sub=True)
    for (x, y) in (POST_A, POST_B):
        s.cyl(x, y, LID_HOLE_D / 2, OZ - 1, OZ + LID_T + 1, sub=True)
    return s


def druckLage_deckel(q):
    """Deckel umdrehen (Außenseite aufs Bett): 180° um die x-Achse."""
    r = q.copy()
    r[:, :, 1] = OY - q[:, :, 1]
    r[:, :, 2] = (OZ + LID_T) - q[:, :, 2]
    return r


def mounted(q):
    """Einbaulage -> Bildkoordinaten für G.render (dort ist z oben): (x, y, z) -> (x, -z, y)."""
    return np.stack([q[..., 0], -q[..., 2], q[..., 1]], axis=-1)


def box_quads(b):
    s = G.Solid(); s.box(*b); return s.mesh()


def volume(q):
    t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    return float(np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6.0)


# --- Bauteile (Hüllquader) für die Freiraum-Prüfung --------------------------------------------
def bauteile():
    b = {}
    for n, (a, c) in enumerate(J_LOW, 1):
        b[f"J{n} Klemme"] = pc_box(a, c, 3.2, 11.0, 0, 10)
    for n, (a, c) in enumerate(J_HIGH, 6):
        b[f"J{n} Klemme"] = pc_box(a, c, 69.0, 76.8, 0, 10)
    b["ESP32 mit Buchsenleisten"] = pc_box(72.8 - 25.75, 72.8 + 25.75, 42.7 - 14.15, 42.7 + 14.15, 0, 13.5)
    b["J10 + Dupont-Stecker (+5 mm Biegung)"] = pc_box(75.2, 98.1, 64.0, 68.0, 0, 17 + 5)
    b["USB-Stecker (Umspritzung 11 x 9 mm)"] = (-40, USB_Y - 5.5, USB_ZC - 4.5, USB_FACE_X, USB_Y + 5.5, USB_ZC + 4.5)
    for n, x in enumerate(CABLE_X_LOW, 1):
        b[f"Kabel J{n} (8 mm)"] = (x - 4, -30, TB_Z + 0.5, x + 4, Y0 + 3.2, TB_Z + 8.5)
    b["Sensorkabel im Kanal (4 x 6 mm)"] = (DIV_X1 + 1, -30, TB_Z + 0.5, CH_X1 - 1, Y0 + PCB_H, TB_Z + 12.5)
    return b


def display_hull():
    """Displaymodul im Deckel, ungünstigster Fall: Stecker irgendwo auf der ganzen Rückseite."""
    return (EPD_CX - EPD_W / 2, EPD_CY - EPD_H / 2, OZ - EPD_T - EPD_PLUG,
            EPD_CX + EPD_W / 2, EPD_CY + EPD_H / 2, OZ)


def pruefen(us, ds):
    ug = us._grid; dg = ds._grid
    print("\nFreiräume (mm, 0 = Berührung):")
    rows = []
    for name, b in bauteile().items():
        cu = clearance(ug, b); cd = clearance(dg, b)
        rows.append((name, cu, cd))
        print(f"  {name:40s} Unterteil {cu:5.1f}   Deckel {cd:5.1f}")
    dh = display_hull()
    for name in ("ESP32 mit Buchsenleisten", "J10 + Dupont-Stecker (+5 mm Biegung)", "J6 Klemme", "J9 Klemme"):
        print(f"  Display-Rückseite+Stecker <-> {name:28s} {box_dist(dh, bauteile()[name]):5.1f}")
    print(f"  Display-Rückseite+Stecker <-> Unterteil (Trennwand, Pfosten) {clearance(ug, dh):5.1f}")
    print(f"  Platine <-> Wände links/rechts(Trennwand)/unten/oben: {X0 - WALL:.1f} / {DIV_X0 - X0 - PCB_W:.1f} / "
          f"{Y0 - TB_Y1:.1f} (zu Kabelbinder-Klötzen) / {OY - WALL - Y0 - PCB_H:.1f}")
    print(f"  Platinenunterseite <-> Rückwand: {STANDOFF_H:.1f}")
    ns = unterteil_solid(abstandshalter=False); ns.mesh()
    pcb = (X0, Y0, Z_PCB_BOT - 2.0, X0 + PCB_W, Y0 + PCB_H, Z_PCB_TOP)     # mit 2 mm Lötstellen
    print(f"  Platine (+2 mm Lötstellen) <-> Unterteil ohne Abstandshalter: {clearance(ns._grid, pcb):.1f}")
    return rows


# --- Vorschau mit echter Platine --------------------------------------------------------------
def platine_quads():
    sys.path.insert(0, REF)                # vorschau_platine importiert dort "gehaeuse"
    VP = _lade("vorschau_platine_referenz", "vorschau_platine.py")
    tmp = os.path.join(tempfile.mkdtemp(prefix="bew_glb_b_"), "platine.glb")
    subprocess.run([CLI, "pcb", "export", "glb", "--force", "--subst-models", "--include-pads",
                    "--include-silkscreen", "--include-soldermask", "--drill-origin", "-o", tmp, PCB_FILE],
                   check=True, capture_output=True)
    T, C = VP.load_glb(tmp)
    T = T * 1000.0                         # m -> mm; glTF: x = px, y = Höhe, z = py - 80
    px, h, py = T[:, :, 0], T[:, :, 1], T[:, :, 2] + PCB_H
    x, y = pc(px, py)
    T = np.stack([x, y, Z_PCB_TOP + h], axis=2)
    quads = np.concatenate([T, T[:, 2:3]], axis=1)
    groups = {}
    for i, c in enumerate(map(tuple, np.round(C).astype(int))):
        groups.setdefault(c, []).append(i)
    return [(quads[np.array(ix)], c) for c, ix in groups.items()]


def platzhalter():
    """Teile ohne KiCad-3D-Modell (Klemmen, ESP32) und schematische Kabel."""
    green, parts = (40, 140, 90), []
    for b in [v for k, v in bauteile().items() if "Klemme" in k]:
        parts.append((box_quads(b), green))
    zt = Z_PCB_TOP
    xa, ya, _, xb, yb, _ = pc_box(72.8 - 25.75, 72.8 + 25.75, 42.7 - 14.15, 42.7 + 14.15, 0, 0)
    parts.append((box_quads((xa, ya, zt + 8.5, xb, yb, zt + 10.1)), (30, 30, 35)))
    xm, ym, _, xn, yn, _ = pc_box(72.8 - 25.75 + 1, 72.8 - 25.75 + 19, 42.7 - 9, 42.7 + 9, 0, 0)
    parts.append((box_quads((xm, ym, zt + 10.1, xn, yn, zt + 13.2)), (190, 190, 195)))
    xu, yu, _, xv, yv, _ = pc_box(72.8 + 25.75 - 6, 72.8 + 25.75 + 1, 42.7 - 4, 42.7 + 4, 0, 0)
    parts.append((box_quads((xu, yu, zt + 10.1, xv, yv, zt + 13.1)), (160, 160, 165)))
    # Kabel (schematisch): J1-J5 gerade nach unten
    cab, cab2 = (55, 55, 60), (95, 80, 60)
    for x in CABLE_X_LOW:
        parts.append((box_quads((x - 3.5, -25, TB_Z + 0.2, x + 3.5, Y0 + 3.0, TB_Z + 7.2)), cab))
    # Sensorkabel: hoch in den Kabelraum, nach rechts über den Pfosten, im Kanal nach unten
    r = 2.6
    lanes = [(TB_Z + 0.5, 0), (TB_Z + 6.2, 0), (TB_Z + 0.5, 1), (TB_Z + 6.2, 1)]   # (z, Spur)
    for (a, c), (z0, lane) in zip(J_HIGH, lanes):
        xc = pc((a + c) / 2, 0)[0]
        yt = POST_B[1] + POST_D / 2 + r + 0.5 + lane * 6.0
        xk = POST_B[0] + POST_D / 2 + r + 0.3 + lane * 2 * r
        ytop = Y0 + 76.8
        for b in ((xc - r, ytop, z0, xc + r, yt + r, z0 + 2 * r),
                  (xc - r, yt - r, z0, xk + r, yt + r, z0 + 2 * r),
                  (xk - r, -25, z0, xk + r, yt + r, z0 + 2 * r)):
            parts.append((box_quads(b), cab2))
    return parts


def bild(parts, path, size, az, el):
    G.render([(mounted(q), c) for q, c in parts], path, size=size, az=az, el=el)
    return Image.open(path)


if __name__ == "__main__":
    us, ds = unterteil_solid(), deckel_solid()
    u, d = us.mesh(), ds.mesh()
    d_print = druckLage_deckel(d)
    nu = G.write_stl(os.path.join(HERE, "unterteil.stl"), u, "Bewaesserung B Unterteil")
    nd = G.write_stl(os.path.join(HERE, "deckel.stl"), d_print, "Bewaesserung B Deckel")
    for name, q in (("Unterteil", u), ("Deckel", d_print)):
        print(f"{name}: offene Kanten = {G.check_closed(q)}, Volumen {volume(q) / 1000:.1f} cm³")
    print(f"Außenmaß: {OX:.1f} breit x {OY:.1f} hoch x {OZ + LID_T:.1f} tief "
          f"(mit Tropfnase {OZ + LID_T + NOSE:.1f}) mm")
    print(f"Schlüssellöcher: Abstand {KEY_SPACING:.0f} mm, {OY - KEY_Y - KEY_TRAVEL:.1f} mm unter der Oberkante, "
          f"x = {KEY_XS[0]:.1f} / {KEY_XS[1]:.1f}")
    print(f"unterteil.stl: {nu} Dreiecke, deckel.stl: {nd} Dreiecke")
    pruefen(us, ds)

    tmpd = tempfile.mkdtemp(prefix="bew_b_")
    grey, blue = (225, 225, 220), (200, 212, 235)
    sh = OX + 30
    lid_front = d.copy(); lid_front[:, :, 0] += sh
    a = bild([(u, grey), (lid_front, blue)], os.path.join(tmpd, "a.png"), (1400, 760), -28, 22)
    lid_back = d.copy(); lid_back[:, :, 0] -= sh
    b = bild([(u, grey), (lid_back, blue)], os.path.join(tmpd, "b.png"), (1400, 760), 152, 22)
    c = bild([(u, grey)], os.path.join(tmpd, "e.png"), (1400, 760), -22, -38)
    out = Image.new("RGB", (1400, 2280), "white")
    out.paste(a, (0, 0)); out.paste(b, (0, 760)); out.paste(c, (0, 1520))
    out.save(os.path.join(HERE, "vorschau.png"))
    print("vorschau.png geschrieben")

    if "--ohne-platine" not in sys.argv:
        parts = [(u, grey)] + platzhalter() + platine_quads()
        a = bild(parts, os.path.join(tmpd, "c.png"), (1200, 1000), -25, 12)
        b = bild(parts, os.path.join(tmpd, "d.png"), (1200, 1000), 35, 28)
        out = Image.new("RGB", (2400, 1000), "white"); out.paste(a, (0, 0)); out.paste(b, (1200, 0))
        out.save(os.path.join(HERE, "vorschau_mit_platine.png"))
        print("vorschau_mit_platine.png geschrieben")
