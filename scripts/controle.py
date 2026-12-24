"""
Controle-overlays: het model (output/sterkamp_ruw.glb) als rode lijnen over de bouwtekeningen.

Per aanzicht wordt het model in interne coordinaten teruggerekend en met de bronregistratie
(afspraken.json) op de scan gelegd:
  plattegronden : doorsnede op z = 1,2 m (door de ramen) -> rode lijnen
  gevels        : randen (knik > 25 graden en open randen) van de onderdelen aan die kant

Uitvoer: output/controle/<aanzicht>.jpg

Gebruik:
  .venv/bin/python scripts/controle.py                   # alle aanzichten
  .venv/bin/python scripts/controle.py p1_voor p2_plan   # selectie
  .venv/bin/python scripts/controle.py --alleen S09_      # alleen nodes met deze prefix (komma-gescheiden)
  .venv/bin/python scripts/controle.py --glb output/s07/sterkamp.glb --map output/s07/controle
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kern  # noqa: E402

ROOT = kern.ROOT
P1 = ROOT / "bronnen" / "p1_plan_hut46_sterkamp_mei1933.jpg"
P2 = ROOT / "bronnen" / "p2_conferentiewoning_nr115_plattegrond_gevel_1-100.png"

# aanzicht -> (bron, uitsnede (x0,y0,x1,y1), soort, projectie intern(x,y,z)->(px,py), filter op intern punt)
AANZICHTEN = {
    "p1_voor": (P1, (380, 1780, 2100, 2500), "gevel",
                lambda x, y, z: (444 + x * 118.55, 2400 - z * 118.3), lambda x, y, z: y < 0.6),
    "p1_achter": (P1, (380, 2580, 2100, 3260), "gevel",
                  lambda x, y, z: (447 + (13.37 - x) * 118.25, 3172 - z * 118.3), lambda x, y, z: y > 7.3),
    "p1_links": (P1, (2380, 1800, 3720, 2480), "gevel",
                 lambda x, y, z: (2524.5 + (7.86 - y) * 120.2, 2402 - z * 118.3), lambda x, y, z: x < 0.6),
    "p1_rechts": (P1, (2360, 840, 3720, 1520), "gevel",
                  lambda x, y, z: (2699.8 + y * 119.8, 1425 - z * 118.3), lambda x, y, z: x > 12.8),
    "p2_rechts": (P2, (300, 420, 2250, 1260), "gevel",
                  lambda x, y, z: (602.4 + y * 118.96, 1082 - z * 118.7), lambda x, y, z: (x > 12.8) | (y > 7.8)),
    "p1_plan": (P1, (380, 480, 2100, 1720), "plan",
                lambda x, y, z: (447 + x * 118.4, 1492 - y * 120.6), None),
    "p2_plan": (P2, (300, 1380, 2250, 3200), "plan",
                lambda x, y, z: (608.5 + y * 118.7, 1497.6 + x * 118.7), None),
}
ZONDER = ("S01_",)          # terrein en bomen niet tekenen


def laad_model(alleen=None, glb=None):
    sc = trimesh.load(glb or (ROOT / "output" / "sterkamp_ruw.glb"), force="scene")
    inv = np.linalg.inv(kern.R_INTERN_NAAR_GLTF)
    delen = []
    for node in sc.graph.nodes_geometry:
        T, gname = sc.graph[node]
        if node.startswith(ZONDER) or (alleen and not node.startswith(tuple(alleen))):
            continue
        m = sc.geometry[gname].copy()
        m.apply_transform(T)
        m.apply_transform(inv)                                   # glTF -> intern (zonder anker)
        m.apply_translation((kern.ANKER["x"], kern.ANKER["y"], kern.ANKER["z"]))
        m.merge_vertices()
        delen.append((node, m))
    return delen


def randen(m: trimesh.Trimesh, hoek_gr=25.0):
    ad = m.face_adjacency_angles
    e = m.face_adjacency_edges[ad > np.radians(hoek_gr)]
    open_ = trimesh.grouping.group_rows(m.edges_sorted, require_count=1)
    e = np.vstack([e, m.edges_sorted[open_]]) if len(open_) else e
    return m.vertices[e]                                         # (E, 2, 3)


def teken(naam, delen, uit_dir):
    bron, (x0, y0, x1, y1), soort, proj, filt = AANZICHTEN[naam]
    im = Image.open(bron).convert("RGB").crop((x0, y0, x1, y1))
    im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), 0.35)
    d = ImageDraw.Draw(im, "RGBA")
    n = 0
    for node, m in delen:
        if soort == "plan":
            sec = m.section(plane_origin=(0, 0, 1.2), plane_normal=(0, 0, 1))
            if sec is None:
                continue
            for ent in sec.entities:
                pts = sec.vertices[ent.points]
                for a, b in zip(pts[:-1], pts[1:]):
                    pa, pb = proj(*a), proj(*b)
                    d.line([(pa[0] - x0, pa[1] - y0), (pb[0] - x0, pb[1] - y0)], fill=(230, 0, 0, 220), width=2)
                    n += 1
        else:
            dak = "Dak" in node or "Schoorsteen" in node
            E = randen(m, 5.0 if dak else 25.0)
            for a, b in E:
                if not dak and not (filt(*a) and filt(*b)):
                    continue
                pa, pb = proj(*a), proj(*b)
                kleur = (0, 90, 230, 200) if dak else (230, 0, 0, 220)
                d.line([(pa[0] - x0, pa[1] - y0), (pb[0] - x0, pb[1] - y0)], fill=kleur, width=2)
                n += 1
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    d.text((10, 8), f"{naam}: model (rood; dak/schoorsteen blauw) over de bron", fill=(0, 0, 0), font=f)
    pad = uit_dir / f"{naam}.jpg"
    im.save(pad, quality=88)
    return pad, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("aanzichten", nargs="*")
    ap.add_argument("--alleen", help="komma-gescheiden node-prefixen, bijv. S02_,S09_")
    ap.add_argument("--glb", help="ander GLB (standaard output/sterkamp_ruw.glb)")
    ap.add_argument("--map", help="uitvoermap (standaard output/controle)")
    args = ap.parse_args()
    delen = laad_model(args.alleen.split(",") if args.alleen else None, args.glb)
    uit_dir = Path(args.map) if args.map else ROOT / "output" / "controle"
    uit_dir.mkdir(parents=True, exist_ok=True)
    for naam in args.aanzichten or AANZICHTEN:
        pad, n = teken(naam, delen, uit_dir)
        print(f"{pad}  ({n} lijnen)")


if __name__ == "__main__":
    main()
