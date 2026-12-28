"""
Hilfsfunktionen für box.py: Gitterkörper aus Quadern und Zylindern, STL schreiben,
Schrägansicht zeichnen, KiCad-Platine als 3D-Modell (GLB) lesen. Braucht nur numpy und PIL.
"""
import json
import os
import struct
import sys

import numpy as np
from PIL import Image

HARDWARE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PCB_FILE = os.path.join(HARDWARE, "kicad", "bewaesserung.kicad_pcb")
CLI = os.path.join(os.path.dirname(sys.executable), "kicad-cli.exe")

PCB_W, PCB_H, PCB_T = 100.0, 80.0, 1.6   # Platine
STEP = 0.3          # Auflösung der Rundungen in den STL-Dateien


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
