"""
Opmeting van de sparingen (ramen en deuren) in de gevels -> data/sparingen.json.

Eigenaar: stap 09 (ramen) en stap 10 (buitendeuren).

De pixelwaarden zijn de buitenkanten van de kozijnen, gemeten met lijnprofielen in de scans
(bronnen/). Omrekening volgens afspraken.json -> bronregistratie.
  - Hoogtes (onderkant/bovenkant) komen uit de gevels: p1 (voor, achter, links) en p2 (rechts).
  - Posities langs de gevel komen uit de gevel van p1, of - waar de latere situatie (nr. 115) afwijkt
    of waar de foto's dat bevestigen - uit de plattegrond van p2 (stijlen van de kozijnen als donkere
    vlekjes op de gevellijn, gevonden met een lijnprofiel over de wanddikte).

Versie 1 (eerste opzet, 21-12-2026): alles uit p1, rechterzijgevel uit p2.
Versie 2 (stap 09/10, 21-12-2026): pui onder de veranda, achtergevel en het raam van de kamer
linksachter (linkerzijgevel) volgens de plattegrond van p2; zie 'wijziging' per sparing.

Gebruik: .venv/bin/python scripts/meet_sparingen.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


# ---- omrekening (afspraken.json -> bronregistratie) ----
def p1_voor_x(px):
    return (px - 444) / 118.55


def p1_voor_z(py):
    return (2400 - py) / 118.3


def p1_achter_x(px):          # gezien van achteren: links in beeld = grootste x
    return 13.37 - (px - 447) / 118.25


def p1_achter_z(py):
    return (3172 - py) / 118.3


def p1_links_y(px):           # links in beeld = achterkant
    return 7.86 - (px - 2524.5) / 120.2


def p1_links_z(py):
    return (2402 - py) / 118.3


def p2_rechts_y(px):
    return (px - 602.4) / 118.96


def p2_rechts_z(py):
    return (1082 - py) / 118.7


def p2_plan_x(py):            # plattegrond p2 (90 graden gedraaid): x volgt uit py
    return (py - 1497.6) / 118.7


def p2_plan_y(px):
    return (px - 608.5) / 118.7


def p5_tegen_deur(py):         # p5: hoogte in het vlak van de achtergevel, met deur A6 als maat (py 440 = +2,164, 606 = 0)
    return 2.164 * (606 - py) / (606 - 440)


VLOER = 0.0

# Elke regel: id, gevel, type, (van, tot), (onderkant, bovenkant), details, omschrijving, opmerking, bron, wijziging
# van/tot en onder/boven worden hieronder uit pixels berekend; 'wijziging' beschrijft de afwijking van versie 1.
METINGEN = [
    # ------------------------------------------------------------------ voorgevel
    dict(id="V1", gevel="voor", type="raam",
         van=p1_voor_x(577.9), tot=p1_voor_x(819.4), onder=p1_voor_z(2312), boven=p1_voor_z(2131),
         details=[49], omschrijving="raam kamer linksvoor: 2 vleugels, grote ruiten zonder roeden",
         opmerking="p2 plattegrond 1,10-3,08 (verschil < 0,09; p1-gevel aangehouden)",
         bron="p1_voor px 577.9-819.4, py 2131-2312"),
    dict(id="V2", gevel="voor", type="raam",
         van=p2_plan_x(2019.9), tot=p2_plan_x(2192.0), onder=p1_voor_z(2312), boven=p1_voor_z(2131),
         details=[51, 53, 56, 57], omschrijving="pui woonkamer: raam links van de deuren, 2 vleugels zonder roeden",
         opmerking="besluit: indeling volgens de foto's. p4 toont links van de deur 'drie smalle vakken' = de twee "
                   "vleugels van dit raam plus het glas van de linker deurvleugel; de rechter deurvleugel staat open. "
                   "De p2-plattegrond (stijlen op 4,40 / 5,13 / 5,85) past precies op p4.",
         bron="x: p2_plan py 2019.9-2192.0 (stijlen 4,40-5,13-5,85); z: p1_voor py 2131-2312",
         wijziging="oud 4,345-5,906 (p1) -> nieuw 4,40-5,85 (p2 plattegrond, bevestigd met p4)"),
    dict(id="V3", gevel="voor", type="deur",
         van=p2_plan_x(2192.0), tot=p2_plan_x(2391.4), onder=VLOER, boven=p1_voor_z(2131),
         details=[52, 53, 55], omschrijving="pui woonkamer: dubbele glasdeur (voordeur), glas boven, paneel met regels onder",
         opmerking="p3: linker vleugel dicht met klink aan de middenstijl; p4: rechter vleugel staat naar binnen open",
         bron="x: p2_plan py 2192.0-2391.4 (stijlen 5,85 en 7,53); z: p1_voor py 2131-vloer",
         wijziging="oud 5,906-7,528 (p1) -> nieuw 5,85-7,53 (p2 plattegrond, p4)"),
    dict(id="V4", gevel="voor", type="raam",
         van=p2_plan_x(2391.4), tot=p2_plan_x(2560.0), onder=p1_voor_z(2312), boven=p1_voor_z(2131),
         details=[51, 53, 56], omschrijving="pui woonkamer: raam rechts van de deuren, 2 vleugels zonder roeden",
         opmerking="p2 plattegrond stijlen 7,53 / 8,28 / 8,95; p4 bevestigt het rechter eind bij ca. 8,95",
         bron="x: p2_plan py 2391.4-2560.0; z: p1_voor py 2131-2312",
         wijziging="oud 7,528-9,117 (p1) -> nieuw 7,53-8,95 (p2 plattegrond, p4)"),
    dict(id="V5", gevel="voor", type="raam",
         van=p1_voor_x(1666.1), tot=p1_voor_x(1905.8), onder=p1_voor_z(2312), boven=p1_voor_z(2131),
         details=[50], omschrijving="raam kamer rechtsvoor: 2 vleugels, grote ruiten zonder roeden",
         opmerking="p2 plattegrond 10,26-12,25 (verschil < 0,09; p1-gevel aangehouden)",
         bron="p1_voor px 1666.1-1905.8, py 2131-2312"),
    # ------------------------------------------------------------------ achtergevel rechts van de uitbouw
    dict(id="A1", gevel="achter", type="raam",
         van=p2_plan_x(2815.2), tot=p2_plan_x(2926.7), onder=p1_achter_z(2994), boven=p1_achter_z(2916),
         details=[60, 65], omschrijving="laag liggend raam, 2 ruiten naast elkaar (rechtsachter)",
         opmerking="p1 tekent een raam van 2,18 breed over beide kleine ruimtes; p2 (nr. 115) tekent 11,10-12,04 en op p5 "
                   "is het liggende raam duidelijk smaller dan het dubbele raam ernaast. Bovenkant gelijk aan de andere "
                   "ramen in de achtergevel (p5).",
         bron="x: p2_plan py 2815.2-2926.7 (stijlen 11,13 / 12,02); z: p1_achter py 2916-2994",
         wijziging="oud 10,978-13,156 / z 1,505-2,198 (p1) -> nieuw 11,10-12,04 / z 1,505-2,164 (p2, p5)"),
    dict(id="A2", gevel="achter", type="raam",
         van=p2_plan_x(2554.1), tot=p2_plan_x(2729.6), onder=p1_achter_z(3096), boven=p1_achter_z(2916),
         details=[61, 65], omschrijving="dubbel raam kamer rechtsachter, 2 vleugels x 3 ruiten",
         opmerking="p5: hoog dubbel raam met oranje gordijn links en vitrage rechts",
         bron="x: p2_plan py 2554.1-2729.6 (stijlen 8,90 / 10,37); z: p1_achter py 2916-3096",
         wijziging="oud 8,766-10,406 (p1) -> nieuw 8,90-10,38 (p2 plattegrond)"),
    # ------------------------------------------------------------------ achtergevel links van de uitbouw (portiek)
    dict(id="A4", gevel="achter", type="deur",
         van=p2_plan_x(1966.5), tot=p2_plan_x(2063.8), onder=VLOER, boven=p1_achter_z(2916),
         details=[63, 66], omschrijving="keukendeur, 3 ruiten boven, paneel onder; groen (p5)",
         opmerking="p2: deur 4,00-4,82 direct tegen de linker uitbouwwand (p2 tekent die wand ca. 0,05 te ver naar rechts); "
                   "0,03 vrij gehouden voor de gevelbekleding van de uitbouwwand. Ligt tegenover deel 1 van de trap "
                   "(stap 08, x 3,85-4,70).",
         bron="x: p2_plan py 1966.5-2063.8 (stijlen 3,98-4,02 / 4,80); z: p1_achter py 2916-vloer",
         wijziging="oud 3,696-4,641 (p1) -> nieuw 3,95-4,77 (p2 plattegrond, besluit: tegenover trap deel 1)"),
    dict(id="A5", gevel="achter", type="raam",
         van=p2_plan_x(1882.2), tot=p2_plan_x(1966.5), onder=p1_achter_z(3095), boven=p1_achter_z(2916),
         details=[63], omschrijving="smal raam naast de keukendeur, 1 vleugel x 3 ruiten",
         opmerking="p2 stijlen 3,26-3,31 / 3,98-4,02",
         bron="x: p2_plan py 1882.2-1966.5; z: p1_achter py 2916-3095",
         wijziging="oud 2,78-3,696 (p1) -> nieuw 3,24-3,95 (p2 plattegrond)"),
    dict(id="A6", gevel="achter", type="deur",
         van=p2_plan_x(1549.8), tot=p2_plan_x(1650.7), onder=VLOER, boven=p1_achter_z(2916),
         details=[64, 66], omschrijving="deur kamer linksachter naar het achterportiek (groen, p5)",
         opmerking="besluit 21-12-2026: volgorde volgens p5 (deur bij de hoek, raam ernaast); p1 tekent ze omgekeerd. "
                   "Dit is de groene deur die rechts op p5 te zien is.",
         bron="x: p2_plan py 1549.8-1650.7 (stijlen 0,42-0,46 / 1,26-1,32); z: p1_achter py 2916-vloer",
         wijziging="oud 0,402-1,285 -> nieuw 0,44-1,29 (p2 plattegrond)"),
    dict(id="A7", gevel="achter", type="raam",
         van=p2_plan_x(1650.7), tot=p2_plan_x(1735.0), onder=p5_tegen_deur(546), boven=p1_achter_z(2916),
         details=[64], omschrijving="smal raam naast de deur van de kamer linksachter, 1 vleugel x 3 ruiten (vitrage, p5)",
         opmerking="besluit 21-12-2026: volgorde volgens p5. Onderkant volgens p5: hoger dan p1 (0,651); A5 is op geen "
                   "foto te zien en houdt de p1-hoogte",
         bron="x: p2_plan py 1650.7-1735.0 (stijlen 1,29 / 1,97-2,03); onderkant: p5 py 546 met deur A6 als maat "
              "(py 440-606 = +2,164 - 0); bovenkant: p1_achter py 2916",
         wijziging="oud x 1,285-2,164, onderkant 0,651 (p1) -> nieuw x 1,29-2,00 (p2 plattegrond), onderkant 0,78 (p5)"),
    # ------------------------------------------------------------------ linkerzijgevel
    dict(id="L1", gevel="links", type="raam",
         van=p2_plan_y(1408.4), tot=p2_plan_y(1485.6), onder=p1_links_z(2305), boven=p1_links_z(2137),
         details=[70], omschrijving="raam kamer linksachter, 1 vleugel x 3 ruiten",
         opmerking="AANNAME/VRAAG: p1 (Hut 46) tekent hier een dubbel raam op y 5,37-6,80; de p2-plattegrond (nr. 115) "
                   "tekent in deze kamer alleen een smal raam bij de achterhoek (y 6,74-7,39), naast het bed. Wij volgen "
                   "p2 (latere situatie); hoogtes als L3 (zelfde gevel in p1).",
         bron="y: p2_plan px 1408.4-1485.6 (stijlen 6,71-6,77 / 7,33-7,44); z: p1_links py 2137-2305 (als L3)",
         wijziging="oud y 5,365-6,804, z 0,888-2,274 (p1) -> nieuw y 6,74-7,39, z 0,82-2,24 (p2 plattegrond)"),
    dict(id="L2", gevel="links", type="raam",
         van=p2_plan_y(1042.9), tot=p1_links_y(2920.9), onder=p1_links_z(2216.5), boven=p1_links_z(2137),
         details=[71], omschrijving="klein hoog raam WC links, 1 ruit",
         opmerking="begin volgens p2 (3,66): met p1 (3,57) lag het raam tegen de WC-wand (stap 13, eindigt op 3,57)",
         bron="y van: p2_plan px 1042.9 (stijl 3,66); y tot: p1_links px 2920.9; z: p1_links py 2137-2216.5",
         wijziging="oud 3,572-4,562 (p1) -> nieuw 3,66-4,562 (begin volgens p2 plattegrond)"),
    dict(id="L3", gevel="links", type="raam",
         van=p1_links_y(3306.1), tot=p1_links_y(3131.8), onder=p1_links_z(2305), boven=p1_links_z(2137),
         details=[72], omschrijving="dubbel raam kamer linksvoor, 2 vleugels x 3 ruiten",
         opmerking="p2 plattegrond 1,40-2,81 met middenstijl 2,13: past", bron="p1_links px 3131.8-3306.1, py 2137-2305"),
    # ------------------------------------------------------------------ rechterzijgevel (p2, besluit)
    dict(id="R1", gevel="rechts", type="raam",
         van=p2_rechts_y(749.2), tot=p2_rechts_y(1013.5), onder=p2_rechts_z(992.4), boven=p2_rechts_z(828.5),
         details=[73, 67], omschrijving="raam kamer rechtsvoor, 3 vleugels x 3 ruiten",
         opmerking="p2 gevel; p2 plattegrond 1,29-3,43 met stijlen 1,98 / 2,72: past", bron="p2_rechts px 749.2-1013.5, py 828.5-992.4"),
    dict(id="R2", gevel="rechts", type="raam",
         van=p2_plan_y(1166.4), tot=p2_plan_y(1261.4), onder=p2_rechts_z(905), boven=p2_rechts_z(829),
         details=[73, 69], omschrijving="klein raam, 2 ruiten naast elkaar (op p5 het openstaande klepraam; hier dicht)",
         opmerking="p2 gevel meet 4,625-5,464; de p2-plattegrond tekent de stijlen op 4,67-4,71 en 5,44-5,48 en de "
                   "binnenwand WC/kamer rechtsvoor loopt tot y 4,68 (stap 13): raam vanaf 4,70 (vrij van die wand)",
         bron="y: p2_plan px 1166.4-1261.4 (stijlen 4,67-4,71 / 5,44-5,48); z: p2_rechts py 829-905",
         wijziging="oud 4,625-5,464 (p2 gevel) -> nieuw 4,70-5,50 (p2 plattegrond; binnenwand stap 13 tot 4,68)"),
    dict(id="R3", gevel="rechts", type="raam",
         van=p2_rechts_y(1326.0), tot=p2_rechts_y(1427.0), onder=p2_rechts_z(905), boven=p2_rechts_z(829),
         details=[73, 69], omschrijving="klein raam, 2 ruiten naast elkaar",
         opmerking="p2 gevel", bron="p2_rechts px 1326.0-1427.0, py 829-905"),
]

# hoogte-correcties die niet uit een eigen pixelmeting komen
GELIJK_TREKKEN = {"A1": {"boven": "A2"}}       # bovenkant liggend raam = bovenkant dubbel raam (p5)


def main():
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import kern
    rij = {d["id"]: d for d in METINGEN}
    for sid, kv in GELIJK_TREKKEN.items():
        for k, ander in kv.items():
            rij[sid][k] = rij[ander][k]
    uit = []
    for d in METINGEN:
        s = {"id": d["id"], "gevel": d["gevel"], "type": d["type"], "van": round(d["van"], 3), "tot": round(d["tot"], 3),
             "onderkant": round(d["onder"], 3), "bovenkant": round(d["boven"], 3), "details": d["details"],
             "omschrijving": d["omschrijving"], "opmerking": d["opmerking"], "bron": d["bron"]}
        if d.get("wijziging"):
            s["wijziging"] = d["wijziging"]
        uit.append(s)
    # erker: een raam in elke zijde (p2 gevel, p5); kalf op 2,11, bovenlicht tot 2,66; hoekstijlen 0,12 (stap 09)
    er = kern.A["uitbouw"]["erker_ramen"]
    for naam, g in kern.gevels().items():
        if not naam.startswith("erker_"):
            continue
        uit.append({"id": f"E{naam[-1]}", "gevel": naam, "type": "raam", "van": 0.06, "tot": round(g["lengte"] - 0.06, 3),
                    "onderkant": er["borstwering_tot"], "bovenkant": er["bovenlicht_tot"], "kalf": er["kalf"],
                    "details": [130, 132], "omschrijving": "erkerraam: groot vast glas met bovenlicht boven het kalf",
                    "opmerking": "hoekstijlen 0,12 breed op de knikken (aanname, p5); 1 ruit + 1 bovenlicht per zijde (p5)",
                    "bron": "p2 gevel (afgemeten), p5"})
    (ROOT / "data" / "sparingen.json").write_text(json.dumps(
        {"_toelichting": "Sparingen in de gevels (buitenkant kozijn). Conventie: zie afspraken.json -> sparingen. "
                         "Versie 2 (stap 09/10, 21-12-2026), gemaakt met scripts/meet_sparingen.py; eigenaar: stap 09/10. "
                         "'wijziging' = afwijking van de eerste opzet, met bron.",
         "sparingen": uit}, indent=1, ensure_ascii=False))
    for s in uit:
        print(f"{s['id']:3s} {s['gevel']:8s} {s['type']:5s} {s['van']:6.3f}-{s['tot']:6.3f}  "
              f"z {s['onderkant']:5.3f}-{s['bovenkant']:5.3f}  b={s['tot']-s['van']:.2f}  {s['omschrijving'][:50]}")


if __name__ == "__main__":
    main()
