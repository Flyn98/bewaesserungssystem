"""
Gehäuse-Variante C "belüftet + Schnappdeckel" für die Trägerplatine (100 x 80 mm), zum 3D-Drucken.

Idee (Gewächshaus: Kondenswasser und Hitze):
- Luft kommt unten seitlich (linke und rechte Wand, Höhe Platine) herein, steigt an der Platine
  vorbei nach oben und geht oben seitlich durch Schlitze unter dem überstehenden Deckel hinaus.
  Alle Öffnungen sitzen in senkrechten Wänden, kein Loch zeigt nach oben. Der Deckel steht ringsum
  5 mm über und hat eine Tropfkante: Wasser von oben tropft neben dem Gehäuse ab.
- 4 Ablauflöcher im Boden, falls doch Wasser hineinkommt.
- Der Deckel rastet ohne Werkzeug ein: 4 Schnapphaken innen an der linken und rechten Wand greifen
  in Fenster in der Wand. Abziehen mit etwas Kraft (Rastfläche 45 Grad), keine Schrauben.
- Kabel liegen locker in offenen Aussparungen (hinten 12 V + Pumpen, vorne Sensoren, rechts USB).
- Display hinter einem Fenster im Deckel, in einem Halterahmen (Platz für eine Klarsichtscheibe).

Erzeugt in diesem Ordner: unterteil.stl, deckel.stl (Drucklage), vorschau.png, vorschau_mit_platine.png.

    & "$env:LOCALAPPDATA\\Programs\\KiCad\\10.0\\bin\\python.exe" -X utf8 hardware\\gehaeuse_varianten\\c_belueftet\\gehaeuse.py

Koordinaten wie im Referenzgehäuse: x nach rechts, y nach hinten (Pumpen-Seite), z nach oben, mm.
Ein Platinenpunkt (px, py) aus KiCad liegt bei x = OFS_X + px, y = OFS_Y + (80 - py).
"""
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
REF = os.path.join(ROOT, "hardware", "gehaeuse")
sys.path.insert(0, REF)                    # Referenzgehäuse zuerst finden (nicht diese Datei)
import gehaeuse as G                       # noqa: E402  Solid, surface, write_stl, render, check_closed
import vorschau_platine as VP              # noqa: E402  load_glb, kicad-cli, Platinendatei

# --- Maße (hier anpassen) -----------------------------------------------------------------
PCB_W, PCB_H, PCB_T = G.PCB_W, G.PCB_H, G.PCB_T
WALL = 2.0          # Wandstärke
FLOOR = 2.0         # Bodenstärke
GAP_X = 4.0         # Luft links/rechts neben der Platine (Luftkanal nach oben, Platz für die Haken)
GAP_Y = 1.0         # Luft vorne/hinten
STANDOFF_H = 5.0    # Platine liegt so hoch über dem Boden (Lötstellen ca. 2 mm)
STANDOFF_D = 6.0
SCREW_D = 2.5       # Bohrung für Blechschraube 2,9 mm / Kunststoffschraube M3
HEADROOM = 28.5     # Platine-Oberseite bis Wandoberkante (= Deckelunterseite); +1,5 mm Reserve für hohe ESP32-Buchsenleisten
MOUNT_D = 4.5       # Loch in den 2 Befestigungslaschen außen links/rechts (Schraube bis 4 mm)
TAB_L, TAB_W, TAB_T = 10.0, 14.0, 2.5   # Laschen: so weit vor der Wand, Breite, Dicke (liegen auf dem Druckbett)
DRAIN_D = 4.0       # 4 Ablauflöcher im Boden

# Lüftung: senkrechte Schlitze in der linken und rechten Wand
VENT_W, VENT_PITCH = 3.0, 6.0
LOW_Z = None        # unten: (z0, z1), wird unten berechnet: Boden + 1 ... Platine + 4
HIGH_GAP = 2.0      # oben: Schlitze enden so weit unter der Wandoberkante
HIGH_H = 9.0        # Höhe der oberen Schlitze

