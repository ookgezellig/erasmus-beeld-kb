# Erasmus in 3D

3D-model van het standbeeld van Erasmus (Louis Royer, 1837) in de KB, met printbestanden en een bouwverhaal. Eigenaar: Olaf Janssen (GitHub: ookgezellig).

## Afspraken

- Dit is geen officieel project van de KB. Laat dat duidelijk staan in de voet en de README.
- Schrijf in het Nederlands, in gewone taal. Lezers zijn collega's zonder 3D-kennis.
- Push alleen naar GitHub als Olaf dat vraagt.
- Licentie is CC BY-SA 4.0. Foto's van Commons en het KB-logo houden hun eigen maker en voorwaarden: werk `BRONNEN.md` bij als er bronmateriaal bij komt.
- Wees eerlijk over wat gemeten, afgeleid, met de hand gevormd of geschat is. De hoogte van 2,30 m is een schatting.
- Geen herkenbare personen in foto's of video's. Haal locatiegegevens en geluid uit eigen opnamen.
- GitHub weigert bestanden boven 100 MB. STL's onder 10 MB toont GitHub als draaibaar model; daarom zijn de bestanden in `stadia` klein gehouden. De printbestanden zijn groter, dat is bewust.

## Documenten

- `README.md`: de voordeur. Kort: wat is het, printen, bekijken, waar staat wat.
- `BOUWVERHAAL.md`: het hele verhaal in twaalf stappen, met schetsen, tussenbeelden en bouwtekeningen. Nieuwe rondes komen hier als extra stap bij.
- `BRONNEN.md`: makers en licenties. `delen/README.md`: voorbeeldtekst voor intranet.
- Verandert het model, werk dan ook bij: de tabel met printtijden in `README.md`, de beelden in `beelden` en `delen`, en de bouwtekeningen.

## Website

- https://ookgezellig.github.io/erasmus-beeld-kb/ (GitHub Pages, branch `main`, map `/`). Een push naar `main` zet de site live.
- `index.html` is met de hand gemaakt. `bouwverhaal.html` komt uit `BOUWVERHAAL.md`: draai na een wijziging `python site/bouw.py`. Doe dat ook na een wijziging in `stijl.css` of `vierluik.js`: het script zet er een versienummer achter, anders tonen browsers een oude kopie.
- `site/`: stijl, lettertypen, model-viewer en een licht 3D-model (`erasmus.glb`, gemaakt met `scripts/5-renders/glbklein.py`). Alles staat lokaal, er wordt niets van andere sites geladen.
- Vierluik (voorstudie, foto, model, print): lagen kunnen aan en uit. `site/vierluik.js`, beelden uit `scripts/5-renders/vierluik.py`. Naar het voorbeeld van Olafs fonteinproject.
- De voet met colofon, rechten en datum staat in `site/voet.html`. `site/bouw.py` zet hem op alle pagina's en vult de datum van vandaag in. Draai het script dus voor elke push.
- Printtijden en maten staan op twee plekken: `README.md` en `index.html`.

## Stand van zaken (29 december 2026)

- De voorstudie van Royer (Rijksmuseum, RP-T-2023-168) is toegevoegd als "Vooraf". Hij is **niet** gebruikt voor het model: zeg dat er steeds bij. Waarom de zuil erbij kwam, is een gok.
- Het verfijnde model (stap 9) is de huidige versie. Op 29 december printte Peter Boel (KB) het hele beeld: stap 12 in het bouwverhaal, stap 10 in de schuif op de site.
- Hoogte van die print: ongeveer 12 cm met sokkel, afgeleid uit het aantal lagen. Peter noemde 12 cm; of dat met sokkel is, moet hij nog bevestigen.
- De originelen van Peters foto's bevatten een locatie. Ze staan alleen lokaal in `3d-modellen/printen/resultaten` (in `.gitignore`). Zijn materiaal is gebruikt met toestemming, en valt niet onder CC BY-SA.
- Nog te doen: de echte hoogte meten en verwerken, eventueel een animatie waarin Erasmus tot leven komt.
- Zwakke plekken: kwastje aan de gordel, rechterhand zonder nagels, bont van de kraag te grof.
- Het model staat ook in Claude 3D Builds, met één maat (`height`) die alles meeschaalt. De fijnste versie (192 MB) is te groot voor GitHub; `3d-modellen/bekijken/erasmus-hoge-resolutie.glb` heeft dezelfde details.

## Printen

- Prusa CORE One+, nozzle 0,4 mm, PLA, laagdikte 0,20 mm, 15% vulling, organische supports, brim van 3 mm.
- Een print moet in hoogstens ongeveer 2,5 uur klaar zijn: het printlab is open van 13.00 tot 16.00 uur.
- Tekst, datum, hoogte en schaal staan bovenin `scripts/4-printbestanden/print.py`.

## Indeling

- `3d-modellen/printen`: klaar voor de slicer. `bekijken`: GLB en fijne STL. `stadia`: tussenstappen.
- `beelden`: animaties en vergelijkingen. `beelden/werkbeelden`: schetsen en tussenbeelden, genummerd op volgorde van toevoegen. `beelden/bouwtekeningen`: gemaakt met `scripts/5-renders/tekening.py`. `delen`: selectie voor intranet en dergelijke.
- `bronmateriaal`: foto's, video en de scan van de voorstudie. `scripts`: werkscripts, ter inzage.
- Assen: X naar links van Erasmus, voorkant naar -Y, Z omhoog. STL's zijn in millimeters, GLB's in meters.
