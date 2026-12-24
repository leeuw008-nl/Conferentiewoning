"""
Gedeelde kern voor het 3D-model Conferentiewoning Sterkamp (latere situatie, nr. 115).

Elke bouwstap is een module scripts/stappen/sNN_<naam>.py met:
    STAP = "07"; TITEL = "Veranda"
    def bouw(m: kern.Model) -> None
De module werkt in INTERNE coordinaten (Z omhoog, zie afspraken/afspraken.json) en voegt onderdelen
toe via m.add(...) / m.deur(...) / m.ruimte(...). Per detailnummer uit de spreadsheet meldt de module
m.detail(nr, status, toelichting); aannames gaan via m.aanname(...). bouw.py schrijft het GLB en
de rapporten (rapporten/sNN.json).

Overgenomen uit het Ommerschans-project: materialen met procedurele texturen en metrische UV,
deuren als eigen node met de oorsprong in het scharnier, extras in het GLB, TANGENT-attributen,
compacteren van het GLB.
"""
from __future__ import annotations

import json
import math
import struct
from pathlib import Path

import numpy as np
import trimesh
from shapely.geometry import Point, Polygon, box

ROOT = Path(__file__).resolve().parent.parent
A = json.loads((ROOT / "afspraken" / "afspraken.json").read_text())
SPARINGEN_PAD = ROOT / "data" / "sparingen.json"

BX, BY = A["hoofdvolume"]["buitenwerk"]           # 13.37 x 7.86
T_GEVEL = A["hoofdvolume"]["buitenwand_dikte"]    # 0.10
T_BINNEN = A["hoofdvolume"]["binnenwand_dikte"]   # 0.08
Z_GEVEL_ONDER = A["hoofdvolume"]["gevel_onderkant"]
PEIL = A["peilen"]
ANKER = A["assenstelsel"]["anker"]

# ---------------------------------------------------------------------------------------------
# Materialen (sRGB 0..1, alpha optioneel). Kleuren uit afspraken.json; hier alleen aanvullingen.
# ---------------------------------------------------------------------------------------------
MATERIALEN = {k: tuple(v) for k, v in A["kleuren_srgb"].items() if not k.startswith("_") and isinstance(v, list)}
MATERIALEN.update({
    "binnenkant_gevel": MATERIALEN["binnenwand"],
    "dagkant": MATERIALEN["kozijn"],
    "placeholder_dak": (0.50, 0.51, 0.52),
    "boomstam": (0.36, 0.25, 0.18),
    "dennenkroon": (0.16, 0.26, 0.14),
})
TEXTUUR = {   # materiaal -> (kleurtextuur, normal map); tegelmaat in textures.TEGEL_M
    "gras": ("gras", "gras_n"),
    "bosgrond": ("bosgrond", "bosgrond_n"),
    "plint": ("baksteen", "baksteen_n"),
    "schoorsteen": ("baksteen", "baksteen_n"),
    "vloerhout": ("hout", "hout_n"),
    "verandahout": ("hout", "hout_n"),
    "boomstam": ("balkhout", None),
}
UV_KWARTSLAG = {"vloerhout", "verandahout"}      # planken horizontaal i.p.v. verticaal
TINT = {   # sRGB-tint over de textuur (wit = textuur zelf); plint: geverfde baksteen, gemiddeld = kleuren_srgb.plint
    "gras": (1.0, 1.0, 1.0), "bosgrond": (1.0, 1.0, 1.0),
    "plint": (0.436, 0.600, 0.653), "schoorsteen": (0.42, 0.511, 0.554),
    "vloerhout": (0.72, 0.56, 0.40), "verandahout": (0.66, 0.53, 0.40),
    "boomstam": (0.48, 0.34, 0.25),
}
_MAT_CACHE: dict = {}
_IMG_CACHE: dict = {}

# interne Z-op coordinaten -> glTF Y-op (rotatie; de translatie naar het anker volgt apart)
R_INTERN_NAAR_GLTF = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float)


