"""Stap 10 - Buitendeuren: deurkozijnen met drempel, de dubbele voordeur in de pui onder de veranda (V3), de groene
achterdeuren van de keuken (A4) en de kamer linksachter (A6), klinken en scharnieren, en het naambordje boven de
voordeur.

Elke deurvleugel is een eigen node (kern.Model.deur, oorsprong in het scharnier); glas en beslag van een vleugel
zijn kind-nodes van die vleugel, zodat ze meedraaien als de wandelviewer de deur opent.

Bronnen: p1 voor- en achtergevel (glas boven, paneel met regels onder; achterdeur 3 ruiten boven elkaar),
p2 plattegrond (posities), p3 (linker voordeurvleugel dicht, klink aan de middenstijl), p4 (rechter vleugel staat
naar binnen open), p5 (groene deur A6 met glas boven, witte kozijnen). Besluiten 21-12-2026: achterdeuren groen
(p5), kleuren volgens p5, alleen deuren draaien.

Draairichting: alle buitendeuren draaien naar binnen. Onderbouwing: p4 toont de rechter voordeurvleugel naar
binnen opengedraaid (donkere opening, vleugel zichtbaar tegen de rechter dagkant), en oude Nederlandse zomerhuizen
hebben meestal naar binnen draaiende buitendeuren. Voor de achterdeuren is dat een aanname (naar buiten zou op het
plateau ook passen; open vraag). Scharnieren aan de kant van de muur/hoek, zodat het open blad tegen de wand valt.
Dubbele voordeur: links de actieve vleugel (klink, p3), rechts de passieve vleugel met knop, kantschuiven en de
aanslaglat buiten over de naad.
"""
from __future__ import annotations

import numpy as np
import trimesh

import kern
from s09_ramen import (KB, W_BINNEN, W_BUITEN, Opening, doos, lijst, prisma_s, raamhout_met_glas, verzamel,
                       voeg, voeg_toe)

STAP = "10"
TITEL = "Buitendeuren"

kern.MATERIALEN.setdefault("beslag", (0.16, 0.16, 0.15))
kern.MATERIALEN.setdefault("naambord_tekst", (0.10, 0.10, 0.10))

# deurkozijn (inset i, w): aanslag aan de buitenkant, vleugel erachter (naar binnen draaiend)
LIP = 0.014
W_LIP = -0.012                       # achterkant aanslag = voorkant deurblad
BLAD_D = 0.040                       # deurbladdikte
PROF_DEURKOZIJN = [(0.0, W_BUITEN), (KB + LIP - 0.006, W_BUITEN), (KB + LIP, W_BUITEN - 0.006), (KB + LIP, W_LIP),
                   (KB, W_LIP), (KB, W_BINNEN), (0.0, W_BINNEN)]
DREMPEL_H = 0.025
SPLEET = 0.003

# deurbladen: maten volgens p1 (voordeur: glas vanaf 0,87 = glas van de pui-ramen (p1, p3), paneel 0,28-0,72; achterdeur: glas 0,77-2,01, 3 ruiten,
# regels 0,24/0,60)
VOORDEUR = dict(stijl=0.105, boven=0.105, onder_tot=0.28, tussen=(0.72, 0.866), glas_roeden=0, regels=2,
                mat="kozijn")
ACHTERDEUR = dict(stijl=0.095, boven=None, onder_tot=0.24, tussen=(0.60, 0.77), glas_tot=2.01, glas_roeden=2,
                  regels=2, mat="achterdeur")