# Deckel
LID_T = 2.0         # Deckelplatte
OVH = 5.0           # Überstand über die Außenwand ringsum (Regenschutz der oberen Schlitze)
SKIRT_T, SKIRT_H = 1.6, 5.0   # Tropfkante am Rand, hängt so weit unter die Deckelunterseite
LUG_T, LUG_H, LUG_CLR = 1.6, 4.0, 0.3   # Zentrierlaschen innen an Vorder- und Rückwand

# Schnapphaken (am Deckel, innen an der linken/rechten Wand) und Fenster in der Wand
HK_W = 8.0          # Breite (in y)
HK_T = 1.8          # Dicke (4 Bahnen à 0,45 mm)
HK_CLR = 0.3        # Spiel Haken - Wand
HK_E = 1.0          # Nase steht so weit vor (greift HK_E - HK_CLR = 0,7 mm ins Fenster)
HK_PLAY = 0.2       # senkrechtes Spiel im Fenster (Deckel klemmt nicht)
HK_FLAT = 0.4       # gerades Stück an der Nase
HK_LEAD = 30.0      # Einführschräge, Grad gegen die Senkrechte (leicht aufstecken)
WIN_TOP = 14.0      # Fenster-Oberkante unter der Wandoberkante (macht den Haken lang und weich)
HK_FILLET = 1.2     # Kehle an der Hakenwurzel (Innenseite, 45-Grad-Treppe), weniger Kerbspannung
WIN_H = 5.0
WIN_CLR = 0.5       # seitliches Spiel im Fenster
DZ = 0.2            # Stufenhöhe der Schrägen (eine Druckschicht)

# Display (Waveshare 2,9" e-Paper)
EPD_W, EPD_H = 89.5, 38.0
EPD_CLEAR = 0.4
EPD_RIB_W, EPD_RIB_H = 1.6, 3.0
EPD_T = 3.0         # Annahme: Moduldicke (Platine + Glas)
EPD_CONN = 6.0      # Stecker auf der Modulrückseite
COVER_T = 1.0       # Platz für die Klarsichtscheibe zwischen Deckel und Display (PET/Acryl bis 1 mm, gehört dazu)
WIN_W_, WIN_H_ = 80.0, 33.0   # Sichtfenster (großzügig, Lage der Anzeigefläche unbekannt)
EPD_CX, EPD_CY = None, None   # Mitte des Displays (None: Gehäusemitte)
WIN_DX, WIN_DY = 0.0, 0.0     # Versatz des Fensters gegenüber der Modulmitte

# Beschriftung auf der Deckeloberseite (vertieft, Pixelschrift 3 x 5)
TXT_PX = 1.0        # Pixelgröße (Zeichen 3 x 5 mm)
TXT_DEPTH = 0.6     # Schrifttiefe (Deckel 2 mm, bleiben 1,4 mm)
TXT_GROW = 0.1      # Pixel je Seite etwas größer: schräg benachbarte Pixel überlappen (sonst Kante mit 4 Flächen)

ROUND = 3           # Koordinaten auf 0,001 mm runden (keine Splitterzellen im Gitter)

OFS_X = WALL + GAP_X
OFS_Y = WALL + GAP_Y
OX = PCB_W + 2 * OFS_X
OY = PCB_H + 2 * OFS_Y
Z_PCB_BOT = FLOOR + STANDOFF_H
Z_PCB_TOP = Z_PCB_BOT + PCB_T
OZ = round(Z_PCB_TOP + HEADROOM, 2)
LOW_Z = (FLOOR + 1.0, Z_PCB_TOP + 4.0)
HIGH_Z = (OZ - HIGH_GAP - HIGH_H, OZ - HIGH_GAP)
ECX = OX / 2 if EPD_CX is None else EPD_CX
ECY = OY / 2 if EPD_CY is None else EPD_CY


def pcb(px, py):
    """KiCad-Platinenkoordinate -> Gehäusekoordinate (x, y)."""
    return OFS_X + px, OFS_Y + (PCB_H - py)


