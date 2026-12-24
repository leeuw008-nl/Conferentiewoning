"""Stap 04 - Onderbouw en plint: gemetselde, donker geverfde plint rondom hoofdvolume en uitbouw, de
onderbouw van de erker (randbalk, wit beschot, waterslag en gemetselde plint) en gietijzeren
ventilatieroosters in de plint.

Bronnen
- p1 gevels: plintband tussen P en het maaiveld (voor ca. 0,45-0,47 hoog), geen roosters getekend.
- p2 rechterzijgevel: onder P dichte horizontale lijnen (afstand ca. 0,07 m = lagen metselwerk, het
  gevelbeschot erboven heeft lijnen om de ca. 0,12 m) tot het aflopende maaiveld; onder de erker een
  bovenregel (0 tot ca. -0,11), panelen tot -0,84 (onderregel) en daaronder tot het maaiveld (-1,25)
  alleen de doorlopende hoekstijlen (= de gemetselde plint).
- p5: gele/grijze baksteen direct onder het onderste gevelplank, geen waterslag; onder de erker een
  donkere band, drie witte planken (ca. 0,18-0,19), een uitstekende witte lijst en metselwerk tot het
  maaiveld. Roosters met vier staande sleuven: achtergevel naast het dubbele raam rechtsachter en onder
  het smalle raam bij de keukendeur; in de rechterzijgevel een opening in het voorste deel.
- Besluiten: baksteen, donker geverfd (44); een rooster per gevelvak onder de ramen (45, aanname).

Alles in interne coordinaten (Z omhoog). Grenzen: veranda-onderkant = stap 07, achterportiek = stap 08,
gevelbeschot boven de plint en hoekplanken = stap 11.
"""
import numpy as np
import trimesh
from shapely.geometry import Polygon, box

import kern

STAP = "04"
TITEL = "Onderbouw en plint"

kern.MATERIALEN.setdefault("gietijzer", (0.10, 0.10, 0.10))      # ventilatieroosters
kern.MATERIALEN.setdefault("holte", (0.02, 0.02, 0.02))          # donkere ruimte achter de roosters

# ---- maten ----
Z_TOP = kern.Z_GEVEL_ONDER          # -0,10: onderkant gevel = bovenkant plint
D_PLINT = 0.21                      # steens metselwerk (waalformaat)
FUNDERING = 0.15                    # plint loopt zo ver onder het maaiveld door
Y_ERKER = kern.A["uitbouw"]["y"][1]  # 10,61: begin van de erker

# erker-onderbouw (p2: regel 0..-0,11, panelen tot -0,84; p5: band, 3 planken, lijst, metselwerk)
Z_BAND_ONDER = -0.205
BESCHOT_TOP = -0.195
PLANK_H = 0.20                      # zichtbare plankhoogte
PLANK_OVERLAP = 0.02
N_PLANKEN = 3
Z_LIJST_TOP = -0.785
Z_LIJST_ONDER = -0.84               # = onderregel p2 = bovenkant gemetselde plint onder de erker

# ventilatierooster (gietijzer, 4 staande sleuven; p5)
R_B, R_H = 0.215, 0.135             # een steen lang, twee lagen hoog
R_TOP = -0.155                      # net onder de bovenkant van de plint (p5)
R_DIEPTE = 0.06                     # nis in het metselwerk

# rechterzijgevel, voorste deel (p5, afgemeten met een projectieve ijking op de hoeken en raam R1):
R_RECHTS_Y = 0.54                   # rooster ca. y 0,33-0,75, direct onder de gevel


# ---------------------------------------------------------------------------------------------
def _onder_maaiveld() -> trimesh.Trimesh:
    """Snijlichaam: alles onder (maaiveld - FUNDERING). Het maaiveld hangt alleen van y af (kern.maaiveld_z),
    dus een prisma met een doorsnede in het (y, z)-vlak, geextrudeerd langs x."""
    ys = [-30.0, 0.0, kern.Y_ERKER, 40.0]
    zs = [float(kern.maaiveld_z(0, y)) - FUNDERING for y in ys]
    poly = Polygon([(-30.0, -20.0), (40.0, -20.0)] + [(y, z) for y, z in zip(ys[::-1], zs[::-1])])
    m = trimesh.creation.extrude_polygon(poly, 60.0)            # (y, z, w)
    m.apply_translation((0, 0, -30.0))
    T = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)   # (y,z,w) -> (x=w, y, z)
    m.apply_transform(T)
    return m


