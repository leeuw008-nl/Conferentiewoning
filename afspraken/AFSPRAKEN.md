# Afspraken en werkwijze – 3D-model Conferentiewoning Sterkamp

Dit document hoort bij [`afspraken.json`](afspraken.json). In dat bestand staan alle gedeelde maten, peilen, kleuren en registraties. Dit document beschrijft hoe een bouwstap gebouwd, gecontroleerd en opgeleverd wordt. Elke subagent leest beide bestanden voordat hij begint.

## Wat we bouwen

- **Situatie:** de latere situatie van de Conferentiewoning nr. 115, met uitbouw en erker, achterportiek en de binnenindeling van p2. Het gebouw is netjes onderhouden: geen mos, geen verval.
- **Hoofdbron:** de tekening. Een maat die op de tekening staat gaat voor een afgemeten maat, en een afgemeten maat gaat voor een interpretatie.
- **Foto's:** die volgen we waar dat besloten is. Dat geldt voor de verandapui, de kleuren (p5) en het hekwerk.
- **Besluiten:** die staan in de spreadsheet, kolom *Besluit*, en gaan altijd voor.

| Bron | Inhoud |
|---|---|
| `bronnen/p1_…jpg` | Plan Hut 46 (mei 1933): plattegrond en vier gevels. Deze bron is nauwkeurig, maar toont de situatie zonder uitbouw. |
| `bronnen/p2_…png` | Conf. woning nr. 115: plattegrond en rechterzijgevel, met uitbouw. De plattegrond is 90° gedraaid. |
| `bronnen/p3, p4` | Ansichtkaarten van de voorkant, met de veranda. |
| `bronnen/p5` | Latere kleurenfoto, genomen van rechtsachter. Links in beeld staat de rechterzijgevel, in het midden de achtergevel met de erker, rechts het achterportiek. |
| `bronnen/uitsneden/` | Uitsneden met labels die bij eerdere besluiten zijn gemaakt. |

## Coördinaten

- **Intern werken:** werk altijd intern, met Z omhoog. x loopt langs de voorgevel van links naar rechts, y van de voorgevel naar achteren. Het vloerpeil P is z = 0.
- **Omzetten naar glTF:** dat doet `kern.Model.add`. Maak in een bouwstap zelf nooit glTF-coördinaten.
- **Links en rechts:** altijd gezien vanaf de veranda.
- **Van pixels naar meters:** reken om met `afspraken.json → bronregistratie`. Meet niet opnieuw met de hand als de registratie het al geeft.

## Een bouwstap

1. **Lees de details.** Lees in de spreadsheet de rijen van je stap: alle kolommen, ook *Opmerking* en *Besluit*. Hoe je leest staat in `afspraken.json → spreadsheet`. Je mag alleen lezen; alleen de hoofdthread schrijft.
2. **Bekijk de bronnen** voor je stap, met eigen uitsneden. Een uitsnede die je bewaart, gaat naar `bronnen/uitsneden/` en krijgt een regel in `uitsneden.json` (bron, pixelvak, bewerking).
3. **Schrijf de module** `scripts/stappen/sNN_<naam>.py`:
   ```python
   import kern
   STAP = "07"
   TITEL = "Veranda"

   def bouw(m: kern.Model):
       m.add(mesh, "S07_Vloer", "verandahout")          # mesh in interne coördinaten
       m.deur(mesh, "S10_Deur_Keuken", "achterdeur", scharnier=(x, y, 0), blad_richting=(..), open_naar=(..),
              breedte=0.85, hoogte=2.10)
       m.detail(84, "gebouwd", "vier palen van 0,12 x 0,12 op de getekende plekken")
       m.aanname("paaldikte 0,12 (niet gemaat)", (84,))
   ```
   - **Nodenamen** beginnen met `S<stap>_`. Een ruimte heet `Ruimte_<Naam>`.
   - **Materialen** komen uit `kern.MATERIALEN`. Een nieuw materiaal voeg je daar toe, met een textuur in `kern.TEXTUUR` als dat nodig is. Gebruik de kleuren uit de afspraken.
   - **Hulpfuncties:**
     - `kern.extrude`, `kern.blok` en `kern.verschil` (booleans via manifold);
     - `kern.gevels()`, `kern.sparing_frame(s)` en `m.sparingen`, voor kozijnen in de sparingen;
     - `kern.maaiveld_z(x, y)`;
     - `kern.footprint_*()`, `kern.binnencontour()` en `kern.convex_schilddak(...)`.
   - **Meld elk detailnummer van je stap** met `m.detail(nr, status, toelichting)`. De status is `gebouwd`, `deels`, `aanname`, `niet` (bewust niet gebouwd, met de reden) of `andere stap`. Een detail zonder melding geldt als vergeten.
