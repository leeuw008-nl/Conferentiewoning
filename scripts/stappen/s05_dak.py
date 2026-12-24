"""Stap 05 - Dak en afwatering.

Hoofddak: schilddak (nok +3,75 van x 3,93 tot 9,44 op y 3,93), overstek 0,43 rondom, helling 13,5 graden,
gladde grijze bitumen. Dakrand: gesloten overstek (beschot) op +2,60, donkergroen boeiboord 0,12 hoog,
zinken bakgoot achter het boeiboord met een zinken kraal over het boeiboord. Regenpijpen (zink).

Dak van uitbouw en erker: goot +3,15, nok op +3,65 die bij y 4,35 uit het hoofddak komt (p2: 4,41) en doorloopt tot
het begin van de erker (y 10,61) en daar eindigt in een punt; vanuit dat punt zakken vijf driehoekige
schilden naar de vijf erkerzijden (p2 gevel: verticale hoeklijn bij y 10,59, hoeklijnen naar 11,6 en 12,6).
De zijvlakken van het uitbouwdak lopen dood in het hoofddak (kilgoten van zink); boven de lagere
hoofddakgoot ontstaan driehoekige wangstukken. Rookpijp van de kachel door het linker dakvlak.

Bronnen: p1 gevels (overstek, boeiboord), p2 gevel (peilen 260/315/365, hoeklijnen erkerdak, 'mastiek'),
p3/p4 (regenpijp naast de veranda), p5 (rechtsachter: kleuren, regenpijp rechts naast de uitbouw,
rookpijp, erkerdak). Grenzen: verandadak (stap 07) tussen x 3,50 en 9,84 aan de voorkant; schoorstenen (stap 06).
"""
from __future__ import annotations

import numpy as np
import trimesh
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import kern

STAP = "05"
TITEL = "Dak en afwatering"

# ---------------------------------------------------------------------------------------------
# Maten
# ---------------------------------------------------------------------------------------------
D = kern.A["dak_hoofdgebouw"]
U = kern.A["uitbouw"]
P = kern.PEIL

OV = D["overstek"]                          # 0,43: buitenkant boeiboord uit de gevel
Z_GOOT = D["boeiboord"]["onderkant"]        # 2,60: onderkant boeiboord = bovenkant gevel
Z_DAKRAND = D["dakvlak_bovenkant_dakrand"]  # 2,70: dakvlak (doorgetrokken) op de buitenkant boeiboord
NOK = D["nok"]["z"]                         # 3,75 (besluit: p2 lijn 375)
Y_NOK = D["nok"]["y"]                       # 3,93
TAN = (NOK - Z_DAKRAND) / (kern.BY / 2 + OV)   # 0,241 -> 13,5 graden
DZ_RAND = Z_DAKRAND - Z_GOOT                # 0,10

Z_GOOT_U = P["goot_uitbouw"]                # 3,15
NOK_U = P["nok_uitbouw"]                    # 3,65: p2 lijn '365' begint bij de uitbouwnok (besluit)
X_U0, X_U1 = U["x"]                         # 4,80 - 8,57
X_UM = (X_U0 + X_U1) / 2                    # 6,685: as van de uitbouw
Y_ERKER0 = U["y"][1]                        # 10,61: begin erker = eind van de uitbouwnok (p2: 10,59)

# dakrandprofiel: d = afstand buiten de gevellijn (m), z t.o.v. de goot (onderkant boeiboord)
T_BOEI = 0.025                              # dikte boeiboord
H_BOEI = 0.12                               # hoogte boeiboord (p1 +-0,12)
D_BOEI = OV - T_BOEI                        # 0,405: binnenkant boeiboord
D_GOOT = 0.29                               # achterkant bakgoot = rand van het dakvlak
Z_BESCHOT = 0.02                            # dikte overstekbeschot
Z_ONDER_DAK = 0.015                         # onderkant dakpakket (overlapt het beschot)

VERANDA_X = tuple(kern.A["veranda"]["vloer"]["x"])   # 3,50 - 9,84: binnenhoeken met het verandadak (stap 07)
VERANDA_BOEI_X = (VERANDA_X[0] - OV, VERANDA_X[1] + OV)  # 3,07 - 10,27: buitenkant zijboeiboord verandadak

