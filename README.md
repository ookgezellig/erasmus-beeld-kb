# Erasmus in 3D

**[Bekijk de website, met een Erasmus die je rond kunt draaien](https://ookgezellig.github.io/erasmus-beeld-kb/)**

Een 3D-model van het standbeeld van Desiderius Erasmus in de [KB, nationale bibliotheek](https://www.kb.nl/) in Den Haag, om te bekijken, te draaien en zelf te printen.

Het beeld is gemaakt door Louis Royer (1793-1868) en dateert uit 1837. Het model is op één dag gemaakt, op 24 december 2026, door [Olaf Janssen](https://commons.wikimedia.org/wiki/User:OlafJanssen) (KB) samen met Claude, in **Claude 3D Builds**. Deze repo bevat het resultaat én [het bouwverhaal](BOUWVERHAAL.md), met alle omwegen erbij.

![Het beeld in negen stappen, van schets tot verfijnde versie](beelden/evolutie-van-het-beeld.gif)

▶ [Dezelfde evolutie als video, met uitleg per stap](beelden/evolutie-van-het-beeld.mp4)

## Meteen printen

| Bestand | Hoogte | Printtijd, berekend | Filament, berekend | Echt geprint |
|---|---|---|---|---|
| [Heel beeld](3d-modellen/printen/erasmus-heel-beeld.stl) | 12,2 cm | 2 u 07 | 42 g | Ja, in 2,5 uur |
| [Heel beeld met KB-schildje](3d-modellen/printen/erasmus-heel-beeld-kb-schildje.stl) | 12,2 cm | 2 u 09 | 43 g | Nog niet |
| [Buste](3d-modellen/printen/erasmus-buste.stl) | 9,9 cm | 2 u 13 | 56 g | Nog niet |

De maten zijn zo gekozen dat een print binnen een middag in een makerspace past. De tijden zijn berekend in PrusaSlicer voor een Prusa CORE One met een nozzle van 0,4 mm, zonder opwarmen.

**Instellingen voor de berekening:** PLA, laagdikte 0,20 mm, 15% vulling, organische supports overal, brim van 3 mm, schaal 100%.

**Getest:** het hele beeld is op 29 december 2026 geprint door Peter Boel, op een Bambu Lab H2S in wit en zwart PETG. Dat duurde 2,5 uur. In [het bouwverhaal](BOUWVERHAAL.md#12-de-eerste-print) staan de foto's en een timelapse. Haal de supports onder de kin en de mouw voorzichtig weg.

<img src="bronmateriaal/print-peter-boel/02-het-beeldje-klaar.jpg" width="300" alt="Het geprinte beeldje: een witte Erasmus op een zwarte sokkel">

*Print en foto: Peter Boel, KB nationale bibliotheek, 29 december 2026.*

| Heel beeld | Berekend | Echt geprint |
|---|---|---|
| Printer | Prusa CORE One | Bambu Lab H2S |
| Nozzle | 0,4 mm | 0,4 mm |
| Materiaal | PLA | PETG van JAYO, wit en zwart |
| Hoogte met sokkel | 12,2 cm | Ongeveer 12 cm |
| Printtijd | 2 u 07 | 2,5 uur |
| Laagdikte | 0,20 mm | Waarschijnlijk 0,20 mm, afgeleid uit de timelapse |
| Vulling | 15% | Niet bekend |
| Filament | 42 g | Niet bekend |

<img src="beelden/buste-draaiend.gif" width="320" alt="De buste, draaiend"> <img src="beelden/buste-voor-en-achter.jpg" width="560" alt="De buste van voren en van achteren, met tekst op de voet">

## Bekijken en verder bewerken

| Bestand | Waarvoor |
|---|---|
| [erasmus-licht.glb](3d-modellen/bekijken/erasmus-licht.glb) (8 MB) | Snel bekijken, bijvoorbeeld in de 3D-viewer van Windows, op een telefoon of op een website |
| [erasmus-hoge-resolutie.glb](3d-modellen/bekijken/erasmus-hoge-resolutie.glb) (69 MB) | Alle details, 3,8 miljoen driehoekjes. Te openen in bijvoorbeeld [Blender](https://www.blender.org/) (gratis) |
| [erasmus-hoge-resolutie-200mm.stl](3d-modellen/bekijken/erasmus-hoge-resolutie-200mm.stl) (63 MB) | Basis voor een eigen, grotere print: 20 cm hoog, zonder logo en zonder tekst |
| [stadia/](3d-modellen/stadia) | De negen tussenstappen uit de animatie hierboven |

GitHub toont kleinere STL-bestanden als draaibaar model in de browser. Probeer het met [deze lichtere versie](3d-modellen/stadia/9-verfijnde-versie.stl).

<img src="beelden/eindversie-draaiend.gif" width="380" alt="Het hele beeld, draaiend">

▶ [Het draaiende beeld als video](beelden/eindversie-draaiend.mp4)

## Hoe het gemaakt is

Het begon als een pop van bollen en buizen, op basis van foto's van Wikimedia Commons. Daarna werd het beeld opnieuw opgebouwd uit 22 foto's en een video van een rondje eromheen. Het hele verhaal, met schetsen, mislukkingen en bouwtekeningen, staat in **[het bouwverhaal](BOUWVERHAAL.md)**.

[![Vier aanzichten en een bovenaanzicht, met maten](beelden/bouwtekeningen/01-aanzichten-met-maten.png)](BOUWVERHAAL.md#10-bouwtekeningen)

Het model is een goede benadering, geen wetenschappelijke scan. De grote vormen zijn berekend uit de foto's en de video. Fijne details zoals de ogen, het haar en de zuil zijn overgetrokken of nagetekend. De hoogte van 2,30 meter is een schatting. [Wat precies gemeten is en wat niet](BOUWVERHAAL.md#wat-is-gemeten-en-wat-niet) staat ook in het bouwverhaal.

## De voorstudie

[![Links de voorstudie, midden het 3D-model, rechts de tekening over het model](beelden/voorstudie-model-en-samen.jpg)](BOUWVERHAAL.md#vooraf-de-voorstudie-van-louis-royer)

Het Rijksmuseum bewaart een [voorstudie van Louis Royer](https://id.rijksmuseum.nl/200844253) uit ongeveer 1837. De tekening is niet gebruikt voor het 3D-model, maar valt er bijna lijn op lijn overheen. Op [de website](https://ookgezellig.github.io/erasmus-beeld-kb/#voorstudie) kun je de tekening, een foto, het model en de print over elkaar schuiven.

## Over het jaartal

Het Rijksmuseum heeft een [voorstudie van Royer](https://www.rijksmuseum.nl/nl/collectie/object/Voorstudie-voor-een-standbeeld-van-Erasmus--1dfb9b76ac1ab408fdf60a13945622a4) (objectnummer RP-T-2023-168) en dateert het KB-beeld op 1837. Ook de site [Standbeelden van Van der Krogt](https://standbeelden.vanderkrogt.net/object.php?record=ZH15cr) noemt dat jaar. Eén andere bron noemt 1832. We houden 1837 aan.

## Wat staat waar

```
BOUWVERHAAL.md    hoe het beeld ontstond, stap voor stap
BRONNEN.md        makers en licenties van foto's en logo
3d-modellen/
  printen/        drie STL-bestanden, klaar voor de slicer
  bekijken/       GLB en een fijne STL van het hele beeld
  stadia/         de negen tussenstappen als STL en PLY
beelden/          animaties en vergelijkingen
  bouwtekeningen/ aanzichten, doorsneden en printversies met maten
  werkbeelden/    schetsen en tussenbeelden uit het maakproces
delen/            losse beelden voor intranet en dergelijke
bronmateriaal/    foto's en video waar het model op gebaseerd is, en foto's van de print
scripts/          de gebruikte code
index.html, site/ de website (GitHub Pages)
```

## Licentie

Dit is geen officieel project van de KB.

De inhoud van deze repo valt onder [CC BY-SA 4.0](LICENSE): je mag alles gebruiken, aanpassen en delen, ook commercieel, met naamsvermelding en onder dezelfde licentie.

> Erasmus in 3D, Olaf Janssen / KB, nationale bibliotheek, CC BY-SA 4.0

Het standbeeld zelf is publiek domein. Voor de foto's van Commons, het materiaal van Peter Boel en het KB-logo gelden eigen makers en voorwaarden: zie [BRONNEN.md](BRONNEN.md).
