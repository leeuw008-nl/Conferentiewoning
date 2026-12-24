"""Stap 09 - Ramen: kozijnen, raamhout (vaste vleugels), roeden, glas en waterdorpels in alle raamsparingen
(data/sparingen.json), de erkerkozijnen met kalf, bovenlicht, hoekstijlen en doorlopende waterdorpel, en
eenvoudige vitrage/gordijnen achter enkele ramen.

Bronnen: p1 gevels (kozijn + raamhout dubbel getekend, roeden), p2 gevel en plattegrond (nr. 115), foto's p3/p4
(pui, grote ruiten) en p5 (kleuren, erker, roeden, gordijnen). Besluiten 21-12-2026: ramen vast, alleen deuren
draaien; pui volgens de foto's; alkoofraam vervalt; rechterzijgevel volgens p2; kleuren volgens p5.

Opbouw (afspraken -> gevelopbouw): buitenvlak kozijn 0,035 buiten het wandvlak, kozijn 0,10 diep (tot 0,065 in
de wand); raamhout terugliggend met glas en roeden; waterdorpel onder het kozijn, op het wandvlak (0 - 0,08 buiten
het wandvlak, 0,04 hoog): de gevelbekleding van stap 11 sluit aan tegen de zijkanten van de kozijnen en onder de
waterdorpels.

Lokaal stelsel per sparing: s langs de gevel (vanaf 'van'), w loodrecht op het wandvlak (+ = naar buiten),
z = hoogte (absoluut). De helpers hieronder gebruikt stap 10 ook.
"""
from __future__ import annotations

import numpy as np
import trimesh
from shapely.geometry import LineString, Polygon, box

import kern

STAP = "09"
TITEL = "Ramen"

kern.MATERIALEN.setdefault("vitrage", (0.97, 0.97, 0.94, 0.55))
kern.MATERIALEN.setdefault("gordijn", (0.82, 0.34, 0.12))          # oranje gordijn (p5)
kern.MATERIALEN.setdefault("beslag", (0.16, 0.16, 0.15))           # klinken, scharnieren

# ---------------------------------------------------------------------------------------------------------------
# Maten (m)
# ---------------------------------------------------------------------------------------------------------------
W_BUITEN = 0.035          # buitenvlak kozijn t.o.v. het wandvlak (afspraken gevelopbouw)
W_BINNEN = -0.065         # achterkant kozijn (kozijn 0,10 diep)
KB = 0.067                # kozijnbreedte in aanzicht
AANSLAG = 0.012           # aanslag (neut) achter het raamhout
W_AANSLAG = -0.020        # voorkant aanslag = achterkant raamhout
RB = 0.055                # raamhoutbreedte in aanzicht
W_RAAM = 0.022            # voorkant raamhout (0,013 terug t.o.v. het kozijn)
TS = 0.060                # tussenstijl kozijn (tussen twee vleugels)
ROEDE = 0.024             # roedebreedte
KALF_H = 0.090            # hoogte kalf (erker)
DORPEL_UIT = 0.080        # waterdorpel steekt zo ver buiten het wandvlak
DORPEL_H = 0.040
DORPEL_OOR = 0.035        # waterdorpel steekt aan beide kanten buiten het kozijn

# kozijnprofiel (inset i vanaf de buitenrand van de sparing, w): kozijn + aanslag, schuine kant aan de binnenrand
PROF_KOZIJN = [(0.0, W_BUITEN), (KB - 0.008, W_BUITEN), (KB, W_BUITEN - 0.008), (KB, W_AANSLAG),
               (KB + AANSLAG, W_AANSLAG), (KB + AANSLAG, W_BINNEN), (0.0, W_BINNEN)]
# raamhoutprofiel (inset j vanaf de rand van het vak = binnenkant kozijn), met stopverfkant naar het glas
PROF_RAAM = [(0.0, W_RAAM), (RB - 0.012, W_RAAM), (RB, W_RAAM - 0.012), (RB, W_AANSLAG), (0.0, W_AANSLAG)]
W_GLAS = (-0.006, -0.002)


# ---------------------------------------------------------------------------------------------------------------
# Geometrie-helpers (lokaal s, w, z)
# ---------------------------------------------------------------------------------------------------------------
def _goed(m: trimesh.Trimesh) -> trimesh.Trimesh:
    if m is not None and m.volume < 0:
        m.invert()
    return m


