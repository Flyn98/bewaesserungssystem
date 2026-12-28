"""
Erzeugt das KiCad-Projekt der Bewässerungs-Trägerplatine:
Schaltplan (.kicad_sch), Platine (.kicad_pcb), Projekt (.kicad_pro)
und die Fertigungsdaten für JLCPCB.

Aufruf (mit dem Python von KiCad, wegen pcbnew):
  "%LOCALAPPDATA%\\Programs\\KiCad\\10.0\\bin\\python.exe" hardware/generate.py

Schaltplan und Platine entstehen aus derselben Bauteilliste (PARTS),
dadurch passen sie immer zusammen.
"""
import copy, csv, json, os, re, shutil, subprocess, sys, uuid, zipfile

# ---------------------------------------------------------------------------
#  Einstellungen
# ---------------------------------------------------------------------------
# Abstand der beiden Buchsenleisten des ESP32 DevKit (Mitte zu Mitte).
# DOIT DevKit V1 mit 30 Pins: meist 25,4 mm. VOR DER BESTELLUNG AM EIGENEN
# BOARD NACHMESSEN! Schmale Varianten haben 22,86 mm.
DEVKIT_ROW_SPACING = 25.4

BOARD_W, BOARD_H = 100.0, 80.0
J10_X = 76.46  # Display-Stiftleiste, Pin 1 (9 Pins bis x = 96,78)
BX, BY = 100.0, 100.0  # Lage der Platine im KiCad-Koordinatensystem

KICAD = r"C:\Users\rathe\AppData\Local\Programs\KiCad\10.0"
SYM_DIR = os.path.join(KICAD, "share", "kicad", "symbols")
FP_DIR = os.path.join(KICAD, "share", "kicad", "footprints")
KICAD_CLI = os.path.join(KICAD, "bin", "kicad-cli.exe")
FREEROUTING = r"C:\Users\rathe\tools\freerouting\freerouting-cli.exe"

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = "bewaesserung"
OUT = os.path.join(HERE, "kicad")
FAB = os.path.join(HERE, "jlcpcb")
SCH = os.path.join(OUT, NAME + ".kicad_sch")
PCB = os.path.join(OUT, NAME + ".kicad_pcb")
PRO = os.path.join(OUT, NAME + ".kicad_pro")

ROOT_UUID = "6f3c2a10-1b2c-4d5e-8f90-0a1b2c3d4e5f"
NS = uuid.UUID("2b5e6a52-9d1f-4c87-b1e5-3a7c1f0d9e44")
def uid(*k): return str(uuid.uuid5(NS, "/".join(map(str, k))))

# ---------------------------------------------------------------------------
#  Bauteile: (Ref, Symbol, Wert, Footprint, LCSC, {Pin: Netz}, PCB-Lage x,y,rot)
# ---------------------------------------------------------------------------
R0603 = "Resistor_SMD:R_0603_1608Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"
LCSC_R = {"100": "C22775", "1k": "C21190", "4.7k": "C23162", "10k": "C25804", "22k": "C31850", "100k": "C25803", "1M": "C22935"}
TB2 = "TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm"
TB3 = "TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-03P_1x03_P5.00mm"

PARTS = []
def part(ref, sym, val, fp, lcsc, pins, pos, mpn="", bom=True):
    PARTS.append(dict(ref=ref, sym=sym, val=val, fp=fp, lcsc=lcsc, pins=pins, pos=pos, mpn=mpn, bom=bom))

def R(ref, val, a, b, pos): part(ref, "Device:R", val, R0603, LCSC_R[val], {"1": a, "2": b}, pos)
def C(ref, val, a, b, pos, fp=C0603, lcsc="C14663"): part(ref, "Device:C", val, fp, lcsc, {"1": a, "2": b}, pos)

# --- Versorgung -------------------------------------------------------------
# Obere Klemmen um 180° gedreht: Kabeleingang zeigt zum Platinenrand (oben). Pin 2 liegt links.
part("J1", "Connector:Screw_Terminal_01x02", "12V IN", TB2, "C474881", {"1": "GND", "2": "+12V"}, (16, 7, 180), "KF301-5.0-2P")
C("C10", "10uF", "+12V", "GND", (11, 18, 0), C1206, "C13585")
part("D5", "Device:D_Schottky", "SS34", "Diode_SMD:D_SMA", "C8678", {"1": "VLOGIC", "2": "+12V"}, (12, 24, 180), "SS34")
# C1 direkt an VIN/GND von U1 (Datenblatt: so nah wie möglich)
C("C1", "10uF", "VLOGIC", "GND", (21, 37.4, 0), C1206, "C13585")
part("U1", "Regulator_Switching:AP63205WU", "AP63205WU-7", "Package_TO_SOT_SMD:TSOT-23-6", "C2071056",
     {"1": "+5V", "2": "VLOGIC", "3": "VLOGIC", "4": "GND", "5": "SW", "6": "BST"}, (21, 34, 0), "AP63205WU-7")
