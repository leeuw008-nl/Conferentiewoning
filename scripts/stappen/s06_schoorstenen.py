"""Stap 06 - Schoorstenen.

Twee gemetselde schoorstenen op de nok van het hoofddak (y 3,93): links op x 5,10 (boven het rookkanaal van
de keuken, besluit 21-12-2026) en rechts op x 9,00 (boven de hoekhaard van de woonkamer).

Per schoorsteen (bronnen p1 voor-, achter- en zijgevels; p2 rechterzijgevel; p4 en p5 foto's):
  - romp 0,60 x 0,60 in baksteen, van ruim onder het dakvlak tot de afdekplaat;
  - rookopening onder de afdekplaat: in alle vier de gevels een sparing 0,32 breed en 0,15 hoog (p1 toont
    het rechthoekje in de voor-, achter- en beide zijgevels); de romp draagt de plaat daar op vier hoekpenanten;
  - rookkanaal 0,24 x 0,24 binnen in de romp, met een berookte bodem ruim onder de opening;
  - betonnen afdekplaat 0,75 x 0,75, 0,12 dik, bovenkant licht afwaterend (p1 kraag; p2 schuine top);
  - loodslabben: opstand rondom de romp en een slab op het dakvlak, beide gevolgd langs de nok (geen kieren);
  - zinken pijp 0,15 diam. door de afdekplaat met stormkraag, verbindingsmof en een kegelvormig regenkapje
    op drie beugels (p2: dunne pijp met kapje; p4, p5: metalen pijp op de gemetselde schoorsteen).

Hoogtes (nok +3,75, besluit 21-12-2026): p1 meet de bovenkant van de plaat 0,535-0,61 boven de nok (gemiddeld
0,57) -> +4,32; plaat 0,12 -> onderkant +4,20; rookopening +4,05 tot +4,20. Pijp met kapje tot +5,10
(p2: 0,8 boven de schoorsteentop, 1,28-1,35 boven de nok).

De dakaansluiting wordt gemeten op het actuele hoofddak van stap 05 (S05_Dak_Hoofdgebouw, verticale
doorsnijding van de driehoeken); bestaat dat niet, dan volgt het dakvlak uit de afspraken.
Binnen (onder het dak) wordt niets gebouwd: kanaal, hoekhaard en fornuis zijn stap 14.
"""
from __future__ import annotations

import numpy as np
import trimesh
from shapely.geometry import Polygon

import kern

STAP = "06"
TITEL = "Schoorstenen"

kern.MATERIALEN.setdefault("afdekplaat", (0.60, 0.59, 0.56))   # betonnen afdekplaat (grijs)
kern.MATERIALEN.setdefault("lood", (0.35, 0.35, 0.36))          # loodslabben, donkergrijs (p5: niet opvallend)
kern.MATERIALEN.setdefault("roet", (0.05, 0.05, 0.05))          # berookt binnenwerk van het kanaal

# ---------------------------------------------------------------------------------------------
# Maten
# ---------------------------------------------------------------------------------------------
D = kern.A["dak_hoofdgebouw"]
NOK = D["nok"]["z"]                               # 3,75
Y_NOK = D["nok"]["y"]                             # 3,93
OV = D["overstek"]
Z_DAKRAND = D["dakvlak_bovenkant_dakrand"]
TAN = (NOK - Z_DAKRAND) / (kern.BY / 2 + OV)