HOLES = [pcb(x, y) for (x, y) in [(3.5, 3.5), (96.5, 3.5), (3.5, 76.5), (96.5, 76.5)]]
USB_Y = pcb(0, 42.7)[1]
USB_Z = Z_PCB_TOP + 11.5            # Mitte der USB-Buchse
USB_NOTCH = (USB_Y - 7.0, USB_Y + 7.0, Z_PCB_TOP + 5.0)
NOTCH_Z = Z_PCB_TOP + 1.5
NOTCHES = [
    ("hinten", OFS_X + 8.0, OFS_X + 19.0),                       # J1 12 V
    *[("hinten", OFS_X + x0 - 3.0, OFS_X + x0 + 8.0) for x0 in (26, 44, 62, 80)],   # J2-J5
    ("vorne", OFS_X + 8.0, OFS_X + 77.0),                        # J6-J9 Sensoren
]
# Haken: (Wand, y-Mitte). Rechts unsymmetrisch, damit der Deckel nur richtig herum passt.
HOOKS = [("links", 16.0), ("links", OY - 16.0), ("rechts", 16.0), ("rechts", OY - 24.0)]
LUGS = [("vorne", 4.0, 12.0), ("vorne", OX - 20.0, OX - 10.0),
        ("hinten", 4.0, 12.0), ("hinten", OX - 14.0, OX - 6.0)]
MOUNTS = [(-TAB_L / 2 - 0.5, OY / 2), (OX + TAB_L / 2 + 0.5, OY / 2)]   # in den Laschen, mit Platine erreichbar
DRAINS = [(OFS_X + 20, OFS_Y + 20), (OFS_X + 80, OFS_Y + 20), (OFS_X + 20, OFS_Y + 60), (OFS_X + 80, OFS_Y + 60)]


# --- Gitterkörper mit schneller Vernetzung -----------------------------------------------
class Solid(G.Solid):
    """Wie G.Solid, aber gerundete Koordinaten und speichersparende Belegung (Index-Bereiche)."""

    def box(self, x0, y0, z0, x1, y1, z1, sub=False):
        r = lambda v: round(float(v), ROUND)
        super().box(r(x0), r(y0), r(z0), r(x1), r(y1), r(z1), sub)

    def cyl(self, cx, cy, rad, z0, z1, sub=False):
        super().cyl(round(cx, ROUND), round(cy, ROUND), rad, round(z0, ROUND), round(z1, ROUND), sub)

    def mesh(self):
        xs, ys, zs = (np.array(sorted({round(v, 4) for v in s})) for s in (self.xs, self.ys, self.zs))
        cx, cy, cz = (0.5 * (a[1:] + a[:-1]) for a in (xs, ys, zs))
        occ = np.zeros((len(cx), len(cy), len(cz)), bool)
        rng = lambda c, a, b: slice(np.searchsorted(c, a, "right"), np.searchsorted(c, b, "left"))
        for mode, kind, p in self.ops:
            val = mode == "add"
            if kind == "box":
                x0, y0, z0, x1, y1, z1 = p
                occ[rng(cx, x0, x1), rng(cy, y0, y1), rng(cz, z0, z1)] = val
            else:
                ccx, ccy, rad, z0, z1 = p
                m2 = (cx[:, None] - ccx) ** 2 + (cy[None, :] - ccy) ** 2 < rad * rad
                sub = occ[:, :, rng(cz, z0, z1)]
                sub[m2] = val
        return G.surface(occ, xs, ys, zs)


def slots(y_from, y_to, avoid):
    """Mitten der Lüftungsschlitze zwischen y_from und y_to, ohne die Bereiche in avoid."""
    out, y = [], y_from + VENT_W / 2
    while y + VENT_W / 2 <= y_to:
        if all(y + VENT_W / 2 + 2.0 <= a or y - VENT_W / 2 - 2.0 >= b for a, b in avoid):
            out.append(y)
        y += VENT_PITCH
    return out


def win_range(yc):
    return yc - HK_W / 2 - WIN_CLR, yc + HK_W / 2 + WIN_CLR


def vent_layout(wall):
    wins = [win_range(yc) for w, yc in HOOKS if w == wall]
    usb = [(USB_NOTCH[0], USB_NOTCH[1])] if wall == "rechts" else []
    low = slots(WALL + 4.0, OY - WALL - 4.0, usb)
    high = slots(WALL + 4.0, OY - WALL - 4.0, wins + usb)
    return low, high, wins


