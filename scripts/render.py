"""
Eenvoudige software-render van het model (numpy z-buffer, vlakke belichting), zonder browser.
Bedoeld om bouwstappen te bekijken vanuit vaste standpunten, ook als meerdere agents tegelijk werken.

Gebruik:
  .venv/bin/python scripts/render.py --camera vogel
  .venv/bin/python scripts/render.py --glb output/s07/sterkamp.glb --camera p3,voor --map output/s07/render
  .venv/bin/python scripts/render.py --camera "oog=2,-14,1.6 doel=6.7,0,1.5 fov=40"
  .venv/bin/python scripts/render.py --camera vogel --alleen S02_,S07_ --zonder-dak

Standpunten (interne coordinaten, zie afspraken.json): vogel, voor, p3 (ansichtkaart, schuin voor),
achter, p5 (kleurenfoto van rechtsachter: rechterzijgevel, achterkant met erker, rechts in beeld het achterportiek), links, rechts, veranda, achterportiek, interieur.
Uitvoer: <map>/<standpunt>.png (standaard output/render/).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kern  # noqa: E402

ROOT = kern.ROOT
STANDPUNTEN = {
    "vogel": ((-9.0, -15.0, 13.0), (6.7, 5.0, 0.5), 40),
    "voor": ((6.7, -24.0, 1.6), (6.7, 4.0, 1.6), 32),
    "p3": ((17.18, -14.68, -0.06), (12.88, -5.77, 1.44), 50.4),   # teruggerekend (stap 09): rechtsvoor
    "p4": ((13.16, -17.90, 1.15), (10.64, -8.24, 1.75), 55),
    "achter": ((6.7, 34.0, 2.0), (6.7, 6.0, 1.0), 32),
    "p5": ((19.46, 28.57, 0.55), (14.63, 19.81, 0.65), 40.7),     # teruggerekend (stap 09)
    "links": ((-24.0, 4.5, 1.6), (6.7, 4.5, 1.4), 32),
    "rechts": ((38.0, 5.5, 1.6), (6.7, 5.5, 1.4), 32),
    "veranda": ((9.6, -1.6, 1.6), (4.0, -0.6, 1.4), 60),
    "achterportiek": ((1.5, 13.0, 1.0), (3.0, 8.5, 0.0), 50),
    "interieur": ((6.7, 0.6, 1.6), (6.7, 11.0, 1.2), 70),
}
ZON = np.array([-0.45, -0.65, 0.62])          # zon van linksvoor-boven
ZON = ZON / np.linalg.norm(ZON)
HEMEL = np.array([0.80, 0.86, 0.90])


def _kleur(geom) -> tuple[np.ndarray, float]:
    """Gemiddelde sRGB-kleur en alpha van een geometrie (textuur gemiddeld x factor)."""
    mat = getattr(geom.visual, "material", None)
    rgb, a = np.array([0.8, 0.8, 0.8]), 1.0
    if mat is None:
        return rgb, a
    f = getattr(mat, "baseColorFactor", None)
    f = np.array(f if f is not None else [255, 255, 255, 255], float)
    f = f / 255.0 if f.max() > 1.0 else f
    lin = f[:3]
    a = float(f[3]) if len(f) > 3 else 1.0
    tex = getattr(mat, "baseColorTexture", None)
    if tex is not None:
        t = np.asarray(tex.convert("RGB").resize((32, 32)), float) / 255.0
        t_lin = np.where(t <= 0.04045, t / 12.92, ((t + 0.055) / 1.055) ** 2.4).mean((0, 1))
        lin = lin * t_lin
    srgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(np.clip(lin, 0, None), 1 / 2.4) - 0.055)
    return np.clip(srgb, 0, 1), a


def laad(glb, alleen=None, zonder=()):
    sc = trimesh.load(glb, force="scene")
    inv = np.linalg.inv(kern.R_INTERN_NAAR_GLTF)
    V, F, C, A = [], [], [], []
    n0 = 0
    for node in sc.graph.nodes_geometry:
        if alleen and not node.startswith(tuple(alleen)):
            continue
        if zonder and node.startswith(tuple(zonder)):
            continue
        T, gname = sc.graph[node]
        g = sc.geometry[gname]
        m = trimesh.Trimesh(g.vertices.copy(), g.faces.copy(), process=False)
        m.apply_transform(T)
        m.apply_transform(inv)
        m.apply_translation((kern.ANKER["x"], kern.ANKER["y"], kern.ANKER["z"]))
        rgb, a = _kleur(g)
        V.append(m.vertices)
        F.append(m.faces + n0)
        C.append(np.repeat(rgb[None], len(m.faces), 0))
        A.append(np.full(len(m.faces), a))
        n0 += len(m.vertices)
    return np.vstack(V), np.vstack(F), np.vstack(C), np.concatenate(A)


def render(V, F, C, A, oog, doel, fov=40.0, W=1400, H=900):
    oog, doel = np.asarray(oog, float), np.asarray(doel, float)
    fwd = doel - oog
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 0, 1.0])
    if np.linalg.norm(right) < 1e-6:
        right = np.array([1.0, 0, 0])
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    near = 0.05
    # driehoeken in camera-ruimte; delen achter het nabije vlak worden afgeknipt (Sutherland-Hodgman),
    # zodat lange vlakken die achter de camera doorlopen niet wegvallen
    T = V[F]                                                    # (n, 3, 3) wereld
    zc_w = (T - oog) @ fwd
    allevoor = (zc_w > near).all(1)
    deels = (zc_w > near).any(1) & ~allevoor
    tris, kl, al = [T[allevoor]], [np.where(allevoor)[0]], []
    extra_T, extra_i = [], []
    for i in np.where(deels)[0]:
        poly = list(T[i]); d = list(zc_w[i]); uitp = []
        for k in range(3):
            a, b = poly[k], poly[(k + 1) % 3]
            da, db = d[k], d[(k + 1) % 3]
            if da > near:
                uitp.append(a)
            if (da > near) != (db > near):
                t = (near + 1e-4 - da) / (db - da)
                uitp.append(a + t * (b - a))
        for k in range(1, len(uitp) - 1):
            extra_T.append([uitp[0], uitp[k], uitp[k + 1]]); extra_i.append(i)
    if extra_T:
        tris.append(np.array(extra_T)); kl.append(np.array(extra_i))
    T = np.concatenate(tris); bron = np.concatenate(kl)
    C, A = C[bron], A[bron]
    Vn = T.reshape(-1, 3)
    tri = np.arange(len(Vn)).reshape(-1, 3)
    V = Vn
    P = V - oog
    cx, cy, cz = P @ right, P @ up, P @ fwd
    f = (W / 2) / np.tan(np.radians(fov) / 2)
    zc = cz[tri]
    ok = np.ones(len(tri), bool)
    # belichting per vlak
    e1 = V[tri[:, 1]] - V[tri[:, 0]]
    e2 = V[tri[:, 2]] - V[tri[:, 0]]
    nrm = np.cross(e1, e2)
    nl = np.linalg.norm(nrm, axis=1)
    ok &= nl > 1e-12
    nrm[nl > 0] /= nl[nl > 0][:, None]
    naar_oog = oog - V[tri].mean(1)
    nrm = np.where((np.einsum("ij,ij->i", nrm, naar_oog) < 0)[:, None], -nrm, nrm)   # tweezijdig
    licht = 0.55 + 0.50 * np.clip(nrm @ ZON, 0, 1) + 0.08 * np.clip(nrm[:, 2], 0, 1)
    kleur = np.clip(C * licht[:, None], 0, 1)
    sx = W / 2 + f * cx / np.maximum(cz, near)
    sy = H / 2 - f * cy / np.maximum(cz, near)
    zbuf = np.full((H, W), np.inf)
    img = np.tile(HEMEL, (H, W, 1))
    # ondoorzichtig eerst, daarna glas (alpha) van achter naar voren
    volgorde = np.concatenate([np.where(ok & (A >= 0.99))[0],
                               np.where(ok & (A < 0.99))[0][np.argsort(-zc[ok & (A < 0.99)].mean(1))]])
    for i in volgorde:
        x, y, z = sx[tri[i]], sy[tri[i]], zc[i]
        x0, x1 = int(max(np.floor(x.min()), 0)), int(min(np.ceil(x.max()), W - 1))
        y0, y1 = int(max(np.floor(y.min()), 0)), int(min(np.ceil(y.max()), H - 1))
        if x0 > x1 or y0 > y1:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(d) < 1e-12:
            continue
        l0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
        l1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
        l2 = 1 - l0 - l1
        binnen = (l0 >= -1e-4) & (l1 >= -1e-4) & (l2 >= -1e-4)
        if not binnen.any():
            continue
        iz = l0 / z[0] + l1 / z[1] + l2 / z[2]          # perspectief-correcte diepte
        diepte = 1.0 / np.maximum(iz, 1e-9)
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        zicht = binnen & (diepte < sub - 1e-4)
        if not zicht.any():
            continue
        simg = img[y0:y1 + 1, x0:x1 + 1]
        if A[i] >= 0.99:
            sub[zicht] = diepte[zicht]
            simg[zicht] = kleur[i]
        else:
            simg[zicht] = simg[zicht] * (1 - A[i]) + kleur[i] * A[i]
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--glb", default=str(ROOT / "output" / "sterkamp_ruw.glb"))
    ap.add_argument("--camera", default="vogel", help="komma-gescheiden standpunten, of 'oog=x,y,z doel=x,y,z fov=40'")
    ap.add_argument("--map", default=str(ROOT / "output" / "render"))
    ap.add_argument("--alleen", help="alleen nodes met deze prefixen (komma-gescheiden)")
    ap.add_argument("--zonder", default="S01_Dennen", help="nodes met deze prefixen weglaten (standaard de dennen)")
    ap.add_argument("--zonder-dak", action="store_true", help="ook alle daken weglaten (S05_)")
    ap.add_argument("--breed", type=int, default=1400)
    args = ap.parse_args()
    zonder = [z for z in (args.zonder or "").split(",") if z]
    if args.zonder_dak:
        zonder.append("S05_")
    V, F, C, A = laad(args.glb, args.alleen.split(",") if args.alleen else None, zonder)
    uit = Path(args.map)
    uit.mkdir(parents=True, exist_ok=True)
    if "oog=" in args.camera:
        kv = dict(p.split("=") for p in args.camera.split())
        cams = {"eigen": (tuple(map(float, kv["oog"].split(","))), tuple(map(float, kv["doel"].split(","))),
                          float(kv.get("fov", 40)))}
    else:
        cams = {c: STANDPUNTEN[c] for c in args.camera.split(",")}
    for naam, (oog, doel, fov) in cams.items():
        im = render(V, F, C, A, oog, doel, fov, W=args.breed, H=int(args.breed * 9 / 14))
        pad = uit / f"{naam}.png"
        im.save(pad)
        print(pad)


if __name__ == "__main__":
    main()