def naar_gltf(p) -> np.ndarray:
    """Intern punt (x, y, z) -> glTF (X, Y, Z)."""
    x, y, z = p
    return np.array([x - ANKER["x"], z - ANKER["z"], -(y - ANKER["y"])])


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _image(name):
    from PIL import Image
    if name not in _IMG_CACHE:
        pad = ROOT / "data" / "texturen" / f"{name}.jpg"
        if not pad.exists():
            raise FileNotFoundError(f"{pad} ontbreekt: draai eerst .venv/bin/python scripts/textures.py")
        _IMG_CACHE[name] = Image.open(pad)
        _IMG_CACHE[name].load()
    return _IMG_CACHE[name]


def material(name: str, double_sided=False):
    key = (name, double_sided)
    if key in _MAT_CACHE:
        return _MAT_CACHE[key]
    if name not in MATERIALEN:
        raise KeyError(f"materiaal '{name}' bestaat niet; voeg het toe in kern.MATERIALEN (of afspraken.json)")
    rgb = MATERIALEN[name]
    alpha = rgb[3] if len(rgb) > 3 else 1.0
    extra = {"alphaMode": "BLEND"} if alpha < 1 else {}
    if name in TEXTUUR:
        tex, nrm = TEXTUUR[name]
        lin = [srgb_to_linear(c) for c in TINT.get(name, (1, 1, 1))]
        extra["baseColorTexture"] = _image(tex)
        if nrm:
            extra["normalTexture"] = _image(nrm)
    else:
        lin = [srgb_to_linear(c) for c in rgb[:3]]
    m = trimesh.visual.material.PBRMaterial(
        name=name, baseColorFactor=[*lin, alpha], metallicFactor=0.0,
        roughnessFactor=0.15 if alpha < 1 else 0.9, doubleSided=double_sided, **extra)
    _MAT_CACHE[key] = m
    return m


def metric_uv(m: trimesh.Trimesh, tile) -> np.ndarray:
    """UV per hoekpunt (mesh 'unmerged', Z omhoog): projectie op het vlak van elke driehoek;
    u = horizontaal in het vlak, v = 'omhoog' in het vlak."""
    fn = m.face_normals
    z = np.array([0.0, 0.0, 1.0])
    t = np.cross(z, fn)
    flat = np.linalg.norm(t, axis=1) < 1e-3
    t[flat] = [1.0, 0.0, 0.0]
    t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]
    b = np.cross(fn, t)
    b[flat] = [0.0, 1.0, 0.0]
    b /= np.maximum(np.linalg.norm(b, axis=1), 1e-9)[:, None]
    V = m.vertices[m.faces]
    u = np.einsum("fkj,fj->fk", V, t) / tile[0]
    v = np.einsum("fkj,fj->fk", V, b) / tile[1]
    return np.stack([u.reshape(-1), v.reshape(-1)], 1)


# ---------------------------------------------------------------------------------------------
# Maaiveld
# ---------------------------------------------------------------------------------------------
Y_ERKER = 12.09


def maaiveld_z(x, y):
    """Maaiveld (z t.o.v. P) volgens afspraken: helling van voor naar achter, vlak in x-richting."""
    y = np.asarray(y, float)
    z = np.where(y < 0, PEIL["maaiveld_voorgevel"] + 0.02 * np.abs(y),
                 PEIL["maaiveld_voorgevel"] - 0.0579 * np.clip(y, 0, Y_ERKER))
    return np.where(y > Y_ERKER, z - 0.04 * (y - Y_ERKER), z) + 0 * np.asarray(x, float)


# ---------------------------------------------------------------------------------------------
# Geometriehulpen (intern, Z omhoog)
# ---------------------------------------------------------------------------------------------
def extrude(geom, z0: float, z1: float) -> trimesh.Trimesh | None:
    """Shapely (Multi)Polygon -> prisma van z0 tot z1."""
    parts = []
    for p in getattr(geom, "geoms", [geom]):
        if p.is_empty or p.area < 1e-8:
            continue
        mm = trimesh.creation.extrude_polygon(p, z1 - z0)
        mm.apply_translation((0, 0, z0))
        parts.append(mm)
    return trimesh.util.concatenate(parts) if parts else None


def blok(x0, x1, y0, y1, z0, z1) -> trimesh.Trimesh:
    return extrude(box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), min(z0, z1), max(z0, z1))


