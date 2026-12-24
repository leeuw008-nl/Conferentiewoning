"""Stap 07 - Veranda: plankenvloer met randbalk, dichte donkere onderbouw met poeren, vier palen met
balklaag, trap van 3 treden, hekwerk (4 witte planken + brede donkere bovenregel/bloembak met planten),
verandaplafond met beschot, bollamp en het eigen schilddak met boeiboord, goot en kilgoten.

Bronnen: p2 plattegrond (vloer x 3,50-9,84 y -2,00..0, palen, trap; afspraken.veranda), p1 voorgevel en
zijgevels (verandadak: zelfde helling op alle drie de vlakken, overstek ca. 0,43), p2 rechterzijgevel
(nok van het verandadak op +3,65, tot hij het hoofddakvlak raakt), foto's p3/p4 (hekwerk, poer,
onderbouw, plafond, lamp; leidend voor het uiterlijk). Besluiten 21-12-2026 in de spreadsheet.

Coordinaten intern (Z omhoog), vloerpeil P = 0. Zie afspraken/afspraken.json.
"""
from __future__ import annotations

import numpy as np
import trimesh
from shapely.geometry import Polygon, box

import kern

STAP = "07"
TITEL = "Veranda"

# ---- eigen materialen (registratie volgens AFSPRAKEN.md) ----
kern.MATERIALEN.setdefault("verandavloer", kern.MATERIALEN["verandahout"])      # planken haaks op de gevel
kern.TEXTUUR.setdefault("verandavloer", ("hout", "hout_n"))
kern.TINT.setdefault("verandavloer", kern.TINT["verandahout"])
kern.MATERIALEN.setdefault("verandaschort", (0.17, 0.16, 0.15))                # donkere onderbouw/randbalk
kern.TEXTUUR.setdefault("verandaschort", ("hout", "hout_n"))
kern.TINT.setdefault("verandaschort", (0.24, 0.22, 0.20))
kern.MATERIALEN.setdefault("poer", (0.58, 0.54, 0.50))                         # gemetselde poer (licht op p3)
kern.TEXTUUR.setdefault("poer", ("baksteen", "baksteen_n"))
kern.TINT.setdefault("poer", (0.74, 0.71, 0.68))
kern.MATERIALEN.setdefault("overstek", kern.MATERIALEN["gevel"])   # zelfde beschot als stap 05
kern.MATERIALEN.setdefault("lampglas", (0.97, 0.96, 0.90))
kern.MATERIALEN.setdefault("potgrond", (0.20, 0.15, 0.11))
kern.MATERIALEN.setdefault("beplanting", (0.20, 0.33, 0.15))
kern.MATERIALEN.setdefault("bloemen", (0.78, 0.20, 0.22))
kern.MATERIALEN.setdefault("bovenregel_licht", (0.80, 0.80, 0.77))            # lichte bovenregel voor (p3)

V = kern.A["veranda"]
X0, X1 = V["vloer"]["x"]                 # 3.50 - 9.84
Y0 = V["vloer"]["y"][0]                  # -2.00
# hoekpalen volgens p2; trappalen volgens de foto's p3/p4 (besluit hoofdthread, 3e ronde): p2 meet 5,20 / 8,14
PALEN_X = [V["palen_x"][0], 5.00, 8.35, V["palen_x"][3]]     # 3.62 5.00 8.35 9.76
PAAL_Y = V["palen_y"]                    # -1.90
TRAP_X = (6.67 - 1.50, 6.67 + 1.50)      # 5.17 - 8.17: 3,0 m breed, gecentreerd op het midden van de veranda
D = kern.A["dak_hoofdgebouw"]
OV = D["overstek"]                       # 0.43
GOOT = D["boeiboord"]["onderkant"]       # 2.60
Z_RAND = D["dakvlak_bovenkant_dakrand"]  # 2.70
NOK_HOOFD = D["nok"]["z"]                # 3.75 (besluit: p2 '375')
NOK_HOOFD_Y = D["nok"]["y"]              # 3.93
TAN_HOOFD = (NOK_HOOFD - Z_RAND) / (NOK_HOOFD_Y + OV)       # 0.241 (13,5 gr)
NOK = kern.PEIL["nok_veranda"]           # 3.65: nok verandadak (p2 '365')
NOK_Y = -OV + (NOK - Z_RAND) / TAN_HOOFD                    # 3.515: hier raakt de verandanok het hoofddakvlak

# verandadak: eaves 0,43 buiten de vloerrand (p1, p3-camera), nok op +3,65 (p2 '365', afspraken nok_veranda)
DX0, DX1, DY0 = X0 - OV, X1 + OV, Y0 - OV                 # 3.07 10.27 -2.43
DAK_HALF = (DX1 - DX0) / 2
TAN_V = (NOK - Z_RAND) / DAK_HALF                          # 0.264 (14,8 gr), alle drie de vlakken
DAK_XM = (DX0 + DX1) / 2
NOK_V_Y0 = DY0 + DAK_HALF                                  # voorkant verandanok, y = 1.17

