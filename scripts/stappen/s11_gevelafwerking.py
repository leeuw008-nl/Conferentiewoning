"""Stap 11 - Gevelafwerking: liggend potdekselwerk op alle gevels van hoofdvolume, uitbouw en erker, en witte
hoekplanken op de buitenhoeken van het hoofdvolume.

Bronnen
- p5 (hoofdbron voor kleur en plankbreedte): creme geschilderd potdekselwerk met duidelijke schaduwlijnen. Op de
  achtergevel naast A1 liggen de planklijnen om de ca. 17 px bij een wandhoogte (plint tot overstek, 2,70 m) van
  ca. 253 px: zichtbare plankhoogte ca. 0,18 m; de rechterzijgevel geeft ca. 0,175. De planken lopen onder de
  erkerramen door om de knikken heen (geen hoekplanken op de erkerknikken; daar staan de hoekstijlen van stap 09);
  boven de erkerramen een smalle strook beschot tot de goot.
- p2 rechterzijgevel: horizontale beschotlijnen om de ca. 0,16-0,19 m.
- p3/p4: liggende planken op de voorgevel, ook onder de veranda.
- p1 (1933) tekent geen bekleding en geen hoekplanken (sheet detail 40: 'niet op p1 getekend').
- Besluiten: kleur wit/creme zoals p5 (41), hoekplanken wit (42).

Opbouw (afspraken -> gevelopbouw): wand 0,10 met het buitenvlak op de footprint; de bekleding ligt OP het wandvlak
(d = 0 tot hooguit 0,025 naar buiten) en overlapt de plint (stap 04, bovenkant -0,10) met 0,03. Elke plank is
schuin: onderkant 0,025 uit de wand, bovenkant 0,010, zodat de volgende plank er met een schaduwlijn van 0,015
overheen valt. De gangen (planklagen) zijn op alle gevels gelijk (vanaf -0,13), zodat ze om de hoeken doorlopen.
Kozijnen (stap 09/10) liggen 0,035 buiten de wand: de planken sluiten tegen de zijkanten van de kozijnen en stoppen
onder de waterdorpels (onderkant kozijn - 0,04). Bovenkant: tegen het overstekbeschot (+2,60 / +3,15, stap 05) en
het verandaplafond (+2,60, stap 07), 5 mm erin zodat er geen kier is.

Lokaal stelsel: een polylijn langs de footprint met de buitenkant LINKS van de looprichting; d = afstand naar
buiten, z = hoogte. Elke gevelzijde is een gesloten prisma (verstek op de hoeken) zodat de booleans werken.
"""
from __future__ import annotations

import numpy as np
import trimesh
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import kern

STAP = "11"
TITEL = "Gevelafwerking"

# ---------------------------------------------------------------------------------------------
# Maten (m)
# ---------------------------------------------------------------------------------------------
Z_ONDER = kern.Z_GEVEL_ONDER - 0.03         # -0,13: 0,03 over de plint (afspraken gevelopbouw)
Z_TOP_HOOFD = kern.PEIL["goot_hoofdgebouw"] + 0.005    # 2,605: 5 mm in het overstekbeschot / verandaplafond
Z_TOP_UIT = kern.PEIL["goot_uitbouw"] + 0.005          # 3,155
N_GANGEN_HOOFD = 14                         # p5: 14 planken tussen plint en overstek (besluit hoofdthread)
H_PLANK = (kern.PEIL["goot_hoofdgebouw"] - Z_ONDER) / N_GANGEN_HOOFD   # 0,195 zichtbare plankhoogte
D_ONDER = 0.025                             # onderkant plank: max. buiten het wandvlak (afspraak)
D_BOVEN = 0.010                             # bovenkant plank (onder de volgende plank)
AFSCHUINING = 0.005                         # kleine schuine kant aan de onderkant van elke plank
MIN_GANG = 0.05                             # een restgang dunner dan dit gaat op in de gang eronder

HP_B = 0.10                                 # hoekplank breedte
HP_T = 0.025                                # hoekplank dikte
HP_D0 = D_ONDER - 0.003                     # hoekplank ligt op de bekleding (3 mm erin: geen kier)

DORPEL_H = 0.040                            # waterdorpel stap 09 (s09_ramen.DORPEL_H)
DORPEL_OOR = 0.035                          # waterdorpel steekt zo ver buiten het kozijn (s09_ramen.DORPEL_OOR)

ER = kern.A["uitbouw"]["erker_ramen"]
Z_ERKER_DORPEL = ER["borstwering_tot"] - DORPEL_H      # 0,81: onderkant doorlopende erkerdorpel
Z_ERKER_KOZIJN_TOP = ER["bovenlicht_tot"]              # 2,66