def doos(s0, s1, w0, w1, z0, z1):
    return kern.blok(s0, s1, w0, w1, z0, z1)


def prisma_z(poly_sw, z0, z1):
    """Polygoon in (s, w), verticaal geextrudeerd."""
    return kern.extrude(Polygon(poly_sw), z0, z1)


def prisma_s(poly_wz, s0, s1):
    """Polygoon in (w, z), geextrudeerd langs s."""
    m = trimesh.creation.extrude_polygon(Polygon(poly_wz), s1 - s0)
    v = m.vertices.copy()                       # (w, z, t)
    m.vertices = np.column_stack([v[:, 2] + s0, v[:, 0], v[:, 1]])
    return _goed(m)


def lijst(rect, profiel, zijden=("onder", "boven", "links", "rechts")):
    """Kozijn/raamhout rondom een rechthoek rect = (s0, s1, z0, z1): het profiel (inset i, w) wordt langs elke
    zijde geextrudeerd, met verstek op de hoeken. Zonder 'onder' lopen de stijlen recht tot z0 (deurkozijn)."""
    s0, s1, z0, z1 = rect
    delen = []
    poly = Polygon(profiel)
    for zijde in zijden:
        horiz = zijde in ("onder", "boven")
        L = (s1 - s0) if horiz else (z1 - z0)
        m = trimesh.creation.extrude_polygon(poly, L)
        v = m.vertices.copy()
        i, w, t = v[:, 0], v[:, 1], v[:, 2]
        begin = t < L / 2
        verstek_begin = horiz or ("onder" in zijden)
        tn = np.where(begin, np.where(verstek_begin, i, 0.0), L - i)
        if zijde == "onder":
            xyz = np.column_stack([s0 + tn, w, z0 + i])
        elif zijde == "boven":
            xyz = np.column_stack([s0 + tn, w, z1 - i])
        elif zijde == "links":
            xyz = np.column_stack([s0 + i, w, z0 + tn])
        else:
            xyz = np.column_stack([s1 - i, w, z0 + tn])
        m.vertices = xyz
        delen.append(_goed(m))
    return trimesh.util.concatenate(delen)


def lokaal_naar_wereld(o, u, n):
    T = np.eye(4)
    T[:3, 0] = [u[0], u[1], 0.0]
    T[:3, 1] = [n[0], n[1], 0.0]
    T[:3, 2] = [0.0, 0.0, 1.0]
    T[:3, 3] = [o[0], o[1], 0.0]
    return T


class Opening:
    """Lokaal stelsel van een sparing."""

    def __init__(self, s: dict):
        p, u, n, b, h = kern.sparing_frame(s)
        self.s = s
        self.o = np.array(p[:2], float)
        self.u = np.array(u, float)
        self.n = np.array(n, float)
        self.b = float(b)
        self.z0 = float(s["onderkant"])
        self.z1 = float(s["bovenkant"])
        self.T = lokaal_naar_wereld(self.o, self.u, self.n)

    def wereld(self, mesh):
        if mesh is None:
            return None
        m = mesh.copy()
        m.apply_transform(self.T)
        return _goed(m)

    def punt(self, s, w, z):
        xy = self.o + self.u * s + self.n * w
        return np.array([xy[0], xy[1], z])


def verzamel():
    return {}


def voeg(bak: dict, mat: str, mesh):
    if mesh is not None:
        bak.setdefault(mat, []).append(mesh)


