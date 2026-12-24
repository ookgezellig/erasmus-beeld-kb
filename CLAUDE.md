# Erasmus in 3D

3D-model van het standbeeld van Erasmus (Louis Royer, 1837) in de KB, met printbestanden en een verslag van het maakproces. Eigenaar: Olaf Janssen (GitHub: ookgezellig).

## Afspraken

- Schrijf in het Nederlands, in gewone taal. Lezers zijn collega's zonder 3D-kennis.
- Push alleen naar GitHub als Olaf dat vraagt.
- Licentie is CC BY-SA 4.0. Foto's van Commons en het KB-logo houden hun eigen maker en voorwaarden: werk `BRONNEN.md` bij als er bronmateriaal bij komt.
- Wees eerlijk over wat gemeten, afgeleid, met de hand gevormd of geschat is. De hoogte van 2,30 m is een schatting.
- Geen herkenbare personen in foto's of video's. Haal locatiegegevens en geluid uit eigen opnamen.
- GitHub weigert bestanden boven 100 MB. Houd STL-bestanden om te bekijken onder 10 MB, dan toont GitHub ze als draaibaar model.

## Printen

- Prusa CORE One+, nozzle 0,4 mm, PLA, laagdikte 0,20 mm, 15% vulling, organische supports, brim van 3 mm.
- Een print moet in hoogstens ongeveer 2,5 uur klaar zijn: het printlab is open van 13.00 tot 16.00 uur.
- Tekst, datum, hoogte en schaal staan bovenin `scripts/3-printbestanden/print.py`.

## Indeling

- `3d-modellen/printen`: klaar voor de slicer. `bekijken`: GLB en fijne STL. `stadia`: tussenstappen.
- `beelden`: animaties en vergelijkingen voor het verslag. `delen`: selectie voor intranet en dergelijke.
- `bronmateriaal`: foto's en video. `scripts`: werkscripts, ter inzage.
- Assen: X naar links van Erasmus, voorkant naar -Y, Z omhoog. STL's zijn in millimeters, GLB's in meters.
