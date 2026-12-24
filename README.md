# 3D-model Conferentiewoning Sterkamp (Ommen)

Reconstructie van de Conferentiewoning nr. 115 op Sterkamp in de latere situatie, met uitbouw en erker. Het eindproduct is een GLB, net als bij het project Ommerschans: deuren en kamers als losse onderdelen, een bekijk- en een wandelviewer, en een meshopt-variant.

## Aanpak

Bij Ommerschans werd de hele tekening in één keer omgezet, en daarbij gingen details verloren. Daarom werken we hier anders:

1. **Detaillijst.** Elk detail uit de tekeningen en foto's staat genummerd in de spreadsheet [Detaillijst Conferentiewoning Sterkamp](https://claude.ai/artifact/SgZ9Ue1joerQHTtV6RkarS), met bron, zekerheid en besluit.
2. **Bouwvolgorde.** De details zijn verdeeld over 16 bouwstappen (00–15), zie het tabblad *Bouwvolgorde*.
3. **Basis en afspraken.** Er is een gedeeld afsprakenbestand ([afspraken/](afspraken/)) en een basismodel voor stap 01–03.
4. **Eén bouwstap tegelijk.** Elke stap krijgt een eigen subagent met precies de informatie die hij nodig heeft. Een tweede agent controleert per detailnummer of het gebouwd is.

## Mappen

| Map | Inhoud |
|---|---|
| `bronnen/` | Scans uit de PDF: p1 Plan Hut 46, p2 nr. 115 en de foto's p3–p5. In `uitsneden/` staan uitsneden met labels. |
| `afspraken/` | `afspraken.json` met de gedeelde maten en `AFSPRAKEN.md` met de werkwijze. **Lees deze eerst.** |
| `data/` | `sparingen.json` (ramen en deuren in de gevels) en `texturen/`, die gegenereerd wordt. |
| `scripts/` | `kern.py` (gedeelde code), `bouw.py` (bouwt het GLB), `controle.py` (overlays), `meet_sparingen.py`, `textures.py`, `preview_server.py`. |
| `scripts/stappen/` | Eén module per bouwstap (`sNN_*.py`). |
| `rapporten/` | Rapport per stap: de status per detailnummer, de aannames en het aantal driehoeken. |
| `preview/` | `viewer.html` (model-viewer, draaien) en `wandelen.html` (three.js, rondlopen met botsing, deuren die opengaan, ruimtenaam in beeld). |
| `output/` | Gegenereerde bestanden, niet in Git: `sterkamp_ruw.glb`, `oplevering/` (eindproduct), `controle/`, `render/`, en per stap `sNN/` met de review in `sNN/review/`. |

## Gebruik

De eerste keer:

```bash
cp -a "../../../Downloads/3D-model Hoofdgebouw Ommerschans/.venv" .venv
.venv/bin/python scripts/textures.py
```

`.venv` is een kopie van de Ommerschans-omgeving (trimesh, shapely, manifold3d, scipy, PIL).

Daarna, bij elke wijziging:

```bash
.venv/bin/python scripts/bouw.py          # -> output/sterkamp_ruw.glb + rapporten/
.venv/bin/python scripts/controle.py      # -> output/controle/*.jpg
.venv/bin/python scripts/render.py        # -> output/render/*.png (software-render, vaste standpunten)
scripts/optimaliseer.sh                   # -> output/oplevering/ (standaard, meshopt, draco + ruimtes.json)
python3 scripts/preview_server.py 8765    # -> http://localhost:8765/preview/viewer.html
                                          #    http://localhost:8765/preview/wandelen.html
```

`optimaliseer.sh` heeft gltf-transform nodig: `(cd tools && npm install)`.

## Eindproduct

In `output/oplevering/`:

| Bestand | Inhoud |
|---|---|
| `conferentiewoning_sterkamp_nr115.glb` | Standaard glTF zonder extensies (ca. 8,6 MB) |
| `…_meshopt.glb` | Met EXT_meshopt_compression (ca. 3,4 MB) |
| `…_draco.glb` | Met Draco-compressie (ca. 1,7 MB), standaard in de loopviewer |
| `ruimtes.json` | 12 ruimtes (naam, functie, oppervlak, vloerpolygoon, oogpunt, deuren, buren) en 16 deuren |

- **Omvang:** ca. 102.000 driehoeken in 331 onderdelen, binnen het budget van 400.000.
- **Assen:** glTF met +Y omhoog, in meters. De oorsprong ligt midden in het hoofdvolume op vloerpeil. De voorgevel wijst naar +Z; dat is *tijdelijk* het zuiden.
- **Opbouw van de nodes:**
  - Groepen: Terrein, Gebouw en Interieur.
  - Elk deurblad is een eigen node met het draaipunt in het scharnier (extras `type: deur`).
  - Elke kamer is een lege `Ruimte_`-node met extras: vloerpolygoon, oogpunt, deuren en buren.

