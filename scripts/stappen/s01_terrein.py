"""Stap 01 - Ligging en terrein: tijdelijk ankerpunt (zie afspraken), aflopend maaiveld met een
grasveld rond het huis en bosgrond daarbuiten, en een dennenbos (lichte geometrie).

Bron: p2 gevel (maaiveld -0,55 voor, -1,25 bij de erker), foto's p3-p5 (grasveld in een dennenbos).
"""
import numpy as np
import trimesh
from shapely.geometry import Point, Polygon, box

import kern

STAP = "01"
TITEL = "Ligging en terrein"

RNG = np.random.default_rng(46)
MIDDEN = np.array([6.7, 6.0])
STRAAL = 45.0          # terrein tot ca. 45 m rond het huis
CEL = 1.5


def _ruis(xy, schaal, rng_seed):
    """Gladde ruis via een paar sinusgolven (deterministisch)."""
    r = np.random.default_rng(rng_seed)
    v = np.zeros(len(xy))
    for _ in range(6):
        k = r.normal(0, 1, 2)
        k = k / np.linalg.norm(k) * r.uniform(0.6, 1.4) / schaal
        v += np.sin(xy @ k + r.uniform(0, 2 * np.pi))
    return v / 6


def _hoogte(xy, fp):
    """Maaiveld volgens de afspraken, met lichte glooiing in de bosgrond (vanaf 12 m van het huis)."""
    d = np.array([fp.distance(Point(p)) for p in xy])
    w = np.clip((d - 12.0) / 10.0, 0, 1)
    return kern.maaiveld_z(xy[:, 0], xy[:, 1]) + w * 0.35 * _ruis(xy, 9.0, 7)


def _grasveld(fp) -> Polygon:
    """Gladde, wat grillige rand van het grasveld: ca. 11 m rond het huis, achter dichterbij (p5)."""
    ring = np.array(fp.buffer(11.0, resolution=24).exterior.coords)[:-1]
    # punten verdichten
    fijn = []
    for a, b in zip(ring, np.roll(ring, -1, axis=0)):
        k = max(1, int(np.linalg.norm(b - a) / 1.0))
        fijn += [a + (b - a) * t for t in np.arange(k) / k]
    fijn = np.array(fijn)
    c = np.array(fp.centroid.coords[0])
    r = fijn - c
    L = np.linalg.norm(r, axis=1)
    krimp = 2.5 * _ruis(fijn, 4.0, 11) - 4.0 * np.clip((fijn[:, 1] - 7.0) / 4.0, 0, 1)
    fijn = c + r * ((L + krimp) / L)[:, None]
    return Polygon(fijn).buffer(0)


def _terrein():
    """Rasterterrein, per cel exact afgesneden op de rand van het grasveld en het huis."""
    fp = kern.footprint_totaal()
    gras_poly = _grasveld(fp).difference(fp.buffer(-0.3))
    schijf = Point(*MIDDEN).buffer(STRAAL, resolution=32)
    bos_poly = schijf.difference(_grasveld(fp)).difference(fp.buffer(-0.3))
    n = int(2 * STRAAL / CEL)
    x0, y0 = MIDDEN - STRAAL
    delen = {"gras": [], "bos": []}
    for j in range(n):
        for i in range(n):
            cel = box(x0 + i * CEL, y0 + j * CEL, x0 + (i + 1) * CEL, y0 + (j + 1) * CEL)
            for naam, poly in (("gras", gras_poly), ("bos", bos_poly)):
                if not cel.intersects(poly):
                    continue
                stuk = cel if poly.contains(cel) else cel.intersection(poly)
                for g in getattr(stuk, "geoms", [stuk]):
                    if g.geom_type == "Polygon" and g.area > 1e-6:
                        delen[naam].append(g)
    uit = []
    for naam in ("gras", "bos"):
        V, F = [], []
        for g in delen[naam]:
            v, f = trimesh.creation.triangulate_polygon(g, engine="earcut")
            F.append(f + sum(len(x) for x in V))
            V.append(v)
        V = np.vstack(V)
        V3 = np.column_stack([V, _hoogte(V, fp)])
        mesh = trimesh.Trimesh(V3, np.vstack(F), process=True)
        # normalen omhoog
        flip = mesh.face_normals[:, 2] < 0
        mesh.faces[flip] = mesh.faces[flip][:, ::-1]
        uit.append(mesh)
    return uit[0], uit[1]