R_PIJP = 0.04                               # regenpijp diameter 80 mm (zink)
D_PIJP = 0.08                               # hart regenpijp uit de gevel

kern.MATERIALEN.setdefault("overstek", kern.MATERIALEN["gevel"])   # beschot onder de overstek (creme, p5)


# ---------------------------------------------------------------------------------------------
# Hulpfuncties
# ---------------------------------------------------------------------------------------------
def buf(p: Polygon, d: float) -> Polygon:
    return p.buffer(d, join_style=2, mitre_limit=10.0) if abs(d) > 1e-9 else p


def ring(p: Polygon, d0: float, d1: float):
    return buf(p, d1).difference(buf(p, d0))


def dakrand(m: kern.Model, voet: Polygon, z_goot: float, weg, naam: str, weg_boei=None, extra=None,
            extra_zink=()):
    """Overstekbeschot, boeiboord, zinken bakgoot en zinken kraal rondom 'voet' (gevellijn), hoeken in verstek.
    'weg' = gebied (plattegrond) waar de dakrand ontbreekt (veranda, uitbouw, in het hoofddak);
    'weg_boei' = eventueel ander gebied voor boeiboord en kraal (aansluiting op het verandadak)."""
    weg_boei = weg if weg_boei is None else weg_boei
    extra = extra or {}
    delen = {
        "beschot": (ring(voet, -kern.T_GEVEL, D_BOEI), 0.0, Z_BESCHOT),
        "boeiboord": (ring(voet, D_BOEI, OV), 0.0, H_BOEI),
        "goot_bodem": (ring(voet, D_GOOT - 0.005, D_BOEI), Z_BESCHOT, Z_BESCHOT + 0.015),
        "goot_achter": (ring(voet, D_GOOT - 0.005, D_GOOT + 0.005), Z_BESCHOT, 0.12),
        "kraal": (ring(voet, D_BOEI - 0.007, OV + 0.007), H_BOEI, H_BOEI + 0.012),
    }
    mesh = {k: kern.extrude(unary_union([g.difference(weg_boei if k in ("boeiboord", "kraal") else weg)]
                                        + extra.get(k, [])), z_goot + z0, z_goot + z1)
            for k, (g, z0, z1) in delen.items()}
    m.add(mesh["beschot"], f"S05_Dakrand_Beschot_{naam}", "overstek")
    m.add(mesh["boeiboord"], f"S05_Dakrand_Boeiboord_{naam}", "boeiboord")
    m.add(trimesh.util.concatenate([mesh[k] for k in ("goot_bodem", "goot_achter", "kraal") if mesh[k] is not None]
                                   + list(extra_zink)),
          f"S05_Dakrand_Bakgoot_{naam}", "zink")


def cil(a, b, r, n=12):
    return trimesh.creation.cylinder(radius=r, segment=[a, b], sections=n)


def bol(c, r):
    s = trimesh.creation.uv_sphere(radius=r, count=[6, 10])
    s.apply_translation(c)
    return s


def z_hoofddak(x, y):
    """Bovenkant hoofddakvlak (lager omhulsel van de vier dakvlakken)."""
    dx = min(x + OV, kern.BX + OV - x)
    dy = min(y + OV, kern.BY + OV - y)
    return min(Z_DAKRAND + TAN * min(dx, dy), NOK)