def raamhout_met_glas(bak, vak, roeden_h=0, roeden_v=0, w_extra=0.0):
    """Vaste vleugel in vak (s0, s1, z0, z1): raamhout, roeden en glas (lokaal)."""
    s0, s1, z0, z1 = vak
    voeg(bak, "kozijn", lijst(vak, [(j, w + w_extra) for j, w in PROF_RAAM]))
    g0, g1, h0, h1 = s0 + RB, s1 - RB, z0 + RB, z1 - RB
    voeg(bak, "glas", doos(g0 - 0.008, g1 + 0.008, W_GLAS[0] + w_extra, W_GLAS[1] + w_extra, h0 - 0.008, h1 + 0.008))
    wr = (-0.014 + w_extra, W_RAAM - 0.004 + w_extra)
    for k in range(1, roeden_h + 1):                   # liggende roeden: gelijke ruiten boven elkaar
        zc = h0 + (h1 - h0) * k / (roeden_h + 1)
        voeg(bak, "kozijn", doos(g0 - 0.004, g1 + 0.004, *wr, zc - ROEDE / 2, zc + ROEDE / 2))
    for k in range(1, roeden_v + 1):                   # staande roede(n)
        sc = g0 + (g1 - g0) * k / (roeden_v + 1)
        voeg(bak, "kozijn", doos(sc - ROEDE / 2, sc + ROEDE / 2, *wr, h0 - 0.004, h1 + 0.004))


def tussenstijl(bak, sc, z0, z1, breedte=TS):
    """Staande tussenstijl van het kozijn tussen twee vleugels, hart op sc."""
    voeg(bak, "kozijn", doos(sc - breedte / 2, sc + breedte / 2, W_AANSLAG, W_BUITEN - 0.004, z0, z1))
    voeg(bak, "kozijn", doos(sc - breedte / 2 - AANSLAG, sc + breedte / 2 + AANSLAG, W_BINNEN, W_AANSLAG, z0, z1))


def kalf(bak, s0, s1, zc):
    """Kalf (liggende tussendorpel) met afgeschuinde bovenkant en kleine neus."""
    a, b = zc - KALF_H / 2, zc + KALF_H / 2
    voeg(bak, "kozijn", prisma_s([(W_AANSLAG, a), (W_BUITEN + 0.012, a), (W_BUITEN + 0.012, b - 0.025),
                                  (W_BUITEN - 0.010, b), (W_AANSLAG, b)], s0, s1))
    voeg(bak, "kozijn", doos(s0, s1, W_BINNEN, W_AANSLAG, a - AANSLAG, b + AANSLAG))


def waterdorpel(bak, s0, s1, z0, oor=(DORPEL_OOR, DORPEL_OOR)):
    """Waterdorpel onder het kozijn: op het wandvlak, schuine bovenkant met neus (detail 76)."""
    voeg(bak, "kozijn", prisma_s([(0.0, z0 - DORPEL_H), (DORPEL_UIT, z0 - DORPEL_H), (DORPEL_UIT, z0 - 0.016),
                                  (W_BUITEN, z0), (0.0, z0)], s0 - oor[0], s1 + oor[1]))


VB_DIEP = -0.135          # binnenvensterbank steekt 0,035 voor de binnenkant van de wand (-0,10) uit
VB_H = 0.022


def vensterbank(bak, s0, s1, z0, oor=0.015):
    """Binnenvensterbank: vult de binnendagkant onder het kozijn en steekt iets voor de wand uit."""
    voeg(bak, "kozijn", doos(s0 - oor, s1 + oor, VB_DIEP, W_BINNEN + 0.001, z0 + KB * 0.4 - VB_H, z0 + KB * 0.4))
    voeg(bak, "kozijn", doos(s0, s1, -0.10, W_BINNEN + 0.001, z0, z0 + KB * 0.4 - VB_H))


def plooi(s0, s1, w, z0, z1, plooien=8, diepte=0.025, dikte=0.004):
    """Gordijn/vitrage als geplooid doek (zigzag) van s0 tot s1 op afstand w, van z0 tot z1."""
    n = max(2, int(plooien) * 2)
    pts = [(s0 + (s1 - s0) * k / n, w - (diepte if k % 2 else 0.0)) for k in range(n + 1)]
    poly = LineString(pts).buffer(dikte / 2, cap_style=2, join_style=2)
    return kern.extrude(poly, z0, z1)


def voeg_toe(m: kern.Model, bak: dict, op: Opening | None, naam: str):
    """Alle delen per materiaal als een node (lokaal -> wereld)."""
    for mat, delen in bak.items():
        mesh = trimesh.util.concatenate(delen)
        if op is not None:
            mesh = op.wereld(mesh)
        suffix = {"kozijn": "", "glas": "_Glas", "vitrage": "_Vitrage", "gordijn": "_Gordijn",
                  "beslag": "_Beslag", "achterdeur": "_Groen"}.get(mat, "_" + mat)
        m.add(mesh, naam + suffix, mat, double_sided=(mat in ("glas", "vitrage", "gordijn")))