# --- Unterteil ------------------------------------------------------------------------------
def unterteil(cuts=()):
    s = Solid()
    s.box(0, 0, 0, OX, OY, OZ)
    s.box(WALL, WALL, FLOOR, OX - WALL, OY - WALL, OZ + 1, sub=True)
    for (x, y) in HOLES:
        s.cyl(x, y, STANDOFF_D / 2, FLOOR - 0.01, Z_PCB_BOT)
        s.cyl(x, y, SCREW_D / 2, FLOOR, Z_PCB_BOT + 1, sub=True)
    s.box(-TAB_L, OY / 2 - TAB_W / 2, 0, 0.01, OY / 2 + TAB_W / 2, TAB_T)          # Befestigungslaschen
    s.box(OX - 0.01, OY / 2 - TAB_W / 2, 0, OX + TAB_L, OY / 2 + TAB_W / 2, TAB_T)
    for (x, y) in MOUNTS:
        s.cyl(x, y, MOUNT_D / 2, -1, TAB_T + 1, sub=True)
    for (x, y) in DRAINS:
        s.cyl(x, y, DRAIN_D / 2, -1, FLOOR + 1, sub=True)
    for wall, (xa, xb) in (("links", (-1, WALL + 1)), ("rechts", (OX - WALL - 1, OX + 1))):
        low, high, wins = vent_layout(wall)
        for y in low:
            s.box(xa, y - VENT_W / 2, LOW_Z[0], xb, y + VENT_W / 2, LOW_Z[1], sub=True)
        for y in high:
            s.box(xa, y - VENT_W / 2, HIGH_Z[0], xb, y + VENT_W / 2, HIGH_Z[1], sub=True)
        for a, b in wins:                                        # Rastfenster für die Haken
            s.box(xa, a, OZ - WIN_TOP - WIN_H, xb, b, OZ - WIN_TOP, sub=True)
    for wall, a, b in NOTCHES:
        if wall == "hinten":
            s.box(a, OY - WALL - 1, NOTCH_Z, b, OY + 1, OZ + 1, sub=True)
        else:
            s.box(a, -1, NOTCH_Z, b, WALL + 1, OZ + 1, sub=True)
    s.box(OX - WALL - 1, USB_NOTCH[0], USB_NOTCH[2], OX + 1, USB_NOTCH[1], OZ + 1, sub=True)
    for c in cuts:                                               # nur für Schnittbilder
        s.box(*c, sub=True)
    return s.mesh()


# --- Pixelschrift 3 x 5 (aus Variante D) --------------------------------------------------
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


def engrave(s, text, xc, yc, ztop, px=TXT_PX, depth=TXT_DEPTH):
    """Vertiefte Schrift in der Fläche z = ztop, von vorne lesbar (x nach rechts, Zeichenoberkante nach hinten)."""
    w, h = (4 * len(text) - 1) * px, 5 * px
    x0, y0, g = xc - w / 2, yc - h / 2, TXT_GROW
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
                s.box(x0 + u0 - g, y0 + v0 - g, ztop - depth, x0 + u1 + g, y0 + v1 + g, ztop + 1, sub=True)
                col = c1


def labels():
    """(Text, x, y) auf der Deckeloberseite über den Kabelaussparungen."""
    yb = OY - WALL - 4.5                                          # hinten, über J1-J5
    yf = WALL + 4.5                                               # vorne, über J6-J9
    out = [("12V", OFS_X + 13.75, yb)]
    out += [(f"P{i + 1}", OFS_X + x0 + 2.75, yb) for i, x0 in enumerate((26, 44, 62, 80))]
    out += [(f"S{i + 1}", OFS_X + x0 + 4.75, yf) for i, x0 in enumerate((11, 28.5, 46, 63.5))]
    out.append(("USB", OX - WALL - 3.0, USB_Y))
    return out


# --- Deckel (eingebaute Lage, Deckelunterseite bei z = 0) ------------------------------------
def barb_profile():
    """Liste (z0, z1, Vorsprung) der Nase, z relativ zur Deckelunterseite (negativ = nach unten)."""
    zl = -WIN_TOP - HK_PLAY                       # Oberkante Nase (Rastfläche 45 Grad)
    lead = HK_E * np.tan(np.radians(90 - HK_LEAD))
    z_tip = zl - HK_E - HK_FLAT - lead
    prof, z = [], zl
    while z - DZ > z_tip - 1e-9:
        zm = z - DZ / 2
        if zm > zl - HK_E:
            p = zl - zm                           # 45 Grad
        elif zm > zl - HK_E - HK_FLAT:
            p = HK_E
        else:
            p = HK_E * (zm - z_tip) / lead        # Einführschräge
        prof.append((z - DZ, z, max(p, 0.05)))
        z -= DZ
    return prof, z_tip