def verschil(mesh: trimesh.Trimesh, snijders: list) -> trimesh.Trimesh:
    snijders = [s for s in snijders if s is not None]
    if not snijders:
        return mesh
    # NIET de snijders samenvoegen tot een mesh: overlappende snijders geven dan een fout resultaat
    # (losse vlakken binnen de opening). Eerst de snijders verenigen, dan in een keer aftrekken.
    if len(snijders) > 1:
        snijder = trimesh.boolean.union(snijders, engine="manifold")
    else:
        snijder = snijders[0]
    return trimesh.boolean.difference([mesh, snijder], engine="manifold")


def footprint_hoofd() -> Polygon:
    return box(0, 0, BX, BY)


def footprint_uitbouw() -> Polygon:
    u = A["uitbouw"]
    return box(u["x"][0], BY, u["x"][1], u["y"][1]).union(Polygon(u["erker_buitenkant"]).convex_hull)


def footprint_totaal() -> Polygon:
    return footprint_hoofd().union(footprint_uitbouw())


def binnencontour() -> Polygon:
    return footprint_totaal().buffer(-T_GEVEL, join_style=2)


# ---- gevels en sparingen ----
def gevels() -> dict:
    """gevelnaam -> dict(o=startpunt (x,y), u=richting langs de gevel (eenheid), n=buitennormaal, lengte).
    Positie langs de gevel ('van'/'tot' in sparingen.json) is voor voor/achter de x-coordinaat, voor
    links/rechts de y-coordinaat, voor erker_<i> de afstand vanaf het eerste hoekpunt van die zijde."""
    g = {
        "voor": dict(o=(0.0, 0.0), u=(1.0, 0.0), n=(0.0, -1.0), lengte=BX, as_="x"),
        "achter": dict(o=(0.0, BY), u=(1.0, 0.0), n=(0.0, 1.0), lengte=BX, as_="x"),
        "links": dict(o=(0.0, 0.0), u=(0.0, 1.0), n=(-1.0, 0.0), lengte=BY, as_="y"),
        "rechts": dict(o=(BX, 0.0), u=(0.0, 1.0), n=(1.0, 0.0), lengte=BY, as_="y"),
    }
    pts = A["uitbouw"]["erker_buitenkant"]
    for i in range(len(pts) - 1):
        a, b = np.array(pts[i]), np.array(pts[i + 1])
        d = b - a
        L = float(np.linalg.norm(d))
        u = d / L
        n = np.array([u[1], -u[0]])
        mid = (a + b) / 2
        if footprint_uitbouw().contains(Point(*(mid + 0.05 * n))):
            n = -n                                    # normaal moet naar buiten wijzen
        g[f"erker_{i}"] = dict(o=tuple(a), u=tuple(u), n=tuple(n), lengte=L, as_="s")
    return g


def laad_sparingen() -> list:
    if not SPARINGEN_PAD.exists():
        return []
    return json.loads(SPARINGEN_PAD.read_text())["sparingen"]


def sparing_snijder(s: dict, diepte: float = 0.6) -> trimesh.Trimesh:
    """Doos die de sparing door de gevel snijdt (iets dieper dan de wand)."""
    g = gevels()[s["gevel"]]
    o, u, n = np.array(g["o"]), np.array(g["u"]), np.array(g["n"])
    if g["as_"] == "x":
        s0, s1 = s["van"] - o[0], s["tot"] - o[0]
    elif g["as_"] == "y":
        s0, s1 = s["van"] - o[1], s["tot"] - o[1]
    else:
        s0, s1 = s["van"], s["tot"]
    p0 = o + u * s0 - n * diepte / 2 - n * T_GEVEL / 2
    rect = Polygon([p0, p0 + u * (s1 - s0), p0 + u * (s1 - s0) + n * (diepte + T_GEVEL),
                    p0 + n * (diepte + T_GEVEL)])
    return extrude(rect.buffer(0), s["onderkant"], s["bovenkant"])


