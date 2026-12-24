"""Stap 13 - Binnenwanden en -deuren: binnenwanden (0,08, vloer tot plafond), deuropeningen met kozijn en
lijstwerk, paneeldeuren als eigen node met het scharnier als oorsprong (klink als kind-node, draait mee),
een doorgeefluik tussen keuken en woonkamer, het plafond en eenvoudige plinten.

De indeling (wanden, deuren, draairichting, ruimtes) komt uit stap 12 (s12_indeling.py).
Plafond +2,50 in het hoofdgebouw (afspraken); in uitbouw en erker hoger (+2,80, aanname) omdat de erkerramen
met bovenlicht tot +2,66 doorlopen; een balk (latei) op de plek van de verdwenen achtergevel vangt de sprong op.
"""
from __future__ import annotations

import numpy as np
import trimesh
from shapely.geometry import box
from shapely.ops import unary_union

import kern
import s12_indeling as ind

STAP = "13"
TITEL = "Binnenwanden en -deuren"

kern.MATERIALEN.setdefault("binnenkozijn", (0.93, 0.92, 0.88))   # binnenkozijnen en lijstwerk (wit gelakt)
kern.MATERIALEN.setdefault("binnendeur", (0.86, 0.83, 0.74))     # paneeldeuren, lichte creme (aanname)
kern.MATERIALEN.setdefault("klink", (0.12, 0.11, 0.10))          # zwarte (bakeliet/ijzeren) klink en schild
kern.MATERIALEN.setdefault("binnenplint", (0.36, 0.27, 0.20))    # donker gebeitste plint (aanname)

T = kern.T_BINNEN
ZP = ind.Z_PLAFOND                    # 2,50
ZPU = ind.Z_PLAFOND_UITBOUW           # 2,80
T_PLAFOND = 0.03
H_OPENING = 2.10                      # ruwe opening binnendeur (incl. bovendorpel)
K = 0.05                              # breedte kozijnhout
LIJST_B, LIJST_T = 0.055, 0.014       # lijstwerk om de opening, beide zijden
BLAD_T = 0.04                         # dikte deurblad
SPEL = 0.003
Z_KLINK = 1.00
PLINT_H, PLINT_T = 0.08, 0.015
OV = 0.002                            # overlap tegen haarscheuren (T-naden)


# ---------------------------------------------------------------------------------------------
# hulpfuncties: wand-lokaal (u langs de wand, v dwars, hart c) -> intern
# ---------------------------------------------------------------------------------------------
def bx(as_, u0, u1, v0, v1, z0, z1):
    if as_ == "x":
        return kern.blok(u0, u1, v0, v1, z0, z1)
    return kern.blok(v0, v1, u0, u1, z0, z1)


def pt(as_, u, v, z=0.0):
    return (u, v, z) if as_ == "x" else (v, u, z)


def vec(as_, du, dv):
    return np.array([du, dv, 0.0]) if as_ == "x" else np.array([dv, du, 0.0])


def kozijn(d) -> list:
    """Kozijn (stijlen + bovendorpel, wanddiepte) en lijstwerk aan beide zijden."""
    as_, a, b, c = d["as_"], d["a"], d["b"], d["c"]
    h = T / 2
    delen = [bx(as_, a, a + K, c - h, c + h, 0, H_OPENING - K),
             bx(as_, b - K, b, c - h, c + h, 0, H_OPENING - K),
             bx(as_, a, b, c - h, c + h, H_OPENING - K, H_OPENING)]
    for s in (-1, 1):
        v0, v1 = sorted((c + s * h, c + s * (h + LIJST_T)))
        delen += [bx(as_, a - LIJST_B + 0.01, a + 0.01, v0, v1, 0, H_OPENING + LIJST_B - 0.01),
                  bx(as_, b - 0.01, b + LIJST_B - 0.01, v0, v1, 0, H_OPENING + LIJST_B - 0.01),
                  bx(as_, a - LIJST_B + 0.01, b + LIJST_B - 0.01, v0, v1, H_OPENING - 0.01,
                     H_OPENING + LIJST_B - 0.01)]
    return delen