def deckel(cuts=()):
    s = Solid()
    x0, y0, x1, y1 = -OVH, -OVH, OX + OVH, OY + OVH
    s.box(x0, y0, 0, x1, y1, LID_T)                                       # Platte
    s.box(x0, y0, -SKIRT_H, x1, y1, 0)                                    # Tropfkante
    s.box(x0 + SKIRT_T, y0 + SKIRT_T, -SKIRT_H - 1, x1 - SKIRT_T, y1 - SKIRT_T, 0, sub=True)
    # Halterahmen Display (+ Klarsichtscheibe)
    fw, fh = EPD_W + 2 * EPD_CLEAR, EPD_H + 2 * EPD_CLEAR
    rh = EPD_RIB_H + COVER_T
    s.box(ECX - fw / 2 - EPD_RIB_W, ECY - fh / 2 - EPD_RIB_W, -rh, ECX + fw / 2 + EPD_RIB_W, ECY + fh / 2 + EPD_RIB_W, 0)
    s.box(ECX - fw / 2, ECY - fh / 2, -rh - 1, ECX + fw / 2, ECY + fh / 2, 0, sub=True)
    wx, wy = ECX + WIN_DX, ECY + WIN_DY
    s.box(wx - WIN_W_ / 2, wy - WIN_H_ / 2, -1, wx + WIN_W_ / 2, wy + WIN_H_ / 2, LID_T + 1, sub=True)
    # Zentrierlaschen
    for wall, a, b in LUGS:
        if wall == "vorne":
            s.box(a, WALL + LUG_CLR, -LUG_H, b, WALL + LUG_CLR + LUG_T, 0)
        else:
            s.box(a, OY - WALL - LUG_CLR - LUG_T, -LUG_H, b, OY - WALL - LUG_CLR, 0)
    # Schnapphaken
    prof, z_tip = barb_profile()
    n_f = int(round(HK_FILLET / DZ))
    fillet = [(-(k + 1) * DZ, -k * DZ, HK_FILLET - k * DZ) for k in range(n_f)]   # 45 Grad, breit an der Wurzel
    for wall, yc in HOOKS:
        ya, yb = yc - HK_W / 2, yc + HK_W / 2
        if wall == "links":
            xo = WALL + HK_CLR
            s.box(xo, ya, z_tip, xo + HK_T, yb, 0)
            for za, zb, p in prof:
                s.box(xo - p, ya, za, xo, yb, zb)
            for za, zb, f in fillet:
                s.box(xo + HK_T, ya, za, xo + HK_T + f, yb, zb)
        else:
            xo = OX - WALL - HK_CLR
            s.box(xo - HK_T, ya, z_tip, xo, yb, 0)
            for za, zb, p in prof:
                s.box(xo, ya, za, xo + p, yb, zb)
            for za, zb, f in fillet:
                s.box(xo - HK_T - f, ya, za, xo - HK_T, yb, zb)
    for text, xc, yc in labels():                                 # Beschriftung oben, vertieft
        engrave(s, text, xc, yc, LID_T)
    for c in cuts:                                               # nur für Schnittbilder (z relativ)
        s.box(*c, sub=True)
    return s.mesh()


def deckel_eingebaut(q):
    r = q.copy(); r[:, :, 2] += OZ; return r


def deckel_drucklage(q):
    """180 Grad um die x-Achse: Außenseite aufs Bett, Haken zeigen nach oben."""
    r = q.copy()
    r[:, :, 1] = (OY - q[:, :, 1])                # y0 + y1 = -OVH + OY + OVH = OY
    r[:, :, 2] = LID_T - q[:, :, 2]
    return r


def box_quads(x0, y0, z0, x1, y1, z1):
    s = Solid(); s.box(x0, y0, z0, x1, y1, z1); return s.mesh()