def sparing_frame(s: dict):
    """(linksonder-buitenkant punt (x,y,z), u, n, breedte, hoogte) van een sparing, voor kozijnen."""
    g = gevels()[s["gevel"]]
    o, u, n = np.array(g["o"]), np.array(g["u"]), np.array(g["n"])
    if g["as_"] == "x":
        s0 = s["van"] - o[0]
    elif g["as_"] == "y":
        s0 = s["van"] - o[1]
    else:
        s0 = s["van"]
    p = o + u * s0
    return (p[0], p[1], s["onderkant"]), u, n, s["tot"] - s["van"], s["bovenkant"] - s["onderkant"]


# ---- daken ----
def convex_schilddak(footprint: Polygon, z_rand: float, tan: float, z_top: float, z_onder: float,
                     zonder_helling=None) -> trimesh.Trimesh:
    """Massief schilddak boven een CONVEXE footprint: elk vlak stijgt met 'tan' vanaf de rand (z_rand),
    afgetopt op z_top, onderkant vlak op z_onder. zonder_helling(a, b) -> True: die rand krijgt geen dakvlak."""
    from scipy.spatial import HalfspaceIntersection
    poly = footprint if footprint.exterior.is_ccw else Polygon(list(footprint.exterior.coords)[::-1])
    c = np.array(poly.exterior.coords)[:-1]
    hs = []
    for i in range(len(c)):
        a, b = c[i], c[(i + 1) % len(c)]
        d = (b - a) / np.linalg.norm(b - a)
        n = np.array([-d[1], d[0]])                    # naar binnen (ccw)
        hs.append([-n[0], -n[1], 0.0, float(n @ a)])  # binnen de footprint
        if not (zonder_helling and zonder_helling(a, b)):
            hs.append([-tan * n[0], -tan * n[1], 1.0, -(z_rand - tan * float(n @ a))])
    hs.append([0, 0, 1.0, -z_top])
    hs.append([0, 0, -1.0, z_onder])
    cen = np.array(poly.representative_point().coords[0])
    hi = HalfspaceIntersection(np.array(hs), np.array([cen[0], cen[1], (z_rand + z_onder) / 2]))
    return trimesh.convex.convex_hull(hi.intersections)


# ---------------------------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------------------------
ROOT_NODE = "Sterkamp"


def _groep_van(name: str) -> str:
    if name.startswith("Ruimte_"):
        return "Interieur"
    if name.startswith("S"):
        try:
            nr = int(name[1:3])
        except ValueError:
            return "Gebouw"
        if nr == 1:
            return "Terrein"
        if nr >= 12:
            return "Interieur"
    return "Gebouw"


