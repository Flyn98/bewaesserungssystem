"""
Vorschaubild: Gehäuse-Unterteil mit eingebauter Platine und aufgestecktem ESP32 (ohne Deckel).

Exportiert die Platine mit kicad-cli als GLB (3D-Modell mit Bauteilen), setzt sie ins Gehäuse
und ergänzt einfache Platzhalter für Teile ohne KiCad-3D-Modell (Schraubklemmen, ESP32 DevKit).
Ergebnis: vorschau_mit_platine.png

    & "$env:LOCALAPPDATA\\Programs\\KiCad\\10.0\\bin\\python.exe" hardware\\gehaeuse\\vorschau_platine.py
"""
import json
import os
import struct
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gehaeuse as G  # noqa: E402

HERE = G.HERE
ROOT = os.path.dirname(os.path.dirname(HERE))
PCB_FILE = os.path.join(ROOT, "hardware", "kicad", "bewaesserung.kicad_pcb")
CLI = os.path.join(os.path.dirname(sys.executable), "kicad-cli.exe")


# --- GLB lesen ------------------------------------------------------------------------------
def quat_mat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def load_glb(path):
    data = open(path, "rb").read()
    jlen = struct.unpack_from("<I", data, 12)[0]
    js = json.loads(data[20:20 + jlen])
    boff = 20 + jlen
    blen = struct.unpack_from("<I", data, boff)[0]
    binb = data[boff + 8:boff + 8 + blen]

    def acc(i):
        a = js["accessors"][i]; bv = js["bufferViews"][a["bufferView"]]
        dt = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a["componentType"]]
        nc = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = bv.get("byteStride", 0)
        isz = np.dtype(dt).itemsize * nc
        if stride and stride != isz:
            raw = np.frombuffer(binb, np.uint8, count=stride * a["count"], offset=off).reshape(a["count"], stride)[:, :isz]
            arr = np.frombuffer(raw.tobytes(), dt)
        else:
            arr = np.frombuffer(binb, dt, count=a["count"] * nc, offset=off)
        return arr.reshape(a["count"], nc) if nc > 1 else arr

    tris, cols = [], []

    def walk(ni, M):
        n = js["nodes"][ni]
        L = np.eye(4)
        if "matrix" in n:
            L = np.array(n["matrix"]).reshape(4, 4).T
        else:
            T = np.eye(4)
            if "scale" in n: T = T @ np.diag(list(n["scale"]) + [1])
            if "rotation" in n:
                Rm = np.eye(4); Rm[:3, :3] = quat_mat(n["rotation"]); T = Rm @ T
            if "translation" in n:
                Tr = np.eye(4); Tr[:3, 3] = n["translation"]; T = Tr @ T
            L = T
        W = M @ L
        if "mesh" in n:
            for pr in js["meshes"][n["mesh"]]["primitives"]:
                if pr.get("mode", 4) != 4:
                    continue
                P = acc(pr["attributes"]["POSITION"]).astype(float)
                P = P @ W[:3, :3].T + W[:3, 3]
                idx = acc(pr["indices"]).astype(int).reshape(-1, 3) if "indices" in pr else np.arange(len(P)).reshape(-1, 3)
                col = [180, 180, 180]
                if "material" in pr:
                    f = js["materials"][pr["material"]].get("pbrMetallicRoughness", {}).get("baseColorFactor", [0.7, 0.7, 0.7, 1])
                    col = [255 * c for c in f[:3]]
                tris.append(P[idx]); cols.append(np.repeat([col], len(idx), axis=0))
        for c in n.get("children", []):
            walk(c, W)

    for r in js["scenes"][js.get("scene", 0)]["nodes"]:
        walk(r, np.eye(4))
    return np.concatenate(tris), np.concatenate(cols)


def box_quads(x0, y0, z0, x1, y1, z1):
    s = G.Solid(); s.box(x0, y0, z0, x1, y1, z1); return s.mesh()