C("C2", "100nF", "BST", "SW", (24.6, 32.4, 270))
part("L1", "Device:L", "4.7uH", "Inductor_SMD:L_Abracon_ASPI-0630LR", "C167294", {"1": "SW", "2": "+5V"}, (31, 35, 0), "0630CDMCCDS-4R7MC")
C("C3", "22uF", "+5V", "GND", (39, 31, 90), C0805, "C45783")
C("C4", "22uF", "+5V", "GND", (42, 31, 90), C0805, "C45783")
# Akkumessung
R("R13", "100k", "+12V", "BAT_SENSE", (44, 40, 90))
R("R14", "22k", "BAT_SENSE", "GND", (44, 45, 90))
C("C5", "100nF", "BAT_SENSE", "GND", (47, 45, 90))

# --- 4 Pumpenkanäle ----------------------------------------------------------
GPIO_PUMP = ["PUMPE_1", "PUMPE_2", "PUMPE_3", "PUMPE_4"]
for i in range(4):
    n = i + 1
    x0 = 26 + 18 * i
    neg = f"PUMPE{n}_NEG"
    part(f"J{n+1}", "Connector:Screw_Terminal_01x02", f"PUMPE {n}", TB2, "C474881", {"1": neg, "2": "+12V"}, (x0 + 5, 7, 180), "KF301-5.0-2P")
    part(f"D{n}", "Device:D_Schottky", "SS34", "Diode_SMD:D_SMA", "C8678", {"1": "+12V", "2": neg}, (x0 + 2.5, 15, 0), "SS34")
    part(f"Q{n}", "Transistor_FET:AO3400A", "AO3400A", "Package_TO_SOT_SMD:SOT-23", "C20917",
         {"1": f"GATE{n}", "2": "GND", "3": neg}, (x0 + 2.5, 21, 90), "AO3400A")
    R(f"R{n}", "100", GPIO_PUMP[i], f"GATE{n}", (x0 + 0.5, 25.5, 90))
    R(f"R{n+4}", "10k", f"GATE{n}", "GND", (x0 + 4.5, 25.5, 90))
    R(f"R{n+8}", "4.7k", "+12V", f"LED{n}", (x0 + 9, 19, 90))
    part(f"D{n+5}", "Device:LED", "grün", "LED_SMD:LED_0603_1608Metric", "C965804", {"1": neg, "2": f"LED{n}"}, (x0 + 9, 14.5, 270), "XL-1608UGC-04")

# --- 4 Sensoren ---------------------------------------------------------------
for i in range(4):
    n = i + 1
    x0 = 11 + 17.5 * i
    part(f"J{n+5}", "Connector:Screw_Terminal_01x03", f"SENSOR {n}", TB3, "C474882",
         {"1": "SENS_VCC", "2": "GND", "3": f"S{n}_RAW"}, (x0, 73, 0), "KF301-5.0-3P")
    R(f"R{n+14}", "1k", f"S{n}_RAW", f"FEUCHTE_{n}", (x0 + 4, 64.5, 0))
    C(f"C{n+5}", "100nF", f"FEUCHTE_{n}", "GND", (x0 + 8, 64.5, 0))
    # Zieht den Eingang auf 0, wenn das Sensorkabel ab ist -> Firmware meldet "Fehler"
    R(f"R{n+18}", "1M", f"S{n}_RAW", "GND", (x0 + 0.4, 64.5, 180))

# --- Display ------------------------------------------------------------------
# Pin 9 = PWR (neuere Waveshare-Module, Rev 2.3): laut Waveshare fest an 3,3 V. Bei 8-adrigem Kabel bleibt er frei.
EPD = ["+3V3", "GND", "EPD_DIN", "EPD_CLK", "EPD_CS", "EPD_DC", "EPD_RST", "EPD_BUSY", "+3V3"]
part("J10", "Connector_Generic:Conn_01x09", "DISPLAY", "Connector_PinHeader_2.54mm:PinHeader_1x09_P2.54mm_Vertical", "C492408",
     {str(k + 1): EPD[k] for k in range(9)}, (J10_X, 66, 90), "PZ254V-11-09P")

