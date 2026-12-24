"""Stap 12 - Indeling nr. 115: de kamers van de latere situatie als ruimte-nodes (Ruimte_<Naam>) met naam,
functie, vloerpolygoon, deuren en plafondhoogte, voor labels en teleport in de wandelviewer.

De indeling (wanden, deuropeningen, draairichting) staat in deze module en wordt door stap 13 gebruikt
om de binnenwanden, deuren en plinten te bouwen. Zo zijn ruimtes en wanden altijd met elkaar in lijn.

Bronnen: p2 plattegrond (nr. 115, 90 graden gedraaid; afgemeten via afspraken.json -> bronregistratie ->
p2_plattegrond, zie ook de uitsneden s12_*.jpg) voor de indeling, de deurstreepjes en de inrichting;
p1 plattegrond (Hut 46) voor de kamermaten (4,00 / 3,40 / 1,20 / 2,30 / 2,40 / 2,43 / 1,20 / 1,01 /
3,10 / 4,50) waar die met p2 overeenkomen. Besluit 21-12-2026: binnenindeling volgens nr. 115, Hut 46 vult
aan waar p2 vaag is; de woonkamer loopt door in de uitbouw.
"""
from __future__ import annotations

from shapely.geometry import Point, box
from shapely.ops import unary_union

import kern

STAP = "12"
TITEL = "Indeling nr. 115"

T = kern.T_BINNEN                     # 0,08
Z_PLAFOND = kern.A["hoofdvolume"]["plafond"]["hoogte"]     # 2,50 in het hoofdgebouw
Z_PLAFOND_UITBOUW = 2.80              # aanname: boven de erkerramen (bovenlicht tot 2,66), zie stap 13
X0, X1 = kern.T_GEVEL, kern.BX - kern.T_GEVEL              # 0,10 - 13,27 (binnenkant gevels)
Y0, Y1 = kern.T_GEVEL, kern.BY - kern.T_GEVEL              # 0,10 - 7,76
UX0, UX1 = kern.A["uitbouw"]["x"][0] + kern.T_GEVEL, kern.A["uitbouw"]["x"][1] - kern.T_GEVEL  # 4,90 - 8,47

# ---------------------------------------------------------------------------------------------
# Binnenwanden (x0, x1, y0, y1), dikte 0,08. Hartlijnen: p2 afgemeten, kamermaten p1.
# ---------------------------------------------------------------------------------------------
WANDEN = {
    # links
    "Linksvoor_Gang":        (X0, 4.10, 3.49, 3.57),     # p1 3,40 diep; p2 hart 3,56; eindigt voor WC-raam L2 (3,572)
    "Links_Woonkamer":       (4.10, 4.18, Y0, 4.66),     # p1 4,00 breed; p2 hart 4,15
    "Gang_Achter":           (X0, UX0 + T, 4.58, 4.66),  # p1 1,00 (WC); p2 hart 4,62; tot de alkoofwand
    "WC_Gang":               (1.30, 1.38, 3.57, 4.58),   # p1 WC 1,20; p2 hart 1,41
    "Linksachter_Keuken":    (2.40, 2.48, 4.66, Y1),     # p1 2,30; p2 hart 2,46
    "Keuken_Woonkamer":      (UX0, UX0 + T, 4.66, kern.BY),  # p2: springt 8 cm in, vlak met binnenkant uitbouwwand
    # rechts
    "Rechtsvoor_Woonkamer":  (9.19, 9.27, Y0, 4.68),     # p1 4,00 breed; p2 hart 9,20
    "Rechts_Achter":         (UX1 - T, X1, 4.60, 4.68),  # p1 4,50 diep; p2 hart 4,62
    "Alkoof_Rechtsachter":   (UX1 - T, UX1, 4.68, kern.BY),  # p2: springt 8 cm in, vlak met binnenkant uitbouwwand
    "Rechtsachter_Portaal":  (10.90, 10.98, 4.68, Y1),   # p1 1,20 + 1,01 vanaf de gevel; p2 hart 10,99
    "Portaal_Badkamer":      (12.18, 12.26, 4.68, Y1),   # p1 1,01; p2 hart 12,28
    "WC_Badkamer":           (12.26, X1, 5.61, 5.69),    # p2 hart 5,65 (dubbele lijn in de rechterstrook)
}