class Model:
    def __init__(self):
        self.scene = trimesh.Scene()
        self.node_extras: dict = {}
        self.rapporten: dict = {}
        self.stap = None
        self.sparingen = laad_sparingen()

    # -- stappen en rapportage --
    def begin_stap(self, stap: str, titel: str):
        self.stap = stap
        self.rapporten[stap] = {"stap": stap, "titel": titel, "details": {}, "aannames": [], "onderdelen": [],
                                "driehoeken": 0}

    def detail(self, nr: int, status: str, toelichting: str = ""):
        """status: 'gebouwd' | 'deels' | 'aanname' | 'niet' (bewust niet gebouwd) | 'andere stap'."""
        assert status in ("gebouwd", "deels", "aanname", "niet", "andere stap"), status
        self.rapporten[self.stap]["details"][str(nr)] = {"status": status, "toelichting": toelichting}

    def aanname(self, tekst: str, details: tuple = ()):
        self.rapporten[self.stap]["aannames"].append({"tekst": tekst, "details": list(details)})

    # -- geometrie toevoegen --
    def _groep(self, name: str) -> str:
        grp = _groep_van(name)
        if ROOT_NODE not in self.scene.graph.nodes:
            self.scene.graph.update(frame_from=self.scene.graph.base_frame, frame_to=ROOT_NODE, matrix=np.eye(4))
        if grp not in self.scene.graph.nodes:
            self.scene.graph.update(frame_from=ROOT_NODE, frame_to=grp, matrix=np.eye(4))
        return grp

    def add(self, mesh, name: str, mat: str, double_sided=False, pivot=None, extras: dict | None = None):
        """Voeg een mesh (intern, Z omhoog) toe als node 'name'. pivot = intern punt dat de oorsprong van de
        node wordt (bijv. scharnier van een deur); anders ligt de oorsprong in het anker."""
        if mesh is None or len(mesh.faces) == 0:
            return
        if self.stap and not name.startswith(f"S{self.stap}_") and not name.startswith("Ruimte_"):
            raise ValueError(f"node '{name}' moet beginnen met S{self.stap}_ (afspraak naamgeving)")
        if name in self.scene.graph.nodes:
            raise ValueError(f"node '{name}' bestaat al")
        import textures as tx
        m = mesh.copy()
        m.update_faces(m.nondegenerate_faces(height=1e-7))
        m.remove_unreferenced_vertices()
        p = np.zeros(3) if pivot is None else np.asarray(pivot, float)
        m.apply_translation(-p)
        m.unmerge_vertices()
        uv = None
        if mat in TEXTUUR:
            tegel = tx.TEGEL_M[TEXTUUR[mat][0]]
            if mat in UV_KWARTSLAG:
                uv = metric_uv(m, tegel[::-1])[:, ::-1]
            else:
                uv = metric_uv(m, tegel)
        m.apply_transform(R_INTERN_NAAR_GLTF)
        m.vertex_normals = np.repeat(np.round(m.face_normals, 5), 3, axis=0)
        if uv is not None:
            uv = np.round(uv, 5)
        m.visual = trimesh.visual.TextureVisuals(uv=uv, material=material(mat, double_sided))
        T = np.eye(4)
        T[:3, 3] = naar_gltf(p)
        self.scene.add_geometry(m, node_name=name, geom_name=name, parent_node_name=self._groep(name), transform=T)
        if extras:
            self.node_extras[name] = extras
        if self.stap:
            self.rapporten[self.stap]["onderdelen"].append(name)
            self.rapporten[self.stap]["driehoeken"] += len(m.faces)

    def deur(self, mesh, name: str, mat: str, scharnier, blad_richting, open_naar, breedte, hoogte):
        """Deurvleugel als eigen node, oorsprong in het scharnier (intern punt, z = onderkant).
        blad_richting: horizontale eenheidsvector van scharnier naar de slagkant (intern);
        open_naar: horizontale richting waarin het blad opendraait (intern)."""
        def r(v):
            v = np.asarray(v, float)
            return [round(v[0], 4), 0.0, round(-v[1], 4)]
        h = naar_gltf(scharnier)
        self.add(mesh, name, mat, pivot=scharnier, extras={
            "type": "deur", "scharnier": [round(float(c), 3) for c in h],
            "blad_richting": r(blad_richting), "open_naar": r(open_naar),
            "breedte": round(float(breedte), 3), "hoogte": round(float(hoogte), 3),
            "toelichting": "draai om de verticale as door de node-oorsprong (scharnier); openen = 90 graden zodat "
                           "blad_richting naar open_naar draait"})

    def ruimte(self, name: str, naam: str, functie: str, vloer: Polygon, bron: str = ""):
        """Lege node voor een ruimte, met extras (vloerpolygoon in glTF X/Z)."""
        assert name.startswith("Ruimte_")
        grp = self._groep(name)
        c = np.array(vloer.centroid.coords[0])
        T = np.eye(4)
        T[:3, 3] = naar_gltf((c[0], c[1], 0.0))
        self.scene.graph.update(frame_from=grp, frame_to=name, matrix=T)
        self.node_extras[name] = {
            "type": "ruimte", "naam": naam, "functie": functie, "oppervlak_m2": round(vloer.area, 2), "bron": bron,
            "vloer_gltf_xz": [[round(x - ANKER["x"], 3), round(-(y - ANKER["y"]), 3)]
                              for x, y in list(vloer.exterior.coords)[:-1]]}

    def snijders(self, gevelnamen) -> list:
        return [sparing_snijder(s) for s in self.sparingen if s["gevel"] in gevelnamen]

    def driehoeken(self) -> int:
        return sum(len(g.faces) for g in self.scene.geometry.values())