# --- Bauteile (Platzhalter) für Vorschau und Freiraum-Prüfung -------------------------------
def bauteile():
    zt = Z_PCB_TOP
    parts = []
    for a in [8.5] + [x0 - 2.5 for x0 in (26, 44, 62, 80)]:          # J1-J5
        b = a + 10.5
        (xa, ya), (xb, yb) = pcb(a, 11.0), pcb(b, 3.2)
        parts.append(("Klemme hinten", (xa, ya, zt, xb, yb, zt + 10), (40, 140, 90)))
    for x0 in (11, 28.5, 46, 63.5):                                   # J6-J9
        (xa, ya), (xb, yb) = pcb(x0 - 3, 76.8), pcb(x0 + 12.5, 69.0)
        parts.append(("Klemme vorne", (xa, ya, zt, xb, yb, zt + 10), (40, 140, 90)))
    zd = zt + 8.5                                                     # ESP32 auf Buchsenleisten
    (xa, ya), (xb, yb) = pcb(72.78 - 25.75, 42.7 + 14.15), pcb(72.78 + 25.75, 42.7 - 14.15)
    parts.append(("ESP32 Board", (xa, ya, zd, xb, yb, zd + 1.6), (30, 30, 35)))
    (xa, ya), (xb, yb) = pcb(72.78 - 24.75, 42.7 + 9), pcb(72.78 - 6.75, 42.7 - 9)
    parts.append(("ESP32 Modul", (xa, ya, zd + 1.6, xb, yb, zt + 13.5), (190, 190, 195)))
    (xa, ya), (xb, yb) = pcb(92.5, 42.7 + 4), pcb(99.5, 42.7 - 4)
    parts.append(("USB-Buchse", (xa, ya, zt + 10, xb, yb, zt + 13), (160, 160, 165)))
    (xa, ya), (xb, yb) = pcb(76.5 - 1.3, 66 + 1.3), pcb(96.8 + 1.3, 66 - 1.3)
    parts.append(("Dupont J10", (xa, ya, zt, xb, yb, zt + 17), (60, 60, 60)))
    return parts


def display_box():
    """Display-Modul samt Stecker im eingebauten Deckel (Annahme: Stecker überall möglich)."""
    zf = OZ - COVER_T
    return (ECX - EPD_W / 2, ECY - EPD_H / 2, zf - EPD_T - EPD_CONN, ECX + EPD_W / 2, ECY + EPD_H / 2, zf)


def box_gap(a, b):
    """Kleinster Abstand zweier achsparalleler Quader (0 bei Überschneidung)."""
    d = [max(a[i] - b[i + 3], b[i] - a[i + 3], 0) for i in range(3)]
    return float(np.sqrt(sum(v * v for v in d)))