def regenpijp(m: kern.Model, naam: str, uitloop, hart, z_goot: float):
    """Uitloop in de bakgoot, zwanenhals onder 45 graden naar de gevel, pijp tot in het maaiveld, met beugels."""
    ux, uy = uitloop
    hx, hy = hart
    z_bodem = z_goot + Z_BESCHOT + 0.015
    z_a = z_goot - 0.08                              # net onder het beschot
    l = float(np.hypot(ux - hx, uy - hy))
    z_b = z_a - l
    z_eind = float(kern.maaiveld_z(hx, hy)) - 0.05
    rozet = trimesh.creation.cylinder(radius=R_PIJP * 1.6, height=0.006, sections=12)
    rozet.apply_translation((ux, uy, z_bodem + 0.003))
    delen = [cil((ux, uy, z_bodem + 0.005), (ux, uy, z_a), R_PIJP * 0.85), rozet,
             bol((ux, uy, z_a), R_PIJP * 0.85),
             cil((ux, uy, z_a), (hx, hy, z_b), R_PIJP * 0.85),
             bol((hx, hy, z_b), R_PIJP),
             cil((hx, hy, z_b), (hx, hy, z_eind), R_PIJP)]
    n = np.array([hx - ux, hy - uy]) / max(l, 1e-9)       # richting naar de gevel
    t = np.array([-n[1], n[0]]) * 0.015
    for zb in (z_b - 0.25, 1.3, 0.25):
        a = np.array([hx, hy])
        b = a + n * (D_PIJP + 0.01)
        delen.append(kern.extrude(Polygon([a - t, b - t, b + t, a + t]), zb - 0.012, zb + 0.012))
        beugel = trimesh.creation.cylinder(radius=R_PIJP + 0.006, height=0.025, sections=12)
        beugel.apply_translation((hx, hy, zb))
        delen.append(beugel)
    m.add(trimesh.util.concatenate(delen), f"S05_Regenpijp_{naam}", "zink")