# ---------------------------------------------------------------------------------------------------------------
# Raamtypen per sparing: vleugels (aantal naast elkaar) en roeden per vleugel
# ---------------------------------------------------------------------------------------------------------------
RAMEN = {
    # id: (naam, vleugels, liggende roeden, staande roeden[, breedte tussenstijl])
    "V1": ("Voor_Kamer_Linksvoor", 2, 0, 0),
    "V2": ("Voor_Pui_Links", 2, 0, 0),
    "V4": ("Voor_Pui_Rechts", 2, 0, 0),
    "V5": ("Voor_Kamer_Rechtsvoor", 2, 0, 0),
    "A1": ("Achter_Liggend", 2, 0, 0, 0.07),             # p5: 2 vleugels met een brede tussenstijl
    "A2": ("Achter_Kamer_Rechtsachter", 2, 2, 0),
    "A5": ("Achter_Keuken", 1, 2, 0),
    "A7": ("Achter_Kamer_Linksachter", 1, 2, 0),
    "L1": ("Links_Kamer_Linksachter", 1, 2, 0),
    "L2": ("Links_WC", 1, 0, 0),
    "L3": ("Links_Kamer_Linksvoor", 2, 2, 0),
    "R1": ("Rechts_Kamer_Rechtsvoor", 3, 2, 0),
    "R2": ("Rechts_Klein_Voor", 1, 0, 1),
    "R3": ("Rechts_Klein_Achter", 1, 0, 1),
}

# gordijnen/vitrage (detail 77): id -> lijst van (vleugel-index, soort, bedekt deel)
GORDIJNEN = {
    "A2": [(1, "gordijn", 0.45), (0, "vitrage", 1.0)],    # p5: oranje gordijn links in beeld (= grootste x, aan de
                                                           # buitenkant van het raam, ca. 45 %), vitrage rechts
    "A7": [(0, "vitrage", 1.0)],                           # p5: vitrage
    "R1": [(0, "gordijn", 0.6)],                           # p5: oranje in de linker (voorste) vleugel
    "V1": [(1, "vitrage", 0.7)],                           # p3/p4: wit gordijn in de rechter vleugel van V1
}


def vakken_naast_elkaar(op: Opening, n: int, z0: float, z1: float, ts: float = TS):
    """Verdeel de kozijnopening in n gelijke vleugels met tussenstijlen; geeft (vakken, stijlposities)."""
    a, b = KB, op.b - KB
    netto = (b - a) - (n - 1) * ts
    w = netto / n
    vakken, stijlen = [], []
    s = a
    for k in range(n):
        vakken.append((s, s + w, z0, z1))
        s += w
        if k < n - 1:
            stijlen.append(s + ts / 2)
            s += ts
    return vakken, stijlen


def bouw_raam(m: kern.Model, s: dict):
    naam, nv, rh, rv, *rest = RAMEN[s["id"]]
    ts = rest[0] if rest else TS
    op = Opening(s)
    bak = verzamel()
    rect = (0.0005, op.b - 0.0005, op.z0, op.z1)          # 0,5 mm speling tegen een aangrenzend kozijn
    voeg(bak, "kozijn", lijst(rect, PROF_KOZIJN))
    z0, z1 = op.z0 + KB, op.z1 - KB
    vakken, stijlen = vakken_naast_elkaar(op, nv, z0, z1, ts)
    for sc in stijlen:
        tussenstijl(bak, sc, z0, z1, ts)
    for vak in vakken:
        raamhout_met_glas(bak, vak, rh, rv)
    buren = [o for o in m.sparingen if o["gevel"] == s["gevel"] and o is not s]
    oor = (0.0 if any(abs(o["tot"] - s["van"]) < 0.01 for o in buren) else DORPEL_OOR,
           0.0 if any(abs(o["van"] - s["tot"]) < 0.01 for o in buren) else DORPEL_OOR)
    waterdorpel(bak, 0.0, op.b, op.z0, oor)
    vensterbank(bak, 0.0, op.b, op.z0, oor=0.0 if 0.0 in oor else 0.015)
    voeg_toe(m, bak, op, f"S09_Raam_{naam}")
    # gordijnen / vitrage (binnen, achter de wand)
    if s["id"] in GORDIJNEN:
        gb = verzamel()
        for idx, soort, deel in GORDIJNEN[s["id"]]:
            v0, v1, h0, h1 = vakken[idx]
            if soort == "gordijn":                                 # opzij geschoven naar de buitenkant van het raam
                if idx == len(vakken) - 1 and len(vakken) > 1:     # laatste vleugel: buitenkant = s1-kant
                    v0, v1 = v1 + 0.05 - (v1 - v0 + 0.05) * deel, v1 + 0.05
                else:                                              # eerste (of enige) vleugel: buitenkant = s0-kant
                    v0, v1 = v0 - 0.05, v0 - 0.05 + (v1 - v0 + 0.05) * deel
            else:
                v0, v1 = v0 - 0.02, v0 - 0.02 + (v1 - v0 + 0.04) * deel
            voeg(gb, soort, plooi(v0, v1, -0.13 if soort == "vitrage" else -0.15, h0 - 0.02, h1 + 0.03,
                                  plooien=max(3, int((v1 - v0) / 0.07)), diepte=0.03 if soort == "gordijn" else 0.018))
        voeg_toe(m, gb, op, f"S09_Gordijn_{naam}")