# ---------------------------------------------------------------------------------------------
# GLB-nabewerking (uit het Ommerschans-project)
# ---------------------------------------------------------------------------------------------
def _lees_glb(pad: Path):
    data = pad.read_bytes()
    magic, version, _ = struct.unpack_from("<III", data, 0)
    jlen, jtype = struct.unpack_from("<II", data, 12)
    j = json.loads(data[20:20 + jlen])
    blen, btype = struct.unpack_from("<II", data, 20 + jlen)
    return magic, version, jtype, btype, j, bytes(data[28 + jlen:28 + jlen + blen])


def _schrijf_glb(pad: Path, magic, version, jtype, btype, j, binbuf):
    binbuf = bytearray(binbuf)
    while len(binbuf) % 4:
        binbuf.append(0)
    j["buffers"][0]["byteLength"] = len(binbuf)
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    out = struct.pack("<III", magic, version, 12 + 8 + len(js) + 8 + len(binbuf))
    out += struct.pack("<II", len(js), jtype) + js + struct.pack("<II", len(binbuf), btype) + bytes(binbuf)
    pad.write_bytes(out)


def inject_extras(pad: Path, extras: dict, node_extras: dict):
    magic, version, jtype, btype, j, binbuf = _lees_glb(pad)
    j.setdefault("asset", {})["extras"] = extras
    for node in j.get("nodes", []):
        if node.get("name") in node_extras:
            node["extras"] = node_extras[node["name"]]
    for mesh in j.get("meshes", []):
        for prim in mesh["primitives"]:
            for acc in prim["attributes"].values():
                j["bufferViews"][j["accessors"][acc]["bufferView"]]["target"] = 34962
            if "indices" in prim:
                j["bufferViews"][j["accessors"][prim["indices"]]["bufferView"]]["target"] = 34963
    j["asset"]["generator"] = "Sterkamp reconstructie (scripts/bouw.py, trimesh)"
    _schrijf_glb(pad, magic, version, jtype, btype, j, binbuf)


def add_tangents(pad: Path):
    """TANGENT-attributen voor primitieven met een normal map (glTF-conform, w = handigheid)."""
    magic, version, jtype, btype, j, src = _lees_glb(pad)
    binbuf = bytearray(src)

    def read(acc_i):
        acc = j["accessors"][acc_i]
        bv = j["bufferViews"][acc["bufferView"]]
        ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[acc["type"]]
        dt = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[acc["componentType"]]
        off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
        arr = np.frombuffer(src, dtype=dt, count=acc["count"] * ncomp, offset=off)
        return arr.reshape(acc["count"], ncomp) if ncomp > 1 else arr

    nmapped = {i for i, m in enumerate(j.get("materials", [])) if "normalTexture" in m}
    for mesh in j.get("meshes", []):
        for prim in mesh["primitives"]:
            if prim.get("material") not in nmapped or "TEXCOORD_0" not in prim["attributes"]:
                continue
            P = read(prim["attributes"]["POSITION"]).astype(float)
            N = read(prim["attributes"]["NORMAL"]).astype(float)
            UV = read(prim["attributes"]["TEXCOORD_0"]).astype(float)
            F = read(prim["indices"]).reshape(-1, 3) if "indices" in prim else np.arange(len(P)).reshape(-1, 3)
            tan = np.zeros((len(P), 3))
            bit = np.zeros((len(P), 3))
            p0, p1, p2 = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
            w0, w1, w2 = UV[F[:, 0]], UV[F[:, 1]], UV[F[:, 2]]
            e1, e2 = p1 - p0, p2 - p0
            d1, d2 = w1 - w0, w2 - w0
            r = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
            r = np.where(np.abs(r) < 1e-12, 1e-12, r)
            T = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / r[:, None]
            B = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / r[:, None]
            for k in range(3):
                np.add.at(tan, F[:, k], T)
                np.add.at(bit, F[:, k], B)
            tan = tan - N * np.sum(N * tan, 1)[:, None]
            tl = np.linalg.norm(tan, axis=1)
            fallback = np.cross(N, [0.0, 1.0, 0.0])
            tan = np.where(tl[:, None] > 1e-9, tan / np.maximum(tl, 1e-9)[:, None], fallback)
            w = np.where(np.sum(np.cross(N, tan) * bit, 1) < 0, -1.0, 1.0)
            out = np.column_stack([np.round(tan, 5), w]).astype(np.float32).tobytes()
            while len(binbuf) % 4:
                binbuf.append(0)
            j["bufferViews"].append({"buffer": 0, "byteOffset": len(binbuf), "byteLength": len(out), "target": 34962})
            binbuf.extend(out)
            j["accessors"].append({"bufferView": len(j["bufferViews"]) - 1, "componentType": 5126,
                                   "count": len(P), "type": "VEC4"})
            prim["attributes"]["TANGENT"] = len(j["accessors"]) - 1
    _schrijf_glb(pad, magic, version, jtype, btype, j, binbuf)