ROMP = kern.A["schoorsteen_vorm"]["romp"]         # 0,60
KAP = kern.A["schoorsteen_vorm"]["kap"]           # 0,75
BOVEN_NOK = 0.57                                  # p1: bovenkant plaat 0,535-0,61 boven de nok (4 gevels)
Z_KAP = round(NOK + BOVEN_NOK, 2)                 # 4,32
H_PLAAT = 0.12                                    # p1: plaat 0,127-0,135 dik
H_PLAAT_RAND = 0.09                               # rand van de plaat; daarboven afwaterend tot Z_KAP
Z_PLAAT = Z_KAP - H_PLAAT                         # 4,20: onderkant plaat
OPENING_B = 0.32                                  # p1 voor/achter 0,32 (zijgevels 0,36)
OPENING_H = 0.15                                  # p1 0,14-0,17
KANAAL = 0.24                                     # binnenmaat rookkanaal (aanname)
Z_KANAAL_BODEM = Z_PLAAT - OPENING_H - 0.20       # 3,85: berookte bodem, ruim onder de opening

R_PIJP = 0.075                                    # p5/p4: pijp +-0,15-0,16 diam.
Z_PIJP_TOP = 4.98
Z_KAPJE_RAND = 5.03
Z_KAPJE_TOP = 5.10                                # p2: pijp met kapje tot +-1,3 boven de nok
R_KAPJE = 0.17

LOOD_OPSTAND = 0.15                               # opstand tegen de romp, gemeten vanaf het dakvlak
LOOD_SLAB = 0.15                                  # slab op het dakvlak rondom de romp
T_LOOD = 0.006

SCHOORSTENEN = {s["naam"].capitalize(): (s["x"], s["y"]) for s in kern.A["schoorstenen"]}


# ---------------------------------------------------------------------------------------------
# Dakvlak
# ---------------------------------------------------------------------------------------------
def _dak_analytisch(x, y):
    dx = min(x + OV, kern.BX + OV - x)
    dy = min(y + OV, kern.BY + OV - y)
    return min(Z_DAKRAND + TAN * min(dx, dy), NOK)


def _dak_uit_model(m: kern.Model):
    """Driehoeken van S05_Dak_Hoofdgebouw in interne coordinaten (None als stap 05 ontbreekt)."""
    naam = "S05_Dak_Hoofdgebouw"
    if naam not in m.scene.graph.nodes:
        return None
    T, gname = m.scene.graph[naam]
    g = m.scene.geometry[gname]
    v = trimesh.transform_points(g.vertices, T)                  # glTF (wereld, met anker)
    a = kern.ANKER
    intern = np.column_stack([v[:, 0] + a["x"], -v[:, 2] + a["y"], v[:, 1] + a["z"]])
    tri = intern[g.faces]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    return tri[n[:, 2] > 1e-9]                                   # alleen naar boven gerichte vlakken


def maak_dakhoogte(m: kern.Model):
    tri = _dak_uit_model(m)
    if tri is None:
        return _dak_analytisch, "analytisch (afspraken; geen S05_Dak_Hoofdgebouw)"

    def z_dak(x, y):
        a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
        det = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
        ok = np.abs(det) > 1e-12
        l1 = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / np.where(ok, det, 1)
        l2 = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / np.where(ok, det, 1)
        l3 = 1 - l1 - l2
        e = -1e-7
        binnen = ok & (l1 >= e) & (l2 >= e) & (l3 >= e)
        if not binnen.any():
            return _dak_analytisch(x, y)
        z = l1 * a[:, 2] + l2 * b[:, 2] + l3 * c[:, 2]
        return float(z[binnen].max())
    return z_dak, "gemeten op S05_Dak_Hoofdgebouw"


def nokvorm(x0, x1, y0, y1, z_dak, dz_boven: float, z_onder: float) -> trimesh.Trimesh:
    """Massief blok over (x0..x1, y0..y1) waarvan de bovenkant het dakvlak + dz_boven volgt (zadelvorm
    over de nok), onderkant vlak op z_onder. Convex, dus via de convexe omhullende."""
    ys = [y0, y1] + ([Y_NOK] if y0 < Y_NOK < y1 else [])
    xs = [x0, x1]
    pts = []
    for x in xs:
        for y in ys:
            pts.append((x, y, z_dak(x, y) + dz_boven))
            pts.append((x, y, z_onder))
    return trimesh.convex.convex_hull(np.array(pts))