# --- ESP32 DevKit V1 (30 Pins), USB zeigt nach rechts ---------------------------
# J11 = Pinreihe EN ... VIN, J12 = Pinreihe D23 ... 3V3 (jeweils von der Antenne zum USB)
J11 = ["", "BAT_SENSE", "", "FEUCHTE_3", "FEUCHTE_4", "FEUCHTE_1", "FEUCHTE_2", "PUMPE_1", "PUMPE_2", "PUMPE_3", "", "", "PUMPE_4", "GND", "+5V"]
J11N = ["EN", "VP/36", "VN/39", "D34", "D35", "D32", "D33", "D25", "D26", "D27", "D14", "D12", "D13", "GND", "VIN"]
J12 = ["EPD_DIN", "", "", "", "SENS_VCC", "", "EPD_CLK", "EPD_CS", "EPD_DC", "EPD_RST", "EPD_BUSY", "", "", "GND", "+3V3"]
J12N = ["D23", "D22", "TX0", "RX0", "D21", "D19", "D18", "D5", "TX2/17", "RX2/16", "D4", "D2", "D15", "GND", "3V3"]
SOCK = "Connector_PinSocket_2.54mm:PinSocket_1x15_P2.54mm_Vertical"
part("J12", "Connector_Generic:Conn_01x15", "ESP32 D23..3V3", SOCK, "C2897378", {str(k + 1): J12[k] for k in range(15) if J12[k]}, (55, 30, 90), "PM254-1-15-Z-8.5")
part("J11", "Connector_Generic:Conn_01x15", "ESP32 EN..VIN", SOCK, "C2897378", {str(k + 1): J11[k] for k in range(15) if J11[k]}, (55, 30 + DEVKIT_ROW_SPACING, 90), "PM254-1-15-Z-8.5")

# --- Befestigungslöcher ---------------------------------------------------------
for k, (x, y) in enumerate([(3.5, 3.5), (96.5, 3.5), (3.5, 76.5), (96.5, 76.5)]):
    part(f"H{k+1}", "Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3", "", {}, (x, y, 0), bom=False)

PIN_LABELS = {"J11": J11N, "J12": J12N}

# ---------------------------------------------------------------------------
#  S-Expressions
# ---------------------------------------------------------------------------
class Q(str):
    """Zeichenkette in Anführungszeichen (Inhalt bereits KiCad-escaped)."""

def q(s): return Q(str(s).replace("\\", "\\\\").replace('"', '\\"'))

TOK = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')
def parse(text):
    stack = [[]]
    for m in TOK.finditer(text):
        t = m.group(0)
        if t == "(":
            stack.append([])
        elif t == ")":
            x = stack.pop(); stack[-1].append(x)
        elif t[0] == '"':
            stack[-1].append(Q(t[1:-1]))
        else:
            stack[-1].append(t)
    return stack[0][0]

def dump(x, ind=0):
    if isinstance(x, list):
        parts = [dump(e, ind + 1) for e in x]
        one = "(" + " ".join(parts) + ")"
        if len(one) < 90 and "\n" not in one:
            return one
        return "(" + parts[0] + "".join("\n" + "\t" * (ind + 1) + p for p in parts[1:]) + "\n" + "\t" * ind + ")"
    if isinstance(x, Q):
        return '"' + x + '"'
    if isinstance(x, float):
        return ("%.4f" % x).rstrip("0").rstrip(".")
    return str(x)

def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]

_LIBS = {}
def lib_symbol(lib_id):
    lib, name = lib_id.split(":")
    if lib not in _LIBS:
        with open(os.path.join(SYM_DIR, lib + ".kicad_sym"), encoding="utf-8") as f:
            _LIBS[lib] = {c[1]: c for c in find(parse(f.read()), "symbol")}
    sym = copy.deepcopy(_LIBS[lib][name])
    ext = find(sym, "extends")
    if ext:  # abgeleitetes Symbol flach machen
        parent = lib_symbol(lib + ":" + ext[0][1])
        pname = parent[1].split(":")[1]
        flat = [c for c in parent if not (isinstance(c, list) and c[0] == "property")]
        props = find(sym, "property")
        out = ["symbol", Q(lib_id)]
        for c in flat[2:]:
            if isinstance(c, list) and c[0] == "symbol":
                c = copy.deepcopy(c); c[1] = Q(c[1].replace(pname, name, 1))
            out.append(c)
        # Eigenschaften direkt hinter die Kopfdaten
        head = [c for c in out[2:] if not (isinstance(c, list) and c[0] == "symbol")]
        units = [c for c in out[2:] if isinstance(c, list) and c[0] == "symbol"]
        return ["symbol", Q(lib_id)] + head + props + units
    sym[1] = Q(lib_id)
    return sym

def sym_pins(sdef):
    """Pin-Nummer -> (x, y, Winkel, Typ) aus Einheit 0/1, Darstellung 1."""
    pins = {}
    for u in find(sdef, "symbol"):
        m = re.search(r"_(\d+)_(\d+)$", u[1])
        if m and m.group(2) == "2":
            continue
        for p in find(u, "pin"):
            at = find(p, "at")[0]
            num = find(p, "number")[0][1]
            pins[str(num)] = (float(at[1]), float(at[2]), int(float(at[3])) if len(at) > 3 else 0, p[1])
    return pins

# ---------------------------------------------------------------------------
#  Schaltplan
# ---------------------------------------------------------------------------
def eff(hide=False, justify=None):
    e = ["effects", ["font", ["size", 1.27, 1.27]]]
    if justify: e.append(["justify"] + justify)
    if hide: e.append(["hide", "yes"])
    return e

def prop(name, val, x, y, hide=False, ang=0):
    return ["property", q(name), q(val), ["at", x, y, ang], eff(hide)]