# hoofddak (voor de wangstukken boven het hoofddak; zelfde formules als stap 05)
D = kern.A["dak_hoofdgebouw"]
OV = D["overstek"]
Z_DAKRAND = D["dakvlak_bovenkant_dakrand"]
NOK = D["nok"]["z"]
Y_NOK = D["nok"]["y"]
TAN = (NOK - Z_DAKRAND) / (kern.BY / 2 + OV)
Y_WANGSTUK = Y_NOK + (NOK - 0.05 - kern.PEIL["goot_uitbouw"]) / TAN   # begin wangstuk (s05: y_w, ca. 6,21)
LOODSLAB = 0.03                             # onderkant bekleding op het wangstuk boven het hoofddakvlak

X_U0, X_U1 = kern.A["uitbouw"]["x"]

# gevelkleur: afspraken.kleuren_srgb.gevel (0,94/0,93/0,89; besluit hoofdthread na controle stap 11)


# ---------------------------------------------------------------------------------------------
# Profiel en sweep
# ---------------------------------------------------------------------------------------------
def gangen(z0: float, z1: float) -> list:
    """Grenzen van de planklagen van z0 tot z1, met vaste steek H_PLANK vanaf Z_ONDER."""
    zs = [z0]
    k = 1
    while Z_ONDER + k * H_PLANK < z1 - 1e-9:
        zk = Z_ONDER + k * H_PLANK
        if zk > z0 + 1e-9:
            zs.append(zk)
        k += 1
    if z1 - zs[-1] < MIN_GANG and len(zs) > 1:
        zs.pop()
    zs.append(z1)
    return zs


def profiel(z0: float, z1: float) -> list:
    """Doorsnede (d, z) van de bekleding: zaagtand van schuine planken, achterkant op het wandvlak (d = 0)."""
    zs = gangen(z0, z1)
    pts = [(0.0, z0)]
    for a, b in zip(zs[:-1], zs[1:]):
        pts.append((D_ONDER - AFSCHUINING, a))         # afgeschuinde onderkant (leesbare schaduwlijn)
        pts.append((D_ONDER, a + AFSCHUINING))
        frac = (b - a) / H_PLANK                   # een ingekorte bovenste gang eindigt dikker
        pts.append((D_ONDER + (D_BOVEN - D_ONDER) * min(frac, 1.0), b))
    pts.append((0.0, z1))
    return pts


def mitres(P: np.ndarray) -> np.ndarray:
    seg = np.diff(P, axis=0)
    seg /= np.linalg.norm(seg, axis=1)[:, None]
    nrm = np.stack([-seg[:, 1], seg[:, 0]], 1)     # linkernormaal = buiten
    M = np.zeros_like(P)
    M[0], M[-1] = nrm[0], nrm[-1]
    for i in range(1, len(P) - 1):
        a, b = nrm[i - 1], nrm[i]
        M[i] = (a + b) / (1.0 + a @ b)
    return M


def sweep_zijden(pts, prof) -> list:
    """Per segment van de polylijn een gesloten prisma met profiel prof [(d, z)], verstek op de knikken.
    Geeft [(mesh, a, b, u, n), ...]."""
    P = np.asarray(pts, float)
    M = mitres(P)
    basis = trimesh.creation.extrude_polygon(Polygon(prof).buffer(0), 1.0)   # (d, z, t), waterdicht
    v = basis.vertices
    uit = []
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        u = (b - a) / np.linalg.norm(b - a)
        n = np.array([-u[1], u[0]])
        t = v[:, 2]
        xy = np.where(t[:, None] < 0.5, a + M[i] * v[:, :1], b + M[i + 1] * v[:, :1])
        mm = trimesh.Trimesh(np.column_stack([xy, v[:, 1]]), basis.faces.copy(), process=False)
        if mm.volume < 0:
            mm.invert()
        uit.append((mm, a, b, u, n))
    return uit


def lokaal_blok(o, u, n, s0, s1, d0, d1, z0, z1) -> trimesh.Trimesh:
    """Doos in het lokale stelsel (s langs u vanaf o, d langs n)."""
    o, u, n = np.asarray(o, float), np.asarray(u, float), np.asarray(n, float)
    c = [o + u * s + n * d for s, d in ((s0, d0), (s1, d0), (s1, d1), (s0, d1))]
    return kern.extrude(Polygon(c).buffer(0), z0, z1)