def kind(m: kern.Model, mesh, naam: str, mat: str, ouder: str, scharnier, double_sided=False):
    """Mesh (wereld, intern) als kind-node van een deurvleugel (oorsprong in hetzelfde scharnier)."""
    if mesh is None or len(mesh.faces) == 0:
        return
    g = mesh.copy()
    g.update_faces(g.nondegenerate_faces(height=1e-7))
    g.remove_unreferenced_vertices()
    g.apply_translation(-np.asarray(scharnier, float))
    g.unmerge_vertices()
    g.apply_transform(kern.R_INTERN_NAAR_GLTF)
    g.vertex_normals = np.repeat(np.round(g.face_normals, 5), 3, axis=0)
    g.visual = trimesh.visual.TextureVisuals(material=kern.material(mat, double_sided))
    m.scene.add_geometry(g, node_name=naam, geom_name=naam, parent_node_name=ouder, transform=np.eye(4))
    m.rapporten[m.stap]["onderdelen"].append(naam)
    m.rapporten[m.stap]["driehoeken"] += len(g.faces)


def deurblad(s0, s1, z0, z1, ontwerp: dict, slag_rechts: bool, klink: bool = True, aanslaglat: bool = False,
             knop: bool = False):
    """Deurblad in lokale coordinaten (s, w, z): hout, glas en beslag apart. slag_rechts: klink aan de s1-kant."""
    hout, glas, beslag = [], [], []
    w0, w1 = W_LIP - BLAD_D, W_LIP                        # blad achter de aanslag
    st = ontwerp["stijl"]
    t0, t1 = ontwerp["tussen"]
    boven = ontwerp["boven"] or (z1 - ontwerp["glas_tot"])
    gz0, gz1 = t1, z1 - boven
    # stijlen en dorpels
    hout += [doos(s0, s0 + st, w0, w1, z0, z1), doos(s1 - st, s1, w0, w1, z0, z1),
             doos(s0 + st, s1 - st, w0, w1, z1 - boven, z1),
             doos(s0 + st, s1 - st, w0, w1, t0, t1),
             doos(s0 + st, s1 - st, w0, w1, z0, ontwerp["onder_tot"])]
    if aanslaglat:                                        # lat over de naad van een dubbele deur (buitenkant)
        hout.append(doos(s1 - 0.012, s1 + 0.016, w1, w1 + 0.008, z0, z1) if slag_rechts else
                    doos(s0 - 0.016, s0 + 0.012, w1, w1 + 0.008, z0, z1))
    # verdiept paneel met liggende regels (detail 52: paneel met regels)
    p0, p1 = ontwerp["onder_tot"], t0
    hout.append(doos(s0 + st, s1 - st, w0 + 0.010, w1 - 0.010, p0, p1))
    for k in range(1, ontwerp["regels"] + 1):
        zc = p0 + (p1 - p0) * k / (ontwerp["regels"] + 1)
        hout.append(doos(s0 + st, s1 - st, w1 - 0.012, w1 - 0.002, zc - 0.018, zc + 0.018))
    # afgeschuinde lijstjes langs het paneel (buitenkant)
    for (a, b, c, d) in ((s0 + st, s1 - st, p1 - 0.015, p1), (s0 + st, s1 - st, p0, p0 + 0.015)):
        hout.append(doos(a, b, w1 - 0.010, w1 - 0.002, c, d))
    # glas met glaslatten en roeden
    gs0, gs1 = s0 + st, s1 - st
    glas.append(doos(gs0 - 0.006, gs1 + 0.006, (w0 + w1) / 2 - 0.002, (w0 + w1) / 2 + 0.002, gz0 - 0.006, gz1 + 0.006))
    lat = 0.016
    for (a, b, c, d) in ((gs0, gs1, gz0, gz0 + lat), (gs0, gs1, gz1 - lat, gz1), (gs0, gs0 + lat, gz0, gz1),
                         (gs1 - lat, gs1, gz0, gz1)):
        hout.append(doos(a, b, (w0 + w1) / 2 + 0.002, w1 - 0.004, c, d))
        hout.append(doos(a, b, w0 + 0.004, (w0 + w1) / 2 - 0.002, c, d))
    for k in range(1, ontwerp["glas_roeden"] + 1):
        zc = gz0 + (gz1 - gz0) * k / (ontwerp["glas_roeden"] + 1)
        hout.append(doos(gs0, gs1, w0 + 0.006, w1 - 0.006, zc - 0.014, zc + 0.014))
    # klink (buiten en binnen) met langschild, op 1,05
    sk = (s1 - 0.055) if slag_rechts else (s0 + 0.055)
    hand = -1.0 if slag_rechts else 1.0                   # hendel wijst naar de scharnierkant
    zk = 1.05
    if knop:                                              # passieve vleugel: eenvoudige knop buiten, kantschuiven
        sk = (s1 - 0.055) if slag_rechts else (s0 + 0.055)
        beslag.append(doos(sk - 0.022, sk + 0.022, w1, w1 + 0.006, 1.05 - 0.022, 1.05 + 0.022))     # rozet
        beslag.append(doos(sk - 0.006, sk + 0.006, w1 + 0.006, w1 + 0.030, 1.05 - 0.006, 1.05 + 0.006))  # nek
        beslag.append(doos(sk - 0.018, sk + 0.018, w1 + 0.030, w1 + 0.048, 1.05 - 0.018, 1.05 + 0.018))  # knop
        se = s1 if slag_rechts else s0                    # kantschuiven in de slagkant, boven en onder (binnen)
        for zc in (z0 + 0.12, z1 - 0.12):
            beslag.append(doos(se - 0.002, se + 0.002, w0 + 0.008, w0 + 0.026, zc - 0.09, zc + 0.09))
            d = -1.0 if slag_rechts else 1.0
            beslag.append(doos(min(se, se + d * 0.016), max(se, se + d * 0.016), w0 - 0.004, w0 + 0.0,
                               zc - 0.10, zc + 0.10))
    for kant in ((1, -1) if klink else ()):
        wv = w1 if kant == 1 else w0
        beslag.append(doos(sk - 0.018, sk + 0.018, wv, wv + kant * 0.006, zk - 0.11, zk + 0.06) if kant == 1 else
                      doos(sk - 0.018, sk + 0.018, wv - 0.006, wv, zk - 0.11, zk + 0.06))
        wa, wb = (wv, wv + 0.05) if kant == 1 else (wv - 0.05, wv)
        beslag.append(doos(sk - 0.008, sk + 0.008, wa, wb, zk - 0.008, zk + 0.008))
        wc = (wv + 0.040, wv + 0.056) if kant == 1 else (wv - 0.056, wv - 0.040)
        e = sk + hand * 0.115
        beslag.append(doos(min(sk, e) - 0.008, max(sk, e) + 0.008, wc[0], wc[1], zk - 0.009, zk + 0.009))
        # sleutelgat-plaatje
        beslag.append(doos(sk - 0.006, sk + 0.006, wv - 0.008, wv + 0.008, zk - 0.095, zk - 0.075))
    # scharnieren (binnenkant, naar binnen draaiend)
    sh = s0 if slag_rechts else s1
    for zc in (z0 + 0.25, (z0 + z1) / 2 + 0.1, z1 - 0.22):
        beslag.append(doos(sh - 0.012, sh + 0.012, w0 - 0.012, w0 + 0.004, zc - 0.05, zc + 0.05))
    return trimesh.util.concatenate(hout), trimesh.util.concatenate(glas), trimesh.util.concatenate(beslag)