# ---------------------------------------------------------------------------------------------------------------
# Erker
# ---------------------------------------------------------------------------------------------------------------
def _snij(p1, d1, p2, d2):
    """Snijpunt van twee lijnen p + t d (2D)."""
    A = np.array([d1, -d2]).T
    t = np.linalg.solve(A, p2 - p1)
    return p1 + t[0] * d1


def bouw_erker(m: kern.Model):
    g = kern.gevels()
    er = kern.A["uitbouw"]["erker_ramen"]
    zb, zk, zt = er["borstwering_tot"], er["kalf"], er["bovenlicht_tot"]
    sp = {s["gevel"]: s for s in m.sparingen if s["gevel"].startswith("erker_")}
    for i in range(5):
        s = sp[f"erker_{i}"]
        op = Opening(s)
        bak = verzamel()
        voeg(bak, "kozijn", lijst((0.0, op.b, op.z0, op.z1), PROF_KOZIJN))
        kz = s.get("kalf", zk)
        kalf(bak, KB - 0.002, op.b - KB + 0.002, kz)
        raamhout_met_glas(bak, (KB, op.b - KB, op.z0 + KB, kz - KALF_H / 2))      # groot glas
        raamhout_met_glas(bak, (KB, op.b - KB, kz + KALF_H / 2, op.z1 - KB))      # bovenlicht
        voeg_toe(m, bak, op, f"S09_Erker_Raam_{i}")

    # hoekstijlen op de knikken (en tegen de zijwanden van de uitbouw): vullen de 0,06 + 0,06 tussen de sparingen
    pts = [np.array(p, float) for p in kern.A["uitbouw"]["erker_buitenkant"]]
    zijwand_l = dict(u=np.array([0.0, 1.0]), n=np.array([-1.0, 0.0]))
    zijwand_r = dict(u=np.array([0.0, -1.0]), n=np.array([1.0, 0.0]))
    vlakken = [dict(u=np.array(g[f"erker_{i}"]["u"]), n=np.array(g[f"erker_{i}"]["n"])) for i in range(5)]
    stijlen = []
    for k in range(6):
        c = pts[k]
        A_ = zijwand_l if k == 0 else vlakken[k - 1]          # vlak dat in c eindigt
        B_ = zijwand_r if k == 5 else vlakken[k]              # vlak dat in c begint
        uit = _snij(c + A_["n"] * W_BUITEN, A_["u"], c + B_["n"] * W_BUITEN, B_["u"])
        inn = _snij(c + A_["n"] * W_BINNEN, A_["u"], c + B_["n"] * W_BINNEN, B_["u"])
        poly = []
        if k > 0:
            poly += [c - A_["u"] * 0.06 + A_["n"] * W_BUITEN]
        poly += [uit]
        if k < 5:
            poly += [c + B_["u"] * 0.06 + B_["n"] * W_BUITEN, c + B_["u"] * 0.06 + B_["n"] * W_BINNEN]
        poly += [inn]
        if k > 0:
            poly += [c - A_["u"] * 0.06 + A_["n"] * W_BINNEN]
        stijlen.append(kern.extrude(Polygon(poly).buffer(0), zb, zt))
    m.add(trimesh.util.concatenate(stijlen), "S09_Erker_Hoekstijlen", "kozijn")

    # doorlopende waterdorpel onder de erkerramen, verstek op de knikken, schuine bovenkant
    fp = kern.footprint_uitbouw()
    ring = fp.buffer(DORPEL_UIT, join_style=2).difference(fp).intersection(box(0, pts[0][1] - 0.001, 20, 20))
    dorpel = kern.extrude(ring, zb - DORPEL_H, zb)
    v = dorpel.vertices.copy()
    import shapely
    top = np.abs(v[:, 2] - zb) < 1e-6
    d = shapely.distance(fp.exterior, shapely.points(v[top, 0], v[top, 1]))
    v[top, 2] = zb - 0.2 * np.clip(d - W_BUITEN, 0, None)
    dorpel.vertices = v
    m.add(dorpel, "S09_Erker_Waterdorpel", "kozijn")
    # doorlopende binnenvensterbank in de erker
    vb = fp.buffer(W_BINNEN + 0.001, join_style=2).difference(fp.buffer(VB_DIEP, join_style=2))
    vb = vb.intersection(box(0, pts[0][1] - 0.001, 20, 20))
    m.add(kern.extrude(vb, zb + KB * 0.4 - VB_H, zb + KB * 0.4), "S09_Erker_Vensterbank", "kozijn")