# Anordnung auf dem Blatt (A2): Gruppen in Spalten
SCH_POS = {}
def grid(refs, x0, y0, dx, dy, per_col):
    for k, r in enumerate(refs):
        SCH_POS[r] = (x0 + (k // per_col) * dx, y0 + (k % per_col) * dy)

grid(["J1", "C10", "D5", "C1", "U1", "C2", "L1", "C3", "C4"], 40.64, 50.8, 45.72, 25.4, 5)
grid(["R13", "R14", "C5"], 40.64, 190.5, 45.72, 25.4, 3)
for i in range(4):
    n = i + 1
    grid([f"J{n+1}", f"D{n}", f"Q{n}", f"R{n}", f"R{n+4}", f"R{n+8}", f"D{n+5}"], 152.4 + 55.88 * i, 50.8, 27.94, 30.48, 4)
for i in range(4):
    n = i + 1
    grid([f"J{n+5}", f"R{n+14}", f"C{n+5}", f"R{n+18}"], 152.4 + 55.88 * i, 190.5, 27.94, 30.48, 2)
SCH_POS["J11"] = (419.1, 50.8)
SCH_POS["J12"] = (500.38, 50.8)
SCH_POS["J10"] = (419.1, 190.5)
for k in range(4):
    SCH_POS[f"H{k+1}"] = (40.64 + 25.4 * k, 285.75)

def glabel(net, x, y, ang, u):
    just = ["left"] if ang in (0, 90) else ["right"]
    return ["global_label", q(net), ["shape", "passive"], ["at", x, y, ang], ["fields_autoplaced", "yes"],
            eff(justify=just), ["uuid", q(u)],
            ["property", q("Intersheetrefs"), q("${INTERSHEET_REFS}"), ["at", x, y, 0], eff(hide=True)]]

def snap(v): return round(round(v / 1.27) * 1.27, 4)

def build_schematic():
    lib_ids = sorted({p["sym"] for p in PARTS} | {"power:PWR_FLAG"})
    defs = {lid: lib_symbol(lid) for lid in lib_ids}
    body = []
    net_pins = {}
    for p in PARTS:
        x, y = SCH_POS[p["ref"]]
        x, y = snap(x), snap(y)
        sdef = defs[p["sym"]]
        pins = sym_pins(sdef)
        u = uid("sym", p["ref"])
        p["uuid"] = u
        s = ["symbol", ["lib_id", q(p["sym"])], ["at", x, y, 0], ["unit", 1],
             ["exclude_from_sim", "no"], ["in_bom", "yes" if p["bom"] else "no"], ["on_board", "yes"], ["dnp", "no"],
             ["uuid", q(u)],
             prop("Reference", p["ref"], x + 2.54, y - 6.35),
             prop("Value", p["val"], x + 2.54, y + 6.35),
             prop("Footprint", p["fp"], x, y, True),
             prop("Datasheet", "~", x, y, True),
             prop("Description", "", x, y, True)]
        if p["lcsc"]: s.append(prop("LCSC", p["lcsc"], x, y, True))
        if p["mpn"]: s.append(prop("MPN", p["mpn"], x, y, True))
        for num in sorted(pins, key=lambda n: (len(n), n)):
            s.append(["pin", q(num), ["uuid", q(uid("pin", p["ref"], num))]])
        s.append(["instances", ["project", q(NAME), ["path", q("/" + ROOT_UUID), ["reference", q(p["ref"])], ["unit", 1]]]])
        body.append(s)
        # Netzlabels an jedem Pin, unbenutzte Pins bekommen ein "nicht verbunden"
        for num, (px, py, pa, ptype) in pins.items():
            cx, cy = round(x + px, 4), round(y - py, 4)
            net = p["pins"].get(num)
            if not net:
                body.append(["no_connect", ["at", cx, cy], ["uuid", q(uid("nc", p["ref"], num))]])
                continue
            net_pins.setdefault(net, []).append((p["ref"], num, ptype))
            la = (pa + 180) % 360
            just = ["left", "bottom"] if la in (0, 90) else ["right", "bottom"]
            body.append(glabel(net, cx, cy, la, uid("lbl", p["ref"], num)))
    # PWR_FLAG für Netze mit Versorgungseingängen ohne Quelle
    flag_pins = sym_pins(defs["power:PWR_FLAG"])
    k = 0
    for net, lst in sorted(net_pins.items()):
        types = {t for _, _, t in lst}
        if "power_in" in types and "power_out" not in types:
            k += 1
            x, y = snap(40.64 + 22.86 * (k - 1)), snap(260.35)
            ref = f"#FLG0{k}"
            fu = uid("flag", net)
            body.append(["symbol", ["lib_id", q("power:PWR_FLAG")], ["at", x, y, 0], ["unit", 1],
                         ["exclude_from_sim", "no"], ["in_bom", "no"], ["on_board", "yes"], ["dnp", "no"], ["uuid", q(fu)],
                         prop("Reference", ref, x, y - 3.81, True), prop("Value", "PWR_FLAG", x, y + 3.81),
                         prop("Footprint", "", x, y, True), prop("Datasheet", "~", x, y, True), prop("Description", "", x, y, True),
                         ["pin", q("1"), ["uuid", q(uid("flagpin", net))]],
                         ["instances", ["project", q(NAME), ["path", q("/" + ROOT_UUID), ["reference", q(ref)], ["unit", 1]]]]])
            px, py, pa, _ = flag_pins["1"]
            cx, cy = round(x + px, 4), round(y - py, 4)
            la = (pa + 180) % 360
            body.append(glabel(net, cx, cy, la, uid("flaglbl", net)))
    # Beschriftungen
    notes = [
        (40.64, 38.1, "Versorgung 12 V -> 5 V (AP63205), Verpolschutz D5, Akkumessung R13/R14"),
        (152.4, 38.1, "4 Pumpenkanäle: AO3400A Low-Side, SS34 Freilaufdiode, LED zeigt 'Pumpe an'"),
        (152.4, 180.34, "4 Bodenfeuchtesensoren (kapazitiv), 1k/100nF Filter, 1M zieht bei losem Kabel auf 0"),
        (419.1, 38.1, "ESP32 DevKit V1 (30 Pins), gesteckt. J11: EN..VIN, J12: D23..3V3"),
        (419.1, 180.34, "E-Paper Waveshare 2,9 Zoll V2 (VCC GND DIN CLK CS DC RST BUSY PWR), PWR an 3V3"),
    ]
    for (x, y, t) in notes:
        body.append(["text", q(t), ["exclude_from_sim", "no"], ["at", x, y, 0], ["effects", ["font", ["size", 2, 2]], ["justify", "left", "bottom"]], ["uuid", q(uid("note", t))]])
    # GPIO-Namen neben den DevKit-Pins
    for ref in ("J11", "J12"):
        x, y = SCH_POS[ref]
        pins = sym_pins(defs["Connector_Generic:Conn_01x15"])
        for idx, name in enumerate(PIN_LABELS[ref]):
            px, py, pa, _ = pins[str(idx + 1)]
            body.append(["text", q(name), ["exclude_from_sim", "no"], ["at", snap(x) + 3.81, round(snap(y) - py + 0.6, 4), 0],
                         ["effects", ["font", ["size", 1, 1]], ["justify", "left", "bottom"]], ["uuid", q(uid("pinname", ref, idx))]])

    doc = ["kicad_sch", ["version", "20231120"], ["generator", q("eeschema")], ["generator_version", q("8.0")],
           ["uuid", q(ROOT_UUID)], ["paper", q("A2")],
           ["title_block", ["title", q("Bewässerung – Trägerplatine")], ["date", q("2026-12-28")], ["rev", q("1.1")],
            ["comment", 1, q("ESP32 DevKit V1, 4 Pumpen, 4 Sensoren, E-Paper, 12 V")]],
           ["lib_symbols"] + [defs[l] for l in lib_ids]] + body + [["sheet_instances", ["path", q("/"), ["page", q("1")]]]]
    os.makedirs(OUT, exist_ok=True)
    with open(SCH, "w", encoding="utf-8", newline="\n") as f:
        f.write(dump(doc) + "\n")
    return net_pins

# ---------------------------------------------------------------------------
#  Projektdatei mit Netzklassen und JLCPCB-Regeln
# ---------------------------------------------------------------------------
POWER_NETS = ["+12V"] + [f"PUMPE{n}_NEG" for n in range(1, 5)]   # Pumpenstrom, 1 mm
REG_NETS = ["VLOGIC", "+5V", "SW"]                                  # nur ESP32-Versorgung, 0,5 mm (passt an U1)

def netclass(name, track, clear, via, drill, prio):
    return {"name": name, "clearance": clear, "track_width": track, "via_diameter": via, "via_drill": drill,
            "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25,
            "diff_pair_width": 0.2, "line_style": 0, "bus_width": 12, "wire_width": 6, "pcb_color": "rgba(0, 0, 0, 0.000)",
            "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": prio}

def write_project():
    pro = {
        "board": {"design_settings": {
            "defaults": {"board_outline_line_width": 0.1, "copper_line_width": 0.2, "silk_line_width": 0.15, "silk_text_size_h": 1.0, "silk_text_size_v": 1.0, "silk_text_thickness": 0.15},
            "rules": {"min_clearance": 0.15, "min_track_width": 0.15, "min_via_diameter": 0.5, "min_via_annular_width": 0.1,
                      "min_through_hole_diameter": 0.3, "min_hole_to_hole": 0.5, "min_copper_edge_clearance": 0.3,
                      "min_silk_clearance": 0.0, "min_text_height": 0.8, "min_text_thickness": 0.08}}},
        "meta": {"filename": NAME + ".kicad_pro", "version": 3},
        "net_settings": {
            "classes": [netclass("Default", 0.3, 0.2, 0.8, 0.4, 2147483647), netclass("Power", 1.0, 0.2, 1.0, 0.5, 0), netclass("Regler", 0.5, 0.15, 0.8, 0.4, 1), netclass("Ground", 0.6, 0.15, 0.8, 0.4, 2)],
            "meta": {"version": 4},
            "netclass_assignments": None,
            "netclass_patterns": [{"netclass": "Power", "pattern": n} for n in POWER_NETS]
                                 + [{"netclass": "Regler", "pattern": n} for n in REG_NETS] + [{"netclass": "Ground", "pattern": "GND"}]},
        "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
        "sheets": [[ROOT_UUID, "Root"]],
    }
    with open(PRO, "w", encoding="utf-8") as f:
        json.dump(pro, f, indent=2)

# ---------------------------------------------------------------------------
#  Platine
# ---------------------------------------------------------------------------
def build_pcb():
    import pcbnew
    mm = pcbnew.FromMM
    V = lambda x, y: pcbnew.VECTOR2I(mm(BX + x), mm(BY + y))
    if os.path.exists(PCB): os.remove(PCB)
    b0 = pcbnew.BOARD(); pcbnew.SaveBoard(PCB, b0)
    write_project()  # nach SaveBoard, damit KiCad sie nicht überschreibt
    board = pcbnew.LoadBoard(PCB)
    nets = {}
    for p in PARTS:
        for n in p["pins"].values():
            if n not in nets:
                ni = pcbnew.NETINFO_ITEM(board, n); board.Add(ni); nets[n] = ni
    for p in PARTS:
        lib, name = p["fp"].split(":")
        fp = pcbnew.FootprintLoad(os.path.join(FP_DIR, lib + ".pretty"), name)
        fp.SetReference(p["ref"]); fp.SetValue(p["val"])
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        for fname, fval in (("LCSC", p["lcsc"]), ("MPN", p["mpn"])):
            if fval:
                fp.SetField(fname, fval)
                fp.GetField(fname).SetVisible(False)
        x, y, rot = p["pos"]
        fp.SetPosition(V(x, y))
        fp.SetOrientationDegrees(rot)
        fp.SetPath(pcbnew.KIID_PATH("/" + p["uuid"]))
        if hasattr(fp, "SetSheetname"): fp.SetSheetname("Root"); fp.SetSheetfile(NAME + ".kicad_sch")
        board.Add(fp)
        for pad in fp.Pads():
            n = p["pins"].get(pad.GetNumber())
            if not n and p["ref"] in ("J11", "J12"):  # freie DevKit-Pins wie im Schaltplan
                k = pad.GetNumber(); n = f"unconnected-({p['ref']}-Pin_{k}-Pad{k})"
                if n not in nets:
                    nets[n] = pcbnew.NETINFO_ITEM(board, n); board.Add(nets[n])
            if n: pad.SetNet(nets[n])
            if n == "GND" and p["ref"] in ("J10", "J11", "J12", "U1"):  # Masse voll anbinden (Buchsen, Regler)
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8))); fp.Reference().SetTextThickness(mm(0.12))
        if p["ref"] == "C1":  # Beschriftung darunter, darüber sitzt U1
            fp.Reference().SetPosition(V(x, y + 2.3))
        if p["ref"][0] == "H" or p["ref"] in ("J1", "J2", "J3", "J4", "J5", "J10"):
            fp.Reference().SetVisible(False)
    # DevKit-Buchsen: Pins müssen nach rechts (+x) laufen
    for ref in ("J11", "J12"):
        fp = board.FindFootprintByReference(ref)
        pads = {pd.GetNumber(): pd.GetPosition() for pd in fp.Pads()}
        if not (pads["2"].x > pads["1"].x and pads["2"].y == pads["1"].y):
            fp.SetOrientationDegrees(270)
            pads = {pd.GetNumber(): pd.GetPosition() for pd in fp.Pads()}
        assert pads["2"].x > pads["1"].x, ref
    # Umriss
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_RECTANGLE)
    s.SetStart(V(0, 0)); s.SetEnd(V(BOARD_W, BOARD_H)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); board.Add(s)
    # Beschriftung
    def txt(t, x, y, size=1.0, layer=pcbnew.F_SilkS, rot=0):
        o = pcbnew.PCB_TEXT(board); o.SetText(t); o.SetPosition(V(x, y)); o.SetLayer(layer)
        o.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); o.SetTextThickness(mm(0.15 * size)); o.SetTextAngleDegrees(rot)
        board.Add(o)
    txt("12V  +   -", 13.5, 12.6, 0.9)
    for i in range(4):
        txt(f"J{i+2} PUMPE {i+1}  +  -", 28.5 + 18 * i, 1.6, 0.9)
    for i in range(4):
        txt(f"SENSOR {i+1}: V  G  S", 16 + 17.5 * i, 78.6, 0.9)
    txt("DISPLAY", J10_X - 3, 66, 0.8, rot=90)
    for k, t in enumerate(["VCC", "GND", "DIN", "CLK", "CS", "DC", "RST", "BUSY", "PWR"]):
        txt(t, J10_X + 2.54 * k, 61.3, 0.8, rot=90)
    txt("ESP32 DevKit V1 hier aufstecken  (USB ->)", 73, 42.7, 1.0)
    txt("Bewaesserung v1.1", 22, 50, 1.2)
    # GND-Flächen oben und unten
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(nets["GND"])
        ol = z.Outline(); ol.NewOutline()
        for (x, y) in [(0.3, 0.3), (BOARD_W - 0.3, 0.3), (BOARD_W - 0.3, BOARD_H - 0.3), (0.3, BOARD_H - 0.3)]:
            ol.Append(mm(BX + x), mm(BY + y))
        z.SetLocalClearance(mm(0.3)); z.SetMinThickness(mm(0.25))
        z.SetThermalReliefGap(mm(0.3)); z.SetThermalReliefSpokeWidth(mm(0.5))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        board.Add(z)
    board.GetDesignSettings().SetAuxOrigin(V(0, BOARD_H))  # Nullpunkt unten links
    pcbnew.SaveBoard(PCB, board)
    return board

