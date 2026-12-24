"""Stap 08 - Achterportiek: houten plateau op palen langs de achtergevel (x 0,13-4,80) op vloerpeil, met
een steile trap tegenover de deur van de kamer linksachter en een trap in twee delen tegenover de
keukendeur (deel 1 langs de linker uitbouwwand naar achteren, bordes, deel 2 haaks van de uitbouw af).
Leuningen waar de valhoogte dat vraagt.

Bronnen: p2 plattegrond (palen, plankenvloer, trapje met pijl, looppijlen, blauwe dubbele lijn),
uitleg opdrachtgever 21-12-2026 (besluiten bij 138-142), p5 (hoogteverschil achter).
Alle maten afgemeten met afspraken.json -> bronregistratie -> p2_plattegrond, tenzij anders vermeld.

Niet in deze stap: deuren A4/A6 (stap 10), plint/onderbouw achter het plateau (stap 04), dak, overstek
en regenpijp (stap 05). De 'luifel' van p5 (141) is de overstek van het hoofddak: zie m.detail(141).
"""
import re

import numpy as np
import trimesh
from shapely.geometry import Polygon, box

import kern

STAP = "08"
TITEL = "Achterportiek"

kern.MATERIALEN.setdefault("beton", (0.62, 0.61, 0.58))      # poeren en stoepplaten onder de trapvoeten

MV = lambda y: float(kern.maaiveld_z(0.0, y))                 # noqa: E731  maaiveld (vlak in x)
EZ = np.array([0.0, 0.0, 1.0])

# ---- maten (intern, meters) ----
PL = kern.A["achterportiek"]["plateau"]
BEKLEDING = 0.025                               # potdekselwerk stap 11: tot 0,025 buiten het wandvlak
VRIJ = BEKLEDING + 0.035                        # palen, regels, handregels: >= 0,03 buiten de bekleding (0,06)
AANSLUIT = BEKLEDING + 0.005                    # vloer/muurplaat sluiten aan tegen de bekleding (5 mm kier)
PX0, PX1 = PL["x"][0], PL["x"][1] - AANSLUIT    # plateau x 0,26-4,77
PY0, PY1 = kern.BY + AANSLUIT, PL["y"][1]       # 7,89-8,96
T_PLANK = 0.028                                 # dikte vloerdelen
KANT = 0.025                                    # kantplank voor de rand (y 8,96-8,985)
Y_RAND = PY1 + KANT                             # buitenkant plateau incl. kantplank = kop van de trappen
PAAL = 0.12                                     # palen 0,12 x 0,12 (p2: vierkantjes van ca. 0,11)
PAAL_Y = PY1 - PAAL / 2                         # palen in de buitenrand (y 8,84-8,96)
PALEN_X = list(PL["palen_x"])                   # p2: 0,46 / 1,61 / 2,69 / 3,83 afgemeten; 4,69 aanname
PALEN_X[4] = min(PALEN_X[4], PL["x"][1] - VRIJ - 0.06)   # 4,68: 0,06 vrij van de uitbouwwand (bekleding + 0,035)
POER_UITBOUW = (4.59, 4.79)                     # poeren bij de uitbouw: vrij van de plint van stap 04
LEUNING = 0.95                                  # bovenkant paal; met handregel ca. 1,00 boven het plateau
HR_B, HR_H = 0.11, 0.045                        # handregel (groen)
REGEL_H, REGEL_T = 0.11, 0.022                  # witte regels (planken) van het hekwerk

# steile trap (p2: x 0,51-1,52 = stippen van de voetpalen, y 8,99-9,50; lijnen op y 9,15 / 9,30 / 9,48)
ST_X0, ST_X1 = kern.A["achterportiek"]["steile_trap"]["x"]   # hart voetpalen 0,51 en 1,52
ST_VP = 0.08                                    # voetpalen 0,08; de trapbomen staan tegen de binnenkant
ST_N, ST_G = 4, 0.14                            # 4 treden (detail 140), aantrede 0,14

# trap in twee delen (p2: looppijl deel 1 op x 4,37; pijl deel 2 op y 11,1; stippellijn y 10,54;
# blauwe dubbele lijn y 11,64, x 3,13-4,6 en schuin naar de erker)
T1_X0, T1_X1 = 3.89, 4.62                       # deel 1 tussen de palen 3,83 en 4,68
BO_Y0, BO_Y1 = 10.56, 11.60                     # bordes en deel 2 (stippellijn .. blauwe lijn)
N1, N2 = 5, 2                                   # treden in deel 1 en deel 2 (bordes ertussen)


