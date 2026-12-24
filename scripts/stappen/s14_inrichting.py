"""Stap 14 - Inrichting: vaste en losse inrichting van nr. 115 volgens de plattegrond p2 (bedden, kasten,
wastafels, aanrecht met gootsteen, toiletten, fonteintje, ronde tobbe, douchehoek), de hoekhaard met
rookkanaal, het keukenfornuis met rookkap en kanaal (103), de kachel in de uitbouw en een hanglamp in elke kamer.

Bronnen: p2 plattegrond (nr. 115, 90 graden gedraaid; maten afgemeten via afspraken.json -> bronregistratie ->
p2_plattegrond, zie bronnen/uitsneden/s14_*.jpg en s14_uitsneden.json); p1 plattegrond (Hut 46) voor het
fornuis met rookkap en de vorm van het kanaalblokje. Besluiten 21-12-2026: kachel met rookpijp door het
uitbouwdak (39, 137; de pijp boven +3,17 is stap 05), ronde tobbe (147), hanglamp midden in elke kamer
(98, 104, 127), rookopening in de schoorsteen (stap 06), keuken/kasten/bedden/wastafels zoals p2 tekent.

Indeling, wanden, deuren en de plekken van de inbouwkasten komen uit stap 12 (s12_indeling.py); de
draaicirkels van alle deuren en de deuropeningen blijven vrij. Alles in interne coordinaten (Z omhoog).
"""
from __future__ import annotations

import numpy as np
import trimesh
from shapely.geometry import Polygon

import kern
import s12_indeling as ind

STAP = "14"
TITEL = "Inrichting"

# ---- materialen (nieuw in deze stap) ----
kern.MATERIALEN.setdefault("meubelhout", (0.48, 0.34, 0.24))     # gebeitst grenen/eiken meubelhout
kern.TEXTUUR.setdefault("meubelhout", ("balkhout", None))
kern.TINT.setdefault("meubelhout", (0.56, 0.42, 0.31))
kern.MATERIALEN.setdefault("kastverf", (0.86, 0.84, 0.76))       # geschilderde kasten, licht creme
kern.MATERIALEN.setdefault("kastpaneel", (0.78, 0.76, 0.68))     # verdiepte panelen in de kastdeuren
kern.MATERIALEN.setdefault("beddengoed", (0.93, 0.92, 0.89))     # laken, kussen, matras
kern.MATERIALEN.setdefault("deken", (0.52, 0.47, 0.40))          # wollen deken
kern.MATERIALEN.setdefault("porselein", (0.95, 0.95, 0.93))      # wastafels, toiletten, fonteintje
kern.MATERIALEN.setdefault("metaal", (0.72, 0.73, 0.74))         # kranen, consoles, afvoer (vernikkeld)
kern.MATERIALEN.setdefault("spiegel", (0.70, 0.76, 0.80))
kern.MATERIALEN.setdefault("gietijzer", (0.13, 0.13, 0.13))      # kachel, fornuis, kachelpijp
kern.MATERIALEN.setdefault("haardbaksteen", (0.59, 0.36, 0.30))  # rode baksteen, hoekhaard en kanalen
kern.TEXTUUR.setdefault("haardbaksteen", ("baksteen", "baksteen_n"))
kern.TINT.setdefault("haardbaksteen", (0.95, 0.93, 0.92))
kern.MATERIALEN.setdefault("hardsteen", (0.24, 0.24, 0.25))      # haardplaat, kachelplaat
kern.MATERIALEN.setdefault("granito", (0.62, 0.62, 0.60))        # aanrechtblad met gootsteen
kern.MATERIALEN.setdefault("tegel", (0.90, 0.90, 0.87))          # witte wandtegels, fornuisbank, douchevloer
kern.MATERIALEN.setdefault("wcbril", (0.20, 0.15, 0.11))         # donker houten bril
kern.MATERIALEN.setdefault("lampkap", (0.95, 0.94, 0.89))        # wit geemailleerde kap
kern.MATERIALEN.setdefault("opaalglas", (0.97, 0.95, 0.88))      # bollamp
kern.MATERIALEN.setdefault("snoer", (0.10, 0.09, 0.08))
kern.MATERIALEN.setdefault("gloeilamp", (1.00, 0.93, 0.70))
kern.MATERIALEN.setdefault("roet", (0.05, 0.05, 0.05))

ZP = ind.Z_PLAFOND                 # 2,50
ZPU = ind.Z_PLAFOND_UITBOUW        # 2,80
OV = 0.002

# ---------------------------------------------------------------------------------------------
# Maten uit p2 (afgemeten, interne meters; zie s14_uitsneden.json)
# ---------------------------------------------------------------------------------------------
# bedden: (x0, x1, y0, y1, hoofdeinde)
BEDDEN = {
    "Kamer_Linksvoor": [(0.12, 2.05, 2.62, 3.47, "x0"), (0.12, 2.05, 1.64, 2.48, "x0"),
                        (3.24, 4.08, 1.49, 3.47, "y1"), (1.16, 3.12, 0.12, 1.00, "x0")],
    "Kamer_Rechtsvoor": [(9.31, 11.27, 1.88, 2.69, "x0"), (9.31, 11.27, 1.00, 1.84, "x0"),
                         (9.31, 11.27, 0.12, 0.92, "x0"), (12.45, 13.25, 1.20, 3.17, "y0")],
    "Kamer_Linksachter": [(0.12, 1.01, 4.68, 6.64, "y0")],
    "Kamer_Rechtsachter": [(8.49, 9.34, 5.83, 7.74, "y0")],
}
# kasten: (x0, x1, y0, y1, voorkant, hoogte, deuren, bron)
KASTEN = {
    "Kamer_Linksvoor": (0.10, 0.64, 0.10, 1.08, "x1", 1.95, 2, "p2 x 0,10-0,64 / y 0,10-1,08; p1 'K' linksvoor"),
    "Kamer_Rechtsvoor_Hoek": (12.74, 13.27, 0.10, 1.15, "x0", 1.95, 2, "p2 x 12,74-13,27 / y 0,10-1,15"),
    "Kamer_Rechtsvoor_Haard": (9.27, 10.97, 3.98, 4.60, "y0", 1.95, 3, "p2 x 9,27-11,04 / y 3,96-4,60; p1 'K' naast de haard"),
}
# wastafels: (wand, positie langs de wand (midden), breedte, diepte, ruimte)
WASTAFELS = {
    "Kamer_Linksvoor": ("x1", 4.10, 0.90, 0.62, 0.48),        # wand x 4,10; p2 y 0,58-1,23
    "Kamer_Linksachter": ("x1", 2.40, 7.28, 0.58, 0.42),      # wand x 2,40; p2 y 7,00-7,60
    "Kamer_Rechtsvoor": ("y1", 4.60, 12.73, 0.62, 0.45),      # wand y 4,60; p2 x 12,41-13,05
    "Kamer_Rechtsachter": ("x1", 10.90, 7.16, 0.60, 0.44),    # wand x 10,90; p2 y 6,70-7,51
}
AANRECHT = dict(x=(2.48, 3.05), y=(5.76, 7.76), gootsteen=dict(x=(2.61, 2.98), y=(7.16, 7.69)))
FORNUIS = dict(bank_x=(4.30, 4.90), bank_y=(4.66, 5.70), plaat_x=(4.56, 4.88), plaat_y=(4.70, 5.26))   # p1
KANAAL_KEUKEN = dict(x=(4.98, 5.18), y=(4.58, 4.78))       # p2 blokje x 5,01-5,17 / y 4,60-4,77 (p1 4,98-5,28)
HAARD = dict(hoek=(9.19, 4.60), been=0.80, ruit=(9.02, 4.37))   # p2: driehoek x 8,40-9,20 / y 3,76-4,56
KACHEL = kern.A["uitbouw"]["kachel"]                        # x 4,90-5,40 / y 8,35-9,03 (afspraken; hart = pijp S05)
KACHELSYMBOOL = dict(x=(4.92, 5.46), y=(8.33, 9.43))       # p2: rechthoek met 3 vakjes tegen de linker uitbouwwand
TOBBE = dict(c=(12.95, 7.36), r=0.31)                       # p2 cirkel ø 0,58, middelpunt 12,98 / 7,37
DOUCHE = dict(put=(11.67, 7.23), kranen_y=(7.04, 7.37))     # p2 putje en twee kranen op de wand x 12,18
WC_LINKS = dict(x=(0.10, 0.70), yc=4.08)                    # p2 pot x 0,20-0,77 / y 3,90-4,28; 0,60 diep
WC_RECHTS = dict(x=(12.67, 13.27), yc=5.10)                 # p2 pot x 12,65-13,27 / y 4,89-5,30; 0,60 diep
FONTEIN = dict(x=(1.00, 1.28), y=(3.57, 3.81))              # p2 x 0,93-1,33 / y 3,61-3,91 (ingekort: wand en lijstwerk vrij)