def add_gnd_vias(board):
    """Verbindet die GND-Flächen oben und unten: an Regler und Kondensatoren
    (Datenblatt AP63205) und als Raster über die Platine. Nur an freien Stellen."""
    import pcbnew
    mm = pcbnew.FromMM
    D, H, GAP = 0.8, 0.4, 0.25
    net = board.FindNet("GND")
    items = [(o, o.GetNetname() == "GND") for o in board.GetTracks()]
    pads = [(p, p.GetNetname() == "GND") for p in board.GetPads()]
    texts = [d for d in board.GetDrawings() if d.GetLayer() == pcbnew.F_SilkS]
    placed = []

    def free(x, y):
        if not (1.5 < x < BOARD_W - 1.5 and 1.5 < y < BOARD_H - 1.5): return False
        pt = pcbnew.VECTOR2I(mm(BX + x), mm(BY + y))
        if any((x - a) ** 2 + (y - b) ** 2 < 1.2 ** 2 for a, b in placed): return False
        # nie in ein Pad setzen (Lot würde abfließen), auch nicht in ein GND-Pad
        if any(p.HitTest(pt, mm(D / 2 + GAP)) for p, _ in pads): return False
        if any(t.HitTest(pt, mm(D / 2 + GAP)) for t, gnd in items if not gnd or t.GetClass() == "PCB_VIA"): return False
        return not any(t.HitTest(pt, mm(D / 2)) for t in texts)

    def put(x, y):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(mm(BX + x), mm(BY + y)))
        v.SetWidth(mm(D)); v.SetDrill(mm(H)); v.SetNet(net); board.Add(v)
        placed.append((x, y))

    near = {}
    for ref, num, count in (("U1", "4", 2), ("C1", "2", 3), ("C3", "2", 2), ("C4", "2", 2),
                            ("C6", "2", 1), ("C7", "2", 1), ("C8", "2", 1), ("C9", "2", 1)):
        pos = [p for p in board.FindFootprintByReference(ref).Pads() if p.GetNumber() == num][0].GetPosition()
        px, py = pcbnew.ToMM(pos.x) - BX, pcbnew.ToMM(pos.y) - BY
        cand = sorted((dx * dx + dy * dy, px + dx, py + dy) for dx in [k * 0.2 for k in range(-15, 16)] for dy in [k * 0.2 for k in range(-15, 16)])
        near[ref] = 0
        for _, x, y in cand:
            if near[ref] == count: break
            if free(x, y): put(x, y); near[ref] += 1
        assert near[ref] == count, f"zu wenig Platz für GND-Vias an {ref}"
    for gx in range(5, 100, 10):
        for gy in range(5, 80, 10):
            if free(gx, gy): put(gx, gy)
    print("GND-Vias:", len(placed), near)