def main():
    tmp = os.path.join(tempfile.mkdtemp(prefix="bew_glb_"), "platine.glb")
    subprocess.run([CLI, "pcb", "export", "glb", "--force", "--subst-models", "--include-pads",
                    "--include-silkscreen", "--include-soldermask", "--drill-origin", "-o", tmp, PCB_FILE],
                   check=True, capture_output=True)
    T, C = load_glb(tmp)
    T = T * 1000.0                                            # m -> mm
    # glTF: x rechts, y oben (Platinenoberseite bei y = 0), z zum Betrachter (Platine bei z = -80 ... 0)
    X = G.OFS + T[:, :, 0]
    Y = G.OFS - T[:, :, 2]
    Z = G.Z_PCB_TOP + T[:, :, 1]
    T = np.stack([X, Y, Z], axis=2)
    quads = np.concatenate([T, T[:, 2:3]], axis=1)            # Dreiecke als entartete Vierecke

    parts = [(G.unterteil(), (225, 225, 220))]
    # Schraubklemmen (kein 3D-Modell in KiCad): grüne Blöcke, 10 mm hoch
    zt = G.Z_PCB_TOP
    for x0 in (16, 31, 49, 67, 85):                           # J1..J5, Ursprung bei Pin 1 (180° gedreht)
        x, y = G.pcb(x0 - 7.5, 11.0); x1, y1 = G.pcb(x0 + 3.0, 3.2)
        parts.append((box_quads(x, y, zt, x1, y1, zt + 10), (40, 140, 90)))
    for x0 in (11, 28.5, 46, 63.5):                           # J6..J9
        x, y = G.pcb(x0 - 3.0, 76.8); x1, y1 = G.pcb(x0 + 12.5, 69.0)
        parts.append((box_quads(x, y, zt, x1, y1, zt + 10), (40, 140, 90)))
    # ESP32 DevKit V1 auf den Buchsenleisten (Buchse 8,5 mm hoch)
    zd = zt + 8.5
    xa, ya = G.pcb(72.78 - 25.75, 42.7 + 14.15); xb, yb = G.pcb(72.78 + 25.75, 42.7 - 14.15)
    parts.append((box_quads(xa, ya, zd, xb, yb, zd + 1.6), (30, 30, 35)))           # Board
    xm, ym = G.pcb(72.78 - 25.75 + 1, 42.7 + 9); xn, yn = G.pcb(72.78 - 25.75 + 19, 42.7 - 9)
    parts.append((box_quads(xm, ym, zd + 1.6, xn, yn, zd + 4.7), (190, 190, 195)))  # Modul (Blech)
    xu, yu = G.pcb(72.78 + 25.75 - 6, 42.7 + 4); xv, yv = G.pcb(72.78 + 25.75 + 1, 42.7 - 4)
    parts.append((box_quads(xu, yu, zd + 1.6, xv, yv, zd + 4.6), (160, 160, 165)))  # USB-Buchse

    imgs = []
    for az in (-35, 145):
        path = os.path.join(tempfile.gettempdir(), f"bew_view_{az}.png")
        # Farben je Dreieck: render() erwartet eine Farbe je Teil, daher Platine nach Farben gruppieren
        groups = {}
        for i, c in enumerate(map(tuple, np.round(C).astype(int))):
            groups.setdefault(c, []).append(i)
        pp = parts + [(quads[np.array(ix)], c) for c, ix in groups.items()]
        G.render(pp, path, size=(1200, 820), az=az, el=38)
        imgs.append(Image.open(path))
    out = Image.new("RGB", (2400, 820), "white")
    out.paste(imgs[0], (0, 0)); out.paste(imgs[1], (1200, 0))
    out.save(os.path.join(HERE, "vorschau_mit_platine.png"))
    print("vorschau_mit_platine.png geschrieben")


if __name__ == "__main__":
    main()