# hanglampen: (ruimte, x, y, plafond, type)
LAMPEN = [
    ("Woonkamer", 6.685, 2.34, ZP, "kap_groot"), ("Woonkamer_Alkoof", 6.685, 6.26, ZP, "kap_groot"),
    ("Woonkamer_Uitbouw", 6.685, 9.50, ZPU, "kap_groot"),
    ("Kamer_Linksvoor", 2.10, 1.80, ZP, "kap"), ("Kamer_Linksachter", 1.25, 6.21, ZP, "kap"),
    ("Keuken", 3.69, 6.21, ZP, "kap"), ("Kamer_Rechtsvoor", 11.27, 2.35, ZP, "kap"),
    ("Kamer_Rechtsachter", 9.685, 6.22, ZP, "kap"),
    ("Gang_Links", 2.74, 4.075, ZP, "bol"), ("WC", 0.70, 4.075, ZP, "bol"), ("Portaal", 11.58, 5.665, ZP, "bol"),
    ("Badkamer", 12.765, 6.725, ZP, "bol"), ("WC_Rechts", 12.765, 5.145, ZP, "bol"),
]


# ---------------------------------------------------------------------------------------------
# hulpfuncties
# ---------------------------------------------------------------------------------------------
def blok(x0, x1, y0, y1, z0, z1):
    return kern.blok(x0, x1, y0, y1, z0, z1)


def cil(cx, cy, z0, z1, r, n=12):
    c = trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=n)
    c.apply_translation((cx, cy, (z0 + z1) / 2))
    return c