# ---------------------------------------------------------------------------------------------
# Bouw
# ---------------------------------------------------------------------------------------------
def bouw(m: kern.Model):
    hoofd = kern.footprint_hoofd()

    # gebieden zonder hoofddakrand: veranda (stap 07) en uitbouw (geen achtergevel tussen 4,90 en 8,47)
    weg_hoofd = unary_union([box(VERANDA_X[0], -2.0, VERANDA_X[1], 0.0),
                             box(X_U0, kern.BY, X_U1, 20.0),
                             box(X_U0 + kern.T_GEVEL, kern.BY - kern.T_GEVEL - 0.01, X_U1 - kern.T_GEVEL, 20.0)])

    # ---- hoofddak: dakpakket tot de achterkant van de bakgoot ----
    z_rand_goot = Z_DAKRAND + TAN * (OV - D_GOOT)
    dak = kern.convex_schilddak(buf(hoofd, D_GOOT), z_rand_goot, TAN, NOK, Z_GOOT + Z_ONDER_DAK)
    dak = kern.verschil(dak, [kern.blok(VERANDA_X[0], VERANDA_X[1], -1.0, 0.0, Z_GOOT - 0.2, NOK),
                              kern.blok(X_U0, X_U1, kern.BY, kern.BY + 1.0, Z_GOOT - 0.2, 3.0)])
    m.add(dak, "S05_Dak_Hoofdgebouw", "dak")
    # boeiboord en kraal voor: tot de binnenkant van het zijboeiboord van het verandadak (x 3,095 / 10,245),
    # zodat ze in de L-hoek sluiten; goot en beschot lopen door tot x 3,50 / 9,84 (stap 07 laat die hoek vrij)
    weg_boei = unary_union([box(VERANDA_BOEI_X[0] + T_BOEI, -2.0, VERANDA_BOEI_X[1] - T_BOEI, 0.0),
                            box(X_U0, kern.BY, X_U1, 20.0)])
    # in de L-hoeken: strook onder het weggelaten boeiboord (y -0,43..-0,405) dichtzetten met beschot en goot
    hoeken = [box(VERANDA_BOEI_X[0] + T_BOEI, -OV, VERANDA_X[0], -D_BOEI + 0.001),
              box(VERANDA_X[1], -OV, VERANDA_BOEI_X[1] - T_BOEI, -D_BOEI + 0.001)]
    dakrand(m, hoofd, Z_GOOT, weg_hoofd, "Hoofdgebouw", weg_boei, {"beschot": hoeken, "goot_bodem": hoeken})

    # ---- uitbouw + erker ----
    erker = [tuple(p) for p in U["erker_buitenkant"]]
    y_start = Y_NOK + max(NOK - NOK_U, 0.0) / TAN           # waar de uitbouwnok uit het hoofddak komt
    voet_u = Polygon([(X_U0, Y_NOK)] + erker + [(X_U1, Y_NOK)])
    z_rand_u = Z_GOOT_U + DZ_RAND                             # 3,25 op de buitenkant boeiboord
    s_u = (NOK_U - z_rand_u) / (X_UM - (X_U0 - OV))           # helling zijvlakken uitbouw
    achter = box(-5, Y_NOK, 30, 30)
    buiten = buf(voet_u, OV).intersection(achter)
    pts = [(x, y, z) for x, y in list(buiten.exterior.coords)[:-1] for z in (z_rand_u, Z_GOOT_U + Z_ONDER_DAK)]
    pts += [(X_UM, y_start, NOK_U), (X_UM, Y_ERKER0, NOK_U)]
    romp = trimesh.convex.convex_hull(np.array(pts))
    binnen = kern.extrude(buf(voet_u, D_GOOT).intersection(achter), Z_GOOT_U - 0.1, NOK_U + 0.1)
    dak_u = trimesh.boolean.intersection([romp, binnen], engine="manifold")
    # vulstuk tussen hoofddak en uitbouwdak boven de doorgang (binnen de wangstukken)
    vul = kern.blok(X_U0 + 0.05, X_U1 - 0.05, Y_NOK, kern.BY, Z_DAKRAND, Z_GOOT_U + 0.02)
    dak_u = trimesh.boolean.union([dak_u, vul], engine="manifold")
    m.add(dak_u, "S05_Dak_Uitbouw", "dak")
    # de uitbouwdakrand eindigt met een zinken kopschot net boven het hoofddakvlak; daar loost de goot via een
    # spuwer door het boeiboord op het hoofddak (besluit). Ervoor: zinken afdekstrook over de rand van het dakpakket.
    y_w = Y_NOK + (NOK - 0.05 - Z_GOOT_U) / TAN                    # wangstuk: onderrand 0,05 in het hoofddak
    y_k = Y_NOK + (NOK - Z_GOOT_U) / TAN + 0.03                    # kopschot: beschot 0,007 boven het hoofddak
    zb = Z_GOOT_U + Z_BESCHOT + 0.015                              # bovenkant gootbodem
    z_top_rand = z_rand_u + s_u * (OV - D_GOOT)                    # bovenkant dakpakket op de rand (d 0,29)
    zink_u, beschot_u = [], []
    for teken, xw in ((-1, X_U0), (1, X_U1)):
        def xd(d0, d1):                                            # x-bereik op afstand d0..d1 buiten de wand
            a, b = xw + teken * d0, xw + teken * d1
            return min(a, b), max(a, b)
        zink_u.append(kern.blok(*xd(D_GOOT - 0.005, D_BOEI), y_k, y_k + 0.004, Z_GOOT_U + Z_BESCHOT,
                                Z_GOOT_U + H_BOEI))                                       # kopschot
        zink_u.append(kern.blok(*xd(D_GOOT + 0.02, OV + 0.10), y_k + 0.04, y_k + 0.09, zb + 0.005, zb + 0.03))  # spuwer
        y_a = Y_NOK + (NOK - z_top_rand - 0.02) / TAN              # afdekstrook vanaf waar de rand onder het dak zit
        pts = [(x, y, z) for x in xd(D_GOOT, D_GOOT + 0.006) for y, z in
               ((y_a, z_top_rand + 0.01), (y_k, z_top_rand + 0.01), (y_k, z_hoofddak(xw, y_k) - 0.02),
                (y_a, z_hoofddak(xw, y_a) - 0.02))]
        zink_u.append(trimesh.convex.convex_hull(np.array(pts)))
        x0, x1 = sorted((xw, xw - teken * kern.T_GEVEL))           # beschot op het wangstuk (boven de wand)
        beschot_u.append(box(x0, y_w, x1, y_k + 0.01))
    dakrand(m, voet_u, Z_GOOT_U, box(-5, -5, 30, y_k), "Uitbouw", extra={"beschot": beschot_u}, extra_zink=zink_u)

    # wangstukken: de uitbouwwand loopt boven het lagere hoofddak door tot de uitbouwgoot
    z_w = z_hoofddak(X_U0, kern.BY) - 0.05
    naar_xyz = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)   # (y,z,x) -> (x,y,z)
    for kant, (x0, x1) in (("Links", (X_U0, X_U0 + kern.T_GEVEL)), ("Rechts", (X_U1 - kern.T_GEVEL, X_U1))):
        w = kern.extrude(Polygon([(y_w, Z_GOOT_U), (kern.BY, Z_GOOT_U), (kern.BY, z_w)]), x0, x1)
        w.apply_transform(naar_xyz)
        m.add(w, f"S05_Wangstuk_Uitbouw_{kant}", "gevel")

    # zinken aansluitstrook (loodslabbe) waar wangstuk en uitbouwwand op het hoofddak staan: 0,12 op het dakvlak
    # en 0,10 opstand tegen de wand, van het eind van de uitbouwgoot tot de rand van het hoofddakpakket
    y0, y1 = Y_NOK + (NOK - Z_GOOT_U) / TAN, kern.BY + D_GOOT
    strook = []
    for teken, xw in ((-1, X_U0), (1, X_U1)):
        xs = sorted((xw, xw + teken * 0.12))
        xo = sorted((xw + teken * 0.001, xw + teken * 0.006))
        strook.append(trimesh.convex.convex_hull(np.array(
            [(x, y, z_hoofddak(xw, y) + dz) for x in xs for y in (y0, y1) for dz in (0.001, 0.005)])))
        strook.append(trimesh.convex.convex_hull(np.array(
            [(x, y, z_hoofddak(xw, y) + dz) for x in xo for y in (y0, y1) for dz in (-0.01, 0.10)])))
    m.add(trimesh.util.concatenate(strook), "S05_Dak_Aansluitstroken_Wangstuk", "zink")

    # kilgoten (zink) langs de lijnen waar de zijvlakken van het uitbouwdak het hoofddak raken
    kil = []
    z1 = z_rand_u + s_u * (OV - D_GOOT)
    for teken in (-1, 1):
        v0 = np.array([X_UM, y_start, NOK_U])
        v1 = np.array([X_UM + teken * (X_UM - (X_U0 - D_GOOT)), Y_NOK + (NOK - z1) / TAN, z1])
        r = (v1 - v0)[:2] / np.linalg.norm((v1 - v0)[:2])
        p = np.array([-r[1], r[0]])
        if p[1] > 0:
            p = -p                                                  # p wijst naar het hoofddak
        for kant, q in (("hoofd", p), ("uitbouw", -p)):
            a2 = v1[:2] + q * 0.16
            za = z_hoofddak(*a2) if kant == "hoofd" else z_rand_u + s_u * (X_UM - (X_U0 - OV) - abs(a2[0] - X_UM))
            tri = np.array([v0 + (0, 0, 0.006), v1 + (0, 0, 0.006), [a2[0], a2[1], za + 0.006]])
            f = [0, 1, 2] if np.cross(tri[1] - tri[0], tri[2] - tri[0])[2] > 0 else [0, 2, 1]
            kil.append(trimesh.Trimesh(tri, [f], process=False))
    m.add(trimesh.util.concatenate(kil), "S05_Dak_Kilgoten", "zink", double_sided=True)

    # rookpijp van de kachel (kachel tegen de linker uitbouwwand, afspraken.uitbouw.kachel)
    kx = sum(U["kachel"]["x"]) / 2
    ky = sum(U["kachel"]["y"]) / 2
    z_dak = z_rand_u + s_u * (kx - (X_U0 - OV))
    rook = [cil((kx, ky, Z_GOOT_U + 0.02), (kx, ky, 4.20), 0.065, 16),
            cil((kx, ky, z_dak - 0.03), (kx, ky, z_dak + 0.06), 0.13, 16),       # loodslab
            cil((kx, ky, z_dak + 0.06), (kx, ky, z_dak + 0.10), 0.08, 16),       # stormkraag
            cil((kx, ky, 4.17), (kx, ky, 4.20), 0.075, 16)]                      # verdikte rand bovenop
    m.add(trimesh.util.concatenate(rook), "S05_Rookpijp_Kachel", "zink")

    # regenpijpen
    goot_d = (D_GOOT + D_BOEI) / 2
    x47 = VERANDA_X[1] + goot_d        # 10,19: midden in de L-hoek van hoofdgoot en zijgoot verandadak
    regenpijp(m, "Voor_Rechts", (x47, -goot_d), (x47, -D_PIJP), Z_GOOT)                        # detail 47
    x48 = X_U1 + 0.11
    regenpijp(m, "Achter_Uitbouw", (x48, kern.BY + goot_d), (x48, kern.BY + D_PIJP), Z_GOOT)   # detail 48
    y_la = kern.BY - 0.16
    regenpijp(m, "Links_Achter", (-goot_d, y_la), (-D_PIJP, y_la), Z_GOOT)                    # aanname

    # ---------------------------------------------------------------------------------------------
    # rapportage
    # ---------------------------------------------------------------------------------------------
    hg = np.degrees(np.arctan(TAN))
    hu = np.degrees(np.arctan(s_u))
    m.detail(20, "gebouwd", f"peilen in het dak: goot (onderkant boeiboord) +{Z_GOOT:.2f}, goot uitbouw "
             f"+{Z_GOOT_U:.2f}, hoofdnok +{NOK:.2f} (p2 lijn 375, begint in de schoorsteen), uitbouwnok +{NOK_U:.2f} "
             "(p2 lijn 365) (besluit)")
    m.detail(21, "gebouwd", f"onderkant boeiboord en overstekbeschot op +{Z_GOOT:.2f} (= bovenkant gevel)")
    m.detail(22, "gebouwd", f"nok +{NOK:.2f} (besluit), x {D['nok']['x_van']}-{D['nok']['x_tot']} op y {Y_NOK}")
    m.detail(23, "gebouwd", f"schilddak rondom {hg:.1f} graden (dakvlak +{Z_DAKRAND:.2f} op de buitenkant "
             f"boeiboord, nok +{NOK:.2f}); dakpakket met dikte, onderkant +{Z_GOOT + Z_ONDER_DAK:.3f}")
    m.detail(24, "gebouwd", "nok 5,51 m lang (x 3,93-9,44); p1 afgemeten +-5,6")
    m.detail(25, "gebouwd", f"overstek {OV:.2f} rondom (buitenkant boeiboord), gesloten beschot op +{Z_GOOT:.2f}; "
             "onderbroken boven de veranda (beschot en goot x 3,50-9,84, boeiboord en kraal x 3,07-10,27; stap 07) "
             "en de uitbouw (x 4,80-8,57)")
    m.detail(26, "gebouwd", f"boeiboord {H_BOEI:.2f} hoog (+{Z_GOOT:.2f} tot +{Z_GOOT + H_BOEI:.2f}), "
             f"{T_BOEI:.3f} dik, met zinken kraal; hoeken in verstek gesloten. Bewuste afwijking van de afspraak "
             "(0,10): p1 toont +-0,12; voorstel boeiboord.hoogte = 0,12 in afspraken.json")
    m.detail(27, "gebouwd", "bitumen (mastiek): materiaal 'dak', glad, zonder pannen")
    m.detail(28, "gebouwd", "glad lichtgrijs dakvlak, schoon (geen mos)")
    m.detail(29, "aanname", "zinken bakgoot achter het boeiboord: 0,11 breed (0,29-0,405 uit de gevel), bodem "
             f"+{Z_GOOT + Z_BESCHOT + 0.015:.3f}, achterkant tot +{Z_GOOT + 0.12:.2f}; hoeken in verstek")
    m.detail(30, "gebouwd", "boeiboorden donkergroen (materiaal 'boeiboord'), hoofdgebouw en uitbouw")
    m.detail(47, "gebouwd", f"regenpijp zink 80 mm op x {x47:.2f} tegen de voorgevel, direct rechts van de "
             "veranda: uitloop in de L-hoek van hoofdgoot en zijgoot verandadak (p3, p4); zwanenhals, 3 beugels")
    m.detail(48, "gebouwd", f"regenpijp zink 80 mm tegen de achtergevel op x {x48:.2f}, in de hoek rechts naast "
             "de uitbouw (p5, genomen van rechtsachter). Bewijs onzeker: op p5 alleen een donkere streep in de hoek, "
             "mogelijk een algenstreep of klimplant")
    m.detail(39, "gebouwd", f"rookpijp kachel 0,13 diam. boven de kachel (x {kx:.2f}, y {ky:.2f}) door het "
             "linker dakvlak van de uitbouw tot +4,20, met loodslab en stormkraag; de pijp binnen "
             "(kachel tot +3,17) is stap 14")
    m.detail(133, "gebouwd", f"uitbouwgoot (onderkant boeiboord) +{Z_GOOT_U:.2f}, hoger dan de hoofdgoot")
    m.detail(134, "gebouwd", f"uitbouwnok +{NOK_U:.2f} komt bij y {y_start:.2f} uit het hoofddak (p2 4,41) en loopt door tot y {Y_ERKER0:.2f} "
             f"(begin erker); zijvlakken {hu:.1f} graden, zinken kilgoten, wangstukken boven het hoofddak")
    m.detail(135, "gebouwd", "erkerdak: vijf driehoekige schilden vanuit het nokeinde naar de vijf erkerzijden, "
             "overstek 0,43, zelfde boeiboord en bakgoot als het hoofddak, hoeken in verstek")
    m.detail(31, "andere stap", "verandadak: stap 07; hoofddakpakket, beschot en goot ontbreken tussen x 3,50 en "
             "9,84 (y < 0), boeiboord en kraal tussen 3,095 en 10,245 (sluiten in de L-hoek op het zijboeiboord); "
             "het hoofddakvlak is heel")
    m.detail(32, "andere stap", "verandagoot op +2,60: stap 07; de hoofdgoot loopt open door tot x 3,50 en 9,84, "
             "waar de zijgoten van het verandadak erop aansluiten")
    m.detail(33, "andere stap", "schoorstenen: stap 06 (geen sparingen in het dak gemaakt)")

    m.aanname(f"zijvlakken uitbouwdak (nok +3,65, goot +3,15) flauwer ({hu:.1f} graden) dan het hoofddak ({hg:.1f}); "
              "erkerschilden 10-12 graden", (134, 135))
    m.aanname("erkerdak als vijf schilden vanuit één nokpunt op y 10,61 (p2: verticale hoeklijn bij y 10,59, "
              "hoeklijnen naar y 11,6 en 12,6)", (135,))
    m.aanname("overstek uitbouw/erker 0,43 en boeiboord 0,12, gelijk aan het hoofddak", (135, 26))
    m.aanname("bakgootprofiel: 0,11 breed, +-0,09 diep, zinken kraal over het boeiboord", (29,))
    m.aanname("overstekbeschot horizontaal 0,02 dik, kleur als de gevel (creme, p5)", (25,))
    m.aanname(f"de uitbouwgoot eindigt aan beide zijden bij y {y_k:.2f} met een zinken kopschot net boven het "
              "hoofddak en loost via een spuwer door het boeiboord op het hoofddak (besluit 21-12); ervoor een "
              "zinken afdekstrook over de rand van het uitbouwdakpakket", (135,))
    m.aanname(f"wangstukken: de zijwanden van de uitbouw lopen boven het lagere hoofddak driehoekig door tot "
              f"de uitbouwgoot (y {y_w:.2f}-7,86), met een zinken aansluitstrook (0,12 op het dak, 0,10 opstand)", (134,))
    m.aanname("regenpijpen zink 80 mm, hart 0,08 uit de gevel, tot in het maaiveld; derde regenpijp "
              f"linksachter (linkergevel, y {y_la:.2f}) voor de linker goot (bevestigd 21-12)", (47, 48))
    m.aanname("rookpijp kachel 0,13 diameter, top +4,20 (p5: +-0,6 boven het nokpunt)", (39,))