def bouw_deur(m: kern.Model, s: dict, naam: str, vleugels: list, ontwerp: dict):
    """vleugels: lijst van (naamdeel, s0, s1, scharnier_links[, klink]) in lokale s, binnen de kozijnopening."""
    op = Opening(s)
    bak = verzamel()
    voeg(bak, "kozijn", lijst((0.0005, op.b - 0.0005, op.z0, op.z1), PROF_DEURKOZIJN, zijden=("boven", "links", "rechts")))
    # drempel met schuine buitenkant
    voeg(bak, "kozijn", prisma_s([(W_BINNEN, 0.0), (W_BUITEN + 0.012, 0.0), (W_BUITEN + 0.012, 0.010),
                                  (W_LIP, DREMPEL_H), (W_BINNEN, DREMPEL_H)], KB - 0.001, op.b - KB + 0.001))
    voeg_toe(m, bak, op, f"S10_Deurkozijn_{naam}")
    z0, z1 = DREMPEL_H + SPLEET, op.z1 - KB - SPLEET
    for deel, a, b, links, *opt in vleugels:
        actief = opt[0] if opt else True
        # dubbele deur: de aanslaglat zit buiten op de passieve vleugel (over de naad heen), zodat de actieve
        # vleugel vrij naar binnen kan draaien terwijl de passieve dicht is
        hout, glas, beslag = deurblad(a, b, z0, z1, ontwerp, slag_rechts=links, klink=actief,
                                      aanslaglat=(len(vleugels) > 1 and not actief),
                                      knop=(len(vleugels) > 1 and not actief))
        hs = a if links else b                              # scharnierkant
        scharnier = op.punt(hs, W_LIP - BLAD_D, z0)
        blad_r = op.u * (1.0 if links else -1.0)
        nodenaam = f"S10_Deur_{naam}{deel}"
        breedte = b - a
        m.deur(op.wereld(hout), nodenaam, ontwerp["mat"], scharnier=tuple(scharnier),
               blad_richting=(blad_r[0], blad_r[1], 0.0), open_naar=(-op.n[0], -op.n[1], 0.0),
               breedte=breedte, hoogte=z1 - z0)
        kind(m, op.wereld(glas), nodenaam + "_Glas", "glas", nodenaam, scharnier, double_sided=True)
        kind(m, op.wereld(beslag), nodenaam + "_Beslag", "beslag", nodenaam, scharnier)
    return op