4. **Bouw en controleer:**
   ```bash
   .venv/bin/python scripts/bouw.py                       # hele model; rapport per stap in rapporten/
   .venv/bin/python scripts/controle.py --alleen S07_     # jouw onderdelen als lijnen over p1/p2
   ```
   Bekijk de overlays in `output/controle/`. Bekijk het model in de viewer: start de server met `python3 scripts/preview_server.py 8765` en open `http://localhost:8765/preview/viewer.html`. Maak schermafbeeldingen vanuit dezelfde hoek als de foto's.
5. **Lever op aan de hoofdthread:**
   - de module en eventuele nieuwe uitsneden;
   - per detailnummer de status, zie `rapporten/sNN.json`;
   - de aannames;
   - het aantal driehoeken tegenover het budget;
   - overlays of schermafbeeldingen naast de bron;
   - open vragen voor de opdrachtgever.

   Commit niet zelf; dat doet de hoofdthread.

## Parallel werken (meerdere stap-agents tegelijk)

- **Bouw alleen de basis plus je eigen stap, in je eigen map.** Bijvoorbeeld voor stap 07:
  ```bash
  .venv/bin/python scripts/bouw.py --stappen 01,02,03,07 --uit output/s07/sterkamp.glb --rapporten output/s07/rapporten
  .venv/bin/python scripts/controle.py --glb output/s07/sterkamp.glb --map output/s07/controle --alleen S02_,S03_,S07_
  .venv/bin/python scripts/render.py --glb output/s07/sterkamp.glb --map output/s07/render --camera vogel,voor,p3,veranda
  ```
  Schrijf nooit naar `output/sterkamp_ruw.glb` of `rapporten/`. Die zijn van de hoofdthread.
- **Bekijk zonder browser.** Dat doe je met `scripts/render.py`: een software-render met vaste standpunten (vogel, voor, p3, achter, p5, links, rechts, veranda, achterportiek, interieur) of met een eigen camera (`--camera "oog=x,y,z doel=x,y,z fov=40"`). De browser-viewer is van de hoofdthread.
- **Raak `scripts/kern.py`, `afspraken/*`, `scripts/bouw.py` en de modules van andere stappen niet aan.**
  - Een extra materiaal registreer je bovenin je eigen module, met `kern.MATERIALEN.setdefault("naam", (r, g, b))` en eventueel `kern.TEXTUUR.setdefault(...)`. Noem het in je oplevering.
  - Een maat die je anders zou willen dan in `afspraken.json` staat, meld je als voorstel en pas je niet zelf aan.
- **Uitsneden van een stap** gaan naar `bronnen/uitsneden/sNN_<naam>.jpg`, met de herkomst in `bronnen/uitsneden/sNN_uitsneden.json`. Het gedeelde `uitsneden.json` blijft van de hoofdthread.
- **Grenzen met andere stappen:** bouw tot aan de grens van je stap. Wat aan de andere kant van de grens ligt, laat je weg en meld je als `andere stap`.

## Eigenaarschap van bestanden

| Bestand | Eigenaar |
|---|---|
| `afspraken/*` en `scripts/kern.py` | Hoofdthread. Een stap die iets nodig heeft (een materiaal, een hulpfunctie), meldt dat of voegt het klein en duidelijk toe en noemt het in de oplevering. |
| `scripts/stappen/sNN_*.py` | De agent van die stap. Andere stappen worden niet aangeraakt. |
| `data/sparingen.json` | Stap 09 en 10 zijn eigenaar. Stap 02 en 03 snijden de gaten op basis van dit bestand. Wie een sparing verandert, draait daarna de hele build en de overlays. |
| `scripts/bouw.py` en `scripts/controle.py` | Hoofdthread. |

## Wat elke stap van de basis mag verwachten

| Onderdeel | Plek in de basis |
|---|---|
| Buitenwanden | 0,10 dik, van −0,10 tot +2,60 (hoofdgebouw) of +3,15 (uitbouw en erker). De sparingen zijn er al uit gesneden. Nodes: `S02_Gevel_*` en `S03_Gevel_*`, met buitenkant, binnenkant en dagkanten. |
| Vloer | Bovenkant op 0, 0,15 dik (`S02_Vloer`, `S03_Vloer`). |
| Kruipruimte | Er is een open strook tussen het maaiveld en de onderkant van de gevel (−0,10). Die sluit stap 04 met de plint en onderbouw. |
| Dak | Tot stap 05 bestaat staat er een massief placeholder-dak in (`S05_PLACEHOLDER_*`). Stap 05 vervangt het, met dezelfde maten uit de afspraken. |

## Kwaliteit

- **Bouw zoals het gebouwd is:** kozijnen met dagkanten, boeiboorden als echte planken, palen op poeren. Geen platte plaatjes waar diepte zichtbaar is.
- **Detail waar het oog komt:** gevels, veranda, ramen en deuren. Daar mag het driehoekbudget naartoe.
- **Twijfel:** bouw de meest waarschijnlijke versie, noteer die als aanname en stel de vraag in de oplevering. Bouw niets wat je niet kunt onderbouwen zonder het als aanname te melden.
