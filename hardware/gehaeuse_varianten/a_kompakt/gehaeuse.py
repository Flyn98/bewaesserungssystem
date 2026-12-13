"""
Gehäuse-Variante A "kompakt + Schiebedeckel" für die Trägerplatine (100 x 80 mm), zum 3D-Drucken.

Idee: so klein wie möglich. Der Deckel ist eine flache Platte, die von hinten (Pumpen-Seite) in zwei
Nuten der Seitenwände eingeschoben wird, ohne Werkzeug. Das Display hängt in einem Rahmen unter dem
Deckel und fährt beim Einschieben nur über die niedrigen Pumpenklemmen. Die hintere Wand ist deshalb
niedrig; eine Schürze am Deckel schließt den Spalt darüber und dient als Griff. Vorne hält eine kleine
Rastnase (federnde Zunge im Deckel) den Deckel fest. Kabel liegen locker in offenen Aussparungen.

Erzeugt in diesem Ordner: unterteil.stl, deckel.stl (Drucklage), vorschau.png, vorschau_mit_platine.png
Läuft mit dem Python von KiCad (numpy + PIL), nutzt Solid/write_stl/render/check_closed aus
hardware/gehaeuse/gehaeuse.py:

    & "$env:LOCALAPPDATA\\Programs\\KiCad\\10.0\\bin\\python.exe" -X utf8 hardware\\gehaeuse_varianten\\a_kompakt\\gehaeuse.py

Koordinaten: x nach rechts, y nach hinten (Pumpen-Seite), z nach oben, in mm, Ursprung = Ecke vorne
links unten am Unterteil. KiCad-Punkt (px, py) liegt bei x = X0 + px, y = Y0 + (80 - py).
Option --schnell: ohne Platinen-Vorschau (kein kicad-cli).
"""
import importlib.util
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(os.path.dirname(os.path.dirname(HERE)), "gehaeuse")
sys.path.insert(0, REF)
# Referenzgehäuse (hardware/gehaeuse/gehaeuse.py): Solid, write_stl, render, check_closed.
# Unter eigenem Namen laden, weil diese Datei ebenfalls gehaeuse.py heißt.
_spec = importlib.util.spec_from_file_location("gehaeuse_ref", os.path.join(REF, "gehaeuse.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

# --- Maße (hier anpassen) -----------------------------------------------------------------
PCB_W, PCB_H, PCB_T = G.PCB_W, G.PCB_H, G.PCB_T   # 100 x 80 x 1,6
GAP = 0.5            # Luft Platine <-> Wand (Platinenkontur ±0,2 mm)
T_SIDE = 3.0         # Seitenwände links/rechts (enthalten die Deckelnut: 1,4 Nut + 1,6 Wand)
WALL = 2.0           # Wände vorne/hinten
FLOOR = 2.0          # Boden
STANDOFF_H = 4.0     # Platine liegt 4 mm über dem Boden (Lötstellen unten ca. 2 mm)
STANDOFF_D = 6.0
SCREW_D = 2.5        # Bohrung für Blechschraube 2,9 mm / Kunststoffschraube M3
MOUNT_D = 4.5        # 2 Löcher im Boden zur Wandbefestigung (liegen unter der Platine, ohne Lötstellen)
MOUNTS_PX = [(25.0, 43.0), (75.0, 43.0)]
DRAIN_D = 3.0        # 4 Ablauflöcher für Kondenswasser im Boden
DRAINS_PX = [(10.0, 12.0), (90.0, 12.0), (10.0, 68.0), (90.0, 68.0)]

HEAD = 23.6          # Platinenoberseite -> Deckelunterseite (ESP32 13,5 + 1,0 Luft + Display 9,0; J10-Dupont 17 + Biegung)
LID_T = 2.0          # Deckelplatte (ist zugleich die Feder in der Nut)
GROOVE_D = 1.4       # Nuttiefe in der Seitenwand
CLR_XY = 0.3         # Spiel Deckel <-> Nut/Wand seitlich und vorne
CLR_Z = 0.2          # Spiel über der Deckelplatte in der Nut (am tiefen Ende)
LIP_EDGE = 0.6       # Wand über der 45°-Nutdecke an der Innenkante
STAIR = 0.2          # Stufe der 45°-Treppen (= Schichthöhe), druckbar ohne Stützen

BACK_LOW = 13.6      # Oberkante Rückwand über Platinenoberseite (Display fährt 1 mm darüber hinweg)
SKIRT_CLR = 0.4      # Spalt Schürze <-> Rückwand
NOTCH_LOW = 1.0      # Unterkante der Kabelaussparungen über Platinenoberseite
PUMP_NOTCH_W = 11.0  # Kabel 6-8 mm
SENS_NOTCH_W = 12.0  # Kabel 5-6 mm

USB_W, USB_Z0, USB_Z1 = 15.0, 4.5, 16.5   # Fenster für USB-Stecker (Breite, z über Platine)

EPD_W, EPD_H = 89.5, 38.0     # Waveshare 2,9" Modul
EPD_STACK = 9.0               # Modul inkl. Stecker auf der Rückseite (ca. 1 + 1,6 + 6 mm, aufgerundet)
EPD_CLR = 0.4                 # Spiel im Rahmen
RIB_W, RIB_H = 1.6, 3.0       # Rahmenstege unter dem Deckel
WIN_W, WIN_H = 80.0, 33.0     # Sichtfenster (Anzeigefläche 66,9 x 29,1 mm, Lage auf dem Modul unbekannt)
WIN_DX, WIN_DY = 0.0, 0.0     # Verschiebung des Fensters gegen die Modulmitte (+x rechts, +y hinten)

SNAP_W, SNAP_L, SLOT_W = 6.0, 22.0, 0.8   # federnde Zunge im Deckel (Rastung vorne)
SNAP_H = 0.6                              # Höhe der Rastnase (3 Schichten)
SNAP_PX = 42.25                           # Lage: Steg zwischen Sensor-Aussparungen J7 und J8

# --- abgeleitete Größen -----------------------------------------------------------------------
X0 = T_SIDE + GAP
Y0 = WALL + GAP
OX = PCB_W + 2 * X0                       # 107
OY = PCB_H + 2 * Y0                       # 85
Z_PCB_BOT = FLOOR + STANDOFF_H            # 6,0
Z_PCB_TOP = Z_PCB_BOT + PCB_T             # 7,6
ZL = round(Z_PCB_TOP + HEAD, 2)           # Deckelunterseite = Nutboden = Oberkante Vorderwand
ZC = ZL + LID_T + CLR_Z                   # Nutdecke am tiefen Ende
OZ = round(ZC + GROOVE_D + LIP_EDGE, 2)   # Gesamthöhe
Z_BACK = round(Z_PCB_TOP + BACK_LOW, 2)
XI_L, XI_R = T_SIDE, OX - T_SIDE          # Innenflächen der Seitenwände
YI_F, YI_B = WALL, OY - WALL              # Innenflächen vorne/hinten


def pcb(px, py):
    """KiCad-Platinenkoordinate -> Gehäusekoordinate (x, y)."""
    return X0 + px, Y0 + (PCB_H - py)


def pcb_box(px0, py0, px1, py1, h0, h1):
    """Quader in Platinenkoordinaten, Höhen über Platinenoberseite -> (x0,y0,z0,x1,y1,z1)."""
    xa, ya = pcb(px0, py1); xb, yb = pcb(px1, py0)
    return (xa, ya, Z_PCB_TOP + h0, xb, yb, Z_PCB_TOP + h1)


HOLES = [pcb(x, y) for (x, y) in [(3.5, 3.5), (96.5, 3.5), (3.5, 76.5), (96.5, 76.5)]]

# Bauteile auf der Platine (vereinfacht, Höhe über Platinenoberseite) – für Prüfung und Vorschau
PUMP_X = [(8.5, 19.0)] + [(x0 - 2.5, x0 + 8.0) for x0 in (26, 44, 62, 80)]       # J1..J5
SENS_X0 = [11.0, 28.5, 46.0, 63.5]                                                # J6..J9
PARTS = {}
for i, (a, b) in enumerate(PUMP_X):
    PARTS[f"J{i + 1}"] = pcb_box(a, 3.2, b, 11.0, 0, 10)
for i, x0 in enumerate(SENS_X0):
    PARTS[f"J{i + 6}"] = pcb_box(x0 - 3, 69.0, x0 + 12.5, 76.8, 0, 10)
PARTS["ESP32-Board"] = pcb_box(72.8 - 25.75, 42.7 - 14.15, 72.8 + 25.75, 42.7 + 14.15, 8.5, 10.1)
PARTS["ESP32-Stifte"] = pcb_box(72.8 - 25.75, 42.7 - 14.15, 72.8 + 25.75, 42.7 + 14.15, 10.1, 12.1)
PARTS["ESP32-Modul"] = pcb_box(48.0, 33.7, 66.0, 51.7, 10.1, 13.5)
PARTS["USB-Buchse"] = pcb_box(94.5, 38.7, 99.5, 46.7, 10.1, 13.1)
PARTS["Buchsenleisten"] = pcb_box(55 - 1.27, 30 - 1.27, 90.56 + 1.27, 55.4 + 1.27, 0, 8.5)
PARTS["J10+Dupont"] = pcb_box(76.46 - 1.27, 66 - 1.3, 96.78 + 1.27, 66 + 1.3, 0, 17.0)


# --- Display im Deckel (eingebaute Lage) ------------------------------------------------------
EPD_CX = OX / 2
EPD_Y1 = YI_B - EPD_CLR                   # Modul liegt hinten an der Schürze an
EPD_Y0 = EPD_Y1 - EPD_H
EPD_CY = (EPD_Y0 + EPD_Y1) / 2
EPD_BOX = (EPD_CX - EPD_W / 2, EPD_Y0, ZL - EPD_STACK, EPD_CX + EPD_W / 2, EPD_Y1, ZL)


def stair_x(s, x_deep, x_in, z0, y0, y1, side):
    """Nut mit 45°-Decke (Treppe): Hohlraum wird nach oben zur Innenkante hin schmaler."""
    n = int(round(GROOVE_D / STAIR))
    for k in range(n):
        za, zb = z0 + k * STAIR, z0 + (k + 1) * STAIR
        xa = x_deep + (k + 1) * STAIR
        if side == "L":
            s.box(xa, y0, za, x_in + 1, y1, zb, sub=True)
        else:
            s.box(x_in - 1, y0, za, OX - xa, y1, zb, sub=True)


# --- Unterteil ------------------------------------------------------------------------------
def unterteil(cut_x=None):
    s = G.Solid()
    s.box(0, 0, 0, OX, OY, OZ)
    s.box(XI_L, YI_F, FLOOR, XI_R, YI_B, OZ + 1, sub=True)            # Innenraum
    # Deckelnuten links/rechts, vorne geschlossen (Anschlag), hinten offen
    xd = XI_L - GROOVE_D
    s.box(xd, YI_F, ZL, XI_L + 1, OY + 1, ZC, sub=True)
    s.box(XI_R - 1, YI_F, ZL, OX - xd, OY + 1, ZC, sub=True)
    stair_x(s, xd, XI_L, ZC, YI_F, OY + 1, "L")
    stair_x(s, xd, XI_R, ZC, YI_F, OY + 1, "R")
    # Vorderwand nur bis Nutboden (Deckel liegt darauf), Rückwand niedrig (Einschub)
    s.box(XI_L, -1, ZL, XI_R, YI_F + 0.01, OZ + 1, sub=True)
    s.box(XI_L, YI_B - 0.01, Z_BACK, XI_R, OY + 1, OZ + 1, sub=True)
    # Abstandshalter
    for (x, y) in HOLES:
        s.cyl(x, y, STANDOFF_D / 2, FLOOR - 0.01, Z_PCB_BOT)
        s.cyl(x, y, SCREW_D / 2, FLOOR - 1.0, Z_PCB_BOT + 1, sub=True)
    # Wandbefestigung
    for (px, py) in MOUNTS_PX:
        x, y = pcb(px, py)
        s.cyl(x, y, MOUNT_D / 2, -1, FLOOR + 1, sub=True)
    for (px, py) in DRAINS_PX:                                         # Kondenswasser
        x, y = pcb(px, py)
        s.cyl(x, y, DRAIN_D / 2, -1, FLOOR + 1, sub=True)
    zn = Z_PCB_TOP + NOTCH_LOW
    # hinten: J1..J5 (oben offen, die Schürze des Deckels schließt darüber)
    for (a, b) in PUMP_X:
        c = X0 + (a + b) / 2
        s.box(c - PUMP_NOTCH_W / 2, YI_B - 1, zn, c + PUMP_NOTCH_W / 2, OY + 1, OZ + 1, sub=True)
    # vorne: J6..J9 (oben offen, der Deckel schließt darüber)
    for x0 in SENS_X0:
        c = X0 + x0 + 5.0
        s.box(c - SENS_NOTCH_W / 2, -1, zn, c + SENS_NOTCH_W / 2, YI_F + 1, OZ + 1, sub=True)
    # Rastmulde oben in der Vorderwand (Steg zwischen J7 und J8)
    sx = X0 + SNAP_PX
    # vorne offen (Zungenspitze von außen erreichbar), innen bleibt ein 0,8 mm Steg als Anschlag
    s.box(sx - 2.0, -1, ZL - SNAP_H - 0.2, sx + 2.0, YI_F - 0.8, ZL + 1, sub=True)
    # rechts: Fenster für USB-Stecker, oben 45°-Dach statt Brücke
    yc = pcb(0, 42.7)[1]
    z0, z1 = Z_PCB_TOP + USB_Z0, Z_PCB_TOP + USB_Z1
    s.box(XI_R - 1, yc - USB_W / 2, z0, OX + 1, yc + USB_W / 2, z1, sub=True)
    w, z = USB_W, z1
    while w > 4.0:
        w -= 2 * 0.5
        s.box(XI_R - 1, yc - w / 2, z, OX + 1, yc + w / 2, z + 0.5, sub=True)
        z += 0.5
    if cut_x is not None:
        s.box(-1, -1, -1, cut_x, OY + 1, OZ + 1, sub=True)          # nur 1 mm dicke Scheibe (Schnittbild)
        s.box(cut_x + 1, -1, -1, OX + 1, OY + 1, OZ + 1, sub=True)
    return s.mesh()


# --- Deckel (eingebaute Lage, Platte bei z = ZL ... ZL + LID_T) --------------------------------
def deckel(cut_x=None):
    s = G.Solid()
    z0, z1 = ZL, ZL + LID_T
    xb0, xb1 = XI_L + CLR_XY, XI_R - CLR_XY                        # Plattenkörper zwischen den Wänden
    s.box(xb0, CLR_XY - 0.1, z0, xb1, OY, z1)                      # vorne bündig (0,2 mm zurück)
    xt0, xt1 = XI_L - GROOVE_D + CLR_XY, XI_R + GROOVE_D - CLR_XY  # Federn in den Nuten
    s.box(xt0, YI_F + CLR_XY, z0, xb0 + 0.01, OY, z1)
    s.box(xb1 - 0.01, YI_F + CLR_XY, z0, xt1, OY, z1)
    # Schürze hinten (schließt über der niedrigen Rückwand, Griff zum Herausziehen)
    s.box(xb0, YI_B, Z_BACK + SKIRT_CLR, xb1, OY, z0 + 0.01)
    # Rahmen für das Display (vorne, links, rechts; hinten liegt es an der Schürze an)
    fx0, fx1 = EPD_BOX[0] - EPD_CLR, EPD_BOX[3] + EPD_CLR
    fy0 = EPD_Y0 - EPD_CLR
    s.box(fx0 - RIB_W, fy0 - RIB_W, z0 - RIB_H, fx1 + RIB_W, YI_B + 0.01, z0 + 0.01)
    s.box(fx0, fy0, z0 - RIB_H - 1, fx1, YI_B, z0 + 0.01, sub=True)
    # Sichtfenster
    wx, wy = EPD_CX + WIN_DX, EPD_CY + WIN_DY
    s.box(wx - WIN_W / 2, wy - WIN_H / 2, z0 - 1, wx + WIN_W / 2, wy + WIN_H / 2, z1 + 1, sub=True)
    # federnde Zunge vorne mit Rastnase (2 Schlitze ab Vorderkante)
    sx = X0 + SNAP_PX
    for a in (sx - SNAP_W / 2 - SLOT_W, sx + SNAP_W / 2):
        s.box(a, -1, z0 - 1, a + SLOT_W, SNAP_L, z1 + 1, sub=True)
    yf = CLR_XY - 0.1
    s.box(sx - 1.5, yf, z0 - SNAP_H / 2, sx + 1.5, yf + 0.9, z0 + 0.01)
    s.box(sx - 1.5, yf + 0.2, z0 - SNAP_H, sx + 1.5, yf + 0.7, z0 - SNAP_H / 2 + 0.01)
    if cut_x is not None:
        s.box(-1, -1, z0 - 20, cut_x, OY + 1, z1 + 1, sub=True)
        s.box(cut_x + 1, -1, z0 - 20, OX + 1, OY + 1, z1 + 1, sub=True)
    return s.mesh()


def drucklage_deckel(q):
    """Deckel umdrehen (Außenseite aufs Druckbett): 180° um die x-Achse."""
    r = q.copy()
    r[:, :, 1] = OY - q[:, :, 1]
    r[:, :, 2] = (ZL + LID_T) - q[:, :, 2]
    return r


def box_q(b, cut_x=None):
    x0, y0, z0, x1, y1, z1 = b
    if cut_x is not None:
        x0 = max(x0, cut_x)
        if x1 <= x0:
            return None
    s = G.Solid(); s.box(x0, y0, z0, x1, y1, z1); return s.mesh()


# --- Prüfungen --------------------------------------------------------------------------------
def overlap_xy(a, b):
    return min(a[3], b[3]) > max(a[0], b[0]) and min(a[4], b[4]) > max(a[1], b[1])


def pruefen():
    out = []
    # 1. Display (im Deckel) über Bauteilen in Endlage
    under = [(n, b) for n, b in PARTS.items() if overlap_xy(b, EPD_BOX)]
    for n, b in under:
        out.append(f"Display-Unterkante über {n}: {EPD_BOX[2] - b[5]:.1f} mm")
    # 2. Einschubweg: Display und Rahmen fahren von hinten bis in die Endlage
    sweep = (EPD_BOX[0] - EPD_CLR - RIB_W, EPD_Y0 - EPD_CLR - RIB_W, ZL - RIB_H, EPD_BOX[3] + EPD_CLR + RIB_W, OY + 99, ZL)
    m = min([EPD_BOX[2] - b[5] for n, b in PARTS.items() if overlap_xy(b, sweep)] + [EPD_BOX[2] - Z_BACK])
    out.append(f"Einschieben: Display/Rahmen über Bauteilen und Rückwand min. {m:.1f} mm")
    # 3. Deckelunterseite über allem anderen
    for n in ("J10+Dupont", "ESP32-Modul", "J6"):
        out.append(f"Deckelunterseite über {n}: {ZL - PARTS[n][5]:.1f} mm")
    # 4. seitlich
    out.append(f"Platine <-> Wand: {GAP:.1f} mm rundum; Feder in der Nut: {GROOVE_D - CLR_XY:.1f} mm "
               f"(min. {GROOVE_D - 2 * CLR_XY:.1f} mm, wenn der Deckel ganz zur Seite rutscht)")
    usb = PARTS["USB-Buchse"]
    yc = pcb(0, 42.7)[1]
    out.append(f"USB-Fenster: {USB_W:.0f} x {USB_Z1 - USB_Z0:.0f} mm, Buchse mittig "
               f"(z {usb[2] - Z_PCB_TOP:.1f}-{usb[5] - Z_PCB_TOP:.1f} über Platine, Fenster {USB_Z0}-{USB_Z1}), "
               f"Buchse -> Außenwand {OX - usb[3]:.1f} mm")
    # Rahmen/Display vs. Seitenwände beim Schieben
    out.append(f"Rahmen <-> Seitenwand: {EPD_BOX[0] - EPD_CLR - RIB_W - XI_L:.1f} mm")
    return out


# --- Vorschau-Hilfen --------------------------------------------------------------------------
def label(img, text, xy=(20, 15)):
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 24)
    except OSError:
        font = ImageFont.load_default()
    d.text(xy, text, fill=(40, 40, 40), font=font)
    return img


def render_img(parts, size, az, el):
    path = os.path.join(tempfile.gettempdir(), "a_kompakt_tmp.png")
    G.render(parts, path, size=size, az=az, el=el)
    return Image.open(path).copy()


def vorschau(u, d):
    GREY, LID, GREEN, DARK, EPD = (225, 225, 220), (200, 212, 235), (60, 130, 75), (40, 40, 45), (235, 235, 235)
    W, H = 1000, 700
    lid_print = drucklage_deckel(d)
    im1 = label(render_img([(u, GREY)], (W, H), -35, 35), "Unterteil (Druck: Boden aufs Bett)")
    im2 = label(render_img([(lid_print, LID)], (W, H), -35, 50), "Deckel in Drucklage (Außenseite aufs Bett)")
    # zusammengebaut, Deckel 45 mm nach hinten herausgezogen, mit Display und Platine (Ansicht von hinten)
    pull = 45.0
    dd = d.copy(); dd[:, :, 1] += pull
    epd = box_q(EPD_BOX); epd[:, :, 1] += pull
    pcbq = box_q((X0, Y0, Z_PCB_BOT, X0 + PCB_W, Y0 + PCB_H, Z_PCB_TOP))
    parts = [(u, GREY), (dd, LID), (epd, EPD), (pcbq, GREEN)]
    parts += [(box_q(b), DARK if "ESP" in n or "USB" in n else GREEN) for n, b in PARTS.items()]
    im3 = label(render_img(parts, (W, H), 150, 30), "Deckel wird von hinten eingeschoben (hier halb offen)")
    # Schnitt durch das ESP32-Modul (Blick von links), Deckel eingebaut
    cx = pcb(57.0, 0)[0]
    parts = [(unterteil(cx), GREY), (deckel(cx), LID), (box_q(EPD_BOX, cx), EPD),
             (box_q((X0, Y0, Z_PCB_BOT, X0 + PCB_W, Y0 + PCB_H, Z_PCB_TOP), cx), GREEN)]
    for n, b in PARTS.items():
        q = box_q(b, cx)
        if q is not None:
            parts.append((q, DARK if "ESP" in n or "USB" in n else GREEN))
    im4 = label(render_img(parts, (W, H), 90, 0),
                "Schnitt bei px 57 (ESP32-Modul), Blick von links: hinten links, vorne rechts")
    out = Image.new("RGB", (2 * W, 2 * H), "white")
    for k, im in enumerate((im1, im2, im3, im4)):
        out.paste(im, ((k % 2) * W, (k // 2) * H))
    out.save(os.path.join(HERE, "vorschau.png"))


def vorschau_platine(u):
    """Unterteil mit echter Platine (KiCad-GLB) und Platzhaltern, ohne Deckel."""
    import vorschau_platine as VP
    pcb_file = os.path.join(os.path.dirname(REF), "kicad", "bewaesserung.kicad_pcb")
    cli = os.path.join(os.path.dirname(sys.executable), "kicad-cli.exe")
    tmp = os.path.join(tempfile.mkdtemp(prefix="a_kompakt_glb_"), "platine.glb")
    subprocess.run([cli, "pcb", "export", "glb", "--force", "--subst-models", "--include-pads",
                    "--include-silkscreen", "--include-soldermask", "--drill-origin", "-o", tmp, pcb_file],
                   check=True, capture_output=True)
    T, C = VP.load_glb(tmp)
    T = T * 1000.0
    T = np.stack([X0 + T[:, :, 0], Y0 - T[:, :, 2], Z_PCB_TOP + T[:, :, 1]], axis=2)
    quads = np.concatenate([T, T[:, 2:3]], axis=1)
    groups = {}
    for i, c in enumerate(map(tuple, np.round(C).astype(int))):
        groups.setdefault(c, []).append(i)
    pp = [(u, (225, 225, 220))] + [(quads[np.array(ix)], c) for c, ix in groups.items()]
    for n, b in PARTS.items():
        if n in ("Buchsenleisten", "ESP32-Stifte"):
            continue
        col = (30, 30, 35) if n == "ESP32-Board" else (190, 190, 195) if "ESP" in n or "USB" in n else \
            (20, 20, 20) if "J10" in n else (40, 140, 90)
        pp.append((box_q(b), col))
    imgs = []
    for az, txt in ((-35, "von vorne (Sensoren, J10 mit Dupont-Steckern)"), (145, "von hinten (Pumpen, niedrige Rückwand)")):
        imgs.append(label(render_img(pp, (1200, 820), az, 38), txt))
    out = Image.new("RGB", (2400, 820), "white")
    out.paste(imgs[0], (0, 0)); out.paste(imgs[1], (1200, 0))
    out.save(os.path.join(HERE, "vorschau_mit_platine.png"))


if __name__ == "__main__":
    u = unterteil()
    d = deckel()
    nu = G.write_stl(os.path.join(HERE, "unterteil.stl"), u, "Variante A Unterteil")
    nd = G.write_stl(os.path.join(HERE, "deckel.stl"), drucklage_deckel(d), "Variante A Deckel")
    for name, q in (("Unterteil", u), ("Deckel", d)):
        print(f"{name}: offene Kanten = {G.check_closed(q)}")
    print(f"Außenmaß: {OX:.1f} x {OY:.1f} x {OZ:.1f} mm (Deckel liegt innen, Oberseite bei {ZL + LID_T:.1f} mm)")
    print(f"unterteil.stl: {nu} Dreiecke, deckel.stl: {nd} Dreiecke")
    for line in pruefen():
        print("  " + line)
    vorschau(u, d)
    print("vorschau.png geschrieben")
    if "--schnell" not in sys.argv:
        vorschau_platine(u)
        print("vorschau_mit_platine.png geschrieben")