# ---------------------------------------------------------------------------------------------------------------
def bouw(m: kern.Model):
    for s in m.sparingen:
        if s["type"] == "raam" and s["id"] in RAMEN:
            bouw_raam(m, s)
    bouw_erker(m)

    sp = {s["id"]: s for s in m.sparingen}

    def br(i):
        return f"{sp[i]['tot'] - sp[i]['van']:.2f} x {sp[i]['bovenkant'] - sp[i]['onderkant']:.2f}"

    m.detail(49, "gebouwd", f"V1 {br('V1')} (p1), 2 vaste vleugels met tussenstijl, grote ruiten zonder roeden; vitrage (p4)")
    m.detail(50, "gebouwd", f"V5 {br('V5')} (p1), zelfde type als V1")
    m.detail(51, "gebouwd", f"V2 {br('V2')} en V4 {br('V4')}: 2 vleugels zonder roeden; verdeling volgens de foto's "
                            "(p4 past precies op de stijlen in de p2-plattegrond: 4,40 / 5,13 / 5,85 en 7,53 / 8,28 / 8,95)")
    m.detail(56, "gebouwd", "witte kozijnen met grote ruiten onder de veranda; de 'kleine ruitjes' links op p3 horen bij "
                            "V1 (kamer linksvoor) en zijn gelezen als vitrage/gordijn, niet als roeden (detail 49: zonder roeden)")
    m.detail(57, "gebouwd", "foto's gevolgd: de 'drie smalle vakken' links van de deur op p4 zijn de 2 vleugels van V2 plus "
                            "het glas van de dichte linker deurvleugel; de rechter vleugel staat open (zie stap 10)")
    m.detail(60, "gebouwd", f"A1 {br('A1')}: laag liggend raam met 2 vleugels naast elkaar en een tussenstijl van 0,07 (p5); "
                            "breedte volgens p2 (11,10-12,04), niet de 2,18 van p1")
    m.detail(61, "gebouwd", f"A2 {br('A2')}: 2 vleugels x 3 ruiten (2 liggende roeden), positie p2")
    m.detail(62, "niet", "alkoofraam vervalt (besluit): daar zit de uitbouw")
    m.detail(65, "gebouwd", "links van de uitbouw (gezien vanaf p5): liggend raam A1 en hoog dubbel raam A2 met oranje gordijn "
                            "en vitrage (p5)")
    m.detail(67, "niet", "p1-raam rechtsvoor vervangen door het 3-vleugelraam R1 van p2 (besluit bij 73)")
    m.detail(68, "niet", "klein hoog p1-raam rechts vervangen door R2/R3 van p2 (besluit bij 73)")
    m.detail(69, "gebouwd", "R2 en R3: kleine ramen met 2 ruiten naast elkaar; het klepraam van p5 (R2) is dicht gebouwd "
                            "(besluit 78: ramen vast)")
    m.detail(70, "aanname", f"kamer linksachter: smal raam L1 {br('L1')} op y 6,74-7,39 volgens de p2-plattegrond (nr. 115); "
                            "p1 tekent een dubbel raam op y 5,37-6,80. 1 vleugel x 3 ruiten, hoogtes als L3")
    m.detail(71, "gebouwd", f"L2 {br('L2')}: klein hoog raam, 1 ruit; begin op y 3,66 volgens p2 (vrij van de WC-wand), verder p1")
    m.detail(72, "gebouwd", f"L3 {br('L3')}: 2 vleugels x 3 ruiten (p1, p2 plattegrond past)")
    m.detail(73, "gebouwd", f"rechterzijgevel volgens p2: R1 {br('R1')} met 3 vleugels x 3 ruiten, R2/R3 {br('R2')} met 2 "
                            "ruiten naast elkaar")
    m.detail(74, "gebouwd", "zij- en achtergevels: 2 liggende roeden (3 ruiten boven elkaar) in de gewone ramen; voorgevel "
                            "zonder roeden; uitzonderingen volgens eigen details: L2 (1 ruit), A1 (2 vleugels), R2/R3 (2 ruiten naast elkaar), erker")
    m.detail(77, "aanname", "eenvoudige geplooide vitrage/gordijnen binnen achter A2 (oranje + vitrage, p5), A7 (vitrage, p5), "
                            "R1 (oranje, p5) en V1 (rechter vleugel, p3/p4); het oranje gordijn van A2 hangt aan de buitenkant en bedekt ca. 45 %")
    m.detail(78, "gebouwd", "alle ramen vast (besluit): geen draaiende vleugels; klepraam dicht")
    m.detail(54, "gebouwd", "kozijn + raamhout dubbel: kozijn 0,067 breed (0,10 diep, buitenvlak 0,035 buiten de wand) met "
                            "aanslag; raamhout 0,055 breed, 0,013 terugliggend, met stopverfkant (stap 09/10 volgens afspraken gevelopbouw)")
    m.detail(75, "gebouwd", "kozijnen, raamhout, roeden en waterdorpels wit (kleur 'kozijn', p5)")
    m.detail(76, "gebouwd", "waterdorpels onder alle ramen: 0,08 uit het wandvlak, 0,04 hoog, schuine bovenkant met neus, "
                            "0,035 breder dan het kozijn; erker: doorlopend met verstek")
    m.detail(130, "gebouwd", f"erkerkozijnen in alle 5 zijden: borstwering tot {kern.A['uitbouw']['erker_ramen']['borstwering_tot']:.2f}, "
                             "kalf op 2,11, bovenlicht tot 2,66; 1 groot vast glas + 1 bovenlicht per zijde (p5); hoekstijlen op "
                             "de knikken")

    m.aanname("kozijnmaten 0,067 x 0,10, raamhout 0,055, roeden 0,024, tussenstijl 0,06 (gangbare maten, niet gemaat)", (54, 74))
    m.aanname("vleugels van een raam even breed; tussenstijl in het midden (p1/p2 tekenen de stijl ongeveer in het midden)",
              (49, 50, 51, 61, 72, 73))
    m.aanname("waterdorpel 0,04 hoog, 0,08 uit het wandvlak; de bekleding van stap 11 stopt onder de waterdorpel", (76,))
    m.aanname("erker: kalf 0,09 hoog met hart op 2,11; hoekstijlen vullen 0,06 + 0,06 tussen de sparingen", (130,))
    m.aanname("L1 (kamer linksachter) volgens de p2-plattegrond i.p.v. p1; hoogtes als L3", (70,))
    m.aanname("A1 en A2: posities volgens de p2-plattegrond; bovenkant A1 gelijk aan A2 (p5)", (60, 61))
    m.aanname("A7: onderkant 0,78 volgens p5 (deur A6 als maat); A5 is op geen foto te zien en houdt de p1-hoogte 0,651",
              (63, 64))
    m.aanname("gordijnen/vitrage als eenvoudig geplooid doek 0,13-0,15 achter het wandvlak (binnen)", (77,))