def compact_glb(pad: Path):
    """Dubbele afbeeldingen/texturen samenvoegen en ongebruikte bufferViews uit de buffer halen."""
    import hashlib
    magic, version, jtype, btype, j, src = _lees_glb(pad)

    def bv_bytes(i):
        bv = j["bufferViews"][i]
        o = bv.get("byteOffset", 0)
        return src[o:o + bv["byteLength"]]

    img_map, seen = {}, {}
    for i, im in enumerate(j.get("images", [])):
        img_map[i] = seen.setdefault(hashlib.sha1(bv_bytes(im["bufferView"])).hexdigest(), i)
    tex_map, tseen = {}, {}
    for i, t in enumerate(j.get("textures", [])):
        tex_map[i] = tseen.setdefault((img_map.get(t.get("source")), t.get("sampler")), i)
    keep_img = sorted(set(img_map.values()))
    keep_tex = sorted(set(tex_map.values()))
    img_new = {old: new for new, old in enumerate(keep_img)}
    tex_new = {old: new for new, old in enumerate(keep_tex)}
    if "textures" in j:
        j["textures"] = [dict(j["textures"][i], source=img_new[img_map[j["textures"][i]["source"]]]) for i in keep_tex]
        j["images"] = [j["images"][i] for i in keep_img]

    def fix_tex(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k.endswith("Texture") and isinstance(v, dict) and "index" in v:
                    v["index"] = tex_new[tex_map[v["index"]]]
                else:
                    fix_tex(v)
        elif isinstance(obj, list):
            for v in obj:
                fix_tex(v)
    fix_tex(j.get("materials", []))

    used = sorted({a["bufferView"] for a in j["accessors"] if "bufferView" in a}
                  | {im["bufferView"] for im in j.get("images", [])})
    newbuf = bytearray()
    bv_new, views = {}, []
    for i in used:
        while len(newbuf) % 4:
            newbuf.append(0)
        bv = dict(j["bufferViews"][i])
        b = bv_bytes(i)
        bv["byteOffset"] = len(newbuf)
        newbuf.extend(b)
        bv_new[i] = len(views)
        views.append(bv)
    j["bufferViews"] = views
    for a in j["accessors"]:
        if "bufferView" in a:
            a["bufferView"] = bv_new[a["bufferView"]]
    for im in j.get("images", []):
        im["bufferView"] = bv_new[im["bufferView"]]
    _schrijf_glb(pad, magic, version, jtype, btype, j, newbuf)


def wand_delen(mesh: trimesh.Trimesh, z_onder: float, z_boven: float) -> dict:
    """Splits een gevelwand in buitenkant ('gevel'), binnenkant ('binnenkant_gevel') en dagkanten van
    sparingen ('dagkant'), op basis van de plek net voor elk vlak."""
    from shapely import contains_xy
    c = mesh.triangles_center
    n = mesh.face_normals
    q = c + 0.03 * n
    binnen = contains_xy(binnencontour(), q[:, 0], q[:, 1])
    buiten = ~contains_xy(footprint_totaal(), q[:, 0], q[:, 1])
    horiz = np.abs(n[:, 2]) > 0.9
    rand = horiz & ((np.abs(c[:, 2] - z_onder) < 1e-4) | (np.abs(c[:, 2] - z_boven) < 1e-4))
    soort = np.where(rand, 0, np.where(horiz, 2, np.where(binnen, 1, np.where(buiten, 0, 2))))
    uit = {}
    for k, mat in ((0, "gevel"), (1, "binnenkant_gevel"), (2, "dagkant")):
        idx = np.where(soort == k)[0]
        if len(idx):
            uit[mat] = mesh.submesh([idx], append=True)
    return uit