# dakrandprofiel gelijk aan stap 05 (s05_dak.py): afstanden buiten de 'gevellijn' (hier de vloerrand)
T_BOEI = 0.025          # boeiboord dikte
H_BOEI = 0.12           # boeiboord hoogte (+2,60 tot +2,72)
D_GOOT = 0.29           # achterkant bakgoot = rand van het dakpakket
Z_ONDER_DAK = 0.015     # onderkant dakpakket boven de goot

PAAL = 0.15
Z_BALK = 2.49          # onderkant balklaag = bovenkant palen (balk 0,11 hoog; op de foto's licht)
Z_PLAFOND = GOOT       # onderkant beschot = onderkant boeiboord (zoals de gesloten overstek van het hoofddak)
T_PLAFOND = 0.02       # zoals het overstekbeschot van stap 05
T_PLANK = 0.028        # vloerplanken

# hekwerk (besluit 2e ronde: 4 witte planken zoals de foto's, brede donkere bovenregel met bloembak; ca. 1,0 hoog)
HEK_PLANKEN = [(0.04, 0.14), (0.20, 0.30), (0.36, 0.46), (0.52, 0.62)]   # 4 planken (foto's p3/p4, p2)
HEK_PLANK_T = 0.022
BAK_Z0, BAK_Z1 = 0.68, 0.90     # bloembak = de brede donkere bovenregel
BAK_DIEP = 0.22
BAK_UIT = 0.03                  # bak steekt 3 cm buiten het plankvlak uit

RNG = np.random.default_rng(707)


# ------------------------------------------------------------------------------------------------
# hulpfuncties
# ------------------------------------------------------------------------------------------------
def halfruimtes(hs, binnen) -> trimesh.Trimesh:
    """Convex lichaam uit halfruimtes [a, b, c, d] met a*x + b*y + c*z + d <= 0."""
    from scipy.spatial import HalfspaceIntersection
    hi = HalfspaceIntersection(np.array(hs, float), np.array(binnen, float))
    return trimesh.convex.convex_hull(hi.intersections)


def hull(pts) -> trimesh.Trimesh:
    return trimesh.convex.convex_hull(np.asarray(pts, float))


def add(m, mesh, naam, mat):
    m.add(mesh, naam, mat)


def samen(delen):
    delen = [d for d in delen if d is not None and len(d.faces)]
    return trimesh.util.concatenate(delen) if delen else None


def profiel_langs(profiel, a, b, n):
    """Veeg een 2D-profiel [(u, z)] langs de rechte lijn a->b (xy); u = afstand in richting n (xy)."""
    a, b, n = np.asarray(a, float), np.asarray(b, float), np.asarray(n, float)
    d = b - a
    L = float(np.linalg.norm(d))
    d /= L
    m = trimesh.creation.extrude_polygon(Polygon(profiel), L)
    T = np.eye(4)
    T[:3, 0] = [n[0], n[1], 0.0]
    T[:3, 1] = [0.0, 0.0, 1.0]
    T[:3, 2] = [d[0], d[1], 0.0]
    T[:3, 3] = [a[0], a[1], 0.0]
    if np.linalg.det(T[:3, :3]) < 0:           # spiegelen voorkomen: dan van b naar a extruderen
        T[:3, 2] = -T[:3, 2]
        T[:3, 3] = [b[0], b[1], 0.0]
    m.apply_transform(T)
    return m


def plant(c, rng):
    """Lage plantenpol (afgeplatte bol) met een paar bloemetjes erop."""
    s = trimesh.creation.icosphere(subdivisions=1, radius=1.0)
    s.vertices *= [rng.uniform(0.07, 0.10), rng.uniform(0.06, 0.08), rng.uniform(0.06, 0.09)]
    s.vertices += rng.normal(0, 0.006, s.vertices.shape)
    s.apply_translation(c)
    bl = []
    for _ in range(rng.integers(2, 4)):
        f = trimesh.creation.icosphere(subdivisions=0, radius=rng.uniform(0.022, 0.03))
        f.apply_translation(np.asarray(c) + [rng.uniform(-0.05, 0.05), rng.uniform(-0.03, 0.03),
                                             rng.uniform(0.04, 0.07)])
        bl.append(f)
    return s, samen(bl)