# ---------------------------------------------------------------------------------------------
# Deuren. wand = sleutel in WANDEN; as = 'x' (wand loopt langs x) of 'y'; a..b = ruwe opening langs de wand;
# open = +1/-1: kant (richting van de wandnormaal +x of +y) waar het blad naartoe opendraait;
# scharnier = 'a' of 'b': kant van het scharnier. Hart van de opening = p2-dwarsstreepje (afgemeten).
# ---------------------------------------------------------------------------------------------
W_KAMER, W_WC = 0.83, 0.80            # ruwe opening (incl. kozijn 0,05): blad 0,72 resp. 0,69 (review: vrije doorgang)


def _d(naam, wand, hart, breedte, open_, scharnier, van, naar, detail, bron):
    x0, x1, y0, y1 = WANDEN[wand]
    as_ = "x" if (x1 - x0) > (y1 - y0) else "y"
    return dict(naam=naam, wand=wand, as_=as_, a=round(hart - breedte / 2, 3), b=round(hart + breedte / 2, 3),
                c=(y0 + y1) / 2 if as_ == "x" else (x0 + x1) / 2, open=open_, scharnier=scharnier,
                van=van, naar=naar, detail=detail, bron=bron)


DEUREN = [
    _d("Gang_Links", "Links_Woonkamer", 4.08, W_KAMER, -1, "a", "Woonkamer", "Gang links", 95,
       "p2 streepje y 4,13; p1 idem"),
    _d("WC", "WC_Gang", 4.08, W_WC, +1, "b", "WC", "Gang links", 109, "p2 streepje y 4,13; draait naar de gang (p1)"),
    _d("Kamer_Linksvoor", "Linksvoor_Gang", 2.67, W_KAMER, -1, "b", "Gang links", "Kamer linksvoor", 113,
       "p2 streepje x 2,67, jambs 2,25-3,11"),
    _d("Kamer_Linksachter", "Gang_Achter", 1.94, W_KAMER, +1, "a", "Gang links", "Kamer linksachter", 107,
       "p2 streepje x 2,00, jambs 1,66-2,36"),
    _d("Keuken", "Gang_Achter", 3.55, W_KAMER, +1, "b", "Gang links", "Keuken", 99,
       "p2 streepje x 3,53, jambs 3,14-4,00"),
    _d("Kamer_Linksachter_Keuken", "Linksachter_Keuken", 5.14, W_KAMER, +1, "b", "Kamer linksachter", "Keuken", 106,
       "p2 streepje y 5,14"),
    _d("Kamer_Rechtsvoor", "Rechtsvoor_Woonkamer", 3.21, W_KAMER, +1, "b", "Woonkamer", "Kamer rechtsvoor", 96,
       "p2 streepje y 3,21; p1 idem"),
    _d("Kamer_Rechtsachter", "Alkoof_Rechtsachter", 5.30, W_KAMER, +1, "a", "Woonkamer", "Kamer rechtsachter", 97,
       "p2 streepje y 5,29, jambs 4,87-5,73"),
    _d("Portaal", "Rechts_Achter", 11.44, W_KAMER, -1, "a", "Portaal", "Kamer rechtsvoor", 117,
       "p2 streepje x 11,37; p1 draaicirkel naar de kamer rechtsvoor"),
    _d("Kamer_Rechtsachter_Portaal", "Rechtsachter_Portaal", 5.155, W_KAMER, -1, "a", "Portaal", "Kamer rechtsachter",
       121, "p2 streepje y 5,14; p1 draaicirkel naar de kamer"),
    _d("Badkamer", "Portaal_Badkamer", 6.14, W_WC, +1, "b", "Portaal", "Badkamer", 147, "p2 streepje y 6,11"),
    _d("WC_Rechts", "Portaal_Badkamer", 5.145, W_WC, -1, "b", "Portaal", "WC rechts", 147, "p2 streepje y 5,19"),
]