def deurblad(d):
    """Paneeldeur (2 panelen per zijde), vlak met de wand aan de kant waar hij opendraait.
    Geeft (blad, klink, scharnier, blad_richting, open_naar, breedte, hoogte)."""
    as_, a, b, c, o = d["as_"], d["a"], d["b"], d["c"], d["open"]
    u0, u1 = a + K + SPEL, b - K - SPEL
    z0, z1 = 0.01, H_OPENING - K - SPEL
    vf = c + o * T / 2                    # wandvlak aan de draaikant
    v0, v1 = sorted((vf, vf - o * BLAD_T))
    vm = (v0 + v1) / 2
    delen = [bx(as_, u0, u1, v0, v1, z0, z1)]
    # panelen: rand 0,11, middenregel op 1,00-1,12; paneel 0,006 terug -> als opgezette lijst gemodelleerd
    rand, br = 0.11, u1 - u0
    for zz0, zz1 in ((0.20, 0.95), (1.17, z1 - 0.12)):
        for s in (-1, 1):
            vv0, vv1 = sorted((vm + s * BLAD_T / 2, vm + s * (BLAD_T / 2 + 0.006)))
            # vier lijstjes om het paneel
            delen += [bx(as_, u0 + rand, u1 - rand, vv0, vv1, zz0, zz0 + 0.025),
                      bx(as_, u0 + rand, u1 - rand, vv0, vv1, zz1 - 0.025, zz1),
                      bx(as_, u0 + rand, u0 + rand + 0.025, vv0, vv1, zz0 + 0.025, zz1 - 0.025),
                      bx(as_, u1 - rand - 0.025, u1 - rand, vv0, vv1, zz0 + 0.025, zz1 - 0.025)]
    blad = trimesh.util.concatenate(delen)
    # klink aan de slagkant, beide zijden: schild + nek + kruk (kruk wijst naar het scharnier)
    if d["scharnier"] == "a":
        us, richting = u1 - 0.065, +1        # slagkant bij b; kruk wijst naar -u (naar het scharnier)
    else:
        us, richting = u0 + 0.065, -1
    kl = []
    for s in (-1, 1):
        vb = vm + s * BLAD_T / 2
        sv0, sv1 = sorted((vb, vb + s * 0.006))
        kl.append(bx(as_, us - 0.022, us + 0.022, sv0, sv1, Z_KLINK - 0.13, Z_KLINK + 0.07))
        nv0, nv1 = sorted((vb, vb + s * 0.055))
        kl.append(bx(as_, us - 0.009, us + 0.009, nv0, nv1, Z_KLINK - 0.009, Z_KLINK + 0.009))
        kv0, kv1 = sorted((vb + s * 0.040, vb + s * 0.060))
        ku0, ku1 = sorted((us + 0.009 * richting, us - richting * 0.12))
        kl.append(bx(as_, ku0, ku1, kv0, kv1, Z_KLINK - 0.010, Z_KLINK + 0.010))
        # sleutelgat-plaatje onder de kruk (donker vlakje in het schild)
    klink = trimesh.util.concatenate(kl)
    if d["scharnier"] == "a":
        sch = pt(as_, u0, vf, 0.0)
        blad_r = vec(as_, 1, 0)
    else:
        sch = pt(as_, u1, vf, 0.0)
        blad_r = vec(as_, -1, 0)
    open_r = vec(as_, 0, o)
    return blad, klink, sch, blad_r, open_r, u1 - u0, z1 - z0


def kind_node(m: kern.Model, mesh, naam, mat, ouder, pivot):
    """Mesh als kind van een deur-node (draait mee). Zelfde omzetting als kern.Model.add, maar met de ouder."""
    import textures as _tx  # noqa: F401  (zelfde importvolgorde als kern)
    g = mesh.copy()
    g.apply_translation(-np.asarray(pivot, float))
    g.unmerge_vertices()
    g.apply_transform(kern.R_INTERN_NAAR_GLTF)
    g.vertex_normals = np.repeat(np.round(g.face_normals, 5), 3, axis=0)
    g.visual = trimesh.visual.TextureVisuals(uv=None, material=kern.material(mat))
    m.scene.add_geometry(g, node_name=naam, geom_name=naam, parent_node_name=ouder, transform=np.eye(4))
    m.rapporten[m.stap]["onderdelen"].append(naam)
    m.rapporten[m.stap]["driehoeken"] += len(g.faces)