# ------------------------------------------------------------------------------------------------
# onderdelen
# ------------------------------------------------------------------------------------------------
def vloer(m):
    n = round((X1 - X0) / 0.126)
    w = (X1 - X0) / n
    planken = [kern.blok(X0 + i * w + 0.003, X0 + (i + 1) * w - 0.003, Y0 - 0.012, 0.0, -T_PLANK, 0.0)
               for i in range(n)]
    add(m, samen(planken), "S07_Vloer_Planken", "verandavloer")
    # donkere onderlaag (balklaag) zodat de naden donker zijn
    add(m, kern.blok(X0 + 0.02, X1 - 0.02, Y0 + 0.03, 0.0, -0.10, -T_PLANK - 0.002), "S07_Vloer_Balklaag", "verandaschort")
    # randbalk voor en opzij (net onder de planken; de plankkoppen steken 1-2 cm over)
    rb = [kern.blok(X0, X1, Y0 + 0.01, Y0 + 0.045, -0.20, -T_PLANK),
          kern.blok(X0, X0 + 0.035, Y0 + 0.01, 0.0, -0.20, -T_PLANK),
          kern.blok(X1 - 0.035, X1, Y0 + 0.01, 0.0, -0.20, -T_PLANK)]
    add(m, samen(rb), "S07_Vloer_Randbalk", "verandaschort")
    return n, w


def onderbouw(m):
    """Dichte, donkere onderbouw (verticale delen) van randbalk tot in het maaiveld, met poeren."""
    zg = float(kern.maaiveld_z(0, Y0)) - 0.10
    ys = Y0 + 0.03                      # buitenvlak delen voor (net achter de randbalk)
    delen, achter = [], []
    bw, naad = 0.12, 0.008

    def rij(a, b, vast, as_x, buiten):
        n = max(1, round((b - a) / bw))
        w = (b - a) / n
        for i in range(n):
            s0, s1 = a + i * w + naad / 2, a + (i + 1) * w - naad / 2
            if as_x:
                delen.append(kern.blok(s0, s1, vast, vast + 0.02, zg, -0.20))
            else:
                delen.append(kern.blok(vast, vast + buiten * 0.02, s0, s1, zg, -0.20))
    rij(X0 + 0.02, X1 - 0.02, ys, True, 0)
    rij(ys + 0.02, 0.0, X0 + 0.02, False, 1)
    rij(ys + 0.02, 0.0, X1 - 0.02, False, -1)
    # donkere achterwand zodat de naden dicht zijn
    achter = [kern.blok(X0 + 0.05, X1 - 0.05, ys + 0.03, ys + 0.04, zg, -0.20),
              kern.blok(X0 + 0.05, X0 + 0.06, ys + 0.03, 0.0, zg, -0.20),
              kern.blok(X1 - 0.06, X1 - 0.05, ys + 0.03, 0.0, zg, -0.20)]
    add(m, samen(delen), "S07_Onderbouw_Delen", "verandaschort")
    add(m, samen(achter), "S07_Onderbouw_Achterwand", "verandaschort")
    # gemetselde poeren onder de hoekpalen (p3: rechtsvoor duidelijk; p4: ook linksvoor)
    for naam, px in (("Rechtsvoor", PALEN_X[3]), ("Linksvoor", PALEN_X[0])):
        h = 0.12
        x0, x1 = max(px - h, X0), min(px + h, X1)
        add(m, kern.blok(x0, x1, PAAL_Y - h, PAAL_Y + h, zg - 0.05, -0.20), f"S07_Poer_{naam}", "poer")
    # verborgen poeren onder de trappalen (onder de vloer, achter de schort)
    pp = [kern.blok(px - 0.10, px + 0.10, PAAL_Y - 0.06, PAAL_Y + 0.14, zg, -0.20) for px in PALEN_X[1:3]]
    add(m, samen(pp), "S07_Poer_Trappalen", "poer")


def palen_en_balken(m):
    for i, px in enumerate(PALEN_X, 1):
        add(m, kern.blok(px - PAAL / 2, px + PAAL / 2, PAAL_Y - PAAL / 2, PAAL_Y + PAAL / 2, 0.0, Z_BALK),
              f"S07_Paal_{i:02d}", "kozijn")
    b = 0.12
    balken = [kern.blok(PALEN_X[0] - PAAL / 2, PALEN_X[3] + PAAL / 2, PAAL_Y - b / 2, PAAL_Y + b / 2, Z_BALK, Z_PLAFOND),
              kern.blok(PALEN_X[0] - b / 2, PALEN_X[0] + b / 2, PAAL_Y + b / 2, 0.0, Z_BALK, Z_PLAFOND),
              kern.blok(PALEN_X[3] - b / 2, PALEN_X[3] + b / 2, PAAL_Y + b / 2, 0.0, Z_BALK, Z_PLAFOND),
              # muurplaat tegen de gevel waar het beschot op aansluit
              kern.blok(PALEN_X[0] + b / 2, PALEN_X[3] - b / 2, -0.06, 0.0, Z_PLAFOND - 0.08, Z_PLAFOND)]
    add(m, samen(balken), "S07_Balklaag", "kozijn")