# inbouwkasten (stap 14 bouwt ze; hier alleen de plek, zodat plinten en deuren vrij blijven). Geen eigen wand.
KASTEN = {
    "Kamer linksachter": dict(x=(1.88, 2.40), y=(5.64, 6.86), deur_y=6.28, bron="p2 (x 1,88-2,45; wandvlak op 2,40)",
                              detail=145),
    "Kamer rechtsachter": dict(x=(10.50, 10.90), y=(5.62, 6.68), deur_y=None, bron="p2 (x 10,50-10,98; wandvlak op 10,90)",
                               detail=120),
}

# doorgeefluik / binnenraampje in de wand keuken-woonkamer (p2: raamtekening op y 6,72-7,21)
LUIK = dict(wand="Keuken_Woonkamer", a=6.71, b=7.21, z0=0.95, z1=1.55)

# ---------------------------------------------------------------------------------------------
# Ruimtes: naam -> (zaadpunt, functie, detailnummers). Polygonen = vrije vloer tussen gevels en binnenwanden.
# ---------------------------------------------------------------------------------------------
Y_DOUCHE = 6.65            # p2: dunne lijn dwars door het portaal (douchehoek achterin)
RUIMTES = {
    "Woonkamer": ((6.7, 2.5), "woonkamer, T-vormig met alkoof, loopt door in de uitbouw tot in de erker; "
                              "hoekhaard rechtsachter, kachel in de uitbouw", (93, 148, 149)),
    "Kamer linksvoor": ((2.0, 1.8), "slaapkamer met 4 bedden, wastafel en kast", (110, 143)),
    "Gang links": ((2.7, 4.1), "gangetje tussen woonkamer en de linkerkamers; toegang tot WC, keuken en kamers",
                   (108,)),
    "WC": ((0.7, 4.1), "toilet met fonteintje", (109, 144)),
    "Kamer linksachter": ((1.2, 6.2), "slaapkamer met bed en wastafel; buitendeur naar het achterportiek", (105, 145)),
    "Keuken": ((3.6, 6.2), "keuken met aanrecht en gootsteen; buitendeur naar het achterportiek", (99, 145)),
    "Kamer rechtsvoor": ((11.2, 2.0), "slaapkamer met 4 bedden (3 naast elkaar), kast en wastafel", (114, 146)),
    "Kamer rechtsachter": ((9.7, 6.2), "slaapkamer met bed, wastafel en kast", (118, 147)),
    "Portaal": ((11.6, 5.5), "portaal tussen de kamer rechtsvoor en de natte ruimtes", (122, 147)),
    "Douchehoek": ((11.6, 7.2), "wasplaats/douche achterin het portaal (afvoerputje en twee kranen op p2)", (147,)),
    "Badkamer": ((12.75, 6.7), "badkamer met ronde tobbe", (147,)),
    "WC rechts": ((12.75, 5.1), "toilet", (147,)),
}


def knoopnaam(naam: str) -> str:
    return "Ruimte_" + "_".join(w[:1].upper() + w[1:] for w in naam.replace("-", " ").split())


def wanden_poly():
    return unary_union([box(x0, y0, x1, y1) for x0, x1, y0, y1 in WANDEN.values()])


def ruimtes() -> dict:
    """naam -> shapely Polygon (vrije vloer)."""
    vrij = kern.binnencontour().difference(wanden_poly())
    delen = list(getattr(vrij, "geoms", [vrij]))
    uit = {}
    for naam, (zaad, _, _) in RUIMTES.items():
        if naam in ("Portaal", "Douchehoek"):
            continue
        p = next(g for g in delen if g.contains(Point(zaad)))
        uit[naam] = p.simplify(0.001)
    port = next(g for g in delen if g.contains(Point(RUIMTES["Portaal"][0])))
    uit["Portaal"] = port.intersection(box(0, 0, 20, Y_DOUCHE))
    uit["Douchehoek"] = port.intersection(box(0, Y_DOUCHE, 20, 20))
    return uit