def naambord(m: kern.Model, op: Opening):
    """Naambordje boven de voordeur (p3, p4): wit bord met donkere tekst, op de gevel boven de pui."""
    sc = 6.62 - op.o[0]                                   # p4: boven de linker deurvleugel / het midden van de deur
    b, h = 0.50, 0.13
    z0 = op.z1 + 0.085
    bord = verzamel()
    voeg(bord, "kozijn", doos(sc - b / 2, sc + b / 2, 0.026, 0.044, z0, z0 + h))
    voeg_toe(m, bord, op, "S10_Naambord")
    tekst = []
    rng = np.random.default_rng(58)
    x = sc - b / 2 + 0.05
    while x < sc + b / 2 - 0.06:                          # onleesbare tekst (58): blokjes als letters
        bw = rng.uniform(0.018, 0.034)
        tekst.append(doos(x, x + bw, 0.044, 0.047, z0 + 0.04, z0 + 0.04 + rng.uniform(0.04, 0.055)))
        x += bw + rng.uniform(0.008, 0.02) + (0.03 if rng.random() < 0.15 else 0.0)
    m.add(op.wereld(trimesh.util.concatenate(tekst)), "S10_Naambord_Tekst", "naambord_tekst")


def bouw(m: kern.Model):
    sp = {s["id"]: s for s in m.sparingen}
    # ---- voordeur V3: dubbele glasdeur, beide vleugels naar binnen, scharnieren aan de buitenstijlen
    v3 = sp["V3"]
    b = v3["tot"] - v3["van"]
    a0, a1 = KB + SPLEET, b - KB - SPLEET
    mid = (a0 + a1) / 2
    op = bouw_deur(m, v3, "Voor", [("_Links", a0, mid - SPLEET / 2, True), ("_Rechts", mid + SPLEET / 2, a1, False, False)],
                   VOORDEUR)
    naambord(m, op)
    # ---- keukendeur A4: scharnier aan de kant van de uitbouw (grootste x); in het achtergevelstelsel is s = x - van
    a4 = sp["A4"]
    b = a4["tot"] - a4["van"]
    bouw_deur(m, a4, "Keuken", [("", KB + SPLEET, b - KB - SPLEET, False)], ACHTERDEUR)
    # ---- deur kamer linksachter A6: scharnier aan de hoekkant (kleinste x)
    a6 = sp["A6"]
    b = a6["tot"] - a6["van"]
    bouw_deur(m, a6, "Kamer_Linksachter", [("", KB + SPLEET, b - KB - SPLEET, True)], ACHTERDEUR)

    bl = (v3["tot"] - v3["van"] - 2 * KB) / 2
    m.detail(52, "gebouwd", f"dubbele voordeur in V3 ({v3['van']:.2f}-{v3['tot']:.2f}), vleugels {bl:.2f} x "
                            f"{v3['bovenkant'] - KB - DREMPEL_H:.2f}: glas boven (onderkant 0,87 = onderkant glas van de pui-ramen, zoals p1 en p3), verdiept paneel met 2 regels "
                            "onder (p1); wit; elke vleugel een eigen node met scharnier")
    m.detail(53, "gebouwd", "raam V2, dubbele deur V3 en raam V4 vormen een doorlopende pui van 4,40 tot 8,95 (p2-plattegrond, "
                            "past op p4); hoogtes p1")
    m.detail(55, "gebouwd", "glasdeur met glas boven, dicht paneel onder en een klink (zwart beslag, buiten en binnen, op 1,05) "
                            "aan de middenstijl van de linker vleugel (p3)")
    m.detail(58, "aanname", "naambordje 0,50 x 0,13 boven de voordeur (op ca. +2,36), wit met onleesbare donkere tekst (p3/p4)")
    m.detail(63, "gebouwd", f"keukendeur A4 ({a4['van']:.2f}-{a4['tot']:.2f}): 3 ruiten boven elkaar, paneel met regels onder "
                            "(p1), groen; smal raam A5 met 3 ruiten ernaast (stap 09); ligt tegenover deel 1 van de trap")
    m.detail(64, "gebouwd", f"deur kamer linksachter A6 ({a6['van']:.2f}-{a6['tot']:.2f}), zelfde type als de keukendeur, bij de "
                            "hoek (p5, besluit); smal raam A7 ernaast")
    m.detail(66, "gebouwd", "groene achterdeur met glas boven en wit kozijn (p5) = A6; smal raam A7 met vitrage ernaast; de "
                            "'luifel' is het dakoverstek (besluit, stap 05/08)")
    m.detail(54, "gebouwd", "deurkozijnen 0,067 breed met buitenaanslag en hardhouten drempel (wit), buitenvlak 0,035 buiten de wand")

    m.aanname("alle buitendeuren draaien naar binnen: de voordeur volgens p4 (rechter vleugel naar binnen open); de "
              "achterdeuren naar analogie (naar buiten zou op het plateau ook passen - open vraag); scharnieren: voordeur "
              "aan de buitenstijlen, A4 aan de uitbouwkant, A6 aan de hoekkant", (52, 63, 64))
    m.aanname("dubbele voordeur: linker vleugel actief (klink, p3); rechter vleugel passief met knop, kantschuiven boven "
              "en onder en de aanslaglat buiten over de naad", (52, 55))
    m.aanname("keukendeur A4 groen zoals de deur op p5 (A6): A4 is op geen foto te zien; extrapolatie van detail 66", (63, 66))
    m.aanname("deurbladen 0,04 dik; stijlen 0,095-0,105; klink op 1,05; drempel 0,025 boven de vloer", (52, 55, 63))
    m.aanname("voordeur wit zoals de kozijnen (p3/p4 zwart-wit: even licht als de kozijnen)", (52,))
    m.aanname("p5: het metalen beslag aan de hoekkant van de groene deur gelezen als scharnier/overslag; deur toch naar "
              "binnen draaiend gebouwd", (66,))