def autoroute():
    import pcbnew
    board = pcbnew.LoadBoard(PCB)
    # Freerouting kommt mit Umlauten im Pfad nicht klar -> Temp-Ordner
    import tempfile
    tmp = tempfile.mkdtemp(prefix="bew_route_")
    dsn = os.path.join(tmp, NAME + ".dsn"); ses = os.path.join(tmp, NAME + ".ses")
    assert pcbnew.ExportSpecctraDSN(board, dsn), "DSN-Export fehlgeschlagen"
    r = subprocess.run([FREEROUTING, "-de", dsn, "-do", ses, "-mp", "40", "-l", "en"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1800)
    print(r.stdout[-1500:], r.stderr[-1500:])
    assert os.path.exists(ses), "Freerouting hat keine .ses erzeugt"
    board = pcbnew.LoadBoard(PCB)
    assert pcbnew.ImportSpecctraSES(board, ses), "SES-Import fehlgeschlagen"
    # Der SES-Import setzt alle Breiten auf den KiCad-Standard zurück.
    # Freerouting hat mit den Netzklassen-Breiten geroutet, die werden hier wieder gesetzt.
    for t in board.GetTracks():
        net = t.GetNetname()
        if t.GetClass() == "PCB_VIA":
            d, h = (1.0, 0.5) if net in POWER_NETS else (0.8, 0.4)
            t.SetWidth(pcbnew.FromMM(d)); t.SetDrill(pcbnew.FromMM(h))
        else:
            t.SetWidth(pcbnew.FromMM(1.0 if net in POWER_NETS else 0.5 if net in REG_NETS else 0.6 if net == "GND" else 0.3))
    add_gnd_vias(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(PCB, board)
    shutil.rmtree(tmp, ignore_errors=True)

# ---------------------------------------------------------------------------
#  Prüfen und Fertigungsdaten
# ---------------------------------------------------------------------------
def cli(*args):
    r = subprocess.run([KICAD_CLI] + list(args), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode not in (0, 5):
        print(r.stdout, r.stderr)
    return r

def check():
    cli("sch", "erc", "--format", "json", "--severity-all", "--output", os.path.join(OUT, "erc.json"), SCH)
    cli("pcb", "drc", "--format", "json", "--schematic-parity", "--severity-all", "--output", os.path.join(OUT, "drc.json"), PCB)
    for name in ("erc.json", "drc.json"):
        with open(os.path.join(OUT, name), encoding="utf-8") as f:
            d = json.load(f)
        items = []
        for sec in ("violations", "unconnected_items", "schematic_parity"):
            items += d.get(sec, [])
        for sh in d.get("sheets", []):
            items += sh.get("violations", [])
        cnt = {}
        for v in items:
            key = (v.get("severity"), v.get("type"))
            cnt[key] = cnt.get(key, 0) + 1
        print(name, cnt)

def fabrication():
    if os.path.exists(FAB): shutil.rmtree(FAB)
    g = os.path.join(FAB, "gerber"); os.makedirs(g)
    cli("pcb", "export", "gerbers", "--output", g + os.sep, "--layers",
        "F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts", "--use-drill-file-origin", PCB)
    cli("pcb", "export", "drill", "--output", g + os.sep, "--format", "excellon", "--excellon-units", "mm", "--drill-origin", "plot", PCB)
    with zipfile.ZipFile(os.path.join(FAB, NAME + "_gerber.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for fn in sorted(os.listdir(g)):
            z.write(os.path.join(g, fn), fn)
    shutil.rmtree(g)
    # Stückliste (BOM) für die Bestückung
    groups = {}
    for p in PARTS:
        if not p["bom"]: continue
        key = (p["val"], p["fp"].split(":")[1], p["lcsc"], p["mpn"])
        groups.setdefault(key, []).append(p["ref"])
    with open(os.path.join(FAB, NAME + "_bom.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "Hersteller-Teil"])
        for (val, fp, lcsc, mpn), refs in sorted(groups.items(), key=lambda kv: kv[1][0]):
            w.writerow([val, ",".join(sorted(refs, key=lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r) or 0)))), fp, lcsc, mpn])
    # Bestückungsplan (CPL)
    pos = os.path.join(OUT, "pos.csv")
    cli("pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both", "--use-drill-file-origin", "--output", pos, PCB)
    with open(pos, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    bomrefs = {p["ref"] for p in PARTS if p["bom"]}
    # KiCad gibt bei Klemmen und Steckleisten die Lage von Pin 1 aus, JLCPCB erwartet die Bauteilmitte
    import pcbnew
    board = pcbnew.LoadBoard(PCB)
    for r in rows:
        if r["Ref"] in bomrefs and r["Ref"][0] == "J":
            pp = [p.GetPosition() for p in board.FindFootprintByReference(r["Ref"]).Pads()]
            r["PosX"] = "%.6f" % (pcbnew.ToMM(min(p.x for p in pp) + max(p.x for p in pp)) / 2 - BX)
            r["PosY"] = "%.6f" % (BY + BOARD_H - pcbnew.ToMM(min(p.y for p in pp) + max(p.y for p in pp)) / 2)
    with open(os.path.join(FAB, NAME + "_cpl.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for r in rows:
            if r["Ref"] not in bomrefs: continue
            w.writerow([r["Ref"], r["PosX"] + "mm", r["PosY"] + "mm", "Top" if r["Side"] == "top" else "Bottom", r["Rot"]])
    os.remove(pos)

if __name__ == "__main__":
    steps = sys.argv[1:] or ["sch", "pcb", "route", "check", "fab"]
    if "sch" in steps or "pcb" in steps:
        build_schematic()
    if "pcb" in steps: build_pcb()
    if "route" in steps:
        if "pcb" in steps:
            # eigener Prozess, sonst hängt in pcbnew noch das Projekt ohne Netzklassen im Speicher
            subprocess.run([sys.executable, os.path.abspath(__file__), "route"], check=True)
        else:
            autoroute()
    if "check" in steps: check()
    if "fab" in steps: fabrication()