def bouw(m: kern.Model):
    r = ruimtes()
    for naam, poly in r.items():
        zaad, functie, details = RUIMTES[naam]
        knoop = knoopnaam(naam)
        m.ruimte(knoop, naam, functie, poly, bron="p2 plattegrond (nr. 115), maten p1 (Hut 46)")
        b = poly.bounds
        deuren = [f"S13_Deur_{d['naam']}" for d in DEUREN if naam in (d["van"], d["naar"])]
        buiten = {"Woonkamer": ["voordeur (V3, stap 10)"], "Kamer linksachter": ["buitendeur A6 (stap 10)"],
                  "Keuken": ["buitendeur A4 (stap 10)"]}.get(naam, [])
        buren = sorted({d["van"] if d["naar"] == naam else d["naar"] for d in DEUREN if naam in (d["van"], d["naar"])})
        if naam == "Portaal":
            buren.append("Douchehoek")
        if naam == "Douchehoek":
            buren.append("Portaal")
        m.node_extras[knoop].update({
            "maat_m": [round(b[2] - b[0], 2), round(b[3] - b[1], 2)],
            "plafond": Z_PLAFOND if naam != "Woonkamer" else [Z_PLAFOND, Z_PLAFOND_UITBOUW],
            "deuren": deuren, "buitendeuren": buiten, "buren": buren,
            "oog": [round(c, 3) for c in kern.naar_gltf((poly.representative_point().x,
                                                          poly.representative_point().y, 1.6))],
            "details": list(details)})
        if naam in KASTEN:
            k = KASTEN[naam]
            m.node_extras[knoop]["inbouwkast"] = {
                "x": list(k["x"]), "y": list(k["y"]), "deur_y": k["deur_y"], "bron": k["bron"], "detail": k["detail"],
                "vloer_gltf_xz": [[round(x - kern.ANKER["x"], 3), round(-(y - kern.ANKER["y"]), 3)]
                                  for x, y in ((k["x"][0], k["y"][0]), (k["x"][1], k["y"][0]),
                                               (k["x"][1], k["y"][1]), (k["x"][0], k["y"][1]))],
                "toelichting": "plek voor de kast van stap 14 (geen wand in stap 13; plint hier onderbroken)"}

    m.detail(143, "gebouwd", "Ruimte_Kamer_Linksvoor 4,00 x 3,39 met deur naar de gang; bedden, wastafel en kast "
                             "in stap 14 (plek vrijgehouden)")
    m.detail(144, "gebouwd", "Ruimte_WC 1,20 x 1,00 in de gang links, deur vanuit de gang; fonteintje stap 14")
    m.detail(145, "gebouwd", "Ruimte_Kamer_Linksachter 2,30 x 3,10 (plek inbouwkast x 1,88-2,40, y 5,64-6,86 in de "
                             "extras) en Ruimte_Keuken 2,42 x 3,10 (aanrecht langs de tussenwand vrij van deuren); "
                             "inrichting stap 14")
    m.detail(146, "gebouwd", "Ruimte_Kamer_Rechtsvoor 4,00 x 4,50; deuren vrij van de bedden op p2")
    m.detail(147, "gebouwd", "rechtsachter: Kamer rechtsachter 2,43 x 3,08 (plek kast 120 in de extras), Portaal 1,20 x 1,97 met Douchehoek "
                             "1,20 x 1,11, Badkamer (tobbe) 1,01 x 2,07 en WC rechts 1,01 x 0,93, elk met eigen deur "
                             "vanuit het portaal (p2 streepjes)")
    m.detail(148, "andere stap", "hoekhaard: stap 14; de hoek x 8,47-9,19 / y 3,8-4,60 van de woonkamer is vrij "
                                 "gehouden (geen wand of deur)")
    m.detail(150, "gebouwd", "elke deuropening in stap 13 ligt op een dwarsstreepje van p2 (hart afgemeten)")
    m.aanname("ruimtes = vrije vloer tussen gevels en binnenwanden; de polygonen volgen dus exact de wanden van "
              "stap 13", (143, 145, 146, 147))
    m.aanname("de dunne lijn dwars door het portaal (p2, y 6,65) scheidt een douchehoek met putje en twee kranen "
              "af; geen wand, alleen een eigen ruimte-node", (147,))
    m.aanname("rechterstrook (x 12,26-13,27): dubbele lijn op y 5,65 = wand tussen WC (voor) en badkamer met "
              "tobbe (achter); p1 had hier twee kleine ruimtes 1,00 en 1,10", (147,))