def cil(z0, z1, r, cx, cy, n=12):
    c = trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=n)
    c.apply_translation((cx, cy, (z0 + z1) / 2))
    return c


# ---------------------------------------------------------------------------------------------
# Bouw
# ---------------------------------------------------------------------------------------------
def schoorsteen(m: kern.Model, naam: str, cx: float, cy: float, z_dak) -> dict:
    h = ROMP / 2
    # laagste dakpunt onder de loodslab -> onderkant romp ruim daaronder (in het massieve dakpakket)
    rs = h + LOOD_SLAB
    z_min = min(z_dak(cx + sx * rs, cy + sy * rs) for sx in (-1, 1) for sy in (-1, 1))
    z_onder = z_min - 0.20

    # ---- romp met rookopening en kanaal ----
    romp = kern.blok(cx - h, cx + h, cy - h, cy + h, z_onder, Z_PLAAT)
    zo = Z_PLAAT - OPENING_H
    b2 = OPENING_B / 2
    snij = [kern.blok(cx - b2, cx + b2, cy - h - 0.1, cy + h + 0.1, zo, Z_PLAAT + 0.01),     # voor/achter
            kern.blok(cx - h - 0.1, cx + h + 0.1, cy - b2, cy + b2, zo, Z_PLAAT + 0.01),     # zijkanten
            kern.blok(cx - KANAAL / 2, cx + KANAAL / 2, cy - KANAAL / 2, cy + KANAAL / 2,
                      Z_KANAAL_BODEM, Z_PLAAT + 0.01)]
    romp = kern.verschil(romp, snij)
    m.add(romp, f"S06_Schoorsteen_{naam}_Romp", "schoorsteen")
    k2 = KANAAL / 2
    m.add(kern.blok(cx - k2, cx + k2, cy - k2, cy + k2, Z_KANAAL_BODEM - 0.02, Z_KANAAL_BODEM + 0.002),
          f"S06_Schoorsteen_{naam}_Kanaal_Roet", "roet")

    # ---- afdekplaat: rand 0,09 recht, daarboven afwaterend naar een vlak van 0,55 ----
    p = KAP / 2
    q = 0.275
    pts = [(cx + sx * p, cy + sy * p, z) for sx in (-1, 1) for sy in (-1, 1) for z in (Z_PLAAT, Z_PLAAT + H_PLAAT_RAND)]
    pts += [(cx + sx * q, cy + sy * q, Z_KAP) for sx in (-1, 1) for sy in (-1, 1)]
    plaat = trimesh.convex.convex_hull(np.array(pts))
    # druiprand: groefje 0,02 onder de plaat, 0,04 binnen de rand
    groef = kern.verschil(kern.blok(cx - p + 0.035, cx + p - 0.035, cy - p + 0.035, cy + p - 0.035,
                                    Z_PLAAT - 0.01, Z_PLAAT + 0.012),
                          [kern.blok(cx - p + 0.05, cx + p - 0.05, cy - p + 0.05, cy + p - 0.05,
                                     Z_PLAAT - 0.02, Z_PLAAT + 0.02)])
    plaat = kern.verschil(plaat, [groef])
    # gat voor de pijp
    plaat = kern.verschil(plaat, [cil(Z_PLAAT - 0.05, Z_KAP + 0.05, R_PIJP + 0.003, cx, cy, 12)])
    m.add(plaat, f"S06_Schoorsteen_{naam}_Afdekplaat", "afdekplaat")

    # ---- loodslabben: opstand tegen de romp + slab op het dakvlak ----
    hl = h + T_LOOD
    opstand = nokvorm(cx - hl, cx + hl, cy - hl, cy + hl, z_dak, LOOD_OPSTAND, z_onder + 0.05)
    slab = nokvorm(cx - rs, cx + rs, cy - rs, cy + rs, z_dak, 0.012, z_min - 0.06)
    m.add(trimesh.util.concatenate([opstand, slab]), f"S06_Schoorsteen_{naam}_Loodslab", "lood")

    # ---- zinken pijp met stormkraag, mof en regenkapje ----
    delen = [cil(Z_KANAAL_BODEM + 0.05, Z_PIJP_TOP, R_PIJP, cx, cy),
             cil(Z_KAP - 0.02, Z_KAP + 0.05, R_PIJP + 0.03, cx, cy),       # stormkraag op de plaat
             cil(Z_KAP + 0.05, Z_KAP + 0.07, R_PIJP + 0.012, cx, cy),
             cil(4.66, 4.70, R_PIJP + 0.006, cx, cy),                       # verbindingsmof
             cil(Z_PIJP_TOP - 0.03, Z_PIJP_TOP, R_PIJP + 0.004, cx, cy)]    # opgezette rand bovenaan
    kegel = trimesh.creation.cone(radius=R_KAPJE, height=Z_KAPJE_TOP - Z_KAPJE_RAND, sections=12)
    kegel.apply_translation((cx, cy, Z_KAPJE_RAND))
    delen.append(kegel)
    for i in range(3):                                                     # drie beugels pijp -> kapje
        a = np.radians(90 + 120 * i)
        u = np.array([np.cos(a), np.sin(a)])
        r0, r1 = R_PIJP - 0.004, R_PIJP + 0.035
        t = np.array([-u[1], u[0]]) * 0.008
        c = np.array([cx, cy])
        poly = [c + u * r0 - t, c + u * r1 - t, c + u * r1 + t, c + u * r0 + t]
        delen.append(kern.extrude(Polygon(poly), Z_PIJP_TOP - 0.06, Z_KAPJE_RAND + 0.01))
    m.add(trimesh.util.concatenate(delen), f"S06_Schoorsteen_{naam}_Pijp", "zink")

    return {"z_onder": z_onder, "z_min": z_min, "z_nok": z_dak(cx, Y_NOK),
            "z_voor": z_dak(cx, cy - h), "z_achter": z_dak(cx, cy + h)}