## Open vragen

Alle aannames en twijfels staan in [afspraken/OPEN_VRAGEN.md](afspraken/OPEN_VRAGEN.md). Bij elke vraag staat wat nu gebouwd is. De status per detail staat in kolom J (*Status model*) van de detaillijst.

## Logboek

### 21-12-2026 – Basis en afspraken

- **Opzet:** Git, de mapstructuur en hergebruik van de Ommerschans-code (materialen, deuren met scharnier, extras, tangents, compact).
- **Bronregistratie:** voor elk aanzicht van p1 en p2 de omrekening van pixels naar meters. De buitenmaat 13,37 × 7,86 klopt binnen enkele centimeters.
- **Sparingen:** een eerste opmeting van alle ramen en deuren (`scripts/meet_sparingen.py`):
  - p1 voor de voor-, achter- en linkergevel, met het alkoofraam eruit;
  - p2 voor de rechtergevel;
  - de erker volgens p2 en p5.

  De pui onder de veranda is voorlopig overgenomen van p1; volgens het besluit volgt die de foto's (stap 09/10).
- **Stap 01:**
  - aflopend maaiveld (−0,55 aan de voorkant, −1,25 bij de erker);
  - een grasveld van ongeveer 11 m rond het huis;
  - een dennenbos van ongeveer 170 bomen.
- **Stap 02:** buitenwanden van 0,10 tot de goot (+2,60), met sparingen; vloer.
- **Stap 03:** de uitbouw (2,75 diep) en een erker met vijf zijden (1,48 volgens de maat; afgemeten is het ca. 1,58). De wanden lopen tot de goot (+3,15), met raamsparingen.
- **Placeholder-dak:** massieve schilddaken volgens de afspraken. Het uitbouwdak sluit met kilgoten aan op het hoofddak.
- **Controle:** de overlays op p1-voor, p1-achter, p2-plan en p2-rechts laten zien dat de wanden en sparingen op de getekende lijnen vallen.

### 21/22-12-2026 – Bouwstappen 04–15 (onbewaakt)

Per stap bouwde een agent de stap en controleerde een tweede agent die onafhankelijk, detail voor detail, met pixelbewijs en numerieke tests (trimesh). Daarna volgde een verbeterronde. De hoofdthread voegde alles samen, legde besluiten vast in `afspraken.json` en verzamelde de open vragen.

- **04 Onderbouw:** plint van donker geverfde baksteen, 9 roosters, de onderbouw van de erker volgens p2/p5. Een kruipluik is er niet (besluit).
- **05 Dak:**
  - hoofdnok +3,75 en uitbouwnok +3,65 (besluit);
  - boeiboord van 0,12, zinken bakgoot, drie regenpijpen;
  - de uitbouwgoot loost via een spuwer op het hoofddak;
  - rookpijp van de kachel.
- **06 Schoorstenen:** op x 5,10 en 9,00, met kap, rookopening en een zinken pijp met kapje.
  - Gevonden en hersteld: `kern.verschil` gaf losse vlakken bij overlappende snijders; die worden nu eerst verenigd.
- **07 Veranda:**
  - eigen schilddak (nok +3,65);
  - open trap van 3,0 m;
  - trappalen volgens de foto's (5,00/8,35);
  - hekwerk met 4 planken en bloembakken, lamp.
- **08 Achterportiek:** plateau, steile trap en een trap in twee delen met bordes, met de deuren volgens p5.
- **09/10 Ramen en buitendeuren:**
  - sparingen v2 volgens de p2-plattegrond, gecontroleerd op p3, p4 en p5 met teruggerekende fotocamera's;
  - pui onder de veranda: raam, dubbele deur, raam;
  - gordijnen volgens de foto's.
- **11 Gevelafwerking:** potdekselwerk van 0,195 (14 planken op p5) en witte hoekplanken.
- **12/13 Indeling:** 12 ruimtes volgens nr. 115, de alkoofwanden volgens p2, 12 binnendeuren, plafond +2,50 (uitbouw en erker +2,80).
- **14 Inrichting:**
  - hoekhaard, kachel met kolenkit;
  - fornuis (aanname), aanrecht;
  - kasten, inbouwkasten, 10 bedden;
  - sanitair, ronde tobbe;
  - 13 hanglampen;
  - rookkanalen naar de schoorstenen.
- **15:** niets (tafel, mos en kamerplant vallen buiten het model; besluit).

**Tooling:**
- `render.py`: software-renderer met afknippen op het nabije vlak en met de camera's van foto's p3, p4 en p5.
- `optimaliseer.sh`: behoudt de lege `Ruimte_`-nodes.
- **Viewers:** de loopviewer is getest. Je loopt de trap op en door de voordeur, en de ruimtenaam verschijnt in beeld.

**Spreadsheet:** kolom J *Status model* is gevuld voor alle 152 details (revisie 20).