def _frame(o, u, n):
    """Matrix van lokaal (s langs de gevel, d naar buiten, z) naar intern."""
    o, u, n = np.asarray(o, float), np.asarray(u, float), np.asarray(n, float)
    return np.array([[u[0], n[0], 0, o[0]], [u[1], n[1], 0, o[1]], [0, 0, 1, 0], [0, 0, 0, 1]], float)


def _lokaal(T, s0, s1, d0, d1, z0, z1) -> trimesh.Trimesh:
    b = kern.blok(s0, s1, d0, d1, z0, z1)
    b.apply_transform(T)
    if not b.is_volume or b.volume < 0:
        b.invert()
    return b


def _sweep(pts, profiel) -> trimesh.Trimesh:
    """Veeg een (convex) profiel [(d, z), ...] langs een open polylijn (2D); d = afstand naar buiten
    (linkernormaal van de looprichting), met verstekhoeken op de knikken en dichte kopse kanten."""
    P = np.asarray(pts, float)
    seg = np.diff(P, axis=0)
    seg /= np.linalg.norm(seg, axis=1)[:, None]
    nrm = np.stack([-seg[:, 1], seg[:, 0]], 1)                    # linkernormaal = buiten
    M = np.zeros_like(P)
    M[0], M[-1] = nrm[0], nrm[-1]
    for i in range(1, len(P) - 1):
        a, b = nrm[i - 1], nrm[i]
        M[i] = (a + b) / (1.0 + a @ b)                            # verstek: afstand d tot beide segmenten
    k = len(profiel)
    V = np.array([[*(P[i] + M[i] * d), z] for i in range(len(P)) for d, z in profiel])
    F = []
    for i in range(len(P) - 1):
        for j in range(k):
            a, b = i * k + j, i * k + (j + 1) % k
            c, d_ = (i + 1) * k + (j + 1) % k, (i + 1) * k + j
            F += [[a, b, c], [a, c, d_]]
    last = (len(P) - 1) * k
    for j in range(1, k - 1):
        F.append([0, j + 1, j])
        F.append([last, last + j, last + j + 1])
    m = trimesh.Trimesh(V, np.array(F), process=True)
    m.fix_normals()
    return m


def _binnen_wandvlakken(mesh) -> trimesh.Trimesh:
    """Knip een erker-onderdeel af op de vlakken van de uitbouwwanden (x 4,80 / 8,57) en op y 10,61, zodat de
    uiteinden in het wandvlak eindigen (schuin afgesneden langs y) en niets naar binnen of opzij uitsteekt."""
    x0, x1 = kern.A["uitbouw"]["x"]
    return trimesh.boolean.intersection([mesh, kern.blok(x0, x1, Y_ERKER, 20.0, -5.0, 1.0)], engine="manifold")


def _rooster(T, s_mid) -> tuple:
    """(nis-snijder, gietijzeren plaat met 4 sleuven, donkere holte) voor een rooster gecentreerd op s_mid."""
    s0, s1 = s_mid - R_B / 2, s_mid + R_B / 2
    z1, z0 = R_TOP, R_TOP - R_H
    nis = _lokaal(T, s0, s1, -R_DIEPTE, 0.05, z0, z1)
    plaat = _lokaal(T, s0, s1, -0.006, 0.004, z0, z1)
    sleuven = []
    bs, hs = 0.026, 0.085                               # sleuf 26 x 85 mm, 4 stuks
    tussen = (R_B - 4 * bs) / 5
    for i in range(4):
        a = s0 + tussen + i * (bs + tussen)
        sleuven.append(_lokaal(T, a, a + bs, -0.02, 0.02, (z0 + z1) / 2 - hs / 2, (z0 + z1) / 2 + hs / 2))
    plaat = kern.verschil(plaat, sleuven)
    holte = _lokaal(T, s0 + 0.002, s1 - 0.002, -R_DIEPTE, -0.035, z0 + 0.002, z1 - 0.002)
    return nis, plaat, holte