# ---------------------------------------------------------------------------------------------
# geometriehulpen
# ---------------------------------------------------------------------------------------------
def _frame(o, d):
    """Lokaal stelsel van een trap: s langs de looprichting d (horizontaal), z omhoog, c dwars (d x z).
    Geeft 4x4-matrix lokaal (s, z, c) -> intern."""
    d = np.array([d[0], d[1], 0.0]) / np.hypot(d[0], d[1])
    c = np.cross(d, EZ)
    T = np.eye(4)
    T[:3, 0], T[:3, 1], T[:3, 2] = d, EZ, c
    T[:3, 3] = (o[0], o[1], 0.0)
    return T


def _lokaal_blok(T, s0, s1, z0, z1, c0, c1):
    """Blok in lokale trapcoordinaten (s, z, c)."""
    b = trimesh.creation.box(extents=(s1 - s0, z1 - z0, c1 - c0))
    b.apply_translation(((s0 + s1) / 2, (z0 + z1) / 2, (c0 + c1) / 2))
    b.apply_transform(T)
    return b


def _lokaal_profiel(T, poly: Polygon, c0, c1):
    """Profiel in het (s, z)-vlak, dik van c0 tot c1 (bijv. een trapboom)."""
    p = trimesh.creation.extrude_polygon(poly, c1 - c0)
    p.apply_translation((0, 0, c0))
    p.apply_transform(T)
    return p