# ---------------------------------------------------------------------------------------------
# Snijders
# ---------------------------------------------------------------------------------------------
def sparing_snijders(m: kern.Model, gevel: str) -> list:
    """Sparing (kozijn) plus, bij ramen, de waterdorpel eronder (met de oren zoals stap 09)."""
    uit = []
    lijst = [s for s in m.sparingen if s["gevel"] == gevel]
    for s in lijst:
        p, u, n, b, h = kern.sparing_frame(s)
        o = np.array(p[:2])
        z0, z1 = s["onderkant"], s["bovenkant"]
        uit.append(lokaal_blok(o, u, n, 0.0, b, -0.05, 0.12, z0, z1))
        if s["type"] == "raam":
            buren = [q for q in lijst if q is not s]
            oor0 = 0.0 if any(abs(q["tot"] - s["van"]) < 0.01 for q in buren) else DORPEL_OOR
            oor1 = 0.0 if any(abs(q["van"] - s["tot"]) < 0.01 for q in buren) else DORPEL_OOR
            uit.append(lokaal_blok(o, u, n, -oor0, b + oor1, -0.05, 0.12, z0 - DORPEL_H, z0))   # oren alleen tot z0
    return uit


def onder_hoofddak(x0: float, x1: float) -> trimesh.Trimesh:
    """Wig onder het achterdakvlak van het hoofddak (+ loodslab-strook), voor y < BY: daar is de uitbouwwand
    alleen boven het hoofddak zichtbaar (wangstuk)."""
    pts = []
    for x in (x0, x1):
        for y in (Y_WANGSTUK - 0.5, kern.BY):
            zt = Z_DAKRAND + TAN * (kern.BY + OV - y) + LOODSLAB
            pts += [(x, y, -1.0), (x, y, zt)]
    return trimesh.convex.convex_hull(np.array(pts))