def staaf(p0, p1, r, n=6):
    """Cilinder tussen twee willekeurige punten."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    return trimesh.creation.cylinder(radius=r, segment=np.array([p0, p1]), sections=n)


def frustum(cx, cy, z0, r0, z1, r1, n=12):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    pts = [(cx + r0 * np.cos(t), cy + r0 * np.sin(t), z0) for t in a] + \
          [(cx + r1 * np.cos(t), cy + r1 * np.sin(t), z1) for t in a]
    return trimesh.convex.convex_hull(np.array(pts))


def samen(delen):
    delen = [d for d in delen if d is not None]
    return trimesh.util.concatenate(delen) if delen else None


class Kader:
    """Lokaal assenstelsel op een rechthoek: u langs de lengte (vanaf de 'kop'), v dwars, z omhoog.
    Alleen assen-evenwijdige richtingen, zodat lokale blokken wereldblokken blijven."""

    def __init__(self, x0, x1, y0, y1, kop):
        self.kop = kop
        if kop == "x0":
            self.o, self.u, self.v, self.L, self.B = (x0, y0), (1, 0), (0, 1), x1 - x0, y1 - y0
        elif kop == "x1":
            self.o, self.u, self.v, self.L, self.B = (x1, y1), (-1, 0), (0, -1), x1 - x0, y1 - y0
        elif kop == "y0":
            self.o, self.u, self.v, self.L, self.B = (x1, y0), (0, 1), (-1, 0), y1 - y0, x1 - x0
        elif kop == "y1":
            self.o, self.u, self.v, self.L, self.B = (x0, y1), (0, -1), (1, 0), y1 - y0, x1 - x0
        else:
            raise ValueError(kop)

    def p(self, u, v):
        return (self.o[0] + self.u[0] * u + self.v[0] * v, self.o[1] + self.u[1] * u + self.v[1] * v)

    def blok(self, u0, u1, v0, v1, z0, z1):
        a, b = self.p(u0, v0), self.p(u1, v1)
        return blok(a[0], b[0], a[1], b[1], z0, z1)

    def cil(self, u, v, z0, z1, r, n=8):
        x, y = self.p(u, v)
        return cil(x, y, z0, z1, r, n)


def voorkader(x0, x1, y0, y1, voor):
    """Kader voor een kast/meubel met de voorkant aan zijde 'voor': u = diepte vanaf de voorkant (naar de wand),
    v = breedte langs de voorkant."""
    tegen = {"x1": "x0", "x0": "x1", "y0": "y1", "y1": "y0"}[voor]      # u = 0 aan de wand, u = diepte aan de voorkant
    return Kader(x0, x1, y0, y1, tegen)


# ---------------------------------------------------------------------------------------------
# meubels
# ---------------------------------------------------------------------------------------------
def bed(m, naam, x0, x1, y0, y1, kop):
    k = Kader(x0, x1, y0, y1, kop)
    L, B = k.L, k.B
    p = 0.05
    hout = [k.blok(0, p, 0, p, 0, 0.72), k.blok(0, p, B - p, B, 0, 0.72),             # hoofdstijlen
            k.blok(L - p, L, 0, p, 0, 0.55), k.blok(L - p, L, B - p, B, 0, 0.55),     # voetstijlen
            k.blok(0.01, 0.04, p, B - p, 0.24, 0.68),                                 # hoofdbord
            k.blok(L - 0.04, L - 0.01, p, B - p, 0.24, 0.50),                         # voetbord
            k.blok(p, L - p, 0.005, 0.03, 0.22, 0.34), k.blok(p, L - p, B - 0.03, B - 0.005, 0.22, 0.34)]
    goed = [k.blok(0.04, L - 0.04, 0.03, B - 0.03, 0.30, 0.45),                       # matras met laken
            k.blok(0.07, 0.47, 0.10, B - 0.10, 0.45, 0.55),                           # kussen
            k.blok(0.50, 0.62, 0.02, B - 0.02, 0.44, 0.485)]                          # omgeslagen laken
    deken = [k.blok(0.62, L - 0.045, 0.015, B - 0.015, 0.36, 0.48)]
    m.add(samen(hout), f"S14_{naam}", "meubelhout")
    m.add(samen(goed), f"S14_{naam}_Beddengoed", "beddengoed")
    m.add(samen(deken), f"S14_{naam}_Deken", "deken")


def kast(m, naam, x0, x1, y0, y1, voor, h, n_deur, inbouw=False):
    """Kast met de voorkant aan zijde 'voor'. Losse kast: plint, romp, kroonlijst, deuren met paneel en knop.
    Inbouwkast: romp tot het plafond, onder lange deuren, boven een bovenkastje."""
    k = voorkader(x0, x1, y0, y1, voor)
    D, B = k.L, k.B           # diepte, breedte (u loopt vanaf de wand naar de voorkant: u = D is de voorkant)
    romp = []
    deur = []
    paneel = []
    knop = []
    if inbouw:
        romp += [k.blok(0, D - 0.02, 0, B, 0.0, ZP + OV)]                             # romp tot het plafond
        romp += [k.blok(D - 0.02, D, 0, B, 0.0, 0.09)]                                # plint
        romp += [k.blok(D - 0.02, D, 0, 0.03, 0.09, ZP), k.blok(D - 0.02, D, B - 0.03, B, 0.09, ZP),
                 k.blok(D - 0.02, D, 0, B, 1.99, 2.03), k.blok(D - 0.02, D, 0, B, ZP - 0.05, ZP)]
        rijen = [(0.09, 1.99), (2.03, ZP - 0.05)]
        v0, v1 = 0.03, B - 0.03
    else:
        romp += [k.blok(0, D - 0.03, 0.02, B - 0.02, 0.0, 0.08),                      # terugliggende plint
                 k.blok(0, D - 0.02, 0, B, 0.08, h - 0.05),                           # romp
                 k.blok(0, D + 0.01, 0, B, h - 0.05, h)]                              # kroonlijst
        rijen = [(0.10, h - 0.07)]
        v0, v1 = 0.0, B
    w = (v1 - v0) / n_deur
    for (za, zb) in rijen:
        for i in range(n_deur):
            a, b = v0 + i * w + 0.003, v0 + (i + 1) * w - 0.003
            deur.append(k.blok(D - 0.02, D, a, b, za + 0.003, zb - 0.003))
            # paneel (opgezet) in de deur
            if zb - za > 0.5:
                paneel.append(k.blok(D, D + 0.006, a + 0.07, b - 0.07, za + 0.12, zb - 0.12))
            # knop aan de kant van de naastliggende deur (of rechts bij een enkele deur)
            vk = b - 0.04 if (i % 2 == 0) else a + 0.04
            zk = min(za + 0.95, (za + zb) / 2) if zb - za > 0.5 else za + 0.06
            knop.append(k.cil(D + 0.012, vk, zk - 0.015, zk + 0.015, 0.012, 6))
            knop.append(k.blok(D, D + 0.012, vk - 0.004, vk + 0.004, zk - 0.004, zk + 0.004))
    m.add(samen(romp), f"S14_{naam}_Kast", "kastverf")
    m.add(samen(deur), f"S14_{naam}_Kast_Deuren", "kastverf")
    m.add(samen(paneel), f"S14_{naam}_Kast_Panelen", "kastpaneel")
    m.add(samen(knop), f"S14_{naam}_Kast_Knoppen", "snoer")


def kraan(x, y, z, richting, lengte=0.11):
    """Wandkraan: rozet, uitloop in 'richting' (eenheidsvector, horizontaal) en een kruisgreep."""
    d = np.array([richting[0], richting[1], 0.0])
    p = np.array([x, y, z])
    delen = [staaf(p, p + d * 0.02, 0.022, 8),                                       # rozet
             staaf(p + d * 0.005, p + d * lengte, 0.010, 6),                         # uitloop
             staaf(p + d * (lengte - 0.004) + np.array([0, 0, 0.004]),
                   p + d * (lengte - 0.004) + np.array([0, 0, -0.05]), 0.009, 6),
             staaf(p + d * 0.04, p + d * 0.04 + np.array([0, 0, 0.05]), 0.006, 6),  # spindel
             staaf(p + d * 0.04 + np.array([0, 0, 0.05]) + np.array([-d[1], d[0], 0]) * 0.035,
                   p + d * 0.04 + np.array([0, 0, 0.05]) - np.array([-d[1], d[0], 0]) * 0.035, 0.006, 6)]
    return samen(delen)


def wastafel(m, naam, wand, w_pos, langs, breed, diep, fontein=False):
    """Wandwastafel (porselein, bak uitgespaard), consoles, sifon, twee kranen, spiegel en planchet."""
    if wand in ("x1", "x0"):
        s = -1 if wand == "x1" else 1
        x0, x1 = sorted((w_pos, w_pos + s * diep))
        y0, y1 = langs - breed / 2, langs + breed / 2
        kop = wand
    else:
        s = -1 if wand == "y1" else 1
        y0, y1 = sorted((w_pos, w_pos + s * diep))
        x0, x1 = langs - breed / 2, langs + breed / 2
        kop = wand
    k = Kader(x0, x1, y0, y1, kop)          # u = 0 aan de wand, u = diep aan de voorkant
    zt = 0.82 if not fontein else 0.85
    hb = 0.16 if not fontein else 0.13
    bak = kern.verschil(k.blok(0.0, diep, 0, breed, zt - hb, zt),
                        [k.blok(0.07, diep - 0.04, 0.045, breed - 0.045, zt - hb + 0.04, zt + 0.05)])
    m.add(bak, f"S14_{naam}", "porselein")
    met = []
    if not fontein:
        for v in (0.08, breed - 0.08):                                               # consoles
            met.append(k.blok(0.0, diep * 0.75, v - 0.012, v + 0.012, zt - hb - 0.10, zt - hb))
    xs, ys = k.p(diep * 0.55, breed / 2)
    met.append(cil(xs, ys, zt - hb - 0.20, zt - hb, 0.02, 8))                          # sifon
    wa = k.p(0.0, breed / 2)
    xa, ya = k.p(diep * 0.55, breed / 2)
    met.append(staaf((xa, ya, zt - hb - 0.20), (wa[0], wa[1], zt - hb - 0.20), 0.02, 8))  # afvoer naar de wand
    rv = (k.u[0], k.u[1])
    kranen = [breed / 2] if fontein else [breed * 0.28, breed * 0.72]
    for v in kranen:
        xk, yk = k.p(0.0, v)
        met.append(kraan(xk, yk, zt + 0.12, rv, 0.10))
    m.add(samen(met), f"S14_{naam}_Kranen", "metaal")
    if not fontein:
        ws, we = breed / 2 - 0.20, breed / 2 + 0.20
        m.add(k.blok(0.0, 0.012, ws, we, zt + 0.40, zt + 0.90), f"S14_{naam}_Spiegel", "spiegel")
        m.add(samen([k.blok(0.0, 0.11, ws, we, zt + 0.30, zt + 0.315)]), f"S14_{naam}_Planchet", "porselein")


def ovaal(k, uc, vc, z0, r0, z1, r1, rek, n=14):
    """Ovale afgeknotte kegel (as verticaal) in een Kader: straal r0 onder, r1 boven, 'rek' x langer langs u."""
    f = frustum(0.0, 0.0, z0, r0, z1, r1, n)
    S = np.eye(4)
    if k.u[0] != 0:
        S[0, 0] = rek
    else:
        S[1, 1] = rek
    f.apply_transform(S)
    x, y = k.p(uc, vc)
    f.apply_translation((x, y, 0.0))
    return f


def toilet(m, naam, x0, x1, yc, achter):
    """Staand toilet met laag reservoir tegen de gevel ('achter' = 'x0' of 'x1'), ovale pot richting de deur."""
    k = Kader(x0, x1, yc - 0.20, yc + 0.20, achter)        # u = 0 aan de gevel
    L = k.L
    uc = (0.18 + L) / 2 + 0.01                              # hart van de pot
    rek = (L - 0.19) / 2 / 0.18
    voet = ovaal(k, uc - 0.03, 0.20, 0.0, 0.12, 0.30, 0.10, 1.35)
    pot = kern.verschil(ovaal(k, uc, 0.20, 0.26, 0.13, 0.40, 0.18, rek),
                        [ovaal(k, uc, 0.20, 0.30, 0.09, 0.45, 0.145, rek)])
    por = [voet, pot,
           k.blok(0.0, 0.18, 0.0, 0.40, 0.58, 0.92),                              # reservoir
           k.blok(0.0, 0.20, -0.01, 0.41, 0.92, 0.94),                            # deksel reservoir
           k.blok(0.10, 0.20, 0.14, 0.26, 0.36, 0.58)]                            # aansluitstuk
    m.add(samen(por), f"S14_{naam}", "porselein")
    bril = kern.verschil(ovaal(k, uc, 0.20, 0.40, 0.185, 0.425, 0.185, rek),
                         [ovaal(k, uc, 0.20, 0.39, 0.12, 0.44, 0.12, rek * 1.08)])
    m.add(samen([bril, k.blok(0.185, 0.205, 0.04, 0.36, 0.425, 0.80)]), f"S14_{naam}_Bril", "wcbril")
    xa, ya = k.p(0.09, 0.32)
    met = [cil(xa, ya, 0.38, 0.58, 0.012, 8),                                       # toevoer
           k.blok(0.18, 0.20, 0.30, 0.36, 0.84, 0.86)]                              # spoelhendel
    m.add(samen(met), f"S14_{naam}_Beslag", "metaal")


def lamp(m, naam, x, y, zpl, soort):
    """Hanglamp: rozet aan het plafond, snoer, fitting, kap (wit email, hol) of opaalglazen bol, peertje."""
    z_onder = 2.10 if soort != "bol" else 2.18
    if zpl > ZP + 0.1:
        z_onder = 2.20
    donker = [cil(x, y, zpl - 0.025, zpl, 0.055, 10)]                                 # rozet
    if soort == "bol":
        r = 0.11
        zc = z_onder + r
        bol = trimesh.creation.icosphere(subdivisions=1, radius=r)
        bol.apply_translation((x, y, zc))
        m.add(bol, f"S14_{naam}_Hanglamp", "opaalglas")
        donker += [cil(x, y, zc + r - 0.01, zc + r + 0.04, 0.045, 10),                # houder
                   cil(x, y, zc + r + 0.04, zpl - 0.025, 0.004, 4)]                   # snoer
        licht = (x, y, zc)
    else:
        groot = soort == "kap_groot"
        r_o, h = (0.24, 0.17) if groot else (0.19, 0.14)
        z_top = z_onder + h
        kap = kern.verschil(frustum(x, y, z_onder, r_o, z_top, 0.05, 14),
                            [frustum(x, y, z_onder - 0.01, r_o - 0.012, z_top - 0.012, 0.035, 14)])
        m.add(kap, f"S14_{naam}_Hanglamp", "lampkap")
        donker += [cil(x, y, z_top - 0.05, z_top + 0.03, 0.022, 8),                     # fitting
                   cil(x, y, z_top + 0.03, zpl - 0.025, 0.004, 4)]
        peer = trimesh.creation.icosphere(subdivisions=1, radius=0.035)
        peer.apply_translation((x, y, z_top - 0.07))
        m.add(peer, f"S14_{naam}_Hanglamp_Peer", "gloeilamp")
        licht = (x, y, z_top - 0.07)
    m.add(samen(donker), f"S14_{naam}_Hanglamp_Snoer", "snoer")
    m.node_extras[f"S14_{naam}_Hanglamp"] = {
        "type": "lamp", "soort": "hanglamp " + ("opaalglazen bol" if soort == "bol" else "geemailleerde kap"),
        "lichtpunt": [round(float(c), 3) for c in kern.naar_gltf(licht)], "kleur": [1.0, 0.86, 0.66],
        "vermogen_w": 60 if soort == "kap_groot" else 40,
        "toelichting": "gloeilamp; de viewer kan hier een puntlicht plaatsen (besluit: hanglamp midden in elke kamer)"}


# ---------------------------------------------------------------------------------------------
# schoorsteenromp van stap 06 (onderkant) - gemeten in het model, anders uit de afspraken
# ---------------------------------------------------------------------------------------------
def romp_onderkant(m, naam):
    node = f"S06_Schoorsteen_{naam}_Romp"
    sch = {s["naam"].capitalize(): (s["x"], s["y"]) for s in kern.A["schoorstenen"]}[naam]
    if node not in m.scene.graph.nodes:
        return sch, 3.44, "afspraken (geen S06 in het model)"
    T, g = m.scene.graph[node]
    v = trimesh.transform_points(m.scene.geometry[g].vertices, T)
    a = kern.ANKER
    z = v[:, 1] + a["z"]
    return sch, float(z.min()), "gemeten op " + node


def kanaal_zolder(c0, z0, c1, z1, b0, b1):
    """Gemetseld kanaal van (c0, z0) schuin omhoog naar (c1, z1); doorsnede b0 onder, b1 boven."""
    pts = []
    for (cx, cy), z, b in ((c0, z0, b0), (c1, z1, b1)):
        for sx in (-1, 1):
            for sy in (-1, 1):
                pts.append((cx + sx * b / 2, cy + sy * b / 2, z))
    return trimesh.convex.convex_hull(np.array(pts))


# ---------------------------------------------------------------------------------------------
def bouw(m: kern.Model):
    # ---- bedden ----
    nb = 0
    for ruimte, lijst in BEDDEN.items():
        for i, (x0, x1, y0, y1, kop) in enumerate(lijst, 1):
            bed(m, f"{ruimte}_Bed_{i}" if len(lijst) > 1 else f"{ruimte}_Bed", x0, x1, y0, y1, kop)
            nb += 1

    # ---- losse kasten en inbouwkasten (plek uit stap 12) ----
    for naam, (x0, x1, y0, y1, voor, h, n, _) in KASTEN.items():
        kast(m, naam, x0, x1, y0, y1, voor, h, n)
    for ruimte, k in ind.KASTEN.items():
        knoop = ind.knoopnaam(ruimte).replace("Ruimte_", "")
        kast(m, knoop + "_Inbouw", k["x"][0], k["x"][1], k["y"][0], k["y"][1], "x0", ZP, 2, inbouw=True)

    # ---- wastafels en fonteintje ----
    for ruimte, (wand, wpos, langs, breed, diep) in WASTAFELS.items():
        wastafel(m, f"{ruimte}_Wastafel", wand, wpos, langs, breed, diep)
    f = FONTEIN
    wastafel(m, "WC_Fonteintje", "y0", f["y"][0], sum(f["x"]) / 2, f["x"][1] - f["x"][0], f["y"][1] - f["y"][0],
             fontein=True)

    # ---- toiletten ----
    toilet(m, "WC_Toilet", WC_LINKS["x"][0], WC_LINKS["x"][1], WC_LINKS["yc"], "x0")
    toilet(m, "WC_Rechts_Toilet", WC_RECHTS["x"][0], WC_RECHTS["x"][1], WC_RECHTS["yc"], "x1")

    # ---- keuken: aanrecht met onderkast, granito blad met gootsteen, kranen, tegels, plank ----
    a = AANRECHT
    ax0, ax1 = a["x"]
    ay0, ay1 = a["y"]
    g = a["gootsteen"]
    onder = [blok(ax0, ax1 - 0.06, ay0, ay1, 0.0, 0.08), blok(ax0, ax1 - 0.03, ay0, ay1, 0.08, 0.68)]
    deuren, panelen = [], []
    n = 4
    w = (ay1 - ay0) / n
    for i in range(n):
        y0, y1 = ay0 + i * w + 0.004, ay0 + (i + 1) * w - 0.004
        deuren.append(blok(ax1 - 0.03, ax1 - 0.01, y0, y1, 0.10, 0.64))
        panelen.append(blok(ax1 - 0.01, ax1 - 0.004, y0 + 0.06, y1 - 0.06, 0.18, 0.56))
    m.add(samen(onder), "S14_Keuken_Aanrecht_Onderkast", "kastverf")
    m.add(samen(deuren), "S14_Keuken_Aanrecht_Deuren", "kastverf")
    m.add(samen(panelen), "S14_Keuken_Aanrecht_Panelen", "kastpaneel")
    blad = kern.verschil(blok(ax0, ax1, ay0, ay1, 0.68, 0.85),
                         [blok(g["x"][0], g["x"][1], g["y"][0], g["y"][1], 0.70, 0.90)])
    m.add(blad, "S14_Keuken_Aanrecht_Blad", "granito")
    kr = [kraan(ax0, y, 1.08, (1, 0), 0.16) for y in (7.30, 7.56)]
    kr.append(cil(sum(g["x"]) / 2, sum(g["y"]) / 2, 0.695, 0.702, 0.035, 8))          # putje
    kr += [blok(ax0, ax0 + 0.14, 6.10, 6.12, 1.62, 1.75), blok(ax0, ax0 + 0.14, 6.98, 7.00, 1.62, 1.75)]  # plankdragers
    m.add(samen(kr), "S14_Keuken_Kranen", "metaal")
    m.add(blok(ax0, ax0 + 0.008, ay0, ay1 - 0.002, 0.85, 1.45), "S14_Keuken_Tegels", "tegel")
    m.add(blok(ax0, ax0 + 0.22, 6.00, 7.10, 1.75, 1.775), "S14_Keuken_Plank", "kastverf")

    # ---- keuken: fornuisbank met fornuis (p1), rookkap en pijp naar het kanaal (103) ----
    fo = FORNUIS
    bx0, bx1 = fo["bank_x"]
    by0, by1 = fo["bank_y"]
    m.add(samen([blok(bx0 + 0.02, bx1, by0, by1 - 0.02, 0.0, 0.08), blok(bx0, bx1, by0, by1, 0.08, 0.72)]),
          "S14_Keuken_Fornuisbank", "tegel")
    px0, px1 = fo["plaat_x"]
    py0, py1 = fo["plaat_y"]
    forn = [blok(px0, px1, py0, py1, 0.72, 0.84),                                     # gietijzeren fornuisje
            blok(px0 - 0.01, px1, py0, py1 + 0.01, 0.84, 0.86)]                       # kookplaat
    for yc in (py0 + 0.14, py1 - 0.14):                                               # twee pitten (ringen)
        forn.append(cil((px0 + px1) / 2, yc, 0.86, 0.875, 0.09, 12))
    forn.append(blok(px0 - 0.012, px0, py0 + 0.08, py1 - 0.08, 0.745, 0.815))         # deurtje voorkant
    # rookkap: van de wand in de hoek schuin omhoog tot de pijp
    kx, ky = 4.76, 4.73                        # pijp in de hoek; y binnen het wanddeel waar het kanaal tegen staat
    kap = trimesh.convex.convex_hull(np.array(
        [(x, y, 1.55) for x in (bx0 + 0.10, bx1 - 0.002) for y in (by0 + 0.002, by0 + 0.78)] +
        [(x, y, 2.00) for x in (kx - 0.08, kx + 0.08) for y in (ky - 0.06, ky + 0.10)]))
    zp, rp = 2.16, 0.045
    pijp = [cil(kx, ky, 1.98, zp, rp, 10),
            cil(kx, ky, zp - rp, zp + rp, rp + 0.006, 10),                               # bocht
            staaf((kx, ky, zp), (KANAAL_KEUKEN["x"][0] + 0.06, ky, zp), rp, 10),        # door de wand het kanaal in
            staaf((kern.A["uitbouw"]["x"][0] + 0.08, ky, zp), (kern.A["uitbouw"]["x"][0] + 0.095, ky, zp),
                  rp + 0.03, 10)]                                                        # rozet tegen de wand
    m.add(samen(forn + pijp), "S14_Keuken_Fornuis", "gietijzer")
    m.add(kap, "S14_Keuken_Rookkap", "zink")

    # ---- rookkanaal keuken (103): gemetseld kanaal in de hoek van de alkoof tot het plafond, dan door de kap
    #      schuin omhoog naar de linker schoorsteen ----
    kk = KANAAL_KEUKEN
    m.add(blok(kk["x"][0], kk["x"][1], kk["y"][0], kk["y"][1], 0.0, ZP + OV), "S14_Woonkamer_Rookkanaal_Keuken",
          "haardbaksteen")
    (sxl, syl), zl, herk_l = romp_onderkant(m, "Links")
    cl = (sum(kk["x"]) / 2, sum(kk["y"]) / 2)
    z_top_l = zl + 0.25
    m.add(kanaal_zolder(cl, ZP + 0.005, (sxl, syl), z_top_l, 0.24, 0.30), "S14_Zolder_Rookkanaal_Links",
          "haardbaksteen")

    # ---- hoekhaard (138 / 148) met kanaal naar de rechter schoorsteen ----
    hx, hy = HAARD["hoek"]
    b = HAARD["been"]
    A_, B_, C_ = (hx - b, hy), (hx, hy), (hx, hy - b)
    driehoek = Polygon([A_, B_, C_])
    M = np.array([(A_[0] + C_[0]) / 2, (A_[1] + C_[1]) / 2])
    t = np.array([C_[0] - A_[0], C_[1] - A_[1]]) / np.hypot(C_[0] - A_[0], C_[1] - A_[1])   # langs de voorkant
    nin = np.array([1, 1]) / np.sqrt(2)                                               # naar de hoek
    plaat = Polygon([(hx - b - 0.25, hy), (hx, hy), (hx, 3.70), (hx - 0.15, 3.70)])  # haardplaat, deur vrij
    m.add(kern.extrude(plaat, 0.0, 0.025), "S14_Woonkamer_Haardplaat", "hardsteen")
    lijf = kern.extrude(driehoek, 0.025, ZP + OV)
    bo, hoog, diep = 0.56, 0.62, 0.34
    ba = 0.20                                                                         # breedte achterwand (schuine wangen)
    stook = Polygon([M - t * bo / 2 - nin * 0.05, M + t * bo / 2 - nin * 0.05,
                     M + t * ba / 2 + nin * diep, M - t * ba / 2 + nin * diep])
    lijf = kern.verschil(lijf, [kern.extrude(stook, 0.13, 0.13 + hoog)])
    m.add(lijf, "S14_Woonkamer_Hoekhaard", "haardbaksteen")
    achter = Polygon([M - t * ba / 2 + nin * (diep - 0.02), M + t * ba / 2 + nin * (diep - 0.02),
                      M + t * ba / 2 + nin * (diep - 0.005), M - t * ba / 2 + nin * (diep - 0.005)])
    vloer = Polygon([M - t * (bo / 2 - 0.01) + nin * 0.0, M + t * (bo / 2 - 0.01) + nin * 0.0,
                     M + t * (ba / 2 - 0.005) + nin * (diep - 0.005), M - t * (ba / 2 - 0.005) + nin * (diep - 0.005)])
    m.add(samen([kern.extrude(achter, 0.13, 0.13 + hoog), kern.extrude(vloer, 0.13, 0.135)]),
          "S14_Woonkamer_Hoekhaard_Roet", "roet")
    # haardrooster (gietijzer) in de stookopening
    rooster = Polygon([M - t * 0.17 + nin * 0.06, M + t * 0.17 + nin * 0.06,
                       M + t * 0.10 + nin * 0.24, M - t * 0.10 + nin * 0.24])
    m.add(kern.extrude(rooster, 0.135, 0.20), "S14_Woonkamer_Hoekhaard_Rooster", "gietijzer")
    # schoorsteenmantel: houten plank over de voorkant, licht uitkragend
    mantel = Polygon([(hx - b - 0.06, hy), (hx, hy), (hx, hy - b - 0.06)])
    m.add(kern.extrude(mantel, 1.12, 1.17), "S14_Woonkamer_Hoekhaard_Mantel", "meubelhout")
    (sxr, syr), zr, herk_r = romp_onderkant(m, "Rechts")
    z_top_r = zr + 0.25
    m.add(kanaal_zolder(HAARD["ruit"], ZP + 0.005, (sxr, syr), z_top_r, 0.30, 0.32), "S14_Zolder_Rookkanaal_Rechts",
          "haardbaksteen")

    # ---- kachel in de uitbouw (137) met pijp tot +3,17 (aansluiting S05_Rookpijp_Kachel) ----
    kx0, kx1 = KACHEL["x"]
    ky0, ky1 = KACHEL["y"]
    kcx, kcy = (kx0 + kx1) / 2, (ky0 + ky1) / 2          # 5,15 / 8,69 = hart pijp stap 05
    ks = KACHELSYMBOOL
    m.add(blok(ks["x"][0], ks["x"][1], ks["y"][0], ks["y"][1], 0.0, 0.012), "S14_Woonkamer_Kachelplaat", "hardsteen")
    # derde vakje van het p2-symbool (y 9,03-9,43): kolenkit als eenvoudige open bak met kolen
    bx_0, bx_1, by_0, by_1 = ks["x"][0] + 0.05, ks["x"][0] + 0.40, ky1 + 0.06, ks["y"][1] - 0.04
    kit = kern.verschil(blok(bx_0, bx_1, by_0, by_1, 0.012, 0.38),
                        [blok(bx_0 + 0.012, bx_1 - 0.012, by_0 + 0.012, by_1 - 0.012, 0.03, 0.45)])
    kit = samen([kit, blok(bx_0 + 0.10, bx_1 - 0.10, by_1 - 0.004, by_1 + 0.012, 0.30, 0.33)])   # handgreep
    m.add(kit, "S14_Woonkamer_Kolenkit", "gietijzer")
    m.add(blok(bx_0 + 0.012, bx_1 - 0.012, by_0 + 0.012, by_1 - 0.012, 0.03, 0.27), "S14_Woonkamer_Kolenkit_Kolen", "roet")
    lx0, lx1, ly0, ly1 = kcx - 0.19, kcx + 0.21, kcy - 0.24, kcy + 0.24
    kach = [blok(lx0, lx1, ly0, ly1, 0.14, 0.82),                                    # romp
            blok(lx0 - 0.015, lx1 + 0.015, ly0 - 0.015, ly1 + 0.015, 0.12, 0.15),     # voetrand
            blok(lx0 - 0.02, lx1 + 0.02, ly0 - 0.02, ly1 + 0.02, 0.82, 0.86),         # kookplaat
            blok(lx0 + 0.06, lx1 - 0.06, ly0 + 0.06, ly1 - 0.06, 0.86, 0.92),         # kroon
            blok(lx1, lx1 + 0.015, kcy - 0.15, kcy + 0.15, 0.36, 0.68),               # vuurdeur
            blok(lx1, lx1 + 0.015, kcy - 0.13, kcy + 0.13, 0.18, 0.28),               # asla
            blok(lx1 + 0.015, lx1 + 0.04, kcy + 0.10, kcy + 0.12, 0.50, 0.54)]        # greep
    for sx in (lx0 + 0.03, lx1 - 0.03):
        for sy in (ly0 + 0.03, ly1 - 0.03):
            kach.append(cil(sx, sy, 0.012, 0.13, 0.022, 6))                           # pootjes
    kach += [cil(kcx, kcy, 0.90, 3.17 + 0.01, 0.065, 16),                             # kachelpijp
             cil(kcx, kcy, 1.60, 1.64, 0.072, 16)]                                    # sleutel/mof
    m.add(samen(kach), "S14_Woonkamer_Kachel", "gietijzer")
    m.add(kern.verschil(cil(kcx, kcy, ZPU - 0.012, ZPU, 0.13, 16), [cil(kcx, kcy, ZPU - 0.05, ZPU + 0.05, 0.066, 16)]),
          "S14_Woonkamer_Kachel_Rozet", "metaal")
    m.add(blok(lx1 + 0.003, lx1 + 0.016, kcy - 0.09, kcy + 0.09, 0.44, 0.60), "S14_Woonkamer_Kachel_Mica", "roet")

    # ---- badkamer: ronde tobbe met wandkraan ----
    tc, tr = TOBBE["c"], TOBBE["r"]
    tobbe = kern.verschil(frustum(tc[0], tc[1], 0.0, tr - 0.05, 0.40, tr - 0.005, 20),
                          [frustum(tc[0], tc[1], 0.04, tr - 0.075, 0.45, tr - 0.025, 20)])
    rand = kern.verschil(cil(tc[0], tc[1], 0.39, 0.42, tr + 0.008, 20), [cil(tc[0], tc[1], 0.30, 0.50, tr - 0.02, 20)])
    oren = []
    for s_ in (-1, 1):                                       # twee handgrepen (oren) langs de wand
        oren.append(blok(tc[0] - 0.05, tc[0] + 0.05, tc[1] + s_ * (tr - 0.01) - 0.012, tc[1] + s_ * (tr - 0.01) + 0.012,
                         0.33, 0.36))
    m.add(samen([tobbe, rand] + oren), "S14_Badkamer_Tobbe", "zink")
    m.add(samen([kraan(tc[0] - 0.05, ind.Y1, 0.80, (0, -1), 0.16), kraan(tc[0] + 0.12, ind.Y1, 0.80, (0, -1), 0.10),
                 cil(tc[0] - 0.05, ind.Y1 - 0.02, 0.02, 0.80, 0.012, 6)]), "S14_Badkamer_Kranen", "metaal")

    # ---- douchehoek: tegelvloer, putje, twee kranen en douchekop op de wand x 12,18 ----
    dx0, dx1 = ind.WANDEN["Rechtsachter_Portaal"][1] + 0.016, ind.WANDEN["Portaal_Badkamer"][0] - 0.016
    m.add(blok(dx0, dx1, ind.Y_DOUCHE, ind.Y1 - 0.016, 0.0, 0.008), "S14_Douchehoek_Vloer", "tegel")
    xw = ind.WANDEN["Portaal_Badkamer"][0]
    du = [cil(DOUCHE["put"][0], DOUCHE["put"][1], 0.008, 0.012, 0.07, 10)]
    du += [kraan(xw, y, 1.05, (-1, 0), 0.08) for y in DOUCHE["kranen_y"]]
    ym = sum(DOUCHE["kranen_y"]) / 2
    # geen samenvallende hoekpunten tussen de delen: elk deel blijft een gesloten lichaam (overlappend)
    du += [cil(xw - 0.025, ym, 1.042, 2.03, 0.011, 6),                                # stijgbuis
           staaf((xw - 0.028, ym, 2.02), (xw - 0.30, ym, 2.02), 0.011, 6),            # arm
           frustum(xw - 0.30, ym, 1.94, 0.075, 2.026, 0.022, 10)]                     # douchekop (sproeier)
    du += [staaf((xw - 0.025, DOUCHE["kranen_y"][0] - 0.004, 1.05),
                 (xw - 0.025, DOUCHE["kranen_y"][1] + 0.004, 1.05), 0.011, 6)]        # verdeelbuis tussen de kranen
    m.add(samen(du), "S14_Douchehoek_Kranen", "metaal")

    # ---- hanglampen ----
    for naam, x, y, zpl, soort in LAMPEN:
        lamp(m, naam, x, y, zpl, soort)

    # ---- rapportage ----
    m.detail(94, "gebouwd", f"hoekhaard in de hoek woonkamer/alkoof rechts (x {hx - b:.2f}-{hx:.2f}, y {hy - b:.2f}-{hy:.2f}, "
             "benen 0,80; p2 driehoek 8,40-9,20 / 3,76-4,56): gemetselde boezem tot het plafond, stookopening "
             f"{bo:.2f} x {hoog:.2f} met roetwand en rooster, houten mantel op +1,12, hardstenen haardplaat; kanaal "
             f"(p2-ruitje {HAARD['ruit'][0]:.2f}/{HAARD['ruit'][1]:.2f}) door het plafond schuin naar de rechter schoorsteen")
    m.detail(148, "gebouwd", "hoekhaard ook op p2 (zwarte driehoek met ruitje): zie 94")
    m.detail(103, "gebouwd", f"rookkanaal keuken: gemetseld kanaal 0,20 x 0,20 in de hoek van de alkoof "
             f"(x {kk['x'][0]:.2f}-{kk['x'][1]:.2f}, y {kk['y'][0]:.2f}-{kk['y'][1]:.2f}; p2-blokje, p1 idem) van vloer "
             f"tot plafond; op zolder schuin omhoog tot in de romp van de linker schoorsteen (onderkant romp "
             f"+{zl:.2f}, {herk_l}); de fornuispijp loopt door de keukenwand het kanaal in")
    m.detail(98, "aanname", "stipjes p1 gelezen als lamppunten; het besluit zegt een hanglamp midden in elke kamer, "
             "maar de T-vormige woonkamer heeft er drie gekregen (voorkamer, alkoof, uitbouw/erker): open vraag")
    m.detail(100, "gebouwd", f"aanrecht x {ax0:.2f}-{ax1:.2f}, y {ay0:.2f}-{ay1:.2f} (p2; p1 0,60 x 2,10) langs de wand met "
             "de kamer linksachter: onderkast met 4 deurtjes, granito blad +0,85, wandtegels, plank")
    m.detail(101, "gebouwd", f"gootsteen uitgespaard in het blad (x {g['x'][0]:.2f}-{g['x'][1]:.2f}, y {g['y'][0]:.2f}-"
             f"{g['y'][1]:.2f}, p2) bij de achtergevel, twee wandkranen op de p2-kruisjes")
    m.detail(102, "aanname", "fornuis met rookkap volgens p1 (p2 tekent het niet, maar wel het kanaal): betegelde "
             "fornuisbank x 4,30-4,90 / y 4,66-5,70, gietijzeren fornuis met twee pitten, zinken rookkap en pijp door "
             "de wand naar het kanaal (103)")
    m.detail(104, "gebouwd", "hanglamp midden in de keuken (besluit)")
    m.detail(111, "gebouwd", "kast in de linkervoorhoek x 0,10-0,64 / y 0,10-1,08 (p2), deuren naar de kamer")
    m.detail(112, "gebouwd", "wastafel tegen de wand met de woonkamer (p2 y 0,58-1,23), met kranen, spiegel en planchet")
    m.detail(115, "gebouwd", "wastafel in de rechterachterhoek tegen de wand met het portaal (p2 x 12,41-13,05)")
    m.detail(116, "gebouwd", "kast naast de hoekhaard x 9,27-10,97 / y 3,98-4,60 (p2 9,27-11,04; 7 cm ingekort zodat het "
             "lijstwerk en de draaicirkel van de portaaldeur vrij zijn), drie deuren naar de kamer")
    m.detail(119, "gebouwd", "wastafel bij de achtergevel tegen de wand met het portaal (p2 y 6,70-7,51)")
    m.detail(120, "gebouwd", "inbouwkast x 10,50-10,90 / y 5,62-6,68 (plek stap 12) tot het plafond, twee deuren en "
             "bovenkastje")
    m.detail(127, "gebouwd", f"elektrische verlichting: {len(LAMPEN)} hanglampen (kap of opaalglazen bol) met rozet, "
             "snoer en peertje; lichtpunt in de extras van elke S14_*_Hanglamp; de verandalamp is S07_Lamp_Bol (stap 07)")
    m.detail(137, "gebouwd", f"kachel tegen de linker uitbouwwand: gietijzeren romp {lx1 - lx0:.2f} x {ly1 - ly0:.2f} "
             f"(x {lx0:.2f}-{lx1:.2f} / y {ly0:.2f}-{ly1:.2f}) op pootjes, hart {kcx:.2f} / {kcy:.2f} = pijp stap 05 "
             "(afspraken x 4,90-5,40 / y 8,35-9,03); hardstenen plaat over het hele p2-symbool (x 4,92-5,46 / y 8,33-"
             "9,43), in het derde vakje (y 9,03-9,43) een kolenkit; pijp 0,13 door het plafond +2,80 tot +3,17 "
             "(daar sluit S05_Rookpijp_Kachel aan)")
    m.detail(39, "gebouwd", "binnendeel van de rookpijp: van de kachel door het plafond tot +3,17, sluit daar aan op S05_Rookpijp_Kachel (boven het dak: stap 05)")
    m.detail(143, "gebouwd", f"inrichting kamer linksvoor: 4 bedden (p2), wastafel, kast")
    m.detail(144, "gebouwd", "WC links: toilet met laag reservoir tegen de gevel, fonteintje tegen de wand met de kamer")
    m.detail(145, "gebouwd", "kamer linksachter: bed, wastafel, inbouwkast (x 1,88-2,40); keuken: aanrecht en gootsteen")
    m.detail(146, "gebouwd", "kamer rechtsvoor: 4 bedden (3 naast elkaar + 1 langs de gevel), 2 kasten, wastafel")
    m.detail(147, "gebouwd", "rechtsachter: bed, wastafel, inbouwkast; badkamer met ronde zinken tobbe (besluit) en "
             "wandkraan; WC rechts met toilet; douchehoek met tegelvloer, putje, twee kranen en douchekop")

    m.aanname("meubelmaten afgemeten op p2 (bronregistratie); bedden 0,80-0,87 x 1,88-2,00, matras +0,45, hoofdstijlen "
              "0,72 en voetstijlen 0,55 hoog: alles minstens 2 cm onder de laagste borstwering (V1 0,744; R1 0,755; "
              "L3 0,82)", (143, 146))
    m.aanname("hoofdeinde van de bedden: tegen een wand; in de kamer rechtsachter aan de deurkant zodat het hoofdbord "
              "niet voor raam A2 staat", (143, 145, 146, 147))
    m.aanname("losse kasten 1,95 hoog, licht creme geschilderd, met paneeldeuren en zwarte knopjes; inbouwkasten tot "
              "het plafond met bovenkastje", (111, 116, 120))
    m.aanname("wastafels porselein, bovenkant +0,82, op consoles, met twee kranen, spiegel en planchet; fonteintje "
              "0,28 x 0,24 (p2 0,40 x 0,30): ingekort zodat het vrij blijft van de wand WC/gang (x 1,30) en het "
              "lijstwerk van de WC-deur; die deur draait naar de gang", (112, 115, 119, 144))
    m.aanname("toiletten: staande pot met laag reservoir (een hoog reservoir zou voor de hoge ramen L2/R2 hangen), "
              "0,60 diep vanaf de gevel (binnen de p2-omtrek) zodat de loopruimte voor de pot zo groot mogelijk is",
              (144, 147))
    m.aanname("de ronde tobbe is van zink, diameter 0,62, 0,48 hoog (p2-cirkel 0,58); wandkraan boven de tobbe", (147,))
    m.aanname("kachel: hart uit de afspraken (vak x 4,90-5,40 / y 8,35-9,03 = pijp stap 05), romp 0,40 x 0,48; het "
              "p2-symbool (x 4,92-5,46 / y 8,33-9,43, 1,10 lang, 3 vakjes) gelezen als kachelplaat met kachel in de "
              "eerste twee vakjes en een kolenkit (open bak 0,35 x 0,30, 0,38 hoog) in het derde", (137,))
    m.aanname("hoekhaard van rode baksteen (geen bron voor het materiaal); boezem tot het plafond; schoorsteenmantel hout",
              (94,))
    m.aanname(f"rookkanalen op zolder als gemetselde kanalen 0,24-0,32 breed, van het plafond (+{ZP:.2f}) schuin tot "
              f"0,25 in de schoorsteenromp (onderkant links +{zl:.2f}, rechts +{zr:.2f}, {herk_r})", (103, 94))
    m.aanname("hanglampen: onderkant kap +2,10 (bol +2,18; uitbouw +2,20), midden in elke ruimte; in de T-vormige "
              "woonkamer drie lampen; geen lamp in de douchehoek (hoort bij het portaal)", (98, 104, 127))
    m.aanname("douchehoek: tegelvloer met putje, twee kranen en douchekop op de wand met de badkamer (p2: putje en "
              "twee kruisjes)", (147,))
    m.rapporten[STAP]["bedden"] = nb
