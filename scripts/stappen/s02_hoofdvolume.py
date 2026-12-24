"""Stap 02 - Hoofdvolume en maten: buitenwanden van het hoofdgebouw (met sparingen) en de vloer.

Bron: p2 buitenmaat 13,37 x 7,86 (besluit), wanden 0,10, goot +2,60. Daken: stap 05 (tot dan een
placeholder uit bouw.py). Binnenwanden en plafond: stap 13.
"""
from shapely.geometry import box

import kern

STAP = "02"
TITEL = "Hoofdvolume en maten"


def bouw(m: kern.Model):
    goot = kern.PEIL["goot_hoofdgebouw"]
    z0 = kern.Z_GEVEL_ONDER
    ring = kern.footprint_totaal().difference(kern.binnencontour())
    hoofd = ring.intersection(box(-1, -1, kern.BX + 1, kern.BY))
    wand = kern.extrude(hoofd, z0, goot)
    wand = kern.verschil(wand, m.snijders(["voor", "achter", "links", "rechts"]))
    for mat, deel in kern.wand_delen(wand, z0, goot).items():
        m.add(deel, {"gevel": "S02_Gevel_Buitenkant", "binnenkant_gevel": "S02_Gevel_Binnenkant",
                     "dagkant": "S02_Gevel_Dagkanten"}[mat], mat)

    vloer = kern.binnencontour().intersection(box(-1, -1, kern.BX + 1, kern.BY))
    t = kern.A["hoofdvolume"]["vloer"]["dikte"]
    m.add(kern.extrude(vloer, -t, 0.0), "S02_Vloer", "vloerhout")

    m.detail(12, "gebouwd", "buitenmaat 13,37 x 7,86 (p2), een bouwlaag")
    m.detail(13, "gebouwd", "4,00 + 5,00 + 4,00 + wanden past binnen 13,37 bij wanden van 0,10; binnenwanden in stap 13")
    m.detail(14, "gebouwd", "zie 13; indeling achter in stap 12/13")
    m.detail(15, "gebouwd", "buitenwanden 0,10 dik, van -0,10 tot +2,60")
    m.detail(16, "andere stap", "binnenwanden: stap 13 (dikte 0,08 in afspraken)")
    m.detail(20, "deels", "P = 0 en goot +2,60 gebouwd; nok en uitbouw-goot via afspraken naar stap 03/05")
    m.detail(21, "gebouwd", "goot +2,60 = bovenkant gevel / onderkant boeiboord")
    m.detail(22, "andere stap", "nok +3,65: dak in stap 05 (placeholder in bouw.py)")
    m.detail(126, "andere stap", "plafond +2,50 (aanname) bouwt stap 13")
    m.aanname("gevelwand loopt van -0,10 (bovenkant plint) tot +2,60; gesloten overstek op +2,60 sluit erop aan", (15, 21))
    m.aanname("vloer: houten vloer van 0,15 dik, bovenkant = P", (12,))
