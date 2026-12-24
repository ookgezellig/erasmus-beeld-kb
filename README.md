# Erasmus in 3D

Een 3D-model van het standbeeld van Desiderius Erasmus in de [KB, nationale bibliotheek](https://www.kb.nl/) in Den Haag, om te bekijken, te draaien en zelf te printen.

Het beeld is gemaakt door Louis Royer (1793-1868) en dateert uit 1837. Het model is op één dag gemaakt, op 24 december 2026, door [Olaf Janssen](https://commons.wikimedia.org/wiki/User:OlafJanssen) (KB) samen met Claude, in **Claude 3D Builds**. Deze repo bevat het resultaat én het verslag van hoe het tot stand kwam, met de omwegen erbij.

![Het beeld in negen stappen, van schets tot verfijnde versie](beelden/evolutie-van-het-beeld.gif)

▶ [Dezelfde evolutie als video, met uitleg per stap](beelden/evolutie-van-het-beeld.mp4)

## Meteen printen

| Bestand | Hoogte | Printtijd | Filament |
|---|---|---|---|
| [Buste](3d-modellen/printen/erasmus-buste.stl) | 9,9 cm | 2 u 13 | 56 g |
| [Heel beeld](3d-modellen/printen/erasmus-heel-beeld.stl) | 12,2 cm | 2 u 07 | 42 g |
| [Heel beeld met KB-schildje](3d-modellen/printen/erasmus-heel-beeld-kb-schildje.stl) | 12,2 cm | 2 u 09 | 43 g |

De maten zijn zo gekozen dat een print binnen een middag in een makerspace past. De tijden zijn berekend in PrusaSlicer voor een Prusa CORE One met een nozzle van 0,4 mm, zonder opwarmen.

**Instellingen:** PLA, laagdikte 0,20 mm, 15% vulling, organische supports overal, brim van 3 mm, schaal 100%.

**Let op:** op het moment van schrijven is nog geen van de bestanden echt geprint. Kijk in het lagenvoorbeeld van je slicer vooral naar de supports onder de kin en de mouw, en haal ze daar voorzichtig weg.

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

---

# Hoe het gemaakt is

Alles is gedaan in een gesprek met Claude. Olaf vroeg, fotografeerde en beoordeelde, Claude modelleerde en rekende. Claude 3D Builds toonde het model tijdens het werk naast het gesprek, zodat steeds te zien was wat er veranderde.

![De negen stappen naast elkaar](beelden/evolutie-overzicht.jpg)

## 1. Schets

De eerste vraag was simpel: maak een 3D-model van dit standbeeld, met als basis een [categorie op Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Erasmus_statue_Koninklijke_Bibliotheek). Binnen enkele minuten stond er een pop van bollen, buizen en blokken. Die was alleen bedoeld om houding en verhoudingen vast te leggen.

## 2. Eerste model

Daarna bouwde Claude het beeld op uit gewone CAD-vormen: een mantel, een kraag, een baret, een boek op een zuil. Herkenbaar, maar het bleef een poppetje. Olafs oordeel: het lijkt nog niet heel erg op het beeld op de foto.

## 3. Geboetseerd naar de Commons-foto's

In de volgende ronde werd de voorkant over een foto heen geboetseerd, met plooien, bontkraag en gordel. Van voren klopte het nu aardig. Alleen toonden de gebruikte foto's allemaal de voorkant. De rug, de zijkanten en de diepte waren dus geraden.

De hoogte van het echte beeld werd geschat met een [groepsfoto](https://commons.wikimedia.org/wiki/File:Women_Tech_Storm_2018_-_3.jpg) waarop mensen voor het beeld staan: ongeveer 2,30 meter, met beide sokkels. Het is nog niet nagemeten.

## 4. Nieuwe foto's en een video, en opnieuw beginnen

Olaf liep naar het beeld en maakte [22 foto's](bronmateriaal/fotos-olaf-janssen), ook van achteren en vanaf een stoeltje van boven. Daarna filmde hij een [rondje om het beeld](bronmateriaal/video/rondje-om-erasmus.mp4) van anderhalve minuut.

Dat was het keerpunt. Met zoveel overlappende beelden hoefde de vorm niet meer op het oog geboetseerd te worden, maar kon hij worden **berekend**. Die techniek heet fotogrammetrie: de software zoekt dezelfde punten op verschillende foto's en leidt daaruit af waar de camera stond en waar die punten in de ruimte zitten. Het eerste resultaat was een ijle wolk van 44.000 punten waarin Erasmus al te herkennen is.

## 5. Puntenwolk

Vervolgens werd voor elk beeld uitgerekend hoe ver ieder stukje steen van de camera af ligt. In de afbeelding hieronder staat telkens de foto links. In het midden geeft de kleur aan welke kant het oppervlak op wijst. Rechts staat hetzelfde als grijs reliëf.

![Foto, richting van het oppervlak en reliëf naast elkaar](beelden/werkbeelden/01-foto-richting-relief.jpg)

Alles samen leverde dat 1,1 miljoen punten op.

## 6 en 7. Van ruwe scan naar schoon oppervlak

Van de punten werd een gesloten oppervlak gemaakt, met uitsteeksels en gaten rond de baret. Na het opschonen klopte de vorm rondom, ook de rug die eerst verzonnen was.

![De opgeschoonde scan van acht kanten](beelden/werkbeelden/04-opgeschoonde-scan-rondom.jpg)

Het opschonen had een prijs. Met de ruis waren ook de beitelsporen verdwenen: het beeld was, in Olafs woorden, "een beetje te uitgepolijst". Vooral het gezicht was vaag, want op glad, licht steen vindt de software weinig houvast.

![Het hoofd van acht kanten, nog zonder scherpe ogen en mond](beelden/hoofd-voor.jpg)

## 8. Gezicht en beeldhouwwerk

Twee dingen brachten de details terug:

- **Reliëf uit licht en schaduw.** De scherpste close-ups werden op het model gelegd. Kleine verschillen in helderheid zijn omgezet in kleine hoogteverschillen. Zo kwamen het bont, de haarlokken, de plooien en het gotische maaswerk van de zuil terug.
- **Boetseren naar de foto.** De oogleden, oogbollen, neusgaten en lippen zijn daarna met de hand gevormd, met de close-ups ernaast.

![Links de foto, midden het gladde model, rechts het reliëf uit de foto](beelden/werkbeelden/07-foto-model-relief.jpg)

![Het gezicht op de foto's (boven) en in twee rondes van het model](beelden/werkbeelden/08-gezicht-boetseren.jpg)

## 9. Verfijning

Op de vraag wat Claude er zelf van vond, kwam een eerlijk rapport: een 8,5 voor de vorm, een 7 voor het gezicht en een 6,5 voor de details. Vlekken in het steen waren als hobbels in de mantel beland, en de zuil en het boek waren te zacht. Daarop volgde nog een ronde, waarin elk onderdeel naast de foto's werd gelegd.

Links de foto, midden de vorige versie, rechts het resultaat:

![Boek en zuil: foto, vorige versie en verfijnde versie](beelden/werkbeelden/13-voor-en-na-boek-en-zuil.jpg)

- **Mantel en rug:** de vlekkerige hobbels zijn weg, de echte plooien gebleven ([vergelijking](beelden/werkbeelden/17-voor-en-na-mantel-en-rug.jpg))
- **Zuil:** één gotisch paneel is overgetrokken van de foto's en rondom de achthoek herhaald
- **Boek:** vlakke kaften, bladzijden en een sluiting
- **Bont:** een gevlochten rand langs de zoom, en streken in kraag en manchetten ([vergelijking](beelden/werkbeelden/14-voor-en-na-bont.jpg))
- **Hoofd:** losse haarlokken, en een baret met strakke naden ([vergelijking](beelden/werkbeelden/16-voor-en-na-hoofd.jpg))

Hetzelfde hoofd als bij stap 7, na de laatste ronde:

![Het hoofd van acht kanten in de verfijnde versie](beelden/hoofd-na.jpg)

Niet alles is gelukt. Het kwastje aan de gordel is nog rommelig, de rechterhand heeft geen nagels, en het bont van de kraag is grover dan in het echt.

## 10. Printbestanden

Een beeld van 2,30 meter verkleinen tot 12 centimeter gaat niet vanzelf goed. Voor de prints is daarom een aparte versie gemaakt:

- **Dieper reliëf**, omdat een nozzle van 0,4 mm fijne details anders wegstrijkt
- **Een hogere onderste sokkel** bij het hele beeld, zodat de tekst op de achterkant past
- **Een KB-schildje** aan de voorkant, bij één van de versies
- **Een buste**, waarop het gezicht bij dezelfde printtijd veel groter uitkomt

Achterop staat wie het is, wie het maakte, waar het echte beeld te zien is en wanneer de print gemaakt is.

![Het hele beeld met KB-schildje, van voren en van achteren](beelden/kb-schildje-voor-en-achter.jpg)

## Wat is gemeten en wat niet

Het model is een goede benadering, geen wetenschappelijke scan.

- **Berekend uit de foto's en video:** de houding, de verhoudingen, de handen en de grote vormen en plooien, rondom
- **Afgeleid uit licht en schaduw:** de fijne plooien, de strengen van de gordel en de streken in het bont
- **Overgetrokken van foto's of met de hand gevormd:** ogen, mond en neusgaten, de haarlokken, en de naden van de baret
- **Gemodelleerd:** de zuil (één paneel, acht keer herhaald, want de kant tegen de mantel is niet te zien), de details van het boek, het vlechtpatroon van de bontrand en het haar links achter
- **Geschat:** de absolute hoogte van 2,30 meter

## Wat we ervan leerden

1. **Foto's van alle kanten zijn belangrijker dan mooie foto's.** Twee goede foto's van voren gaven een overtuigende voorkant en een verzonnen achterkant.
2. **Loop een rondje.** Een video van anderhalve minuut leverde meer op dan losse detailfoto's, omdat de beelden elkaar overlappen.
3. **Maak daarnaast close-ups.** De video bepaalde de vorm, de close-ups gaven het beeld zijn huid terug.
4. **Kritisch blijven kijken helpt.** Bijna elke verbetering begon met een opmerking als "het gezicht is nog helemaal niet zo goed" of "te uitgepolijst".
5. **Meet één echte maat.** Eén afstand met een meetlint had de schatting van de hoogte overbodig gemaakt.

## Over het jaartal

Het Rijksmuseum heeft een [voorstudie van Royer](https://www.rijksmuseum.nl/nl/collectie/object/Voorstudie-voor-een-standbeeld-van-Erasmus--1dfb9b76ac1ab408fdf60a13945622a4) en dateert het KB-beeld op 1837. Ook de site [Standbeelden van Van der Krogt](https://standbeelden.vanderkrogt.net/object.php?record=ZH15cr) noemt dat jaar. Eén andere bron noemt 1832. We houden 1837 aan.

## Wat staat waar

```
3d-modellen/
  printen/        drie STL-bestanden, klaar voor de slicer
  bekijken/       GLB en een fijne STL van het hele beeld
  stadia/         de negen tussenstappen als STL en PLY
beelden/          animaties en vergelijkingen
  werkbeelden/    beelden die tijdens het rekenen ontstonden
delen/            losse beelden voor intranet en dergelijke
bronmateriaal/    foto's en video waar het model op gebaseerd is
scripts/          de gebruikte code
```

## Licentie

De inhoud van deze repo valt onder [CC BY-SA 4.0](LICENSE): je mag alles gebruiken, aanpassen en delen, ook commercieel, met naamsvermelding en onder dezelfde licentie.

> Erasmus in 3D, Olaf Janssen / KB, nationale bibliotheek, CC BY-SA 4.0

Het standbeeld zelf is publiek domein. Voor de foto's van Commons en het KB-logo gelden eigen makers en voorwaarden: zie [BRONNEN.md](BRONNEN.md).