def pruefung(glb_tris=None):
    print("--- Freiräume (mm) ---")
    comps = bauteile()
    res = {}
    disp = display_box()
    esp_top = max(c[1][5] for c in comps if c[0].startswith("ESP32"))
    res["ESP32-Oberkante bis Display-Stecker (Annahme)"] = disp[2] - esp_top
    res["Dupont J10 bis Deckelunterseite"] = OZ - max(c[1][5] for c in comps if c[0] == "Dupont J10")
    res["Klemmen bis Deckelunterseite"] = OZ - (Z_PCB_TOP + 10)
    # Haken, ganz nach innen gebogen (Nase steckt gerade an der Wand vorbei)
    _, z_tip = barb_profile()
    flex = HK_E - HK_CLR
    env = []
    for wall, yc in HOOKS:
        if wall == "links":
            xa, xb = WALL + HK_CLR - HK_E + flex, WALL + HK_CLR + HK_T + flex
        else:
            xa, xb = OX - WALL - HK_CLR - HK_T - flex, OX - WALL - HK_CLR + HK_E - flex
        env.append((xa, yc - HK_W / 2, OZ + z_tip, xb, yc + HK_W / 2, OZ))
    res["Haken (gebogen) bis Bauteil"] = min(box_gap(e, c[1]) for e in env for c in comps)
    res["Haken (gebogen) bis Platinenkante"] = min(box_gap(e, (OFS_X, OFS_Y, Z_PCB_BOT, OFS_X + PCB_W, OFS_Y + PCB_H, Z_PCB_TOP)) for e in env)
    res["Haken bis Display-Rahmen"] = min(box_gap(e, (ECX - EPD_W / 2 - EPD_CLEAR - EPD_RIB_W, 0, 0, ECX + EPD_W / 2 + EPD_CLEAR + EPD_RIB_W, OY, OZ)) for e in env)
    # USB-Stecker: Umspritzung ca. 11 x 8 mm um die Buchsenmitte
    res["USB-Stecker (11x8) bis Aussparung seitlich"] = min(USB_Y - 5.5 - USB_NOTCH[0], USB_NOTCH[1] - USB_Y - 5.5)
    res["USB-Stecker bis Aussparung unten"] = (USB_Z - 4.0) - USB_NOTCH[2]
    res["USB-Stecker bis Tropfkante unten"] = (OZ - SKIRT_H) - (USB_Z + 4.0)
    res["ESP32-Ende bis rechte Wand innen"] = (OX - WALL) - pcb(98.53, 0)[0]
    res["Platine bis Wand (links/rechts, vorne/hinten)"] = (GAP_X, GAP_Y)
    if glb_tris is not None:                                          # echte Bauteile aus KiCad
        v = glb_tris.reshape(-1, 3)
        inside = (v[:, 0] > disp[0]) & (v[:, 0] < disp[3]) & (v[:, 1] > disp[1]) & (v[:, 1] < disp[4])
        res["höchstes KiCad-Bauteil unter dem Display bis Display-Stecker"] = disp[2] - v[inside, 2].max()
        for e in env:
            d = np.sqrt(np.maximum(np.maximum(e[0] - v[:, 0], v[:, 0] - e[3]), 0) ** 2
                        + np.maximum(np.maximum(e[1] - v[:, 1], v[:, 1] - e[4]), 0) ** 2
                        + np.maximum(np.maximum(e[2] - v[:, 2], v[:, 2] - e[5]), 0) ** 2).min()
            res["Haken (gebogen) bis KiCad-Modell"] = min(d, res.get("Haken (gebogen) bis KiCad-Modell", 99))
    for k, val in res.items():
        print(f"  {k}: {val if isinstance(val, tuple) else round(val, 2)}")
    return res


def lueftung():
    a_low = a_high = 0.0
    for wall in ("links", "rechts"):
        low, high, wins = vent_layout(wall)
        a_low += len(low) * VENT_W * (LOW_Z[1] - LOW_Z[0])
        a_high += len(high) * VENT_W * (HIGH_Z[1] - HIGH_Z[0])
    print(f"Lüftung: unten {a_low / 100:.1f} cm², oben {a_high / 100:.1f} cm² (plus Kabel- und USB-Aussparungen)")


# --- Vorschau -------------------------------------------------------------------------------
def label(img, text):
    d = ImageDraw.Draw(img); d.text((14, 10), text, fill=(0, 0, 0))
    return img


def panel(parts, size, az, el, text):
    path = os.path.join(tempfile.gettempdir(), "c_belueftet_panel.png")
    G.render(parts, path, size=size, az=az, el=el)
    return label(Image.open(path).copy(), text)