def _boom(x, y, z0, H, r0):
    """Grove den: rechte stam, kroon van 3-4 klompen in het bovenste derde."""
    stam = trimesh.creation.cylinder(radius=1.0, height=1.0, sections=7)
    stam.apply_translation((0, 0, 0.5))
    v = stam.vertices.copy()
    taper = 1.0 - 0.75 * v[:, 2]
    v[:, :2] *= (r0 * taper)[:, None]
    v[:, 2] *= H * 0.92
    stam = trimesh.Trimesh(v, stam.faces)
    stam.apply_translation((x, y, z0 - 0.3))
    kroon = []
    nk = RNG.integers(3, 5)
    for k in range(nk):
        b = trimesh.creation.icosphere(subdivisions=1, radius=1.0)
        s = RNG.uniform(1.6, 2.8)
        b.apply_scale((s, s * RNG.uniform(0.8, 1.2), s * RNG.uniform(0.5, 0.7)))
        b.vertices += RNG.normal(0, 0.12 * s, b.vertices.shape)
        hz = H * RNG.uniform(0.70, 0.97)
        off = RNG.normal(0, 1.1, 2)
        b.apply_translation((x + off[0], y + off[1], z0 + hz))
        kroon.append(b)
    return stam, trimesh.util.concatenate(kroon)


def _bos(fp):
    pos = []
    pogingen = 0
    while len(pos) < 170 and pogingen < 20000:
        pogingen += 1
        p = MIDDEN + RNG.uniform(-STRAAL + 3, STRAAL - 3, 2)
        if np.linalg.norm(p - MIDDEN) > STRAAL - 3:
            continue
        d = fp.distance(Point(p))
        minimaal = 7.0 if p[1] > 9.0 else 14.0          # achter het huis staat het bos dichterbij (p5)
        if d < minimaal + RNG.uniform(0, 3):
            continue
        if pos and np.min(np.linalg.norm(np.array(pos) - p, axis=1)) < 3.2:
            continue
        pos.append(p)
    stammen, kronen = [], []
    for p in pos:
        z0 = float(kern.maaiveld_z(p[0], p[1]))
        st, kr = _boom(p[0], p[1], z0, RNG.uniform(15, 22), RNG.uniform(0.16, 0.26))
        stammen.append(st)
        kronen.append(kr)
    return trimesh.util.concatenate(stammen), trimesh.util.concatenate(kronen), len(pos)


def bouw(m: kern.Model):
    fp = kern.footprint_totaal()
    gras, bos = _terrein()
    m.add(gras, "S01_Maaiveld_Gras", "gras")
    m.add(bos, "S01_Maaiveld_Bosgrond", "bosgrond")
    stammen, kronen, n = _bos(fp)
    m.add(stammen, "S01_Dennen_Stammen", "boomstam")
    m.add(kronen, "S01_Dennen_Kronen", "dennenkroon")

    m.detail(11, "gebouwd", f"open grasveld rond het huis in een dennenbos ({n} dennen, eenvoudige vorm)")
    m.detail(18, "gebouwd", "maaiveld -0,55 aan de voorgevel (p2)")
    m.detail(19, "gebouwd", "maaiveld daalt naar -1,25 bij de erker (lineair)")
    m.aanname("tijdelijk ankerpunt en noordrichting: voorgevel op het zuiden (zie afspraken)", (11,))
    m.aanname("maaiveld helt alleen van voor naar achter; buiten het grasveld lichte glooiing", (19,))
    m.aanname("bos van grove dennen, 15-22 m hoog; achter het huis dichterbij (7 m) dan voor (14 m), naar p3-p5", (11,))