def bouw(m: kern.Model):
    z_dak, herkomst = maak_dakhoogte(m)
    info = {k: schoorsteen(m, k, x, y, z_dak) for k, (x, y) in SCHOORSTENEN.items()}
    # controle: analytisch dakvlak tegen het gemeten dakvlak
    afw = max(abs(z_dak(x + dx, y + dy) - _dak_analytisch(x + dx, y + dy))
              for (x, y) in SCHOORSTENEN.values() for dx in (-0.45, 0, 0.45) for dy in (-0.45, 0, 0.45))
    L, R = info["Links"], info["Rechts"]
    xl, xr = SCHOORSTENEN["Links"][0], SCHOORSTENEN["Rechts"][0]

    m.detail(33, "gebouwd", f"twee gemetselde schoorstenen op de nok (y {Y_NOK:.2f}), x {xl:.2f} en {xr:.2f}; "
             f"dakvlak {herkomst} (afwijking t.o.v. afspraken max {afw * 1000:.0f} mm)")
    m.detail(34, "gebouwd", f"romp {ROMP:.2f} x {ROMP:.2f} baksteen; afdekplaat {KAP:.2f} x {KAP:.2f}, {H_PLAAT:.2f} dik, "
             f"onderkant +{Z_PLAAT:.2f}, bovenkant +{Z_KAP:.2f} ({BOVEN_NOK:.2f} boven de nok, p1), licht afwaterend, "
             f"met druiprand; rookopening (besluit) in alle vier de zijden {OPENING_B:.2f} breed x {OPENING_H:.2f} hoog "
             f"(+{Z_PLAAT - OPENING_H:.2f} tot +{Z_PLAAT:.2f}) direct onder de plaat, schoon en open (romp waterdicht, snijders verenigd afgetrokken); de plaat rust op vier hoekpenanten van 0,14; rookkanaal {KANAAL:.2f} x {KANAAL:.2f} "
             f"met berookte bodem op +{Z_KANAAL_BODEM:.2f}")
    m.detail(35, "gebouwd", f"linker schoorsteen op x {xl:.2f} (besluit: boven het rookkanaal, +-5,1 uit de "
             "linkergevel; p1 gevels tekenen hem op 4,38-4,49)")
    m.detail(36, "gebouwd", f"rechter schoorsteen op x {xr:.2f} (p1 voorgevel 8,89, achtergevel 9,01; "
             "plattegrond: ruitje in de hoekhaard op x 8,96)")
    m.detail(37, "gebouwd", f"zinken pijp {2 * R_PIJP:.2f} diam. door de afdekplaat met stormkraag en mof, top "
             f"+{Z_PIJP_TOP:.2f}; kegelvormig regenkapje {2 * R_KAPJE:.2f} diam. op drie beugels, top "
             f"+{Z_KAPJE_TOP:.2f}; pijp {Z_PIJP_TOP - Z_KAP:.2f}-{Z_KAPJE_TOP - Z_KAP:.2f} boven de plaat (p2: +-0,8 boven de schoorsteentop; de foto's p4/p5 suggereren langer, open vraag); op beide schoorstenen (besluit: pijp erop)")
    m.detail(38, "gebouwd", "romp in baksteen (materiaal 'schoorsteen', baksteentextuur), metalen (zinken) pijp "
             f"erop; loodslabben: opstand {LOOD_OPSTAND:.2f} tegen de romp en slab {LOOD_SLAB:.2f} op het dakvlak, "
             "langs de nok geknikt, zonder kieren (romp loopt door tot "
             f"+{L['z_onder']:.2f} / +{R['z_onder']:.2f}, in het dakpakket)")
    m.detail(103, "deels", f"linker schoorsteen staat boven het kanaal (x {xl:.2f}); het kanaal zelf "
             "(p1 plattegrond: blokje op x 5,03-5,28, y +-4,6-4,8, dus achter de nok) binnen en onder het dak "
             "is stap 14 (gesleept naar de nok)")

    m.aanname(f"bovenkant afdekplaat +{Z_KAP:.2f} = nok + {BOVEN_NOK:.2f} (gemiddelde van p1 voor 0,59, achter "
              "0,56, links 0,535, rechts 0,61); plaat 0,12 dik", (34,))
    m.aanname("rookopening in alle vier de zijden (p1 tekent het rechthoekje in alle vier de gevels), "
              "0,32 x 0,15, direct onder de plaat; de plaat rust daar op vier hoekpenanten van 0,14", (34,))
    m.aanname("afdekplaat van grijs beton, bovenkant afwaterend (0,09 rand, 0,03 verloop): verbindt de vlakke "
              "kraag van p1 met de schuine top van p2", (34,))
    m.aanname(f"pijp {2 * R_PIJP:.2f} diam. zink (p4/p5 +-0,15); top met kapje +{Z_KAPJE_TOP:.2f} volgens p2 "
              "(0,8 boven de schoorsteen); de foto's p4/p5 suggereren een langere pijp (+-1,1-1,3)", (37,))
    m.aanname("kapje als kegelvormige regenkap op drie beugels (p2 tekent een kort haakje; p5 een verbreding "
              "bovenaan)", (37,))
    m.aanname("beide schoorstenen krijgen dezelfde pijp (p2 toont er een; beide liggen in p2 achter elkaar)", (37,))
    m.aanname("loodslabben: opstand 0,15 en slab 0,15 rondom, donkergrijs lood (op p5 niet te zien)", (38,))
    m.aanname("rookkanaal 0,24 x 0,24 binnen de romp; de kanalen lopen in de kap schuin naar de nok "
              "(p1 plattegrond: kanaal keuken y +-4,7, haard y +-4,4): stap 14", (103, 35, 36))