# ---------------------------------------------------------------------------------------------
def bouw(m: kern.Model):
    BX, BY = kern.BX, kern.BY

    # ---- hoofdvolume: polylijn met de klok mee (buiten links), achtergevel onderbroken door de uitbouw ----
    hoofd_pts = [(X_U1, BY), (BX, BY), (BX, 0.0), (0.0, 0.0), (0.0, BY), (X_U0, BY)]
    hoofd_gevels = ["achter", "rechts", "voor", "links", "achter"]
    zijden = sweep_zijden(hoofd_pts, profiel(Z_ONDER, Z_TOP_HOOFD))
    per_naam = {}
    for (mesh, a, b, u, n), gevel in zip(zijden, hoofd_gevels):
        mesh = kern.verschil(mesh, sparing_snijders(m, gevel))
        per_naam.setdefault(gevel.capitalize(), []).append(mesh)
    for naam, delen in per_naam.items():
        m.add(trimesh.util.concatenate(delen), f"S11_Bekleding_{naam}", "gevel")

    # ---- uitbouw + erker: van het wangstuk links, om de erker, naar het wangstuk rechts ----
    erker = [tuple(p) for p in kern.A["uitbouw"]["erker_buitenkant"]]
    uit_pts = [(X_U0, Y_WANGSTUK)] + erker + [(X_U1, Y_WANGSTUK)]
    zijden = sweep_zijden(uit_pts, profiel(Z_ONDER, Z_TOP_UIT))
    wig_l = onder_hoofddak(X_U0 - 0.2, X_U0 + 0.05)
    wig_r = onder_hoofddak(X_U1 - 0.05, X_U1 + 0.2)
    erkerdelen = []
    for i, (mesh, a, b, u, n) in enumerate(zijden):
        L = float(np.linalg.norm(b - a))
        if i == 0:      # de doorlopende erkerdorpel (stap 09) loopt met zijn verstek een paar mm om de knik
            hoek = lokaal_blok(a, u, n, L - 0.01, L + 0.2, -0.05, 0.12, Z_ERKER_DORPEL, ER["borstwering_tot"])
            m.add(kern.verschil(mesh, [wig_l, hoek]), "S11_Bekleding_Uitbouw_Links", "gevel")
        elif i == len(zijden) - 1:
            hoek = lokaal_blok(a, u, n, -0.2, 0.01, -0.05, 0.12, Z_ERKER_DORPEL, ER["borstwering_tot"])
            m.add(kern.verschil(mesh, [wig_r, hoek]), "S11_Bekleding_Uitbouw_Rechts", "gevel")
        else:
            # erkerzijde: tussen de doorlopende waterdorpel (0,81) en de bovenkant van de kozijnen (2,66) zit
            # alleen kozijn/hoekstijl (stap 09)
            band = lokaal_blok(a, u, n, -0.5, L + 0.5, -0.05, 0.12, Z_ERKER_DORPEL, Z_ERKER_KOZIJN_TOP)
            erkerdelen.append(kern.verschil(mesh, [band]))
    m.add(trimesh.util.concatenate(erkerdelen), "S11_Bekleding_Erker", "gevel")

    # ---- hoekplanken op de vier buitenhoeken van het hoofdvolume ----
    def rect(xa, xb, ya, yb):
        return box(min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb))

    planken = []
    for cx, cy in [(0.0, 0.0), (BX, 0.0), (BX, BY), (0.0, BY)]:
        sx = -1.0 if cx == 0.0 else 1.0                  # buitennormaal zijgevel (x)
        sy = -1.0 if cy == 0.0 else 1.0                  # buitennormaal voor/achtergevel (y)
        buiten = HP_D0 + HP_T
        a = rect(cx - sx * HP_B, cx + sx * buiten, cy + sy * HP_D0, cy + sy * buiten)   # op voor/achtergevel
        b = rect(cx + sx * HP_D0, cx + sx * buiten, cy - sy * HP_B, cy + sy * buiten)   # op zijgevel
        planken.append(kern.extrude(unary_union([a, b]), Z_ONDER, Z_TOP_HOOFD))
    m.add(trimesh.util.concatenate(planken), "S11_Hoekplanken", "hoekplank")

    # ---- rapportage ----
    def f(v):
        return f"{v:.3f}".rstrip("0").rstrip(".").replace(".", ",")

    m.detail(40, "gebouwd",
             f"liggend potdekselwerk op alle gevels (hoofdvolume, uitbouw, erker en de wangstukken boven het hoofddak): "
             f"zichtbare plankhoogte {f(H_PLANK)} (p5: 14 gangen tussen plint en overstek), elke plank schuin "
             f"van {f(D_ONDER)} (onderkant) naar {f(D_BOVEN)} (bovenkant) buiten het wandvlak, schaduwlijn "
             f"{f(D_ONDER - D_BOVEN)} met een afschuining van {f(AFSCHUINING)} aan de onderkant; van {f(Z_ONDER)} (0,03 over de plint) tot het overstekbeschot/verandaplafond "
             f"(+2,60) resp. de uitbouwgoot (+3,15; 16 gangen plus een smallere bovenste gang van 0,165); gangen lopen op alle gevels door; uitgesneden rond kozijnen en "
             "onder de waterdorpels; loopt onder het verandadak gewoon door")
    m.detail(41, "gebouwd", "materiaal 'gevel' (afspraken 0,94/0,93/0,89, iets witter gezet na controle; kozijn 0,96/0,96/0,94): p5 toont bekleding en kozijnen in vrijwel dezelfde toon")
    m.detail(42, "gebouwd",
             f"witte hoekplanken {f(HP_B)} x {f(HP_T)} op de vier buitenhoeken van het hoofdvolume, op de bekleding, "
             f"van {f(Z_ONDER)} tot het overstekbeschot; niet op de erkerknikken en de knik uitbouw/erker: p5 toont daar "
             "doorlopende planken (onder) en de hoekstijlen van stap 09 (ramen). Let op: op p5 zijn ook op de hoeken van het "
             "hoofdvolume geen hoekplanken te zien (de planklijnen lopen door tot in de hoek); gebouwd volgens besluit 42, "
             "open vraag")
    m.detail(54, "andere stap", "kozijnen en raamhout: stap 09/10 (afspraken gevelopbouw); de bekleding sluit erop aan")
    m.detail(75, "andere stap", "witte kozijnen en ramen: stap 09/10")
    m.detail(76, "andere stap", "waterdorpels: stap 09; de bekleding stopt onder de waterdorpels (onderkant kozijn - 0,04)")
    m.detail(132, "deels",
             "witte borstwering van de erker gebouwd als potdekselwerk dat om de vijf erkerzijden doorloopt (verstek op de "
             "knikken) tot onder de doorlopende waterdorpel (0,81), plus de strook boven de erkerramen (2,66-3,15); "
             "het beschot en de gemetselde plint onder de vloer zijn stap 04")

    m.aanname(f"plankhoogte {f(H_PLANK)}: p5 achtergevel 14 planken van plint tot overstek, 17,0 px per plank op 239 px "
              "(besluit hoofdthread na onafhankelijke controle; eerdere 0,18 telde de schaduwband van het overstek mee). "
              "Vaste steek vanaf -0,13: 14 gangen tot +2,60; uitbouw 16 gangen plus een bovenste gang van 0,165 tot "
              "+3,155; onder de erkerdorpel (0,81) blijft een gang van 0,16", (40,))
    m.aanname("plankprofiel: schuin, 0,025 onder / 0,010 boven buiten het wandvlak (binnen de afspraak +0,025), "
              "geen aparte deklijst of waterlijst: p5 toont geen lijst tussen bekleding en plint of overstek", (40,))
    m.aanname("hoekplanken op de bekleding (0,022-0,047 buiten het wandvlak), elk 0,05 voorbij de hoek zodat de twee "
              "planken elkaar overlappen; alleen op de vier hoeken van het hoofdvolume (p5)", (42,))
    m.aanname("binnenhoeken uitbouw/achtergevel zonder hoeklat: daar staat de regenpijp (p5)", (42,))
    m.aanname("wangstukken (uitbouwwand boven het hoofddak, stap 05) ook bekleed; de onderkant blijft 0,03 boven het "
              "hoofddakvlak, zodat de zinken loodslabbe van stap 05 achter de bekleding zit", (40,))