def trap(m):
    """Open trap tussen twee trapbomen: 3 gelijke optreden van vloerpeil tot het maaiveld (ca. 0,167), 2 treden
    van 0,24 diep (p2: lijnen op y -2,19 en -2,42) en het maaiveld als derde; geen stootborden (p3)."""
    tx0, tx1 = TRAP_X
    zg = float(kern.maaiveld_z(0, Y0 - 0.48))            # ca. -0,50
    opt = -zg / 3
    aantr, t, tb = 0.24, 0.032, 0.045                     # aantrede, dikte tredeplank, dikte trapboom
    treden, steun = [], []
    for k in (1, 2):
        zt = -opt * k
        y_achter = Y0 - aantr * (k - 1) - (0.0 if k > 1 else 0.0)
        y_voor = Y0 - aantr * k - 0.015                    # neus 1,5 cm
        # twee planken per trede met een smalle naad
        ym = (y_achter + y_voor) / 2
        treden.append(kern.blok(tx0 + tb, tx1 - tb, ym + 0.004, y_achter - 0.005, zt - t, zt))
        treden.append(kern.blok(tx0 + tb, tx1 - tb, y_voor, ym - 0.004, zt - t, zt))
        # klossen op de trapbomen onder de trede
        for x in (tx0 + tb, tx1 - tb - 0.04):
            steun.append(kern.blok(x, x + 0.04, y_voor + 0.02, y_achter - 0.02, zt - t - 0.04, zt - t))
    # steunpootjes onder de onderste trede (p3)
    for x in (tx0 + (tx1 - tx0) / 3, tx0 + 2 * (tx1 - tx0) / 3):
        steun.append(kern.blok(x - 0.03, x + 0.03, Y0 - aantr * 1.5 - 0.03, Y0 - aantr * 1.5 + 0.03, zg - 0.05,
                               -2 * opt - t))
        steun.append(kern.blok(tx0 + tb, tx1 - tb, Y0 - aantr * 1.5 - 0.025, Y0 - aantr * 1.5 + 0.025,
                               -2 * opt - t - 0.05, -2 * opt - t))
    add(m, samen(treden), "S07_Trap_Treden", "verandahout")
    add(m, samen(steun), "S07_Trap_Steunen", "verandahout")
    # trapbomen: schuine planken, bovenrand 6 cm boven de neuslijn, van de randbalk tot op het maaiveld
    hl = opt / aantr

    def ztop(y):
        return -opt + hl * (y - (Y0 - aantr)) + 0.06
    ya = Y0 + 0.01
    yb = ya - (ztop(ya) + T_PLANK + 0.002) / hl
    ye = Y0 - 2 * aantr - 0.05
    zb = zg - 0.04
    prof = [(ya, -T_PLANK - 0.002), (yb, -T_PLANK - 0.002), (ye, ztop(ye)), (ye, zb), (ye + 0.22, zb),
            (ya, zb + hl * (ya - ye - 0.22))]
    bomen = []
    for x in (tx0, tx1 - tb):
        b = trimesh.creation.extrude_polygon(Polygon(prof).buffer(0), tb)
        T = np.array([[0, 0, 1, x], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
        b.apply_transform(T)
        bomen.append(b)
    add(m, samen(bomen), "S07_Trap_Bomen", "verandahout")
    return opt


def hekwerk(m):
    h = PAAL / 2
    yb = PAAL_Y - h + 0.005                 # buitenvlak planken voor (y)
    xl = PALEN_X[0] - h + 0.005             # buitenvlak planken links (x)
    xr = PALEN_X[3] + h - 0.005             # buitenvlak planken rechts (x)
    # secties: (naam, start (x,y), eind (x,y), buitennormaal)
    secties = [
        ("Voor_Links", (PALEN_X[0] + h, yb), (PALEN_X[1] - h, yb), (0, -1)),
        ("Voor_Rechts", (PALEN_X[2] + h, yb), (PALEN_X[3] - h, yb), (0, -1)),
        ("Zij_Links", (xl, PAAL_Y + h), (xl, -0.005), (-1, 0)),
        ("Zij_Rechts", (xr, PAAL_Y + h), (xr, -0.005), (1, 0)),
    ]
    planken, stijlen, bakken, aarde, groen, bloem, regels = [], [], [], [], [], [], []
    for naam, a, b, n in secties:
        a, b, n = np.array(a, float), np.array(b, float), np.array(n, float)
        d = (b - a) / np.linalg.norm(b - a)
        L = float(np.linalg.norm(b - a))
        for z0, z1 in HEK_PLANKEN:            # witte planken (buitenvlak = plankvlak)
            planken.append(profiel_langs([(0, z0), (-HEK_PLANK_T, z0), (-HEK_PLANK_T, z1), (0, z1)], a, b, n))
        # stijlen achter de planken: midden en (zijkant) tegen de gevel
        posities = [L / 2] + ([L - 0.035] if naam.startswith("Zij") else [])
        for s in posities:
            c = a + d * s
            q = [(-HEK_PLANK_T, 0.0), (-HEK_PLANK_T - 0.065, 0.0), (-HEK_PLANK_T - 0.065, BAK_Z0), (-HEK_PLANK_T, BAK_Z0)]
            stijlen.append(profiel_langs(q, c - d * 0.03, c + d * 0.03, n))
        u0, u1 = BAK_UIT, BAK_UIT - BAK_DIEP
        buiten = profiel_langs([(u0, BAK_Z0), (u1, BAK_Z0), (u1, BAK_Z1), (u0, BAK_Z1)], a, b, n)
        if naam.startswith("Voor"):
            # voor: brede, dichte bovenregel; op p3 licht van kleur en zonder planten
            regels.append(buiten)
            continue
        # zijkanten: bloembak = brede donkere bovenregel (holle bak, wanden 2 cm)
        holte = profiel_langs([(u0 - 0.02, BAK_Z0 + 0.02), (u1 + 0.02, BAK_Z0 + 0.02), (u1 + 0.02, BAK_Z1 + 0.05),
                               (u0 - 0.02, BAK_Z1 + 0.05)], a + d * 0.02, b - d * 0.02, n)
        bakken.append(kern.verschil(buiten, [holte]))
        aarde.append(profiel_langs([(u0 - 0.02, BAK_Z0 + 0.02), (u1 + 0.02, BAK_Z0 + 0.02), (u1 + 0.02, BAK_Z1 - 0.04),
                                    (u0 - 0.02, BAK_Z1 - 0.04)], a + d * 0.02, b - d * 0.02, n))
        # planten
        k = max(3, int(L / 0.30))
        for i in range(k):
            s = (i + 0.5) / k * L + RNG.uniform(-0.04, 0.04)
            c = a + d * s + n * ((u0 + u1) / 2)
            g, f = plant((c[0], c[1], BAK_Z1 - 0.02), RNG)
            if abs(n[0]) > 0.5:                       # bol in de lengterichting van de bak leggen
                g.vertices[:, :2] = (g.vertices[:, :2] - c) @ np.array([[0, 1], [1, 0]]) + c
            groen.append(g)
            bloem.append(f)
    add(m, samen(planken), "S07_Hek_Planken", "kozijn")
    add(m, samen(stijlen), "S07_Hek_Stijlen", "kozijn")
    add(m, samen(regels), "S07_Hek_Bovenregel_Voor", "bovenregel_licht")
    add(m, samen(bakken), "S07_Hek_Bloembakken", "boeiboord")
    add(m, samen(aarde), "S07_Hek_Bloembakken_Aarde", "potgrond")
    add(m, samen(groen), "S07_Hek_Beplanting", "beplanting")
    add(m, samen(bloem), "S07_Hek_Bloemen", "bloemen")


def plafond(m):
    """Beschot van smalle delen evenwijdig aan de gevel, onderkant op +2,60, onder het hele verandadak.
    In de hoeken x<3,50 / x>9,84 voor y>-0,43 ligt de gesloten overstek van het hoofddak (stap 05)."""
    delen = []
    w = 0.095
    y_start = DY0 + T_BOEI
    n = int(np.ceil((0 - y_start) / w))
    w = (0 - y_start) / n
    for i in range(n):
        y0, y1 = y_start + i * w + 0.002, y_start + (i + 1) * w - 0.002
        if i == n - 1:
            y1 = 0.0                                    # tot tegen de gevel (over de muurplaat)
        # breed tot y -0,43 (tussen de zijboeiboorden); daarachter alleen x 3,50-9,84 (hoeken: beschot stap 05)
        stukken = []
        if y0 < -OV:
            stukken.append((y0, min(y1, -OV), DX0 + T_BOEI, DX1 - T_BOEI))
        if y1 > -OV:
            stukken.append((max(y0, -OV), y1, X0, X1))
        for ya, yb, xa, xb in stukken:
            # delen in lengtes van ca. 1,2 m (stuiknaden verspringend), ook prettig voor de software-render
            k = int(np.ceil((xb - xa) / 1.2))
            st = np.linspace(xa, xb, k + 1)
            st[1:-1] += (0.3 if i % 2 else -0.3)
            for s0, s1 in zip(st[:-1], st[1:]):
                delen.append(kern.blok(s0, s1 - (0.002 if s1 < xb else 0), ya, yb, Z_PLAFOND, Z_PLAFOND + T_PLAFOND))
    add(m, samen(delen), "S07_Plafond_Beschot", "overstek")
    # donkere achterplaat boven het beschot zodat de naden schaduw geven
    add(m, samen([kern.blok(X0 - D_GOOT, X1 + D_GOOT, Y0 - D_GOOT, -0.43, Z_PLAFOND + 0.009, Z_PLAFOND + 0.013),
                  kern.blok(X0, X1, -0.43, 0.0, Z_PLAFOND + 0.009, Z_PLAFOND + 0.013)]),
          "S07_Plafond_Achterplaat", "verandaschort")


def lamp(m):
    """Bollamp aan het plafond boven de voordeur (p3/p4); plek uit p3 teruggerekend: x 6,6-6,7, y ca. -0,8."""
    x, y = 6.70, -0.80
    # plafondrozet en kraag direct onder het beschot; globe vrijwel tegen het plafond (p3/p4)
    arm = [trimesh.creation.cylinder(radius=0.075, height=0.015, sections=20),
           trimesh.creation.cylinder(radius=0.05, height=0.03, sections=16)]
    arm[0].apply_translation((x, y, Z_PLAFOND - 0.0075))
    arm[1].apply_translation((x, y, Z_PLAFOND - 0.03))
    add(m, samen(arm), "S07_Lamp_Armatuur", "kozijn")
    r = 0.085                                              # globe Ø 0,17
    bol = trimesh.creation.icosphere(subdivisions=3, radius=r)
    bol.apply_translation((x, y, Z_PLAFOND - 0.04 - r + 0.01))     # onderkant ca. +2,40
    add(m, bol, "S07_Lamp_Bol", "lampglas")


def dak(m):
    """Eigen schilddak: drie vlakken met dezelfde helling, nok op +3,65 haaks op de gevel, die doorloopt tot het
    voorste hoofddakvlak (y ca. 3,5); buiten de kilgoten blijft het lichaam onder het hoofddakvlak (verborgen).
    Dakrand precies als stap 05 (s05_dak.dakrand): boeiboord 0,12 met zinken kraal, zinken bakgoot 0,11 breed
    achter het boeiboord, dakpakket tot 0,29 uit de 'gevellijn' (hier: de vloerrand), onderkant +2,615."""
    voet = box(X0, Y0, X1, 10.0)                       # de vloerrand speelt de rol van de gevellijn
    buf = lambda d: voet.buffer(d, join_style=2, mitre_limit=10.0)
    ring = lambda d0, d1: buf(d1).difference(buf(d0))
    z_on = GOOT + Z_ONDER_DAK
    hs = [[-1, 0, 0, X0 - D_GOOT], [1, 0, 0, -(X1 + D_GOOT)], [0, -1, 0, Y0 - D_GOOT], [0, 1, 0, -(NOK_Y + 0.30)],
          [-TAN_V, 0, 1, -(Z_RAND - TAN_V * DX0)],            # linker vlak  z <= Zr + t (x - DX0)
          [TAN_V, 0, 1, -(Z_RAND + TAN_V * DX1)],             # rechter vlak z <= Zr + t (DX1 - x)
          [0, -TAN_V, 1, -(Z_RAND - TAN_V * DY0)],            # voorvlak     z <= Zr + t (y - DY0)
          [0, 0, 1, -NOK], [0, 0, -1, z_on],
          [0, TAN_HOOFD, -1, Z_RAND + TAN_HOOFD * OV - 0.25]]  # z >= hoofddakvlak - 0,25
    lichaam = halfruimtes(hs, (DAK_XM, -1.0, (z_on + Z_RAND) / 2))
    add(m, lichaam, "S07_Dak", "dak")

    voor = box(-50, -50, 50, -OV)                      # boeiboord en kraal tot de hoek met het hoofddak
    tot_goot = box(-50, -50, 50, -D_GOOT)              # de goot opzij loopt door in de hoofdgoot
    delen = {
        "boeiboord": (ring(OV - T_BOEI, OV).intersection(voor), 0.0, H_BOEI),
        "goot_bodem": (ring(D_GOOT - 0.005, OV - T_BOEI).intersection(tot_goot), 0.02, 0.035),
        "goot_achter": (ring(D_GOOT - 0.005, D_GOOT + 0.005).intersection(tot_goot), 0.02, 0.12),
        "kraal": (ring(OV - T_BOEI - 0.007, OV + 0.007).intersection(voor), H_BOEI, H_BOEI + 0.012),
    }
    mesh = {k: kern.extrude(g, GOOT + z0, GOOT + z1) for k, (g, z0, z1) in delen.items()}
    add(m, mesh["boeiboord"], "S07_Dak_Boeiboord", "boeiboord")
    add(m, samen([mesh["goot_bodem"], mesh["goot_achter"], mesh["kraal"]]), "S07_Dak_Bakgoot", "zink")

    # kilgoten: zinken strook op beide dakvlakken langs de killijn, vanaf de goothoek smal toelopend naar de nok
    stroken = []
    top = np.array([DAK_XM, NOK_Y, NOK])
    for kant in (-1, 1):
        xe = DX0 if kant < 0 else DX1
        p0 = np.array([xe, -OV, Z_RAND])
        dvec = (top - p0) / np.linalg.norm(top - p0)
        p0 = p0 + dvec * ((OV - D_GOOT) / abs(dvec[0]))        # begin waar de killijn het dakpakket in gaat
        n_v = np.array([kant * TAN_V, 0.0, 1.0])
        n_h = np.array([0.0, -TAN_HOOFD, 1.0])
        for n_, zijde in ((n_v, -kant), (n_h, kant)):
            n_ = n_ / np.linalg.norm(n_)
            e_ = np.cross(n_, dvec)
            e_ /= np.linalg.norm(e_)
            if np.sign(e_[0]) != np.sign(zijde):
                e_ = -e_
            w0 = 0.14
            pts = [p0, p0 + e_ * w0, top - dvec * 0.25 + e_ * 0.03, top - dvec * 0.02]
            pts = [p + n_ * 0.006 for p in pts]
            stroken.append(hull(pts + [p + n_ * 0.004 for p in pts]))
    add(m, samen(stroken), "S07_Dak_Kilgoten", "zink")


# ------------------------------------------------------------------------------------------------
def bouw(m: kern.Model):
    n, w = vloer(m)
    onderbouw(m)
    palen_en_balken(m)
    opt = trap(m)
    hekwerk(m)
    plafond(m)
    lamp(m)
    dak(m)

    f = lambda v: f"{v:.2f}".replace(".", ",")
    m.detail(31, "gebouwd", f"eigen schilddak, drie vlakken met dezelfde helling ({np.degrees(np.arctan(TAN_V)):.1f} gr); "
                            f"nok haaks op de voorgevel op +3,65 (afspraken nok_veranda, p2 '365'), van y {f(NOK_V_Y0)} tot "
                            f"y {f(NOK_Y)} waar hij het voorste vlak van het hoofddak (13,5 gr, nok +3,75) raakt; "
                            f"kilgoten van de binnenhoeken ({f(DX0)}/{f(DX1)}, -0,43) naar dat eindpunt. "
                            "Nok 1,05 boven de goot")
    m.detail(32, "gebouwd", "goot (onderkant boeiboord) op +2,60 zoals het hoofddak; dakrand gelijk aan stap 05: "
                            "boeiboord donkergroen 0,12 x 0,025 met zinken kraal, zinken bakgoot 0,11 breed (bodem "
                            "+2,635), dakpakket tot 0,29 uit de vloerrand; overstek 0,43 voor en opzij; de zijgoten "
                            "lopen in de binnenhoeken door tot de hoofdgoot (L-hoek), die loost op regenpijp 47 (x 10,19)")
    m.detail(59, "gebouwd", "witte bollamp (globe 0,17) met rozet en kraag vrijwel tegen het plafond, onderkant "
                            "ca. +2,40, x 6,70 y -0,80 (boven de voordeur; p3/p4)")
    m.detail(79, "gebouwd", "veranda x 3,50-9,84 (6,34 breed), 2,00 diep (besluit, p2)")
    m.detail(80, "gebouwd", "midden voor de gevel: 3,50 uit links, 3,53 uit rechts")
    m.detail(81, "gebouwd", "palen 0,15 x 0,15, wit, van vloer tot balklaag (+2,49); lichte balklaag 0,12 x 0,11 tot +2,60 (foto's)")
    m.detail(82, "gebouwd", "vier palen op y -1,90: hoekpalen x 3,62 / 9,76 (p2), trappalen x 5,00 / 8,35 volgens de foto's p3/p4 "
                            "(p2 meet 5,20 / 8,14; open vraag); tussenafstanden 1,38 / 3,35 / 1,41")
    m.detail(83, "gebouwd", f"{n} losse planken van {f(w - 0.006)} haaks op de gevel, met naden en "
                            "overstekende koppen; randbalk eronder")
    m.detail(84, "gebouwd", f"open trap x 5,17-8,17 (3,0 breed, gecentreerd op x 6,67) tussen twee trapbomen: 3 gelijke optreden "
                            f"van {f(opt)} van vloerpeil tot het maaiveld (ca. -0,50), 2 treden van 0,24 diep (p2: lijnen op "
                            "y -2,19 / -2,42) van elk twee planken, het maaiveld als derde; geen stootborden (p3), "
                            "steunpootjes onder de onderste trede")
    m.detail(85, "gebouwd", "hekwerk tussen hoekpaal en trappaal: 4 witte planken onder een brede dichte bovenregel "
                            "(+0,68 tot +0,90), zoals de foto's p3/p4 (en p2) tonen; voor licht van kleur (p3)")
    m.detail(86, "gebouwd", "zijkanten met hetzelfde hekwerk van de hoekpaal tot de gevel, met tussenstijl")
    m.detail(87, "gebouwd", "donkere bloembakken (0,22 x 0,22) als bovenregel van de zijhekken, met aarde en lage "
                            "planten met bloemetjes (tot ca. +1,0); voor een lichte dichte bovenregel zonder planten, "
                            "zoals p3 (op p3 heeft alleen de zijkant een donkere bak)")
    m.detail(88, "gebouwd", "4 witte planken van 0,10 met 0,06 tussenruimte (+0,04 tot +0,62), zoals de foto's p3/p4 "
                            "tonen (besluit 2e ronde), brede bovenregel 0,22 hoog (voor licht, opzij donkere bloembak); "
                            "onderbroken bij de trap")
    m.detail(89, "gebouwd", "gemetselde poer 0,24 x 0,24 onder de paal rechtsvoor, van het maaiveld tot onder de "
                            "randbalk (-0,20); ook linksvoor (aanname)")
    m.detail(90, "gebouwd", "dichte donkere onderbouw van losse verticale delen (0,12 met naden van 8 mm) met een "
                            "achterwand, tussen randbalk en maaiveld, voor en opzij")
    m.detail(91, "gebouwd", "beschot van delen van ca. 0,09 evenwijdig aan de gevel, onderkant +2,60, onder het hele "
                            "verandadak tot de boeiboorden")

    m.aanname("nok verandadak +3,65 (besluit, afspraken nok_veranda); hij eindigt waar hij het voorste "
              "hoofddakvlak raakt (y ca. 3,5), 0,10 onder de hoofdnok", (31,))
    m.aanname("verandadak: alle drie de vlakken dezelfde helling (14,8 gr, iets steiler dan het hoofddak 13,5 gr); "
              "de twee kilgoten komen samen in het eindpunt van de verandanok", (31,))
    m.aanname("overstek verandadak 0,43 voor en opzij (p1; past op p3 met teruggerekende camera; p2 tekent "
              "voor bijna geen overstek) - akkoord als aanname (2e ronde)", (31, 32))
    m.aanname("palen 0,15 x 0,15 op +0 tot +2,49 onder een witte balklaag 0,12 x 0,11", (81,))
    m.aanname("vloerplanken 0,12 breed, 0,028 dik; randbalk 0,035 x 0,17", (83,))
    m.aanname("hekwerk: 4 planken 0,10 hoog op +0,04/+0,20/+0,36/+0,52; bloembak +0,68 tot +0,90 als brede "
              "bovenregel; planken aan de buitenkant van tussenstijlen", (85, 88))
    m.aanname("poeren van kale baksteen (akkoord als aanname, 2e ronde); ook onder de paal linksvoor (op p4 vaag "
              "zichtbaar); onder de trappalen verborgen poeren", (89,))
    m.aanname("onderbouw en randbalk donker hout (verticale delen), zoals p3", (90,))
    m.aanname("binnenhoeken: de zijgoot van het verandadak loopt door tot y -0,29 en vormt met de hoofdgoot een "
              "L-hoek met regenpijp 47 (stap 05, x 10,19); het verandadakpakket ligt over het restje hoofdgoot "
              "tussen x 3,50/9,84 en de L-hoek (geen uitsparing meer)", (32,))
    m.aanname("beschot verandaplafond in materiaal 'overstek' (= gevelkleur), 0,02 dik, net als het overstekbeschot "
              "van stap 05; delen van ca. 0,09 met verspringende stuiknaden", (91,))
    m.aanname("trappalen op x 5,00 en 8,35 volgens de foto's p3/p4 (de foto's zijn leidend bij de veranda; p2 "
              "meet 5,20 / 8,14; open vraag); trap van 3,0 m gecentreerd op x 6,67 (5,17-8,17) zodat hij netjes "
              "tussen de trappalen past (afspraken.veranda.trap: 5,23-8,22)", (82, 84))
    m.aanname("bovenregel voor licht grijs-wit en zonder planten (p3); donkere bloembakken met planten alleen "
              "opzij", (85, 87))
    m.aanname("bloembakken met lage planten: groene pollen met rode bloemetjes (niet op de foto's te zien, "
              "wel getekend op p2) - akkoord als aanname (2e ronde)", (87,))