# ---------------------------------------------------------------------------------------------
def bouw(m: kern.Model):
    fp = kern.footprint_totaal()
    ring = fp.difference(fp.buffer(-D_PLINT, join_style=2))
    hoofd_ring = ring.intersection(box(-5, -5, 30, Y_ERKER))
    erker_ring = ring.intersection(box(-5, Y_ERKER, 30, 30))
    onder = _onder_maaiveld()

    # ---- ventilatieroosters: plekken ----
    G = kern.gevels()
    sp = {s["id"]: s for s in m.sparingen}

    def midden(i):
        return (sp[i]["van"] + sp[i]["tot"]) / 2

    roosters = [   # (gevel, positie langs de gevel (x of y), naam, onderbouwing)
        ("voor", midden("V1"), "Voor_Links", "onder raam V1 kamer linksvoor"),
        ("voor", midden("V5"), "Voor_Rechts", "onder raam V5 kamer rechtsvoor"),
        ("links", midden("L3"), "Links_Voor", "onder raam L3 kamer linksvoor"),
        ("links", midden("L2"), "Links_WC", "onder raam L2 WC"),
        ("links", midden("L1"), "Links_Achter", "onder raam L1 kamer linksachter"),
        ("rechts", R_RECHTS_Y, "Rechts_Voor", "voor raam R1, dicht bij de voorhoek, direct onder de gevel (p5)"),
        ("achter", midden("A7"), "Achter_Links", "onder raam A7 kamer linksachter (achter het portiek)"),
        ("achter", midden("A5"), "Achter_Keuken", "onder het smalle raam A5 naast de keukendeur (p5)"),
        ("achter", sp["A2"]["tot"] + 0.13, "Achter_Rechts", "net naast het dubbele raam A2, aan de kant van A1 (p5)"),
    ]
    nissen, platen, holtes, posities = [], [], [], []
    for gevel, pos, naam, why in roosters:
        g = G[gevel]
        T = _frame(g["o"], g["u"], g["n"])
        s_mid = pos - (g["o"][0] if g["as_"] == "x" else g["o"][1])
        nis, plaat, holte = _rooster(T, s_mid)
        nissen.append(nis)
        platen.append((naam, plaat, gevel, pos, why))
        holtes.append(holte)
        posities.append(f"{naam} ({gevel} {'x' if g['as_'] == 'x' else 'y'} = {pos:.2f})".replace(".", ","))

    # ---- gemetselde plint hoofdvolume + uitbouw (tot de erker) ----
    plint = kern.extrude(hoofd_ring, -3.0, Z_TOP)
    plint = kern.verschil(plint, [onder] + nissen)
    m.add(plint, "S04_Plint", "plint")

    # ---- onderbouw erker ----
    erker_steen = kern.verschil(kern.extrude(erker_ring, -3.0, Z_LIJST_ONDER), [onder])
    m.add(erker_steen, "S04_Erker_Plint", "plint")

    pts = kern.A["uitbouw"]["erker_buitenkant"]
    band = _sweep(pts, [(-0.10, Z_TOP), (0.016, Z_TOP), (0.016, Z_BAND_ONDER), (-0.10, Z_BAND_ONDER)])
    m.add(_binnen_wandvlakken(band), "S04_Erker_Steenlaag", "plint")
    planken = []
    for k in range(N_PLANKEN):
        top = BESCHOT_TOP - k * PLANK_H
        bot = top - PLANK_H - PLANK_OVERLAP
        if k == N_PLANKEN - 1:
            bot = Z_LIJST_TOP - 0.035
        planken.append(_sweep(pts, [(0.0, top), (0.014, top), (0.026, bot), (0.012, bot)]))
    m.add(_binnen_wandvlakken(trimesh.util.concatenate(planken)), "S04_Erker_Beschot", "gevel")
    lijst = _sweep(pts, [(-0.02, Z_LIJST_TOP), (0.0, Z_LIJST_TOP), (0.05, Z_LIJST_TOP - 0.025),
                         (0.05, Z_LIJST_ONDER), (-0.02, Z_LIJST_ONDER)])
    m.add(_binnen_wandvlakken(lijst), "S04_Erker_Waterslag", "kozijn")

    # ---- roosters ----
    m.add(trimesh.util.concatenate(holtes), "S04_Rooster_Holtes", "holte")
    for naam, plaat, gevel, pos, why in platen:
        m.add(plaat, f"S04_Rooster_{naam}", "gietijzer",
              extras={"type": "ventilatierooster", "gevel": gevel, "positie": round(float(pos), 3),
                      "maat": [R_B, R_H], "z": [round(R_TOP - R_H, 3), R_TOP], "toelichting": why})

    # ---- rapportage ----
    def nl(v):
        return f"{v:.2f}".replace(".", ",")

    def zichtbaar(y):
        return Z_TOP - float(kern.maaiveld_z(0, y))

    m.detail(43, "gebouwd",
             f"plint rondom van -0,10 (onderkant gevel) tot {nl(FUNDERING)} onder het maaiveld; zichtbaar hoog: "
             f"voorgevel {nl(zichtbaar(0))} (tot maaiveld {nl(float(kern.maaiveld_z(0, 0)))}), achterhoeken "
             f"{nl(zichtbaar(kern.BY))}, eind uitbouw {nl(zichtbaar(Y_ERKER))}; onderkant volgt kern.maaiveld_z. "
             "Steens (0,21), buitenkant gelijk met de buitenkant van de gevel. Let op: de zichtbare plint aan de voorkant "
             "(0,45) valt net onder de bandbreedte 0,47-0,55 van dit detail, omdat de gevel volgens de afspraken tot "
             "-0,10 doorloopt (p1: P tot ca. -0,46; p2: P tot -0,55, beide gemeten vanaf P)")
    m.detail(44, "gebouwd", "baksteen, donker geverfd (besluit): materiaal 'plint' (baksteentextuur, metrische UV)")
    m.detail(45, "aanname",
             "9 gietijzeren roosters 0,215 x 0,135 met 4 staande sleuven, in een nis van 0,06, bovenkant -0,155: "
             + "; ".join(posities)
             + ". Geen roosters achter de veranda (onzichtbaar, stap 07), in de uitbouwwanden en onder R2/R3/A1 "
               "(p5 toont daar geen). Rechterzijgevel volgens p5: rooster bij de voorhoek (y 0,43-0,65). "
               "21-12-2026: geen kruipluik (opdrachtgever)")
    m.detail(46, "gebouwd",
             "de horizontale lijnen onder P in p2 (afstand ca. 0,07) gelezen als lagen metselwerk, niet als beschot "
             "(beschot erboven ca. 0,12): plint van baksteen tot het maaiveld, ook langs de uitbouw")
    m.detail(131, "gebouwd",
             "onderbouw erker: doorlopende donkere steenlaag -0,10/-0,205, wit beschot van 3 planken tot -0,82, witte waterslag "
             "-0,785/-0,84 (onderregel p2 op -0,84), daaronder gemetselde plint tot het maaiveld (ca. -1,25)")
    m.detail(132, "deels",
             "beschot en gemetselde plint onder de erker volgen de 5 erkerzijden (verstek op de hoeken); steenlaag, beschot "
             "en waterslag eindigen schuin in het vlak van de uitbouwwanden (x 4,80 / 8,57); de witte "
             "borstwering boven P is gevelbeschot van stap 11")

    m.aanname(f"plint steens (0,21) en {nl(FUNDERING)} onder het maaiveld; buitenkant gelijk met de buitenkant van "
              "de gevel, zodat het gevelbeschot van stap 11 er iets overheen steekt (p5: geen waterslag of afdeklijst "
              "tussen gevel en plint)", (43, 44))
    m.aanname("onderbouw erker: p2 tekent panelen met een onderregel op -0,84; p5 toont drie liggende planken "
              "(ca. 0,18-0,19) op een donkere band. Gebouwd: band 0,105, 3 planken van 0,20 (potdekselwerk) en "
              "een waterslag op -0,84 (p2-maat aangehouden)", (131, 132))
    m.aanname("donkere band onder de erkergevel gelezen als doorlopende steenlaag (p5: zelfde steen en hoogte als de "
              "bovenkant van de plint langs de uitbouw), materiaal 'plint'", (131, 132))
    m.aanname("roosterplekken: waar p5 een rooster toont is dat gevolgd, elders een rooster onder elk raam "
              "(besluit 45); posities rekenen mee met data/sparingen.json", (45,))