def vorschau(u, d):
    W, H = 1000, 640
    lid_print = deckel_drucklage(d)
    lid_in = deckel_eingebaut(d)
    cy, xm = HOOKS[0][1], 16.0          # 1 mm dicke Scheibe durch den vorderen linken Haken, linker Rand
    cut = lambda z0, z1: [(-10, -10, z0, OX + 10, cy - 0.5, z1), (-10, cy + 0.5, z0, OX + 10, OY + 10, z1),
                          (xm, -10, z0, OX + 10, OY + 10, z1)]
    u_cut = unterteil(cuts=cut(-10, 60))
    d_cut = deckel_eingebaut(deckel(cuts=cut(-40, 40)))
    grey, blue = (225, 225, 220), (200, 212, 235)
    pans = [
        panel([(u, grey)], (W, H), -35, 35, "Unterteil (Drucklage, Boden aufs Bett)"),
        panel([(lid_print, blue)], (W, H), -35, 50, "Deckel in Drucklage (Aussenseite aufs Bett, Haken oben)"),
        panel([(u, grey), (lid_in, blue)], (W, H), -35, 25, "Zusammengebaut (Deckel steht 5 mm ueber, Tropfkante)"),
        panel([(u_cut, grey), (d_cut, blue)], (W, H), 0, 0, f"Schnitt bei y = {cy:.0f} mm: linke Wand, Haken eingerastet, Tropfkante"),
    ]
    out = Image.new("RGB", (2 * W, 2 * H), "white")
    for i, p in enumerate(pans):
        out.paste(p, ((i % 2) * W, (i // 2) * H))
    out.save(os.path.join(HERE, "vorschau.png"))


def platine_glb():
    """KiCad-Platine als Dreiecke (Gehäusekoordinaten) mit Farben, oder None ohne kicad-cli."""
    if not os.path.exists(VP.CLI):
        print("kicad-cli nicht gefunden, Vorschau ohne Platinenmodell")
        return None, None
    tmp = os.path.join(tempfile.mkdtemp(prefix="bew_glb_"), "platine.glb")
    subprocess.run([VP.CLI, "pcb", "export", "glb", "--force", "--subst-models", "--include-pads",
                    "--include-silkscreen", "--include-soldermask", "--drill-origin", "-o", tmp, VP.PCB_FILE],
                   check=True, capture_output=True)
    T, C = VP.load_glb(tmp)
    T = T * 1000.0
    T = np.stack([OFS_X + T[:, :, 0], OFS_Y - T[:, :, 2], Z_PCB_TOP + T[:, :, 1]], axis=2)
    return T, C


def vorschau_platine(u, T, C):
    parts = [(u, (225, 225, 220))]
    for name, b, col in bauteile():
        parts.append((box_quads(*b), col))
    if T is not None:
        quads = np.concatenate([T, T[:, 2:3]], axis=1)
        groups = {}
        for i, c in enumerate(map(tuple, np.round(C).astype(int))):
            groups.setdefault(c, []).append(i)
        parts += [(quads[np.array(ix)], c) for c, ix in groups.items()]
    imgs = []
    for az, txt in ((-35, "von vorne rechts (Sensoren, USB)"), (145, "von hinten links (12 V, Pumpen)")):
        imgs.append(panel(parts, (1200, 820), az, 38, "Unterteil mit Platine, ohne Deckel, " + txt))
    out = Image.new("RGB", (2400, 820), "white")
    out.paste(imgs[0], (0, 0)); out.paste(imgs[1], (1200, 0))
    out.save(os.path.join(HERE, "vorschau_mit_platine.png"))


if __name__ == "__main__":
    u = unterteil()
    d = deckel()
    lid_print = deckel_drucklage(d)
    nu = G.write_stl(os.path.join(HERE, "unterteil.stl"), u, "Bewaesserung Variante C Unterteil")
    nd = G.write_stl(os.path.join(HERE, "deckel.stl"), lid_print, "Bewaesserung Variante C Deckel")
    for name, q in (("unterteil.stl", u), ("deckel.stl", lid_print)):
        print(f"{name}: offene Kanten = {G.check_closed(q)}, z = {q[:, :, 2].min():.2f} ... {q[:, :, 2].max():.2f}")
    print(f"Außenmaß Unterteil: {OX:.1f} x {OY:.1f} x {OZ:.1f} mm")
    print(f"Außenmaß mit Deckel: {OX + 2 * OVH:.1f} x {OY + 2 * OVH:.1f} x {OZ + LID_T:.1f} mm")
    _, z_tip = barb_profile()
    L = WIN_TOP + HK_PLAY + HK_E + HK_FLAT / 2                    # Wurzel bis Mitte der breitesten Stelle der Nase
    print(f"Haken: Länge {-z_tip:.2f} mm, Hebel bis Nase {L:.2f} mm, Biegung {HK_E - HK_CLR:.2f} mm, "
          f"Dehnung ca. {150 * HK_T * (HK_E - HK_CLR) / L**2:.2f} %")
    lueftung()
    T, C = platine_glb()
    pruefung(T)
    vorschau(u, d)
    vorschau_platine(u, T, C)
    print(f"unterteil.stl: {nu} Dreiecke, deckel.stl: {nd} Dreiecke")