# ---------------------------------------------------------------------------------------------
def bouw(m: kern.Model):
    # ---- wanden met deuropeningen en doorgeefluik ----
    # T-naden dicht: wanden 2 mm in de gevels en in het plafond; aansluitblokjes bij de sprong alkoof/uitbouw
    stukken = []
    for x0, x1, y0, y1 in ind.WANDEN.values():
        x0 = x0 - OV if abs(x0 - ind.X0) < 1e-6 else x0
        x1 = x1 + OV if abs(x1 - ind.X1) < 1e-6 else x1
        y0 = y0 - OV if abs(y0 - ind.Y0) < 1e-6 else y0
        y1 = y1 + OV if abs(y1 - ind.Y1) < 1e-6 else y1
        stukken.append(box(x0, y0, x1, y1))
    stukken += [box(ind.UX0 - OV, ind.Y1, ind.UX0 + T, kern.BY + OV),      # alkoofwand links in de gevelhoek
                box(ind.UX1 - T, ind.Y1, ind.UX1 + OV, kern.BY + OV)]      # alkoofwand rechts
    wand = kern.extrude(unary_union(stukken), 0.0, ZP + OV)
    snij = [bx(d["as_"], d["a"], d["b"], d["c"] - 0.1, d["c"] + 0.1, -0.05, H_OPENING) for d in ind.DEUREN]
    L = ind.LUIK
    lx0, lx1, ly0, ly1 = ind.WANDEN[L["wand"]]
    snij.append(kern.blok(lx0 - 0.1, lx1 + 0.1, L["a"], L["b"], L["z0"], L["z1"]))
    wand = kern.verschil(wand, snij)
    m.add(wand, "S13_Binnenwanden", "binnenwand")

    # ---- kozijnen en lijstwerk ----
    delen = []
    for d in ind.DEUREN:
        delen += kozijn(d)
    # doorgeefluik: kozijn rondom, vensterbank aan beide zijden
    c = (lx0 + lx1) / 2
    h = T / 2
    delen += [kern.blok(c - h, c + h, L["a"], L["a"] + 0.03, L["z0"], L["z1"]),
              kern.blok(c - h, c + h, L["b"] - 0.03, L["b"], L["z0"], L["z1"]),
              kern.blok(c - h, c + h, L["a"], L["b"], L["z1"] - 0.03, L["z1"]),
              kern.blok(c - h - 0.05, c + h + 0.05, L["a"] - 0.04, L["b"] + 0.04, L["z0"] - 0.025, L["z0"])]
    for s in (-1, 1):
        v0, v1 = sorted((c + s * h, c + s * (h + LIJST_T)))
        delen += [kern.blok(v0, v1, L["a"] - LIJST_B + 0.01, L["a"] + 0.01, L["z0"] - 0.025, L["z1"] + LIJST_B - 0.01),
                  kern.blok(v0, v1, L["b"] - 0.01, L["b"] + LIJST_B - 0.01, L["z0"] - 0.025, L["z1"] + LIJST_B - 0.01),
                  kern.blok(v0, v1, L["a"] - LIJST_B + 0.01, L["b"] + LIJST_B - 0.01, L["z1"] - 0.01,
                            L["z1"] + LIJST_B - 0.01)]
    m.add(trimesh.util.concatenate(delen), "S13_Binnenkozijnen", "binnenkozijn")

    # ---- deurbladen (eigen node, oorsprong = scharnier) met klink als kind-node ----
    for d in ind.DEUREN:
        blad, klink, sch, br, on, b, hgt = deurblad(d)
        naam = f"S13_Deur_{d['naam']}"
        m.deur(blad, naam, "binnendeur", scharnier=sch, blad_richting=br, open_naar=on, breedte=b, hoogte=hgt)
        m.node_extras[naam].update({"van": d["van"], "naar": d["naar"], "detail": d["detail"]})
        kind_node(m, klink, f"S13_Klink_{d['naam']}", "klink", naam, sch)

    # ---- plafond: hoofdgebouw +2,50, uitbouw/erker +2,80, latei op de plek van de oude achtergevel ----
    bc = kern.binnencontour()
    y_lat = kern.BY + 0.01                     # 1 cm voorbij de gevellijn: geen samenvallende vlakken met het dak
    pl = [kern.extrude(bc.intersection(box(-1, -1, 30, ind.Y1)).buffer(OV, join_style=2), ZP, ZP + T_PLAFOND),
          kern.extrude(bc.intersection(box(-1, y_lat - OV, 30, 30)).buffer(OV, join_style=2), ZPU, ZPU + T_PLAFOND),
          kern.blok(ind.UX0 - OV, ind.UX1 + OV, ind.Y1 - OV, y_lat, ZP, ZPU + T_PLAFOND)]
    m.add(trimesh.util.concatenate(pl), "S13_Plafond", "plafond")

    # ---- plinten langs alle wanden van elke ruimte, onderbroken bij deuren ----
    plint = []
    for naam, poly in ind.ruimtes().items():
        rand = poly.difference(poly.buffer(-PLINT_T, join_style=2))
        if naam == "Portaal":
            rand = rand.difference(box(0, ind.Y_DOUCHE - PLINT_T, 30, 30))   # geen plint op de douchelijn
        if naam == "Douchehoek":
            rand = rand.difference(box(0, 0, 30, ind.Y_DOUCHE + PLINT_T))
        plint.append(kern.extrude(rand, 0.0, PLINT_H))
    plint = trimesh.util.concatenate([p for p in plint if p is not None])
    gaten = [bx(d["as_"], d["a"] + 0.005, d["b"] - 0.005, d["c"] - 0.2, d["c"] + 0.2, -0.05, 0.3) for d in ind.DEUREN]
    gaten += [kern.sparing_snijder(s) for s in m.sparingen if s["type"] == "deur" and s["onderkant"] <= 0.01]
    gaten += [kern.blok(k["x"][0], k["x"][1], k["y"][0], k["y"][1], -0.05, 0.3) for k in ind.KASTEN.values()]
    plint = kern.verschil(plint, gaten)
    m.add(plint, "S13_Plinten", "binnenplint")

    # ---- rapportage ----
    dw = next(d for d in ind.DEUREN if d["naam"] == "WC_Rechts")
    blad_b = dw["b"] - dw["a"] - 2 * K - 2 * SPEL
    WC_R_VRIJ = (dw["c"] - T / 2) - blad_b - ind.WANDEN["Rechtsachter_Portaal"][1]
    r = ind.ruimtes()

    def mt(n):
        b = r[n].bounds
        return f"{b[2] - b[0]:.2f} x {b[3] - b[1]:.2f}".replace(".", ",")

    m.detail(17, "gebouwd", "dwarsstreepjes gelezen als deuropeningen (p1 en p2); 12 binnendeuren")
    m.detail(16, "gebouwd", "binnenwanden 0,08 dik, van 0 tot het plafond +2,50")
    m.detail(126, "aanname", "plafond +2,50 in het hoofdgebouw (afspraken); uitbouw en erker +2,80 vanwege de "
                             "bovenlichten tot +2,66; latei op de plek van de oude achtergevel")
    m.detail(93, "gebouwd", "woonkamer voorin 5,01 breed (x 4,18-9,19), alkoof x 4,98-8,39 (3,41, p2); de alkoofwanden "
                            "springen 8 cm in t.o.v. de uitbouw en eindigen met een kopse kant op de gevellijn")
    m.detail(95, "gebouwd", "deur woonkamer - gang links, draait naar de gang (scharnier voorzijde)")
    m.detail(96, "gebouwd", "deur woonkamer - kamer rechtsvoor, draait de kamer in, vrij van de bedden")
    m.detail(97, "gebouwd", "deur alkoof - kamer rechtsachter, draait de kamer in")
    m.detail(99, "gebouwd", f"keuken {mt('Keuken')} (p1 2,40 x 3,10); deur naar de gang en naar de kamer linksachter")
    m.detail(105, "gebouwd", f"kamer linksachter {mt('Kamer linksachter')}")
    m.detail(106, "gebouwd", "deur kamer linksachter - keuken (p2 y 5,14), draait de keuken in, vrij van het aanrecht")
    m.detail(107, "gebouwd", "deur gang - kamer linksachter, scharnier links (vrij van de keukendeur)")
    m.detail(108, "gebouwd", f"gangetje {mt('Gang links')} met vijf deuren (woonkamer, WC, keuken, twee kamers)")
    m.detail(109, "gebouwd", f"WC {mt('WC')}, deur 0,80 vanuit de gang, draait naar de gang (p1)")
    m.detail(110, "gebouwd", f"kamer linksvoor {mt('Kamer linksvoor')}")
    m.detail(113, "gebouwd", "deur gang - kamer linksvoor tussen de bedden van p2 (x 2,25-3,09)")
    m.detail(114, "gebouwd", f"kamer rechtsvoor {mt('Kamer rechtsvoor')}")
    m.detail(117, "gebouwd", "deur kamer rechtsvoor - portaal (p2 x 11,37), draait naar de kamer zoals de "
                             "draaicirkel van p1")
    m.detail(118, "gebouwd", f"kamer rechtsachter {mt('Kamer rechtsachter')} (p1 2,43 x 3,10)")
    m.detail(121, "gebouwd", "deur portaal - kamer rechtsachter, draait de kamer in (draaicirkel p1)")
    m.detail(122, "gebouwd", f"portaal {mt('Portaal')} plus douchehoek {mt('Douchehoek')} (p2)")
    m.detail(123, "niet", "vervalt (besluit): indeling volgens nr. 115")
    m.detail(124, "niet", "vervalt (besluit); p2: badkamer met tobbe en WC, elk met een deur vanuit het portaal")
    m.detail(125, "niet", "vervalt (besluit)")
    m.detail(103, "andere stap", "uitstekend blokje (rookkanaal) aan het eind van de keukenwand: stap 06/14")
    m.aanname("alkoofwanden volgens p2 (besluit hoofdthread): x 4,90-4,98 en 8,39-8,47, vlak met de binnenkant van de "
              "uitbouwwanden; sprong van 8 cm bij de gevellijn y 7,86 met kopse kant", (93, 99, 118))
    m.aanname("wanden en plafonds overlappen 2 mm met gevels, latei en elkaar (geen haarscheuren)", (16,))
    m.aanname("wandposities: hartlijnen afgemeten op p2, afgerond op de kamermaten van p1 (4,00 / 3,40 / 1,20 / "
              "2,30 / 4,50 / 1,20 / 1,01)", (16, 108, 109, 110, 114, 122))
    m.aanname("deuropeningen 0,83 (blad 0,72), WC/badkamer/WC rechts 0,80 (blad 0,69); ruwe opening 2,10, blad 2,04; "
              "hart op het p2-streepje (badkamer 3 cm en WC rechts 4,5 cm verschoven zodat het lijstwerk vrij is)", (17, 150))
    m.aanname("draairichting: naar de kamer toe, scharnier aan de kant waar het open blad niets blokkeert; beide WC-deuren "
              "draaien naar buiten (WC links naar de gang zoals p1; WC rechts naar het portaal, laat daar "
              f"{WC_R_VRIJ:.2f} vrij); deur woonkamer-gang links draait naar de gang", (17,))
    m.aanname("paneeldeuren met 2 panelen, licht creme; witte kozijnen met lijstwerk; zwarte klink met schild "
              "(geen bron voor het binnenwerk)", (17,))
    m.aanname("p2 tekent in de wand keuken/woonkamer (y 6,71-7,21) een raampje: gebouwd als open doorgeefluik "
              "z 0,95-1,55 met kozijn en vensterbank", (99,))
    m.aanname("plafond uitbouw/erker op +2,80 in plaats van +2,50: een plafond op +2,50 zou door de bovenlichten "
              "van de erker (tot +2,66) snijden", (126,))
    m.aanname("plinten 0,08 hoog, 0,015 dik, donker gebeitst; ook langs de binnenkant van de gevels", ())