def _balk(p, q, b, h):
    """Balk (b breed horizontaal, h hoog) met de hartlijn van p naar q, ook schuin."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    a = (q - p) / np.linalg.norm(q - p)
    w = np.cross(EZ, a)
    w = w / np.linalg.norm(w)
    u = np.cross(a, w)
    T = np.eye(4)
    T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = a, w, u, (p + q) / 2
    return trimesh.creation.box(extents=(np.linalg.norm(q - p), b, h), transform=T)


def _nl(t):
    """Decimale punten in getallen -> komma (rapport in het Nederlands)."""
    return re.sub(r"(?<=\d)\.(?=\d)", ",", t)


def _plat(delen):
    return trimesh.util.concatenate([d for d in delen if d is not None])


class Trap:
    """Rechte trap die DAALT in richting d vanaf de kop (o, z_kop). Treden k = 1..n op z_kop - k*r,
    tree k van s = (k-1)*g tot k*g (+ neus). Daarna volgt het onderste niveau (bordes of maaiveld)."""

    def __init__(self, o, d, breedte, z_kop, z_voet, n, g, boom_t=0.05):
        self.T = _frame(o, d)
        self.B, self.zk, self.zv, self.n, self.g, self.bt = breedte, z_kop, z_voet, n, g, boom_t
        self.r = (z_kop - z_voet) / (n + 1)
        self.helling = np.degrees(np.arctan2(self.r, g))

    def z_lijn(self, s):           # lijn over de trapneuzen
        return self.zk - self.r / self.g * s

    def treden(self, dikte=0.045, neus=0.025, terug=0.0):
        uit = []
        for k in range(1, self.n + 1):
            s0 = max((k - 1) * self.g - terug, 0.005)
            zt = self.zk - k * self.r
            uit.append(_lokaal_blok(self.T, s0, k * self.g + neus, zt - dikte, zt, self.bt, self.B - self.bt))
        return _plat(uit)

    def bomen(self, boven=0.07, onder=0.20, s_max=None):
        """Twee trapbomen: strook rond de neuslijn, kop verticaal afgezaagd (s >= 0, z <= kop),
        voet horizontaal op z_voet (of verticaal op s_max als de trap op een bordes eindigt)."""
        k = self.r / self.g
        L = 6.0
        band = Polygon([(-1, self.zk + k + boven), (L, self.zk - k * L + boven),
                        (L, self.zk - k * L - onder), (-1, self.zk + k - onder)])
        s1 = s_max if s_max is not None else L
        z0 = self.zv if s_max is None else -10
        prof = band.intersection(box(0.0, z0, s1, self.zk))
        return _plat([_lokaal_profiel(self.T, prof, 0.0, self.bt),
                      _lokaal_profiel(self.T, prof, self.B - self.bt, self.B)])

    def punt(self, s, c, z):
        return (self.T @ np.array([s, z, c, 1.0]))[:3]


def _paal(x, y, z_top, maat=PAAL, poer=True):
    """Paal van de poer tot z_top, met betonpoer (bovenkant 0,10 boven het maaiveld). Bij de uitbouw
    (x > 4,5) is de poer smaller (x 4,59-4,79) zodat hij niet in de plint van stap 04 steekt."""
    zg = MV(y)
    paal = kern.blok(x - maat / 2, x + maat / 2, y - maat / 2, y + maat / 2, zg + 0.10, z_top)
    px0, px1 = POER_UITBOUW if x > 4.5 else (x - 0.13, x + 0.13)
    p = kern.blok(px0, px1, y - 0.13, y + 0.13, zg - 0.25, zg + 0.10) if poer else None
    return paal, p


def _hekwerk(p, q, z_hr, gezicht, regels=(0.22, 0.47, 0.72), plank_z=None):
    """Hekwerk tussen twee paalkoppen p, q (x, y): handregel op z_hr (bovenkant paal) en witte regels
    aan de buitenkant ('gezicht' = verschuiving (dx, dy) naar het buitenvlak van de palen).
    z_hr mag per punt verschillen (schuin hekwerk langs een trap): z_hr = (z_p, z_q)."""
    zp, zq = (z_hr, z_hr) if np.isscalar(z_hr) else z_hr
    p3 = np.array([p[0], p[1], zp + HR_H / 2])
    q3 = np.array([q[0], q[1], zq + HR_H / 2])
    hr = _balk(p3, q3, HR_B, HR_H)
    g = np.array([gezicht[0], gezicht[1], 0.0])
    planken = []
    for zr in regels:                      # zr = afstand onder de bovenkant van de paal (midden regel)
        a = np.array([p[0], p[1], zp - (LEUNING - zr)]) + g
        b = np.array([q[0], q[1], zq - (LEUNING - zr)]) + g
        planken.append(_balk(a, b, REGEL_T, REGEL_H))
    return hr, (_plat(planken) if planken else None)


# ---------------------------------------------------------------------------------------------
def bouw(m: kern.Model):
    # ================= plateau =================
    # vloerdelen evenwijdig aan de gevel (p2: lijnen langs de gevel), 9 delen van ca. 0,115 met 1 cm voeg
    n_del = 9
    w = (PY1 - PY0) / n_del
    delen = [kern.blok(PX0, PX1, PY0 + i * w + 0.005, PY0 + (i + 1) * w - 0.005, -T_PLANK, 0.0)
             for i in range(n_del)]
    m.add(_plat(delen), "S08_Plateau_Vloer", "verandahout")

    # onderslag: muurplaat tegen de gevel, randbalk tegen de binnenkant van de palen, kinderbinten ertussen
    zb = -T_PLANK
    ond = [kern.blok(PX0, PX1, PY0, PY0 + 0.07, zb - 0.17, zb),                            # muurplaat
           kern.blok(PX0, PX1, PY1 - PAAL - 0.075, PY1 - PAAL, zb - 0.20, zb)]             # randbalk
    for x in np.linspace(PX0 + 0.025, PX1 - 0.025, 9):                                      # binten h.o.h. ca. 0,58
        ond.append(kern.blok(x - 0.025, x + 0.025, PY0 + 0.07, PY1 - PAAL - 0.075, zb - 0.15, zb))
    m.add(_plat(ond), "S08_Plateau_Balklaag", "verandahout")
    kant = [kern.blok(PX0 - KANT, PX1, PY1, Y_RAND, -0.23, 0.0),                           # kantplank buitenrand
            kern.blok(PX0 - KANT, PX0, PY0, PY1, -0.23, 0.0)]                              # kantplank kopse kant
    m.add(_plat(kant), "S08_Plateau_Kantplank", "verandahout")

    palen, poeren = [], []
    for x in PALEN_X:
        pa, po = _paal(x, PAAL_Y, LEUNING)
        palen.append(pa)
        poeren.append(po)
    # leuningstijlen aan de kopse kant (x 0,13): alleen boven het plateau, vast aan de kantplank
    Y_ACHTER = kern.BY + VRIJ + 0.04                              # achterste stijl 0,06 vrij van de gevel
    for y in (PY1 - 0.04, Y_ACHTER):
        palen.append(kern.blok(PX0, PX0 + 0.08, y - 0.04, y + 0.04, -0.20, LEUNING))

    # ================= steile trap (tegenover de deur van de kamer linksachter) =================
    y_voet_st = Y_RAND + (ST_N + 0.5) * ST_G
    zv_st = MV(y_voet_st) + 0.05                                  # op een betonnen stoepplaat
    sx0, sx1 = ST_X0 + ST_VP / 2, ST_X1 - ST_VP / 2              # trapbomen tegen de voetpalen
    st = Trap((sx0, Y_RAND), (0, 1), sx1 - sx0, 0.0, zv_st, ST_N, ST_G)
    m.add(st.treden(dikte=0.04, neus=0.0, terug=0.04), "S08_SteileTrap_Treden", "verandahout")
    m.add(st.bomen(boven=0.06, onder=0.16), "S08_SteileTrap_Bomen", "verandahout")
    # voetpalen (p2: stippen op de hoeken van de trapvoet), met handregels vanaf de plateaupalen
    s_vp = ST_N * ST_G                                           # p2: stippen op y ca. 9,51
    y_vp = Y_RAND + s_vp
    z_vp = MV(y_vp) + 1.00
    hekken, regels = [], []
    for xt, x in ((PALEN_X[0], ST_X0), (PALEN_X[1], ST_X1)):
        pa, po = _paal(x, y_vp, z_vp, maat=ST_VP)
        palen.append(pa)
        poeren.append(po)
        hr, _ = _hekwerk((xt, PAAL_Y), (x, y_vp), (LEUNING, z_vp), (0, 0), regels=())
        hekken.append(hr)
    plaat_st = kern.blok(ST_X0 - 0.10, ST_X1 + 0.10, Y_RAND + ST_N * ST_G - 0.05, Y_RAND + ST_N * ST_G + 0.45,
                         MV(y_voet_st) - 0.10, zv_st)
    poeren.append(plaat_st)

    # ================= trap in twee delen (tegenover de keukendeur) =================
    zv2 = MV((BO_Y0 + BO_Y1) / 2) + 0.05                          # stoepplaat aan de voet van deel 2
    r = (0.0 - zv2) / (N1 + 1 + N2 + 1)                           # gelijke optrede over beide delen
    g1 = (BO_Y0 - Y_RAND) / N1
    z_bordes = -(N1 + 1) * r
    g2 = g1                                                       # zelfde aantrede in beide delen (besluit)
    x_voet2 = T1_X0 - (N2 + 1) * g2                               # neuslijn deel 2 raakt de stoep
    d1 = Trap((T1_X0, Y_RAND), (0, 1), T1_X1 - T1_X0, 0.0, z_bordes, N1, g1)
    d2 = Trap((T1_X0, BO_Y0), (-1, 0), BO_Y1 - BO_Y0, z_bordes, zv2, N2, g2)
    m.add(_plat([d1.treden(), d2.treden()]), "S08_Trap_Treden", "verandahout")
    m.add(_plat([d1.bomen(s_max=N1 * g1), d2.bomen()]), "S08_Trap_Bomen", "verandahout")

    # bordes: vloerdelen, randbalken, vier hoekpalen (buiten de looplijnen) op poeren
    bx0, bx1 = T1_X0, T1_X1
    nb = 8
    wb = (BO_Y1 - BO_Y0) / nb
    bordes = [kern.blok(bx0, bx1, BO_Y0 + i * wb + 0.005, BO_Y0 + (i + 1) * wb - 0.005, z_bordes - T_PLANK, z_bordes)
              for i in range(nb)]
    zbb = z_bordes - T_PLANK
    bordes += [kern.blok(bx0, bx1, BO_Y0, BO_Y0 + 0.06, zbb - 0.15, zbb),
               kern.blok(bx0, bx1, BO_Y1 - 0.06, BO_Y1, zbb - 0.15, zbb),
               kern.blok(bx0, bx0 + 0.06, BO_Y0 + 0.06, BO_Y1 - 0.06, zbb - 0.15, zbb),
               kern.blok(bx1 - 0.06, bx1, BO_Y0 + 0.06, BO_Y1 - 0.06, zbb - 0.15, zbb),
               kern.blok(bx0 + 0.06, bx1 - 0.06, (BO_Y0 + BO_Y1) / 2 - 0.025, (BO_Y0 + BO_Y1) / 2 + 0.025,
                         zbb - 0.12, zbb)]
    m.add(_plat(bordes), "S08_Bordes", "verandahout")
    z_bp = z_bordes + 1.05
    L1, L2 = (PALEN_X[3], BO_Y0 - 0.06), (PALEN_X[4], BO_Y0 - 0.06)
    L3, L4 = (PALEN_X[4], BO_Y1 + 0.06), (PALEN_X[3], BO_Y1 + 0.06)
    for (x, y) in (L1, L2, L3, L4):
        pa, po = _paal(x, y, z_bp)
        palen.append(pa)
        poeren.append(po)
    yF = BO_Y1 + 0.06
    xF = x_voet2 + 0.05
    z_F = MV(yF) + 1.00
    pa, po = _paal(xF, yF, z_F, maat=0.10)
    palen.append(pa)
    poeren.append(po)
    plaat2 = kern.blok(x_voet2 - 0.40, d2.punt(N2 * g2, 0, 0)[0] + 0.05, BO_Y0 - 0.05, BO_Y1 + 0.02,
                       MV((BO_Y0 + BO_Y1) / 2) - 0.10, zv2)
    poeren.append(plaat2)

    # ================= hekwerk =================
    uit = PAAL / 2 + REGEL_T / 2
    # plateau, voorrand: kopse hoek -> paal 0,46, en paal 1,61 -> 2,69 -> 3,83 (openingen bij de trappen)
    for p, q in (((PX0 + 0.04, PAAL_Y), (PALEN_X[0], PAAL_Y)),
                 ((PALEN_X[1], PAAL_Y), (PALEN_X[2], PAAL_Y)),
                 ((PALEN_X[2], PAAL_Y), (PALEN_X[3], PAAL_Y))):
        hr, rg = _hekwerk(p, q, LEUNING, (0, uit))
        hekken.append(hr)
        regels.append(rg)
    # plateau, kopse kant (x 0,13) langs de gevel
    hr, rg = _hekwerk((PX0 + 0.04, PAAL_Y), (PX0 + 0.04, Y_ACHTER), LEUNING, (-0.04 - REGEL_T / 2, 0))
    hekken.append(hr)
    regels.append(rg)
    # deel 1: buitenzijde (x 3,83) met regels, uitbouwzijde (x 4,72) alleen een handregel
    hr, rg = _hekwerk((PALEN_X[3], PAAL_Y), L1, (LEUNING, z_bp), (-uit, 0), regels=(0.30, 0.62))
    hekken.append(hr)
    regels.append(rg)
    hr, _ = _hekwerk((PALEN_X[4], PAAL_Y), L2, (LEUNING, z_bp), (0, 0), regels=())
    hekken.append(hr)
    # bordes: rechterzijde (naar de erker) en achterzijde; deel 2 achterzijde (blauwe lijn) schuin omlaag
    hr, rg = _hekwerk(L2, L3, z_bp, (-uit, 0))
    hekken.append(hr)
    regels.append(rg)
    hr, rg = _hekwerk(L4, L3, z_bp, (0, uit))
    hekken.append(hr)
    regels.append(rg)
    hr, rg = _hekwerk(L4, (xF, yF), (z_bp, z_F), (0, uit), regels=(0.30, 0.62))
    hekken.append(hr)
    regels.append(rg)
    # schuin stuk van de bordeshoek naar de erker (blauwe lijn p2), sluit de kier tussen bordes en erker
    e0, e1 = np.array(kern.A["uitbouw"]["erker_buitenkant"][0]), np.array(kern.A["uitbouw"]["erker_buitenkant"][1])
    t = (11.42 - e0[1]) / (e1[1] - e0[1])
    ps = e0 + t * (e1 - e0)                                       # punt op de buitenkant van de erkerzijde
    u = (e1 - e0) / np.linalg.norm(e1 - e0)
    n = np.array([-u[1], u[0]])                                   # normaal van de erker af (naar -x)
    if n[0] > 0:
        n = -n
    # eindpaal bij de erker, evenwijdig aan de schuine erkerzijde, 0,06 vrij van het wandvlak (bekleding + 0,035)
    def _rechthoek(d0, d1, b):
        return Polygon([ps + n * d0 - u * b / 2, ps + n * d0 + u * b / 2, ps + n * d1 + u * b / 2, ps + n * d1 - u * b / 2])
    ep_n0, ep_n1 = VRIJ + 0.005, VRIJ + 0.085                     # paal 0,10 (langs de erker) x 0,08
    zg_e = MV(ps[1])
    palen.append(kern.extrude(_rechthoek(ep_n0, ep_n1, 0.10), zg_e + 0.10, z_bp))
    poeren.append(kern.extrude(_rechthoek(ep_n0, ep_n0 + 0.20, 0.22), zg_e - 0.25, zg_e + 0.10))
    pe = tuple(ps + n * (ep_n0 + ep_n1) / 2)
    hr, rg = _hekwerk(L3, pe, z_bp, (0, 0))
    hekken.append(hr)
    regels.append(rg)

    m.add(_plat(palen), "S08_Palen", "hoekplank")
    m.add(_plat(poeren), "S08_Poeren", "beton")
    m.add(_plat(regels), "S08_Hekwerk_Regels", "hoekplank")
    m.add(_plat(hekken), "S08_Hekwerk_Handregel", "boeiboord")

    # ================= rapportage =================
    m.detail(138, "aanname", _nl(
             f"trap in twee delen tegenover de keukendeur: deel 1 x {T1_X0:.2f}-{T1_X1:.2f} van y {Y_RAND:.2f} naar "
             f"{BO_Y0:.2f} ({N1} treden, optrede {r:.3f}, aantrede {g1:.3f}, helling {d1.helling:.0f} gr); bordes "
             f"{T1_X1 - T1_X0:.2f} x {BO_Y1 - BO_Y0:.2f} op {z_bordes:+.2f}; deel 2 haaks (-x) over y "
             f"{BO_Y0:.2f}-{BO_Y1:.2f} tot x {x_voet2:.2f} ({N2} treden, aantrede {g2:.3f}, helling {d2.helling:.0f} gr) "
             f"op een stoepplaat {zv2:+.2f}; hekwerk langs de blauwe lijn en schuin naar de erker"))
    m.detail(139, "gebouwd", _nl(
             f"plateau x {PX0:.2f}-{PX1 + 0.01:.2f}, y 7,86-{PY1:.2f}, bovenkant 0: {n_del} vloerdelen langs de gevel, "
             f"muurplaat, randbalk, 9 binten, kantplank; 5 palen 0,12 op x {', '.join(f'{x:.2f}' for x in PALEN_X)} "
             f"op betonpoeren (maaiveld {MV(PAAL_Y):+.2f}); hekwerk 1,00 hoog"))
    m.detail(140, "gebouwd", _nl(
             f"steile trap tussen de voetpalen x {ST_X0:.2f}-{ST_X1:.2f} (hart), y {Y_RAND:.2f}-{Y_RAND + ST_N * ST_G:.2f}: {ST_N} open treden, "
             f"{ST_N + 1} optreden van {st.r:.3f}, aantrede {ST_G:.2f}, helling {st.helling:.0f} gr; twee voetpalen "
             f"(p2) met handregels aan beide kanten"))
    m.detail(141, "andere stap", "21-12-2026: luifel = dakoverstek (opdrachtgever). Overstek hoofddak 0,43 op "
             "+2,60 (stap 05); op p5 onderkant ca. +2,55 met de deur als maat. Geen aparte luifel gebouwd.")
    m.detail(142, "niet", "gemetselde stoep/treden op p5 zijn een latere vervanging (besluit); houten plateau gebouwd")

    m.aanname("paal op x 4,69 tegen de uitbouw niet zichtbaar op p2 (aanname, draagt de hoek van het plateau "
              "en is de trappaal van deel 1); palen 0,12 x 0,12 op betonpoeren 0,26 x 0,26 (bij de uitbouw x 4,59-4,79)", (139,))
    m.aanname("vloerdelen evenwijdig aan de gevel (lijnen op p2), muurplaat tegen de gevel/plint; "
              "planken en balken in 'verandahout', palen en regels wit, handregel donkergroen (kleuren p5)", (139,))
    m.aanname(f"hekwerk 1,00 m hoog (3 witte regels + groene handregel, zoals de veranda) waar het plateau "
              f"ca. {-MV(PAAL_Y):.2f} m boven het maaiveld ligt; niet op p2 getekend", (139, 138))
    m.aanname("steile trap recht tegenover de deur A6 (x 0,40-1,28, volgens p5): voetpalen op de stippen van p2 "
              "(x 0,51 en 1,52), trapbomen ertussen; bovenpalen 0,46 en 1,61 van het plateau", (140,))
    m.aanname("trap in twee delen: banden volgen de looppijlen op p2 (deel 1 hart x 4,37, deel 2 hart y 11,1), "
              "de stippellijn y 10,54 en de blauwe dubbele lijn y 11,64; bordes in de hoek; gelijke optrede en "
              "aantrede over beide delen (besluit), voet daardoor op x ca. 2,95 i.p.v. het einde van de blauwe lijn (3,13); de blauwe lijn is gelezen als hekwerk aan de achterzijde van "
              "deel 2, met het schuine stuk naar de erker", (138,))
    m.aanname("trapvoeten op betonnen stoepplaten (0,05 boven maaiveld)", (138, 140))
