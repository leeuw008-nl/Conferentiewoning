"""Stap 03 - Uitbouw en erker: zijwanden van de uitbouw en de vijfzijdige erker (met raamsparingen),
vloer. De achtergevel tussen x 4,80 en 8,57 is weg (woonkamer loopt door tot in de erker).

Bron: p2 plattegrond en gevel (maten 2,75 / 1,48 / 1,075 + 1,62 + 1,075), p5.
"""
from shapely.geometry import box

import kern

STAP = "03"
TITEL = "Uitbouw en erker"


def bouw(m: kern.Model):
    goot = kern.PEIL["goot_uitbouw"]
    z0 = kern.Z_GEVEL_ONDER
    ring = kern.footprint_totaal().difference(kern.binnencontour())
    uit = ring.intersection(box(-1, kern.BY, kern.BX + 1, 30))
    wand = kern.extrude(uit, z0, goot)
    wand = kern.verschil(wand, m.snijders([g for g in kern.gevels() if g.startswith("erker_")]))
    for mat, deel in kern.wand_delen(wand, z0, goot).items():
        m.add(deel, {"gevel": "S03_Gevel_Buitenkant", "binnenkant_gevel": "S03_Gevel_Binnenkant",
                     "dagkant": "S03_Gevel_Dagkanten"}[mat], mat)

    vloer = kern.binnencontour().intersection(box(-1, kern.BY, kern.BX + 1, 30))
    t = kern.A["hoofdvolume"]["vloer"]["dikte"]
    m.add(kern.extrude(vloer, -t, 0.0), "S03_Vloer", "vloerhout")

    m.detail(39, "andere stap", "rookpijp van de kachel op het erkerdak: stap 05/14")
    m.detail(128, "gebouwd", "uitbouw x 4,80-8,57, 2,75 diep")
    m.detail(129, "gebouwd", "erker met 5 zijden, 1,075 + 1,62 + 1,075; diepte 1,48 volgens de maat")
    m.detail(130, "deels", "sparingen 0,85-2,66 in elke erkerzijde; kozijnen, kalf (2,11) en glas in stap 09")
    m.detail(131, "andere stap", "onderbouw onder de erker tot het maaiveld: stap 04")
    m.detail(132, "andere stap", "beschot en plint van de erker: stap 04/11")
    m.detail(133, "gebouwd", "wanden van de uitbouw tot de goot +3,15")
    m.detail(134, "andere stap", "dak van de uitbouw: stap 05")
    m.detail(135, "andere stap", "erkerdak met boeiboord en overstek: stap 05")
    m.detail(136, "gebouwd", "zijwanden zonder ramen")
    m.detail(137, "andere stap", "kachel tegen de linker uitbouwwand: stap 14")
    m.detail(149, "gebouwd", "geen wand tussen woonkamer en uitbouw")
    m.aanname("erkerdiepte 1,48 volgens de maat; in p2 plattegrond en gevel afgemeten ca. 1,58", (129,))
    m.aanname("tussenhoekpunt van de schuine erkerzijden op (5,04 / 8,33 ; 11,51), afgeleid uit de vorm in p2", (129,))
    m.aanname("hoekstijlen van de erker 0,12 (raamsparing begint 0,06 uit elke hoek)", (130,))
